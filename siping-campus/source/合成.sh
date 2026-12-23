#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.work"
music_credits="Campus map © OpenStreetMap contributors (ODbL) https://www.openstreetmap.org/copyright | Stone monument in the supplied scene, adapted from 1821427398 https://sketchfab.com/3d-models/ef18c25e1e094cf99e2b377ad7377d05 (CC BY 4.0) https://creativecommons.org/licenses/by/4.0/ | Salamander Grand Piano samples by Alexander Holm (CC BY 3.0) https://creativecommons.org/licenses/by/3.0/ arranged and mixed for this film. | HDRI and surface maps from Poly Haven (CC0) https://polyhaven.com/ | Reconstructed campus, CG animation."
credits="${music_credits/Salamander*for this film. | /}"
ffmpeg -hide_banner -nostdin -y -v error -xerror -stats_period 3 -progress mux.txt \
  -i shot.mov -framerate 30 -i title.png -i 环境声.wav \
  -filter_complex_threads 5 -filter_complex "[0:v]format=yuv420p10le[seq];[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva420p10le,loop=loop=90:size=1:start=0,setpts=N/(30*TB),fade=t=in:s=0:n=15:alpha=1,setpts=PTS+49.5/TB[card];[seq][card]overlay=0:0:format=yuv420p10:eof_action=pass:shortest=1,fade=t=out:s=1542:n=17,format=p010le[end]" \
  -map '[end]' -map 2:a:0 -t 52 -c:v hevc_videotoolbox -profile:v main10 -b:v 78M -g 60 -tag:v hvc1 \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -bsf:v hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -c:a aac -b:a 288k -ar 48000 -metadata title="同济春信 · 晴光版 · 52 秒 · 环境声" -metadata comment="$credits" \
  -movflags +faststart+write_colr graded.mp4
ffmpeg -nostdin -v error -xerror -y -i graded.mp4 -map 0:v -map 0:a -c copy -tag:v hvc1 \
  -bsf:v hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -movflags +faststart+write_colr final.mp4
ffmpeg -nostdin -v error -xerror -y -i final.mp4 -i 晴风.wav -map 0:v -map 1:a -c:v copy -tag:v hvc1 \
  -c:a aac -b:a 288k -ar 48000 -t 52 -metadata title="同济春信 · 晴光版 · 52 秒 · 晴风配乐" -metadata comment="$music_credits" \
  -movflags +faststart+write_colr music.mp4
