# Klip Idle, Walk, Air semua tool + serangan biasa (patokan: vault Combat_Feel_Rules 2). python tool_clips.py [Tool ...]
# Skill (Cleave, Charge, Vault, Pounce, Leap, Sweep) & tembakan Blunderbuss tetap di <tool>_moves.py.
import json, os, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'   # satu klip satu inti
from pose_kit import *
STAND = dict(pel=(.04, -.09, 0), hip=(0, -10, 0), wst=(-2, 4, 0), head=(-1, 0), rf=(.56, 0, .3, -20, 0), lf=(-.48, 0, -.28, 6, 0), rh=(1.5, -.9, -.3), wd=(0, -40, 0), two=(0,), grip=(0,), lh=(-1.48, -1.0, -.12), ld=(0, -72, 0))
P = lambda b, **k: {**b, **k}
IDLE = dict(
    DualDagger=P(STAND, rh=(1.46, -.88, -.36), wd=(5, -40, 90), lh=(-1.46, -.88, -.36), ld=(-5, -40, 90)),
    # Senjata berat (keputusan user 2026-12-23): selalu dua tangan. Kapak di depan badan, bilah naik ke kanan, tidak dipikul:
    # jalan pulang dari ayunan jadi pendek (dulu 565-779 derajat berputar-putar).
    BoardingAxe=P(STAND, wst=(-3, 0, 0), rh=(.8, 0, -1.25), wd=(0, 40, 0), two=(1,), grip=(-.9,)),
    CaptainsGreatsword=P(STAND, pel=(.1, -.05, 0), hip=(-1, -27, 3), wst=(0, -27, -5), head=(-1, 0), rf=(.52, 0, .3, -36, 0), lf=(-.5, 0, -.24, 0, 0), rh=(.38, .7, -.95), wd=(-138, 34, 0), two=(1,), grip=(-.95,)),   # rileks, tetap DUA tangan (user 2026-12-23): bilah rebah di bahu kanan, LURUS ke belakang karena badan menyerong (bahu kiri maju) & bahu digeser sedikit dari torso, berat badan di kaki kanan, lutut hampir lurus (Ref_Greatsword_Carry); lengannya dari carry.json
    BoardingPike=P(STAND, wst=(-3, -14, 0), rh=(1.15, -.85, -.35), wd=(22, 4, 0), two=(1,), grip=(1.25,)),
    Blunderbuss=P(STAND, wst=(-3, -8, 0), rh=(1.2, -.95, -.75), wd=(48, 10, 0), two=(1,), grip=(1.0,)))
IDLE['Bare'] = IDLE['Cutlass'] = IDLE['Flintlock'] = STAND   # pose diam Cutlass & Flintlock dibuat di stage/clips/<Archetype>/<Tool>Idle.py
SWUNG = ('DualDagger', 'Bare', 'Cutlass', 'Flintlock')   # senjata ringan: lengan berayun biasa saat jalan & sprint
def breathe(t, v, T=3.2):
    b = np.sin(2 * np.pi * t / T); v['wst'] = v['wst'] + np.array([1.3 * b, 0, 0]); v['pel'] = v['pel'] + np.array([0, .018 * b, 0]); v['rh'] = v['rh'] + np.array([0, .025 * b, 0]); v['lh'] = v['lh'] + np.array([0, .025 * b, 0]); v['wd'] = v['wd'] + np.array([0, 1.2 * np.sin(2 * np.pi * t / T - .7), 0])
def heave(t, v, T=3.2):   # senjata berat di bahu: napas lebih dalam, beban berpindah sedikit dari kaki ke kaki
    b, s = np.sin(2 * np.pi * t / T), np.sin(2 * np.pi * t / T - .9) + np.sin(.9); v['wst'] = v['wst'] + np.array([2.2 * b, 1.4 * s, .8 * s]); v['pel'] = v['pel'] + np.array([.025 * s, .03 * b, 0]); v['hip'] = v['hip'] + np.array([0, .8 * s, 0])
TWIST = dict(CaptainsGreatsword=-20)   # pinggul ikut menyerong saat jalan & sprint (derajat); sisanya dari pinggang
def stroll(tool, kind='walk'):
    def f(t, v):
        T = gait_of(kind).T; v['wst'] = v['wst'] * 0 if tool in SWUNG else v['wst']; c, s = gait(t, v, kind, sway=dict(DualDagger=1, Bare=1, Cutlass=.5, Flintlock=.5, Blunderbuss=.45, CaptainsGreatsword=.5, BoardingAxe=.5).get(tool, .6))
        if tool in TWIST: h = TWIST[tool]; v['hip'] = v['hip'] + np.array([0, h, 0]); v['fk']['aim'] = v['fk'].get('aim', 0) - h; v['wst'] = v['wst'] + np.array([0, sum(IDLE[tool][k][1] for k in ('hip', 'wst')) - h - IDLE[tool]['wst'][1], 0])   # dada tetap menyerong seperti saat diam, kaki tetap melangkah lurus
        lag = np.cos(2 * np.pi * (t / T - .1)); fall = -np.cos(4 * np.pi * (t / T - .2))
        # fase 0 = kaki kanan di depan, jadi tangan kiri di depan
        if tool in SWUNG: pass   # lengannya dari swinging()
        else:   # dibawa dua tangan: senjata menempel pada DADA (bukan dunia), jadi bahu, siku, dan gagang bergerak bersama
            q = rest(tool); d0 = eul(*q['hip']) @ eul(*q['wst']); v['rh'] = q['rh'] + np.array([0, .02 * fall, .02 * c]); v['wd'] = eul(*v['hip']) @ eul(*v['wst']) @ eul(1.5 * fall, 1.5 * lag, 0) @ d0.T @ q['wd']
    return f
