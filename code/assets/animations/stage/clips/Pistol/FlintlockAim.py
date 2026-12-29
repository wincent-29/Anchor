# Membidik sambil BERDIRI: pose tembak FlintlockShoot_v1 bingkai 0, seluruh badan, hanya bernapas. Berjalan: FlintlockAimWalk.
from pistol import pose, side
TOOL, END, HOME = 'Flintlock', 192, 'CutlassIdle'
EXTRA = 0
BEATS = {}

def motion(k):
    k.left_free(0, 1)
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        side(k, f); pose(k, f, 34, 26, (.95, 2.38, .6 + .012 * b), (0, 0), (-1.42, .1, -1.15 + .015 * b), (2.0, -.3, .1), (-2.1, -.7, -.4), lean=(.6 * b, -4))
