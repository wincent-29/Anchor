"""Alat pose musuh (Skeleton, Drowned, Pirate; ukuran sendinya dibaca use() dari JSON model). Pose -> matriks tiap bagian -> lembar gambar dengan MODEL ASLI + pemeriksa tembus.
   python kit.py <keluaran.png> <EnemyId> [Pose ...]      pose dibaca dari poses/<EnemyId>.py (POSES = {nama: P(...)}, urut); tanpa nama = semua (maks 6 per lembar)
   <EnemyId>@<Berkas> = model musuh itu dengan pose dari poses/<Berkas>.py (mis. BoneWarden@Shared)
Satuan rig (tinggi Skeleton 5,457, Drowned & Pirate 5,2; dikali k saat ekspor), sumbu Roblox: x kanan musuh, y atas, depan = -z, tanah y=0. Sudut derajat.
P(...):  pel (x,y,z) geser pinggul   hip, chest (pitch,yaw,roll): pitch - = condong ke depan, yaw + = berputar ke KIRI musuh; chest terhadap hip
  head (pitch,yaw) terhadap DUNIA (yaw 0 = menatap sasaran)
  rh (x,y,z) genggaman kanan di RUANG DADA: titik nol = tengah kedua bahu (bahu di x +-1,06), ikut dada berputar. Lengan lurus = 1,87
  d (yaw,pitch) arah UJUNG senjata di DUNIA: yaw 0 = depan, + = kiri musuh, 180 = belakang; pitch + = naik
  edge (yaw,pitch) arah mata bilah / perut senapan di DUNIA (ditegaklurus-kan ke d); None = ikut lengan bawah
  grip = jarak tangan kiri di sepanjang senjata dari tangan kanan (+ ke ujung); None = tangan kiri bebas: lh (ruang dada) + ld (yaw,pitch arah kepalan)
  ledge (yaw,pitch) dunia = mata bilah senjata KIRI (kapak ganda, belati, pistol ganda); ld = arah ujungnya. gun(yaw,pitch) = d & edge supaya LARAS pistol / blunderbuss lurus ke arah itu
  lup (yaw,pitch) dunia = dari sisi mana pergelangan kiri datang ke batang; (0,-90) = menopang dari bawah. None = ikut lengan bawah
  rf, lf (x, z, yaw, angkat, pitch telapak; + = ujung jari naik). Berdiri biasa: x +-0,5..0,7
  rel, lel = arah siku (ruang dada), bawaan keluar-bawah-belakang.  slam=True untuk hantaman.  calm=True pose santai (siku diperiksa)"""
import json, math, os, subprocess, sys, tempfile, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MODELS = os.path.normpath(HERE + '/../../models')
ENEMIES = dict(Skeleton=('Skeleton_d1', 'RustyCutlass'), SkeletonGunner=('Skeleton_d1', 'OldCrossbow'), ArmoredSkeleton=('Skeleton_d2', 'IronHalberd'), ArmoredSkeletonGunner=('Skeleton_d2', 'SteelCrossbow'),
               FogCaptain=('Skeleton_d3', 'OfficerSabre'), FogCaptainArbalest=('Skeleton_d3', 'NavalArbalest'), BoneWarden=('Skeleton_d4', 'GlowingClaymore'),
               Drowned=('Drowned_d1', 'SmallAnchor'), DrownedHarpooner=('Drowned_d1', 'WoodHarpoon'), BarnacledDrowned=('Drowned_d2', 'BollardMaul'), BarnacledHarpooner=('Drowned_d2', 'IronHarpoon'),
               AbyssalDrowned=('Drowned_d3', 'AnchorScythe'), AbyssalHarpooner=('Drowned_d3', 'BrassTrident'), TideWarden=('Drowned_d4', 'SawfishGreatsword'),
               Pirate=('Pirate_d1', 'DeckhandCutlass'), PirateGunner=('Pirate_d1', 'DeckhandPistol'), Marauder=('Pirate_d2', 'TwinBoardingAxes'), MarauderGunner=('Pirate_d2', 'MarauderBlunderbuss'),
               Corsair=('Pirate_d3', 'CorsairRapier'), CorsairGunner=('Pirate_d3', 'CorsairPistols'), BroadsideCaptain=('Pirate_d4', 'BroadsideLance'))
