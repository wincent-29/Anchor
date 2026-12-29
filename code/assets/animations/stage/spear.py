# Pose bersama tombak dua tangan (Boarding Pike rev 2, pose disetujui user 2026-12-30). Tangan kiri di DEPAN tangan kanan, badan menyamping:
# hand = letak tangan kanan terhadap DADA; d = arah tombak di DUNIA (yaw + = kiri, pitch + = naik); arah tombak +-45-60 derajat dari dada.
from heavy import body
from stance import TALL, YAW
SPAN = (-2.4, -.75)
MARGIN = .42   # avatar pemain: lengannya beda ukuran, tombak mendekat 0,2-0,37 stud ke dada
ELBOW_R, ELBOW_L = (2, -.6, -1.6), (-1.9, .4, -1.7)
def pose(k, f, hips, chest, hand, d, grip, pitch=0, low=-.1, fwd=0, lead=1):
    body(k, f, hips, (pitch, chest, 0), low=low, fwd=fwd, lead=lead); k.weapon(f, hand, d, edge=(0, 0, -1)); k.grip(f, -grip); k.elbow('R', f, ELBOW_R); k.elbow('L', f, ELBOW_L)
# pose kunci yang disetujui: (hips, chest, tangan, arah, jarak tangan kiri, sisanya)
def drawn(k, f, **q): pose(k, f, -35, -50, (1.8, .85, -.6), (0, 3), 1.9, **{'pitch': 2, **q})
def struck(k, f, **q): pose(k, f, -20, -42, (.5, 1.3, -.2), (0, 0), .85, **{'pitch': -5, 'fwd': .15, **q})
