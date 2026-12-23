# Belati kanan: turun ke kuda-kuda dalam 0,06 dtk (pembauran dari SlashL jadi tidak terangkat), dada mengumpul ke kanan, sabetan miring kanan atas -> kiri bawah; belati kiri sudah ditarik untuk SlashL.
# Config: Hit 0,33-0,40; CancelAt 0,40; tanpa Motion. Kaki = satu kuda-kuda (kiri depan) yang sama dengan SlashL, letaknya terhadap badan.
from build import plane
TOOL, END = 'DualDagger', 51
BEATS = dict(Kuda=4, Lepas=16, Swish=17, KENA=21, Off=26, Pulih=33)
FRONT, BACK = (-.64, 1.3, 0), (.74, -1.12, 0)

def motion(k):
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    k.flip(0, 0)
    B(3, (-9, -17, 0), (.05, .02, -.86)); B(8, (-9, -26, 1), (.08, -.06, -.97)); B(15, (-9, -29, 1), (.09, -.1, -1.0)); B(18, (-11, 0, 0), (.02, .06, -1.02)); B(21, (-13, 26, -1), (-.05, .2, -1.04)); B(25, (-13, 32, -1), (-.07, .24, -1.05)); B(35, (-12, 30, -1), (-.06, .2, -1.0)); B(44, (-4, -2, 0), (.02, .04, -.34))
    C(3, (-8, -13, 0)); C(8, (-9, -28, 2)); C(16, (-9, -32, 2)); C(20, (-14, 2, 0)); C(23, (-19, 32, -3)); C(27, (-21, 40, -4)); C(36, (-19, 38, -4)); C(46, (-5, 6, 0))
    H(4, (-5, -8, 0)); H(16, (-5, -8, 0)); H(23, (-10, 6, 0)); H(35, (-8, 6, 0)); H(46, (-2, 0, 0))
    k.foot('L', 1, (-.52, .55, .08), 6, 4); k.foot('L', 3, FRONT, 8); k.foot('L', 33, FRONT, 8); k.foot('L', 39, (-.55, .8, .12), 7, -6); k.foot('L', 45, (-.48, .28, 0), 6)
    k.foot('R', 2, (.65, -.75, .08), -34, -8); k.foot('R', 4, BACK, -40, -12); k.foot('R', 36, BACK, -40, -12); k.foot('R', 42, (.62, -.65, .1), -30, -8); k.foot('R', 48, (.56, -.3, 0), -20)
    p = plane((92, -6), (-20, 6), (-126, 24)); R = lambda f, h, d: k.weapon(f, h, d, plane=p)   # arah bidang = sisi bilah yang sama dengan pose diam, jadi belati tidak berputar di genggaman
    R(3, (2.0, .2, -.4), (-62, -4)); R(7, (2.2, .06, -.2), (-116, 21)); R(17, (2.2, 0, -.18), (-125, 25)); R(19, (2.05, .7, -.1), (-89, 19)); R(21, (1.65, 1.27, 0), (-22, 5)); R(23, (1.42, 1.42, -.1), (50, 2)); R(25, (1.4, 1.32, -.13), (84, 3)); R(28, (1.38, 1.3, -.12), (92, 2)); R(36, (1.4, 1.32, -.12), (90, 1))
    q = plane((134, 20), (60, 20), (14, 30)); L = lambda f, h, d: k.left(f, h, d, plane=q)
    L(3, (-2.1, .62, -.3), (6, 8)); L(7, (-2.15, 1.0, 0), (12, 26)); L(17, (-2.13, 1.02, .1), (13, 27)); L(21, (-2.2, .8, .05), (62, 22)); L(25, (-2.3, .45, -.08), (119, 22)); L(28, (-2.28, .35, -.17), (138, 21)); L(36, (-2.27, .36, -.19), (135, 19))
    k.elbow('R', 7, (2.4, -.8, -.6)); k.elbow('R', 16, (2.4, -.8, -.6)); k.elbow('R', 22, (2.2, .6, -1.2)); k.elbow('R', 36, (2.2, .6, -1.2))
    k.elbow('L', 7, (-2.2, .0, -1.4)); k.elbow('L', 16, (-2.2, .0, -1.4)); k.elbow('L', 26, (-2.4, -.8, -.6)); k.elbow('L', 36, (-2.4, -.8, -.6))
    k.rest(END)
