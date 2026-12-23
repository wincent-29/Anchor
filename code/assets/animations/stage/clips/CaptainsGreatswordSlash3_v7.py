# Pedang besar 3 (penutup, paling berat): diangkat melewati kepala sambil badan melenting, ditahan, lalu dihantam lurus dan MENANCAP. Satu langkah pendek kaki kiri searah hantaman. Config: Hit 0,72-0,84; laju 0,58-0,80 (3,5 stud); lanjut 1,30.
from build import plane
GROUND = .6
TOOL, END, START = 'CaptainsGreatsword', 111, ('CaptainsGreatswordSlash2_v7', .86)
BEATS = dict(Tahan=22, Lepas=37, Swish=40, KENA=47, Off=50, Cabut=78)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(35, 48, 3.5, 1.6)
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(8, (-6, -36, 2), (.2, .1, -1.02)); B(20, (6, -20, 0), (.12, -.12, -.52)); B(35, (10, -26, 0), (.16, -.26, -.62)); B(41, (2, -4, 0), (.04, .02, -.42)); B(46, (-9, 24, -3), (-.06, .3, -1.05)); B(51, (-13, 28, -3), (-.08, .4, -1.26)); B(60, (-13, 27, -3), (-.08, .39, -1.2)); B(76, (-12, 26, -3), (-.08, .37, -1.17)); B(88, (-4, 4, 0), (.02, .04, -.42))
    C(10, (-6, -24, 2)); C(22, (13, -12, 3)); C(37, (20, -20, 4)); C(43, (4, 0, 0)); C(47, (-12, 24, -4)); C(52, (-17, 30, -5)); C(62, (-17, 29, -5)); C(78, (-15, 28, -5)); C(91, (-4, 3, 0))
    H(10, (-5, -12, 0)); H(22, (6, -2, 0)); H(37, (8, -2, 0)); H(45, (-6, 2, 0)); H(50, (-18, 8, 0)); H(78, (-14, 8, 0)); H(91, (-2, 0, 0))
    L, L2, R = (-.85, 1.15, 0), (-.85, 1.5, 0), (.92, -1.08, 0)
    k.foot('L', 37, L, 12, 0); k.foot('L', 42, (-.85, 1.42, .32), 12, 10); k.foot('L', 46, L2, 12, 0); k.foot('L', 80, L2, 12, 0); k.foot('L', 87, (-.62, .8, .14), 8, -6); k.foot('L', 93, (-.56, .42, 0), 8, 0)
    k.foot('R', 38, R, -46, 0); k.foot('R', 47, R, -26, -32); k.foot('R', 78, R, -26, -30); k.foot('R', 85, (.68, -.7, .12), -24, -14); k.foot('R', 91, (.62, -.45, 0), -28, 0)
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(12, (.74, 1.57, .8), (-134, 25)); W(22, (.52, 1.42, 1.24), (-158, 52)); W(36, (.45, 1.42, 1.25), (-174, 36)); W(40, (.4, 1.36, 1.25), (-164, 46)); W(43, (.42, 1.45, 1.0), (-84, 68)); W(45, (.52, 1.53, .82), (-32, 34)); W(47, (.66, 1.55, .72), (-21, -4)); W(49, (.8, 1.54, .72), (-20, -18)); W(53, (.84, 1.54, .76), (-20, -19)); W(78, (.84, 1.54, .76), (-20, -18.5)); k.carry(89, (.62, 1.54, .62), (-34, 24)); k.carry(96, (.5, 1.46, .74), (-72, 58)); k.carry(102, (.3, 1.36, .66), (-120, 52))
    k.grip(22, .75); k.grip(40, .72); k.grip(47, .6); k.grip(53, .6); k.grip(78, .62); k.grip(90, .72); k.grip(103, .72)
    k.elbow('R', 22, (2.4, 1.2, .2)); k.elbow('R', 41, (2.6, .7, .2)); k.elbow('R', 48, (2.6, .7, -.4)); k.elbow('R', 78, (2.6, .7, -.4)); k.elbow('L', 22, (-2.4, 1.4, .2)); k.elbow('L', 41, (-2.4, 1.4, .2)); k.elbow('L', 48, (-2.6, 1.4, -.7)); k.elbow('L', 78, (-2.6, 1.4, -.7)); k.elbow('L', 96, (-2.2, 1.5, -.1))
    k.rest(END)
