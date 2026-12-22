# Animasi Blunderbuss: BlunderbussIdle (berulang), BlunderbussShoot, BlunderbussPowderKick. Bentuk senapan: ../../models/source/blunderbuss.py
#   python blunderbuss_moves.py          -> ../Blunderbuss<Nama>.json + .rbxmx, mencetak pemeriksaan
#   python blunderbuss_moves.py lembar   -> juga ../previews/Blunderbuss_sheet.png (bingkai dirender dari model asli)
#   python blunderbuss_moves.py cek | tala [Pose ...]   -> periksa pose kunci | cari letak Handle terbaik di sekitarnya
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(f'{HERE}/../../models'); sys.path[:0] = [HERE, f'{MODELS}/source']
import blunderbuss as shape
try:
    from animate import inn, out, smooth
    from r15 import GRIP, HIP_Y, J, R, SIZE, eul, least_squares, rv, solve_leg, step
    from scipy.spatial.transform import Slerp
except ImportError:   # Python milik Blender tanpa scipy: hanya dipakai merender lembar
    inn = out = lambda p: None; smooth = None; SIZE = None

# Detik di dalam klip = angka di src/shared/Config/Moves/Blunderbuss.luau. Fire = damage, kilat, suara, dorongan.
BEAT = dict(Shoot=dict(Fire=.06, Recoil=.14, Settle=.38, Pouch=.62, Load=.90, Tap=1.12, Ready=1.40, End=1.50),
            PowderKick=dict(Brace=.22, AimLock=.24, Fire=.34, Fly=.50, Land=.76, Skid=.94, Recover=1.10, End=1.35), Idle=dict(End=2.8))
