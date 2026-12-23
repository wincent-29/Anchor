# Kapak 1 `v7`: gerak badan & kapak = v6, kakinya terkunci di kuda-kuda lebar sejak 0,15 dtk (user 2026-12-23). Dibuat dengan stage/relegs.py.
from stance import enter, step, leave
BASE = 'BoardingAxeSwing1_v6'

def motion(k):
    D = 2
    enter(k); step(k, 23, 35, D); leave(k, 53, D, 74)
    H = lambda f, *loc: k.body('HIPS', f, None, loc)   # (kanan, depan, atas); putaran pinggul tetap dari BASE
    H(8, .1, -.05, -.5); H(17, .15, -.2, -.6); H(24, .16, -.3, -.68); H(30, .02, .02, -.68); H(35, -.1, .24, -.82); H(40, -.12, .28, -.88); H(52, -.11, .26, -.84); H(66, 0, .02, -.3)
