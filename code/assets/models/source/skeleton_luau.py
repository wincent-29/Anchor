# Data rig Skeleton_<d>.json -> skrip Luau siap jalan (data + generators/Skeletons.luau).  python skeleton_luau.py d1 d2 d3 d4 > keluaran.luau
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ENEMIES = dict(d1=dict(Skeleton='RustyCutlass', SkeletonGunner='OldMusket'), d2=dict(ArmoredSkeleton='IronHalberd', ArmoredSkeletonGunner='SteelMusket'), d3=dict(FogCaptain='OfficerSabre', FogCaptainArbalest='NavalArbalest'), d4=dict(BoneWarden='GlowingClaymore'))
f = lambda a: ','.join(f'{x:.5g}' for x in a); v = lambda a: f'Vector3.new({f(a)})'
sys.stdout.reconfigure(encoding='utf8', newline='\n'); print('local DATA = {')
for t in sys.argv[1:]:
    d = json.load(open(f'{HERE}/../Skeleton_{t}.json'))
    print(f'{{tier="{t}",k={d["k"]:.6f},root={v(d["root"])},grip={v(d["grip"])},enemies={{' + ','.join(f'{a}="{b}"' for a, b in ENEMIES[t].items()) + '},meshes={' + ','.join(f'{n}={{size={v(m["size"])},center={v(m["center"])}}}' for n, m in d['meshes'].items()) + '},')
    print('joints={' + ','.join(f'{p}={{"{j}","{q}",{v(a)}}}' for p, (j, q, a) in d['joints'].items()) + '},weapons={' + ','.join(f'{w}={{off={x["off"] or "nil"},pose={{' + ','.join(f'{j}=CFrame.new({f(c)})' for j, c in x['pose'].items()) + '}}' for w, x in d['weapons'].items()) + '}},')
print('}\n' + open(f'{HERE}/../../generators/Skeletons.luau', encoding='utf8').read())
