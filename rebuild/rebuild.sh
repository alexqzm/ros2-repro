#!/usr/bin/env bash
# Rebuild one official package of the ROS 2 build farm and compare it with the official one (stages 2-3).
#   rebuild.sh <target.json> <results directory>
# The target is an entry from rebuild/request.json with the fields snapshot, distro, codename, arch, repeat.
# Needs docker, jq, curl, dpkg-deb and python3; diffoscope to analyse differences.
set -euo pipefail
TARGET=$(realpath "$1")
OUT=$(realpath -m "$2")
HERE=$(cd "$(dirname "$0")" && pwd)
# the build directory and the apt cache sit next to $OUT, not inside it: their files belong to root and buildfarm
WORK="$OUT.work"
APT_DIR="$OUT.apt"
mkdir -p "$OUT"/{official,io} "$WORK"
j() { jq -r "$1" "$TARGET"; }

DEB=$(j .deb); VER=$(j .version); SNAP=$(j .snapshot); ARCH=$(j .arch)
DISTRO=$(j .distro); CODENAME=$(j .codename); ROSVER=$(j .rosdistro_version); RELEASE_URL=$(j .release_url)
# ROS snapshot for the environment: the request's snapshot by default; ros_snapshot in the target names
# another snapshot with the same build of the package (to check that a difference came from dependency drift)
ENV_SNAP=$(j '.ros_snapshot // .snapshot')
ROS_SNAPSHOT_URL="http://snapshots.ros.org/$DISTRO/$ENV_SNAP/ubuntu"
STAMP=${VER##*"$CODENAME".}                 # 20261031.122131: when the farm built the package
SRCVER=${VER%."$STAMP"}                     # 2.11.4-1noble: version of the source package
UBUNTU_SNAPSHOT="${STAMP/./T}Z"             # 20261031T122131Z
DAY=${STAMP%%.*}

# 1. The official package from the snapshot; the hash comes from the snapshot index (its signature was checked in stage 1)
fetch() {   # $1: path in the pool, $2: expected SHA-256, $3: file
    curl -fsSL --retry 5 -o "$3" "$ROS_SNAPSHOT_URL/$1"
    echo "$2  $3" | sha256sum -c -
}
fetch "$(j .filename)" "$(j .sha256)" "$OUT/official/$(basename "$(j .filename)")"
if [ "$(j '.dbgsym // empty')" ]; then
    fetch "$(j .dbgsym.filename)" "$(j .dbgsym.sha256)" "$OUT/official/$(basename "$(j .dbgsym.filename)")"
fi

# 2. The timestamped changelog entry from the official package (added by append_build_timestamp.py)
OFFICIAL_DEB="$OUT/official/$(basename "$(j .filename)")"
if dpkg-deb --fsys-tarfile "$OFFICIAL_DEB" | tar -xO "./usr/share/doc/$DEB/changelog.Debian.gz" 2>/dev/null \
        | gunzip > "$OUT/io/official-changelog" && [ -s "$OUT/io/official-changelog" ]; then
    awk '{print} /^ -- /{exit}' "$OUT/io/official-changelog" > "$OUT/io/entry.txt"
    echo official > "$OUT/io/entry_from"
else
    echo "no changelog.Debian.gz in the official package" >&2
    echo missing > "$OUT/io/entry_from"
    exit 3
fi
head -1 "$OUT/io/entry.txt" | grep -F "($VER)"

# 3. Base image: the latest dated ubuntu:<codename>-YYYYMMDD no later than the build day
IMG_TAG=$(curl -fsSL "https://hub.docker.com/v2/repositories/library/ubuntu/tags?page_size=100&name=$CODENAME-20" \
    | jq -r '.results[].name' | grep -E "^$CODENAME-[0-9]{8}\$" | sort | awk -v d="$CODENAME-$DAY" '$0 <= d' | tail -1 || true)
IMG="ubuntu:${IMG_TAG:-$CODENAME}"
docker pull -q "$IMG"
IMG_DIGEST=$(docker image inspect --format '{{index .RepoDigests 0}}' "$IMG")

BUILD_UID=1000          # uid of the buildfarm user; on the farm, the uid of the Jenkins agent
BUILD_TZ=UTC+00         # ros_buildfarm/templates/__init__.py: '%s%+03d' % (tzname, timezone) on a UTC host
cat > "$OUT/io/env" <<EOF
DEB='$DEB'
VER='$VER'
SRCVER='$SRCVER'
ROSVER='$ROSVER'
RELEASE_URL='$RELEASE_URL'
CODENAME='$CODENAME'
UBUNTU_SNAPSHOT='$UBUNTU_SNAPSHOT'
ROS_SNAPSHOT_URL='$ROS_SNAPSHOT_URL'
BUILDING_URL='http://repo.ros2.org/ubuntu/building'
BUILD_UID='$BUILD_UID'
BUILD_TZ='$BUILD_TZ'
REPEAT='$(j 'if .repeat then 1 else 0 end')'
FARM_ENV='$(j '.farm_env // ""')'
EOF
cp "$TARGET" "$OUT/io/target.json"

mkdir -p "$APT_DIR/lists" "$APT_DIR/archives/partial"
run() {   # $1: script in the container, $2: log, $3: phase
    docker run --rm --network=host -e PHASE="${3:-}" \
        -v "$HERE:/rebuild:ro" -v "$OUT/io:/io" -v "$WORK:/tmp/binarydeb" \
        -v /etc/ssl/certs/ca-certificates.crt:/host-ca.crt:ro \
        -v "$APT_DIR/lists:/var/lib/apt/lists" -v "$APT_DIR/archives:/var/cache/apt/archives" \
        "$IMG" bash "/rebuild/$1" 2>&1 | tee "$OUT/$2"
}
status=ok
t0=$(date +%s)
# preparation uses its own apt cache: its packages from the current archive must not reach the build cache
docker run --rm --network=host -v "$HERE:/rebuild:ro" -v "$OUT/io:/io" -v "$WORK:/tmp/binarydeb" \
    "$IMG" bash /rebuild/prep.sh 2>&1 | tee "$OUT/prep.log" || status=prep_failed
t1=$(date +%s)
if [ "$status" = ok ]; then
    run build.sh uris.log uris && python3 "$HERE/prefetch.py" "$OUT/io/uris.txt" "$APT_DIR/archives" 12 \
        | tee "$OUT/prefetch.log" || status=env_failed
fi
t2=$(date +%s)
if [ "$status" = ok ]; then run build.sh build.log build || status=build_failed; fi
t3=$(date +%s)
echo $((t2 - t1)) > "$OUT/io/env_seconds"

python3 "$HERE/result.py" "$OUT" --status "$status" --image "$IMG" --image-digest "$IMG_DIGEST" \
    --ubuntu-snapshot "$UBUNTU_SNAPSHOT" --prep-seconds $((t1 - t0)) --build-seconds $((t3 - t2))
