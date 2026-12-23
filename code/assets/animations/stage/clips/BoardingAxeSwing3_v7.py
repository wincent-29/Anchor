# Kapak 3 `v7`: gerak badan & kapak = v6, satu hentakan kaki depan saat menghantam, tanpa mengangkat lutut tinggi.
from stance import step, leave
BASE, START = 'BoardingAxeSwing3_v6', ('BoardingAxeSwing2_v7', .7)

def motion(k):
    D = 3.5
    step(k, 28, 42, D, .45); leave(k, 66, D, 87)
    H = lambda f, *loc: k.body('HIPS', f, None, loc)   # (kanan, depan, atas); putaran pinggul tetap dari BASE
    H(13, .1, -.06, -.5); H(27, .12, -.2, -.56); H(32, .03, .1, -.32); H(37, -.05, .3, -.95); H(41, -.06, .34, -1.08); H(61, -.06, .32, -1.04); H(74, .03, .02, -.55); H(88, .04, -.05, -.14)
