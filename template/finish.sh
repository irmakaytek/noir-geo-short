#!/bin/bash
# finish.sh <name> [voice.mp3]  -> out/<name>.mp4 (24 fps, H.264 CRF17 picture, -14 LUFS target, <= -1 dBFS true peak)
set -e
NAME=${1:-ch1}; VOICE=${2:--}
python3 mix.py "$VOICE" work/music.wav work/sfx.wav work/mix.wav > work/mix.log
enc() {
  ffmpeg -y -loglevel error -i out/picture.mp4 -i work/mix.wav \
    -filter:a "loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.79:level=false,volume=${1}dB,aresample=48000" \
    -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart "out/$NAME.mp4"
}
tp() { ffmpeg -i "out/$NAME.mp4" -af ebur128=peak=true -f null - 2>&1 | grep -E "Peak:" | tail -1 | awk '{print $2}'; }
enc 0; P=$(tp)
G=$(python3 -c "p=float('$P'); print(round(min(0,-1.2-p),2))")
if [ "$G" != "0" ] && [ "$G" != "0.0" ]; then enc "$G"; P=$(tp); fi
ffmpeg -y -loglevel error -i "out/$NAME.mp4" -vf "fps=1/5,scale=480:270,tile=4x4" -frames:v 1 out/qa_sheet.jpg
cat work/mix.log; echo "true peak ${P} dBFS (trim ${G} dB)"; echo "done out/$NAME.mp4"
