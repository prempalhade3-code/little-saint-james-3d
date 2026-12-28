#!/bin/zsh
# film/strip.sh movie out.jpg fps cols width [start dur]
ffmpeg -v error -y ${6:+-ss} ${6} ${7:+-t} ${7} -i $1 -an -vf "fps=$3,scale=$5:-2,tile=$4x$8" -frames:v 1 -q:v 3 -update 1 $2
