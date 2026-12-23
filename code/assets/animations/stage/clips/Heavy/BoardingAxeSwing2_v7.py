# Kapak 2 `v7`: gerak badan & kapak = v6, kuda-kuda pukulan 1 dipertahankan (kaki kanan tidak lagi melangkah melewati kiri).
from stance import step, leave
BASE, START = 'BoardingAxeSwing2_v6', ('BoardingAxeSwing1_v7', .8)

def motion(k):
    D = 1.5
    step(k, 17, 29, D); leave(k, 45, D, 65)
    H = lambda f, *loc: k.body('HIPS', f, None, loc)   # (kanan, depan, atas); putaran pinggul tetap dari BASE
    H(9, -.15, .16, -.92); H(16, -.16, .1, -.95); H(23, 0, .14, -.78); H(27, .06, .08, -.64); H(33, .1, 0, -.55); H(45, .1, 0, -.57); H(58, .06, 0, -.28)