UPPER = ('UpperTorso', 'Head', *(s + p for s in ('Left', 'Right') for p in ('UpperArm', 'LowerArm', 'Hand')))   # sendi klip atas: kaki memakai animasi jalan bawaan
# Pose: pelvis = geser, hip/waist/head = (condong, putar, miring), g = letak Handle (y dari tanah), dir = arah laras, up = atas senapan,
# lh = None -> tangan kiri di ForeGrip, `at` = letak bebas, `local` = relatif Muzzle (palm = arah telapak); rf/lf = telapak (x, y, z, angkat, putar)
P = lambda b, **k: {**b, **k}
stand = dict(rf=(.5, 0, 0, 0, 0), lf=(-.5, 0, 0, 0, 0)); wide = dict(rf=(.75, 0, .75, 0, -60), lf=(-.45, 0, -.75, 0, -8))
idle = dict(pelvis=(0, 0, 0), hip=(0, 0, 0), waist=(-3, -34, 0), head=(0, 0), g=(1.27, 2.95, -.2), dir=(-.58, -.17, -.81), up=(0, 1, 0), lh=None, **stand)
aim = P(idle, waist=(-4, -54, 0), head=(-2, 0), g=(1.36, 3.37, -.1), dir=(-.07, .05, -1))
fire = P(aim, waist=(0, -55, 0), g=(1.35, 3.36, -.03), dir=(-.06, .11, -.99))
recoil = P(aim, waist=(12, -56, 0), head=(4, 0), g=(1.01, 3.77, .1), dir=(-.14, .54, -.85))
settle = P(aim, waist=(-6, -52, 0), g=(1.42, 3.24, -.16), dir=(-.11, 0, -.96))
pouch = P(idle, waist=(-8, -18, 0), head=(-20, 8), g=(1.05, 2.7, -.87), dir=(-.32, .82, -.47), up=(-.3, .4, .8), lh=dict(at=(-1.15, 2.3, -.35), dir=(0, .3, -1), palm=(.5, -.6, 0)))
load = P(pouch, waist=(-10, -26, 0), head=(-10, 6), g=(1.34, 2.35, -.57), dir=(-.52, .71, -.5), lh=dict(local=(-.32, .04, -.22), dir=(.4, 0, -1), palm=(.35, 0, 1)))
tap = P(pouch, waist=(-12, -24, 0), head=(-6, 0), g=(1.34, 2.41, -.67), dir=(-.54, .71, -.43), lh=dict(local=(-.42, 0, .3), dir=(0, .5, -1), palm=(1, 0, 0)))
kaim = P(aim, pelvis=(0, -.22, 0), hip=(-3, -34, 0), waist=(-4, -24, 0), g=(1.46, 3.27, -.21), dir=(-.08, .1, -.99), **wide)
brace = P(kaim, pelvis=(0, -.72, -.30), hip=(-14, -34, 0), waist=(-16, -22, 0), head=(10, 0), g=(1.59, 2.21, -.65), dir=(-.01, -.05, -1), rf=(.75, 0, 1.0, 0, -60), lf=(-.5, 0, -1.15, 0, -5))
kfire = P(kaim, pelvis=(0, -.50, .10), hip=(4, -36, 0), waist=(8, -24, 0), g=(1.13, 2.97, .15), dir=(-.05, .29, -.95), rf=(.75, .05, .85, -14, -60), lf=(-.5, .10, -.95, 14, -5))
fly = P(kaim, pelvis=(0, .75, 0), hip=(-12, -26, 0), waist=(-24, -24, 0), head=(10, 0), g=(1.71, 3.55, -.91), dir=(-.04, .45, -.89), rf=(.55, 1.5, -1.45, 30, -15), lf=(-.5, 2.1, -1.8, 38, 0))
land = P(kaim, pelvis=(0, -.95, .10), hip=(-22, -34, 0), waist=(-16, -20, 0), head=(12, 0), g=(1.93, 2.11, -.81), dir=(-.1, .29, -.95), rf=(.8, 0, 1.0, 0, -65), lf=(-.6, 0, -1.25, 0, -5))
recover = P(kaim, pelvis=(0, -.45, .02), hip=(-8, -28, 0), waist=(-8, -20, 0), g=(1.5, 2.59, -.41), dir=(-.17, .03, -.98))
POSES = dict(Idle=idle, Aim=aim, Fire=fire, Recoil=recoil, Settle=settle, Pouch=pouch, Load=load, Tap=tap, KAim=kaim, Brace=brace, KFire=kfire, Fly=fly, Land=land, Recover=recover)
sink = lambda p, y, w=0: P(p, g=(p['g'][0], p['g'][1] + y, p['g'][2]), waist=(p['waist'][0] + w, *p['waist'][1:]))
S, K = BEAT['Shoot'], BEAT['PowderKick']; line = lambda t: t
CLIPS = dict(
    Idle=(BEAT['Idle']['End'], UPPER, True, [(0, idle, smooth), (1.4, sink(idle, .04, 1.5), smooth), (2.8, idle, smooth)]),
    Shoot=(S['End'], UPPER, False, [(0, aim, smooth), (S['Fire'], fire, inn(1.5)), (S['Recoil'], recoil, out(2)), (S['Settle'], settle, smooth), (S['Pouch'], pouch, smooth), (.70, pouch, smooth), (S['Load'], load, smooth), (1.0, sink(load, .03), smooth),
                                    (S['Tap'], tap, inn(1.6)), (1.19, sink(tap, -.03), out(2)), (S['Ready'], aim, smooth), (S['End'], aim, smooth)]),
    PowderKick=(K['End'], None, False, [(0, kaim, smooth), (K['Brace'], brace, smooth), (K['Fire'] - .02, sink(brace, -.03), smooth), (K['Fire'] + .03, kfire, line), (K['Fly'], fly, out(2)), (.60, sink(fly, .02), smooth), (K['Land'], land, inn(1.4)), (K['Skid'], sink(land, -.06, -3), out(2)), (K['Recover'], recover, smooth), (K['End'], kaim, smooth)]))

