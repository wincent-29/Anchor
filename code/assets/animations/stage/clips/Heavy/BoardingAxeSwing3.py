# Pukulan 3 (penutup): kapak naik lewat kanan ke atas kepala, lalu dihantam TEGAK LURUS dan tertahan rendah. Config: Hit 0,32; CancelAt 0,70.
from build import plane
from heavy import hold, leave, pose, HIGH, L_HIGH
GROUND = .5
TOOL, END, HOME, START, ANCHOR = 'BoardingAxe', 68, 'BoardingAxeIdle', ('BoardingAxeSwing2', .55), 19
MARGIN = .12
BEATS = dict(Tahan=11, Swish=15, KENA=19, Off=22, Pulih=42)

def motion(k):
    hold(k, 0, 42); p = plane((180, 50), (0, 80), (0, -10)); H = (HIGH, L_HIGH)
    pose(k, 7, -8, (0, -11, 0), (.95, 1.5, .5), (-82, 38), edge=(0, 0, 1))
    pose(k, 10, -5, (3, -7, 0), (.6, 1.3, 1.0), (-126, 58), H, edge=(0, 0, 1), low=-.1)
    pose(k, 13, -3, (5, -4, 0), (.3, 1.16, 1.3), (-178, 54), H, plane=p, low=-.08)
    pose(k, 14, -3, (6, -4, 0), (.3, 1.18, 1.34), (-178, 54), H, plane=p, low=-.07)
    pose(k, 16, -1, (2, -1, 0), (.32, 1.35, 1.25), (0, 88), H, plane=p, low=-.1)
    pose(k, 18, 2, (-4, 2, 0), (.38, 1.7, .55), (0, 36), plane=p, low=-.14, fwd=.06)
    pose(k, 20, 4, (-9, 4, 0), (.4, 1.8, -.12), (0, -14), plane=p, low=-.17, fwd=.1)
    pose(k, 22, 4, (-10, 4, 0), (.4, 1.8, -.25), (0, -28), plane=p, low=-.18, fwd=.1)
    pose(k, 42, 4, (-9, 4, 0), (.4, 1.8, -.23), (0, -26), plane=p, low=-.16, fwd=.1, lead=0)
    leave(k, 46, END); k.glide(54, (.5, 1.65, -.2)); k.loose(END, home=END)
