#!/bin/sh
# Checks linux-tv-autologin against copies of each login screen's settings.
set -eu
tool=/app/packaging/linux-tv-autologin
LINUX_TV_ROOT=$(mktemp -d); export LINUX_TV_ROOT; cd "$LINUX_TV_ROOT"
mkdir -p etc/X11 etc/gdm3
use() { echo "/usr/sbin/$1" > etc/X11/default-display-manager; }

use sddm; $tool enable tv; grep -qx User=tv etc/sddm.conf.d/linux-tv.conf; $tool disable; test ! -e etc/sddm.conf.d/linux-tv.conf
use lightdm; $tool enable tv; grep -qx autologin-session=linux-tv etc/lightdm/lightdm.conf.d/90-linux-tv.conf; $tool disable; test ! -e etc/lightdm/lightdm.conf.d/90-linux-tv.conf

printf '[daemon]\n#  AutomaticLoginEnable = true\n\n[security]\n' > etc/gdm3/daemon.conf; cp etc/gdm3/daemon.conf before
use gdm3; $tool enable tv; $tool enable tv
test "$(grep -c '^AutomaticLogin=tv$' etc/gdm3/daemon.conf)" = 1
sed -n '/^\[daemon\]/,/^\[security\]/p' etc/gdm3/daemon.conf | grep -qx AutomaticLoginEnable=true
$tool disable; cmp before etc/gdm3/daemon.conf
echo 'AutomaticLogin=someone' >> etc/gdm3/daemon.conf; cp etc/gdm3/daemon.conf before
if $tool enable tv; then exit 1; fi; cmp before etc/gdm3/daemon.conf

use greetd; if $tool enable tv; then exit 1; fi
use sddm; if $tool enable nobody-here; then exit 1; fi
echo "autologin ok"