u = lambda v: np.array(v, float) / np.linalg.norm(v)
def frame(d, up): z = -u(d); y = u(np.array(up, float) - z * (z @ np.array(up, float))); return np.stack([np.cross(y, z), y, z], 1)
PTS = np.array(shape.POINTS); depth = lambda n, w, q: (np.array(SIZE[n]) / 2 - abs((q - w[1]) @ w[0])).min(1)
def left_target(L, G):   # (letak, putaran, kekuatan putaran) tangan kiri untuk senapan di G
    at = lambda v: G[1] + G[0] @ np.array(v, float)
    if L is None: return at(shape.FORE), np.stack([G[0] @ u((-.94, .35, 0)), -G[0] @ u((.35, .94, 0)), G[0][:, 2]], 1)
    if 'local' in L: return at(np.array(shape.MUZZLE) + L['local']), frame(L['dir'], -G[0] @ u(L['palm']))
    return np.array(L['at'], float), frame(L['dir'], -u(L['palm']))
def solve(p, prev=None, swing=None):   # pose -> matriks tiap bagian + sendi. prev = jawaban bingkai sebelumnya; swing = (sendi awal, sendi akhir, k): tangan kiri berayun bebas di ruang sendi
    root = (np.eye(3), np.array([0, HIP_Y, 0.])); W, Q = {}, {}; W['LowerTorso'] = step(root, 'LowerTorso', eul(*p['hip']), np.array(p['pelvis'], float)); T = W['UpperTorso'] = step(W['LowerTorso'], 'UpperTorso', eul(*p['waist']))
    h = R.from_matrix(T[0].T @ eul(p['head'][0], p['head'][1], 0)).as_rotvec(); W['Head'] = step(T, 'Head', rv(h * min(1, np.radians(75) / (np.linalg.norm(h) + 1e-9))))
    def arm(side, at, rot, wy, gun):
        x = 1 if side == 'Right' else -1; best = None
        def chain(q): a = step(T, side + 'UpperArm', rv(q[:3])); b = step(a, side + 'LowerArm', rv([q[3], 0, 0])); return a, b, step(b, side + 'Hand', rv(q[4:]))
        def err(q):
            a, b, c = chain(q); e = [(c[1] + c[0] @ GRIP - at) * 6, (c[0][:, 2] - rot[:, 2]) * (4 if x > 0 else 1.5), (c[0][:, 1] - rot[:, 1]) * wy, [min(q[3], 0) * 6, max(q[3] - 2.3, 0) * 6, min((T[0].T @ (b[1] - T[1]))[0] * x - 1.05, 0) * 2.5, max(b[1][1] - T[1][1] + .3, 0) * (1 if x > 0 else .5)]]
            e += [np.maximum(depth(side + n, w, gun), 0) * 1.6 for n, w in (('UpperArm', a), ('LowerArm', b))]; return np.concatenate([*e, q[:3] * .06, q[4:] * .16, (q - prev[side]) * .25 if prev else []])
        for g in [prev[side]] if prev else ([0, 0, .25 * x, .6, 0, 0, 0], [1.2, 0, .4 * x, .6, 0, 0, 0], [.4, .8 * x, .9 * x, 1.2, 0, 0, 0], [1., -.8 * x, .3 * x, 1.2, .5, 0, 0], [-.3, 0, .4 * x, 1.6, -.6, 0, 0]):
            r = least_squares(err, g, max_nfev=300)
            if best is None or r.cost < best.cost: best = r
        c = chain(best.x); W.update(zip((side + 'UpperArm', side + 'LowerArm', side + 'Hand'), c)); Q[side] = best.x; return float(np.linalg.norm(c[2][1] + c[2][0] @ GRIP - at))
    g0, G0 = np.array(p['g'], float), frame(p['dir'], p['up']); mr = arm('Right', g0, G0, 4, g0 + PTS @ G0.T); H = W['RightHand']; G = (H[0], H[1] + H[0] @ GRIP); gp = G[1] + PTS @ G[0].T
    if swing:
        qa, qb, k = swing; mid = lambda i, j: Slerp([0, 1], R.from_rotvec([qa[i:j], qb[i:j]]))(k).as_rotvec(); q = Q['Left'] = np.array([*mid(0, 3), qa[3] * (1 - k) + qb[3] * k, *mid(4, 7)]); ml = 0
        c = step(T, 'LeftUpperArm', rv(q[:3])); b = step(c, 'LeftLowerArm', rv([q[3], 0, 0])); W.update(LeftUpperArm=c, LeftLowerArm=b, LeftHand=step(b, 'LeftHand', rv(q[4:])))
    else: ml = arm('Left', *left_target(p['lh'], G), .8, gp)
    miss, low = 0, 9
    for s, f in (('Right', p['rf']), ('Left', p['lf'])):
        fr = eul(f[3], f[4], 0); po = fr @ np.array([0, 0, -1.]); po[1] = .15 + max(f[3], 0) / 22; _, c, m = solve_leg(W['LowerTorso'], s, np.array(f[:3], float) + np.array([0, .262, 0]), fr, u(po)); miss = max(miss, m); W.update(zip((s + 'UpperLeg', s + 'LowerLeg', s + 'Foot'), c)); sx = np.array(SIZE[s + 'Foot']) / 2
        low = min(low, *((c[2][1] + c[2][0] @ (sx * np.array(k)))[1] for k in ((i, -1, j) for i in (-1, 1) for j in (-1, 1))))
    hit = {n: round(float(d), 2) for n, w in W.items() if 'Hand' not in n for d in [depth(n, w, gp).max()] if d > .02}
    wrist = {s[0]: round(float(np.degrees(np.arccos(np.clip(W[s + 'Hand'][0][:, 1] @ W[s + 'LowerArm'][0][:, 1], -1, 1))))) for s in ('Right', 'Left')}; mat = lambda w: [[*map(float, w[0][i]), float(w[1][i])] for i in range(3)]; W0 = {**W, 'HumanoidRootPart': root}
    return dict(W={n: mat(w) for n, w in W.items()}, gun=mat(G), T={n: R.from_matrix(W0[J[n][0]][0].T @ W[n][0]).as_quat().tolist() for n in W}, pelvis=[float(v) for v in p['pelvis']], q=Q, cek=dict(kanan=round(mr, 2), kiri=round(ml, 2), kaki=round(float(miss), 2), telapak=round(float(low), 2), pergelangan=wrist, tembus=hit))
