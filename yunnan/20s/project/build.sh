#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
clang++ -std=c++17 -O3 -ffast-math -pthread film.cpp $(pkg-config --cflags --libs cairo cairo-ft freetype2) -o render
IN=(-v error -y -f rawvideo -pixel_format bgr0 -video_size 1920x1080 -framerate 30 -i pipe:0)
if [ "${1:-}" = board ]; then
 ./render board | ffmpeg "${IN[@]}" -vf "scale=416:234:flags=lanczos,tile=4x10:padding=3:color=0x191916" -frames:v 1 -q:v 2 ../board.jpg
 exit 0
fi
[ -f Yunnan.wav ] || python3 score.py
./render | ffmpeg "${IN[@]}" -i Yunnan.wav -map 0:v:0 -map 1:a:0 -filter_threads 3 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -threads 6 -preset fast -crf 15 -g 90 -force_key_frames "0,1.4,2.466667,3.466667,16.1,17.866667" -c:a aac -b:a 256k -ar 48000 -af 'volume=-4.3dB' -metadata title="这里是云南 | YUNNAN" -movflags +faststart ../Yunnan.mp4