# Ayunan lengan dari sendi: bahu dulu, siku menyusul (0,06 siklus), pergelangan sedikit lagi.
#   back/front = lengan atas di ujung belakang & depan terhadap DUNIA; e0/e1 = siku di belakang & di depan; tilt = condong bilah di genggaman
SWING = dict(BareWalk=dict(back=-46, front=0, e0=20, e1=48, out=7, tilt=0), BareSprint=dict(back=-74, front=6, e0=68, e1=106, out=8, tilt=0),
    CutlassWalk=dict(back=-26, front=8, e0=38, e1=52, out=14, tilt=-24, left='BareWalk'), CutlassSprint=dict(back=-38, front=8, e0=62, e1=74, out=16, tilt=-26, left='BareSprint'),
    FlintlockWalk=dict(back=-30, front=6, e0=26, e1=44, out=13, tilt=-14, left='BareWalk'), FlintlockSprint=dict(back=-50, front=4, e0=46, e1=64, out=15, tilt=-14, left='BareSprint'),
    DualDaggerWalk=dict(back=-34, front=10, e0=30, e1=52, out=13, tilt=-22), DualDaggerSprint=dict(back=-60, front=8, e0=48, e1=66, out=15, tilt=-26))
def swinging(name, kind):
    g, own = gait_of(kind), SWING[name]   # left = lengan kiri memakai ayunan klip lain (senjata satu tangan)
    def f(t):
        A = {}; p = t / g.T; q = g.at(t); lean = q['hip'][0] + q['wst'][0]
        for s, o in (('Right', .5), ('Left', 0.)):   # kaki kanan di depan = tangan kiri di depan
            k = SWING[own['left']] if s == 'Left' and 'left' in own else own
            w = lambda lag: (np.cos(2 * np.pi * (p + o - .02 - lag)) + 1) / 2
            A.update(arm(s, k['back'] + (k['front'] - k['back']) * w(0) - lean, k['out'], k['e0'] + (k['e1'] - k['e0']) * w(.06), inward=4 * w(0), wrist=6 * np.sin(2 * np.pi * (p + o - .1)), tilt=k['tilt']))
        return A
    return f
def hanging(t, T=3.2):   # pose diam dagger: lengan menggantung agak menjauh, siku lembut, bilah meneruskan lengan ke depan-bawah (seperti Deepwoken). Dari sendi, seperti swinging()
    A = {}; b = lambda lag: np.sin(2 * np.pi * t / T - lag)
    for s, fwd in (('Right', -13.), ('Left', -5.)): A.update(arm(s, fwd + 1.2 * b(.5), 15 + .8 * b(.3), 29 + 2 * b(.9), inward=8, wrist=1.5 * b(1.4), tilt=-36))   # tangan kiri sedikit di depan, seperti kaki kirinya
    return A
def sidle(angle, hips, scale=1., sway=1., chest=0.):   # melangkah ke arah `angle` (derajat, - = kanan) sambil dada tetap menghadap depan. Pinggul berputar sebagian supaya kaki tidak bersilangan
    def f(t, v):
        if scale < 1:   # langkah kecil saat menyerang
            c = shuffle(t, v); a = np.radians(angle)
            for n in ('rf', 'lf'): x, y, z, _, p = v[n]; z *= scale; v[n] = np.array([x + z * np.sin(a), y, z * np.cos(a), 0, p])
            v['hip'] = np.array([-4., 7 * c * sway, 0]); v['wst'] = np.array([-3., -12 * c * sway, 0]); return
        c, s = gait(t, v); q = v['fk']; q['aim'] = angle - hips; q['wide'] = 8; q['left'], q['right'] = q['left'] * [.85, 1, 1], q['right'] * [.85, 1, 1]; turn = q['hip'][1] * .6; v['hip'] = np.array([-2., hips + turn, 0]); v['wst'] = np.array([-3., chest - hips - turn * 1.6, 0])
    return f