J = {}; SHX = GRIPY = WRIST = SHY = ANK = 0.; ARM = LEG = (0., 0.); TOES = (-.66, .3); LOOSE = .45; BLOCKY = False; FORE = (1., 0., 0.)
WHO = ''
def use(enemy):   # ukuran kerangka model musuh ini (dipanggil load)
    global SHX, GRIPY, WRIST, SHY, ANK, ARM, LEG, TOES, LOOSE, BLOCKY, FORE, WHO
    WHO = enemy.split('@')[0]
    FORE = (.8, -.6, .12) if ENEMIES[enemy.split('@')[0]][1] == 'MarauderBlunderbuss' else (1., 0., 0.)   # arah batang tempat tangan kiri: blunderbuss = larasnya, bukan gagangnya
    m = ENEMIES[enemy.split('@')[0]][0]; q = json.load(open(f'{MODELS}/{m}.json')); k = q['k']; J.clear(); J.update({n: (a, b, tuple(round(c / k, 3) for c in at)) for n, (a, b, at) in q['joints'].items()}); y = lambda n: J[n][2][1]
    SHX, GRIPY = (round(c / k, 3) for c in q['grip'][:2]); SHY, ANK = y('RightUpperArm'), y('RightFoot'); WRIST = y('RightHand') - GRIPY; ARM = (SHY - y('RightLowerArm'), y('RightLowerArm') - y('RightHand')); LEG = (y('RightUpperLeg') - y('RightLowerLeg'), y('RightLowerLeg') - ANK)
    BLOCKY = not m.startswith('Skeleton'); TOES = (-.46, .46) if BLOCKY else (-.66, .3); LOOSE = .6 if BLOCKY else .45   # badan balok berbahu lebar: pangkal lengan memang lepas di pose modelnya
def held(R, g): return R @ A(0, FORE[1] * g + FORE[2], -FORE[0] * g)   # letak tangan kiri dari genggaman kanan; R = putaran tangan kanan
def gun(yaw, pitch, c=.41):   # c = kemiringan gagang di modelnya: pistol .41, blunderbuss .80
    t = math.degrees(math.acos(c)); return dict(d=(yaw, pitch + t), edge=(yaw, pitch + t - 90))
A = lambda *v: np.array(v, float)
unit = lambda v: v / (np.linalg.norm(v) + 1e-12)
def rot(p, y, r):   # = R.from_euler('YXZ')
    p, y, r = np.radians([p, y, r]); c, s = np.cos, np.sin
    return A((c(y), 0, s(y)), (0, 1, 0), (-s(y), 0, c(y))) @ A((1, 0, 0), (0, c(p), -s(p)), (0, s(p), c(p))) @ A((c(r), -s(r), 0), (s(r), c(r), 0), (0, 0, 1))
def way(yaw, pitch): y, p = np.radians([yaw, pitch]); return A(-np.sin(y) * np.cos(p), np.sin(p), -np.cos(y) * np.cos(p))
BASE = dict(pel=(0, 0, 0), hip=(0, 0, 0), chest=(0, 0, 0), head=(0, 0), rh=(.2, -1.6, -.4), d=(0, 0), edge=None, grip=None, lup=None, lh=(-.15, -1.65, -.15), ld=(0, -5), ledge=None, rf=(.55, .1, -8, 0, 0), lf=(-.55, -.1, 8, 0, 0), rel=(.5, -.5, .8), lel=(-.5, -.5, .8), slam=False, calm=False, note='')
def P(base=None, **k):   # base = pose lain yang diubah sebagian
    bad = set(k) - set(BASE); assert not bad, f'kunci tidak dikenal: {bad}'; return {**(base or BASE), **k}
def around(R, at, joint): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = at - R @ A(*joint); return M   # memutar geometri diam mengelilingi sendinya
def turn(R, joint): return around(R, A(*joint), joint)
go = lambda M, p: M[:3, :3] @ A(*p) + M[:3, 3]
def frame(y, z): y = unit(y); z = unit(z - y * (z @ y)); return np.stack([np.cross(y, z), y, z], 1)
def arc(a, b): v = np.cross(a, b); c = a @ b; K = A((0, -v[2], v[1]), (v[2], 0, -v[0]), (-v[1], v[0], 0)); return np.eye(3) + K + K @ K / max(1 + c, 1e-6)
def limb(a, u, w, l1, l2, pole):   # dua ruas: (engsel tengah, ujung, kurangnya jangkauan)
    v = w - a; L = np.linalg.norm(v); over = max(L - (l1 + l2) * .999, 0); L = min(L, (l1 + l2) * .999); u = unit(v); f = unit(pole - u * (pole @ u)); c = (l1 * l1 + L * L - l2 * l2) / (2 * L); return a + u * c + f * math.sqrt(max(l1 * l1 - c * c, 0)), u, over, f
