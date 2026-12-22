# Klip Idle, Walk, Air semua tool + serangan biasa (acuan: vault Ref_Nightreign_Attacks). python tool_clips.py [Tool ...]
# Skill (Cleave, Charge, Vault, Pounce, Leap, Sweep) & tembakan Blunderbuss tetap di <tool>_moves.py.
import sys
from pose_kit import *
STAND = dict(pel=(.04, -.09, 0), hip=(0, -10, 0), wst=(-2, 4, 0), head=(-1, 0), rf=(.56, 0, .3, -20, 0), lf=(-.48, 0, -.28, 6, 0), rh=(1.5, -.9, -.3), wd=(0, -40, 0), two=(0,), grip=(0,), lh=(-1.48, -1.0, -.12), ld=(0, -72, 0))
P = lambda b, **k: {**b, **k}
IDLE = dict(
    DualDagger=P(STAND, rh=(1.55, -.86, -.42), wd=(-6, -40, 90), lh=(-1.55, -.9, -.3), ld=(8, -46, 90)),
    BoardingAxe=P(STAND, rh=(1.3, .02, -.95), wd=(-158, 46, 0)),
    CaptainsGreatsword=P(STAND, rh=(1.12, .05, -.98), wd=(-166, 47, 90)),
    BoardingPike=P(STAND, wst=(-2, -2, 0), rh=(1.52, -.84, -.12), wd=(-14, -19, 0)),
    Blunderbuss=P(STAND, wst=(-3, -8, 0), rh=(.86, -.62, -.62), wd=(58, -14, 0), two=(1,), grip=(.95,)))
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
        else: v['rh'] = v['rh'] + np.array([0, .03 * fall, .03 * c]); v['wd'] = v['wd'] + np.array([2.5 * lag, 3 * fall, 0])
    return f
ARMS = ('UpperTorso', 'Head', *(s + p for s in ('Right', 'Left') for p in ('UpperArm', 'LowerArm', 'Hand')))
LEGS = ('LowerTorso', *(s + p for s in ('Right', 'Left') for p in ('UpperLeg', 'LowerLeg', 'Foot')))   # ToolStride: kaki saja, menimpa serangan sambil berjalan
OFF = lambda tool: (0, 0, 0) if tool == 'BoardingAxe' else (0, -.158, 0)
LUNGE = dict(rf=(.62, .22, .95, -24, -36), lf=(-.5, 0, -1.2, 4, 0)); COIL = dict(rf=(.62, 0, .75, -38, 0), lf=(-.5, 0, -.55, 4, 0))

