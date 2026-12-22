# Klip Idle, Walk, Air semua tool + serangan biasa (acuan: vault Ref_Nightreign_Attacks). python tool_clips.py [Tool ...]
# Skill (Cleave, Charge, Vault, Pounce, Leap, Sweep) & tembakan Blunderbuss tetap di <tool>_moves.py.
import json, os, sys
for k in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[k] = '1'   # satu klip satu inti
from pose_kit import *
STAND = dict(pel=(.04, -.09, 0), hip=(0, -10, 0), wst=(-2, 4, 0), head=(-1, 0), rf=(.56, 0, .3, -20, 0), lf=(-.48, 0, -.28, 6, 0), rh=(1.5, -.9, -.3), wd=(0, -40, 0), two=(0,), grip=(0,), lh=(-1.48, -1.0, -.12), ld=(0, -72, 0))
P = lambda b, **k: {**b, **k}
IDLE = dict(
    DualDagger=P(STAND, rh=(1.55, -.86, -.42), wd=(-6, -40, 90), lh=(-1.55, -.9, -.3), ld=(8, -46, 90)),
    BoardingAxe=P(STAND, rh=(1.05, .3, -1.15), wd=(-165, 20, 180)),
    CaptainsGreatsword=P(STAND, rh=(1.3, .3, -.95), wd=(-165, 20, 180)),
    BoardingPike=P(STAND, wst=(-2, -2, 0), rh=(1.52, -.84, -.12), wd=(-14, -19, 0)),
    Blunderbuss=P(STAND, wst=(-3, -8, 0), rh=(1.2, -.95, -.75), wd=(48, 10, 0), two=(1,), grip=(1.0,)))
def breathe(t, v, T=3.2):
    b = np.sin(2 * np.pi * t / T); v['wst'] = v['wst'] + np.array([1.3 * b, 0, 0]); v['pel'] = v['pel'] + np.array([0, .018 * b, 0]); v['rh'] = v['rh'] + np.array([0, .025 * b, 0]); v['lh'] = v['lh'] + np.array([0, .025 * b, 0]); v['wd'] = v['wd'] + np.array([0, 1.2 * np.sin(2 * np.pi * t / T - .7), 0])
def stroll(tool):
    def f(t, v):
        c, s, b = gait(t, v, sway=.55 if tool == 'Blunderbuss' else .8 if tool != 'DualDagger' else 1); lag = np.cos(2 * np.pi * (t / CYCLE - .06)); fall = -np.cos(4 * np.pi * (t / CYCLE - .2))
        # fase 0 = kaki kanan di depan, jadi tangan kiri di depan
        L = np.array([-1.42 + .22 * (c + 1) / 2, -.72 + .28 * c, -.35 - .72 * c]); v['lh'], v['ld'] = L, np.array([-10 - 12 * c, 8 + 22 * c, 20])
        if tool == 'DualDagger': v['rh'] = np.array([1.42 - .2 * (1 - c) / 2, -.72 - .26 * c, -.35 + .7 * c]); v['wd'] = np.array([12, -14 - 22 * lag, 90]); v['ld'] = np.array([-12, -14 + 22 * lag, 90])
        elif tool == 'Blunderbuss': v['rh'] = v['rh'] + np.array([.05 * c, .05 * fall, .05 * c]); v['wd'] = v['wd'] + np.array([4 * lag, 2.5 * fall, 0])
        elif tool == 'BoardingPike': v['rh'] = np.array([1.5, -.78, -.12 + .3 * c]); v['wd'] = np.array([-3, 7 + 2.5 * fall, 0])
        else:   # dipikul di bahu: senjata menempel pada DADA (bukan dunia), jadi bahu, siku, dan gagang bergerak bersama
            q = rest(tool); d0 = eul(*q['hip']) @ eul(*q['wst']); v['rh'] = q['rh'] + np.array([0, .02 * fall, .02 * c]); v['wd'] = eul(*v['hip']) @ eul(*v['wst']) @ eul(1.5 * fall, 1.5 * lag, 0) @ d0.T @ q['wd']
    return f
