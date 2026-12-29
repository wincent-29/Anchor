# Pukulan 1: tombak ditarik ke belakang pinggul, lalu menyentak lurus. Config: Hit 0,23; CancelAt 0,50.
from heavy import enter, hold, leave
from spear import SPAN, MARGIN, drawn, pose, struck
TOOL, END, HOME, ANCHOR = 'BoardingPike', 52, 'BoardingPikeIdle', 14
BEATS = dict(Tahan=7, Swish=10, KENA=14, Off=17, Pulih=28)

def motion(k):
    enter(k); hold(k, 11, 29)
    pose(k, 4, -26, -36, (1.45, .85, -.63), (12, 5), 1.5)
    drawn(k, 8); drawn(k, 10, pitch=3)
    pose(k, 12, -25, -44, (1.0, 1.15, -.35), (0, 1), 1.25, pitch=-3, fwd=.1)
    struck(k, 14); struck(k, 17, pitch=-6, fwd=.17)
    pose(k, 28, -21, -42, (.55, 1.27, -.22), (1, 0), .88, pitch=-4, fwd=.12, lead=0)
    leave(k, 31, END); k.loose(END, home=END)
