# Animasi final Boarding Pike: Idle (memegang, berulang), Thrust (serangan biasa), Charge (Charge Forth).
#   python boarding_pike_moves.py [cek]  -> ../BoardingPike{Idle,Thrust,Charge}.{json,rbxmx} + ../previews/BoardingPike_sheet.png (`cek` = hitung saja)
# BEAT = sumber waktu, disalin ke src/shared/Config/Moves/BoardingPike.luau. Maju & lari digerakkan kode (Motion), animasinya diam di tempat.
import json, os, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.join(HERE, '..', '..', 'models', 'source'); sys.path[:0] = [HERE, MODELS]
BLENDER = r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
import boarding_pike as S   # ukuran TIP & BUTT

SHAFT_R = .15   # jari-jari lilitan paling tebal, untuk pemeriksaan tembus badan
THRUST = dict(Ready=.30, AimLock=.35, Hit=.45, HitEnd=.55, Hold=.63, CanDodge=.80, NextAttack=.85, End=1.15)
# Run..LoopEnd = lari terpendek (tombol diketuk). Ditahan: LoopStart..LoopEnd diulang; dilepas = lanjut ke Shove.
CHARGE = dict(Brace=.30, Run=.45, LoopStart=.55, LoopEnd=.87, Shove=.97, ShoveEnd=1.07, Brake=1.25, CanDodge=1.45, End=1.85)

# lh = (jarak tangan kiri dari tangan kanan di sepanjang batang, 0, 0); letak dunianya dihitung dari batang yang sebenarnya.
# Badan menyamping (bahu kiri di depan) di semua pose: batang lewat DI DEPAN dada, jadi pangkalnya tidak pernah menembus badan.
# idle: pinggul & kaki netral, karena klip Idle hanya menggerakkan badan atas
idle = dict(pelvis=(0, -.06, 0), hip=(0, 0, 0), waist=(-3, -38.6, .6), rh=(1.4, 2.54, .01), blade=(-.39, .7, -1), lh=(2.02, 0, 0), rf=(.6, 0, .3, 0, -15), lf=(-.55, 0, -.25, 0, 0), head=(0, 0))
ready = dict(pelvis=(.06, -.42, .5), hip=(-2, -40, 0), waist=(-2, -20, 0), rh=(1.57, 2.8, 1.6), blade=(-.21, .02, -1), lh=(2.66, 0, 0), rf=(.8, 0, 1.4, 0, -60), lf=(-.46, 0, -.82, 0, 0), head=(0, 0))
deep = dict(pelvis=(-.08, -.62, -.83), hip=(-24, -39.7, 13.3), waist=(-3.3, -28.8, 26.4), rh=(1.43, 2.4, -2.36), blade=(-.2, .02, -1), lh=(1.21, 0, 0), rf=(.76, .12, .87, -38, -34), lf=(-.51, 0, -1.91, 0, 0), head=(4, 0))
hit = {**deep, 'pelvis': (-.07, -.56, -.72), 'hip': (-22, -39.7, 11), 'waist': (-3, -28.8, 22), 'rh': (1.43, 2.45, -2.0), 'lf': (-.51, 0, -1.8, 0, 0)}
pull = dict(pelvis=(-.02, -.29, -.13), hip=(-12, -29, 0), waist=(-6, -20, 0), rh=(1.71, 2.56, -.2), blade=(-.31, .2, -1), lh=(1.97, 0, 0), rf=(.65, 0, .86, 0, -40), lf=(-.49, 0, -1.1, 0, 0), head=(0, 0))
brace = dict(pelvis=(.04, -.68, .5), hip=(-11, -31.7, 0), waist=(-6, -20, 0), rh=(1.75, 2.4, .94), blade=(-.22, .04, -1), lh=(2.26, 0, 0), rf=(.82, 0, 1.49, 0, -50), lf=(-.48, 0, -.96, 0, 0), head=(2, 0))
RUN = dict(pelvis=(.02, -.35, -.3), hip=(-27, -21.5, 0), waist=(-3, -26, 0), rh=(1.58, 2.67, -.05), blade=(-.23, .04, -1), lh=(2.0, 0, 0), head=(6, 0))
runA = {**RUN, 'rf': (.5, .4, -1.45, 14, 0), 'lf': (-.5, .55, 1.15, -58, 5)}
passA = {**RUN, 'pelvis': (.02, -.45, -.3), 'rf': (.5, 0, -.25, 0, 0), 'lf': (-.5, .7, .45, -40, 0)}
runB = {**RUN, 'lf': (-.5, .4, -1.45, 14, 0), 'rf': (.5, .55, 1.15, -58, -5)}
passB = {**RUN, 'pelvis': (.02, -.45, -.3), 'lf': (-.5, 0, -.25, 0, 0), 'rf': (.5, .7, .45, -40, 0)}
shove = {**deep, 'blade': (-.2, .07, -1)}
brake = dict(pelvis=(.01, -.63, .13), hip=(4, -33, 0), waist=(-10, -18, 0), rh=(1.57, 2.2, .17), blade=(-.33, .3, -1), lh=(1.84, 0, 0), rf=(.82, 0, 1.03, 0, -47), lf=(-.51, .12, -1.53, 22, 0), head=(0, 0))
breath = {**idle, 'waist': (-1.6, -38.6, .6), 'rh': (1.4, 2.6, .01), 'blade': (-.39, .72, -1)}
IDLE = dict(End=2.6)