# Senjata yang dipikul dengan badan menyerong (TWIST): dada harus tetap menyerong, kalau tidak bilahnya ikut berputar ke samping.
# Ke kiri = klip ke kanan yang diputar terbalik (berjalan mundur-serong), supaya pinggang tidak terpuntir.
CARRIED_SIDLE = dict(StrafeRight=(-90, -48), DiagRight=(-45, -34), DiagLeft=(45, -18))
SIDLE = dict(ToolStrafeRight=(-90, -52), ToolStrafeLeft=(90, 52), ToolDiagRight=(-45, -34), ToolDiagLeft=(45, 34), ToolShuffle=(-90, 0, .42, .4))
ARMS = ('UpperTorso', 'Head', *(s + p for s in ('Right', 'Left') for p in ('UpperArm', 'LowerArm', 'Hand')))
LEGS = ('LowerTorso', *(s + p for s in ('Right', 'Left') for p in ('UpperLeg', 'LowerLeg', 'Foot')))   # ToolStride: kaki saja, menimpa serangan sambil berjalan
SIDLED = LEGS + ('UpperTorso', 'Head')   # menyamping / menyerong: leher wajib ikut, kalau tidak leher klip jalan melawan ayunan dada yang sudah diganti = kepala menggeleng (user 2026-12-30)
OFF = lambda tool: (0, 0, 0) if tool == 'BoardingAxe' else (0, -.158, 0)
LUNGE = dict(rf=(.62, .22, .95, -24, -36), lf=(-.5, 0, -1.2, 4, 0)); COIL = dict(rf=(.62, 0, .75, -38, 0), lf=(-.5, 0, -.55, 4, 0)); BACK = dict(rf=(.55, 0, -.95, -4, 0), lf=(-.62, .2, .85, 24, -34))
# Aturan pose serangan (supaya tidak menembus): dada yang berputar, tangan tetap di DEPAN dada (z <= -1,1; tangan kanan x >= 0,35).
# Mata bilah selalu lewat cut(): menghadap arah ayunan. Jangan menulis roll dengan tangan.
FWD, OUT = (-1.5, .05, -1.05), (-1.75, -.25, .55)   # tangan kiri bebas: ke depan saat mengisi, terlempar ke belakang saat menebas

def rest(t):   # pose diam yang sudah diselesaikan (<Tool>Idle.json), supaya awal & akhir serangan persis sama dengannya
    W = json.load(open(f'{HERE}/../{t}Idle.json'))['frames'][0]['W']; W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in W.items()}; to = W['UpperTorso']; o = np.array(OFF(t), float); g = lambda s: to[0].T @ (W[s + 'Hand'][1] + W[s + 'Hand'][0] @ o - to[1])
    return P(IDLE[t], rh=g('Right'), wd=W['RightHand'][0], lh=g('Left'), **(dict(ld=W['LeftHand'][0]) if t == 'DualDagger' else {}))
def elbows(t): W = json.load(open(f'{HERE}/../{t}Idle.json'))['frames'][0]['W']; return {s: np.array(W['UpperTorso'])[:, :3].T @ np.array(W[s + 'UpperArm'])[:, :3] for s in ('Right', 'Left')}

