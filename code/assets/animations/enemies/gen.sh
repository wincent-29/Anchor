# Buat klip badan balok, 6 musuh sekaligus:  bash gen.sh [EnemyId ...]   (hanya yang perlu diperiksa yang dicetak)
export OPENBLAS_NUM_THREADS=1 FIT=2; E="$*"; [ -z "$E" ] && E="Drowned DrownedHarpooner BarnacledDrowned BarnacledHarpooner AbyssalDrowned AbyssalHarpooner TideWarden Pirate PirateGunner Marauder MarauderGunner Corsair CorsairGunner BroadsideCaptain"
echo $E | tr ' ' '\n' | xargs -P 6 -I{} python clips.py {} 2>&1 | grep -v "^ok" | sort