ARMS = ('UpperTorso', 'Head', *(s + p for s in ('Right', 'Left') for p in ('UpperArm', 'LowerArm', 'Hand')))
LEGS = ('LowerTorso', *(s + p for s in ('Right', 'Left') for p in ('UpperLeg', 'LowerLeg', 'Foot')))   # ToolStride: kaki saja, menimpa serangan sambil berjalan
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
    HOME = lambda q: P(q, pel=(.04, -.25, -.05), hip=(-2, -6, 0), wst=(-4, 2, 0), rh=(1.2, -.15, -1.3), wd=cut((-24, 66), (-10, 20)), lh=(-1.6, -.6, -.5))   # jalan pulang: senjata tegak di depan (mata bilah ke depan, sama seperti di bahu), baru ke bahu
    # Kapak 1: bacokan miring kanan atas -> kiri bawah.
    a, m, h, e, s = (-138, 42), (-70, 20), (0, -8), (78, -24), (96, -28)
    w1 = P(i, **COIL, pel=(.14, -.42, .28), hip=(0, -34, 0), wst=(3, -36, 3), rh=(1.5, .85, -.6), wd=cut(a, m), lh=FWD); w1b = P(w1, pel=(.16, -.5, .34), wst=(4, -42, 3), wd=cut((-146, 44), m))
    h1 = P(i, **LUNGE, pel=(-.04, -.62, -.4), hip=(-4, 16, 0), wst=(-14, 16, -3), rh=(.85, -.05, -1.45), wd=cut(h, e), lh=(-1.7, -.2, -.3)); e1 = P(h1, pel=(-.1, -.66, -.5), hip=(-4, 34, 0), wst=(-17, 40, -4), rh=(.5, -.25, -1.4), wd=cut(e, frm=h), lh=OUT); s1 = P(e1, hip=(-4, 36, 0), wst=(-18, 46, -4), wd=cut(s, frm=h))
    A['BoardingAxeSwing1'] = [(0, i, smooth), (.26, w1, out(2)), (.44, w1b, smooth), (.55, h1, inn(1.6)), (.61, e1, line), (.8, s1, out(3)), (1.02, HOME(i), smooth), (1.3, i, smooth)]
    # Kapak 2: gagang diputar di genggaman, lalu ayunan balik kiri -> kanan dengan mata bilah di depan.
    a, h, e, s = (138, 4), (4, 2), (-88, 12), (-106, 16)
    w2 = P(s1, **{**COIL, 'lf': (-.5, 0, -1.0, 4, 0)}, pel=(-.12, -.5, -.1), hip=(-2, 40, 0), wst=(-8, 44, 0), rh=(.42, .1, -1.35), wd=cut(a, h), lh=(-1.7, -.35, .1))
    h2 = P(h1, hip=(-3, 4, 0), wst=(-12, 6, 2), rh=(.8, .05, -1.5), wd=cut(h, e), lh=(-1.6, -.2, -.6)); e2 = P(h2, pel=(.08, -.55, -.35), hip=(-2, -22, 0), wst=(-6, -30, 4), rh=(1.35, .1, -1.15), wd=cut(e, frm=h), lh=(-1.6, .1, -.8)); s2 = P(e2, wst=(-4, -38, 4), wd=cut(s, frm=h))
    A['BoardingAxeSwing2'] = [(0, s1, smooth), (.22, w2, out(1.6)), (.35, P(w2, wst=(-6, 49, 0), wd=cut((146, 6), h)), smooth), (.45, h2, inn(1.6)), (.51, e2, line), (.7, s2, out(3)), (.95, HOME(i), smooth), (1.2, i, smooth)]
    # Kapak 3: diangkat ke atas bahu, dihantam lurus ke tanah, menancap, dicabut.
    up, top, low = (-172, 44), (-6, 66), (0, -14)
    w3 = P(i, rf=(.6, 0, .7, -30, 0), lf=(-.5, 0, -.5, 4, 0), pel=(.05, -.05, .3), hip=(3, -16, 0), wst=(11, -14, 0), rh=(1.3, 1.45, -.7), wd=cut(up, top), lh=(-1.4, .35, -1.05)); w3b = P(w3, pel=(.05, -.02, .36), wst=(15, -17, 0), wd=cut((-172, 36), top))
    dn = dict(rf=(.62, .25, 1.05, -22, -40), lf=(-.52, 0, -1.25, 4, 0)); m3 = P(i, **dn, pel=(.02, -.4, -.1), hip=(-3, 0, 0), wst=(-6, 2, 0), head=(-4, 0), rh=(1.05, .85, -1.4), wd=cut(top, low), lh=(-1.6, -.1, -.5))
    h3 = P(m3, pel=(0, -.98, -.4), hip=(-12, 8, 0), wst=(-30, 10, 0), head=(-10, 0), rh=(.8, .1, -1.55), wd=cut(low, frm=top), lh=(-1.75, -.2, .45)); st3 = P(h3, pel=(0, -1.04, -.5), wst=(-32, 10, 0)); pull = P(h3, pel=(.06, -.6, -.1), hip=(-6, 0, 0), wst=(-10, -4, 0), rh=(1.1, -.1, -1.25), wd=cut((-8, 14), frm=top), lh=(-1.6, -.4, -.4))
    A['BoardingAxeSwing3'] = [(0, s2, smooth), (.3, w3, out(1.6)), (.5, w3b, smooth), (.58, m3, inn(1.5)), (.64, h3, line), (.70, st3, out(2)), (.98, st3, line), (1.16, pull, inn(1.4)), (1.38, HOME(i), smooth), (1.6, i, smooth)]
    # Cleave Down: sama, dua tangan dan lebih dalam.
    T = dict(two=(1,), grip=(-.62,)); cu = P(w3, **T, pel=(.05, .02, .3), wst=(14, -10, 0), rh=(.5, 1.45, -1.2), wd=cut((-160, 50), top)); cb = P(cu, pel=(.05, -.12, .46), wst=(20, -12, 0), hip=(5, -18, 0), wd=cut((-160, 36), top))
    hc = P(h3, **T, pel=(0, -1.12, -.62), wst=(-34, 22, 0), rh=(.45, .5, -1.6), wd=cut((0, -16), frm=top)); hs = P(hc, pel=(0, -1.17, -.62))
    A['BoardingAxeCleaveDown'] = [(0, P(i, grip=(-.62,)), smooth), (.3, cu, out(1.8)), (.7, cb, smooth), (.78, P(m3, **T, rh=(.45, .75, -1.6), pel=(.02, -.35, -.1)), inn(1.6)), (.84, hc, line), (.88, hs, line), (1.14, hs, line), (1.24, P(hs, two=(0,), lh=(-1.55, -.2, -1.1), pel=(.03, -.95, -.4)), smooth), (1.36, P(pull, grip=(-.62,)), inn(1.3)), (1.54, P(HOME(i), grip=(-.62,)), smooth), (1.75, P(i, grip=(-.62,)), smooth)]
    # Belati: badan turun dulu, tangan terus terbawa.
    d = rest('DualDagger'); low = dict(rf=(.62, .1, 1.0, -26, -22), lf=(-.55, 0, -.95, 6, 0)); a, h, e, s = (-118, 12), (0, 0), (84, -14), (100, -16); M = lambda q: (-q[0], q[1])
    g = dict(lh=(-1.35, -.15, -1.1), ld=(25, 20, 90)); g2 = dict(rh=(1.35, -.15, -1.1), wd=(-25, 20, 90))
    w = P(d, **g, **low, pel=(.12, -.62, .1), hip=(0, -28, 0), wst=(-10, -36, 0), rh=(1.6, .35, -.5), wd=cut(a, h)); b = P(d, **g, **low, pel=(-.03, -.78, -.42), hip=(-3, 10, 0), wst=(-20, 16, 0), rh=(.9, .05, -1.5), wd=cut(h, e)); c = P(b, pel=(-.08, -.8, -.5), hip=(-3, 24, 0), wst=(-21, 42, 0), rh=(.55, -.15, -1.4), wd=cut(e, frm=h), lh=(-1.65, .1, -.5), ld=(70, 12, 90)); cs = P(c, wst=(-20, 48, 0), wd=cut(s, frm=h))
    A['DualDaggerSlashR'] = [(0, d, smooth), (.08, P(w, hip=(0, -12, 0), wst=(-5, -14, 0), pel=(.05, -.3, .05), rh=(1.75, -.4, -.45), wd=(-30, -6, 90), lh=(-1.6, -.5, -.7), ld=(12, -8, 90)), line), (.17, w, out(2)), (.26, P(w, wst=(-10, -41, 0)), smooth), (.35, b, inn(1.6)), (.40, c, line), (.55, cs, out(3)), (.85, d, smooth)]
    w2 = P(cs, wst=(-14, 46, 0), pel=(-.1, -.72, -.38), lh=(-1.6, .35, -.5), ld=cut(M(a), h), rh=(.75, -.2, -1.3), wd=(60, 5, 90)); b2 = P(b, **g2, hip=(-3, -4, 0), wst=(-20, -12, 0), lh=(-.9, .05, -1.5), ld=cut(h, M(e))); c2 = P(b2, hip=(-3, -20, 0), wst=(-20, -40, 0), lh=(-.55, -.15, -1.4), ld=cut(M(e), frm=h), rh=(1.65, .1, -.5), wd=(-70, 12, 90))
    A['DualDaggerSlashL'] = [(0, cs, smooth), (.12, w2, out(2)), (.19, P(w2, wst=(-14, 50, 0)), smooth), (.28, b2, inn(1.6)), (.33, c2, line), (.48, P(c2, wst=(-19, -46, 0), ld=cut(M(s), frm=h)), out(3)), (.8, d, smooth)]
    OVER = lambda q: P(q, rh=np.array(q['rh']) + [.12, .45, -.2], wd=cut((-140, 74), frm=(-24, 66)))   # tepat sebelum turun ke bahu
    # Pedang besar 1: dua tangan, sapuan kanan -> kiri. Dada selalu +-45 derajat di depan pedang supaya gagang tidak masuk dada.
    s = P(rest('CaptainsGreatsword'), grip=(-.8,)); T = dict(two=(1,)); a, h, e, f = (-146, 16), (-6, -4), (50, -8), (66, 48)
    w = P(s, **T, **COIL, pel=(.16, -.5, .32), hip=(0, -40, 0), wst=(3, -44, 3), rh=(.85, .0, -1.3), wd=cut(a, (-80, 5))); wb = P(w, pel=(.18, -.6, .4), wst=(4, -50, 3), wd=cut((-154, 18), (-80, 5)))
    m = P(s, **T, **LUNGE, pel=(.05, -.66, -.1), hip=(-2, -4, 0), wst=(-6, -6, 0), rh=(.75, -.1, -1.5), wd=cut((-72, 4), h)); b = P(m, pel=(-.04, -.72, -.45), hip=(-4, 24, 0), wst=(-12, 26, -3), rh=(.65, -.1, -1.6), wd=cut(h, e)); c = P(b, pel=(-.12, -.74, -.55), hip=(-4, 40, 0), wst=(-14, 46, -4), rh=(.55, -.2, -1.55), wd=cut(e, frm=h)); dr = P(c, two=(0,), lh=(-1.35, .1, -1.1), rh=(.6, .2, -1.5), pel=(-.16, -.7, -.5), hip=(-3, 44, 0), wst=(-13, 50, -4), wd=cut(f, frm=h))
    A['CaptainsGreatswordSlash'] = [(0, s, smooth), (.12, P(OVER(s), lh=(-1.3, -.2, -1.2), hip=(0, -14, 0), wst=(0, -14, 0), pel=(.06, -.2, .1)), smooth), (.32, w, out(1.6)), (.54, wb, smooth), (.63, m, inn(1.8)), (.69, b, line), (.76, c, line), (.98, dr, out(2.5)), (1.1, P(dr, two=(0,), lh=(-1.3, .1, -1.15), hip=(-3, 26, 0), wst=(-9, 30, -2), rh=(.8, -.1, -1.45), wd=cut((30, 64), frm=(66, 48))), smooth), (1.3, HOME(s), smooth), (1.48, OVER(s), smooth), (1.65, s, smooth)]
    # 2: lanjutan. Tangan kiri lepas, badan membuka, sapuan balik kiri -> kanan.
    a, h, e, f = (136, 26), (14, 0), (-70, 6), (-86, 48)
    w2 = P(dr, two=(0,), pel=(-.14, -.62, -.2), hip=(-2, 44, 0), wst=(-7, 46, 0), rh=(.42, -.1, -1.4), wd=cut(a, h), lh=(-1.7, -.3, .1)); w2b = P(w2, wst=(-6, 51, 0), wd=cut((144, 28), h))
    b2 = P(s, **LUNGE, two=(0,), pel=(0, -.72, -.4), hip=(-3, -4, 0), wst=(-11, -12, 2), rh=(.9, -.35, -1.45), wd=cut(h, e), lh=(-1.65, -.1, -.5)); c2 = P(b2, pel=(.1, -.68, -.35), hip=(-2, -26, 0), wst=(-6, -34, 4), rh=(1.5, -.25, -1.1), wd=cut(e, frm=h), lh=(-1.6, .1, -.85)); d2 = P(c2, rh=(1.7, -.2, -1.0), wst=(-4, -42, 4), wd=cut(f, frm=h))
    A['CaptainsGreatswordSlash2'] = [(0, dr, smooth), (.1, P(dr, two=(0,), rh=(.55, .35, -1.5), wd=cut((84, 76), frm=(66, 48))), line), (.24, w2, out(1.6)), (.42, w2b, smooth), (.54, b2, inn(1.7)), (.61, c2, line), (.84, d2, out(2.6)), (1.12, HOME(s), smooth), (1.32, OVER(s), smooth), (1.5, s, smooth)]
    # 3: penutup. Diangkat dua tangan melewati kepala, dihantam ke tanah, menancap, ditarik.
    up, top, low = (-158, 48), (-8, 64), (0, -13)
    r3 = P(s, **T, rf=(.6, 0, .7, -30, 0), lf=(-.5, 0, -.5, 4, 0), pel=(.05, -.05, .3), hip=(3, -18, 0), wst=(10, -14, 0), rh=(.55, 1.4, -1.25), wd=cut(up, top)); r3b = P(r3, pel=(.05, -.02, .38), wst=(15, -16, 0), wd=cut((-158, 38), top))
    t3 = P(r3, **dn, two=(0,), pel=(.02, -.45, -.1), hip=(-4, 0, 0), wst=(-8, 2, 0), head=(-4, 0), rh=(1.0, .85, -1.5), wd=cut(top, low), lh=(-.9, .3, -1.5)); l3 = P(t3, pel=(0, -1.0, -.45), hip=(-10, 2, 0), wst=(-28, 2, 0), head=(-10, 0), rh=(1.4, .35, -1.4), wd=cut(low, frm=top), lh=(-1.35, .1, -1.0)); l3b = P(l3, pel=(0, -1.06, -.5), wst=(-30, 2, 0), lh=(-1.7, 0, -.3)); p3 = HOME(s)
    A['CaptainsGreatswordSlash3'] = [(0, d2, smooth), (.13, P(HOME(s), rh=(1.3, .3, -1.35), hip=(0, -20, 0), wst=(0, -20, 0), wd=cut((-60, 72), frm=(-86, 48))), line), (.34, r3, out(1.6)), (.6, r3b, smooth), (.7, t3, inn(1.6)), (.77, l3, line), (.82, l3b, line), (1.1, l3b, line), (1.38, p3, inn(1.2)), (1.62, OVER(s), smooth), (1.8, s, smooth)]
    # Lion Leap: jongkok, salto ke depan dengan pedang di atas kepala, membanting. Waktu = Config Leap.
    s = P(s, flip=(0,)); f1 = dict(flip=(-360,)); fly = dict(rf=(.5, 1.5, -.8, -20, 0), lf=(-.5, 1.3, -.7, -25, 0)); t2 = P(r3, **T)
    cr = P(r3, two=(0,), flip=(0,), rf=(.7, 0, .6, -20, 0), lf=(-.6, 0, -.6, 4, 0), pel=(0, -1.0, .2), hip=(-14, -20, 0), wst=(-14, -16, 0), rh=(1.45, .2, -.95), wd=cut((-160, 18), top), lh=(-1.4, -.1, -1.0), head=(4, 0))
    tk = P(t2, flip=(-20,), pel=(0, .8, -.2), hip=(-8, 0, 0), wst=(8, 0, 0), rf=(.5, .5, .75, -50, 0), lf=(-.5, 1.25, -.8, -10, 0), wd=cut((-165, 50), top)); ap = P(t2, **fly, pel=(0, 3.3, 0), hip=(-14, 0, 0), wst=(-10, 0, 0), wd=cut((-165, 40), top), flip=(-190,), head=(-20, 0)); op = P(tk, pel=(0, 2.3, 0), hip=(4, 0, 0), wst=(10, 0, 0), flip=(-322,), wd=cut((-165, 44), top), head=(-10, 0))
    ld_ = P(l3, **f1); ld2 = P(l3b, pel=(0, -1.14, -.5), wst=(-32, 2, 0), **f1)
    # sudut terhadap badan: arah pedang ditulis seolah badan tegak, lalu ikut berputar bersama salto
    A['CaptainsGreatswordLeap'] = [(0, s, smooth), (.24, cr, smooth), (.42, tk, inn(1.6)), (.66, ap, line), (.82, op, line), (.89, P(op, pel=(0, .7, -.1), flip=(-352,), two=(0,), rh=(1.0, .85, -1.5), wd=cut(top, low), lh=(-.9, .3, -1.5)), line), (.96, ld_, line), (1.02, ld2, out(2)), (1.4, ld2, line), (1.66, P(HOME(s), **f1), inn(1.2)), (1.88, P(OVER(s), **f1), smooth), (2.05, P(s, **f1), smooth)]
    # Sweep (Mastery): dicabut dari tanah, ditarik ke kanan, lalu sapuan dua tangan 230 derajat ke kiri.
    low_ = dict(rf=(.8, 0, .95, -40, 0), lf=(-.75, 0, -.85, 8, 0)); ws = P(w, **low_, pel=(.16, -.8, .2), rh=(.85, -.1, -1.3), wd=cut((-158, 6), (-80, 0))); ws2 = P(ws, pel=(.18, -.88, .3), wst=(4, -50, 3), wd=cut((-168, 8), (-80, 0)))
    dl = dict(rf=(.75, .15, 1.05, -20, -30), lf=(-.7, 0, -1.1, 6, 0)); q = lambda p, y: P(p, **dl, pel=np.array(p['pel']) - [0, .2, 0], wd=y); hh, ee, ff = (-6, -8), (50, -8), (68, 48)
    A['CaptainsGreatswordSweep'] = [(0, P(l3b), smooth), (.16, P(l3b, pel=(.08, -.8, -.1), hip=(-4, -16, 0), wst=(-10, -16, 0), rh=(1.25, .35, -1.35), wd=cut((-60, 60), frm=(0, -5)), lh=(-1.1, .1, -1.3)), smooth), (.32, P(ws), smooth), (.42, ws2, smooth), (.51, q(m, cut((-76, 0), hh)), inn(1.6)), (.57, q(b, cut(hh, ee)), line), (.64, q(c, cut(ee, frm=hh)), line), (.84, P(dr, wd=cut(ff, frm=hh)), out(2.5)), (.98, P(dr, two=(0,), lh=(-1.3, .1, -1.15), hip=(-3, 26, 0), wst=(-9, 30, -2), rh=(.8, .05, -1.45), wd=cut((30, 64), frm=(68, 48))), smooth), (1.14, HOME(P(s)), smooth), (1.32, OVER(s), smooth), (1.55, s, smooth)]
    A['CaptainsGreatswordSweep'] = [(t, {k_: v_ for k_, v_ in p_.items() if k_ != 'flip'}, e_) for t, p_, e_ in A['CaptainsGreatswordSweep']]
    # Tombak: ditarik ke belakang di sisi kanan pinggang (tidak pernah melintang di dada), lalu menusuk lurus dengan kuda-kuda panjang.
    k = rest('BoardingPike'); dn = dict(rf=(.62, .28, 1.05, -26, -42), lf=(-.45, 0, -1.4, 3, 0))
    r = P(k, rf=(.75, 0, .95, -45, 0), lf=(-.42, 0, -.7, 4, 0), pel=(.08, -.45, .35), hip=(0, -20, 0), wst=(-3, -14, 0), rh=(1.6, -.5, .2), wd=(0, 1, 0), lh=(-1.2, .1, -1.35)); rb = P(r, pel=(.1, -.52, .48), wst=(-2, -17, 0), rh=(1.62, -.46, .32), wd=(0, 2, 0))
    md = P(k, **dn, pel=(.04, -.75, -.1), hip=(-3, 0, 0), wst=(-9, 0, 0), rh=(1.45, -.05, -.85), wd=(0, 1, 0), lh=(-1.6, -.1, -.6)); th = P(md, pel=(0, -.95, -.55), hip=(-6, 16, 0), wst=(-12, 18, 0), rh=(1.2, .15, -1.55), wd=(0, 0, 0), lh=(-1.75, -.1, .3)); tb = P(th, pel=(0, -.98, -.62), wst=(-13, 21, 0), lh=(-1.8, -.1, .5))
    A['BoardingPikeThrust'] = [(0, k, smooth), (.22, r, out(1.6)), (.38, rb, smooth), (.44, md, inn(1.6)), (.49, th, line), (.55, tb, out(2)), (.72, tb, line), (.9, P(md, pel=(.05, -.35, .1), hip=(-2, -6, 0), wst=(-3, -6, 0), rh=(1.5, -.5, -.4), wd=(-5, -6, 0)), smooth), (1.15, k, smooth)]
    return A

