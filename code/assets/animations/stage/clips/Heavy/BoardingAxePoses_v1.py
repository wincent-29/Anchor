# Lembar POSE KUNCI Boarding Axe (titik cek 2, belum animasi). Kartu disetujui user 2026-12-29: ayunan sempit di depan badan, kepala diam, torso tenang, kaki tegak, selalu dua tangan.
# Bingkai tiap pose: lihat BEATS
from build import way, plane
from stance import TALL, YAW
GROUND = .5
MARGIN = .12
GAP = 999   # lembar pose: tidak perlu pose tengah
# Acuan tarikan & tempo: kapak besar The Forge (user 2026-12-29), vault Ref_Axe_Two_Handed
TOOL, END, HOME, ANCHOR = 'BoardingAxe', 880, 'BoardingAxeIdle_v8', 200
BEATS = dict(Diam=40, Tarik1=120, KENA1=200, Akhir1=280, Tarik2=360, KENA2=440, Akhir2=520, Angkat3=600, KENA3=680, AngkatSkill=760, KENASkill=840)

def motion(k):
    def pose(f, hips, chest, hand, d, elbow_r, elbow_l, edge=None, plane=None, low=-.12, fwd=0, grip=.75, tall=True):
        k.body('HIPS', f, (0, hips, 0), (0, fwd, low)); k.body('CHEST', f, chest); k.body('HEAD', f, (0, 0, 0))
        (a, b), (c, e) = TALL if tall else ((-.48, .28), (.56, -.3)); k.foot('L', f, (a, b, 0), 8); k.foot('R', f, (c, e, 0), YAW['R'] if tall else -20)
        k.weapon(f, hand, d, edge=edge, plane=plane); k.grip(f, grip); k.elbow('R', f, elbow_r); k.elbow('L', f, elbow_l)
    OUT, L_IN = (2.4, -.3, -1.0), (-1.8, .8, -1.4)
    pose(40, -8, (-1, 0, 0), (.55, 1.4, -.5), (-64, 42), (1.9, -.6, -1.6), (-1.9, -.6, -1.6), edge=(.5, .85, 0), low=-.07, tall=False)
    pose(120, -10, (1, -17, 0), (1.15, .95, .7), (-108, 52), OUT, L_IN, edge=way(-18, -10))
    pose(200, 4, (-3, 6, 0), (.6, 1.75, 0), (4, -4), OUT, L_IN, edge=way(94, -28))
    pose(280, 8, (-4, 13, 0), (.5, 1.95, -.4), (46, -20), (2.2, .6, -1.6), (-2.2, .2, -1.4), edge=way(136, -20))
    pose(360, 10, (-2, 16, 0), (.5, 1.9, -.15), (52, 2), (2.2, .6, -1.6), (-2.2, .2, -1.4), edge=way(-38, 0))
    pose(440, -3, (-3, -5, 0), (.75, 1.75, -.05), (-4, 0), OUT, L_IN, edge=way(-94, 4))
    pose(520, -9, (-2, -15, 0), (1.1, 1.8, 0), (-50, 6), OUT, (-1.5, 1.4, -1.4), edge=way(-146, 4))
    p = plane_of()
    pose(600, -3, (5, -4, 0), (.3, 1.1, 1.3), (-178, 52), (2.2, .8, .2), (-2.2, .8, .2), plane=p)
    pose(680, 4, (-9, 4, 0), (.4, 1.8, -.2), (0, -24), OUT, L_IN, plane=p, low=-.16, fwd=.1)
    pose(760, -4, (12, -5, 0), (.15, 1.15, 1.65), (-179, 46), (2.2, .8, .2), (-2.2, .8, .2), plane=p, low=-.06)
    pose(840, 5, (-14, 5, 0), (.42, 1.65, -.75), (0, -44), OUT, L_IN, plane=p, low=-.28, fwd=.18)
    k.loose(END, every=40, home=None)
def plane_of(): return plane((180, 50), (0, 80), (0, -10))
