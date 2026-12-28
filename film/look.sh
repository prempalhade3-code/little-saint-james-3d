#!/bin/zsh
# film/look.sh name shot ids... : contact sheet (start, middle, end)
cd "$(dirname "$0")/.."; n=$1; shift; ids=$(printf '"%s",' "$@")
python3 film/ctl.py -t 280 "await import('/film/shots.js?v='+Date.now());return [await look3('$n',[$ids]),errs]"
