# Sapuan lanjutan Lion Leap: pedang dicabut dan diseret rendah ke kanan belakang, lalu sapuan mendatar lebar ke kiri dari kuda-kuda paling rendah. Config: Hit 0,48-0,66; laju 0,40-0,66 (3 stud); lanjut di 1,00.
from build import plane
GROUND = .3
TOOL, END, START = 'CaptainsGreatsword', 90, ('CaptainsGreatswordLeap_v9', 1.1)
BEATS = dict(Tahan=18, Lepas=26, Swish=29, KENA=34, Off=41, Pulih=60)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(24, 40, 3, 1.4)
    for f in (12, 62): k.shoulder(f, (0, 0, 0), (0, 0, 0))   # berangkat dari bantingan Leap_v9 (bahu maju), sapuannya sendiri tanpa geseran
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(7, (-9, 6, -1), (.02, .22, -1.1)); B(16, (-5, -40, 3), (.2, -.06, -1.06)); B(25, (-4, -50, 3), (.24, -.12, -1.14)); B(30, (-6, -4, 0), (.05, .1, -1.12)); B(35, (-9, 42, -3), (-.1, .26, -1.14)); B(40, (-10, 56, -3), (-.16, .24, -1.2)); B(60, (-9, 54, -2), (-.15, .24, -1.14)); B(71, (-2, 6, 0), (0, .02, -.36))
    C(8, (-13, 8, -1)); C(18, (-5, -26, 3)); C(27, (-3, -36, 4)); C(34, (-9, 12, 0)); C(38, (-11, 50, -4)); C(43, (-14, 64, -5)); C(62, (-12, 61, -4)); C(75, (-3, 4, 0))
    H(9, (-10, -6, 0)); H(18, (-4, -14, 0)); H(27, (-4, -12, 0)); H(34, (-7, 4, 0)); H(42, (-9, 18, 0)); H(62, (-7, 14, 0)); H(75, (-1, 0, 0))
    L, R = (-.7, 1.5, 0), (.78, -1.08, 0)
    k.foot('L', 62, L, 12, 0); k.foot('L', 69, (-.62, .8, .14), 8, -6); k.foot('L', 76, (-.56, .42, 0), 8, 0)
    k.foot('R', 4, R, -26, -30); k.foot('R', 14, R, -44, -6); k.foot('R', 26, R, -44, -6); k.foot('R', 36, R, -22, -32); k.foot('R', 60, R, -22, -30); k.foot('R', 67, (.7, -.7, .12), -22, -14); k.foot('R', 74, (.62, -.45, 0), -28, 0)
    p = plane((-140, 0), (-10, -2), (66, 2)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(8, (.95, 1.62, .55), (-68, -14)); W(13, (.94, 1.62, .42), (-108, -13)); W(18, (.76, 1.62, .34), (-145, -6)); W(26, (.72, 1.61, .44), (-159, -1)); W(30, (.58, 1.36, .6), (-134, 0)); W(32, (.47, 1.5, .52), (-80, -2)); W(34, (.48, 1.68, .45), (-28, -5)); W(36, (.56, 1.7, .4), (9, -5)); W(39, (.62, 1.74, .4), (42, -3)); W(44, (.72, 1.73, .4), (54, -2)); W(61, (.7, 1.73, .36), (51, 0)); k.over(69, (.5, 1.6, .55), 118, 34); k.over(76, (.36, 1.45, .8), 66, 10); k.over(82, (.22, 1.25, .7), 24)
    k.grip(8, .8); k.grip(20, .82); k.grip(30, .78); k.grip(39, .72); k.grip(61, .78)
    k.elbow('R', 12, (2.6, 1.4, -.3)); k.elbow('R', 30, (2.6, 1.4, -.3)); k.elbow('R', 39, (2.6, 1.4, -.5)); k.elbow('R', 67, (2.6, 1.4, -.5))
    k.elbow('L', 12, (-2.0, 2.0, .2)); k.elbow('L', 30, (-2.0, 2.0, .2)); k.elbow('L', 39, (-2.4, 1.9, .3)); k.elbow('L', 69, (-2.4, 1.9, .3))
    k.rest(END)
