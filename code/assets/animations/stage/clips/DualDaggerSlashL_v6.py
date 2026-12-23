# Belati kiri: menyambung akhir SlashR tanpa berdiri. Dada memuntir sedikit lagi ke kiri, lalu sabetan kiri atas -> kanan bawah; belati kanan ditarik
# sampai pose siap SlashR, jadi kanan-kiri bisa diulang terus. Config: Hit 0,26-0,33; CancelAt 0,33; tanpa Motion. Kaki TIDAK bergerak (kuda-kuda SlashR).
from build import plane
TOOL, END, START = 'DualDagger', 48, ('DualDaggerSlashR_v6', .4)
BEATS = dict(Lepas=11, SwishL=12, KENA=16, OffL=21, Pulih=28)
FRONT, BACK = (-.64, 1.3, 0), (.74, -1.12, 0)

def motion(k):
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    k.flip(0, 0)
    B(5, (-13, 35, -1), (-.07, .22, -1.06)); B(9, (-13, 36, -1), (-.07, .2, -1.07)); B(12, (-12, 6, 0), (-.02, .16, -1.06)); B(15, (-12, -22, 1), (.06, .1, -1.05)); B(19, (-12, -29, 1), (.08, .06, -1.05)); B(30, (-11, -27, 1), (.07, .04, -1.0)); B(41, (-4, -12, 0), (.04, .0, -.34))
    C(5, (-20, 40, -4)); C(10, (-20, 43, -4)); C(14, (-16, 4, 0)); C(17, (-19, -28, 3)); C(21, (-21, -37, 4)); C(31, (-19, -35, 4)); C(42, (-5, -2, 0))
    H(9, (-9, 8, 0)); H(17, (-10, -6, 0)); H(30, (-8, -6, 0)); H(42, (-2, 0, 0))
    k.foot('L', 28, FRONT, 8); k.foot('L', 34, (-.55, .8, .12), 7, -6); k.foot('L', 40, (-.48, .28, 0), 6)
    k.foot('R', 31, BACK, -40, -12); k.foot('R', 37, (.62, -.65, .1), -30, -8); k.foot('R', 43, (.56, -.3, 0), -20)
    p = plane((132, 24), (20, 6), (-92, -6)); L = lambda f, h, d: k.left(f, h, d, plane=p)
    L(4, (-2.25, .2, -.18), (130, 22)); L(11, (-2.22, .02, -.18), (138, 24)); L(13, (-2.05, .7, -.1), (92, 18)); L(15, (-1.65, 1.27, 0), (22, 5)); L(17, (-1.4, 1.4, -.1), (-52, -1)); L(19, (-1.35, 1.28, -.12), (-88, -4)); L(22, (-1.32, 1.24, -.13), (-97, -5)); L(30, (-1.33, 1.24, -.12), (-94, -5))
    q = plane((90, -5), (0, 6), (-125, 22)); R = lambda f, h, d: k.weapon(f, h, d, plane=q)
    R(4, (1.38, 1.3, -.13), (88, -1)); R(10, (1.65, 1.2, -.15), (54, 4)); R(15, (2.1, .8, -.05), (-40, 16)); R(19, (2.25, .3, -.15), (-106, 20)); R(22, (2.2, .08, -.2), (-120, 22)); R(30, (2.2, .1, -.2), (-118, 21))
    k.elbow('L', 4, (-2.4, -.8, -.6)); k.elbow('L', 11, (-2.4, -.8, -.6)); k.elbow('L', 16, (-2.2, .6, -1.2)); k.elbow('L', 30, (-2.2, .6, -1.2))
    k.elbow('R', 4, (2.2, .6, -1.2)); k.elbow('R', 10, (2.2, .6, -1.2)); k.elbow('R', 20, (2.4, -.8, -.6)); k.elbow('R', 30, (2.4, -.8, -.6))
    k.rest(END)
