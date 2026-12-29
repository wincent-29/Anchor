# Pukulan 3 (penutup): tarikan setinggi dada sambil condong mundur, lalu tusukan terjauh dengan satu langkah. Config: Hit 0,33; CancelAt 0,68.
from heavy import hold
from stance import TALL, YAW
from spear import SPAN, MARGIN, pose
TOOL, END, HOME, START, ANCHOR = 'BoardingPike', 68, 'BoardingPikeIdle', ('BoardingPikeSweep', .52), 20
BEATS = dict(Tahan=11, Swish=16, KENA=20, Off=23, Pulih=40)

def motion(k):
    (a, b), (c, d) = TALL; hold(k, 0, 14)
    pose(k, 6, -24, -36, (1.35, 1.0, -.05), (18, -2), 1.2, pitch=3)
    pose(k, 11, -40, -52, (1.9, 1.05, .1), (0, -2), 1.35, pitch=8, fwd=-.2); pose(k, 14, -40, -53, (1.92, 1.05, .1), (0, -2), 1.35, pitch=9, fwd=-.22)
    pose(k, 17, -27, -49, (1.2, 1.2, .08), (0, -2), 1.1, pitch=-3, fwd=.3, low=-.16)
    pose(k, 20, -14, -44, (.55, 1.25, .02), (0, -2), .8, pitch=-13, fwd=.7, low=-.24)
    pose(k, 23, -14, -44, (.55, 1.25, .02), (0, -2), .8, pitch=-14, fwd=.75, low=-.24)
    pose(k, 40, -15, -44, (.56, 1.24, 0), (0, -1), .81, pitch=-12, fwd=.68, low=-.22, lead=0)
    k.foot('L', 16, (a, b + .6, .16), 8, 8); k.foot('L', 20, (a, b + .95, 0), 8); k.foot('L', 40, (a, b + .95, 0), 8); k.foot('L', 46, (-.52, .85, .13), 8, -6); k.foot('L', 53, (-.48, .28, 0), 6)
    k.foot('R', 18, (c, d, 0), YAW['R'], -16); k.foot('R', 40, (c, d, 0), YAW['R'], -14); k.foot('R', 49, (c, d, 0), YAW['R'], -2); k.foot('R', 55, (.58, -.42, .09), -28); k.rest(END)
    k.loose(END, home=END)
