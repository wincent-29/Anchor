# Kapak 1: bacokan miring kanan atas -> kiri bawah sambil melangkah. Waktu cocok dengan Config/Moves/BoardingAxe (Hit 0,50-0,60; laju 0,38-0,58).
from build import plane
TOOL, END = 'BoardingAxe', 78
BEATS = dict(Tahan=20, Lepas=25, Swish=27, KENA=33, Off=39, Pulih=52)

def motion(k):
    D = 2; k.travel(23, 35, D)
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    # Pinggul: memulai duluan, berhenti duluan. (pitch, yaw, roll), (kanan, depan, atas)
    B(5, (-1, -14, 0), (.07, -.05, -.2)); B(17, (2, -38, 2), (.17, -.4, -.42)); B(24, (1, -43, 3), (.18, -.5, -.52)); B(30, (-5, 6, 0), (.02, -.05, -.56)); B(35, (-9, 42, -3), (-.1, .28, -.8)); B(40, (-9, 48, -3), (-.12, .34, -.88)); B(52, (-7, 45, -2), (-.11, .3, -.82)); B(66, (-2, 6, 0), (0, .02, -.24))
    # Dada: menyusul 2-3 bingkai
    C(8, (0, -10, 0)); C(19, (5, -32, 4)); C(26, (7, -40, 5)); C(33, (-9, 8, 0)); C(37, (-17, 42, -5)); C(42, (-20, 52, -6)); C(55, (-17, 48, -5)); C(70, (-4, 4, 0))
    # Kepala menatap sasaran; dagu turun saat menghantam
    H(18, (-2, -14, 0)); H(27, (-3, -10, 0)); H(34, (-9, 4, 0)); H(41, (-12, 16, 0)); H(54, (-7, 12, 0)); H(70, (-1, 0, 0))
    # Kaki (letak dunia): kiri melangkah & menapak sesaat sebelum kena, kanan berputar di ujung jari lalu menyusul
    k.foot('L', 14, (-.48, .28, 0), 0, -10); k.foot('L', 19, (-.5, .3, .05), 0, -22); k.foot('L', 25, (-.5, 1.6, .38), 4, 8); k.foot('L', 30, (-.5, 2.95, .06), 8, 14); k.foot('L', 32, (-.5, 3.05, 0), 8, 0); k.foot('L', 58, (-.5, 3.05, 0), 8, 0); k.foot('L', 64, (-.49, 2.65, .16), 7, -8); k.foot('L', 71, (-.48, D + .28, 0), 6, 0)
    k.foot('R', 24, (.56, -.3, 0), -26, 0); k.foot('R', 30, (.56, .1, 0), -10, -30); k.foot('R', 36, (.56, .95, 0), 2, -44); k.foot('R', 50, (.56, 1.0, 0), 2, -40); k.foot('R', 57, (.58, 1.4, .2), -10, -26); k.foot('R', 64, (.56, D - .3, 0), -20, 0)
    # Senjata (terakhir, karena menempel di dada). Badan selalu mendahului: di akhir dada 88 derajat, kapak baru 60, jadi tangan kiri tetap di DEPAN dada
    p = plane((-140, 38), (-20, 2), (46, -34)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(10, (.7, 1.2, .15), (-62, 60)); W(18, (.75, 1.2, .45), (-116, 52)); W(24, (.85, 1.15, .6), (-140, 42)); W(28, (.85, 1.2, .55), (-142, 34)); W(31, (.75, 1.38, .3), (-82, 24)); W(33, (.62, 1.45, .1), (-24, 2)); W(35, (.55, 1.45, -.05), (12, -18)); W(38, (.5, 1.4, -.16), (38, -25)); W(43, (.48, 1.38, -.2), (47, -29)); W(55, (.48, 1.38, -.19), (44, -26)); W(60, (.6, 1.4, -.1), (12, 2)); W(66, (.7, 1.35, -.02), (-10, 34))
    k.grip(17, .8); k.grip(28, .7); k.grip(36, .8); k.grip(54, .8)
    k.elbow('R', 18, (2.4, .2, -.6)); k.elbow('R', 28, (2.4, .3, -.5)); k.elbow('R', 37, (2.0, .9, -1.6)); k.elbow('R', 55, (2.0, .9, -1.6))
    k.elbow('L', 18, (-1.6, 1.7, -1.0)); k.elbow('L', 28, (-1.6, 1.7, -.9)); k.elbow('L', 37, (-2.4, .5, -1.0)); k.elbow('L', 55, (-2.4, .5, -1.0))
    k.rest(END, shift=(0, D, 0))