def arm(torso, side, hand, blade, guess):
    """Seperti r15.solve_arm, plus gulungan tangan dikunci (palang tombak selalu mendatar) supaya bilah tidak berputar sendiri.
    Tangan kiri hanya menempelkan telapaknya ke batang; arah jarinya bebas supaya pergelangan tidak terpuntir."""
    from r15 import step, rv, GRIP; from scipy.optimize import least_squares
    x = 1 if side == 'Right' else -1; rest = np.array([.3, 0, .3 * x, .6, 0, 0, 0])
    def chain(q): ua = step(torso, side + 'UpperArm', rv(q[:3])); la = step(ua, side + 'LowerArm', rv([q[3], 0, 0])); return ua, la, step(la, side + 'Hand', rv(q[4:]))
    def err(q):
        ua, la, h = chain(q); g = h[1] + h[0] @ GRIP
        return np.concatenate([(g - hand) * 5, (-h[0][:, 2] - blade) * 2.5 if x > 0 else [h[0][:, 1] @ blade * 2.5], [h[0][1, 0] * 1.2 * (x > 0), min(h[0][1, 1], 0) * 2 * (x > 0), min(q[3], 0) * 6, max(q[3] - 2.4, 0) * 6, min((torso[0].T @ (la[1] - torso[1]))[0] * x - .85, 0) * 3], (q - rest) * np.array([.1, .12, .12, .05, .12, .12, .12]), (q - guess) * .06])
    q = least_squares(err, guess, max_nfev=200).x; c = chain(q); return q, c, np.linalg.norm(c[2][1] + c[2][0] @ GRIP - hand)

def leg(pelvis, side, ankle, footrot, pole):
    """Seperti r15.solve_leg, tetapi lutut = engsel (sumbu X paha), jadi betis tidak terbalik saat terlipat mendatar."""
    from r15 import step, solve_leg
    (tu, _, _), (U, L, _), miss = solve_leg(pelvis, side, ankle, footrot, pole); ul = pelvis[0] @ tu
    y = L[0][:, 1]; z = np.cross(ul[:, 0], y); z /= np.linalg.norm(z); ll = np.stack([np.cross(y, z), y, z], 1)
    L = step(U, side + 'LowerLeg', ul.T @ ll); return (tu, ul.T @ ll, ll.T @ footrot), (U, L, step(L, side + 'Foot', ll.T @ footrot)), miss

