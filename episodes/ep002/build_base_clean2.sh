#!/bin/bash
# Ep 2 base footage timed to the VO (51 s), car shots replaced by the cleaned versions (clean_bg2.py), plus a small fixed tilt/shift touch-up on the hand-held shots.
# Usage: build_base_clean.sh <uploads_dir> <clean_dir> <out.mp4>
U="$1"; C="$2"; OUT="$3"
S33="$U/6a663a47-IMG_3833.mov"; S36="$U/96d6c0f2-IMG_3836.mp4"; S37="$U/ecd2b64b-IMG_3837.mp4"; S38="$U/c98b5ef0-IMG_3838.mp4"
V="scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p"
A="aresample=48000,aformat=channel_layouts=stereo"
ffmpeg -v error -y \
 -ss 0 -t 6.45 -i "$S37" -ss 0.3 -t 4.4 -i "$S33" -i "$C/c36.mp4" -i "$C/c37.mp4" -i "$C/c38.mp4" \
 -ss 0.8 -t 5.75 -i "$S36" -ss 3.5 -t 8.4 -i "$S37" -ss 0 -t 20.5 -i "$S38" \
 -filter_complex "
 [0:v]$V,boxblur=24:2,eq=brightness=-0.12,setpts=PTS-STARTPTS[v0];
 [1:v]$V,split[s1][s2];[s2]crop=1080:600:0:1320,boxblur=14:2[gl];[s1][gl]overlay=0:1320,setpts=PTS-STARTPTS[v1];
 [2:v]rotate=4*PI/180:c=black,scale=1274:2266,crop=1080:1920:52:173,$V,trim=0:5.75,setpts=PTS-STARTPTS[v2];[3:v]rotate=3*PI/180:c=black,scale=1199:2131,crop=1080:1920:60:105,$V,trim=0:8.4,setpts=PTS-STARTPTS[v3];
 [4:v]setpts=(PTS-STARTPTS)*26.0/20.5,$V,trim=0:26.0,setpts=PTS-STARTPTS[v4];
 [0:a]$A,asetpts=PTS-STARTPTS[a0];[1:a]$A,asetpts=PTS-STARTPTS[a1];[5:a]$A,asetpts=PTS-STARTPTS[a2];
 [6:a]$A,asetpts=PTS-STARTPTS[a3];[7:a]$A,atempo=0.7885,apad,atrim=0:26.0,asetpts=PTS-STARTPTS[a4];
 [v0][a0][v1][a1][v2][a2][v3][a3][v4][a4]concat=n=5:v=1:a=1[v][a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$OUT"
