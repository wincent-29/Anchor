# Memberi ukuran beragam (1x - 2,3x, user 2026-12-27) pada pohon besar satu pulau, lalu membereskan tabrakannya.
#   python tools/tree_sizes.py <Nama> [tulis]     (dari folder code/). Tanpa `tulis` = hanya laporan.
# HANYA SEKALI per pulau: pengalinya dihitung dari ukuran yang ada di Plan. Semua geseran di Studio wajib di-pull dulu.
# Bentuk asli yang dipakai (.glb pohon & pulau): kulit/akar tidak menembus benda, tajuk tidak masuk bangunan & tebing, akar
# tidak menggantung, titik isi & tanjakan tetap lega, tajuk antar pohon hanya bersinggungan. Pohon yang tidak muat digeser
# sedikit; kalau masih tidak muat, dikecilkan (paling kecil = ukuran semula di tempat semula).
import sys, os, json, math, random, struct, zlib
import numpy as np
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '../assets/models/source'))
import luau_config, design_plan
MODELS = os.path.join(HERE, '../assets/models')
FMAX = 2.3
KITS = dict(Mist='MistForest', Pine='PineForest', Birch='BirchMeadow', Bog='BogPlants', Gorge='GorgeForest')
TREES = {'MistGiant', 'MistStilt', 'MistSnag', 'GorgeSpire', 'GorgeCanopy', 'GorgeVine', 'PineTall', 'PineTwin', 'PineYoung', 'BirchTall', 'BirchClump', 'BirchOak',
         'BogElder', 'BogUmbrella', 'BogTwin', 'AO_PalmTall', 'AO_PalmTwin', 'AO_CanopyTree'}
KEEP = {'SailorsRest': {142}}      # diperbesar user sendiri (nomor Decor dari 0): letak & ukurannya tidak disentuh
GROUND = {'Shore', 'Terrace', 'Ramp', 'Pad', 'Flank', 'PondPad', 'Stream', 'Quay', 'GraveMound', 'Pier'}
NUDGE = (0, 2, 4, 6, 8, 10)
ROOM = dict(Enemy=3, Places=4, Tool=2.5, Container=3, Mark=2.5, Guard=3.5, FogSpawn=2.5)

def glb(path):   # nama objek -> titik-titik di permukaannya (sumbu sama dengan game)
    raw = open(path, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20+n]); data = raw[28+n:]
    def read(i):
        a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[a['componentType']]; w = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]
        assert 'byteStride' not in v or v['byteStride'] == np.dtype(t).itemsize*w
        return np.frombuffer(data, t, a['count']*w, v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, w)
    out = {}
    for nd in doc['nodes']:
        if 'mesh' not in nd: continue
        tri = []
        for p in doc['meshes'][nd['mesh']]['primitives']:
            q = read(p['attributes']['POSITION']).astype(float); tri.append(q[read(p['indices']).ravel()].reshape(-1, 3, 3))
        T = np.concatenate(tri)
        if 'matrix' in nd: raise SystemExit('matrix belum didukung')
        T = T*np.array(nd.get('scale', (1, 1, 1)))
        if 'rotation' in nd:
            u = np.array(nd['rotation'][:3]); w = nd['rotation'][3]; T = T+2*np.cross(u, np.cross(u, T)+w*T)
        out[nd['name']] = T+np.array(nd.get('translation', (0, 0, 0)))
    return out
def sample(T, step, rng):   # sebar titik menurut luas segitiga
    area = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; n = np.maximum(1, np.round(area/step**2)).astype(int); T = np.repeat(T, n, 0)
    a, b = rng.random((2, len(T))); s = a+b > 1; a[s], b[s] = 1-a[s], 1-b[s]; return T[:, 0]+(T[:, 1]-T[:, 0])*a[:, None]+(T[:, 2]-T[:, 0])*b[:, None]

