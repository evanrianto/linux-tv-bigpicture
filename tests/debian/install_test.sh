#!/bin/sh
# Installs the package on a clean Debian, checks it, and removes it again.
# Usage: tests/debian/install_test.sh trixie|bookworm    (build the package first)
cd "$(dirname "$0")/../.." || exit 1
docker run --rm -v "$PWD/dist":/d:ro "debian:$1" sh -ec '
  exec 2>&1
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends /d/linux-tv_*_all.deb >/tmp/log || { tail /tmp/log; exit 1; }
  linux-tv --version
  linux-tv check || true
  test -f ~/.config/linux-tv/settings.toml
  sway --version
  # sway itself reads the config the session writes, and must accept every line
  mkdir -p /tmp/run; chmod 700 /tmp/run
  cd /usr/share/linux-tv
  python3 -c "from linux_tv.__main__ import sway_config; print(sway_config((\"Super_L\", \"XF86HomePage\"), \"true\"))" > /tmp/config
  useradd -m tv; chown tv /tmp/run
  su tv -c "XDG_RUNTIME_DIR=/tmp/run WLR_BACKENDS=headless WLR_RENDERER=pixman sway --validate --config /tmp/config"
  apt-get remove -y -qq linux-tv >/dev/null
  test ! -e /usr/bin/linux-tv && test ! -e /usr/share/wayland-sessions/linux-tv.desktop
  echo "install ok on $(. /etc/os-release; echo $PRETTY_NAME)"'