def attacks():
    A = {}; i = rest('BoardingAxe')
    # Dua tangan di semua ayunan. Tangan kiri di belakang tangan kanan, jadi senjata maks +-15 derajat ke kiri dari DADA (kanan boleh -70):
    # dada yang berputar, bukan lengan. Jalan pulang = satu gerak lurus lewat depan badan (MID), tanpa memutar gagang.
    MID = lambda q, y=0, p=44: P(q, pel=(.04, -.22, -.05), hip=(-2, 2, 0), wst=(-5, 4, 0), rh=(.35, -.12, -1.55), wd=(y, p, 0))
    # Kapak 1: bacokan miring kanan atas -> kiri bawah.
    a, m, h, e, s = (-134, 42), (-70, 20), (0, -8), (72, -24), (79, -26)
    w1 = P(i, **COIL, pel=(.14, -.42, .28), hip=(0, -34, 0), wst=(3, -36, 3), rh=(.6, .35, -1.3), wd=cut(a, m)); w1b = P(w1, pel=(.16, -.5, .34), wst=(4, -42, 3), wd=cut((-142, 44), m))
    h1 = P(i, **LUNGE, pel=(-.04, -.62, -.4), hip=(-4, 16, 0), wst=(-14, 16, -3), rh=(.45, -.05, -1.55), wd=cut(h, e)); e1 = P(h1, pel=(-.1, -.66, -.5), hip=(-4, 34, 0), wst=(-17, 42, -4), rh=(.12, -.2, -1.5), wd=cut(e, frm=h)); s1 = P(e1, hip=(-4, 36, 0), wst=(-18, 48, -4), wd=cut(s, frm=h))
    A['BoardingAxeSwing1'] = [(0, i, smooth), (.26, w1, out(2)), (.44, w1b, smooth), (.55, h1, inn(1.6)), (.61, e1, line), (.8, s1, out(3)), (1.05, MID(i), smooth), (1.3, i, smooth)]
    # Kapak 2: gagang diputar di genggaman, lalu ayunan balik kiri -> kanan dengan mata bilah di depan.
    a, h, e, s = (108, 6), (4, 2), (-88, 12), (-104, 16)
    w2 = P(s1, **{**COIL, 'lf': (-.5, 0, -1.0, 4, 0)}, pel=(-.12, -.5, -.1), hip=(-2, 44, 0), wst=(-8, 48, 0), rh=(.1, .1, -1.45), wd=cut(a, h))
    h2 = P(h1, hip=(-3, 4, 0), wst=(-12, 6, 2), rh=(.35, .0, -1.55), wd=cut(h, e)); e2 = P(h2, pel=(.08, -.55, -.35), hip=(-2, -22, 0), wst=(-6, -30, 4), rh=(.6, .1, -1.4), wd=cut(e, frm=h)); s2 = P(e2, wst=(-4, -38, 4), wd=cut(s, frm=h))
    A['BoardingAxeSwing2'] = [(0, s1, smooth), (.22, w2, out(1.6)), (.35, P(w2, wst=(-6, 53, 0), wd=cut((114, 8), h)), smooth), (.45, h2, inn(1.6)), (.51, e2, line), (.7, s2, out(3)), (1.2, i, smooth)]
    # Kapak 3: diangkat ke atas kepala, dihantam lurus ke tanah, menancap, dicabut.
    up, top, low = (-168, 50), (-6, 66), (0, -14); dn = dict(rf=(.62, .25, 1.05, -22, -40), lf=(-.52, 0, -1.25, 4, 0))
    w3 = P(i, rf=(.6, 0, .7, -30, 0), lf=(-.5, 0, -.5, 4, 0), pel=(.05, -.05, .3), hip=(3, -10, 0), wst=(11, -8, 0), rh=(.45, 1.4, -1.2), wd=cut(up, top)); w3b = P(w3, pel=(.05, -.02, .36), wst=(15, -10, 0), wd=cut((-168, 42), top))
    m3 = P(i, **dn, pel=(.02, -.4, -.1), hip=(-3, 0, 0), wst=(-6, 2, 0), head=(-4, 0), rh=(.45, .8, -1.55), wd=cut(top, low))
    h3 = P(m3, pel=(0, -.98, -.4), hip=(-12, 8, 0), wst=(-30, 10, 0), head=(-10, 0), rh=(.4, .3, -1.6), wd=cut(low, frm=top)); st3 = P(h3, pel=(0, -1.04, -.5), wst=(-32, 10, 0)); pull = P(h3, pel=(.06, -.6, -.1), hip=(-6, 0, 0), wst=(-10, -4, 0), rh=(.45, -.1, -1.5), wd=cut((-14, 4), frm=top))
    A['BoardingAxeSwing3'] = [(0, s2, smooth), (.3, w3, out(1.6)), (.5, w3b, smooth), (.58, m3, inn(1.5)), (.64, h3, line), (.70, st3, out(2)), (.98, st3, line), (1.2, pull, inn(1.4)), (1.6, i, smooth)]
    # Cleave Down: sama, lebih dalam dan lebih lama ditahan.
    cu = P(w3, pel=(.05, .02, .3), wst=(14, -10, 0), rh=(.5, 1.45, -1.2), wd=cut((-160, 50), top)); cb = P(cu, pel=(.05, -.12, .46), wst=(20, -12, 0), hip=(5, -18, 0), wd=cut((-160, 36), top))
    hc = P(h3, pel=(0, -1.12, -.62), wst=(-34, 16, 0), rh=(.45, .5, -1.6), wd=cut((0, -16), frm=top)); hs = P(hc, pel=(0, -1.17, -.62))
    A['BoardingAxeCleaveDown'] = [(0, i, smooth), (.3, cu, out(1.8)), (.7, cb, smooth), (.78, P(m3, rh=(.45, .75, -1.6), pel=(.02, -.35, -.1)), inn(1.6)), (.84, hc, line), (.88, hs, line), (1.18, hs, line), (1.4, pull, inn(1.3)), (1.75, i, smooth)]
    # Belati: badan turun dulu, tangan terus terbawa.
    d = rest('DualDagger'); low = dict(rf=(.62, .1, 1.0, -26, -22), lf=(-.55, 0, -.95, 6, 0)); a, h, e, s = (-118, 12), (0, 0), (84, -14), (100, -16); M = lambda q: (-q[0], q[1])
    g = dict(lh=(-1.35, -.15, -1.1), ld=(25, 20, 90)); g2 = dict(rh=(1.35, -.15, -1.1), wd=(-25, 20, 90))
    w = P(d, **g, **low, pel=(.12, -.62, .1), hip=(0, -28, 0), wst=(-10, -36, 0), rh=(1.6, .35, -.5), wd=cut(a, h)); b = P(d, **g, **low, pel=(-.03, -.78, -.42), hip=(-3, 10, 0), wst=(-20, 16, 0), rh=(.9, .05, -1.5), wd=cut(h, e)); c = P(b, pel=(-.08, -.8, -.5), hip=(-3, 24, 0), wst=(-21, 42, 0), rh=(.55, -.15, -1.4), wd=cut(e, frm=h), lh=(-1.65, .1, -.5), ld=(70, 12, 90)); cs = P(c, wst=(-20, 48, 0), wd=cut(s, frm=h))
    A['DualDaggerSlashR'] = [(0, d, smooth), (.08, P(w, hip=(0, -12, 0), wst=(-5, -14, 0), pel=(.05, -.3, .05), rh=(1.75, -.4, -.45), wd=(-30, -6, 90), lh=(-1.6, -.5, -.7), ld=(12, -8, 90)), line), (.17, w, out(2)), (.26, P(w, wst=(-10, -41, 0)), smooth), (.35, b, inn(1.6)), (.40, c, line), (.55, cs, out(3)), (.85, d, smooth)]
    w2 = P(cs, wst=(-14, 46, 0), pel=(-.1, -.72, -.38), lh=(-1.6, .35, -.5), ld=cut(M(a), h), rh=(.75, -.2, -1.3), wd=(60, 5, 90)); b2 = P(b, **g2, hip=(-3, -4, 0), wst=(-20, -12, 0), lh=(-.9, .05, -1.5), ld=cut(h, M(e))); c2 = P(b2, hip=(-3, -20, 0), wst=(-20, -40, 0), lh=(-.55, -.15, -1.4), ld=cut(M(e), frm=h), rh=(1.65, .1, -.5), wd=(-70, 12, 90))
    A['DualDaggerSlashL'] = [(0, cs, smooth), (.12, w2, out(2)), (.19, P(w2, wst=(-14, 50, 0)), smooth), (.28, b2, inn(1.6)), (.33, c2, line), (.48, P(c2, wst=(-19, -46, 0), ld=cut(M(s), frm=h)), out(3)), (.8, d, smooth)]
    # Pedang besar 1: sapuan kanan -> kiri.
    s = rest('CaptainsGreatsword'); a, h, e, f = (-142, 16), (-6, -4), (56, -8), (70, 6)
    w = P(s, **COIL, pel=(.16, -.5, .32), hip=(0, -40, 0), wst=(3, -44, 3), rh=(.6, .0, -1.35), wd=cut(a, (-80, 5))); wb = P(w, pel=(.18, -.6, .4), wst=(4, -50, 3), wd=cut((-150, 18), (-80, 5)))
    m = P(s, **LUNGE, pel=(.05, -.66, -.1), hip=(-2, -4, 0), wst=(-6, -6, 0), rh=(.6, -.1, -1.5), wd=cut((-72, 4), h)); b = P(m, pel=(-.04, -.72, -.45), hip=(-4, 24, 0), wst=(-12, 26, -3), rh=(.5, -.1, -1.6), wd=cut(h, e)); c = P(b, pel=(-.12, -.74, -.55), hip=(-4, 40, 0), wst=(-14, 46, -4), rh=(.3, -.15, -1.55), wd=cut(e, frm=h)); dr = P(c, pel=(-.16, -.7, -.5), hip=(-3, 42, 0), wst=(-13, 52, -4), rh=(.25, -.1, -1.55), wd=cut(f, frm=h))
    A['CaptainsGreatswordSlash'] = [(0, s, smooth), (.32, w, out(1.6)), (.54, wb, smooth), (.63, m, inn(1.8)), (.69, b, line), (.76, c, line), (.98, dr, out(2.5)), (1.65, s, smooth)]
    # 2: lanjutan. Badan membuka, sapuan balik kiri -> kanan.
    a, h, e, f = (106, 14), (14, 0), (-74, 6), (-92, 16)
    w2 = P(dr, pel=(-.14, -.62, -.2), hip=(-2, 46, 0), wst=(-7, 48, 0), rh=(.1, -.05, -1.45), wd=cut(a, h)); w2b = P(w2, wst=(-6, 53, 0), wd=cut((112, 16), h))
    b2 = P(s, **LUNGE, pel=(0, -.72, -.4), hip=(-3, -2, 0), wst=(-11, -6, 2), rh=(.45, -.15, -1.55), wd=cut(h, e)); c2 = P(b2, pel=(.1, -.68, -.35), hip=(-2, -24, 0), wst=(-6, -32, 4), rh=(.55, -.1, -1.45), wd=cut(e, frm=h)); d2 = P(c2, wst=(-4, -40, 4), wd=cut(f, frm=h))
    A['CaptainsGreatswordSlash2'] = [(0, dr, smooth), (.24, w2, out(1.6)), (.42, w2b, smooth), (.54, b2, inn(1.7)), (.61, c2, line), (.84, d2, out(2.6)), (1.5, s, smooth)]
    # 3: penutup. Diangkat melewati kepala, dihantam ke tanah, menancap, ditarik.
    up, top, low = (-172, 48), (-2, 66), (0, -13)
    r3 = P(s, rf=(.6, 0, .7, -30, 0), lf=(-.5, 0, -.5, 4, 0), pel=(.05, -.05, .3), hip=(3, -18, 0), wst=(10, -14, 0), rh=(.55, 1.4, -1.25), wd=cut(up, top)); r3b = P(r3, pel=(.05, -.02, .38), wst=(15, -16, 0), wd=cut((-158, 38), top))
    t3 = P(r3, **dn, pel=(.02, -.45, -.1), hip=(-4, 0, 0), wst=(-8, 2, 0), head=(-4, 0), rh=(.45, .8, -1.55), wd=cut(top, low)); l3 = P(t3, pel=(0, -1.0, -.45), hip=(-10, 2, 0), wst=(-28, 2, 0), head=(-10, 0), rh=(.4, .3, -1.6), wd=cut(low, frm=top)); l3b = P(l3, pel=(0, -1.06, -.5), wst=(-30, 2, 0)); p3 = MID(s, -30, 14)
    A['CaptainsGreatswordSlash3'] = [(0, d2, smooth), (.34, r3, out(1.6)), (.6, r3b, smooth), (.7, t3, inn(1.6)), (.77, l3, line), (.82, l3b, line), (1.1, l3b, line), (1.42, p3, inn(1.2)), (1.8, s, smooth)]
    # Lion Leap: jongkok, salto ke depan dengan pedang di atas kepala, membanting. Waktu = Config Leap.
    s = P(s, flip=(0,)); f1 = dict(flip=(-360,)); fly = dict(rf=(.5, 1.5, -.8, -20, 0), lf=(-.5, 1.3, -.7, -25, 0)); t2 = P(r3, rh=(.5, .85, -1.55))
    cr = P(r3, flip=(0,), rf=(.7, 0, .6, -20, 0), lf=(-.6, 0, -.6, 4, 0), pel=(0, -1.0, .2), hip=(-14, -20, 0), wst=(-14, -16, 0), rh=(.7, .1, -1.3), wd=cut((-140, 24), top), head=(4, 0))
    tk = P(t2, flip=(-20,), pel=(0, .8, -.2), hip=(-8, 0, 0), wst=(8, 0, 0), rf=(.5, .5, .75, -50, 0), lf=(-.5, 1.25, -.8, -10, 0), wd=cut((-165, 50), top)); ap = P(t2, **fly, pel=(0, 3.4, 0), hip=(-14, 0, 0), wst=(-10, 0, 0), wd=cut((-165, 18), top), flip=(-190,), head=(-20, 0)); op = P(tk, pel=(0, 2.3, 0), hip=(4, 0, 0), wst=(10, 0, 0), flip=(-322,), wd=cut((-165, 44), top), head=(-10, 0))
    ld_ = P(l3, **f1); ld2 = P(l3b, pel=(0, -1.14, -.5), wst=(-32, 2, 0), **f1)
    # sudut terhadap badan: arah pedang ditulis seolah badan tegak, lalu ikut berputar bersama salto
    A['CaptainsGreatswordLeap'] = [(0, s, smooth), (.24, cr, smooth), (.42, tk, inn(1.6)), (.66, ap, line), (.82, op, line), (.89, P(op, pel=(0, .7, -.1), flip=(-352,), rh=(.45, .8, -1.55), wd=cut(top, low)), line), (.96, ld_, line), (1.02, ld2, out(2)), (1.4, ld2, line), (1.68, P(MID(s, -30, 30), **f1), inn(1.2)), (2.05, P(s, **f1), smooth)]
    # Sweep (Mastery): dicabut dari tanah, ditarik ke kanan, lalu sapuan dua tangan 230 derajat ke kiri.
    low_ = dict(rf=(.8, 0, .95, -40, 0), lf=(-.75, 0, -.85, 8, 0)); ws = P(w, **low_, pel=(.16, -.8, .2), rh=(.6, -.05, -1.35), wd=cut((-150, 6), (-80, 0))); ws2 = P(ws, pel=(.18, -.88, .3), wst=(4, -50, 3), wd=cut((-158, 8), (-80, 0)))
    dl = dict(rf=(.75, .15, 1.05, -20, -30), lf=(-.7, 0, -1.1, 6, 0)); q = lambda p, y: P(p, **dl, pel=np.array(p['pel']) - [0, .2, 0], wd=y); hh, ee, ff = (-6, -8), (56, -8), (70, 6)
    A['CaptainsGreatswordSweep'] = [(0, l3b, smooth), (.16, P(l3b, pel=(.08, -.8, -.1), hip=(-4, -16, 0), wst=(-10, -16, 0), rh=(.55, .1, -1.5), wd=cut((-60, 40), frm=(0, -5))), smooth), (.32, ws, smooth), (.42, ws2, smooth), (.51, q(m, cut((-76, 0), hh)), inn(1.6)), (.57, q(b, cut(hh, ee)), line), (.64, q(c, cut(ee, frm=hh)), line), (.84, P(dr, wd=cut(ff, frm=hh)), out(2.5)), (1.55, s, smooth)]
    A['CaptainsGreatswordSweep'] = [(t, {k_: v_ for k_, v_ in p_.items() if k_ != 'flip'}, e_) for t, p_, e_ in A['CaptainsGreatswordSweep']]
    # Tombak: ditarik ke belakang di sisi kanan pinggang (tidak pernah melintang di dada), lalu menusuk lurus dengan kuda-kuda panjang.
    k = rest('BoardingPike'); dn = dict(rf=(.62, .28, 1.05, -26, -42), lf=(-.45, 0, -1.4, 3, 0))
    r = P(k, rf=(.75, 0, .95, -45, 0), lf=(-.42, 0, -.7, 4, 0), pel=(.08, -.45, .35), hip=(0, -20, 0), wst=(-3, -14, 0), rh=(1.35, -.55, .0), wd=(14, 2, 0)); rb = P(r, two=(0,), lh=(-1.0, -.15, -1.35), pel=(.1, -.52, .48), wst=(-2, -17, 0), rh=(1.4, -.5, .08), wd=(12, 2, 0))
    md = P(k, **dn, two=(0,), pel=(.04, -.75, -.1), hip=(-3, 0, 0), wst=(-9, 0, 0), rh=(1.45, -.05, -.85), wd=(0, 1, 0), lh=(-1.6, -.1, -.6)); th = P(md, pel=(0, -.95, -.55), hip=(-6, 16, 0), wst=(-12, 18, 0), rh=(1.2, .15, -1.55), wd=(0, 0, 0), lh=(-1.75, -.1, .3)); tb = P(th, pel=(0, -.98, -.62), wst=(-13, 21, 0), lh=(-1.8, -.1, .5))
    A['BoardingPikeThrust'] = [(0, k, smooth), (.22, r, out(1.6)), (.36, rb, smooth), (.44, md, inn(1.6)), (.49, th, line), (.55, tb, out(2)), (.72, tb, line), (.92, P(md, pel=(.05, -.35, .1), hip=(-2, -8, 0), wst=(-3, -8, 0), rh=(1.4, -.5, -.5), wd=(8, 1, 0), lh=(-1.2, -.6, -1.0)), smooth), (1.15, k, smooth)]
    return A

