# Pukulan 2: mata kapak dibalik di genggaman, lalu bacokan balik ke kanan, berhenti di depan badan. Config: Hit 0,25; CancelAt 0,55.
from mathutils import Vector as V
from heavy import along, hold, leave, pose, CROSS, L_OUT
TOOL, END, HOME, START, ANCHOR = 'BoardingAxe', 55, 'BoardingAxeIdle', ('BoardingAxeSwing1', .55), 15
MARGIN = .12
BEATS = dict(Tahan=8, Swish=11, KENA=15, Off=19, Pulih=33)
D = [(42, 0), (20, 0), (-8, 0), (-36, 3), (-54, 8)]

def motion(k):
    hold(k, 0, 33); E = along(*D); UP = E[4].normalized() + V((0, 0, 1)); L = (CROSS, L_OUT)
    pose(k, 8, 10, (-2, 15, 0), (.95, 2.0, -.3), (37, -4), L, edge=E[0])
    pose(k, 11, 10, (-2, 17, 0), (.95, 2.0, -.28), D[0], L, edge=E[0])
    pose(k, 13, 4, (-3, 7, 0), (.88, 1.95, -.14), D[1], L, edge=E[1])
    pose(k, 15, -3, (-3, -5, 0), (.8, 1.78, -.05), D[2], edge=E[2])
    pose(k, 17, -7, (-3, -12, 0), (1.0, 1.78, 0), D[3], edge=E[3])
    pose(k, 19, -9, (-2, -15, 0), (1.1, 1.85, 0), D[4], edge=E[4].normalized() + V((0, 0, .55)))
    pose(k, 33, -9, (-2, -15, 0), (1.15, 1.9, .06), (-56, 13), edge=UP, lead=0)
    leave(k, 34, END); k.weapon(43, (.95, 1.85, -.08), (-60, 24), edge=(0, .5, .8)); k.glide(49, (.75, 1.65, -.3));   # mata kembali ke depan lewat ATAS, bukan memuntir lewat bawah
    k.loose(END, home=END)
