# Skill Cleave Down: kapak diangkat pelan & ditahan, badan condong ke belakang, lalu membelah TEGAK LURUS sampai menancap, dicabut. Kaki tetap tegak. Config: Hit 0,75.
from build import plane
from heavy import enter, hold, leave, pose, HIGH, L_HIGH
GROUND = .5
TOOL, END, HOME, ANCHOR = 'BoardingAxe', 92, 'BoardingAxeIdle', 46
MARGIN = .12
BEATS = dict(Tahan=22, Kilau=34, Lepas=40, Swish=42, KENA=45, Off=48, Cabut=64)

def motion(k):
    enter(k); hold(k, 12, 64); p = plane((180, 50), (0, 80), (0, -10)); H = (HIGH, L_HIGH)
    k.grip(20, .75); k.glide(9, (.6, 1.45, .4))
    pose(k, 20, -4, (8, -4, 0), (.2, 1.22, 1.6), (-179, 58), H, plane=p, low=-.07, lead=2)
    pose(k, 39, -4, (13, -5, 0), (.12, 1.36, 1.74), (-179, 57), H, plane=p, low=-.04, lead=2)
    pose(k, 42, -1, (4, -1, 0), (.25, 1.4, 1.35), (0, 86), H, plane=p, low=-.1, lead=2)
    pose(k, 44, 3, (-6, 3, 0), (.38, 1.7, .5), (0, 34), plane=p, low=-.18, fwd=.1, lead=2)
    pose(k, 46, 5, (-13, 5, 0), (.42, 1.68, -.55), (0, -28), plane=p, low=-.26, fwd=.17)
    pose(k, 48, 5, (-14, 5, 0), (.42, 1.65, -.75), (0, -44), plane=p, low=-.28, fwd=.18)
    pose(k, 64, 5, (-13, 5, 0), (.42, 1.65, -.73), (0, -43), plane=p, low=-.26, fwd=.18, lead=0)
    leave(k, 68, END); k.glide(75, (.5, 1.6, -.4)); k.loose(END, home=END)
