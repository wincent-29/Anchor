# Pose diam Boarding Pike rev 2 (disetujui user 2026-12-30): dua tangan, tombak menyilang rendah di depan perut, siku turun.
from spear import SPAN, ELBOW_R, ELBOW_L
MARGIN = .1   # tombak lewat di bawah dada; letaknya dicari supaya siku <= 25 derajat di boneka & avatar (2026-12-30)
TOOL, END = 'BoardingPike', 192
BEATS = {}

def motion(k):
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        k.body('HIPS', f, (0, -14, 0), (.03, 0, -.055 + .015 * b)); k.body('CHEST', f, (1.2 * b, -14, 0)); k.body('HEAD', f, (0, 0, 0))
        k.foot('R', f, (.56, -.3, 0), -20); k.foot('L', f, (-.48, .28, 0), 8)
        k.weapon(f, (1.1, 1.14, -.75), (52, 8), edge=(0, 0, -1)); k.grip(f, -1.05); k.elbow('R', f, ELBOW_R); k.elbow('L', f, ELBOW_L)
    k.loose(END, every=48, home=None)
