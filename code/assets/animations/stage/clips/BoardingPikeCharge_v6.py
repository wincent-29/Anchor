# Charge Forth: merunduk mengunci tombak, lari menusuk, lalu dorongan akhir seperti Thrust yang lebih dalam dan pengereman di kuda-kuda.
# Config/Moves/BoardingPike.ChargeForth: laju 0,45-1,07 (16,7 stud, rata); Loop 0,55-0,87; dorongan 0,97-1,07; lanjut di 1,45.
# Lari = satu siklus (2 langkah) tepat selama Loop. Pose di 33 dan 52,2 disamakan di akhir, jadi langkahnya bisa diulang tanpa jahitan.
import os, sys
from mathutils import Vector as V
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from BoardingPikeThrust_v6 import Pose
TOOL, END = 'BoardingPike', 111
BEATS = dict(Tahan=8, Lepas=27, Lari=33, Ulang=52, Swish=56, KENA=60, Off=65, Lanjut=87)
FROM, TO = 33, 52.2; CYC = TO - FROM
# satu langkah kaki: (fase, depan, atas, tungkai jari turun). 0-0,30 = menapak: telapak diam di tanah saat badan lewat
GAIT = [(0, 1.25, 0, 8), (.15, -.05, 0, 0), (.3, -1.35, 0, -42), (.42, -1.6, .5, -66), (.58, -.75, .75, -52), (.74, .45, .7, -14), (.9, 1.35, .3, 12)]

def motion(k):
    D = 16.7; k.travel(27, 64, D, 1); p = Pose(k); H = lambda f, rot: k.body('HEAD', f, rot); ARMS = ('WEAPON', 'HAND_L', 'ELBOW_R', 'ELBOW_L')
    B, C = p.hips, p.chest
    B(7, -40, 2, (-.15, -.15, -.6)); B(24, -52, 4, (-.28, -.5, -1.0)); B(27, -46, 10, (-.3, -.2, -.95))
    beat = [(i / 4) for i in range(0, 6)]   # pinggul naik-turun dua kali per siklus, bergoyang sekali
    for u in beat: B(FROM + u * CYC, -28 + (6 if u * 4 % 4 == 1 else -6 if u * 4 % 4 == 3 else 0), 16, (-.3, .1, -.62 + (.09 if u * 4 % 2 else -.09)))
    B(61, -23, 17, (-.42, .6, -.92)); B(65, -22, 18, (-.42, .66, -1.0)); B(74, -26, 13, (-.4, .5, -.9)); B(87, -40, 3, (-.24, 0, -.62)); B(98, -16, 0, (-.04, -.05, -.24))
    C(8, -60, 2); C(24, -80, 8); C(28, -73, 15)
    for u in beat: C(FROM + u * CYC, -64, 20)
    C(62, -64, 22); C(66, -64, 23); C(75, -65, 18); C(88, -62, 4); C(100, -36, 1)
    H(9, (-2, -14, 0)); H(24, (-6, -18, 0)); H(32, (-10, -10, 0)); H(56, (-10, -10, 0)); H(66, (-12, -8, 0)); H(76, (-8, -10, 0)); H(90, (0, -10, 0)); H(103, (0, -2, 0))
    # Kaki: kuda-kuda terkunci -> lari -> kaki kiri menancap di depan, kanan menyeret jadi rem
    L, R = (-.75, 1.05), (.5, -1.35)
    p.foot('L', 4, (-.62, .7, .14), 4, 4); p.foot('L', 8, (*L, 0), 8); p.foot('L', 27, (*L, 0), 8); p.foot('R', 4, (.54, -.9, .1), -36, -14); p.foot('R', 8, (*R, 0), -52); p.foot('R', 24, (*R, 0), -50); p.foot('R', 26, (.48, -1.4, .28), -32, -44); p.foot('R', 28.5, (.44, -.6, .68), -12, -46)
    for s, x, off, a, b in (('L', -.62, .03, 29, 56.5), ('R', .42, .53, 30, 59)):   # fase kaki kiri di bingkai 27 = 0,03 (menapak di depan)
        for n in range(-1, 4):
            for ph, y, z, t in GAIT:
                f = 27 + (n + ph - off) * CYC
                if a <= f <= b: p.foot(s, f, (x, y, z), -6 if s == 'R' else 4, t)
    p.foot('L', 60.5, (-.72, 1.7, .12), 8, 12); p.foot('L', 62, (-.75, 1.8, 0), 8); p.foot('L', 64, (-.75, 1.8, 0), 8); p.foot('L', 88, (-.75, 1.8, 0), 8); p.foot('L', 95, (-.6, 1.0, .15), 4, -8); p.foot('L', 102, (-.48, .28, 0), 0)
    p.foot('R', 61, (.48, -1.2, 0), -20, -44); p.foot('R', 64, (.48, -1.25, 0), -34, -34); p.foot('R', 74, (.48, -1.25, 0), -38, -26); p.foot('R', 87, (.48, -1.25, 0), -46, -6); p.foot('R', 94, (.54, -.9, .13), -36, -10); p.foot('R', 101, (.56, -.3, 0), -24)
    # Tombak: dikunci di sisi badan selama lari (menempel di dada, jadi tidak goyang), lalu didorong lurus
    W = lambda f, hand, grip: p.pike(f, V(hand), (5, 0), grip)
    k.rest(7, only=ARMS)
    W(16, (1.2, -.95, 2.5), 1.9); W(24, (1.24, -.98, 2.26), 1.98); W(27, (1.4, -.55, 2.56), 2.0); W(33, (1.27, .0, 2.72), 1.6)
    W(58, (1.23, .38, 2.69), 1.4); W(61, (1.1, 1.4, 2.5), 1.02); W(65, (1.1, 1.5, 2.42), 1.0); W(74, (1.1, 1.31, 2.6), 1.03); W(80, (1.19, .7, 2.65), 1.27)
    for f in (61, 74): k.elbow('R', f, (2.75, .56, -.7)); k.elbow('L', f, (-1.4, 1.6, -1.4))
    k.rest(88, only=ARMS)
    k.wf.remove(33)
    import bpy   # samakan kedua ujung Loop & kunci genggaman selama lari
    sc = bpy.context.scene
    sc.frame_set(33); pose = {n: k.r.pb[n].matrix_basis.copy() for n in ARMS}
    for f in (31, 52.2, 56):
        for n in ARMS: l, q, _ = pose[n].decompose(); k._rot(n, f, q); k._put(n, f, location=l)
    p.root(TO); d = 16.7 * CYC / 37
    for n in ('FOOT_L', 'FOOT_R'): b = k.r.pb[n]; l, e = b.location.copy(), b.rotation_euler.copy(); k._put(n, TO, location=l, rotation_euler=e); l.y -= d; k._put(n, FROM, location=l, rotation_euler=e); p.root(TO)
    k.rest(END, shift=(0, D, 0))
