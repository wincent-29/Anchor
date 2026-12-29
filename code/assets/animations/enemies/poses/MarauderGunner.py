from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Blunderbuss dua tangan: tangan kiri menopang larasnya (kit.FORE).  slam=True pada Aim # Blunderbuss dua tangan: tangan kiri menopang larasnya (kit.FORE). Shoot = arah laras dikunci ketat ke sasaran.
B = lambda y, p: gun(y, p, .8)
S = P(head=(-5, 0), pel=(0, -.05, 0), rf=(.75, .45, -28, 0, 0), lf=(-.7, -.45, 6, 0, 0), grip=.55, lup=(-40, -80), rel=(1, -.3, .3), lel=(-.6, -1, .1))
POSES = refine('MarauderGunner', dict(
    Idle=P(calm=True, grip=.72, lup=(20, -85), hip=(0, -6, 0), chest=(-2, -4, 0), head=(-2, 0), rh=(.85, -1.35, -1.0), **B(48, 6), rf=(.68, .14, -16, 0, 0), lf=(-.66, -.12, 14, 0, 0), note='Senapan pendek dipegang rendah menyilang perut'),
    Aim=P(S, slam=True, hip=(-1, -16, 0), chest=(-3, -24, 0), rh=(1.0, -.75, -1.0), **B(0, -1), note='Popor di bahu, moncong lebar ke sasaran'),
    Shoot=P(S, slam=True, hip=(1, -18, 0), chest=(6, -28, 0), head=(0, 0), rh=(1.0, -.6, -.85), **B(0, 14), note='Hentakan besar, badan terdorong ke belakang'),
    Reload=P(S, hip=(0, -8, 0), chest=(-7, -10, 0), head=(-15, 0), rh=(.7, -1.2, -1.1), **B(30, 30), note='Moncong naik, tangan kiri mengisi'),
    Bash_Windup=P(S, hip=(0, -18, 0), chest=(-1, -22, 0), rh=(1.0, -.9, -.95), **B(35, 30), note='Senapan ditarik ke dada'),
    Bash_Hit=P(S, hip=(-3, 14, 0), chest=(-6, 24, 0), rh=(.7, -.6, -1.55), **B(120, 15), note='Popor didorong ke depan')))
POSES.update(shared(POSES['Idle'], flee=True, two_handed=True, **BODY['p2']))
