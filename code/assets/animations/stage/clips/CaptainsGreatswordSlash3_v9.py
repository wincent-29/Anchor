# Pedang besar 3 (penutup, paling berat): diangkat melewati kepala sambil badan melenting, ditahan, lalu dihantam lurus dan MENANCAP. Satu langkah pendek kaki kiri searah hantaman. Config: Hit 0,72-0,84; laju 0,58-0,80 (3,5 stud); lanjut 1,30.
from build import plane
GROUND = .6; EXACT = (40, 43, 45, 47, 50, 54, 70, 78, 88)
TOOL, END, START = 'CaptainsGreatsword', 111, ('CaptainsGreatswordSlash2_v8', .86)
BEATS = dict(Tahan=22, Lepas=37, Swish=40, KENA=47, Off=50, Cabut=78)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(35, 48, 3.5, 1.6)
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(8, (-4, -26, 2), (.2, .1, -.9)); B(20, (6, -10, 0), (.06, -.12, -.5)); B(35, (10, -12, 0), (.08, -.26, -.58)); B(41, (2, -2, 0), (.02, .02, -.42)); B(46, (-9, 7, 0), (0, .3, -.8)); B(51, (-13, 9, 0), (0, .4, -.96)); B(60, (-13, 9, 0), (0, .39, -.92)); B(76, (-12, 8, 0), (0, .37, -.88)); B(88, (-4, -4, 0), (.02, .1, -.42))
    C(10, (-4, -16, 2)); C(22, (13, -6, 0)); C(37, (19, -8, 0)); C(43, (4, 0, 0)); C(47, (-12, 7, 0)); C(52, (-17, 9, 0)); C(62, (-17, 9, 0)); C(78, (-15, 8, 0)); C(91, (-3, -8, 0))
    H(10, (-5, -8, 0)); H(22, (6, 0, 0)); H(37, (8, 0, 0)); H(45, (-6, 0, 0)); H(50, (-18, 0, 0)); H(78, (-14, 0, 0)); H(91, (-2, 0, 0))
    L, L2, R = (-.7, 1.15, 0), (-.7, 1.5, 0), (.78, -1.08, 0)
    k.foot('L', 37, L, 8, 0); k.foot('L', 42, (-.7, 1.42, .32), 8, 10); k.foot('L', 46, L2, 8, 0); k.foot('L', 80, L2, 8, 0); k.foot('L', 87, (-.62, .8, .14), 8, -6); k.foot('L', 93, (-.56, .42, 0), 8, 0)
    k.foot('R', 38, R, -34, 0); k.foot('R', 47, R, -18, -32); k.foot('R', 78, R, -18, -30); k.foot('R', 85, (.62, -.7, .12), -22, -14); k.foot('R', 91, (.56, -.45, 0), -28, 0)
    # Bidang ayun TEGAK LURUS di tengah badan (user 2026-12-23: "miring, ga sesuai orang ngayun kebawah"): dari belakang kepala, lewat atas, jatuh lurus di depan.
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    for f, y, z in ((14, .3, .1), (37, .36, .38), (43, .4, .32), (47, .4, 0), (78, .4, 0), (91, .38, .05)): k.shoulder(f, (0, y, z), (0, y, z))
    W(12, (.6, 1.5, .9), (-150, 32)); W(22, (.3, 1.25, 1.45), (-176, 62)); W(36, (.32, 1.2, 1.42), (-178, 50)); W(40, (.18, 1.22, 1.32), (-179, 56)); W(43, (.18, 1.58, 1.08), (0, 80)); W(45, (.36, 1.95, .6), (0, 36)); W(47, (.6, 2.05, .3), (0, -6)); W(50, (.68, 2.06, .28), (0, -16)); W(54, (.68, 2.06, .28), (0, -17)); W(70, (.66, 2.04, .3), (0, -15.5)); W(78, (.6, 2.0, .34), (0, -13.5))
    k.over(88, (.4, 1.7, .7), 122); k.over(95, (.32, 1.45, .8), 66); k.over(101, (.22, 1.25, .75), 24)
    k.grip(22, .7); k.grip(40, .72); k.grip(44, .62); k.grip(47, .6); k.grip(53, .68); k.grip(78, .68); k.grip(90, .7); k.grip(103, .9)
    k.elbow('R', 22, (2.4, 1.2, .2)); k.elbow('R', 41, (2.6, .7, .2)); k.elbow('R', 48, (2.6, .7, -.6)); k.elbow('R', 78, (2.6, .7, -.6)); k.elbow('L', 22, (-2.4, 1.2, .2)); k.elbow('L', 41, (-2.6, .7, .2)); k.elbow('L', 48, (-2.6, .7, -.6)); k.elbow('L', 78, (-2.6, .7, -.6)); k.elbow('L', 96, (-2.2, 1.5, -.4))
    k.rest(END)
