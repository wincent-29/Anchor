from kit import P
from Shared import BODY, shared
# Busur silang baja. Pose diturunkan dari FogCaptainArbalest (sudah disetujui user); bahu kiri berpelat, jadi tangan kiri sedikit lebih jauh.
S = dict(rf=(.65, .5, -35, 0, 0), lf=(-.5, -.45, 4, 0, 0))   # kuda-kuda bidik, isi, dan popor
AIM = P(pel=(0, -.06, 0), hip=(-1, -14, 0), chest=(-4, -26, 0), head=(-5, 0), rh=(.2, -.12, -1.22), d=(0, 0), edge=(0, -90), grip=.70, lup=(-50, -80), rel=(1, -.1, .2), lel=(-.4, -1, 0), **S, note='popor di bahu kanan, busur lurus ke sasaran')
POSES = dict(
    Idle=P(calm=True, pel=(.04, -.03, 0), hip=(0, -10, 0), chest=(-3, -8, 0), head=(-3, 0), rh=(.80, -1.34, -1.2), d=(52, 12), edge=(52, -78), grip=.80, rel=(.2, -1.3, .8), lel=(-1.2, -.4, 0),
           rf=(.6, .25, -18, 0, 0), lf=(-.55, -.2, 8, 0, 0), note='busur silang dipegang rendah menyilang perut'),
    Aim=AIM,
    Shoot=P(AIM, pel=(0, -.06, .12), hip=(1, -16, 0), chest=(3, -29, 0), head=(0, 0), rh=(.24, -.08, -1.12), d=(0, 8), edge=(0, -82), note='hentakan pendek ke belakang, ujung naik'),
    Reload=P(pel=(0, -.06, 0), hip=(0, -10, 0), chest=(-7, -14, 0), head=(-14, 0), rh=(.44, -1.0, -1.22), d=(22, -36), edge=(22, -126), grip=.42, rel=(1, .3, 0), lel=(-1, -.4, .1), **S, note='ujung turun, tangan kiri menarik tali'),
    Bash_Windup=P(pel=(.05, -.06, .06), hip=(0, -20, 0), chest=(0, -22, 0), rh=(1.0, -1.0, -1.36), d=(30, 40), edge=(30, -50), grip=.85, lel=(-1.1, -.4, 0), **S, note='busur ditarik ke dada, popor siap didorong'),
    Bash_Hit=P(pel=(0, -.1, -.1), hip=(-4, 14, 0), chest=(-6, 26, 0), rh=(.42, -.58, -1.78), d=(138, 16), edge=(138, -74), grip=.85, lel=(-1, -.4, .1), **S, note='popor terdorong ke depan'))
POSES.update(shared(POSES['Idle'], two_handed=True, flat=False, **BODY['d2']))