def solve(p, right=None, left=None):   # right & left = putaran tangan yang sudah pasti (clips.py). -> W {bagian: 4x4 dunia yang memindahkan geometri diam}, G genggaman kanan, laporan angka
    W = {'HumanoidRootPart': np.eye(4)}; info = {}; hr = rot(*p['hip']); cr = hr @ rot(*p['chest'])
    W['LowerTorso'] = around(hr, A(*J['LowerTorso'][2]) + A(*p['pel']), J['LowerTorso'][2]); W['UpperTorso'] = around(cr, go(W['LowerTorso'], J['UpperTorso'][2]), J['UpperTorso'][2])
    W['Head'] = around(rot(*p['head'], 0), go(W['UpperTorso'], J['Head'][2]), J['Head'][2]); mid = go(W['UpperTorso'], (0, SHY, 0)); a = way(*p['d']) if right is None else -right[:, 2]; g = mid + cr @ A(*p['rh'])
    hands = [('Right', 1, g, a, p['edge'], p['rel'])]
    hands.append(('Left', -1, None, a, None if p['lup'] is None else (p['lup'][0] + 180, -p['lup'][1]), p['lel']) if p['grip'] is not None else ('Left', -1, mid + cr @ A(*p['lh']), way(*p['ld']), p['ledge'], p['lel']))
    for S, x, at, ax, edge, pole in hands:
        if at is None: Rr = W['RightHand'][:3, :3]; at = g + held(Rr, p['grip']); ax = unit(Rr @ A(0, FORE[1], -FORE[0]))
        sh = go(W['UpperTorso'], J[S + 'UpperArm'][2]); fore = -cr[:, 1]
        fix = right if S == 'Right' else left; ax = ax if fix is None else -fix[:, 2]
        for _ in range(16):
            up = fix[:, 1] if fix is not None else -way(*edge) if edge is not None else -fore; up = up - ax * (up @ ax); up = unit(up) if np.linalg.norm(up) > .12 else unit(cr[:, 1] - ax * (cr[:, 1] @ ax)); wr = at + up * WRIST
            el, u, over, f = limb(sh, None, wr, *ARM, cr @ A(*pole)); s0 = sh + u * over; el = el + u * over; fore = unit(wr - el)
        Ru = arc(-cr[:, 1], unit(el - s0)) @ cr; Rl = arc(unit(el - s0), fore) @ Ru   # putaran terpendek: lengan tidak pernah terpuntir mendadak
        W[S + 'UpperArm'] = around(Ru, s0, J[S + 'UpperArm'][2]); W[S + 'LowerArm'] = around(Rl, el, J[S + 'LowerArm'][2]); W[S + 'Hand'] = around(frame(up, -ax), wr, J[S + 'Hand'][2])
        info[S] = dict(lepas=over, siku=math.degrees(math.acos(np.clip(unit(s0 - el) @ cr[:, 1], -1, 1))), pergelangan=math.degrees(math.acos(np.clip(-fore @ up, -1, 1))))
    for S, x, F in (('Right', 1, p['rf']), ('Left', -1, p['lf'])):
        fr = rot(F[4], F[2], 0); hip = go(W['LowerTorso'], J[S + 'UpperLeg'][2]); an = A(F[0], F[3], F[1]) + fr @ A(0, ANK, 0); an[1] = max(an[1], ANK + F[3], -min((fr @ A(0, -ANK, z))[1] for z in TOES))
        base = rot(p['hip'][0], F[2], 0)
        for out in range(0, 91, 3):   # lutut akan masuk tanah (rebah): dibuka ke samping secukupnya
            c_ = math.cos(math.radians(out)); kn, u, over, f = limb(hip, None, an, *LEG, base @ A(x * math.sin(math.radians(out)), .1 * c_, -c_))
            if kn[1] > .32: break
        hip = hip + u * over; kn = kn + u * over
        Ru = arc(-base[:, 1], unit(kn - hip)) @ base; Rl = arc(unit(kn - hip), unit(an - kn)) @ Ru; W[S + 'UpperLeg'] = around(Ru, hip, J[S + 'UpperLeg'][2]); W[S + 'LowerLeg'] = around(Rl, kn, J[S + 'LowerLeg'][2]); W[S + 'Foot'] = around(fr, an, J[S + 'Foot'][2])
        info[S + 'Leg'] = dict(lepas=over, lutut=math.degrees(math.acos(np.clip(unit(hip - kn) @ unit(kn - an), -1, 1))), angkat=F[3])
    G = W['RightHand'] @ np.block([[np.eye(3), A(SHX, GRIPY, 0)[:, None]], [np.zeros((1, 3)), 1]]); info['condong'] = math.degrees(math.acos(np.clip(cr[1, 1], -1, 1))); info['turun'] = -p['pel'][1]; return W, G, info
