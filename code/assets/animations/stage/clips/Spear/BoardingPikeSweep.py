# Pukulan 2: dari ujung tusukan, mata tombak dibawa ke kanan lalu menyapu ke kiri depan setinggi pinggang. Config: Hit 0,24; CancelAt 0,52.
from heavy import hold, leave
from spear import SPAN, MARGIN, pose
TOOL, END, HOME, START, ANCHOR = 'BoardingPike', 55, 'BoardingPikeIdle', ('BoardingPikeThrust1', .5), 14
BEATS = dict(Tahan=8, Swish=11, KENA=14, Off=18, Pulih=30)

def motion(k):
    hold(k, 0, 31)
    pose(k, 5, -36, -56, (.7, 1.15, -.35), (-30, 6), .95, pitch=0)
    pose(k, 8, -45, -66, (.75, 1.1, -.4), (-52, 8), .95, pitch=2); pose(k, 10, -45, -67, (.75, 1.1, -.4), (-54, 8), .95, pitch=2)
    pose(k, 12, -36, -56, (.72, 1.1, -.4), (-32, 1), .92, pitch=-1)
    pose(k, 14, -20, -40, (.7, 1.1, -.4), (4, -7), .9, pitch=-4)
    pose(k, 16, -9, -25, (.7, 1.0, -.2), (34, -10), .82, pitch=-5)
    pose(k, 18, -4, -16, (.7, .95, .0), (46, -10), .78, pitch=-5)
    pose(k, 30, -4, -16, (.7, .95, -.02), (45, -8), .78, pitch=-4, lead=0)
    leave(k, 33, END); k.loose(END, home=END)