def attacks():
    A = {}; i = P(IDLE['BoardingAxe'], two=(0,), grip=(-.45,)); two = dict(two=(1,), grip=(-.45,))
    # Kapak: ditarik ke belakang & ditahan, ayun <= 0,15 dtk, berat menyeret badan.
    w1 = P(i, **two, **COIL, pel=(.14, -.42, .28), hip=(0, -34, 0), wst=(3, -36, 3), rh=(.95, .45, .1), wd=(-142, 30, -75)); w1b = P(w1, pel=(.16, -.5, .34), wst=(4, -41, 3), wd=(-150, 33, -75))
    h1 = P(i, **two, **LUNGE, pel=(-.04, -.62, -.4), hip=(-4, 14, 0), wst=(-16, 12, -3), rh=(.4, -.1, -1.25), wd=(-8, -6, -75)); e1 = P(h1, pel=(-.1, -.66, -.5), hip=(-4, 32, 0), wst=(-20, 34, -4), rh=(-.3, -.5, -1.05), wd=(88, -20, -80)); s1 = P(e1, wst=(-22, 40, -4), wd=(104, -24, -80))
    A['BoardingAxeSwing1'] = [(0, i, smooth), (.24, w1, out(2)), (.44, w1b, smooth), (.55, h1, inn(1.6)), (.61, e1, line), (.8, s1, out(3)), (1.25, i, smooth)]
    w2 = P(s1, **two, pel=(-.12, -.5, -.2), hip=(-2, 38, 0), wst=(-8, 44, 0), rh=(-.45, .0, -.85), wd=(132, 4, -90)); h2 = P(h1, hip=(-3, 2, 0), wst=(-12, 0, 2), rh=(.35, .05, -1.3), wd=(6, 2, -90)); e2 = P(h2, pel=(.08, -.55, -.35), hip=(-2, -22, 0), wst=(-6, -34, 4), rh=(1.15, .15, -.75), wd=(-104, 14, -90)); s2 = P(e2, wst=(-4, -40, 4), wd=(-120, 18, -90))
    A['BoardingAxeSwing2'] = [(0, s1, smooth), (.2, w2, out(2)), (.35, P(w2, wst=(-6, 49, 0), wd=(142, 6, -90)), smooth), (.45, h2, inn(1.6)), (.51, e2, line), (.7, s2, out(3)), (1.15, i, smooth)]
    w3 = P(i, **two, rf=(.6, 0, .7, -30, 0), lf=(-.5, 0, -.5, 4, 0), pel=(.05, -.05, .3), hip=(3, -14, 0), wst=(13, -12, 0), rh=(.42, 1.28, -.35), wd=(-176, 38, 0)); w3b = P(w3, pel=(.05, -.02, .36), wst=(17, -14, 0), wd=(-178, 22, 0))
    h3 = P(i, **two, rf=(.62, .25, 1.05, -22, -40), lf=(-.52, 0, -1.25, 4, 0), pel=(0, -.98, -.4), hip=(-12, 6, 0), wst=(-34, 6, 0), head=(-10, 0), rh=(.3, -.3, -1.25), wd=(3, -9, 0)); m3 = P(h3, pel=(.02, -.4, -.1), hip=(-3, -2, 0), wst=(-4, 0, 0), head=(-4, 0), rh=(.3, .8, -1.2), wd=(0, 62, 0)); st3 = P(h3, pel=(0, -1.04, -.5), wst=(-36, 6, 0))
    pull = P(h3, pel=(.06, -.7, -.15), wst=(-14, -4, 0), rh=(.5, -.35, -.95), wd=(0, 10, 0))
    ic = P(i, wd=(-3, 128, 0)); A['BoardingAxeSwing3'] = [(0, P(s2, wd=(-120, 18, -90)), smooth), (.12, P(s2, rh=(1.0, .6, -.5), wst=(2, -28, 0), wd=(-60, 90, 40)), line), (.28, P(w3, wd=(0, 142, 0)), out(2)), (.5, P(w3b, wd=(0, 158, 0)), smooth), (.58, m3, inn(1.5)), (.64, h3, line), (.70, st3, out(2)), (.98, st3, line), (1.16, pull, inn(1.4)), (1.6, ic, smooth)]
    cu = P(w3b, wd=(0, 150, 0), pel=(.05, .02, .3)); cb = P(cu, pel=(.05, -.12, .46), wst=(22, -14, 0), hip=(5, -16, 0), wd=(0, 172, 0), rh=(.4, 1.22, -.2)); hc = P(h3, pel=(0, -1.12, -.62), wst=(-42, 6, 0), wd=(3, -11, 0))
    A['BoardingAxeCleaveDown'] = [(0, ic, smooth), (.28, cu, out(2)), (.7, cb, smooth), (.78, P(m3, pel=(.02, -.35, -.1), wd=(0, 70, 0)), inn(1.6)), (.84, hc, line), (.88, P(hc, pel=(0, -1.18, -.62)), line), (1.14, P(hc, pel=(0, -1.16, -.62)), line), (1.3, pull, inn(1.3)), (1.7, ic, smooth)]
    # Belati: badan turun dulu, tangan terus terbawa.
    d = IDLE['DualDagger']; low = dict(rf=(.62, .1, 1.0, -26, -22), lf=(-.55, 0, -.95, 6, 0)); g = dict(lh=(-1.0, -.1, -1.05), ld=(-35, 25, 90)); g2 = dict(rh=(1.0, -.1, -1.05), wd=(35, 25, 90))
    a = P(d, **g, **low, pel=(.12, -.62, .1), hip=(0, -26, 0), wst=(-12, -36, 0), rh=(1.55, .1, .35), wd=(-112, 8, 90)); b = P(d, **g, **low, pel=(-.03, -.78, -.42), hip=(-3, 8, 0), wst=(-24, 14, 0), rh=(.7, .0, -1.45), wd=(-2, 0, 90)); c = P(b, pel=(-.08, -.8, -.5), hip=(-3, 22, 0), wst=(-25, 40, 0), rh=(-.45, -.3, -1.15), wd=(98, -12, 90), lh=(-1.45, .0, -.2), ld=(60, 10, 90))
    A['DualDaggerSlashR'] = [(0, d, smooth), (.17, a, out(2)), (.26, P(a, wst=(-12, -41, 0)), smooth), (.35, b, inn(1.6)), (.40, c, line), (.55, P(c, wst=(-24, 46, 0), wd=(112, -14, 90)), out(3)), (.85, d, smooth)]
    a2 = P(c, wst=(-18, 44, 0), pel=(-.1, -.72, -.38), lh=(-1.6, .1, .25), ld=(112, 8, 90), rh=(-.2, -.25, -1.1), wd=(80, 0, 90)); b2 = P(b, **g2, hip=(-3, -2, 0), wst=(-24, -8, 0), lh=(-.7, .0, -1.45), ld=(2, 0, 90)); c2 = P(b2, hip=(-3, -16, 0), wst=(-24, -36, 0), lh=(.45, -.3, -1.15), ld=(-98, -12, 90), rh=(1.45, .0, -.2), wd=(-60, 10, 90))
    A['DualDaggerSlashL'] = [(0, P(c, wst=(-24, 44, 0)), smooth), (.12, a2, out(2)), (.19, P(a2, wst=(-18, 48, 0)), smooth), (.28, b2, inn(1.6)), (.33, c2, line), (.48, P(c2, wst=(-23, -42, 0), ld=(-112, -14, 90)), out(3)), (.8, d, smooth)]
    # Pedang besar: ditahan lama, sapuan cepat, badan terbawa berat.
    s = P(IDLE['CaptainsGreatsword'], grip=(-.75,)); T = dict(two=(1,), grip=(-.75,)); w = P(s, **T, **COIL, pel=(.16, -.5, .32), hip=(0, -36, 0), wst=(4, -40, 3), rh=(1.0, .3, .05), wd=(-150, 16, 90)); wb = P(w, pel=(.18, -.6, .4), wst=(5, -46, 3), wd=(-160, 18, 90))
    h = P(s, **T, **LUNGE, pel=(-.04, -.72, -.45), hip=(-4, 12, 0), wst=(-15, 10, -3), rh=(.4, -.1, -1.05), wd=(-12, -4, 90)); e = P(h, pel=(-.12, -.74, -.55), hip=(-4, 34, 0), wst=(-18, 38, -4), rh=(-.1, -.35, -.95), wd=(96, -8, 90)); dr = P(e, pel=(-.16, -.7, -.5), hip=(-3, 40, 0), wst=(-16, 48, -4), wd=(124, -12, 90))
    A['CaptainsGreatswordSlash'] = [(0, s, smooth), (.28, w, out(2)), (.56, wb, smooth), (.68, h, inn(1.6)), (.76, e, line), (1.02, dr, out(2.5)), (1.25, P(s, two=(1,), pel=(0, -.3, -.1), rh=(.7, .2, -1.1), wst=(-6, 8, 0), wd=(20, 78, 90)), smooth), (1.6, P(s, wd=(14, 133, 90)), smooth)]
    # Tombak: ditarik ke belakang pinggul, menusuk lurus dengan kuda-kuda panjang.
    k = P(IDLE['BoardingPike'], grip=(1.6,)); r = P(k, two=(1,), grip=(1.75,), rf=(.75, 0, .95, -55, 0), lf=(-.42, 0, -.7, 4, 0), pel=(.1, -.45, .4), hip=(0, -42, 0), wst=(-2, -30, 0), rh=(1.1, -.35, .55), wd=(0, 1, 0)); rb = P(r, pel=(.12, -.52, .55), rh=(1.1, -.32, .7))
    th = P(k, two=(0,), grip=(1.6,), rf=(.62, .28, 1.05, -26, -42), lf=(-.45, 0, -1.4, 3, 0), pel=(0, -.95, -.55), hip=(-6, 20, 0), wst=(-16, 26, 0), lh=(-1.65, -.15, .75), ld=(150, -10, 0), rh=(.75, .3, -1.5), wd=(0, 0, 0)); tb = P(th, pel=(0, -.98, -.62), wst=(-17, 30, 0))
    A['BoardingPikeThrust'] = [(0, k, smooth), (.2, r, out(2)), (.38, rb, smooth), (.48, th, inn(1.8)), (.55, tb, out(2)), (.72, tb, line), (.9, P(r, two=(0,), pel=(.05, -.35, .1), wst=(-2, -14, 0), rh=(1.3, -.5, .1), wd=(-5, -6, 0)), smooth), (1.15, k, smooth)]
    return A

if __name__ == '__main__':
    want = sys.argv[1:] or list(IDLE); att = attacks()
    for t in want:
        p = IDLE[t]; F = clip(t + 'Idle', [(0, p, line), (3.2, p, line)], OFF(t), warp=breathe, loop=True); save(t + 'Air', F, True, ARMS)
        F = clip(t + 'Walk', [(0, p, line), (CYCLE, p, line)], OFF(t), warp=stroll(t), loop=True)
        if t == 'DualDagger': save('ToolStride', F, True, LEGS, prio=5)
        for n, K in att.items():
            if n.startswith(t): clip(n, K, OFF(t), lead=True, length=dict(BoardingAxe=3.3, CaptainsGreatsword=6.9, BoardingPike=8).get(t, 0))
