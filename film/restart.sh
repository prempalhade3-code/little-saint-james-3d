#!/bin/zsh
# restarts only the film server and film browser started from this folder
cd "$(dirname "$0")/.."; for f in chrome server; do [ -f film/work/$f.pid ] && kill $(cat film/work/$f.pid) 2>/dev/null; done; sleep 2
python3 film/server.py > film/work/server.log 2>&1 & echo $! > film/work/server.pid; sleep 1
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --user-data-dir="$PWD/film/work/chrome" --no-first-run --no-default-browser-check --use-angle=metal --enable-gpu --ignore-gpu-blocklist --disable-background-timer-throttling --disable-renderer-backgrounding --mute-audio --js-flags=--expose-gc --window-size=1280,720 http://127.0.0.1:8130/ > film/work/chrome.log 2>&1 & echo $! > film/work/chrome.pid
python3 film/ctl.py -t 100 'while(!window.ready)await new Promise(r=>setTimeout(r,200));return {ready:1,errs}'
