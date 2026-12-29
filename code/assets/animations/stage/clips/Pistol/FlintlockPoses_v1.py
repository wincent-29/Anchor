# Lembar POSE KUNCI Flintlock (titik cek 2, belum animasi): 0 diam, 30 tembak (= pose membidik), 60 sentak, 90 isi ulang.
# Kartu gerak disetujui user 2026-12-29: lengan lurus menembak, pistol tersentak ke atas, isi ulang singkat di depan dada. Acuan: Ref_Flintlock_Pistol.
from one_hand import free, stand
TOOL, END, HOME = 'Flintlock', 100, 'CutlassIdle'
EXTRA = 0   # lembar pose: bingkai antara tidak dipakai
EXACT = (30, 60, 90)
BEATS = dict(Diam=0, TEMBAK=30, Sentak=60, IsiUlang=90)

def pose(k, f, hips, chest, hand, d, off, elbow_r, elbow_l, tall=True):   # d = (yaw, pitch) laras di dunia; kepala selalu menatap depan
    k.body('HIPS', f, (0, hips, 0), (0, 0, -.1 if tall else -.05)); k.body('CHEST', f, chest); k.body('HEAD', f, (0, 0, 0)); stand(k, f, tall)
    k.weapon(f, hand, d, edge=(0, 0, -1)); k.elbow('R', f, elbow_r); free(k, f, off, elbow_l); k.elbow('L', f, elbow_l)

def motion(k):
    k.left_free(0, 1)
    pose(k, 0, -8, (-1, -4, 0), (1.55, .5, -1.0), (-20, -36), (-1.4, .2, -1.2), (1.9, -.9, -.6), (-1.9, -.6, -.4), tall=False)
    pose(k, 30, 6, (-2, 12, 0), (1.55, 1.6, .72), (0, 4), (-1.55, -.1, -1.05), (2.1, 0.4, 0.1), (-2.1, -.9, -.4))
    pose(k, 60, 4, (2, 9, 0), (1.62, 1.35, .86), (0, 46), (-1.6, -.05, -1.0), (2.3, .2, -.1), (-2.2, -.9, -.4))
    pose(k, 90, -8, (-3, -10, 0), (1.12, 1.08, -.55), (66, 28), (-.42, 1.62, .55), (2.3, -.1, -.7), (-2.0, .5, -.4))
