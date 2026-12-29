from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Sepasang kapak serbu: kanan, kiri, lalu keduanya dari atas.
S = P(head=(-4, 0), pel=(0, -.05, 0), rf=(.72, .3, -18, 0, 0), lf=(-.72, -.3, 18, 0, 0))
L = lambda y, p, e: dict(ld=(y, p), ledge=e)
POSES = refine('Marauder', dict(
    Idle=P(calm=True, hip=(0, -4, 0), chest=(-2, 2, 0), head=(-2, 0), rh=(1.6, -1.45, -.35), d=(-12, -24), edge=(-12, -114), lh=(-1.6, -1.45, -.35), **L(12, -24, (12, -114)), rf=(.68, .1, -16, 0, 0), lf=(-.68, -.1, 16, 0, 0), note='Berdiri lebar, kapak menggantung di kedua sisi'),
    Attack1_Windup=P(S, hip=(0, -18, 0), chest=(-1, -32, 0), rh=(1.6, .4, -.25), d=(-160, 45), edge=(15, 45), lh=(-1.45, -1.15, -.75), **L(20, 5, (20, -85)), note='Kapak kanan terangkat di atas bahu'),
    Attack1_Hit=P(S, hip=(-3, 8, 0), chest=(-6, 18, 0), rh=(.8, -.65, -1.4), d=(-5, 4), edge=(70, -45), lh=(-1.7, -1.2, .05), **L(25, -10, (25, -100)), note='Kapak kanan membelah miring ke kiri'),
    Attack1_End=P(S, hip=(-3, 14, 0), chest=(-6, 30, 0), rh=(.45, -1.15, -1.3), d=(65, -20), edge=(140, -45), lh=(-1.7, -1.0, .1), **L(60, 10, (60, -80)), note='Kapak kanan rendah di kiri, kapak kiri siap'),
    Attack2_Windup=P(S, hip=(0, 18, 0), chest=(-1, 32, 0), rh=(1.45, -1.15, -.75), d=(-20, 5), edge=(-20, -85), lh=(-1.6, .4, -.25), **L(160, 45, (-15, 45)), note='Kapak kiri terangkat di atas bahu'),
    Attack2_Hit=P(S, hip=(-3, -8, 0), chest=(-6, -18, 0), rh=(1.7, -1.2, .05), d=(-25, -10), edge=(-25, -100), lh=(-.8, -.65, -1.4), **L(5, 4, (-70, -45)), note='Kapak kiri membelah miring ke kanan'),
    Attack2_End=P(S, hip=(-3, -14, 0), chest=(-6, -30, 0), rh=(1.7, -1.0, .1), d=(-60, 10), edge=(-60, -80), lh=(-.45, -1.15, -1.3), **L(-65, -20, (-140, -45)), note='Kapak kiri rendah di kanan'),
    Attack3_Windup=P(S, slam=True, hip=(4, 0, 0), chest=(8, 0, 0), head=(2, 0), rh=(1.3, .75, -.5), d=(180, 60), edge=(0, 30), lh=(-1.3, .75, -.5), **L(180, 60, (0, 30)), note='Kedua kapak tinggi di atas kepala'),
    Attack3_Hit=P(S, slam=True, hip=(-6, 0, 0), chest=(-12, 0, 0), rh=(.95, -.9, -1.35), d=(0, -12), edge=(0, -102), lh=(-.95, -.9, -1.35), **L(0, -12, (0, -102)), note='Kedua kapak menghantam lurus ke bawah'),
    Attack3_End=P(S, slam=True, hip=(-6, 0, 0), chest=(-13, 0, 0), rh=(.95, -1.05, -1.25), d=(0, -22), edge=(0, -112), lh=(-.95, -1.05, -1.25), **L(0, -22, (0, -112)), note='Kapak tertahan rendah di depan')))
POSES.update(shared(POSES['Idle'], flee=True, **BODY['p2']))