def blend(a, b, k): return {n: a[n] if n == 'lh' else tuple(np.array(a[n], float) * (1 - k) + np.array(b[n], float) * k) for n in a}
def build(name):
    length, parts, loop, keys = CLIPS[name]; F, prev = [], None; free = None
    for i in range(round(length * 60) + 1):
        t = i / 60; j = next(j for j in range(1, len(keys)) if t <= keys[j][0] + 1e-9); (a, p, _), (b, q, e) = keys[j - 1], keys[j]; k = float(e((t - a) / (b - a))); 
        if p['lh'] is q['lh']: free = None
        elif free is None or free[2] is not q: free = (prev['Left'], solve(q)['q']['Left'], q)
        f = solve(blend(p, q, k), prev, free and (free[0], free[1], k)); prev = f['q']; f['t'] = t; F.append(f)
    if loop: F[-1]['T'] = F[0]['T']
    turn = [max((np.degrees((R.from_quat(a['T'][n]).inv() * R.from_quat(b['T'][n])).magnitude()), n, b['t']) for n in a['T']) for a, b in zip(F, F[1:])]; top = max(turn); c = [f['cek'] for f in F]; body = {}
    for f in F:
        for n, d in f['cek']['tembus'].items():
            if parts is None or 'Leg' not in n and 'Foot' not in n: body[n] = max(body.get(n, (0, 0)), (d, round(f['t'], 2)))
    ok = max(x['kanan'] for x in c) <= .2 and max(x['kiri'] for x in c) <= .2 and max(x['kaki'] for x in c) <= .2 and min(x['telapak'] for x in c) >= -.15 and top[0] <= 60
    print('LULUS' if ok else 'GAGAL', name, 'meleset kanan/kiri/kaki', *(max(x[k] for x in c) for k in ('kanan', 'kiri', 'kaki')), '| telapak terendah', min(x['telapak'] for x in c), f'| putaran terbesar {top[0]:.0f} derajat ({top[1]} di {top[2]:.2f})', '| pergelangan', max(x['pergelangan']['R'] for x in c), max(x['pergelangan']['L'] for x in c), '| tembus (stud, detik)', body)
    json.dump(dict(name=f'Blunderbuss{name}', fps=60, beats=BEAT[name], loop=loop, parts=parts, size=SIZE, frames=[{k: f[k] for k in ('t', 'pelvis', 'T', 'W', 'gun')} for f in F]), open(f'{HERE}/../Blunderbuss{name}.json', 'w')); export(name, F, parts, loop)
KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm'], **{s + a: [s + b] for s in ('Left', 'Right') for a, b in (('UpperArm', 'LowerArm'), ('LowerArm', 'Hand'), ('UpperLeg', 'LowerLeg'), ('LowerLeg', 'Foot'))}}
def export(name, F, parts, loop):   # KeyframeSequence; sama dengan to_rbxmx.py + bobot 0 untuk sendi yang tidak dipakai
    uid = 0
    def item(cls, props, kids=''): nonlocal uid; uid += 1; return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(f, n):
        root = n == 'HumanoidRootPart'; on = not root and (parts is None or n in parts); m = R.from_quat(f['T'][n] if on else [0, 0, 0, 1]).as_matrix().ravel(); p = f['pelvis'] if on and n == 'LowerTorso' else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(on)}</float>', ''.join(pose(f, k) for k in KIDS.get(n, [])))
    keep = [f for i, f in enumerate(F) if i % (6 if loop else 2) == 0 or not loop and f['t'] < .8 or i == len(F) - 1]; seq = item('KeyframeSequence', f'<string name="Name">Blunderbuss{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{2 if loop else 4}</token>', ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep))
    open(f'{HERE}/../Blunderbuss{name}.rbxmx', 'w').write(f'<roblox version="4">{seq}</roblox>')
