# bash stage/run.sh <Klip>            rancangan/klip lama -> blend/<Archetype>/<Klip>.blend + ekspor + lembar + video + pemeriksaan
# bash stage/run.sh --quick <Klip>    sama, tanpa video (hanya bingkai untuk lembar): dipakai saat iterasi
# bash stage/run.sh --export <Klip>   sesudah .blend diubah tangan di Blender: ekspor, video, periksa (TIDAK membuat ulang)
# bash stage/run.sh --check <Klip>    buat + periksa tanpa gambar (paling cepat)
# bash stage/run.sh --blend <Klip>    hanya membuat .blend (menonton klip lama)
cd "$(dirname "$0")/.."; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; FF="${FFMPEG:-$LOCALAPPDATA/hermes/tools/ffmpeg-9.0.1-win32-x64/bin/ffmpeg.exe}"
mode=build; step=1; every=3
case "$1" in --export) mode=export; shift;; --blend) only=1; shift;; --quick) step=3; shift;; --check) step=0; shift;; esac; n="$1"; a=$(python source/weapons.py folder "$n" | tr -d '\r')   # a = archetype = nama folder
run() { "$B" --background --python-exit-code 1 --python stage/build.py -- "$@" 2>&1 | grep -E "EKSPOR|KUTUB|Error|error|Traceback|line "; }
if [ $mode = build ] && [ -f "stage/clips/$a/$n.py" ] && [ "blend/$a/$n.blend" -nt "$n.json" ] && [ -f "$n.json" ] && [ -z "$FORCE" ]; then echo "BERHENTI: blend/$a/$n.blend lebih baru dari ekspornya (mungkin diubah user). Pakai --export, atau FORCE=1 untuk menimpa."; exit 1; fi
run $mode "$n"; [ -n "$only" ] && exit; T=$(mktemp -d); W=$(cygpath -m "$T"); mkdir -p previews/sheets
F="fontfile='C\:/Windows/Fonts/arial.ttf':fontsize=40:fontcolor=yellow:box=1:boxcolor=black"
sheet() { run render "$n" "$W" $1 $step; "$FF" -v error -y -framerate $((60 / step)) -pattern_type sequence -start_number 0 -i "$W/$1_%04d.jpg" -vf "drawtext=text='%{pts\:flt}':$F,select='not(mod(n\,$((every / step))))',scale=320:-2,tile=6x5" -frames:v 1 "previews/sheets/${n}_$1.jpg"; }
# kamera dan pemeriksaan tidak saling bergantung, jadi jalan bersamaan
[ $step != 0 ] && for c in Pemain Samping Serong; do ( [ $step = 3 ] && every=3; if [ $step = 3 ]; then run render "$n" "$W" $c 3; i=0; for f in $(ls "$T" | grep "^${c}_"); do mv "$T/$f" "$T/s_${c}_$(printf %04d $i).jpg"; i=$((i + 1)); done; "$FF" -v error -y -framerate 20 -start_number 0 -i "$W/s_${c}_%04d.jpg" -vf "drawtext=text='%{pts\:flt}':$F,scale=320:-2,tile=6x5" -frames:v 1 "previews/sheets/${n}_$c.jpg"; else sheet $c; fi ) & done
python stage/motion_check.py "$n" > "$T/rasa.txt" 2>&1 &
case $n in CutlassLunge*|Magic*) ;; *) (cd source; python pose_check.py "$n") > "$T/cacat.txt" 2>&1 & ;; esac
wait; cat "$T/rasa.txt" "$T/cacat.txt" 2>/dev/null
# kecepatan asli 2x, lalu gerak lambat 4x. Kiri = kamera pemain, tengah = samping, kanan = depan serong
[ $step = 1 ] && "$FF" -v error -y -framerate 60 -start_number 0 -i "$W/Pemain_%04d.jpg" -framerate 60 -start_number 0 -i "$W/Samping_%04d.jpg" -framerate 60 -start_number 0 -i "$W/Serong_%04d.jpg" -filter_complex "[0][1][2]hstack=3,tpad=stop_mode=clone:stop=15,split=3[a][b][c];[c]setpts=4*PTS[s];[a][b][s]concat=n=3:v=1,fps=60,format=yuv420p" -c:v libx264 -crf 20 "previews/${n}_blender.mp4"
rm -rf "$T"