NAMES = ('DualDaggerSlashR', 'DualDaggerSlashL', 'BoardingPikeThrust', 'CaptainsGreatswordSlash', 'CaptainsGreatswordSlash2', 'CaptainsGreatswordSlash3', 'CaptainsGreatswordLeap', 'CaptainsGreatswordSweep')

def aim_pose():   # membidik (Blunderbuss): lengan & dada dari pose siap tembak klip Shoot, ditahan
    d = json.load(open(f'{HERE}/../BlunderbussShoot_v6.json')); f = min(d['frames'], key=lambda f: abs(f['t'] - AIM_AT)); W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items()}; I = (np.eye(3), np.zeros(3))
    T = {n: W.get(J[n][0], I)[0].T @ W[n][0] for n in W}; save('BlunderbussAim', [dict(t=t, pelvis=f['pelvis'], W=W, T=T, two=1.) for t in (0, .5, 1.)], True, ARMS, prio=3)
AIM_AT = 1.2   # detik klip Shoot yang pinggulnya sama dengan Idle
CARRY = json.load(open(os.environ.get('CARRY', f'{HERE}/carry.json')))   # lengan hasil carry_fit.py
def held(t):   # satu pose bersih (tanpa gerak) -> lengan di ruang dada
    if t in CARRY: return {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in CARRY[t]['arms'].items()}
    import pose_kit as k; keep, k.save = k.save, lambda *a, **b: None; W = clip(t + 'Held', [(0, IDLE[t], line), (.2, IDLE[t], line)], OFF(t), tool=t, loop=t != 'Blunderbuss')[5]['W']; k.save = keep; r, c = W['UpperTorso']
    return {n: (r.T @ W[n][0], r.T @ (W[n][1] - c)) for n in ARMS if n not in ('UpperTorso', 'Head')}
