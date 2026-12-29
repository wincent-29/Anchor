# Pose diam Cutlass (disetujui user 2026-12-29): berdiri santai, pedang menggantung di samping kanan, tangan kiri lepas. Hanya bernapas.
from one_hand import free, stand
TOOL, END, HOME = 'Cutlass', 192, 'DualDaggerIdle'
EXTRA = 0
BEATS = {}

def motion(k):
    k.left_free(0, 1)
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        k.body('HIPS', f, (0, -8, 0), (0, 0, -.05 + .012 * b)); k.body('CHEST', f, (-1 + 1.1 * b, -4, 0)); k.body('HEAD', f, (-.4 * b, 8, 0)); stand(k, f, False)
        k.weapon(f, (1.46, .55, -1.0 + .015 * b), (14, -34 + 1.2 * b), edge=(0, -.3, -1)); k.elbow('R', f, (1.9, -.9, -.6)); free(k, f, (-1.4, .2, -1.2 + .015 * b), (-1.9, -.6, -.4)); k.elbow('L', f, (-1.9, -.6, -.4))
