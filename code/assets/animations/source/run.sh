# bash run.sh <Tool|Klip ...> : buat ulang lalu periksa (sejajar)
python tool_clips.py "$@" | grep SALAH | cut -c1-190; for n in $(ls ../*.json | xargs -n1 basename | sed 's/.json//'); do for w in "$@"; do case $n in $w*) echo $n;; esac; done; done | sort -u | xargs -P 6 -n 2 python pose_check.py | grep -v "lulus$"
