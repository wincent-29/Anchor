# Kapak 3 `v9` (penutup): dari samping pinggul kanan kapak diayun ke belakang lalu ke atas kepala, dihantam TEGAK LURUS. Badan membuka dulu, baru melipat; lengan & kapak menyusul.
# v8 membungkuk 36 derajat & pinggul turun 0,98 stud; kini jangkauannya dari lengan yang lepas.
from build import plane
from stance import tall_step, tall_leave
GROUND = .6
TOOL, END, HOME, START, ANCHOR = 'BoardingAxe', 96, 'BoardingAxeIdle_v8', ('BoardingAxeSwing2_v8', .7), 43
BEATS = dict(Tahan=17, Lepas=29, Swish=31, KENA=38, Off=42, Cabut=62)

def motion(k):
    D = 3.5; k.travel(28, 42, D); tall_step(k, 28, 42, D, .4); tall_leave(k, 66, D, 87)
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(12, (2, -14, 0), (.06, 0, -.2)); B(26, (4, -10, 0), (.05, -.1, -.14)); B(31, (0, 0, 0), (.02, .06, -.16)); B(37, (-6, 5, 0), (0, .2, -.28)); B(41, (-7, 6, 0), (0, .22, -.32)); B(61, (-6, 6, 0), (0, .2, -.3)); B(74, (-2, 0, 0), (.02, .02, -.18)); B(88, (0, -9, 0), (.04, -.02, -.11))
    C(14, (4, -10, 0)); C(28, (9, -8, 0)); C(33, (1, 0, 0)); C(38, (-10, 4, 0)); C(42, (-14, 5, 0)); C(62, (-13, 5, 0)); C(77, (-4, 2, 0)); C(90, (-2, 2, 0))
    H(15, (4, 0, 0)); H(28, (6, 0, 0)); H(36, (-4, 0, 0)); H(41, (-14, 0, 0)); H(62, (-11, 0, 0)); H(78, (-2, 0, 0))
    p = plane((180, 50), (0, 80), (0, -10)); W = lambda f, hand, d: k.weapon(f, hand, d, plane=p)
    k.glide(9, (1.1, 1.3, .3))
    W(18, (.5, 1.2, 1.3), (-172, 56)); W(28, (.35, 1.15, 1.4), (-177, 40)); W(32, (.3, 1.25, 1.35), (-179, 52)); W(34, (.3, 1.6, 1.1), (0, 84)); W(36, (.35, 1.8, .6), (0, 38)); W(38, (.4, 1.9, .1), (0, -8)); W(40, (.45, 1.85, -.1), (0, -28)); W(43, (.45, 1.85, -.15), (0, -33)); W(62, (.45, 1.85, -.12), (0, -31))
    k.glide(74, (.5, 1.65, -.1)); k.glide(84, (.5, 1.5, -.15)); k.grip(28, .75); k.grip(43, .78)
    k.rest(END, shift=(0, D, 0)); k.loose(END, home=END)
