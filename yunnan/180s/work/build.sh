#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
clang++ -std=c++17 -O3 -ffast-math -pthread film.cpp $(pkg-config --cflags --libs cairo cairo-ft freetype2) -o render
IN=(-v error -y -f rawvideo -pixel_format bgr0 -video_size 1920x1080 -framerate 30 -i pipe:0)
if [ "${1:-}" = board ]; then
 ./render board | ffmpeg "${IN[@]}" -vf "scale=320:180:flags=lanczos,tile=8x19:padding=3:color=0x191916" -frames:v 1 -q:v 2 ../board.jpg
 exit 0
fi
python3 cues.py
[ -f Yunnan.wav ] || python3 score.py
./render | ffmpeg "${IN[@]}" -i Yunnan.wav -f ffmetadata -i chapters.txt -map_chapters 2 -map 0:v:0 -map 1:a:0 -filter_threads 3 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 6 -preset fast -crf 17 -g 90 -force_key_frames "$(awk -F "\t" '{ printf "%s%.6f",(NR==1?"":","), $1/30 }' shots.tsv)" -c:a aac -b:a 256k -ar 48000 -af 'volume=-3.3dB' -metadata title="这里是云南 | YUNNAN · 3 MIN" -metadata comment="AI 概念画面与程序动画 · 16 个州市 · 129 个县级行政区" -movflags +faststart ../Yunnan180.mp4
