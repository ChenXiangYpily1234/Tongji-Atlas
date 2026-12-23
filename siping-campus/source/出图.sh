#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.work"
./render 3840 4 2 0 1560 2>render.log | ffmpeg -nostdin -v error -xerror -y -stats_period 3 -progress progress.txt \
  -f rawvideo -s 3840x2160 -r 30 -pix_fmt rgba -i - -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le' \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v prores_videotoolbox -profile:v 2 -an shot.mov
test "$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 shot.mov)" = "1560"
