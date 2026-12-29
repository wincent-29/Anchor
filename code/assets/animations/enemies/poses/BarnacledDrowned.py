from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Palu tiang tambat, dua tangan. Paling lamban: badan harus menyeret kepala palunya.
S = P(grip=-.82, head=(-4, 0), pel=(0, -.05, 0), rf=(.85, .4, -24, 0, 0), lf=(-.78, -.4, 10, 0, 0))
POSES = refine('BarnacledDrowned', dict(
    Idle=P(calm=True, grip=-.82, pel=(.05, -.04, 0), hip=(-3, -6, 0), chest=(-10, -4, 0), head=(-6, 0), rh=(.55, -1.25, -1.35), d=(-55, 18), rf=(.68, .18, -14, 0, 0), lf=(-.64, -.16, 10, 0, 0), note='Bungkuk, palu dipegang dua tangan melintang di depan perut'),
    Attack1_Windup=P(S, hip=(-2, -26, 0), chest=(-4, -34, 0), rh=(.7, -.9, -1.45), d=(-120, 16), edge=(-30, 0), note='Palu tertinggal jauh di belakang kanan'),
    Attack1_Hit=P(S, hip=(-4, 12, 0), chest=(-8, 18, 0), rh=(.5, -.95, -1.6), d=(0, -4), edge=(90, 0), note='Sapuan mendatar, kanan ke kiri'),
    Attack1_End=P(S, hip=(-3, 22, 0), chest=(-7, 28, 0), rh=(.2, -.9, -1.55), d=(85, 4), edge=(175, 0), note='Palu menyeret badan ke kiri'),
    Attack2_Windup=P(S, hip=(-2, 24, 0), chest=(-5, 30, 0), rh=(.05, -.75, -1.55), d=(105, 16), edge=(195, 0), note='Palu naik sedikit di kiri, siap diayun balik'),
    Attack2_Hit=P(S, hip=(-4, 0, 0), chest=(-8, 2, 0), rh=(.7, -.9, -1.65), d=(0, -4), edge=(90, 0), note='Sapuan balik, kiri ke kanan'),
    Attack2_End=P(S, hip=(-3, -22, 0), chest=(-6, -28, 0), rh=(.6, -1.1, -1.4), d=(-105, -4), edge=(-15, 0), note='Palu terbawa ke samping kanan'),
    Attack3_Windup=P(S, slam=True, hip=(4, 0, 0), chest=(9, 0, 0), head=(2, 0), rh=(.15, .7, -1.35), d=(180, 60), edge=(0, 30), note='Palu diangkat tinggi di atas kepala'),
    Attack3_Hit=P(S, slam=True, hip=(-7, 8, 0), chest=(-14, 12, 0), rh=(.45, -1.0, -1.65), d=(0, -28), edge=(0, -118), note='Menghantam tegak lurus ke tanah'),
    Attack3_End=P(S, slam=True, hip=(-7, 8, 0), chest=(-15, 12, 0), rh=(.45, -1.1, -1.6), d=(0, -38), edge=(0, -128), note='Kepala palu tertahan di tanah')))
POSES.update(shared(POSES['Idle'], two_handed=True, rest=.65, **BODY['b2']))