def moves():
    import animate as A
    from animate import smooth, out, inn, back
    tmp = tempfile.mkdtemp(); os.mkdir(f'{tmp}/s'); A.HERE = f'{tmp}/s'; now = {}
    def two_hands(torso, side, hand, blade, guess):   # tangan kiri ditempelkan ke batang yang dipegang tangan kanan
        if side == 'Left': h = now['h']; d = -h[0][:, 2]; hand = h[1] + h[0] @ A.GRIP + d * hand[0]; blade = d
        if side not in now: guess = np.array([.3, 0, .3 if side == 'Right' else -.3, .6, 0, 0, 0])
        r = arm(torso, side, hand, blade, guess)
        now[side] = 1
        if side == 'Right': now['h'] = r[1][2]
        return r
    A.solve_arm = two_hands; A.solve_leg = leg; line = lambda t: t; T, C = THRUST, CHARGE; step = (C['LoopEnd'] - C['LoopStart']) / 4; L = C['LoopStart']
    K1 = [(0, idle, smooth), (T['Ready'], ready, smooth), (T['AimLock'], {**ready, 'pelvis': (.06, -.48, .56)}, line), (T['Hit'], hit, inn(1.6)), (T['HitEnd'], deep, out(2)), (T['Hold'], deep, line), (T['CanDodge'], pull, smooth), (T['End'], idle, smooth)]
    K2 = [(0, idle, smooth), (C['Brace'], brace, smooth), (C['Run'], {**brace, 'pelvis': (.04, -.75, .54)}, line), (L, runB, smooth), (L + step, passB, line), (L + 2 * step, runA, line), (L + 3 * step, passA, line), (C['LoopEnd'], runB, line),
          (C['Shove'], shove, inn(1.3)), (C['ShoveEnd'], {**shove, 'pelvis': (-.08, -.68, -.86)}, out(2)), (C['Brake'], brake, smooth), (C['CanDodge'], {**brake, 'pelvis': (0, -.6, .1), 'lf': (-.5, 0, -1.3, 0, 0)}, smooth), (C['End'], idle, smooth)]
    R = {}
    K0 = [(0, idle, smooth), (1.2, breath, smooth), (IDLE['End'], idle, smooth)]
    for n, b, k in (('BoardingPikeIdle', IDLE, K0), ('BoardingPikeThrust', T, K1), ('BoardingPikeCharge', C, K2)): now.clear(); A.build(n, b, b['End'], k); R[n] = json.load(open(f'{tmp}/{n}.json')); check(n, R[n]); os.remove(f'{tmp}/{n}.json')
    os.rmdir(f'{tmp}/s'); os.rmdir(tmp); return R

def hold(frame):   # matriks genggaman (Handle) di dunia
    G = np.vstack([np.array(frame['W']['RightHand']), [0, 0, 0, 1]]); G[:3, 3] += G[:3, :3] @ np.array([0, -.158, 0]); return G

def check(name, D):   # batang tidak menembus badan, tangan kiri di batang, ujung & pangkal di atas tanah
    worst = {}; gap = 0; low = 9; reach = 0
    for f in D['frames']:
        G = hold(f); H = np.array(f['W']['LeftHand']); g = H[:, :3] @ np.array([0, -.158, 0]) + H[:, 3]; q = np.linalg.inv(G) @ np.append(g, 1); gap = max(gap, np.hypot(q[0], q[1]))
        P = np.array([(G @ np.array([0, 0, z, 1]))[:3] for z in np.arange(-S.TIP, S.BUTT, .05)]); low = min(low, P[:, 1].min()); reach = max(reach, -P[0, 2])
        for n in ('Head', 'UpperTorso', 'LowerTorso', 'RightUpperLeg', 'LeftUpperLeg', 'RightLowerLeg', 'LeftLowerLeg', 'RightUpperArm', 'LeftUpperArm'):
            W = np.array(f['W'][n]); d = np.abs((P - W[:, 3]) @ W[:, :3]) - np.array(D['size'][n]) / 2 - SHAFT_R; pen = -d.max(1).min()
            if pen > max(.02, worst.get(n, (0, 0))[0]): worst[n] = (round(float(pen), 2), f['t'])
    J = max((np.degrees(2 * np.arccos(min(1, abs(np.dot(a['T'][n], b['T'][n]))))), n, b['t']) for a, b in zip(D['frames'], D['frames'][1:]) for n in a['T'])
    print(f'  {name}: putaran tercepat {J[0]:.0f} derajat ({J[1]} di {J[2]}) | tangan kiri lepas dari batang {gap:.2f} | titik terendah tombak {low:.2f} | ujung terjauh {reach:.2f} stud dari pusat badan | menembus: {worst or "tidak ada"}')

def rbxmx(name, D, fast, upper=False):
    """KeyframeSequence; aturan sama dengan to_rbxmx.py. upper = hanya badan atas & kepala (sendi lain Weight 0) & berulang."""
    from scipy.spatial.transform import Rotation as R
    kids = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}; uid = [0]
    for s in ('Left', 'Right'): kids.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})
    def item(c, props, inner=''): uid[0] += 1; return f'<Item class="{c}" referent="R{uid[0]}"><Properties>{props}</Properties>{inner}</Item>'
    def pose(f, n):
        off = n == 'HumanoidRootPart' or upper and (n == 'LowerTorso' or 'Leg' in n or 'Foot' in n)
        m = R.from_quat([0, 0, 0, 1] if off else f['T'][n]).as_matrix().ravel(); p = f['pelvis'] if n == 'LowerTorso' and not off else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{0 if off else 1}</float>', ''.join(pose(f, k) for k in kids.get(n, [])))
    F = D['frames']; keep = [f for i, f in enumerate(F) if i == len(F) - 1 or (i % 6 == 0 if upper else i % 2 == 0 or fast[0] <= f['t'] <= fast[1])]
    body = ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep)
    open(f'{HERE}/../{name}.rbxmx', 'w').write('<roblox version="4">' + item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(upper).lower()}</bool><token name="Priority">{2 if upper else 4}</token>', body) + '</roblox>'); print(name, len(keep), 'keyframe')

