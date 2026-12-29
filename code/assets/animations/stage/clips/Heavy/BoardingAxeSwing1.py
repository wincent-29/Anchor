# Pukulan 1: kapak ditarik ke belakang bahu kanan, lalu dibacok miring ke kiri dan berhenti di depan badan. Config: Hit 0,25; CancelAt 0,55.
from mathutils import Vector as V
from heavy import along, enter, hold, leave, pose, CROSS, L_OUT
TOOL, END, HOME, ANCHOR = 'BoardingAxe', 57, 'BoardingAxeIdle', 15
MARGIN = .12
BEATS = dict(Tahan=8, Swish=11, KENA=15, Off=19, Pulih=33)
D = [(-112, 54), (-72, 45), (-20, 12), (20, -10), (38, -18)]

def motion(k):
    enter(k); hold(k, 11, 33); E = along(*D); DN = E[4].normalized() + V((0, 0, -.8)); L = (CROSS, L_OUT)
    pose(k, 8, -10, (1, -15, 0), (1.15, 1.0, .65), (-104, 53), edge=E[0])
    pose(k, 11, -10, (1, -17, 0), (1.15, .95, .7), D[0], edge=E[0])
    pose(k, 13, -4, (-1, -7, 0), (1.0, 1.4, .5), D[1], edge=E[1])
    pose(k, 15, 1, (-2, 0, 0), (.85, 1.6, .25), D[2], edge=E[2])
    pose(k, 17, 5, (-3, 8, 0), (.75, 1.88, -.12), D[3], edge=E[3].normalized() + V((0, 0, -.4)))
    pose(k, 19, 8, (-4, 12, 0), (.8, 1.97, -.32), D[4], L, edge=DN)
    pose(k, 33, 8, (-3, 13, 0), (.8, 1.98, -.3), (39, -17), L, edge=DN, lead=0)
    leave(k, 35, END); k.glide(42, (.72, 1.9, -.28)); k.loose(END, home=END)
