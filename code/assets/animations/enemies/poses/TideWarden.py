from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Pedang moncong hiu gergaji, dua tangan. Raja pasang: pukulannya lebar dan menyeret.
S = P(grip=-.8, head=(-4, 0), pel=(0, -.05, 0), rf=(.88, .45, -26, 0, 0), lf=(-.82, -.42, 10, 0, 0))
POSES = refine('TideWarden', dict(
    Idle=P(calm=True, grip=-.76, hip=(-3, -5, 0), chest=(-8, -6, 0), head=(-5, 0), rh=(.45, -1.1, -1.45), d=(-58, -14), edge=(-58, -104), rf=(.72, .2, -16, 0, 0), lf=(-.66, -.15, 10, 0, 0), note='Bungkuk berwibawa, pedang gergaji rendah di depan'),
    Attack1_Windup=P(S, hip=(0, -24, 0), chest=(0, -30, 0), rh=(.75, -.2, -1.4), d=(-140, 42), edge=(-20, 40), note='Pedang terangkat di atas bahu kanan'),
    Attack1_Hit=P(S, hip=(-3, 12, 0), chest=(-7, 18, 0), rh=(.45, -.85, -1.65), d=(-2, -2), edge=(70, -45), note='Tebasan miring, kanan atas ke kiri bawah'),
    Attack1_End=P(S, hip=(-3, 22, 0), chest=(-7, 28, 0), rh=(.3, -.85, -1.7), d=(76, -10), edge=(150, -40), note='Pedang terbawa rendah ke kiri'),
    Attack2_Windup=P(S, hip=(-2, 24, 0), chest=(-4, 30, 0), rh=(.15, -.75, -1.8), d=(105, 10), edge=(195, 0), note='Pedang ditarik lebih jauh di kiri'),
    Attack2_Hit=P(S, hip=(-3, 0, 0), chest=(-6, 2, 0), rh=(.65, -.85, -1.7), d=(0, 0), edge=(90, 0), note='Sapuan balik mendatar, kiri ke kanan'),
    Attack2_End=P(S, hip=(-2, -22, 0), chest=(-4, -28, 0), rh=(.6, -1.0, -1.45), d=(-105, 2), edge=(-15, 0), note='Pedang terbawa ke samping kanan'),
    Attack3_Windup=P(S, slam=True, hip=(5, 0, 0), chest=(10, 0, 0), head=(2, 0), rh=(.12, .75, -1.5), d=(180, 66), edge=(0, 24), note='Pedang tinggi di atas kepala'),
    Attack3_Hit=P(S, slam=True, hip=(-6, 8, 0), chest=(-10, 12, 0), rh=(.45, -.95, -1.75), d=(0, -18), edge=(0, -108), note='Menghantam tegak lurus di tengah'),
    Attack3_End=P(S, slam=True, hip=(-6, 8, 0), chest=(-12, 12, 0), rh=(.45, -1.05, -1.7), d=(0, -25), edge=(0, -115), note='Tertahan rendah, berat')))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['b4']))
