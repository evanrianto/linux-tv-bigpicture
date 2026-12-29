ARG RELEASE=trixie
FROM debian:${RELEASE}
RUN apt-get update && apt-get install -y --no-install-recommends \
  sway swaybg python3 chromium playerctl dbus dbus-user-session grim wtype jq curl procps \
  fonts-liberation libgl1-mesa-dri wireplumber pipewire pipewire-pulse mpv \
  shellcheck lintian dpkg-dev ffmpeg && rm -rf /var/lib/apt/lists/*
RUN useradd -m -u 1000 tv
RUN ffmpeg -loglevel error -f lavfi -i testsrc=size=640x360:rate=10 -f lavfi -i sine=frequency=300 -t 30 \
  -c:v libvpx -c:a libvorbis /srv/v.webm
ARG CHROME=
RUN [ -z "$CHROME" ] || { curl -sfLo /tmp/chrome.deb \
  "https://dl.google.com/linux/direct/google-chrome-stable_current_$(dpkg --print-architecture).deb" \
  && apt-get update && apt-get install -y --no-install-recommends /tmp/chrome.deb && rm /tmp/chrome.deb; }
