# Lion Leap: jongkok di kuda-kuda, tolakan, salto ke depan (pedang direntang ke samping supaya tidak menyapu tanah), pedang naik ke atas kepala, dibanting & MENANCAP di kuda-kuda yang sama.
# Tinggi & putaran salto ada di klip. Config: laju 0,36-0,98 (14 stud); Hit 0,94-1,02; Sweep dari 1,0; lanjut 1,45.
import math
from mathutils import Matrix, Vector as V
from build import plane
GROUND = .45
TOOL, END = 'CaptainsGreatsword', 122
BEATS = dict(Tahan=10, Lepas=22, Puncak=39, Swish=50, KENA=57, Off=60, Cabut=87)

def lock(k):   # telapak ikut badan (ROOT), bukan dunia: kuda-kuda terkunci selagi kode menggeser badan
    for n in ('FOOT_R', 'FOOT_L'): c = k.r.pb[n].constraints.new('COPY_LOCATION'); c.name = 'KUNCI'; c.target = k.r.o; c.subtarget = 'ROOT'; c.use_offset = True

def motion(k):
    lock(k); k.travel(22, 59, 14, 1.15); O = -360   # sesudah salto semua sudut tegak = -360, supaya tidak berputar balik
    B, C, H = (lambda f, rot, loc=None: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(8, (-3, -22, 0), (.08, -.05, -.72)); B(18, (-9, -36, 2), (.14, -.16, -1.12)); B(22, (-12, -30, 0), (.1, 0, -1.0)); B(26, (-28, -14, 0), (.02, .25, .15)); B(30, (-72, -8, 0), (0, .15, 1.75)); B(34, (-136, -5, 0), (0, .05, 2.9)); B(38, (-202, -4, 0), (0, 0, 3.4)); B(42, (-262, -4, 0), (0, 0, 3.2)); B(46, (-310, -4, 0), (0, 0, 2.35)); B(50, (-342, -4, 0), (.02, 0, 1.15)); B(53, (-355, 2, 0), (.02, .08, .15))
    B(56, (O - 9, 24, -3), (-.06, .3, -1.04)); B(61, (O - 13, 28, -3), (-.08, .4, -1.28)); B(71, (O - 13, 27, -3), (-.08, .39, -1.22)); B(86, (O - 12, 26, -3), (-.08, .37, -1.18)); B(100, (O - 4, 4, 0), (.02, .04, -.42))
    C(10, (-2, -24, 2)); C(20, (-6, -38, 3)); C(26, (-10, -22, 0)); C(32, (-26, -14, 0)); C(42, (-26, -14, 0)); C(47, (0, -14, 2)); C(50, (17, -18, 4)); C(53, (4, 0, 0)); C(57, (-12, 24, -4)); C(63, (-18, 30, -5)); C(73, (-17, 29, -5)); C(87, (-16, 28, -5)); C(102, (-4, 3, 0))
    H(10, (-2, -8, 0)); H(20, (4, -10, 0)); H(26, (-24, -6, 0)); H(30, (-82, 0, 0)); H(34, (-150, 0, 0)); H(38, (-216, 0, 0)); H(42, (-274, 0, 0)); H(46, (-316, 0, 0)); H(51, (-348, -2, 0)); H(57, (O - 6, 2, 0)); H(62, (O - 18, 8, 0)); H(87, (O - 14, 8, 0)); H(102, (O - 2, 0, 0))
    k.foot('L', 4, (-.62, .8, .14), 6, 8); k.foot('L', 8, (-.85, 1.15, 0), 12, 0); k.foot('L', 21, (-.85, 1.15, 0), 12, 0)
    k.foot('R', 4, (.68, -.7, .06), -34, -8); k.foot('R', 8, (.92, -1.08, 0), -46, 0); k.foot('R', 20, (.92, -1.08, 0), -40, 0); k.foot('R', 24, (.9, -1.0, .06), -24, -44)
    k.rest(21, only=('KNEE_R', 'KNEE_L'))
    import bpy
    def air(f, s, pos, toe):   # telapak & lutut menempel di pinggul yang berputar; pos = letak mata kaki dari poros pinggul
        bpy.context.scene.frame_set(f); pb = k.r.pb; m = Matrix.Translation(-pb['ROOT'].matrix.translation) @ pb['HIPS'].matrix; n = 'FOOT_' + s; x = -1 if s == 'L' else 1; e = pb['HIPS'].rotation_euler
        k._put(n, f, location=m @ V(pos) - k.r.o.data.bones[n].matrix_local.translation, rotation_euler=(e.x + math.radians(toe), 0, e.z)); k.knee(s, f, m @ V((.62 * x, 2.6, .5)))
    for f, l, r in ((25, (-.6, .55, -1.45), None), (28, (-.58, .75, -.95), (.62, -.75, -1.5)), (32, (-.56, .75, -.7), (.6, .1, -1.15)), (36, (-.55, .7, -.66), (.58, .5, -.85)), (40, (-.55, .7, -.68), (.58, .5, -.85)), (44, (-.56, .75, -.9), (.6, .2, -1.1)), (48, (-.6, .85, -1.25), (.64, -.25, -1.45)), (51, (-.68, .95, -1.45), (.72, -.6, -1.55))):
        air(f, 'L', l, -22); r and air(f, 'R', r, -30)
    k.foot('L', 56, (-.85, 1.5, 0), 12, O); k.foot('L', 88, (-.85, 1.5, 0), 12, O); k.foot('L', 96, (-.62, .8, .14), 8, O - 6); k.foot('L', 104, (-.56, .42, 0), 8, O)
    k.foot('R', 56, (.92, -1.08, 0), -26, O - 26); k.foot('R', 60, (.92, -1.08, 0), -26, O - 32); k.foot('R', 87, (.92, -1.08, 0), -26, O - 30); k.foot('R', 94, (.68, -.7, .12), -24, O - 14); k.foot('R', 101, (.62, -.45, 0), -28, O)
    k.rest(56, only=('KNEE_R', 'KNEE_L'))
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(20, (.74, 1.64, .66), (-153, -4)); W(26, (.58, 1.5, .84), (-128, 25)); W(32, (.44, 1.38, 1.15), (-66, 18)); W(38, (.46, 1.38, 1.15), (-77, -25)); W(44, (.42, 1.36, 1.2), (-126, -14)); W(48, (.38, 1.24, 1.28), (-150, 14))
    W(50, (.42, 1.3, 1.2), (-166, 40)); W(53, (.48, 1.46, 1.08), (-90, 67)); W(55, (.68, 1.54, .92), (-33, 34)); W(57, (.88, 1.47, .84), (-25, -3)); W(59, (.94, 1.45, .84), (-23, -16)); W(63, (.86, 1.54, .74), (-21, -23)); W(88, (.86, 1.54, .7), (-20, -21)); k.carry(97, (.62, 1.54, .62), (-34, 28)); k.carry(104, (.5, 1.46, .74), (-72, 60)); k.carry(111, (.3, 1.36, .66), (-120, 52))
    k.grip(20, .85); k.grip(32, .98); k.grip(44, .95); k.grip(50, .72); k.grip(57, .68); k.grip(60, .68); k.grip(63, .72); k.grip(88, .72); k.grip(98, .72); k.grip(112, .72)
    k.elbow('R', 20, (2.6, 1.4, -.3)); k.elbow('R', 44, (2.6, 1.4, -.2)); k.elbow('R', 59, (2.4, 1.2, -.2)); k.elbow('R', 89, (2.4, 1.2, -.2))
    k.elbow('L', 10, (-2.0, 2.0, .2)); k.elbow('L', 44, (-2.0, 2.0, .2)); k.elbow('L', 52, (-2.4, 1.4, .2)); k.elbow('L', 59, (-2.6, 1.4, -.7)); k.elbow('L', 89, (-2.6, 1.4, -.7))
    k.rest(END)
    for n in ('HIPS', 'HEAD', 'FOOT_R', 'FOOT_L'): e = k.home[n].to_quaternion().to_euler(k.r.pb[n].rotation_mode); k._put(n, END, rotation_euler=(e.x + math.radians(O), e.y, e.z))
