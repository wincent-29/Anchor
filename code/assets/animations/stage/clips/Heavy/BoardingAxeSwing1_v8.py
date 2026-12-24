# Kapak 1 `v8` (user 2026-12-24: "weapon harus bergerak sesuai gerakan badan player bukan sebaliknya"): kanan atas -> depan -> SAMPING PINGGUL KIRI.
# Pinggul & dada berputar duluan (total +-55 derajat), kapak tertinggal di belakangnya lalu terbawa melewati dada. v7: dada 98 derajat, kapak cuma 21.
from stance import tall_enter, tall_step, tall_leave
from arc import arc
TOOL, END, HOME = 'BoardingAxe', 78, 'BoardingAxeIdle_v8'
ANCHOR = 43
BEATS = dict(Tahan=20, Lepas=25, Swish=27, KENA=33, Off=39, Pulih=52)

def motion(k):
    D = 2; k.travel(23, 35, D); tall_enter(k); tall_step(k, 23, 35, D); tall_leave(k, 53, D, 74)
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(6, (0, -16, 0), (.06, -.02, -.12)); B(18, (1, -28, 1), (.1, -.12, -.16)); B(24, (1, -30, 1), (.1, -.14, -.17)); B(30, (-2, 8, 0), (0, .05, -.2)); B(36, (-4, 30, -1), (-.06, .14, -.26)); B(42, (-4, 33, -1), (-.07, .15, -.26)); B(53, (-3, 30, -1), (-.05, .12, -.23)); B(67, (0, -2, 0), (.02, .02, -.13))
    C(8, (0, -6, 0)); C(20, (4, -22, 2)); C(26, (4, -25, 2)); C(32, (-4, 2, 0)); C(37, (-8, 26, -3)); C(43, (-9, 31, -3)); C(55, (-8, 28, -3)); C(70, (-3, 2, 0))
    H(18, (-2, -8, 0)); H(27, (-2, -6, 0)); H(34, (-6, 6, 0)); H(42, (-8, 18, 0)); H(54, (-6, 14, 0)); H(70, (-1, 0, 0))
    arc(k, [(12, (.85, 1.45, .1), (-96, 54)), (20, (1.1, 1.4, .5), (-132, 44)), (25, (1.2, 1.35, .55), (-144, 38)), (28, (1.15, 1.42, .5), (-128, 34)), (31, (.9, 1.7, .25), (-64, 20)), (33, (.6, 1.85, .0), (-4, 0)), (35, (.3, 1.85, -.2), (42, -12)), (38, (0.3, 1.95, -.1), (71, -23)), (43, (0.3, 1.95, -.05), (84, -26)), (54, (0.3, 1.95, -.03), (82, -25))])
    k.glide(61, (.35, 1.9, .05)); k.glide(69, (.55, 1.8, -.1))
    k.grip(20, .78); k.grip(33, .8); k.grip(43, .8); k.grip(54, .8)
    for f in (20, 27): k.elbow('R', f, (2.6, -.2, -1.0)); k.elbow('L', f, (-1.7, 1.2, -1.4))
    for f in (38, 54): k.elbow('R', f, (1.6, 1.6, -1.6)); k.elbow('L', f, (-2.6, .0, -1.2))
    k.rest(END, shift=(0, D, 0)); k.loose(END, home=END)
