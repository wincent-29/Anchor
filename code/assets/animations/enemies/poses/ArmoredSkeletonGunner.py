from kit import P
from Shared import BODY, shared
S = dict(rf=(.65, .5, -35, 0, 0), lf=(-.5, -.45, 4, 0, 0))   # kuda-kuda bidik, isi, dan popor
POSES = dict(
    Idle=P(pel=(.04, -.03, 0), hip=(0, -10, 0), chest=(-3, -8, 0), rh=(.87, -1.29, -1.04), d=(64, 24), edge=(0, -90), grip=1.65, rf=(.6, .25, -18, 0, 0), lf=(-.55, -.2, 8, 0, 0), rel=(.2, -1.3, .8), lel=(-1.3, -.8, -.1), calm=True, note='Senapan menyilang rendah di depan perut'),
    Aim=P(**S, pel=(0, -.06, 0), hip=(-1, -14, 0), chest=(-4, -26, 0), head=(-5, 0), rh=(.2, -.1, -1.22), d=(0, 0), edge=(0, -90), grip=.72, lup=(-50, -78), rel=(1, -.1, .2), lel=(-.4, -1, 0), note='Popor di bahu kanan, laras lurus ke sasaran'),
    Shoot=P(**S, pel=(0, -.06, .14), hip=(1, -16, 0), chest=(4, -30, 0), head=(0, 0), rh=(.24, -.06, -1.1), d=(0, 9), edge=(0, -81), grip=.75, lup=(-50, -78), rel=(1, -.1, .2), lel=(-.4, -1, 0), note='Hentakan sesaat: laras naik, bahu terdorong mundur'),
    Reload=P(**S, pel=(0, -.1, 0), hip=(0, -12, 0), chest=(-5, -12, 0), head=(-14, 12), rh=(.75, -1.24, -1.03), d=(32, 38), edge=(32, -52), lh=(.2, -.75, -1.5), ld=(45, 20), rel=(1.4, -.2, .8), lel=(-1.4, .6, -.7), note='Senapan diturunkan dan miring ke atas, tangan kiri mengisi di dekat kunci'),
    Bash_Windup=P(**S, pel=(.05, -.08, .1), hip=(0, -26, 0), chest=(2, -32, 0), rh=(.95, -.9, -1.5), d=(50, 31), edge=(62, -60), grip=1.3, rel=(1.1, -1.7, 2.5), lel=(-1.2, -.5, -.3), note='Senapan ditarik ke sisi kanan, popor siap didorong'),
    Bash_Hit=P(**S, pel=(0, -.14, -.18), hip=(-4, 10, 0), chest=(-8, 18, 0), rh=(.11, -.47, -1.61), d=(140, 18), edge=(-35, -72), grip=1.14, rel=(-.1, .2, -.4), lel=(-.6, -.9, -0), note='Popor didorong ke depan setinggi dada'))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['d2']))