class Trees:   # titik kulit & daun tiap jenis pohon pada ukuran 1
    def __init__(s): s.memo = {}; s.files = {}
    def get(s, name):
        if name in s.memo: return s.memo[name]
        f = name if name.startswith('AO_') else KITS[next(k for k in KITS if name.startswith(k))]
        if f not in s.files: s.files[f] = glb(f'{MODELS}/{f}.glb')
        parts = {k: v for k, v in s.files[f].items() if name.startswith('AO_') or k.startswith(name+'_')}; rng = np.random.default_rng(3)
        def pick(leaf, n):
            T = [v for k, v in parts.items() if any(w in k for w in ('Leaf', 'Fronds', 'Foliage')) == leaf]; assert T, (name, list(parts))
            q = sample(np.concatenate(T), .35, rng); return q[rng.permutation(len(q))[:n]]
        bark, leaf = pick(False, 900), pick(True, 4000); 
        if name in ('AO_PalmTwin', 'AO_CanopyTree'): bark, leaf = (q*np.array((-1, 1, -1)) for q in (bark, leaf))   # hasil impornya terputar 180 derajat
        s.memo[name] = bark, leaf; return bark, leaf

def crowd(tl, bark, leaf, scale):   # bagian tajuk (atau batang, bobot 0,65) yang berada di dalam daun pohon lain
    r = .55*max(1, scale); return max(float(np.isfinite(tl.query(leaf[:1000], distance_upper_bound=r)[0]).mean()), .65*float(np.isfinite(tl.query(bark[:450], distance_upper_bound=r)[0]).mean()))

def spin(q, yaw): a = math.radians(yaw or 0); return np.stack([q[:, 0]*math.cos(a)+q[:, 2]*math.sin(a), q[:, 1], -q[:, 0]*math.sin(a)+q[:, 2]*math.cos(a)], 1)
def heights(blocks, x, z, size=None, floor=-99.):   # puncak balok tertinggi di tiap titik, nomor baloknya
    top = np.full(len(x), floor); who = np.full(len(x), -1)
    if size: m = (abs(x) < size[0]/2) & (abs(z) < size[1]/2); top[m] = 0
    for i, b in enumerate(blocks):
        a = math.radians(b.get('Yaw') or 0); dx, dz = x-b['Position'][0], z-b['Position'][2]; u = (dx*math.cos(a)-dz*math.sin(a))/b['Size'][0]; v = (dx*math.sin(a)+dz*math.cos(a))/b['Size'][2]
        m = (abs(u) < .5) & (abs(v) < .5); y, h = b['Position'][1], b['Size'][1]; sh = b.get('Shape')
        t = y+h*(np.minimum(u+.5, .5-v) if sh == 'Corner' else v+.5 if sh else 1.); m &= t > top; top = np.where(m, t, top); who[m] = i
    return top, who

