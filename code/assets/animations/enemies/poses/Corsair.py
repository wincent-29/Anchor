from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Pendekar: badan menyamping, rapier di depan, belati di belakang. Tusuk, sabet belati, sabet rapier.
S = P(head=(-3, 0), pel=(0, -.05, 0), rf=(.55, -.6, -4, 0, 0), lf=(-.6, .6, 40, 0, 0))
L = lambda y, p, e: dict(ld=(y, p), ledge=e)
POSES = refine('Corsair', dict(
    Idle=P(calm=True, hip=(0, 12, 0), chest=(1, 6, 0), head=(-1, 0), rh=(1.5, -1.4, -.5), d=(-10, -28), lh=(-1.45, -1.45, -.3), **L(12, -12, (12, -102)), rf=(.55, -.25, -8, 0, 0), lf=(-.58, .25, 28, 0, 0), note='Anggun menyamping, rapier turun, belati di sisi'),
    Attack1_Windup=P(S, hip=(0, -4, 0), chest=(1, -14, 0), rh=(1.65, -.75, -.1), d=(0, 3), edge=(0, -87), lh=(-1.45, -1.1, -.65), **L(10, 25, (10, -65)), note='Rapier ditarik ke pinggang, ujung ke sasaran'),
    Attack1_Hit=P(S, hip=(-3, 22, 0), chest=(-4, 34, 0), rh=(1.3, -.3, -1.35), d=(0, 2), edge=(0, -88), lh=(-1.7, -1.15, .3), **L(70, -5, (70, -95)), note='Tusukan lurus, badan menyamping penuh'),
    Attack1_End=P(S, hip=(-2, 20, 0), chest=(-3, 30, 0), rh=(1.3, -.5, -1.15), d=(0, 0), edge=(0, -90), lh=(-1.7, -1.15, .3), **L(70, -5, (70, -95)), note='Tusukan ditahan sebentar'),
    Attack2_Windup=P(S, hip=(0, 20, 0), chest=(0, 36, 0), rh=(1.5, -1.2, -.6), d=(-5, -15), edge=(-5, -105), lh=(-1.75, -.4, -.15), **L(110, 15, (20, 0)), note='Belati ditarik ke samping kiri'),
    Attack2_Hit=P(S, hip=(-2, 0, 0), chest=(-4, -8, 0), rh=(1.7, -1.2, .05), d=(-20, -20), edge=(-20, -110), lh=(-.8, -.6, -1.4), **L(0, 0, (-90, 0)), note='Belati menyabet mendatar, kiri ke kanan'),
    Attack2_End=P(S, hip=(-2, -10, 0), chest=(-4, -28, 0), rh=(1.75, -1.0, .1), d=(-60, -8), edge=(-60, -98), lh=(-.45, -.85, -1.35), **L(-70, -5, (-160, 0)), note='Belati lewat ke kanan, rapier siap di belakang'),
    Attack3_Windup=P(S, hip=(0, -12, 0), chest=(0, -32, 0), rh=(1.75, -.35, -.05), d=(-125, 18), edge=(-35, 0), lh=(-1.35, -1.1, -.8), **L(10, 20, (10, -70)), note='Rapier ditarik lebar ke kanan'),
    Attack3_Hit=P(S, hip=(-3, 10, 0), chest=(-4, 18, 0), rh=(.8, -.55, -1.45), d=(-5, 0), edge=(85, 0), lh=(-1.7, -1.15, .1), **L(40, -10, (40, -100)), note='Sabetan panjang mendatar, kanan ke kiri'),
    Attack3_End=P(S, hip=(-2, 16, 0), chest=(-4, 36, 0), rh=(.4, -.85, -1.35), d=(88, -8), edge=(178, 0), lh=(-1.7, -1.15, .3), **L(75, -10, (75, -100)), note='Rapier terbawa ke samping kiri')))
POSES.update(shared(POSES['Idle'], flee=True, **BODY['p3']))
