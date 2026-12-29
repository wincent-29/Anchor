# Lembar POSE KUNCI Flintlock v2: tembak menyamping ala duelis (gambar user 2026-12-29). 0 diam (= v1), 30 tembak & membidik, 60 sentak, 90 isi ulang.
from one_hand import stand
from pistol import pose, side
TOOL, END, HOME = 'Flintlock', 100, 'CutlassIdle'
EXTRA = 0
EXACT = (30, 60, 90)
BEATS = dict(Diam=0, TEMBAK=30, Sentak=60, IsiUlang=90)
REST, REST_L = (-1.42, .1, -1.15), (-2.1, -.7, -.4)

def motion(k):
    k.left_free(0, 1); stand(k, 0, False)
    pose(k, 0, -8, -4, (1.62, .17, -1.0), (-20, -36), (-1.4, .2, -1.2), (1.9, -.9, -.6), (-1.9, -.6, -.4), lean=(-1, 0), low=-.05)
    for f in (30, 60, 90): side(k, f)
    pose(k, 30, 34, 26, (.95, 2.38, .6), (0, 0), REST, (2.0, -.3, .1), REST_L, lean=(0, -4))
    pose(k, 60, 33, 24, (1.12, 2.05, .95), (0, 46), REST, (2.2, -.4, -.1), REST_L, lean=(0, -6))
    pose(k, 90, 30, 14, (.35, 1.35, -.55), (108, 28), (-.3, 1.52, .62), (2.2, .1, -.8), (-2.0, .4, -.5), lean=(-3, 0))