SHOW = dict(Shoot=(0, .067, .1, .15, .25, .38, .5, .62, .75, .9, 1.02, 1.12, 1.27, 1.4), PowderKick=(0, .12, .22, .34, .367, .42, .5, .6, .68, .77, .94, 1.1, 1.22, 1.35))
def render(tmp):   # di Blender: bingkai pilihan dengan model asli, dari samping-depan
    import bpy; from mathutils import Matrix, Vector as V
    SIZE = json.load(open(f'{HERE}/../BlunderbussShoot.json'))['size']; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{MODELS}/Blunderbuss.glb'); gun = [o for o in bpy.data.objects if o.type == 'MESH']; sc = bpy.context.scene; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); fm = lambda M: C @ Matrix((*M, (0, 0, 0, 1))) @ C.inverted()
    def cm(c): m = bpy.data.materials.new('m'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*c, 1); return m
    L, D_, H = cm((.62, .58, .48)), cm((.3, .42, .55)), cm((.62, .42, .29)); body = {}
    for n, s in SIZE.items(): bpy.ops.mesh.primitive_cube_add(size=1); o = body[n] = bpy.context.object; o.data.transform(Matrix.Diagonal((s[0], s[2], s[1], 1))); k = o.modifiers.new('b', 'BEVEL'); k.width = .06; o.data.materials.append(H if n == 'Head' or 'Hand' in n else D_ if 'Right' in n else L)
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x, sc.render.resolution_y = 420, 420; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .58, .66, 1)
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = 3; l.rotation_euler = (.7, .35, .5); sc.collection.objects.link(l); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8.6; a, t = V((16, 13, 6)), V((0, 1, 3.1)); cam.location = a; cam.rotation_euler = (t - a).to_track_quat('-Z', 'Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(cm((.5, .42, .3)))
    for c, ts in SHOW.items():
        F = json.load(open(f'{HERE}/../Blunderbuss{c}.json'))['frames']
        for i, t in enumerate(ts):
            f = F[round(t * 60)]; [setattr(body[n], 'matrix_world', fm(M)) for n, M in f['W'].items()]; [setattr(o, 'matrix_world', fm(f['gun'])) for o in gun]; sc.render.filepath = f'{tmp}/{c}{i:02d}.png'; bpy.ops.render.render(write_still=True)
def sheet():
    from PIL import Image, ImageDraw, ImageFont
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([shape.BLENDER, '--background', '--python-exit-code', '1', '--python', __file__, '--', tmp], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stdout[-800:] + r.stderr[-2500:])
        cells = [(c, i, t) for c, ts in SHOW.items() for i, t in enumerate(ts)]; W = Image.new('RGB', (7 * 280, -(-len(cells) // 7) * 280)); D = ImageDraw.Draw(W); ft = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 20)
        for k, (c, i, t) in enumerate(cells): p = (k % 7 * 280, k // 7 * 280); W.paste(Image.open(f'{tmp}/{c}{i:02d}.png').convert('RGB').resize((280, 280)), p); D.text((p[0] + 6, p[1] + 4), f'{c} {t:.2f}', (255, 240, 120), ft)
        os.makedirs(f'{HERE}/../previews', exist_ok=True); W.save(f'{HERE}/../previews/Blunderbuss_sheet.png')
def dump(tmp, names=None):
    fr = {n: solve(POSES[n]) for n in names or POSES}
    for n, f in fr.items(): print(f'{n:8}', f['cek']); f.pop('q')
    json.dump(dict(size=SIZE, frames=fr), open(f'{tmp}/poses.json', 'w'))
def tala(n):
    from scipy.optimize import minimize
    p = POSES[n]; x0 = np.array([*p['g'], *u(p['dir'])])
    def cost(x):
        c = solve(P(p, g=tuple(x[:3]), dir=tuple(x[3:])))['cek']; b = sum(v * (.7 if 'Arm' in k else 1.3) for k, v in c['tembus'].items() if not (n in ('Idle', 'Aim', 'Fire', 'Recoil', 'Settle', 'Pouch', 'Load', 'Tap') and 'LowerLeg' in k)); return max(c['kanan'] - .03, 0) * 5 + max(c['kiri'] - .04, 0) * 4 + b * 3 + max(c['pergelangan']['R'] - 65, 0) * .01 + max(c['pergelangan']['L'] - 75, 0) * .01 + np.linalg.norm((x - x0)[:3]) * .3 + np.linalg.norm((x - x0)[3:]) * .8
    r = minimize(cost, x0, method='Nelder-Mead', options=dict(maxfev=260, initial_simplex=[x0, *(x0 + np.diag([.25, .25, -.25, .15, .15, .15]))])).x; f = lambda v: tuple(round(float(q), 2) for q in v); return f"{n:8} g={f(r[:3])}, dir={f(r[3:])}  {solve(P(p, g=f(r[:3]), dir=f(r[3:])))['cek']}"
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['tala']:
        from multiprocessing import Pool
        with Pool(8) as pool: [print(t, flush=True) for t in pool.imap(tala, a[1:] or list(POSES))]
    elif a == ['cek']:
        with tempfile.TemporaryDirectory() as t: dump(t)
    elif '--background' in a: a = a[a.index('--') + 1:]; render(a[0])
    else:
        [build(n) for n in CLIPS if n != 'Idle']   # Idle & jalan: tool_clips.py
        if a == ['lembar']: sheet()
