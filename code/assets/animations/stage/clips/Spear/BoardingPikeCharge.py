# Charge Forth rev 2: tombak dikunci di pinggang, lari TEGAK (user 2026-12-23), lalu hentakan akhir. Waktu sama dengan rev 1.
# Config: laju 0,45-1,07 (16,7 stud); Loop 0,55-0,87 = satu siklus lari (bingkai 33 & 52,2 wajib sama); hentakan 0,97-1,07; lanjut 1,45.
from stance import TALL, YAW
from spear import SPAN, MARGIN, pose
TOOL, END, HOME, ANCHOR = 'BoardingPike', 111, 'BoardingPikeIdle', 40
BEATS = dict(Tahan=10, Lepas=27, Lari=33, Ulang=52, Swish=56, KENA=60, Off=65, Lanjut=87)
FROM, TO = 33, 52.2; CYC, D = TO - FROM, 16.7
RUN = dict(hand=(1.1, .95, -.6), d=(0, 3), grip=1.3)
# langkah lari: (fase, depan, atas, jari turun). 0-0,30 = menapak
GAIT = [(0, 1.0, 0, 8), (.15, -.1, 0, 0), (.3, -1.2, 0, -38), (.42, -1.4, .4, -58), (.58, -.65, .62, -46), (.74, .4, .55, -12), (.9, 1.1, .22, 12)]

def motion(k):
    from heavy import enter
    k.travel(27, 64, D, 1); at = lambda f: D * min(1, max(0, (f - 27) / 37)); (a, b), (c, d) = TALL
    enter(k); k.foot('L', 26, (a, b, 0), 8); k.foot('R', 24, (c, d, 0), YAW['R'])
    pose(k, 9, -28, -42, RUN['hand'], (4, 4), 1.35, pitch=0)
    pose(k, 24, -32, -46, (1.3, .95, -.6), (0, 3), 1.45, pitch=-2, fwd=-.12)
    for u in range(-1, 6):
        f = FROM + u / 4 * CYC
        if f < 57.5: k.body('HIPS', f, (0, -26 + (5 if u % 4 == 1 else -5 if u % 4 == 3 else 0), 0), (0, .12, -.12 + (.07 if u % 2 else -.05))); k.body('CHEST', f, (-13, -40 + (-4 if u % 4 == 1 else 4 if u % 4 == 3 else 0), 0)); k.body('HEAD', f, (0, 0, 0))
    for f in (31, 44, 55): k.weapon(f, RUN['hand'], RUN['d'], edge=(0, 0, -1)); k.grip(f, -RUN['grip'])
    pose(k, 57, -28, -44, (1.25, 1.0, -.5), (0, 4), 1.35, pitch=-8, fwd=.1, lead=0)
    pose(k, 61, -14, -44, (.5, 1.3, -.05), (0, 8), .85, pitch=-11, fwd=.55, low=-.2)
    pose(k, 65, -14, -44, (.5, 1.3, -.05), (0, 9), .85, pitch=-12, fwd=.6, low=-.2)
    pose(k, 82, -15, -44, (.52, 1.28, -.08), (0, 8), .86, pitch=-10, fwd=.52, low=-.19, lead=0)
    for s, x, off, p, q in (('L', -.5, .03, 29, 56.5), ('R', .42, .53, 28, 58)):
        for n in range(-1, 4):
            for ph, y, z, t in GAIT:
                f = 27 + (n + ph - off) * CYC
                if p <= f <= q: k.foot(s, f, (x, at(f) + y, z), -8 if s == 'R' else 4, t)
    k.foot('L', 60, (a, at(60) + 1.35, .14), 8, 10); k.foot('L', 64, (a, D + b + .8, 0), 8); k.foot('L', 84, (a, D + b + .8, 0), 8); k.foot('L', 91, (-.52, D + .8, .13), 8, -6); k.foot('L', 98, (-.48, D + .28, 0), 6)
    k.foot('R', 61, (c, D + d, .05), YAW['R'], -24); k.foot('R', 64, (c, D + d, 0), YAW['R'], -16); k.foot('R', 86, (c, D + d, 0), YAW['R'], -10); k.foot('R', 95, (.58, D - .42, .09), -28); k.foot('R', 101, (.56, D - .3, 0), -24)
    k.rest(END, shift=(0, D, 0)); k.loose(END, home=END)
