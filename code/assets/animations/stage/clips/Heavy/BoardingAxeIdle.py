# Pose diam Boarding Axe (kartu & pose disetujui user 2026-12-29): dua tangan, kapak menyilang di depan dada, siku turun, kaki terbuka sedikit.
TOOL, END = 'BoardingAxe', 192
MARGIN = .12
BEATS = {}

def motion(k):
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        k.body('HIPS', f, (0, -8, 0), (.04, 0, -.07 + .018 * b)); k.body('CHEST', f, (-1 + 1.2 * b, 0, 0)); k.body('HEAD', f, (0, 0, 0))
        k.foot('R', f, (.56, -.3, 0), -20); k.foot('L', f, (-.48, .28, 0), 6)
        k.weapon(f, (.55, 1.4, -.5), (-64, 42), edge=(.5, .85, 0)); k.grip(f, .8)
        k.elbow('R', f, (1.9, -.6, -1.6)); k.elbow('L', f, (-1.9, -.6, -1.6))
    k.loose(END, every=48, home=None)