def resting(t):   # lengan dari pose diam yang sudah jadi (<Tool>Idle.json), supaya jalan & sprint memegang persis sama
    d = json.load(open(f'{HERE}/../{t}Idle.json')); assert 'soft' not in d, f'{t}Idle sudah lewat soft_hands.py: bangun ulang dulu dengan stage/build.py'; W = d['frames'][0]['W']; W = {n: np.array(m) for n, m in W.items()}; U = W['UpperTorso']
    return {n: (U[:, :3].T @ W[n][:, :3], U[:, :3].T @ (W[n][:, 3] - U[:, 3])) for n in ARMS if n not in ('UpperTorso', 'Head')}
SETTLE = dict(BoardingAxe=3.4, BoardingPike=3, Blunderbuss=2.6, CaptainsGreatsword=1, DualDagger=0)   # derajat: senjata turun sesaat sesudah kaki mendarat, supaya beratnya terasa
def arms_only(t):   # klip lengan saja (melompat, berenang, duduk) dari pose diam yang dibuat di stage/
    d = json.load(open(f'{HERE}/../{t}Idle.json')); F = []; I = (np.eye(3), np.zeros(3))
    for f in d['frames']: W = {n: (np.array(m)[:, :3], np.array(m)[:, 3]) for n, m in f['W'].items()}; F.append(dict(t=f['t'], pelvis=f['pelvis'], W=W, T={n: W.get(J[n][0], I)[0].T @ W[n][0] for n in W}, two=f.get('two', 0.)))
    save(t + 'Air', F, True, ARMS)
