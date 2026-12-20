# Animasi Active Skill Cutlass Tier 3 (tahan -> slash dash menembus barisan -> pulih). Jalankan: python cutlass_lunge.py
# Hasil: ../CutlassLunge.json (rotasi sendi per frame untuk KeyframeSequence + matriks dunia untuk pratinjau Blender).
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from animate import *

BEAT = dict(ChargeStart=.20, Charged=.85, Release=.95, Hit=1.08, Hit2=1.15, Hit3=1.22, DashEnd=1.32, Recover=1.48, Rise=1.85, End=2.35)
LEN = 2.65
DASH = 28.0  # stud; di game digerakkan kode, animasinya sendiri diam di tempat
# Tiap pose: pelvis = geser (x, y, z), hip/waist = (condong, putar, miring) derajat, hand/blade/foot relatif HumanoidRootPart (y dari tanah)
idle = dict(pelvis=(0, -.06, 0), hip=(0, -8, 0), waist=(-3, -4, 0), rh=(1.55, 2.25, -.55), blade=(-.15, .45, -1), lh=(-1.6, 2.3, -.2),
            rf=(.6, 0, .25, 0, -15), lf=(-.55, 0, -.2, 0, 5), head=(0, 0))
# Tahan: pedang dua tangan di atas bahu kanan, ujungnya ke belakang (gaya sword dash Sea of Thieves)
coil = dict(pelvis=(.05, -.32, .3), hip=(-2, -24, 0), waist=(-4, -22, 3), rh=(1.2, 4.65, -.1), blade=(-.45, .32, 1), lh=(.5, 4.45, -.75),
            rf=(.7, 0, 1.0, 0, -40), lf=(-.45, 0, -.9, 0, 0), head=(-2, 0))
full = {**coil, 'pelvis': (.08, -.5, .45), 'hip': (-4, -28, 0), 'waist': (-6, -26, 4), 'rh': (1.25, 4.5, .1), 'lh': (.5, 4.25, -.6)}
dip = {**full, 'pelvis': (.05, -.66, .3), 'hip': (-12, -28, 0), 'blade': (-.3, .4, 1)}
run = dict(rf=(.5, .42, -1.35, 14, 0), lf=(-.5, .38, 1.35, -58, 10))
over = dict(pelvis=(0, -.35, -.2), hip=(-16, -8, 0), waist=(-4, -14, -3), rh=(1.75, 5.1, -.25), blade=(.35, 1, .25), lh=(-1.2, 3.2, -1.5), head=(4, 0), **run)
cut1 = dict(pelvis=(0, -.4, -.3), hip=(-22, 8, 0), waist=(-8, 8, -3), rh=(1.75, 4.15, -1.9), blade=(.9, .45, -.75), lh=(-1.7, 3.0, -.6), head=(5, 0), **run)
cut2 = dict(pelvis=(0, -.5, -.4), hip=(-27, 24, 0), waist=(-13, 22, -5), rh=(.45, 3.1, -2.9), blade=(-.15, -.06, -1), lh=(-1.8, 2.9, .6), head=(6, 0), **run)
cut3 = dict(pelvis=(0, -.62, -.4), hip=(-30, 34, 0), waist=(-18, 34, -7), rh=(-.85, 2.35, -2.3), blade=(-1, -.2, -.35), lh=(-1.5, 2.9, 1.2), head=(6, 0),
            rf=(.5, .1, -1.45, 4, 0), lf=(-.5, .3, 1.3, -50, 15))
land = dict(pelvis=(0, -.82, -.4), hip=(-30, 38, 0), waist=(-22, 36, -8), rh=(-1.25, 1.95, -1.65), blade=(-1, -.2, .45), lh=(-1.35, 2.7, 1.2), head=(2, 0),
            rf=(.55, 0, -1.5, 0, 0), lf=(-.55, .12, .95, -38, 20))
# Pulih: membungkuk kehabisan napas, pedang rendah di depan kiri
tired = dict(pelvis=(0, -.62, -.2), hip=(-26, 20, 0), waist=(-26, 14, 0), rh=(-.1, 1.65, -1.75), blade=(-.8, -.32, -.75), lh=(-1.35, 1.9, -.9),
             rf=(.55, 0, -1.2, 0, -5), lf=(-.55, 0, .6, 0, 15), head=(-18, 0))
breath = {**tired, 'pelvis': (0, -.56, -.2), 'waist': (-21, 14, 0), 'rh': (-.05, 1.75, -1.75), 'lh': (-1.35, 2.0, -.85)}
B = BEAT
line = lambda t: t
KEYS = [(0, idle, smooth), (B['ChargeStart'], idle, smooth), (.48, coil, back), (B['Charged'], full, smooth), (B['Release'], dip, smooth), (1.03, over, smooth),
        (B['Hit'], cut1, inn(1.3)), (B['Hit2'], cut2, line), (B['Hit3'], cut3, line), (B['DashEnd'], land, out(2)), (B['Recover'], tired, smooth),
        (1.67, breath, smooth), (B['Rise'], tired, smooth), (B['End'], idle, smooth), (LEN, idle, smooth)]


def getar(t, v):
    if B['ChargeStart'] + .3 < t < B['Release']:                      # otot bergetar makin kuat selama ditahan
        g = (t - .5) / .45; v['rh'] += np.array([0, np.sin(t * 95), np.cos(t * 81)]) * .03 * g; v['waist'][2] += np.sin(t * 88) * .7 * g
def travel(t):  # melesat hampir rata, lalu meluncur sedikit saat mendarat
    k = max(0., min(1, (t - .96) / (B['DashEnd'] - .96))); s = max(0., min(1, (t - B['DashEnd']) / .16))
    return DASH * (.95 * (1 - (1 - k) ** 1.3) + .05 * (1 - (1 - s) ** 2))

build('CutlassLunge', BEAT, LEN, KEYS, getar, travel, DASH)
