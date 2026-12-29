# Pose bersama archetype Pistol: badan menyamping (bahu kanan ke sasaran, acuan gambar user 2026-12-29), lengan lurus, tangan kiri santai.
import math
from one_hand import free
def chest(yaw, p):   # titik dunia dihitung dari pusat dada (kanan, depan, atas) -> ruang dada yang berputar `yaw` derajat (+ = kiri)
    a = math.radians(yaw); return (p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a), p[2])
def side(k, f):   # kuda-kuda menyamping: kaki kanan di depan, kaki kiri di belakang
    k.foot('R', f, (.38, .84, 0), 6); k.foot('L', f, (-.44, -.8, 0), 62)
def pose(k, f, hips, twist, hand, d, off, elbow_r, elbow_l, lean=(0, 0), low=-.1, lead=0, head=(0, 0, 0)):
    # hips = putaran pinggul, twist = tambahan putaran dada, hand = letak tangan DUNIA dari pusat dada, d = (yaw, pitch) laras, lean = (tunduk, miring) dada; siku & tangan kiri = ruang dada
    b = max(0, f - lead); k.body('HIPS', b, (0, hips, 0), (0, 0, low)); k.body('CHEST', b, (lean[0], twist, lean[1])); k.body('HEAD', f, head)
    k.weapon(f, chest(hips + twist, hand), d, edge=(0, 0, -1)); k.elbow('R', f, elbow_r); free(k, f, off, elbow_l); k.elbow('L', f, elbow_l)
