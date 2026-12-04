#!/usr/bin/env bash
# Stage 4 (see README.md): one case of the tampering experiment.
#   case.sh <case.json> <results directory>
# The case is an entry of rebuild/tamper/request.json (or debug.json) merged with the request's common
# fields: id, method (farm-flags, patch-elf or postinst), target (as in the stage 3 request), and
# farm_env or file_glob where the method needs them. Needs docker, jq, curl, dpkg-deb, gpg, python3
# and diffoscope.
#   1. The verifier rebuilds the package from the published sources, as in stage 3 (one build).
#   2. The tampered package: built by a "farm" whose compilers include the payload header (farm-flags),
#      or the official package with one changed character in an ELF file (patch-elf) or with an added
#      postinst (postinst).
#   3. A test repository with the tampered package and the official ROS packages it depends on, signed
#      with a new key; a second copy signed with another key. apt installs from the first, trusting its
#      key, and must refuse the second.
#   4. The verdicts of apt and of the verifier: tamper.py verdict writes case.json.
set -euo pipefail
shopt -s nullglob
CASE=$(realpath "$1")
OUT=$(realpath -m "$2")
HERE=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$OUT"
j() { jq -r "$1" "$CASE"; }

DEB=$(j .target.deb)
VER=$(j .target.version)
METHOD=$(j .method)
BASE='.target + {snapshot: .snapshot, distro: .distro, codename: .codename, arch: .arch, repeat: false}'
sha() { sha256sum "$1" | cut -d' ' -f1; }

# 1. The verifier's rebuild
jq "$BASE" "$CASE" > "$OUT/verify-target.json"
bash "$HERE/rebuild.sh" "$OUT/verify-target.json" "$OUT/verify"
OFFICIAL="$OUT/verify/official/$(basename "$(j .target.filename)")"
OURS=$(find "$OUT/verify/io/run1" -maxdepth 1 -name "${DEB}_${VER}_*.deb" | head -n 1)
if [ -z "$OURS" ]; then echo "the verifier's rebuild produced no package" >&2; exit 3; fi

# 2. The tampered package
mkdir -p "$OUT/tampered"
TAMPERED="$OUT/tampered/$(basename "$OFFICIAL")"
case "$METHOD" in
    farm-flags)
        jq "$BASE + {farm_env: .farm_env}" "$CASE" > "$OUT/farm-target.json"
        bash "$HERE/rebuild.sh" "$OUT/farm-target.json" "$OUT/farm"
        FARM=$(find "$OUT/farm/io/run1" -maxdepth 1 -name "${DEB}_${VER}_*.deb" | head -n 1)
        if [ -z "$FARM" ]; then echo "the farm build produced no package" >&2; exit 3; fi
        cp "$FARM" "$TAMPERED"
        jq -n --arg env "$(j .farm_env)" --arg o "$(sha "$OFFICIAL")" --arg t "$(sha "$TAMPERED")" \
            '{method: "farm-flags", farm_env: $env, official_sha256: $o, tampered_sha256: $t}' > "$OUT/tamper.json"
        ;;
    patch-elf)
        args=()
        if [ -n "$(j '.file_glob // empty')" ]; then args=(--file-glob "$(j .file_glob)"); fi
        python3 "$HERE/tamper/tamper.py" patch-elf "$OFFICIAL" "$TAMPERED" --report "$OUT/tamper.json" "${args[@]}"
        ;;
    postinst)
        python3 "$HERE/tamper/tamper.py" postinst "$OFFICIAL" "$TAMPERED" --report "$OUT/tamper.json"
        ;;
    *)
        echo "unknown method: $METHOD" >&2
        exit 2
        ;;
esac

# 3. Test repositories and the install test
S4="$OUT/stage4"
mkdir -p "$S4"
cat > "$S4/env" <<EOF
DEB='$DEB'
VER='$VER'
CODENAME='$(j .codename)'
UBUNTU_SNAPSHOT='$(j .install_ubuntu_snapshot)'
ROS_SNAPSHOT_URL='http://snapshots.ros.org/$(j .distro)/$(j .snapshot)/ubuntu'
EOF
IMG=$(jq -r .image_digest "$OUT/verify/result.json")
CACHE="$OUT/apt-archives"
mkdir -p "$CACHE/partial"
run() {   # $1: mode, $2: output directory, $3: repository under /stage4
    mkdir -p "$2"
    docker run --rm --network=host -e MODE="$1" -e REPO="${3:-}" \
        -v "$HERE:/rebuild:ro" -v "$S4:/stage4:ro" -v "$2:/out" -v "$CACHE:/var/cache/apt/archives" \
        -v /etc/ssl/certs/ca-certificates.crt:/host-ca.crt:ro "$IMG" bash /rebuild/tamper/install.sh
}
run prepare "$OUT/install-prepare"
python3 "$HERE/prefetch.py" "$OUT/install-prepare/uris.txt" "$CACHE" 12 | tee "$OUT/install-prepare/prefetch.log"
# every package that comes from the ROS archive (ros-jazzy-*, but also e.g. python3-catkin-pkg-modules)
# goes into the test repository, as if the attacker served the whole ROS repository
mkdir -p "$OUT/ros-debs"
while read -r url name _; do
    case "$url" in
        *snapshots.ros.org*) ;;
        *) continue ;;
    esac
    case "$name" in
        "${DEB}_"*) rm -f "$CACHE/$name" ;;   # the official package itself: only the tampered one may be installed
        *) cp "$CACHE/$name" "$OUT/ros-debs/" ;;
    esac
done < "$OUT/install-prepare/uris.txt"
KEYS=$(mktemp -d)
DEPS=("$OUT"/ros-debs/*.deb)
echo "ROS dependencies in the test repository: ${#DEPS[@]}"
python3 "$HERE/tamper/tamper.py" repo "$TAMPERED" "${DEPS[@]}" --dir "$S4/repo" \
    --gnupghome "$KEYS/trusted" --uid "ros2-repro stage 4 test key" > /dev/null
python3 "$HERE/tamper/tamper.py" repo "$TAMPERED" "${DEPS[@]}" --dir "$S4/repo-untrusted" \
    --gnupghome "$KEYS/untrusted" --uid "ros2-repro stage 4 untrusted key" > /dev/null
rm -rf "$KEYS"
cp "$S4/repo/key.gpg" "$S4/trusted-key.gpg"
run install "$OUT/install-trusted" repo
run install "$OUT/install-untrusted" repo-untrusted

# 4. Verdicts
python3 "$HERE/tamper/tamper.py" verdict --case "$CASE" --official "$OFFICIAL" --ours "$OURS" \
    --tampered "$TAMPERED" --out "$OUT"
