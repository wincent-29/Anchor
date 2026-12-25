# Menyusun skrip perakit kapal musuh: data dari hasil ekspor + ../../generators/EnemyShips.luau.
#   python enemy_ship_luau.py <folder kerja berisi SkeletonShip_d*.json (ukuran mesh)> > <hasil.luau>
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
_t = open(f'{HERE}/skeleton_ship_shape.py', encoding='utf8').read(); exec(_t[_t.index('SPEC = '):_t.index('clamp = ')])   # tanpa mengimpor modulnya: ia butuh mathutils milik Blender
FLOAT = 1.8   # Config.Ships.Physics.FloatOffset: pusat Hull di atas permukaan laut
r = lambda v: '{' + ','.join(f'{q:.4g}' if abs(q) < 1 else f'{q:.3f}' for q in v) + '}'
out = []
for tier, key, sid in (('d1', 'A', 'SkeletonSloop'), ('d2', 'C', 'SkeletonBrigantine'), ('d3', 'G', 'SkeletonGalleon'), ('d4', 'M', 'SkeletonManOWar')):
    s = SPEC[key]; M = json.load(open(f'{sys.argv[1]}/SkeletonShip_{tier}.json')); S = json.load(open(f'{HERE}/../SkeletonShip_{tier}_slots.json'))
    hull = (2 * s['W'], 2 * (s['D'] + s['rail'] - FLOAT), s['L'])   # kotak kena tembak: dari pagar ke bawah air
    win, lan = S['Window'][0], S['Lantern'][0]; top = (win[1] + lan[1]) / 2; z0 = s['L'] * .28; y0 = s['D'] + s['rail']   # kotak bangunan buritan
    aft = ((1.7 * s['W'], top - y0, win[2] - z0), (0, (top + y0) / 2, (win[2] + z0) / 2))
    meshes = ','.join(f'{n}={{size={r(q["size"])},center={r(q["center"])}}}' for n, q in M.items()); slots = ','.join(f'{n}={{{",".join(r(p[:4]) for p in L)}}}' for n, L in S.items())
    out.append(f'{{id="{sid}",tier="{tier}",hull={r(hull)},aft={{size={r(aft[0])},center={r(aft[1])}}},meshes={{{meshes}}},slots={{{slots}}}}}')
print('local DATA = {' + ',\n'.join(out) + '}\n' + open(f'{HERE}/../../generators/EnemyShips.luau', encoding='utf8').read())
