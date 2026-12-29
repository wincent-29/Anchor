# Rancangan gerak Dual Dagger rev 2 (user 2026-12-30), tanpa Blender: badan dari pose kunci, lengan dari pencari TANPA PERGELANGAN (no_wrist.py).
#   python dual_dagger_moves.py poses              -> ../DualDaggerPoses_v2.json (lembar pose, titik cek 2)
#   python dual_dagger_moves.py sketch <Klip> <keluaran.jpg> [PSD] [tiap n bingkai]   -> gambar cepat di badan avatar
# Sumbu tulisan: (kanan, depan, atas) stud. Tangan (telapak) dari pusat dada; telapak kaki dari titik berdiri. Arah bilah = (yaw, pitch) dunia, yaw + = kiri, pitch + = naik.
import json, os, sys
import numpy as np
import no_wrist as nw
from pose_kit import leg, way, wrot
from r15 import HIP_Y, J, eul, step
TOOL = 'DualDagger'; rb = lambda v: np.array([v[0], v[2], -v[1]], float)
TALL = dict(lf=(-.55, .62, 0, 8, 0), rf=(.6, -.6, 0, -36, 0)); REST = dict(lf=(-.46, .16, 0, 8, 0), rf=(.5, -.12, 0, -14, 0))   # kuda-kuda tegak & berdiri santai (sama dengan stage/stance.py)

def body(p):   # pose badan -> W tanpa lengan. hip & wst = (pitch, yaw, roll); head = (pitch, yaw) dunia; flip = salto ke belakang (derajat), up = tinggi lompatan
    root = (np.eye(3), np.array([0, HIP_Y, 0])); pel = rb(p.get('pel', (0, 0, -.08))); h = eul(*p.get('hip', (0, 0, 0))); W = {'LowerTorso': step(root, 'LowerTorso', h, pel)}
    W['UpperTorso'] = to = step(W['LowerTorso'], 'UpperTorso', eul(*p.get('wst', (0, 0, 0)))); a = p.get('head', (0, 0)); W['Head'] = step(to, 'Head', to[0].T @ eul(a[0], a[1], 0)); miss = 0
    for s, k in (('Right', 'rf'), ('Left', 'lf')):
        f = p.get(k) or TALL[k]; pole = eul(0, f[3], 0) @ np.array([0, .15, -1.]); a = np.radians(abs(f[4])); up = .262 * np.cos(a) + .5 * np.sin(a)
        _, c, m = leg(W['LowerTorso'], s, np.array([f[0], f[2] + up, -f[1]]), eul(f[4], f[3], 0), pole / np.linalg.norm(pole)); miss = max(miss, m)
        for n, x in zip(('UpperLeg', 'LowerLeg', 'Foot'), c): W[s + n] = x
    return W, pel, miss
def salto(W, pel, deg, up):   # seluruh badan diputar mengelilingi perut, lalu diangkat
    q = eul(deg, 0, 0); c = np.array([0, HIP_Y - .3, 0]) + [0, pel[1], pel[2]]; W = {n: (q @ r, c + q @ (x - c) + [0, up, 0]) for n, (r, x) in W.items()}
    _, a, b = J['LowerTorso']; return W, W['LowerTorso'][1] - np.array([0, HIP_Y, 0]) - a + W['LowerTorso'][0] @ b
def blade(d, edge):   # arah bilah + arah mata -> putaran model (bilah -Z, mata +-Y)
    z = -way(*d); y = -way(*edge) if len(edge) == 2 else -rb(edge); y = y - z * (y @ z); y /= np.linalg.norm(y); return np.stack([np.cross(y, z), y, z], 1)
def arm(W, side, hand, d, edge, other=None):   # satu pose, dicari dari banyak awal; mata bilah dua sisi, jadi kedua sisi dicoba
    T, t = W['UpperTorso']; best = None; B = {b: ((T.T @ W[b][0])[None], (T.T @ (W[b][1] - t))[None]) for b in nw.BODY}; oth = other and {n: ((T.T @ W['Left' + n][0])[None], (T.T @ (W['Left' + n][1] - t))[None]) for n in ('UpperArm', 'LowerArm', 'Hand')}
    for s in (1, -1):
        M = blade(d, edge) @ np.diag([s, s, 1.]); g = ((T.T @ M)[None], rb(hand)[None], np.array([1.6]), np.array([1.3]), np.array([.55])); U, p, c = nw.track(g, TOOL, side, B, False, oth, K=120)
        if best is None or c < best[2]: best = U, p, c, s
    return best
