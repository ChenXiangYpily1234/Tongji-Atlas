#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.work"
credits="3D exterior reconstruction | Map © OpenStreetMap contributors (ODbL) https://www.openstreetmap.org/copyright | HDRI and textures from Poly Haven (CC0) https://polyhaven.com | 湖风 · Original instrumental with Salamander Grand Piano by Alexander Holm (CC BY 3.0) https://creativecommons.org/licenses/by/3.0/ sampled, arranged and mixed for this film."
ffmpeg -nostdin -hide_banner -v error -xerror -y -stats_period 3 -progress 合成.txt -i 校园.mov -framerate 30 -i title.png -i ../湖风.wav \
 -filter_complex_threads 6 -filter_complex "[0:v]format=yuv420p10le[seq];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p10le,loop=loop=95:size=1:start=0,setpts=N/(30*TB),fade=t=in:s=0:n=18:alpha=1,setpts=PTS+61/TB[card];[seq][card]overlay=0:0:format=yuv420p10:eof_action=pass:shortest=1,fade=t=out:s=1901:n=18,format=p010le[end]" \
 -map '[end]' -map 2:a:0 -t 64 -c:v hevc_videotoolbox -profile:v main10 -b:v 76M -g 60 -tag:v hvc1 \
 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -bsf:v hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
 -c:a aac -b:a 288k -ar 48000 -metadata title="嘉园湖风 · 同济大学嘉定校区" -metadata comment="$credits" -movflags +faststart+write_colr 完成.mp4
ffmpeg -nostdin -v error -xerror -y -i 完成.mp4 -map 0:v -map 0:a -c copy -tag:v hvc1 \
 -bsf:v hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -movflags +faststart+write_colr 校色.mp4
mv 校色.mp4 '../嘉园湖风·同济大学嘉定校区.mp4'
