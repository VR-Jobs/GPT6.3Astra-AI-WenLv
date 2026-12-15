#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
clang++ -std=c++17 -O3 -ffast-math -pthread film.cpp $(pkg-config --cflags --libs cairo cairo-ft freetype2) -o render
python3 cues.py
[ -f Yunnan.wav ] || python3 score.py
IN=(-v error -y -f rawvideo -pixel_format bgr0 -video_size 1920x1080 -framerate 30 -i pipe:0)
VIDEO=(-map 0:v:0 -filter_threads 3 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 7 -preset medium -b:v 4270k -g 90 -force_key_frames "$(awk -F "\t" '{ printf "%s%.6f",(NR==1?"":","), $1/30 }' shots.tsv)" -passlogfile ../YunFilmPass)
./render | ffmpeg "${IN[@]}" "${VIDEO[@]}" -pass 1 -an -f null /dev/null
./render | ffmpeg "${IN[@]}" -i Yunnan.wav -f ffmetadata -i chapters.txt -map_chapters 2 "${VIDEO[@]}" -pass 2 -map 1:a:0 -c:a aac -b:a 256k -ar 48000 -af 'volume=-3.3dB' -metadata title="这里是云南 | YUNNAN · 3 MIN" -metadata comment="AI 概念画面与程序动画 · 16 个州市 · 129 个县级行政区" -movflags +faststart ../Yunnan-view.mp4