class Work:
    def __init__(s, name):
        s.name = name; s.memo = {}; s.trees_kd = {}; s.plan = luau_config.load(design_plan.path(name)); s.rng = random.Random(zlib.crc32(name.encode())); s.lib = Trees()
        B = s.plan['Blocks']; s.ground = [b for b in B if b['Name'] in GROUND]; s.ramps = [b for b in B if b['Name'] == 'Ramp']; s.size = size_of(name)
        rng = np.random.default_rng(5); P = []
        fort = name == 'Fortress'; s.guns = []
        for k, T in glb(f'{MODELS}/{name if fort else "Island"+name}.glb').items():
            if 'Palm' in k and name != 'ThreePalms' or fort and k.startswith(('Plant', 'Leaf', 'FortBarrel', 'Yard', 'Tidy')): continue   # cetakan di titik asal
            P.append(sample(T, .8, rng))
        P = np.concatenate(P); g, _ = heights(s.ground, P[:, 0], P[:, 2], s.size); P = P[(P[:, 1] > g+.8) & (P[:, 1] > -3)]
        s.things = cKDTree(P); s.marks = [(np.array(v['Position'], float), ROOM.get(g_, 2.5)) for g_, items in s.plan.items() if g_ not in ('Blocks', 'Decor') for k, v in items.items() if k != 'Arrival']
        if fort: s.fortress()
        s.trees = [i for i, d in enumerate(s.plan['Decor']) if d['Name'] in TREES]; D = s.plan['Decor']
        s.trunks = [b for b in B if b['Name'] in ('TreeTrunk', 'SmallPalmTrunk')]
        s.old = {i: (tuple(D[i]['Position']), D[i].get('Scale') or 1.) for i in s.trees}; s.now = {i: (*s.old[i], 1.) for i in s.trees}; s.pts = {i: s.points(i, *s.old[i]) for i in s.trees}; s.base = {i: s.faults(i, *s.old[i]) for i in s.trees}
        s.level = {i: s.stand(*s.old[i][0][::2]) for i in s.trees}; s.sink = {i: s.old[i][0][1]-s.level[i][0] for i in s.trees}
    def fortress(s):   # jalur di luar gerbang, jalan di atas tembok, dan pandangan meriam
        for k, v in s.plan['Gates'].items():
            if k == 'Inner': continue
            x, _, z = v['Position']; d = (0, math.copysign(1, z)) if abs(z) > abs(x) else (math.copysign(1, x), 0); s.marks += [(np.array((x+d[0]*q, 0., z+d[1]*q)), 6) for q in range(6, 46, 4)]
        s.marks += [(np.array(q, float), 3) for t in range(-60, 61, 5) for q in ((62, 16, t), (-62, 16, t), (t, 16, 64), (t, 16, -64))]
        s.guns = [(np.array(v['Position'], float)+(0, 3, 0), math.radians(v['Yaw'])) for k, v in s.plan['Sites'].items() if v['Position'][1] > 13]
    def blocked(s, q):   # derajat pandangan meriam (tengah +-24, setinggi kapal sampai sedikit di atas cakrawala) yang tertutup
        n = 0
        for m, yaw in s.guns:
            d = q-m; r = np.hypot(d[:, 0], d[:, 2]); a = np.degrees(np.arctan2(-d[:, 0], -d[:, 2])-yaw+3*math.pi) % 360-180; e = np.degrees(np.arctan2(d[:, 1], r)); n += len(np.unique((a[(abs(a) < 24) & (e > -14) & (e < 6)]//2).astype(int)))*2
        return n
    def kd(s, j):   # pohon pencari titik tiap tanaman, dibuat ulang hanya bila tanamannya berubah
        q = s.pts[j]
        if j not in s.trees_kd or s.trees_kd[j][0] is not q: s.trees_kd[j] = q, (cKDTree(q[0]), cKDTree(q[1]))
        return s.trees_kd[j][1]
    def near(s, i, blocks, key):   # balok di sekitar pohon saja
        if (key, i) not in s.memo:
            p = s.old[i][0]; s.memo[key, i] = [b for b in blocks if math.hypot(b['Position'][0]-p[0], b['Position'][2]-p[2]) < 62+math.hypot(b['Size'][0], b['Size'][2])/2]
        return s.memo[key, i]
    def stand(s, x, z):
        t, w = heights(s.ground, np.array([x]), np.array([z]), s.size); return float(t[0]), (s.ground[w[0]].get('Tone') if w[0] >= 0 else 'Sand')
    def points(s, i, p, scale): d = s.plan['Decor'][i]; return [spin(q, d.get('Yaw'))*scale+np.array(p) for q in s.lib.get(d['Name'])]
    def faults(s, i, p, scale, full=True):
        """Ukuran tiap jenis cacat; 0 = bersih."""
        ground, ramps = s.near(i, s.ground, 'g'), s.near(i, s.ramps, 'r'); bark, leaf = s.points(i, p, scale); f = scale/s.old[i][1]; ly = (bark[:, 1]-p[1])/scale; g, _ = heights(ground, bark[:, 0], bark[:, 2], s.size); out = {}
        hit = lambda q, r: float(np.isfinite(s.things.query(q, distance_upper_bound=r)[0]).mean())
        out['kulit kena benda'] = hit(bark, .7); out['tajuk kena benda'] = hit(leaf[:700], 1.)
        foot = ly < .05; out['akar menggantung'] = float((g[foot] < bark[foot, 1]-.7).mean()) if foot.any() else 0.
        out['kulit masuk tebing'] = float((g[ly > 2.5] > bark[ly > 2.5, 1]+.3).mean()); few = leaf[:700]; gl, _ = heights(ground, few[:, 0], few[:, 2], s.size); out['tajuk masuk tebing'] = float((gl > few[:, 1]+.3).mean())
        low = bark[bark[:, 1] < g+6]
        if len(low) and ramps: _, w = heights(ramps, low[:, 0], low[:, 2]); out['di tanjakan'] = float((w >= 0).mean())
        own = min(s.trunks, key=lambda b: math.dist(b['Position'][::2], s.old[i][0][::2])) if s.trunks else None; half = own['Size'][0]*.6*f if own else 1.5*scale   # kolisi batangnya
        near = 0; tight = 0
        for m, r in s.marks:
            if abs(m[0]-p[0])+abs(m[2]-p[2]) > 60: continue
            tight += abs(m[1]-p[1]) < 12 and math.hypot(m[0]-p[0], m[2]-p[2]) < half+2.2
            b = bark[(bark[:, 1] > m[1]-.5) & (bark[:, 1] < m[1]+8)]; l = leaf[(leaf[:, 1] > m[1]-.5) & (leaf[:, 1] < m[1]+7)]
            near += int(len(b) and np.hypot(b[:, 0]-m[0], b[:, 2]-m[2]).min() < r)+int(len(l) and np.hypot(l[:, 0]-m[0], l[:, 2]-m[2]).min() < r-.5)
        out['menutup titik isi'] = near; out['batang mepet titik isi'] = tight; out['menutup meriam'] = s.blocked(np.concatenate((bark, leaf)))
        kb = kl = 0.
        for j in s.trees:
            if j == i: continue
            q = s.pts[j]; d = math.hypot(q[1][:, 0].mean()-p[0], q[1][:, 2].mean()-p[2])
            if d > 75: continue
            tb, tl = s.kd(j); kb = max(kb, float(np.isfinite(tb.query(bark, distance_upper_bound=.8)[0]).mean())); k = s.now[j][1]
            kl = max(kl, crowd(tl, bark, leaf, k))
        out['batang saling tembus'] = kb; out['tajuk bertumpuk'] = kl; return out
    LIMIT = {'kulit kena benda': .004, 'tajuk kena benda': .012, 'akar menggantung': .06, 'kulit masuk tebing': .01, 'tajuk masuk tebing': .012, 'di tanjakan': 0, 'menutup titik isi': 0, 'batang mepet titik isi': 0, 'menutup meriam': 4, 'batang saling tembus': .004, 'tajuk bertumpuk': .1}
    def bad(s, i, f): return [k for k, v in f.items() if v > max(s.LIMIT[k], 0 if k == 'batang mepet titik isi' else s.base[i].get(k, 0))+1e-9]
    def spot(s, i, x, z):   # letak baru: lapisan & jenis tanah yang sama
        t, tone = s.stand(x, z); y0, tone0 = s.level[i]; return (round(x, 2), round(t+s.sink[i], 3), round(z, 2)) if tone == tone0 and abs(t-y0) < 1 else None
    def try_(s, i, want):
        (x, y, z), k = s.old[i]
        for f in np.arange(want, 1.04, -.1):
            for r in NUDGE:
                for a in ([0] if r == 0 else [q*45+s.rng.uniform(0, 45) for q in range(8)]):
                    p = s.spot(i, x+r*math.sin(math.radians(a)), z+r*math.cos(math.radians(a))) if r else (x, y, z)
                    if p and not s.bad(i, s.faults(i, p, k*f)) and s.kind(i, p, k*f): return p, float(f)
        return (x, y, z), 1.
    def kind(s, i, p, scale):   # tetangganya tetap bersih
        was = s.now[i], s.pts[i]; s.now[i] = (p, scale, scale/s.old[i][1]); s.pts[i] = s.points(i, p, scale); ok = True
        for j in s.trees:
            if j != i and math.dist(s.now[j][0][::2], p[::2]) < 26*max(scale, 1):
                if s.bad(j, s.pair(j, i)): ok = False; break
        s.now[i], s.pts[i] = was; return ok
    def pair(s, j, i):   # hanya cacat antar dua pohon
        tb, tl = s.kd(i); bark, leaf = s.pts[j]; k = s.now[i][1]
        return {'batang saling tembus': float(np.isfinite(tb.query(bark, distance_upper_bound=.8)[0]).mean()),
                'tajuk bertumpuk': crowd(tl, bark, leaf, k)}
    def put(s, i, p, f): s.now[i] = (p, s.old[i][1]*f, f); s.pts[i] = s.points(i, p, s.old[i][1]*f)
    def run(s):
        free = [i for i in s.trees if i not in KEEP.get(s.name, ())]; n = len(free)
        room = {i: next((f for f in (2.3, 2, 1.7, 1.4, 1.2) if not s.bad(i, s.faults(i, s.old[i][0], s.old[i][1]*f))), 1) for i in free}
        # jatah ukuran: 30% raksasa, 25% besar, 25% sedang, 20% tetap kecil; yang paling lega dapat yang terbesar
        want = sorted((s.rng.uniform(*((2.05, FMAX) if q < .3 else (1.65, 2.05) if q < .55 else (1.25, 1.65) if q < .8 else (1, 1.2))) for q in ((e+.5)/n for e in range(n))), reverse=True)
        order = sorted(free, key=lambda i: (-room[i], s.rng.random())); short = 0
        for i, w in zip(order, want):
            p, f = s.try_(i, w); s.put(i, p, f); short += w-f > .15
        got = [s.now[i][2] for i in free]; move = [math.dist(s.old[i][0], s.now[i][0]) for i in free]
        print(f'{s.name}: {n} pohon | ukuran '+' '.join(f'{a}-{b}x:{sum(a <= g < b for g in got)}' for a, b in ((1, 1.25), (1.25, 1.65), (1.65, 2.05), (2.05, 2.31)))+f' | digeser {sum(m > .1 for m in move)} (maks {max(move):.0f}) | tidak dapat jatahnya {short}')
        for i in s.trees:
            f = s.faults(i, *s.now[i][:2]); b = s.bad(i, f)
            if b and i in free: print('  SISA', s.plan['Decor'][i]['Name'], s.now[i][0], f'{s.now[i][2]:.2f}x', {k: round(f[k], 3) for k in b})
    def apply(s):
        P = s.plan; D = P['Decor']; host = None; pal = [i for i in s.trees if D[i]['Name'].startswith('AO_')]
        for b in P['Blocks']:   # kolisi ikut pohon pemiliknya (aturan pemiliknya sama dengan Design.hostTrees)
            n = b['Name']
            if not n.startswith(('Tree', 'SmallPalm')): continue
            if n in ('TreeTrunk', 'SmallPalmTrunk'): host = min(s.trees, key=lambda i: math.dist(s.old[i][0][::2], b['Position'][::2])); assert math.dist(s.old[host][0][::2], b['Position'][::2]) < 3, (b, D[host])
            q, k, f = s.now[host]; o = s.old[host][0]
            if f != 1 or q != o: b['Position'] = [round(q[a]+(b['Position'][a]-o[a])*f, 3) for a in range(3)]; b['Size'] = [round(v*f, 3) for v in b['Size']]
        if not any(b['Name'] in ('TreeTrunk', 'SmallPalmTrunk') for b in P['Blocks']):   # palem yang belum punya kolisi
            for i in pal:
                q, k, f = s.now[i]; bark = s.pts[i][0]; low = bark[(bark[:, 1] > q[1]+1.5) & (bark[:, 1] < q[1]+7)]; c = (low.min(0)+low.max(0))/2; w = max(1.2, float(min(np.ptp(low[:, 0]), np.ptp(low[:, 2])))*.8)
                P['Blocks'].append(dict(Name='SmallPalmTrunk' if 'Palm' in D[i]['Name'] else 'TreeTrunk', Size=(round(w, 2), 9, round(w, 2)), Position=(round(float(c[0]), 2), round(q[1]-.5, 3), round(float(c[2]), 2)), Tone='Trunk'))
        for i in s.trees: D[i]['Position'] = list(s.now[i][0]); D[i]['Scale'] = round(s.now[i][1], 3)
        moved = 0; gone = set(); trunks = [(b, s.now) for b in P['Blocks'] if b['Name'] in ('TreeTrunk', 'SmallPalmTrunk')]
        for j, d in enumerate(D):   # tanaman bawah yang tertelan batang didorong ke luar
            if j in s.trees: continue
            for b, _ in trunks:
                dx, dz = d['Position'][0]-b['Position'][0], d['Position'][2]-b['Position'][2]; r = b['Size'][0]/2+.9*(d.get('Scale') or 1); m = math.hypot(dx, dz)
                if m >= r: continue
                a = math.atan2(dx, dz) if m > .1 else s.rng.uniform(0, 6.28); t0, tone = s.stand(d['Position'][0], d['Position'][2])
                for t in range(12):
                    x, z = b['Position'][0]+math.sin(a+t*.52)*(r+.3), b['Position'][2]+math.cos(a+t*.52)*(r+.3); t1, tone1 = s.stand(x, z)
                    if abs(t1-t0) < .3 and tone1 == tone: d['Position'] = [round(x, 2), round(d['Position'][1]+t1-t0, 3), round(z, 2)]; moved += 1; break
                else: gone.add(j)
        P['Decor'] = [d for j, d in enumerate(D) if j not in gone]; print(f'  tanaman bawah digeser {moved}, dibuang {len(gone)}'); design_plan.write(s.name, P)

def size_of(name):   # lebar & dalam tanah dari WorldConfig, lewat Id pulau di Design
    import re
    if name == 'Fortress': return 200., 200.
    ids = re.search(rf'{name} = island\("{name}", "(\w+)"', open(f'{HERE}/../src/game/Server/Design/init.luau', encoding='utf8').read())[1]; src = open(f'{HERE}/../src/shared/Config/WorldConfig.luau', encoding='utf8').read()
    w = re.search(rf'Id = "{ids}",\s*(?:\w+ = "[^"]*",\s*)*Size = Vector3\.new\(([\d.]+), [\d.]+, ([\d.]+)\)', src); hollow = re.search(rf'Hollow = \{{[^}}]*{ids}', open(f'{HERE}/../src/shared/Config/IslandPlansConfig.luau', encoding='utf8').read())
    return None if hollow else (float(w[1]), float(w[2]))

if __name__ == '__main__':
    w = Work(sys.argv[1])
    if 'sebab' in sys.argv:   # syarat yang gagal bila semua pohon dibesarkan di tempatnya, tanpa menggeser
        import collections
        for f in (1.6, 2.2):
            c = collections.Counter(); v = collections.defaultdict(list)
            for i in w.trees:
                q = w.faults(i, w.old[i][0], w.old[i][1]*f)
                for k in w.bad(i, q): c[k] += 1; v[k].append(q[k])
            print(w.name, len(w.trees), f, {k: (n, round(float(np.median(v[k])), 3)) for k, n in c.most_common()})
        sys.exit()
    w.run()
    if 'tulis' in sys.argv: w.apply()
