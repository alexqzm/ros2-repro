#!/usr/bin/env bash
# Build the binary package in a container (counterpart of the ROS build farm's binarypkg_task job,
# template ros_buildfarm/templates/release/deb/binarypkg_task.Dockerfile.em and build_binarydeb.py).
# Installation order and environment follow the farm: locales, the buildfarm user, the ROS repository,
# python3, git python3-yaml, dh-python, ccache, RTI_NC_LICENSE_ACCEPTED=yes, then apt-src and the
# Build-Depends without pinned versions. Differences: the ROS repository is a snapshots.ros.org
# snapshot instead of building, and the Ubuntu packages come from snapshot.ubuntu.com at the time the
# official package was built.
#   PHASE=uris  only writes to /io/uris.txt the URLs of all packages that will be needed
#               (the host downloads them in parallel: snapshot.ubuntu.com is slow over one connection);
#   PHASE=build installs (from the prefetched cache) and builds.
# REPEAT=1 adds a second build from an untouched copy of the sources without ccache (determinism
#          check); if it differs from the first, two more builds follow with PYTHONHASHSEED=0.
set -euo pipefail
export PS4='+ $(date -u +%T) '
set -x
. /io/env
export DEBIAN_FRONTEND=noninteractive

# the ubuntu image has docker-clean, which deletes downloaded packages after every apt-get update or
# install and would wipe the prefetched cache; it does not affect the build output
rm -f /etc/apt/apt.conf.d/docker-clean
echo "APT::Snapshot \"$UBUNTU_SNAPSHOT\";" > /etc/apt/apt.conf.d/50snapshot
printf 'Acquire::Retries "8";\nAcquire::http::Timeout "60";\nAcquire::https::Timeout "60";\n' > /etc/apt/apt.conf.d/80retries
# snapshot.ubuntu.com is HTTPS only and the base image has no ca-certificates: apt uses the host's
# root certificates (mounted at /host-ca.crt), so that no package from outside the snapshot is installed
echo 'Acquire::https::CaInfo "/host-ca.crt";' > /etc/apt/apt.conf.d/81host-ca
# the package cache is shared by the phases and prefetched by the host; the farm clears it after each
# installation, which does not affect the build output
echo 'APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/82keep
install -d /etc/apt/keyrings
install -m 644 /rebuild/keys/ros-snapshots.gpg /etc/apt/keyrings/ros-snapshots.gpg
ROS_LIST="deb [signed-by=/etc/apt/keyrings/ros-snapshots.gpg] $ROS_SNAPSHOT_URL $CODENAME main"
FARM_PACKAGES="locales gnupg ca-certificates python3 git python3-yaml dh-python ccache"

if [ "$PHASE" = uris ]; then
    echo "$ROS_LIST" > /etc/apt/sources.list.d/buildfarm.list
    apt-get update -q
    # shellcheck disable=SC2046
    apt-get install -q -y --print-uris $FARM_PACKAGES $(cat /io/builddeps.txt) | grep "^'" > /io/uris.txt
    grep -c "" /io/uris.txt
    exit 0
fi

apt-get update -q && apt-get install -q -y locales
echo "en_US.UTF-8 UTF-8" >> /etc/locale.gen
locale-gen en_US.UTF-8
if id -nu "$BUILD_UID" >/dev/null 2>&1; then userdel -r "$(id -nu "$BUILD_UID")"; fi
useradd -u "$BUILD_UID" -l -m buildfarm
apt-get install -q -y gnupg ca-certificates
echo "$ROS_LIST" > /etc/apt/sources.list.d/buildfarm.list
apt-get update -q && apt-get install -q -y python3
apt-get install -q -y git python3-yaml
apt-get install -q -y dh-python
apt-get install -q -y ccache
# shellcheck disable=SC2046
apt-get install -q -y -o Debug::pkgProblemResolver=yes $(cat /io/builddeps.txt)
dpkg-query -W -f='${binary:Package}\t${Version}\n' | sort > /io/installed.tsv

SRCDIR=$(cat /io/srcdir)
cp -a "/tmp/binarydeb/$SRCDIR" /tmp/pristine

build() {   # $1: directory for the results, $2: extra environment variables
    runuser -u buildfarm -- env -i HOME=/home/buildfarm LANG=en_US.UTF-8 TZ="$BUILD_TZ" \
        PATH="/usr/lib/ccache:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin" \
        RTI_NC_LICENSE_ACCEPTED=yes DEB_BUILD_OPTIONS=nocheck DEB_BUILD_PROFILES=nocheck $2 \
        bash -c "cd /tmp/binarydeb/$SRCDIR && apt-src import $DEB --here --version $VER && dpkg-buildpackage -b -us -uc -Pnocheck"
    mkdir -p "$1"
    mv /tmp/binarydeb/*.deb /tmp/binarydeb/*.ddeb /tmp/binarydeb/*.buildinfo /tmp/binarydeb/*.changes "$1"/ 2>/dev/null || true
}

start=$(date +%s)
# FARM_ENV is empty except in stage 4, case T1, where it simulates a compromised farm (rebuild/tamper/)
build /io/run1 "${FARM_ENV:-}"
echo $(( $(date +%s) - start )) > /io/build_seconds
if [ "${REPEAT:-0}" = 1 ]; then
    rm -rf "/tmp/binarydeb/$SRCDIR"
    cp -a /tmp/pristine "/tmp/binarydeb/$SRCDIR"
    chown -R "$BUILD_UID:$BUILD_UID" "/tmp/binarydeb/$SRCDIR"
    build /io/run2 "CCACHE_DISABLE=1"
    # if the two builds differ, two more with a fixed PYTHONHASHSEED show whether the random set
    # iteration order in Python code generators is to blame
    if ! cmp -s /io/run1/"${DEB}_${VER}"_*.deb /io/run2/"${DEB}_${VER}"_*.deb; then
        for r in run3 run4; do
            rm -rf "/tmp/binarydeb/$SRCDIR"
            cp -a /tmp/pristine "/tmp/binarydeb/$SRCDIR"
            chown -R "$BUILD_UID:$BUILD_UID" "/tmp/binarydeb/$SRCDIR"
            build "/io/$r" "CCACHE_DISABLE=1 PYTHONHASHSEED=0"
        done
    fi
fi
chmod -R a+rwX /io