SHEET = [('Idle', 0), ('Idle', 1.2)] + [('Thrust', t) for t in (.12, .22, .30, .38, .42, .45, .50, .55, .63, .72, .80, .97)] + [('Charge', t) for t in (.15, .30, .45, .50, .55, .59, .63, .67, .71, .75, .79, .83, .87, .92, .97, 1.07, 1.16, 1.25, 1.45, 1.65)]
def draw(D):   # di dalam Blender: lembar frame dengan model asli
    import bpy
    from mathutils import Matrix, Vector
    bpy.ops.wm.open_mainfile(filepath=f'{S.OUT}/{S.NAME}.blend'); sc = bpy.context.scene; C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); pike = [bpy.data.objects[n] for n in ('PikeShaft', 'PikeMetal')]; J = {n: json.load(open(f'{HERE}/../BoardingPike{n}.json')) for n in ('Idle', 'Thrust', 'Charge')}
    sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 8; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .68, 1)
    l = bpy.data.lights.new('l', 'SUN'); l.energy = 2.5; o = bpy.data.objects.new('l', l); o.rotation_euler = (.7, .5, .3); sc.collection.objects.link(o); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 14
    P, Q = Vector((22, -3, 9)), Vector((0, 3.4, 2.9)); cam.location = P; cam.rotation_euler = (Q - P).to_track_quat('-Z', 'Y').to_euler(); sc.render.resolution_x, sc.render.resolution_y = 420, 270; B = {}
    me = bpy.data.meshes.new('g'); me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 14, 0), (-9, 14, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new('g', me))
    for n, z in J['Idle']['size'].items():
        x, y, z = np.array(z) / 2; me = bpy.data.meshes.new(n); me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); B[n] = bpy.data.objects.new(n, me); sc.collection.objects.link(B[n])
        m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*((.6, .4, .28) if n == 'Head' or 'Hand' in n else (.16, .22, .38) if 'Right' in n else (.36, .40, .44)), 1); me.materials.append(m)
    for i, (n, t) in enumerate(SHEET):
        f = J[n]['frames'][round(t * 60)]
        for k, W in f['W'].items(): B[k].matrix_world = C @ Matrix((*W, (0, 0, 0, 1)))
        G = C @ Matrix((*f['W']['RightHand'], (0, 0, 0, 1))) @ Matrix.Translation((0, -.158, 0)) @ C.inverted()
        for k in pike: k.matrix_world = G
        sc.render.filepath = f'{D}/{i:02d}.png'; bpy.ops.render.render(write_still=True)

if __name__ == '__main__':
    if '--' in sys.argv: draw(sys.argv[-1])
    else:
        R = moves()
        if 'cek' not in sys.argv:
            for n, fast in (('Idle', (9, 9)), ('Thrust', (.30, .60)), ('Charge', (.42, 1.20))): D = R['BoardingPike' + n]; json.dump(D, open(f'{HERE}/../BoardingPike{n}.json', 'w')); rbxmx('BoardingPike' + n, D, fast, n == 'Idle')
            from PIL import Image, ImageDraw
            with tempfile.TemporaryDirectory() as D:
                r = subprocess.run([BLENDER, '--background', '--python-exit-code', '1', '--python', os.path.abspath(__file__), '--', D], capture_output=True, text=True, errors='replace')
                if r.returncode: sys.exit((r.stdout + r.stderr)[-2500:])
                W = Image.new('RGB', (6 * 420, -(-len(SHEET) // 6) * 270)); T = ImageDraw.Draw(W)
                for i, (n, t) in enumerate(SHEET): x, y = i % 6 * 420, i // 6 * 270; W.paste(Image.open(f'{D}/{i:02d}.png').convert('RGB'), (x, y)); T.text((x + 8, y + 6), f'{n} {t:.2f}', fill='black')
                W.save(f'{HERE}/../previews/BoardingPike_sheet.png')
