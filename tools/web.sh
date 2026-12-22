#!/bin/bash
# tools/web.sh: smaller copies of both films for the web page, with captions (GitHub takes no file over 100 MB), and the stills the page shows
cd "$(dirname "$0")/.." && mkdir -p film/stills; FF=$(python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"); L=$(python -c "import sys; sys.path.insert(0, 'tools'); import timing as T; print('%.2f' % (T.LENGTH - 1.1))"); D=$(python -c "import sys; sys.path.insert(0, 'tools'); import timing as T; print('%.3f' % T.LENGTH)"); X="-c:v libx264 -preset slow -crf 24 -tune film -threads 6 -movflags +faststart"
"$FF" -hide_banner -loglevel error -y -framerate 24 -i frames/f%04d.png -i out/inside-the-mind-extended.mp4 -map 0:v -map 1:a -map 1:s -map_metadata 1 -map_chapters 1 -vf "vignette=angle=0.42,noise=alls=1:allf=t,fade=t=in:st=0:d=0.9,fade=t=out:st=$L:d=1.1,format=yuv420p" $X -c:a copy -c:s copy -t $D film/inside-the-mind.mp4
"$FF" -hide_banner -loglevel error -y -i out/inside-the-mind.mp4 -map 0 -map -0:d? $X -c:a copy -c:s copy film/inside-the-mind-one-minute.mp4
"$FF" -hide_banner -loglevel error -y -i out/inside-the-mind-extended.srt film/inside-the-mind.vtt; "$FF" -hide_banner -loglevel error -y -i out/inside-the-mind-one-minute.srt film/inside-the-mind-one-minute.vtt
ls -la film
