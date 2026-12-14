FROM docker.io/library/ubuntu@sha256:b7521181b30c566b297c6b60a0a59124213353c05552c67c76285ffef2866486 AS runtime

RUN --mount=type=secret,id=ubuntu_ca,required=true,mode=0444 <<'INSTALL'
set -eu
export DEBIAN_FRONTEND=noninteractive LC_ALL=C
cat >/tmp/oci390.sources <<'SOURCES'
Types: deb
URIs: https://snapshot.ubuntu.com/ubuntu/20261214T090000Z/
Suites: noble noble-updates noble-security
Components: main universe
Architectures: amd64
Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg
SOURCES
snapshot_apt() {
    apt-get -o Dir::Etc::sourcelist=/tmp/oci390.sources -o Dir::Etc::sourceparts=- \
        -o Acquire::Retries=0 -o Acquire::https::Timeout=15 \
        -o Acquire::https::CAInfo=/run/secrets/ubuntu_ca "$@"
}
snapshot_apt update --error-on=any
snapshot_apt install -y --no-install-recommends \
    fontconfig fonts-dejavu-core libdbus-1-3 libegl1 libegl-mesa0 libgbm1 \
    libgl1 libgl1-mesa-dri libglib2.0-0t64 libglx-mesa0 libopengl0 libsm6 \
    libx11-xcb1 libxcb-cursor0 libxcb-icccm4 libxcb-image0 libxcb-keysyms1 \
    libxcb-render-util0 libxcb-xinerama0 libxi6 libxkbcommon-x11-0 libxtst6 mesa-utils
install -d -m 0755 /opt/oci390
dpkg-query -W -f='${binary:Package}\t${Version}\t${source:Package}\t${source:Version}\n' \
    > /opt/oci390/os-packages.txt
(
    cd /var/lib/apt/lists
    for suite in noble noble-updates noble-security; do
        release="snapshot.ubuntu.com_ubuntu_20261214T090000Z_dists_${suite}_InRelease"
        test -s "$release"
        sha256sum "$release"
    done
    sha256sum /usr/share/keyrings/ubuntu-archive-keyring.gpg
) > /opt/oci390/archive-sha256.txt
rm -f /tmp/oci390.sources
rm -rf /var/lib/apt/lists
INSTALL

FROM runtime AS unpack
RUN install -d -m 0700 -o 10001 -g 10001 /extract
WORKDIR /extract
USER 10001:10001
RUN --network=none --mount=type=bind,source=FreeCAD.AppImage,target=/tmp/FreeCAD.AppImage <<'EXTRACT'
set -eu
test "$(stat -c %s /tmp/FreeCAD.AppImage)" = 820812280
printf '%s  %s\n' \
    f6dc6ba676e5ac96a565ebc8d657232f94c6158e85b4352141bd1a46f6b43434 \
    /tmp/FreeCAD.AppImage | sha256sum --check --strict -
/tmp/FreeCAD.AppImage --appimage-extract >/dev/null
test -x squashfs-root/AppRun
test -s squashfs-root/packages.txt
EXTRACT

FROM runtime
COPY --from=unpack --chown=0:0 /extract/squashfs-root /opt/freecad
USER 10001:10001
