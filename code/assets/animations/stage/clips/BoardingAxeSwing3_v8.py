# Kapak 3 (penutup) `v8`: diangkat ke atas belakang kepala, dihantam TEGAK LURUS di tengah badan & menancap, lalu dicabut. Kaki = v7 (satu hentakan kaki depan). Config: Hit 0,60-0,72; laju 0,46-0,70 (3,5 stud).
# v7 mendarat 34 derajat ke kanan dengan dada terpuntir (user 2026-12-23: "miring, ga sesuai dengan orang waktu ngayun kebawah"). Bahu digeser ke depan supaya tangan muat di depan dada.
from build import plane
from stance import step, leave
GROUND = .5; EXACT = (32, 34, 36, 38, 40, 43, 62, 74)
TOOL, END, START = 'BoardingAxe', 96, ('BoardingAxeSwing2_v7', .7)
BEATS = dict(Tahan=17, Lepas=29, Swish=31, KENA=38, Off=42, Cabut=62)

def motion(k):
    D = 3.5; k.travel(28, 42, D); step(k, 28, 42, D, .45); leave(k, 66, D, 87)
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(13, (5, -8, 0), (.08, -.06, -.5)); B(27, (8, -10, 0), (.06, -.2, -.56)); B(32, (0, 0, 0), (.02, .1, -.42)); B(37, (-13, 7, 0), (0, .3, -.85)); B(41, (-16, 9, 0), (0, .36, -.98)); B(61, (-15, 9, 0), (0, .34, -.94)); B(74, (-6, 4, 0), (.02, .02, -.5)); B(88, (-1, -8, 0), (.04, -.05, -.14))
    C(15, (12, -8, 0)); C(29, (18, -10, 0)); C(34, (2, 0, 0)); C(38, (-15, 7, 0)); C(42, (-20, 9, 0)); C(62, (-19, 9, 0)); C(77, (-6, 2, 0)); C(90, (-3, 0, 0))
    H(16, (6, 0, 0)); H(29, (7, 0, 0)); H(36, (-6, 0, 0)); H(41, (-18, 0, 0)); H(62, (-14, 0, 0)); H(78, (-2, 0, 0))
    for f, y, z in ((0, 0, 0), (17, .3, .3), (29, .34, .34), (34, .4, .3), (38, .4, 0), (62, .4, 0), (74, .25, 0), (88, 0, 0)): k.shoulder(f, (0, y, z), (.4 * y, y, z))
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    W(17, (.36, 1.2, 1.3), (-172, 58)); W(28, (.28, 1.18, 1.38), (-177, 42)); W(32, (.2, 1.22, 1.32), (-179, 50)); W(34, (.18, 1.58, 1.08), (0, 84)); W(36, (.24, 1.8, .72), (0, 40)); W(38, (.52, 1.93, .4), (0, 0)); W(40, (.62, 1.93, .42), (0, -12)); W(43, (.63, 1.93, .43), (0, -14)); W(62, (.62, 1.94, .44), (0, -13)); W(74, (.5, 1.8, .35), (-20, 16))
    k.grip(16, .74); k.grip(32, .77); k.grip(35, .81); k.grip(39, .72); k.grip(62, .72)
    k.elbow('R', 16, (2.4, 1.0, .2)); k.elbow('R', 32, (2.6, .7, .2)); k.elbow('R', 39, (2.6, .7, -.6)); k.elbow('R', 62, (2.6, .7, -.6)); k.elbow('L', 16, (-2.4, 1.0, .2)); k.elbow('L', 32, (-2.6, .7, .2)); k.elbow('L', 39, (-2.6, .7, -.6)); k.elbow('L', 62, (-2.6, .7, -.6))
    k.rest(END, shift=(0, D, 0))
