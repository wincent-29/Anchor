from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Meriam bertombak, dua tangan. Dua sapuan dengan badan meriamnya (bilah tetap di bawah), lalu moncong diangkat dan ditusukkan. Tangan kanan di depan, jadi bahu kanan yang maju saat menusuk.
S = P(grip=-.85, head=(-3, 0), pel=(0, -.05, 0), rf=(.8, -.45, -8, 0, 0), lf=(-.8, .5, 30, 0, 0))
POSES = refine('BroadsideCaptain', dict(
    Idle=P(calm=True, grip=-1.0, hip=(0, -8, 0), chest=(0, -10, 0), head=(-1, 0), rh=(.75, -1.2, -1.2), d=(-42, -12), edge=(-42, -102), rf=(.7, .2, -18, 0, 0), lf=(-.62, -.15, 10, 0, 0), note='Tegap berdada bidang, meriam tombak rendah di depan'),
    Attack1_Windup=P(S, hip=(0, -26, 0), chest=(0, -34, 0), rh=(.8, -.8, -1.35), d=(-120, 12), edge=(-120, -78), note='Meriam tombak tertinggal di belakang kanan'),
    Attack1_Hit=P(S, hip=(-2, 12, 0), chest=(-5, 18, 0), rh=(.5, -.85, -1.6), d=(0, -2), edge=(0, -92), note='Sapuan mendatar, kanan ke kiri'),
    Attack1_End=P(S, hip=(-2, 22, 0), chest=(-4, 28, 0), rh=(.25, -.8, -1.5), d=(82, 4), edge=(82, -86), note='Terbawa ke samping kiri'),
    Attack2_Windup=P(S, hip=(0, 24, 0), chest=(-2, 30, 0), rh=(.2, -.7, -1.5), d=(100, 12), edge=(100, -78), note='Ditarik lebih jauh di kiri'),
    Attack2_Hit=P(S, hip=(-2, 0, 0), chest=(-5, 2, 0), rh=(.75, -.8, -1.65), d=(0, 0), edge=(0, -90), note='Sapuan balik, kiri ke kanan'),
    Attack2_End=P(S, hip=(-1, -22, 0), chest=(-3, -28, 0), rh=(.75, -.95, -1.35), d=(-100, 0), edge=(-100, -90), note='Terbawa ke samping kanan'),
    Attack3_Windup=P(S, hip=(1, -4, 0), chest=(4, -4, 0), rh=(.7, -.55, -1.25), d=(0, 48), edge=(0, -42), note='Moncong diangkat tegak ke badan, siap ditusukkan'),
    Attack3_Hit=P(S, hip=(-4, 20, 0), chest=(-7, 28, 0), rh=(1.0, -.7, -1.85), d=(0, 2), edge=(0, -88), note='Tusukan lurus, bahu kanan maju'),
    Attack3_End=P(S, hip=(-3, 16, 0), chest=(-5, 24, 0), rh=(1.0, -.8, -1.65), d=(0, 0), edge=(0, -90), note='Ditahan sebentar, moncong di depan sasaran')))
POSES.update(shared(POSES['Idle'], flee=True, two_handed=True, **BODY['p4']))
