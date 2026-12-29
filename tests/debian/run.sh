#!/bin/sh
# Runs every scenario in its own Debian container, four at a time.
# Usage: [RELEASE=bookworm] [CHROME=1] tests/debian/run.sh [scenario...]
# Screenshots and logs go to dist/test.
cd "$(dirname "$0")/../.." || exit 1
export RELEASE="${RELEASE:-trixie}" CHROME="${CHROME:-}"
out=dist/test/$RELEASE${CHROME:+-chrome}
image=linux-tv-test:$RELEASE${CHROME:+-chrome}

if [ "$1" = --one ]; then
  log=$out/$2.log
  rm -f "$out/$2"-*.png
  docker run --rm -e RELEASE="$RELEASE" --shm-size=512m -v "$PWD":/app:ro -v "$PWD/$out":/out "$image" \
    timeout 120 sh /app/tests/debian/start.sh "$2" > "$log" 2>&1
  status=$?
  printf '== %s (exit %s)\n%s\n' "$2" "$status" "$(grep -E '^(ok|FAIL|     on|Traceback|[A-Za-z]*Error)' "$log")"
  exit "$status"
fi

mkdir -p "$out"
docker build -q --build-arg RELEASE="$RELEASE" --build-arg CHROME="$CHROME" -t "$image" tests/debian >/dev/null || exit 1
[ $# -gt 0 ] || set -- no_flash going_home keyboard_lock switching extra_windows background crashes settings sign_in reopening leaving
printf '%s\n' "$@" | xargs -P 4 -n 1 tests/debian/run.sh --one
