# bash check_dd.sh [Klip...]  -> semua pemeriksa klip Dual Dagger, sejajar
N=${*:-"Idle Walk Sprint Slash1 Slash2 Slash3 CrosscutVault_v8 Pounce_v8"}
printf '%s\n' $N | xargs -P4 -I{} sh -c 'a=$(python pose_check.py DualDagger{} | grep -v "/2 lulus"); b=$(python dual_dagger_moves.py clash DualDagger{}; python dual_dagger_moves.py bahu {}); c=$(python ../stage/motion_check.py DualDagger{} | grep "RASA\|kepala"); printf "%s\n%s\n%s\n" "$a" "$b" "$c"'
