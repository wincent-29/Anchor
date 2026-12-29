# bash stage/batch.sh <Klip>[,<Klip lanjutan>...] ...   tiap argumen = satu rantai (urut combo); maks 2 rantai bersamaan (tanpa render, RAM kecil), dengan kunci render bersama
cd "$(dirname "$0")/.."; L=../../build/render.lock; mkdir -p ../../build; until mkdir $L 2>/dev/null; do sleep 2; done; trap "rmdir $L" EXIT
one() { for n in ${1//,/ }; do "${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" --background --python-exit-code 1 --python stage/build.py -- build "$n" 2>&1 | grep -E "Error|line |EKSPOR $n|biaya [2-9]|biaya [0-9][0-9]" | sed "s/^/$n: /"; done; }
for c in "$@"; do one "$c" & while [ $(jobs -r | wc -l) -ge 2 ]; do wait -n; done; done; wait
