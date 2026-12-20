#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
export HEBBIAN_NO_UPDATE_CHECK=1
if ! curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:8792/v1/robots >/dev/null 2>&1; then
  tools/arm serve > .arm-local/server.log 2>&1 &
  server=$!
  for i in {1..30}; do
    kill -0 "$server" 2>/dev/null || { tail .arm-local/server.log; exit 1; }
    if tools/arm state 2>/dev/null | grep -q '"robot":"jibnip"'; then break; fi
    sleep 1
  done
fi
tools/arm state | grep -q '"robot":"jibnip"' || { echo "Jibnip unavailable. Check the USB cable and .arm-local/server.log."; exit 1; }
if ! curl --noproxy '*' -fsS --max-time 2 http://127.0.0.1:8793/viewer/ >/dev/null 2>&1; then
  tools/arm viewer > .arm-local/viewer.log 2>&1 &
fi
echo "Jibnip is running. Keep this window open. Support and disable the arm before closing."
open "$PWD/robot.html"
exec .venv/bin/python tools/arm_screen.py --follow
