# Lion Leap: jongkok di kuda-kuda, tolakan, salto ke depan (pedang direntang ke samping supaya tidak menyapu tanah), pedang naik ke atas kepala, dibanting & MENANCAP di kuda-kuda yang sama.
# Tinggi & putaran salto ada di klip. Config: laju 0,36-0,98 (14 stud); Hit 0,94-1,02; Sweep dari 1,0; lanjut 1,45.
import math
from mathutils import Matrix, Vector as V
from build import plane
GROUND = .6; EXACT = (50, 53, 55, 57, 60, 64, 76, 88, 98)
TOOL, END = 'CaptainsGreatsword', 122
BEATS = dict(Tahan=10, Lepas=22, Puncak=39, Swish=50, KENA=57, Off=60, Cabut=87)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(22, 59, 14, 1.15); O = -360   # sesudah salto semua sudut tegak = -360, supaya tidak berputar balik
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(8, (-3, -22, 0), (.08, -.05, -.72)); B(18, (-9, -36, 2), (.14, -.16, -1.12)); B(22, (-12, -30, 0), (.1, 0, -1.0)); B(26, (-28, -14, 0), (.02, .25, .15)); B(30, (-72, -8, 0), (0, .15, 1.75)); B(34, (-136, -5, 0), (0, .05, 2.9)); B(38, (-202, -4, 0), (0, 0, 3.4)); B(42, (-262, -4, 0), (0, 0, 3.2)); B(46, (-310, -4, 0), (0, 0, 2.35)); B(50, (-342, -4, 0), (.02, 0, 1.15)); B(53, (-355, 0, 0), (.01, .08, .15))
    B(56, (O - 9, 7, 0), (0, .3, -.86)); B(61, (O - 14, 9, 0), (0, .4, -1.02)); B(71, (O - 13, 9, 0), (0, .39, -.96)); B(86, (O - 12, 8, 0), (0, .37, -.92)); B(100, (O - 4, -4, 0), (.02, .1, -.42))
    C(10, (-2, -24, 2)); C(20, (-6, -38, 3)); C(26, (-10, -22, 0)); C(32, (-26, -14, 0)); C(42, (-26, -14, 0)); C(47, (4, -10, 0)); C(50, (17, -6, 0)); C(53, (4, 0, 0)); C(57, (-12, 7, 0)); C(63, (-18, 9, 0)); C(73, (-17, 9, 0)); C(87, (-16, 8, 0)); C(102, (-3, -8, 0))
    H(10, (-2, -8, 0)); H(20, (4, -10, 0)); H(26, (-24, -6, 0)); H(30, (-82, 0, 0)); H(34, (-150, 0, 0)); H(38, (-216, 0, 0)); H(42, (-274, 0, 0)); H(46, (-316, 0, 0)); H(51, (-348, 0, 0)); H(57, (O - 6, 0, 0)); H(62, (O - 18, 0, 0)); H(87, (O - 14, 0, 0)); H(102, (O - 2, 0, 0))
    k.foot('L', 4, (-.62, .8, .14), 6, 8); k.foot('L', 8, (-.85, 1.15, 0), 12, 0); k.foot('L', 21, (-.85, 1.15, 0), 12, 0)
    k.foot('R', 4, (.68, -.7, .06), -34, -8); k.foot('R', 8, (.92, -1.08, 0), -46, 0); k.foot('R', 20, (.92, -1.08, 0), -40, 0); k.foot('R', 24, (.9, -1.0, .06), -24, -44)
    k.rest(21, only=('KNEE_R', 'KNEE_L'))
    import bpy
    def air(f, s, pos, toe):   # telapak & lutut menempel di pinggul yang berputar; pos = letak mata kaki dari poros pinggul
        bpy.context.scene.frame_set(f); pb = k.r.pb; m = Matrix.Translation(-pb['ROOT'].matrix.translation) @ pb['HIPS'].matrix; n = 'FOOT_' + s; x = -1 if s == 'L' else 1; e = pb['HIPS'].rotation_euler
        k._put(n, f, location=m @ V(pos) - k.r.o.data.bones[n].matrix_local.translation, rotation_euler=(e.x + math.radians(toe), 0, e.z)); k.knee(s, f, m @ V((.62 * x, 2.6, .5)))
    for f, l, r in ((25, (-.6, .55, -1.45), None), (28, (-.58, .75, -.95), (.62, -.75, -1.5)), (32, (-.56, .75, -.7), (.6, .1, -1.15)), (36, (-.55, .7, -.66), (.58, .5, -.85)), (40, (-.55, .7, -.68), (.58, .5, -.85)), (44, (-.56, .75, -.9), (.6, .2, -1.1)), (48, (-.6, .85, -1.25), (.64, -.25, -1.45)), (51, (-.68, .95, -1.45), (.72, -.6, -1.55))):
        air(f, 'L', l, -22); r and air(f, 'R', r, -30)
    k.foot('L', 56, (-.7, 1.5, 0), 8, O); k.foot('L', 88, (-.7, 1.5, 0), 8, O); k.foot('L', 96, (-.62, .8, .14), 8, O - 6); k.foot('L', 104, (-.56, .42, 0), 8, O)
    k.foot('R', 56, (.78, -1.08, 0), -18, O - 26); k.foot('R', 60, (.78, -1.08, 0), -18, O - 32); k.foot('R', 87, (.78, -1.08, 0), -18, O - 30); k.foot('R', 94, (.68, -.7, .12), -24, O - 14); k.foot('R', 101, (.62, -.45, 0), -28, O)
    k.rest(56, only=('KNEE_R', 'KNEE_L'))
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(20, (.74, 1.64, .66), (-153, -4)); W(26, (.58, 1.5, .84), (-128, 25)); W(32, (.44, 1.38, 1.15), (-66, 18)); W(38, (.46, 1.38, 1.15), (-77, -25)); W(44, (.36, 1.3, 1.3), (-140, -6)); W(48, (.24, 1.25, 1.25), (-172, 30))
    # bantingan TEGAK LURUS di tengah badan, sama dengan Slash3_v9
    for f, y, z in ((14, .3, 0), (24, .3, 0), (50, .38, .34), (53, .4, .3), (57, .4, 0), (88, .4, 0), (101, .38, .05)): k.shoulder(f, (0, y, z), (0, y, z))
    W(50, (.2, 1.25, 1.25), (-179, 52)); W(53, (.18, 1.62, 1.05), (8, 78)); W(55, (.26, 1.84, .55), (0, 34)); W(57, (.6, 2.05, .3), (0, -6)); W(60, (.68, 2.06, .28), (0, -13.5)); W(64, (.68, 2.06, .3), (0, -14)); W(76, (.67, 2.05, .3), (0, -14)); W(88, (.66, 2.04, .32), (0, -13.5))
    k.over(98, (.45, 1.8, .7), 122); k.over(105, (.32, 1.45, .8), 66); k.over(111, (.22, 1.25, .75), 24)
    k.grip(20, .85); k.grip(32, .98); k.grip(44, .82); k.grip(48, .76); k.grip(51, .7); k.grip(54, .54); k.grip(57, .72); k.grip(62, .66); k.grip(88, .66); k.grip(100, .7); k.grip(113, .9)
    k.elbow('R', 20, (2.6, 1.4, -.3)); k.elbow('R', 44, (2.6, 1.4, -.2)); k.elbow('R', 51, (2.6, .7, .2)); k.elbow('R', 58, (2.6, .7, -.6)); k.elbow('R', 88, (2.6, .7, -.6))
    k.elbow('L', 10, (-2.0, 2.0, .2)); k.elbow('L', 44, (-2.0, 2.0, .2)); k.elbow('L', 51, (-2.6, .7, .2)); k.elbow('L', 58, (-2.6, .7, -.6)); k.elbow('L', 88, (-2.6, .7, -.6)); k.elbow('L', 106, (-2.2, 1.5, -.4))
    k.rest(END)
    for n in ('HIPS', 'HEAD', 'FOOT_R', 'FOOT_L'): e = k.home[n].to_quaternion().to_euler(k.r.pb[n].rotation_mode); k._put(n, END, rotation_euler=(e.x + math.radians(O), e.y, e.z))
