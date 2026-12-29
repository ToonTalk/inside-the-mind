#!/bin/bash
# tools/web.sh: smaller copies of both films for the web page, with captions (GitHub takes no file over 100 MB); tools/ask.py makes them from the pictures, with the address on the last screen
cd "$(dirname "$0")/.." && mkdir -p film/stills; FF=$(python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())")
python tools/ask.py web
"$FF" -hide_banner -loglevel error -y -i out/inside-the-mind-extended.srt film/inside-the-mind.vtt; "$FF" -hide_banner -loglevel error -y -i out/inside-the-mind-one-minute.srt film/inside-the-mind-one-minute.vtt
ls -la film
