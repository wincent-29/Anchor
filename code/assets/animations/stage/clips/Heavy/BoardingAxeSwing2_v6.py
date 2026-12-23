# Kapak 2: ayunan balik naik, kiri bawah -> kanan atas, kaki kanan melangkah ke depan. Config: Hit 0,40-0,50; laju 0,28-0,48 (1,5 stud); lanjut ke pukulan 3 di 0,70.
from build import plane
TOOL, END, START = 'BoardingAxe', 69, ('BoardingAxeSwing1_v6', .8)
BEATS = dict(Tahan=10, Lepas=17, Swish=20, KENA=25, Off=33, Pulih=44)

def motion(k):
    D = 1.5; k.travel(17, 29, D)
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(9, (-9, 51, -3), (-.17, .12, -.95)); B(16, (-8, 53, -3), (-.19, .05, -1.0)); B(23, (-4, 20, 0), (0, .15, -.66)); B(27, (0, -9, 2), (.1, .2, -.44)); B(33, (4, -25, 3), (.17, .2, -.36)); B(45, (3, -22, 2), (.16, .17, -.38)); B(58, (0, -14, 0), (.07, .02, -.2))
    C(11, (-21, 54, -5)); C(18, (-20, 56, -5)); C(22, (-15, 42, -3)); C(25, (-7, 13, 0)); C(29, (6, -22, 4)); C(35, (15, -36, 5)); C(46, (13, -33, 4)); C(60, (0, -5, 1))
    H(11, (-6, 18, 0)); H(24, (-4, 4, 0)); H(33, (1, -14, 0)); H(46, (0, -12, 0)); H(60, (-1, -2, 0))
    r, l = k.start['R'], k.start['L']
    k.foot('R', 11, (.58, r[1] + .3, .2), -4, -30); k.foot('R', 18, (.6, .7, .4), -14, 6); k.foot('R', 24, (.62, 2.3, .06), -20, 12); k.foot('R', 26, (.62, 2.4, 0), -20, 0); k.foot('R', 48, (.62, 2.4, 0), -20, 0); k.foot('R', 55, (.6, 1.75, .18), -20, -8); k.foot('R', 62, (.56, D - .3, 0), -20, 0)
    k.foot('L', 18, (-.5, l[1], 0), 10, 0); k.foot('L', 26, (-.5, l[1] + .05, 0), 0, -22); k.foot('L', 34, (-.5, l[1] + .1, 0), -6, -30); k.foot('L', 52, (-.5, l[1] + .1, 0), -4, -26); k.foot('L', 59, (-.49, 1.5, .14), 2, -10); k.foot('L', 66, (-.48, D + .28, 0), 6, 0)
    # Kapak: tetap di pose akhir pukulan 1 selama badan mengumpul, lalu terlempar naik. Tangan kiri selalu >= 1 stud di depan dada (lengan setebal 1 stud)
    k.keep(8); k.keep(17)
    p = plane((55, -26), (-20, 0), (-110, 30)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(21, (.75, 1.5, .3), (32, -26)); W(25, (.86, 1.52, .32), (-6, 2)); W(28, (.8, 1.48, .6), (-64, 20)); W(30, (.76, 1.45, .82), (-100, 28)); W(32, (.76, 1.42, .95), (-124, 33)); W(38, (.7, 1.33, 1.0), (-146, 35)); W(48, (.64, 1.33, .98), (-145, 35)); W(59, (.7, 1.38, .55), (-85, 48))
    k.grip(25, .75); k.grip(36, .75); k.grip(47, .75)
    k.elbow('R', 36, (2.4, .5, -.3)); k.elbow('R', 47, (2.4, .5, -.3)); k.elbow('L', 36, (-2.3, 1.0, -.9)); k.elbow('L', 47, (-2.3, 1.0, -.9))
    k.rest(END, shift=(0, D, 0))
