# Pedang besar 2: sapuan balik kiri -> kanan, sedikit naik, dari kuda-kuda yang sama (telapak tidak pindah). Config: Hit 0,48-0,62; laju 0,40-0,62 (3 stud); lanjut di 0,86.
from build import plane
TOOL, END, START = 'CaptainsGreatsword', 78, ('CaptainsGreatswordSlash_v7', .95)
BEATS = dict(Tahan=14, Lepas=24, Swish=28, KENA=33, Off=38, Pulih=53)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(24, 37, 3, 1.6)
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(9, (-3, 60, -2), (-.2, .02, -.9)); B(21, (0, 66, -2), (-.24, -.08, -.98)); B(28, (-4, 26, 0), (-.06, .06, -.92)); B(32, (-6, -8, 1), (.08, .12, -.88)); B(37, (-6, -34, 3), (.18, .14, -.92)); B(42, (-6, -41, 3), (.2, .15, -.98)); B(54, (-5, -39, 2), (.19, .13, -.94)); B(66, (-1, -16, 0), (.06, .02, -.28))
    C(11, (-3, 64, -2)); C(23, (2, 72, -2)); C(29, (-4, 58, -2)); C(34, (-10, 32, 0)); C(37, (-11, 0, 2)); C(41, (-10, -12, 4)); C(46, (-10, -16, 4)); C(56, (-9, -14, 3)); C(69, (-2, -6, 0))
    H(12, (-3, 20, 0)); H(24, (-1, 18, 0)); H(33, (-6, 2, 0)); H(41, (-8, -16, 0)); H(55, (-6, -14, 0)); H(69, (-1, -2, 0))
    L, R = (-.85, 1.15, 0), (.92, -1.08, 0)
    k.foot('L', 56, L, 12, 0); k.foot('L', 63, (-.62, .7, .14), 8, -6); k.foot('L', 70, (-.56, .42, 0), 8, 0)
    k.foot('R', 21, R, -22, -28); k.foot('R', 32, R, -46, 0); k.foot('R', 59, R, -46, 0); k.foot('R', 66, (.68, -.7, .12), -32, -8); k.foot('R', 73, (.62, -.45, 0), -28, 0)
    p = plane((66, 26), (-10, 2), (-118, -12)) * -1; W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(10, (.7, 1.74, .52), (57, 6)); W(20, (.65, 1.72, .54), (66, 26)); W(27, (.6, 1.74, .55), (50, 29)); W(31, (.6, 1.7, .28), (6, 12)); W(33, (.56, 1.66, .24), (-36, 2)); W(35, (.55, 1.6, .2), (-80, -5)); W(37, (.56, 1.58, .19), (-110, -8)); W(39, (.6, 1.58, .19), (-125, -9)); W(43, (.68, 1.58, .19), (-131, -9)); W(47, (.72, 1.58, .2), (-135, -8)); W(56, (.7, 1.6, .22), (-131, -5)); k.carry(64, (.56, 1.5, .42), (-128, 18)); k.carry(70, (.34, 1.36, .56), (-134, 36))
    k.grip(23, .75); k.grip(35, .75); k.grip(46, .78); k.grip(56, .78)
    k.elbow('R', 23, (2.6, 1.4, -.5)); k.elbow('R', 46, (2.6, 1.4, -.3)); k.elbow('R', 60, (2.6, 1.4, -.3))
    k.elbow('L', 23, (-2.4, 1.9, .3)); k.elbow('L', 46, (-2.0, 2.0, .2)); k.elbow('L', 60, (-2.0, 2.0, .2))
    k.rest(END)
