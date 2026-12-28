#!/bin/zsh
# joins the rendered shots on the beat, adds the black tail and score, writes the master and the upload version
set -e; cd "$(dirname "$0")"; ORDER=($(grep -o "ORDER='[^']*'" shots.js | cut -d"'" -f2)); : > work/list.txt; for s in $ORDER; do echo "file '../shots/$s.mov'" >> work/list.txt; done
T=67.5; BT="-colorspace bt709 -color_primaries bt709 -color_trc bt709"
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -i score.wav -filter_complex "[0:v]setpts=N/60/TB,tpad=stop_mode=add:stop_duration=3:color=black,trim=duration=$T,fps=60[v]" -map "[v]" -map 1:a -t $T -c:v hevc_videotoolbox -profile:v main10 -pix_fmt p010le -b:v 110M ${=BT} -tag:v hvc1 -c:a aac_at -b:a 320k -ar 48000 -movflags +faststart -map_metadata -1 "island-film-4K60-master.mp4"
ffmpeg -v error -y -i island-film-4K60-master.mp4 -c:v libx264 -preset medium -profile:v high -level 5.2 -pix_fmt yuv420p -crf 18 -maxrate 24M -bufsize 36M -g 60 ${=BT} -c:a copy -movflags +faststart -map_metadata -1 "island-film-4K60-X.mp4"
ffmpeg -v error -y -i island-film-4K60-master.mp4 -vf scale=1920:1080:flags=lanczos -c:v libx264 -preset medium -profile:v high -level 4.2 -pix_fmt yuv420p -crf 17 -maxrate 16M -bufsize 24M -g 60 ${=BT} -c:a copy -movflags +faststart -map_metadata -1 "island-film-1080p60-X.mp4"
ls -la *.mp4