def solve(p):
    W, pel, miss = body(p); info = []
    sol = {}
    for side, k in (('Left', 'l'), ('Right', 'r')):
        hand, d, edge = p[k]; U, q, c, s = arm(W, side, hand, d, edge, side == 'Right'); f = dict(W=W); nw.apply([f], side, U, q, TOOL); sol[side] = q
        L, H = W[side + 'LowerArm'], W[side + 'Hand']; V = H[0] @ nw.tilt(TOOL); a = np.degrees(np.arccos(np.clip(-V[:, 2] @ way(*d), -1, 1))); T, t = W['UpperTorso']; g = T.T @ (H[1] + H[0] @ nw.PALM - t) - rb(hand); info.append(f'{side[0]}: arah {a:3.0f} telapak {np.linalg.norm(g):.2f} bahu {np.linalg.norm(q[0, 5:8]):.2f} siku {np.degrees(q[0, 3]):3.0f}')
    if 'flip' in p: W, pel = salto(W, pel, p['flip'], p.get('up', 0))
    return dict(W=W, pelvis=[float(x) for x in pel], two=0.), ' | '.join(info) + f' | kaki {miss:.2f}'
def store(name, F, loop=False):
    from clip_io import save
    nw.ghost(F, TOOL); I = (np.eye(3), np.zeros(3))
    for f in F: f['T'] = {n: f['W'].get(J[n][0], I)[0].T @ f['W'][n][0] for n in f['W'] if n in J}
    save(name, F, loop)

# ---------------- Pose kunci (titik cek 2). Isi: (telapak, arah bilah, arah mata bilah)
POSES = [
    ('Idle', dict(REST, pel=(0, 0, -.04), hip=(0, -3, 0), wst=(-1, -2, 0), r=((1.55, .27, -.95), (-22, -27), (0, 0, -1)), l=((-1.55, .27, -.95), (22, -27), (0, 0, -1)))),
    ('Tarik 1', dict(hip=(0, -14, 0), wst=(2, -26, 0), r=((1.95, -.05, .5), (-105, 45), (30, 0)), l=((-1.1, 1.45, -.05), (12, 22), (0, 0, 1)))),
    ('KENA 1', dict(hip=(-1, 10, 0), wst=(-6, 18, 0), r=((.25, 1.72, -.1), (64, -8), (154, -25)), l=((-1.8, -.6, -.6), (158, -4), (0, 0, -1)))),
    ('Akhir 1', dict(hip=(-1, 15, 0), wst=(-7, 28, 0), r=((-.1, 1.5, -.45), (92, -18), (180, -20)), l=((-1.95, -.1, .45), (110, 42), (-30, 0)))),
    ('KENA 2', dict(hip=(-1, -8, 0), wst=(-6, -14, 0), r=((.1, 1.3, -1.05), (80, -18), (0, 0, -1)), l=((-.2, 1.78, .5), (-66, 2), (-156, -20)))),
    ('Silang (akhir 2)', dict(hip=(-1, -10, 0), wst=(-7, -14, 0), r=((.1, 1.3, -1.05), (78, -12), (0, 0, -1)), l=((-.05, 1.75, .5), (-86, 0), (-176, 0)))),
    ('KENA 3', dict(hip=(0, 0, 0), wst=(1, 0, 0), r=((1.5, 1.45, -.2), (-32, 0), (-122, 0)), l=((-1.5, 1.45, .1), (32, 6), (122, 0)))),
    ('Terbuka (akhir 3)', dict(hip=(1, 0, 0), wst=(5, 0, 0), r=((2.3, .35, -.05), (-88, 8), (180, 0)), l=((-2.3, .35, .1), (88, 12), (180, 0)))),
    ('Skill: buka', dict(hip=(2, 0, 0), wst=(8, 0, 0), r=((1.85, .1, 1.0), (-70, 58), (20, -20)), l=((-1.85, .1, 1.0), (70, 58), (-20, -20)))),
    ('Skill: KENA X', dict(hip=(-3, 0, 0), wst=(-12, 0, 0), r=((.0, 1.55, -.6), (66, 8), (150, -45)), l=((.0, 1.6, .5), (-66, 14), (-150, -45)))),
    ('Skill: salto', dict(flip=170, up=2.3, pel=(0, 0, -.1), hip=(0, 0, 0), wst=(-14, 0, 0), head=(-14, 0), lf=(-.5, .75, 1.1, 0, -20), rf=(.5, .7, 1.05, 0, -20), r=((2.1, .5, -.3), (-62, -8), (0, 0, -1)), l=((-2.1, .5, -.3), (62, -8), (0, 0, -1)))),
    ('Skill: siap', dict(hip=(-2, -14, 0), wst=(-8, -20, 0), r=((2.1, -.6, -.52), (-120, 6), (0, 0, -1)), l=((-1.15, 1.5, 0), (8, 20), (0, 0, 1)))),
    ('Pounce: melesat', dict(pel=(0, .15, -.12), up=.35, flip=0, hip=(-22, 4, 0), wst=(-14, 4, 0), head=(-4, 0), lf=(-.5, 1.15, .1, 4, 18), rf=(.55, -1.25, .2, -10, -50), r=((1.9, 1.0, .05), (-62, 2), (-152, 0)), l=((-1.9, 1.0, .2), (62, 6), (152, 0)))),
    ('Pounce: akhir', dict(pel=(0, .05, -.12), hip=(-4, 6, 0), wst=(-8, 8, 0), lf=(-.6, .8, 0, 8, 0), rf=(.62, -.75, 0, -30, -10), r=((1.95, -.9, -.72), (-132, 2), (0, 0, -1)), l=((-1.95, -.9, -.66), (132, 5), (0, 0, -1)))),
]
def poses():
    from multiprocessing import Pool
    with Pool(5) as q: G = q.map(solve, [p for _, p in POSES], 1)
    F = []
    for i, ((n, _), (f, s)) in enumerate(zip(POSES, G)): f['t'] = float(i); F.append(f); print(f'{i:2} {n:20} {s}')
    store('DualDaggerPoses_v2', F)
