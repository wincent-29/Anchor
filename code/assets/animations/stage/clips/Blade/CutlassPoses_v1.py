# Lembar POSE KUNCI Cutlass (titik cek 2, belum animasi): 0 diam, 30/60 pukulan 1 tarik/kena, 90/120 pukulan 2, 150/180 pukulan 3.
# Archetype Blade: kanan -> kiri, kiri -> kanan, naik. User 2026-12-29: ayunan sempit (+-90 derajat, berhenti di depan badan), satu tangan, badan tegak.
from build import way
from one_hand import free, stand
TOOL, END, HOME = 'Cutlass', 192, 'DualDaggerIdle'
EXTRA = 0   # lembar pose: bingkai antara tidak dipakai
BEATS = dict(Diam=0, Tarik1=30, KENA1=60, Tarik2=90, KENA2=120, Tarik3=150, KENA3=180)

def pose(k, f, hips, chest, head, hand, d, edge, off, elbow_r, elbow_l, tall=True):
    k.body('HIPS', f, (0, hips, 0), (0, 0, -.1 if tall else -.05)); k.body('CHEST', f, chest); k.body('HEAD', f, head); stand(k, f, tall)
    k.weapon(f, hand, d, edge=edge); k.elbow('R', f, elbow_r); free(k, f, off, elbow_l); k.elbow('L', f, elbow_l)

def motion(k):
    k.left_free(0, 1)
    pose(k, 0, -8, (-1, -4, 0), (0, 8, 0), (1.42, .55, -1.0), (14, -34), (0, -.3, -1), (-1.4, .2, -1.2), (1.9, -.9, -.6), (-1.9, -.6, -.4), tall=False)
    L = lambda *a: way(*a)   # mata tajam menghadap arah ayunan
    pose(k, 30, -26, (0, -26, 0), (0, 40, 0), (1.75, .15, .35), (-48, 46), L(20, -20), (-1.2, 1.15, -.35), (2.4, -.9, -.4), (-1.9, .3, -.9))
    pose(k, 60, 14, (-5, 16, 0), (0, -18, 0), (.75, 1.75, -.15), (18, -4), L(100, -25), (-1.6, .1, -.9), (1.9, .5, -.9), (-2.1, -.9, -.6))
    pose(k, 90, 20, (-2, 20, 0), (0, -30, 0), (.5, 1.75, -.1), (46, 8), L(-10, 0), (-1.7, .1, -.9), (2.1, .9, -.8), (-2.2, -.9, -.6))
    pose(k, 120, -12, (-3, -14, 0), (0, 18, 0), (1.35, 1.6, -.1), (-16, 0), L(-105, 0), (-1.55, .5, -.9), (2.3, .3, -.8), (-2.1, -.6, -.7))
    pose(k, 150, -22, (-6, -22, 0), (2, 34, 0), (1.6, .8, -.65), (-34, -36), L(-10, 40), (-1.3, .9, -.6), (2.3, -.6, -.5), (-2.0, .1, -.9))
    pose(k, 180, 10, (6, 12, 0), (-4, -16, 0), (1.0, 1.55, .55), (4, 38), L(10, 120), (-1.7, .0, -.9), (2.1, .5, -.4), (-2.2, -.9, -.6))
