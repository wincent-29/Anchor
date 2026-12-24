# Pose diam kapak `v8` (limb lepas, user 2026-12-24): dua tangan di depan perut, siku menggantung, kepala kapak naik ke kanan. Torso tegak.
TOOL, END = 'BoardingAxe', 192
BEATS = {}

def motion(k):
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        k.body('HIPS', f, (0, -10, 0), (.04, 0, -.09 + .018 * b)); k.body('CHEST', f, (-2 + 1.2 * b, 2, 0)); k.body('HEAD', f, (-1, 0, 0))
        k.foot('R', f, (.56, -.3, 0), -20); k.foot('L', f, (-.48, .28, 0), 6)
        k.weapon(f, (.55, 1.5, -.45), (-66, 44), edge=(.5, .85, 0)); k.grip(f, .9)
        k.elbow('R', f, (1.9, -.6, -1.6)); k.elbow('L', f, (-1.9, -.6, -1.6))
    k.loose(END, every=48, home=None)