def sketch(clip, out, cams='PSD', every=1, a=0, b=9999):
    sys.path.insert(0, f'{nw.HERE}/../stage'); import sketch as sk; from rigs import retarget
    d = json.load(open(f'{nw.HERE}/../{clip}.json')); d = retarget(d)
    for i, f in enumerate(d['frames']):   # pengecat menggambar bilah lurus di tangan; dipinjami kerangka senjata yang sudah miring
        for s, w in (('RightHand', 'Weapon'), ('LeftHand', 'WeaponLeft')): f['W'][s] = f['W'].pop(w)
    sk.CAM.update(P=((.0, -9.5, 5.2), (0, 2, 3.0)), A=((0, .6, 13), (0, .61, 3)), F=((0, 10, 4), (0, 0, 3))); sk.sheet(d, cams, out, int(every), int(a), int(b), cols=min(7, len(d['frames'])), w=330, h=280)
NOTE = {'Idle': 'Santai, dua belati menggantung', 'Tarik 1': 'Kanan ditarik, siap menebas', 'KENA 1': 'Kanan menebas ke kiri', 'Akhir 1': 'Kanan selesai, kiri sudah siap', 'KENA 2': 'Kiri menyusul ke kanan', 'Silang (akhir 2)': 'Dua lengan menyilang', 'KENA 3': 'Dua bilah membuka ke luar', 'Terbuka (akhir 3)': 'Penutup: terbuka lebar', 'Skill: buka': 'Dua belati diangkat', 'Skill: KENA X': 'Tebasan silang X', 'Skill: salto': 'Salto mundur, lutut ditarik', 'Skill: siap': 'Mendarat berdiri, siap menerjang', 'Pounce: melesat': 'Menerjang, bilah menyapu', 'Pounce: akhir': 'Berdiri tegak lewat musuh'}
def card(out, tmp):   # lembar untuk user: tiap pose dari belakang (kamera pemain), samping, depan; render Blender, badan avatar
    import subprocess; from rigs import retarget; from pose_views import BLENDER, turn; from PIL import Image, ImageDraw, ImageFont
    d = retarget(json.load(open(f'{nw.HERE}/../DualDaggerPoses_v2.json'))); V = (0, -90, 180); px = 330; ch = round(px * 8.6 / 8.2); jobs = [range(0, 7), range(7, 14)]; pr = []
    for j, ids in enumerate(jobs):
        rows = []
        for i in ids:
            F = []
            for k in range(6):   # kolom ganjil dikosongkan supaya bilah tidak masuk ke gambar sebelahnya
                M, _ = turn(V[k // 2]); lift = 0 if k % 2 == 0 else 9999; F.append(dict(d['frames'][i], t=float(k), W={n: np.c_[M @ np.array(m)[:, :3], M @ np.array(m)[:, 3] + [0, lift, 0]].tolist() for n, m in d['frames'][i]['W'].items()}))
            json.dump(dict(d, frames=F), open(f'{tmp}/p{i}.json', 'w')); rows.append(f'p{i}:0,1,2,3,4,5')
        r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', f'{nw.HERE}/pose_sheet.py', '--', f'{tmp}/s{j}.png', TOOL, '0', *rows], env=dict(os.environ, CLIPDIR=tmp, PX=str(px), LABEL='0'), capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
    font = lambda s, b: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib' if b else 'segoeui') + '.ttf', s); w = 440; W = 3 * w; H = ch + 62; S = Image.new('RGB', (2 * W + 20, 7 * (H + 14)), (244, 245, 246)); D = ImageDraw.Draw(S)
    for i, (n, _) in enumerate(POSES):
        im = Image.open(f'{tmp}/s{i // 7}.png').convert('RGB'); c = Image.new('RGB', (W, ch), im.getpixel((2, 2))); y = i % 7
        for k in range(3): x = 2 * k * im.width / 6 + im.width / 12; b = im.crop((round(max(x - w / 2, 0)), y * im.height // 7, round(x + w / 2), (y + 1) * im.height // 7)); c.paste(b, (k * w + (w - b.width), 0))
        X, Y = (i // 7) * (W + 20), y * (H + 14); S.paste(c.resize((W, ch)), (X, Y + 62)); D.text((X + 14, Y + 4), n, font=font(26, 1), fill=(30, 34, 40)); D.text((X + 14, Y + 34), NOTE[n], font=font(19, 0), fill=(80, 86, 94))
    S.resize((S.width * 3 // 4, S.height * 3 // 4), Image.LANCZOS).save(out)
def clash(clip):   # yang tidak diperiksa pose_check: kedua bilah & kedua lengan saling menembus (stud), di boneka & avatar
    from rigs import retarget; from pose_check import points
    P = points(TOOL); d0 = json.load(open(f'{nw.HERE}/../{clip}.json')); g = np.linspace(-1, 1, 5); X = np.array([(a, b, c) for a in g for b in g for c in g])
    for lab, d in (('boneka', d0), ('avatar', retarget(d0))):
        S = d['size']; worst = {}
        for f in d['frames']:
            W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items()}; put = lambda k, v: worst.__setitem__(k, max(worst.get(k, (0, 0)), (round(float(v), 2), f['t'])))
            for a, b in (('Weapon', 'Left'), ('WeaponLeft', 'Right')):
                Q = P @ W[a][0].T + W[a][1]
                for n in ('UpperArm', 'LowerArm', 'Hand'): put('bilah>lengan', nw.sink(Q, W[b + n], S[b + n]))
            for n in ('UpperArm', 'LowerArm', 'Hand'):
                Q = X * np.array(S['Right' + n]) / 2 @ W['Right' + n][0].T + W['Right' + n][1]
                for m in ('UpperArm', 'LowerArm', 'Hand'): put('lengan>lengan', nw.sink(Q, W['Left' + m], S['Left' + m]))
            A, a = W['Weapon']; q = (P @ W['WeaponLeft'][0].T + W['WeaponLeft'][1] - a) @ A; near = (np.abs(q[:, 0]) < .06) & (np.abs(q[:, 1]) < .12) & (q[:, 2] < -.6) & (q[:, 2] > -3.3); put('bilah>bilah', near.any())
        print(f'{clip} {lab}:', worst)
nw.prepare(TOOL)
if __name__ == '__main__':
    {'poses': poses, 'sketch': sketch, 'clash': clash, 'card': card}[sys.argv[1]](*sys.argv[2:])
