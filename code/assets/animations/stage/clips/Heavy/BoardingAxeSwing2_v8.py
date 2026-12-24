# Kapak 2 `v8`: badan membuka ke kanan, kapak terseret dari samping pinggul kiri, melengkung setinggi dada, berakhir di SAMPING PINGGUL KANAN.
from stance import tall_step, tall_leave
from arc import arc
TOOL, END, HOME, START = 'BoardingAxe', 69, 'BoardingAxeIdle_v8', ('BoardingAxeSwing1_v8', .8)
ANCHOR = 36
BEATS = dict(Tahan=10, Lepas=17, Swish=20, KENA=25, Off=33, Pulih=44)

def motion(k):
    D = 1.5; k.travel(17, 29, D); tall_step(k, 17, 29, D); tall_leave(k, 45, D, 65)
    B, C, H = (lambda f, rot, loc: k.body('HIPS', f, rot, loc)), (lambda f, rot: k.body('CHEST', f, rot)), (lambda f, rot: k.body('HEAD', f, rot))
    B(9, (-3, 36, -1), (-.08, .06, -.22)); B(15, (-3, 37, -1), (-.09, .04, -.22)); B(22, (-2, 2, 0), (0, .1, -.2)); B(28, (-1, -27, 1), (.08, .12, -.22)); B(34, (-1, -32, 1), (.1, .12, -.22)); B(45, (-1, -29, 1), (.09, .1, -.2)); B(59, (0, -13, 0), (.05, .02, -.12))
    C(10, (-9, 33, -3)); C(17, (-8, 34, -3)); C(24, (-5, 0, 0)); C(29, (-4, -20, 3)); C(35, (-5, -26, 3)); C(46, (-5, -24, 3)); C(61, (-2, 0, 0))
    H(11, (-6, 16, 0)); H(24, (-4, 2, 0)); H(34, (-4, -14, 0)); H(46, (-3, -11, 0)); H(61, (-1, 0, 0))
    k.keep(8); k.keep(16)
    arc(k, [(21, (.35, 1.85, -.2), (52, -8)), (25, (.7, 1.8, .05), (-4, 4)), (28, (1.0, 1.6, .0), (-60, -4)), (31, (1.2, 1.4, -.25), (-98, -10)), (36, (1.25, 1.3, -.4), (-118, -16)), (46, (1.25, 1.3, -.37), (-115, -14))])
    k.glide(56, (.9, 1.4, -.3))
    k.grip(25, .78); k.grip(36, .78); k.grip(47, .78)
    for f in (30, 47): k.elbow('R', f, (2.6, -.6, -1.0)); k.elbow('L', f, (-1.4, 1.6, -1.6))
    k.rest(END, shift=(0, D, 0)); k.loose(END, home=END)