def judge(p, i):   # angka yang pasti ditolak user (Animation_VFX_SFX_Workflow 0.3)
    o = []; add = lambda c, t: c and o.append(t)
    add(i['condong'] > (26 if p['slam'] else 18), f"torso condong {i['condong']:.0f} (maks {26 if p['slam'] else 18})")
    for S in ('Right', 'Left'):
        add(i[S]['lepas'] > LOOSE, f"lengan {S} copot {i[S]['lepas']:.2f}"); add(i[S + 'Leg']['lepas'] > .3, f"kaki {S} copot {i[S + 'Leg']['lepas']:.2f}"); add(i[S + 'Leg']['angkat'] < .05 and i[S + 'Leg']['lutut'] > 60, f"lutut tumpu {S} jongkok {i[S + 'Leg']['lutut']:.0f}")
        add(p['calm'] and i[S]['siku'] > (65 if BLOCKY else 60), f"siku {S} terangkat {i[S]['siku']:.0f}"); add(i[S]['pergelangan'] > (75 if p['calm'] else 105), f"LIHAT pergelangan {S} menekuk {i[S]['pergelangan']:.0f}")
    add(i['turun'] > .3, f"pinggul turun {i['turun']:.2f}"); return o
def off(W): return W['LeftHand'] @ np.block([[np.eye(3), A(-SHX, GRIPY, 0)[:, None]], [np.zeros((1, 3)), 1]])   # genggaman senjata kiri
def load(enemy):
    use(enemy); ns = {}; f = f"{HERE}/poses/{enemy.split('@')[-1]}.py"; sys.path[:0] = [HERE, HERE + '/poses']; exec(compile(open(f, encoding='utf8').read(), f, 'exec'), ns); return ns['POSES']
def main(out, enemy, *names):
    import msvcrt
    blend, weapon = ENEMIES[enemy.split('@')[0]]; all_ = load(enemy); names = names or list(all_)[:6]; rows = []
    for n in names:
        p = all_[n]; W, G, i = solve(p); id_ = enemy.split('@')[0]; tem = __import__('solid').bad(id_, W, G, off(W)) if BLOCKY else []; rows.append(dict(name=n, W={k: v.tolist() for k, v in W.items()}, G=G.tolist(), GL=off(W).tolist())); bad = judge(p, i) + ['tembus ' + t for t in tem]; print(('OK    ' if not bad else 'PERIKSA ') + n, *bad, sep='\n    ' if bad else '')
        print('      lutut kn/kr %.0f/%.0f  condong %.0f  siku kn/kr %.0f/%.0f  pergelangan kn/kr %.0f/%.0f  lepas kn/kr %.2f/%.2f' % (i['RightLeg']['lutut'], i['LeftLeg']['lutut'], i['condong'], i['Right']['siku'], i['Left']['siku'], i['Right']['pergelangan'], i['Left']['pergelangan'], i['Right']['lepas'], i['Left']['lepas']))
    tmp = tempfile.mktemp('.json'); json.dump(dict(out=os.path.abspath(out), blend=f'{MODELS}/{blend}.blend', k=json.load(open(f'{MODELS}/{blend}.json'))['k'], weapon=weapon, rows=rows), open(tmp, 'w'))
    fh = open(f'{tempfile.gettempdir()}/enemy_pose_blender.lock', 'w')
    while True:   # satu Blender sekaligus untuk semua agen
        try: msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(.5)
    r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', f'{HERE}/render.py', '--', tmp], capture_output=True, text=True, encoding='utf8', errors='replace'); fh.close(); os.remove(tmp)
    print('\n'.join(q[4:] for q in r.stdout.splitlines() if q.startswith('CEK '))); r.returncode and sys.exit(r.stderr[-2000:])
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); import kit; kit.main(*sys.argv[1:])   # lewat modulnya, supaya ukuran rig hanya satu
