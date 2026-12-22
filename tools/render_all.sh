#!/bin/bash
# tools/render_all.sh [out folder] [percent] [samples]: every shot of the longer film; the last one needs small copies of all the others
R="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"; O=${1:-$R/frames}; P=${2:-100}; S=${3:-30}; export FRAMES="$O"; r="bash $R/tools/render.sh $O $P $S"
python $R/tools/pictures.py code
$r 6 11 9 & $r 7 10 & $r 8 14 15 & $r 17 16 18 & wait
$r 12:0/2 & $r 12:1/2 & $r 13:0/2 & $r 13:1/2 & wait
python $R/tools/pictures.py wall "$O"
$r 19:0/4 & $r 19:1/4 & $r 19:2/4 & $r 19:3/4 & wait
ls $O/f*.png | wc -l; echo done
