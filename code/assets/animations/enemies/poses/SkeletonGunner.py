from kit import P
from Shared import BODY, shared
# Busur silang kayu. Pose diturunkan dari FogCaptainArbalest (sudah disetujui user).
DOWN = (0, -90)   # perut busur ke bawah
STAND = dict(rf=(.65, .32, -26, 0, 0), lf=(-.55, -.35, 6, 0, 0))   # satu kuda-kuda untuk semua aksi
AIM = P(pel=(0, -.05, 0), hip=(-2, -14, 0), chest=(-4, -24, 0), head=(-6, 0), rh=(.14, -.12, -1.1), d=(0, 0), edge=DOWN, grip=.72, lup=(-50, -80), rel=(1, -.1, .2), lel=(-.4, -1, 0), **STAND, note='popor di bahu kanan, busur lurus ke sasaran')
POSES = dict(
    Idle=P(calm=True, pel=(.05, -.05, 0), hip=(0, -6, 0), chest=(-8, -4, 0), head=(-5, 0), rh=(.70, -1.42, -1.1), d=(56, 8), edge=(56, -82), grip=.76, lel=(-1, -.3, .2),
           rf=(.6, .15, -16, 0, 0), lf=(-.55, -.18, 8, 0, 0), note='busur silang dipegang rendah menyilang perut'),
    Aim=AIM,
    Shoot=P(AIM, pel=(0, -.05, .1), hip=(0, -15, 0), chest=(3, -27, 0), head=(-1, 0), rh=(.18, -.08, -1.02), d=(0, 7), edge=(0, -83), note='hentakan pendek ke belakang, ujung naik'),
    Reload=P(pel=(0, -.05, 0), hip=(0, -8, 0), chest=(-9, -14, 0), head=(-15, 0), rh=(.34, -1.05, -1.08), d=(20, -36), edge=(20, -126), grip=.42, rel=(1, .3, 0), lel=(-1, -.4, .1), **STAND, note='ujung turun, tangan kiri menarik tali'),
    Bash_Windup=P(hip=(-2, -18, 0), chest=(-2, -20, 0), head=(-5, 0), rh=(.98, -1.05, -1.2), d=(28, 40), edge=(28, -50), grip=.8, lel=(-1, -.4, .1), **STAND, note='busur ditarik ke dada, popor siap didorong'),
    Bash_Hit=P(hip=(-4, 14, 0), chest=(-7, 26, 0), head=(-4, 0), rh=(.45, -.6, -1.65), d=(138, 18), edge=(138, -72), grip=.8, lel=(-1, -.4, .1), **STAND, note='popor terdorong ke depan'))
POSES.update(shared(POSES['Idle'], two_handed=True, flat=False, **BODY['d1']))
