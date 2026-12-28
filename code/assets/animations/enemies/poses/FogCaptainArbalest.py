from kit import P
from Shared import BODY, shared
STAND = dict(rf=(.62, .28, -25, 0, 0), lf=(-.5, -.24, 4, 0, 0))
AIM = P(hip=(0, -14, 0), chest=(-2, -26, 0), head=(-5, 0), rh=(.22, -.14, -1.2), d=(0, 0), edge=(0, -90), grip=.62, lup=(-40, -82), rel=(1, .1, .1), lel=(-.4, -1, 0), **STAND, note='popor di bahu kanan, busur lurus ke sasaran')
POSES = dict(
    Idle=P(calm=True, hip=(0, -8, 0), chest=(0, -6, 0), head=(-2, 0), rh=(.72, -1.36, -1.22), d=(52, 12), edge=(52, -78), grip=.76, lel=(-1, 0, 0), rf=(.6, .12, -16, 0, 0), lf=(-.5, -.1, 6, 0, 0), note='busur silang dipegang rendah menyilang perut'),
    Aim=AIM,
    Shoot=P(AIM, hip=(1, -16, 0), chest=(4, -30, 0), head=(0, 0), rh=(.26, -.1, -1.1), d=(0, 8), edge=(0, -82), note='hentakan ke belakang, ujung naik'),
    Reload=P(hip=(0, -8, 0), chest=(-7, -16, 0), head=(-14, 0), rh=(.46, -1.0, -1.2), d=(22, -36), edge=(22, -126), grip=.42, rel=(1, .3, 0), lel=(-1, -.4, .1), **STAND, note='ujung turun, tangan kiri menarik tali'),
    Bash_Windup=P(hip=(0, -18, 0), chest=(0, -20, 0), rh=(.98, -1.0, -1.32), d=(28, 42), edge=(28, -48), grip=.85, lel=(-1, -.4, .1), **STAND, note='busur ditarik ke dada, popor siap didorong'),
    Bash_Hit=P(hip=(-3, 18, 0), chest=(-5, 28, 0), rh=(.45, -.6, -1.75), d=(138, 16), edge=(138, -74), grip=.85, lel=(-1, -.4, .1), **STAND, note='popor terdorong ke depan'),
)
POSES.update(shared(POSES['Idle'], two_handed=True, flat=False, **BODY['d3']))
