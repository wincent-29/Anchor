# Data rig <Spesies>_<d>.json -> skrip Luau siap jalan (data + generators/EnemyRigs.luau).  python enemy_luau.py Skeleton|Drowned|Pirate d1 d2 d3 d4 > keluaran.luau
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENEMIES = dict(Skeleton=dict(d1=dict(Skeleton='RustyCutlass', SkeletonGunner='OldCrossbow'), d2=dict(ArmoredSkeleton='IronHalberd', ArmoredSkeletonGunner='SteelCrossbow'), d3=dict(FogCaptain='OfficerSabre', FogCaptainArbalest='NavalArbalest'), d4=dict(BoneWarden='GlowingClaymore')),
    Drowned=dict(d1=dict(Drowned='SmallAnchor', DrownedHarpooner='WoodHarpoon'), d2=dict(BarnacledDrowned='BollardMaul', BarnacledHarpooner='IronHarpoon'), d3=dict(AbyssalDrowned='AnchorScythe', AbyssalHarpooner='BrassTrident'), d4=dict(TideWarden='SawfishGreatsword')),
    Pirate=dict(d1=dict(Pirate='DeckhandCutlass', PirateGunner='DeckhandPistol'), d2=dict(Marauder='TwinBoardingAxes', MarauderGunner='MarauderBlunderbuss'), d3=dict(Corsair='CorsairRapier', CorsairGunner='CorsairPistols'), d4=dict(BroadsideCaptain='BroadsideLance')))
SPECIES = sys.argv[1]
f = lambda a: ','.join(f'{x:.5g}' for x in a); v = lambda a: f'Vector3.new({f(a)})'
sys.stdout.reconfigure(encoding='utf8', newline='\n'); print(f'local SPECIES = "{SPECIES}"\nlocal DATA = {{')
for t in sys.argv[2:]:
    d = json.load(open(f'{HERE}/../{SPECIES}_{t}.json'))
    print(f'{{tier="{t}",k={d["k"]:.6f},root={v(d["root"])},grip={v(d["grip"])},enemies={{' + ','.join(f'{a}="{b}"' for a, b in ENEMIES[SPECIES][t].items()) + '},meshes={' + ','.join(f'{n}={{size={v(m["size"])},center={v(m["center"])}}}' for n, m in d['meshes'].items()) + '},')
    print('joints={' + ','.join(f'{p}={{"{j}","{q}",{v(a)}}}' for p, (j, q, a) in d['joints'].items()) + '},weapons={' + ','.join(f'{w}={{off={x["off"] or "nil"},pose={{' + ','.join(f'{j}=CFrame.new({f(c)})' for j, c in x['pose'].items()) + '}}' for w, x in d['weapons'].items()) + '}},')
print('}\n' + open(f'{HERE}/../../generators/EnemyRigs.luau', encoding='utf8').read())