def upper_only(t, n):   # klip dari stage/ yang di game hanya menggerakkan badan atas (membidik sambil melangkah)
    d = json.load(open(f'{HERE}/../{t}{n}.json')); I = (np.eye(3), np.zeros(3)); F = []
    for f in d['frames']: W = {k: (np.array(m)[:, :3], np.array(m)[:, 3]) for k, m in f['W'].items()}; F.append(dict(t=f['t'], pelvis=f['pelvis'], W=W, T={k: W.get(J[k][0], I)[0].T @ W[k][0] for k in W}, two=0.))
    save(t + n, F, True, ARMS, prio=3)
def make(job):
    t, n = job; p = IDLE[t]
    if n in SIDLE: L = CYCLE if n == 'ToolShuffle' else gait_of('walk').T; F = clip(n, [(0, STAND, line), (L, STAND, line)], OFF(t), warp=sidle(*SIDLE[n]), loop=True, tool=t); save(n, F, True, LEGS if n == 'ToolShuffle' else SIDLED, prio=5 if n == 'ToolShuffle' else 3); return
    if n in ('StrafeLeft', *CARRIED_SIDLE):
        L = gait_of('walk').T; a = CARRIED_SIDLE['StrafeRight' if n == 'StrafeLeft' else n]; F = clip(t + n, [(0, p, line), (L, p, line)], OFF(t), warp=sidle(*a, chest=sum(p[k][1] for k in ('hip', 'wst'))), loop=True, tool=t, carry=(held(t), None))
        if n == 'StrafeLeft': F = [{**f, 't': round(L - f['t'], 4)} for f in F[::-1]]; save(t + n, F, True)
        save(t + n, F, True, SIDLED, prio=3); return
    if n == 'Aim': return aim_pose()
    if n == 'AimWalk': return upper_only(t, n)
    if n == 'Air': return arms_only(t)
    if t in ('Bare', 'Cutlass', 'Flintlock'):   # tangan kosong & alat satu tangan: hanya jalan & sprint
        T = gait_of(n.lower()).T; clip(t + n, [(0, p, line), (T, p, line)], OFF(t), warp=stroll(t, n.lower()), loop=True, tool=t, carry=(swinging(t + n, n.lower()), None)); return
    gun = t != 'DualDagger' and n in ('Idle', 'Walk', 'Sprint') and (held(t) if n == 'Idle' or t in CARRY else resting(t))
    if n == 'Idle' and t == 'DualDagger': F = clip(t + n, [(0, p, line), (3.2, p, line)], OFF(t), warp=breathe, loop=True, tool=t, carry=(hanging, None)); save(t + 'Air', F, True, ARMS)
    elif n == 'Idle': F = clip(t + n, [(0, p, line), (3.2, p, line)], OFF(t), warp=heave if t in CARRY else breathe, loop=True, tool=t, carry=gun and (gun, lambda x: (1.2 if t == 'Blunderbuss' else 0 if t in CARRY else .5) * np.sin(2 * np.pi * x / 3.2 - .7))); save(t + 'Air', F, True, ARMS)
    elif n in ('Walk', 'Sprint'):
        T = gait_of(n.lower()).T; tilt = dict(Blunderbuss=14, BoardingAxe=2, CaptainsGreatsword=0, BoardingPike=10).get(t, 0)
        if t == 'BoardingAxe' and n == 'Sprint': tilt = 11   # badan condong: tangan diangkat supaya paha tidak mengenainya
        if t == 'BoardingPike' and n == 'Sprint': tilt = 10   # badan condong: mata tombak diangkat supaya tidak menunduk ke tanah
        F = clip(t + n, [(0, p, line), (T, p, line)], OFF(t), warp=stroll(t, n.lower()), loop=True, tool=t, carry=(swinging(t + n, n.lower()), None) if t == 'DualDagger' else gun and (gun, lambda x: tilt + SETTLE[t] * -np.cos(4 * np.pi * (x / T - .2))))
        if t == 'DualDagger' and n == 'Walk': save('ToolStride', F, True, LEGS, prio=5)
    else: K = attacks()[n]; same = lambda p: np.allclose(p['rh'], rest(t)['rh']); clip(n, K, OFF(t), lead=True, tool=t, pin=(same(K[0][1]), same(K[-1][1])), elbow=elbows(t))

if __name__ == '__main__':   # python tool_clips.py [Tool | Klip ...]: tiap klip dikerjakan terpisah, sejajar
    from multiprocessing import Pool
    jobs = [(t, n) for t in IDLE for n in ('Walk', 'Sprint') + (() if t == 'Bare' else ('Air',) if t in ('Cutlass', 'BoardingAxe', 'BoardingPike') else ('Air', 'AimWalk') if t == 'Flintlock' else ('Idle',)) + (*(n for n in NAMES if n.startswith(t)), *(('StrafeLeft', *CARRIED_SIDLE) if t in TWIST else ()), *(('Aim',) if t == 'Blunderbuss' else SIDLE if t == 'DualDagger' else ()))]; want = sys.argv[1:]
    jobs = [(t, n) for t, n in jobs if not want or t in want or n in want or t + n in want]
    first = [j for j in jobs if j[1] == 'Idle']; later = [j for j in jobs if j not in first]
    with Pool(min(8, len(jobs))) as pool: pool.map(make, first, 1); pool.map(make, later, 1)   # jalan & serangan memakai hasil Idle
