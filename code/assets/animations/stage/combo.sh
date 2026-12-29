# bash stage/combo.sh <berkas.png> <Klip1> <Klip2> ...   combo satu tangan: bangun berurutan (tiap klip mulai dari klip sebelumnya), periksa bersamaan, lalu lembar kamera pemain & atas
cd "$(dirname "$0")/.."; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; out="$1"; shift
for n in "$@"; do "$B" --background --python-exit-code 1 --python stage/build.py -- build $n 2>&1 | grep -E "EKSPOR Cut|Error|Traceback|line "; done
(cd source; python pose_check.py "$@") & python stage/motion_check.py "$@" | grep -E "RASA|ayunan|busur|dada|kepala|torso" & wait
