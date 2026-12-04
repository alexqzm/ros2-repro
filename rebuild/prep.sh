#!/usr/bin/env bash
# Prepare the sources in a container (counterpart of the ROS build farm's binarypkg_create_task job).
# The farm runs get_sourcedeb.py (source package from building), append_build_timestamp.py (debchange
# with the current time) and create_binarydeb_task_generator.py (Build-Depends from the .dsc). Here: the
# source package of the same version from building or, if it is no longer there, a new one built from
# the debian/... tag of the release repository (like the sourcedeb job: gbp buildpackage -S). Instead of
# debchange, the same entry as in the official package (timestamped version and date) is prepended to
# debian/changelog. The preparation environment does not affect the binary package, so the Ubuntu
# packages here come from the current archive.
# Input: /io/env (variables), /io/entry.txt (changelog entry); /tmp/binarydeb is the build directory.
set -euo pipefail
export PS4='+ $(date -u +%T) '
set -x
. /io/env
export DEBIAN_FRONTEND=noninteractive LC_ALL=C.UTF-8

printf 'Acquire::Retries "8";\nAcquire::http::Timeout "60";\n' > /etc/apt/apt.conf.d/80retries
install -d /etc/apt/keyrings
install -m 644 /rebuild/keys/ros.gpg /etc/apt/keyrings/ros.gpg
echo "deb-src [signed-by=/etc/apt/keyrings/ros.gpg] $BUILDING_URL $CODENAME main" > /etc/apt/sources.list.d/building-src.list
apt-get update -q
apt-get install -q -y --no-install-recommends dpkg-dev python3

cd /tmp/binarydeb
if apt-get source --download-only --only-source "$DEB=$SRCVER"; then
    echo building > /io/source_from
else
    # the source package of this version is no longer in building: rebuild it like the farm's sourcedeb job
    echo gbp > /io/source_from
    # the package set of the farm's sourcedeb job (templates/release/deb/sourcepkg_task.Dockerfile.em
    # with the install_python3 and install_dh-python snippets),
    # minus the ROS Python modules that only its scripts need; with recommends, as on the farm
    apt-get install -q -y python3 dh-python debhelper dh-cargo dpkg dpkg-dev git git-buildpackage python3-yaml ca-certificates
    TAG="debian/${DEB}_${ROSVER}_${CODENAME}"
    git clone --branch "$TAG" --depth 1 --no-single-branch "$RELEASE_URL" /tmp/sources
    cd /tmp/sources
    git config user.email rebuild@localhost
    git config user.name rebuild
    extra=()
    tree=$(git config --file debian/gbp.conf git-buildpackage.upstream-tree || true)
    if [ "$tree" != tag ]; then
        extra+=("--git-upstream-tag=$(git config --file debian/gbp.conf git-buildpackage.upstream-branch)" --git-upstream-tree=tag)
    fi
    gbp buildpackage --git-ignore-new --git-ignore-branch -S -d -ui -us -uc \
        --lintian-opts --suppress-tags newer-standards-version "${extra[@]}"
    cp /tmp/"${DEB}_${SRCVER}".dsc /tmp/"${DEB}_"*.tar.* /tmp/binarydeb/
    cd /tmp/binarydeb
fi

DSC="${DEB}_${SRCVER}.dsc"
cp "$DSC" /io/
sha256sum "${DEB}_"* > /io/source.sha256
dpkg-source -x "$DSC"
SRCDIR=$(find . -mindepth 1 -maxdepth 1 -type d -name "${DEB}-*" -printf '%f\n')
test "$(echo "$SRCDIR" | wc -l)" = 1
echo "$SRCDIR" > /io/srcdir

# timestamped changelog entry, as in the official package
{ cat /io/entry.txt; echo; cat "$SRCDIR/debian/changelog"; } > /tmp/changelog
mv /tmp/changelog "$SRCDIR/debian/changelog"
test "$(cd "$SRCDIR" && dpkg-parsechangelog -S Version)" = "$VER"

# build dependencies as on the farm: the nocheck profile (run_package_tests: false in its configuration)
python3 /rebuild/builddeps.py "$DSC" nocheck > /io/builddeps.txt
grep -c "" /io/builddeps.txt
chown -R "$BUILD_UID:$BUILD_UID" /tmp/binarydeb
