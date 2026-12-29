#!/bin/sh
# Runs inside the container as root: starts the session on a virtual screen, then the test.
mkdir -p /run/user/1000 /out && chown tv /run/user/1000 /out && chmod 700 /run/user/1000
# containers don't allow the browser's sandbox
browser=$(command -v google-chrome-stable || echo chromium)
printf '#!/bin/sh\nexec '"$browser"' --no-sandbox --disable-gpu "$@"\n' > /usr/local/bin/google-chrome-stable
printf '#!/bin/sh\necho "$@" >> /tmp/systemctl\n' > /usr/local/bin/systemctl
chmod +x /usr/local/bin/*
exec setpriv --reuid=1000 --regid=1000 --clear-groups env HOME=/home/tv USER=tv XDG_RUNTIME_DIR=/run/user/1000 \
  WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1 dbus-run-session -- sh -c '
  cd /home/tv; mkdir -p .config/linux-tv; cp /app/tests/debian/settings.toml .config/linux-tv/
  python3 /app/tests/debian/sites.py & 
  PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1 python3 -m linux_tv session > /tmp/session.log 2>&1 &
  python3 /app/tests/debian/session_test.py "$1"' sh "$1"
