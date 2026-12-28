#!/bin/bash
set -euo pipefail
cd /workspace/outputs/02_physics_trajectory
for t in original baseline edited; do
  test "$(find "$t" -name 'frame_*.png' | wc -l)" = 90
  ffmpeg -y -loglevel error -framerate 30 -start_number 1 -i "$t/frame_%06d.png" -frames:v 90 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart "$t.mp4"
done
labels="[0:v]pad=iw:ih+80:0:80:color=0x111827,drawtext=text='Original  /  VideoCoS':fontsize=38:x=36:y=20:fontcolor=white[a];"
labels+="[1:v]pad=iw:ih+80:0:80:color=0x103d40,drawtext=text='A  /  Restitution 0.75':fontsize=38:x=36:y=20:fontcolor=white[b];"
labels+="[2:v]pad=iw:ih+80:0:80:color=0x572815,drawtext=text='B  /  Restitution 0.05':fontsize=38:x=36:y=20:fontcolor=white[c];"
ffmpeg -y -loglevel error -i original.mp4 -i baseline.mp4 -i edited.mp4 -filter_complex "${labels}[a][b][c]hstack=inputs=3" -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart comparison.mp4
ffmpeg -y -loglevel error -i comparison.mp4 -vf "select=eq(n\,56),scale=1920:-2" -frames:v 1 frame57.png
ffmpeg -y -loglevel error -i comparison.mp4 -vf 'trim=start_frame=44:end_frame=66,setpts=6*(PTS-STARTPTS),scale=1920:-2' -r 30 -c:v libx264 -crf 16 -pix_fmt yuv420p -movflags +faststart slow_motion.mp4
for f in original baseline edited comparison; do
  echo "$f"
  ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,r_frame_rate,duration,nb_read_frames -of csv=p=0 "$f.mp4"
done
