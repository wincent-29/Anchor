# Pose diam Flintlock: berdiri santai, pistol menggantung di samping kanan, laras miring ke bawah. Hanya bernapas.
from one_hand import free, stand
TOOL, END, HOME = 'Flintlock', 192, 'CutlassIdle'
EXTRA = 0
BEATS = {}

def motion(k):
    k.left_free(0, 1)
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        k.body('HIPS', f, (0, -8, 0), (0, 0, -.05 + .012 * b)); k.body('CHEST', f, (-1 + 1.1 * b, -4, 0)); k.body('HEAD', f, (-.4 * b, 0, 0)); stand(k, f, False)
        k.weapon(f, (1.56, .5, -1.0 + .015 * b), (-20, -36 + 1.2 * b), edge=(0, 0, -1)); k.elbow('R', f, (1.9, -.9, -.6)); free(k, f, (-1.4, .2, -1.2 + .015 * b), (-1.9, -.6, -.4)); k.elbow('L', f, (-1.9, -.6, -.4))
