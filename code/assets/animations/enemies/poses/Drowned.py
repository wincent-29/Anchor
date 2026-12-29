from kit import P
from Shared import BODY, shared
from solid import refine
# Drowned: bungkuk & berat. Jangkar sekoci diayun seperti beban yang menyeret badannya; mata jangkar simetris.
ATK = P(pel=(0, -.05, 0), head=(-4, 0), rf=(.75, .3, -20, 0, 0), lf=(-.7, -.3, 10, 0, 0))
POSES = refine('Drowned', dict(
    Idle=P(calm=True, pel=(.05, -.05, 0), hip=(-3, -6, 0), chest=(-9, -4, 0), head=(-6, 0), rh=(1.55, -1.5, -.35), d=(-8, -30), edge=(-8, -120), lh=(-1.5, -1.6, -.3),
           rf=(.62, .15, -12, 0, 0), lf=(-.6, -.18, 10, 0, 0), note='Bungkuk, jangkar menggantung berat di samping'),
    Attack1_Windup=P(ATK, hip=(-2, -22, 0), chest=(-6, -34, 0), rh=(1.75, -.75, -.1), d=(-130, 8), edge=(-40, 0), lh=(-1.4, -1.35, -.7), note='Jangkar terseret jauh ke belakang kanan'),
    Attack1_Hit=P(ATK, hip=(-4, 8, 0), chest=(-8, 16, 0), rh=(.7, -.75, -1.35), d=(-5, -4), edge=(85, 0), lh=(-1.6, -1.45, .1), note='Ayunan mendatar, kanan ke kiri'),
    Attack1_End=P(ATK, hip=(-4, 16, 0), chest=(-8, 36, 0), rh=(.35, -1.0, -1.25), d=(85, -14), edge=(175, 0), lh=(-1.65, -1.45, .25), note='Berat jangkar membawa badan ke kiri'),
    Attack2_Windup=P(ATK, slam=True, hip=(2, -10, 0), chest=(4, -14, 0), head=(0, 0), rh=(1.3, .75, -.55), d=(180, 55), edge=(0, 35), lh=(-1.4, -1.1, -.8), note='Jangkar diangkat di atas kepala'),
    Attack2_Hit=P(ATK, slam=True, hip=(-7, 6, 0), chest=(-14, 10, 0), rh=(.95, -1.0, -1.25), d=(0, -24), edge=(0, -114), lh=(-1.6, -1.4, .1), note='Menghantam tegak lurus ke tanah'),
    Attack2_End=P(ATK, slam=True, hip=(-7, 6, 0), chest=(-15, 10, 0), rh=(.95, -1.1, -1.2), d=(0, -30), edge=(0, -120), lh=(-1.6, -1.4, .1), note='Tertahan di tanah, badan menyusul berat')))
POSES.update(shared(POSES['Idle'], rest=.6, **BODY['b1']))