NAMES = ('BoardingAxeSwing1', 'BoardingAxeSwing2', 'BoardingAxeSwing3', 'BoardingAxeCleaveDown', 'DualDaggerSlashR', 'DualDaggerSlashL', 'BoardingPikeThrust', 'CaptainsGreatswordSlash', 'CaptainsGreatswordSlash2', 'CaptainsGreatswordSlash3', 'CaptainsGreatswordLeap', 'CaptainsGreatswordSweep')

def held(t):   # satu pose bersih (tanpa gerak) -> lengan di ruang dada
    import pose_kit as k; keep, k.save = k.save, lambda *a, **b: None; W = clip(t + 'Held', [(0, IDLE[t], line), (.2, IDLE[t], line)], OFF(t), tool=t, loop=t != 'Blunderbuss')[5]['W']; k.save = keep; r, c = W['UpperTorso']
    return {n: (r.T @ W[n][0], r.T @ (W[n][1] - c)) for n in ARMS if n not in ('UpperTorso', 'Head')}
def make(job):
    t, n = job; p = IDLE[t]; gun = (t == 'Blunderbuss' and n in ('Idle', 'Walk') or t in ('BoardingAxe', 'CaptainsGreatsword') and n == 'Idle') and held(t)
    if n == 'Idle': F = clip(t + n, [(0, p, line), (3.2, p, line)], OFF(t), warp=breathe, loop=True, tool=t, carry=gun and (gun, lambda x: (1.2 if t == 'Blunderbuss' else .5) * np.sin(2 * np.pi * x / 3.2 - .7))); save(t + 'Air', F, True, ARMS)
    elif n == 'Walk':
        F = clip(t + n, [(0, p, line), (CYCLE, p, line)], OFF(t), warp=stroll(t), loop=True, tool=t, carry=gun and (gun, lambda x: (16 + 2.5 * -np.cos(4 * np.pi * (x / CYCLE - .2)))))
        if t == 'DualDagger': save('ToolStride', F, True, LEGS, prio=5)
    else: K = attacks()[n]; same = lambda p: np.allclose(p['rh'], rest(t)['rh']); clip(n, K, OFF(t), lead=True, tool=t, pin=(same(K[0][1]), same(K[-1][1])), elbow=elbows(t))

if __name__ == '__main__':   # python tool_clips.py [Tool | Klip ...]: tiap klip dikerjakan terpisah, sejajar
    from multiprocessing import Pool
    jobs = [(t, n) for t in IDLE for n in ('Walk', 'Idle', *(n for n in NAMES if n.startswith(t)))]; want = sys.argv[1:]
    jobs = [(t, n) for t, n in jobs if not want or t in want or n in want or t + n in want]
    first = [j for j in jobs if j[1] == 'Idle']; later = [j for j in jobs if j not in first]
    with Pool(min(8, len(jobs))) as pool: pool.map(make, first, 1); pool.map(make, later, 1)   # jalan & serangan memakai hasil Idle
