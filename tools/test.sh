#!/bin/bash
# tools/test.sh <shot> <frames> [percent] [samples]: render a few test frames of one shot
R="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"; SCR="$R/test-frames"; mkdir -p "$SCR"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python-exit-code 1 --python "$R/tools/film.py" -- --shot $1 --frames $2 --percent ${3:-50} --samples ${4:-24} --out "$SCR" > "$SCR/log$1.txt" 2>&1
echo "shot $1 exit $?"; grep -E "Error|error|Traceback|FRAME|built|baked|line [0-9]+" "$SCR/log$1.txt" | tail -14
