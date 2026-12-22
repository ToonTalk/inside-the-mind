#!/bin/bash
# tools/render.sh <out folder> <percent> <samples> [shots...]: render whole shots, skipping frames already there
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; R="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"
out=$1; pc=$2; sa=$3; shift 3; mkdir -p "$out"
for j in "$@"; do s=${j%%:*}; p=${j#*:}; [ "$p" = "$j" ] && p=0/1
"$B" -b --factory-startup --python-exit-code 1 --python $R/tools/film.py -- --shot $s --part $p --percent $pc --samples $sa --out "$out" > "$out/log_${s}_${p%/*}.txt" 2>&1; echo "shot $j exit $?"; done
