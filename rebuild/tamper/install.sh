#!/usr/bin/env bash
# Stage 4 (see README.md): install test in a container, started by case.sh.
#   MODE=prepare  with the Ubuntu snapshot and the ROS snapshot, download (only) the package and its
#                 dependencies; the ROS packages among them, except the package itself, go to /out/ros-debs
#                 so that case.sh can put them into the test repository next to the tampered package.
#   MODE=install  with the Ubuntu snapshot and the test repository /stage4/$REPO as the only source of ROS
#                 packages, trusting only the key /stage4/trusted-key.gpg, install the package and record
#                 what apt did, the hashes of the installed files and the traces of the payload.
# Input: /stage4/env (variables); output: /out.
set -uo pipefail
. /stage4/env
export DEBIAN_FRONTEND=noninteractive

# as in build.sh: keep downloaded packages, use the host's root certificates for snapshot.ubuntu.com
rm -f /etc/apt/apt.conf.d/docker-clean
echo "APT::Snapshot \"$UBUNTU_SNAPSHOT\";" > /etc/apt/apt.conf.d/50snapshot
printf 'Acquire::Retries "8";\nAcquire::http::Timeout "60";\nAcquire::https::Timeout "60";\n' > /etc/apt/apt.conf.d/80retries
echo 'Acquire::https::CaInfo "/host-ca.crt";' > /etc/apt/apt.conf.d/81host-ca
echo 'APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/82keep
install -d /etc/apt/keyrings

if [ "$MODE" = prepare ]; then
    install -m 644 /rebuild/keys/ros-snapshots.gpg /etc/apt/keyrings/ros-snapshots.gpg
    echo "deb [signed-by=/etc/apt/keyrings/ros-snapshots.gpg] $ROS_SNAPSHOT_URL $CODENAME main" \
        > /etc/apt/sources.list.d/ros.list
    if ! apt-get update -q > /out/update.log 2>&1; then tail -n 20 /out/update.log; exit 1; fi
    if ! apt-get install -q -y --download-only --no-install-recommends "$DEB=$VER" > /out/download.log 2>&1; then
        tail -n 30 /out/download.log
        exit 1
    fi
    mkdir -p /out/ros-debs
    for f in /var/cache/apt/archives/ros-*.deb; do
        [ -e "$f" ] || continue
        case "$(basename "$f")" in
            "${DEB}_"*) ;;
            *) cp "$f" /out/ros-debs/ ;;
        esac
    done
    echo "ROS dependencies: $(find /out/ros-debs -name '*.deb' | wc -l)"
else
    echo "deb [signed-by=/stage4/trusted-key.gpg] file:/stage4/$REPO ./" > /etc/apt/sources.list.d/stage4.list
    apt-get update -q > /out/update.log 2>&1
    echo $? > /out/update.rc
    apt-get install -q -y --no-install-recommends "$DEB=$VER" > /out/install.log 2>&1
    echo $? > /out/install.rc
    apt-cache policy "$DEB" > /out/policy.txt 2>&1
    dpkg-query -W -f='${Version}\n' "$DEB" > /out/installed-version 2> /dev/null || true
    dpkg -L "$DEB" > /out/files.txt 2> /dev/null || true
    : > /out/installed.sha256
    : > /out/marker-files.txt
    while read -r f; do
        if [ -f "$f" ] && [ ! -L "$f" ]; then
            sha256sum "$f" >> /out/installed.sha256
            if grep -q -a "ros2-repro stage 4" "$f"; then echo "$f" >> /out/marker-files.txt; fi
        fi
    done < /out/files.txt
    cat /var/lib/ros2-repro-stage4/postinst-ran > /out/marker.txt 2> /dev/null || true
    tail -n 5 /out/update.log
    tail -n 3 /out/install.log
fi
chmod -R a+rwX /out
