#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.work"
./render 3840 4 1 0 1920 2>渲染.log | ffmpeg -hide_banner -v error -xerror -nostdin -y -stats_period 4 -progress 进度.txt -f rawvideo -s 3840x2160 -r 30 -pix_fmt rgba -i - \
  -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv422p10le' -color_primaries bt709 -colorspace bt709 -color_trc bt709 -c:v prores_videotoolbox -profile:v 2 -an 校园.mov
test "$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 校园.mov)" = "1920"
bash ../制作源码/合成.sh
