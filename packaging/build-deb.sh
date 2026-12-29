#!/bin/sh
# Builds dist/linux-tv_VERSION_all.deb. Needs dpkg-deb, or Docker on other systems.
set -eu
cd "$(dirname "$0")/.."
if ! command -v dpkg-deb >/dev/null; then
  exec docker run --rm -v "$PWD":/app -w /app debian:trixie sh packaging/build-deb.sh
fi
version=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' src/linux_tv/__init__.py)
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
chmod 755 "$stage"

install -d "$stage/usr/share/linux-tv"
cp -R src/linux_tv "$stage/usr/share/linux-tv/"
find "$stage" -name __pycache__ -prune -exec rm -rf {} +
install -Dm755 packaging/linux-tv "$stage/usr/bin/linux-tv"
install -Dm755 packaging/linux-tv-autologin "$stage/usr/sbin/linux-tv-autologin"
install -Dm644 packaging/linux-tv.desktop "$stage/usr/share/wayland-sessions/linux-tv.desktop"
install -Dm644 packaging/copyright "$stage/usr/share/doc/linux-tv/copyright"
gzip -9nc packaging/changelog > "$stage/usr/share/doc/linux-tv/changelog.gz"
install -Dm755 packaging/prerm "$stage/DEBIAN/prerm"
find "$stage/usr" -type d -exec chmod 755 {} +
find "$stage/usr/share" -type f -exec chmod 644 {} +
cat > "$stage/DEBIAN/control" <<CONTROL
Package: linux-tv
Version: $version
Architecture: all
Maintainer: linux-tv-bigpicture <noreply@example.invalid>
Section: video
Priority: optional
Depends: python3 (>= 3.11), sway (>= 1.7), swaybg, playerctl, wireplumber, dbus-user-session
Suggests: google-chrome-stable
Homepage: https://github.com/evanrianto/linux-tv-bigpicture
Description: sofa-friendly launcher for streaming services
 Adds a TV session to the login screen. It shows your streaming services
 full screen, and one key returns to them from anywhere.
CONTROL
mkdir -p dist
dpkg-deb --root-owner-group --build "$stage" "dist/linux-tv_${version}_all.deb"
