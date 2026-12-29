from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Kelasi: tegap, ringan, cepat. Dua tebasan miring: turun ke kiri, lalu naik balik ke kanan.
S = P(head=(-3, 0), pel=(0, -.05, 0), rf=(.65, -.45, -8, 0, 0), lf=(-.65, .5, 26, 0, 0))   # kaki kanan di depan: menerjang
POSES = refine('Pirate', dict(
    Idle=P(calm=True, pel=(-.05, -.03, 0), hip=(0, 6, 0), chest=(1, -10, 0), head=(-1, 0), rh=(1.5, -1.5, -.35), d=(-14, -32), lh=(-1.4, -1.6, -.05), rf=(.62, -.15, -14, 0, 0), lf=(-.6, .18, 16, 0, 0), note='Berdiri santai terbuka, cutlass rendah di samping'),
    Attack1_Windup=P(S, hip=(0, -14, 0), chest=(0, -30, 0), rh=(1.6, .5, -.2), d=(-160, 45), edge=(15, 45), lh=(-1.4, -1.2, -.6), note='Cutlass terangkat di atas bahu kanan'),
    Attack1_Hit=P(S, hip=(-3, 8, 0), chest=(-5, 18, 0), rh=(.75, -.6, -1.4), d=(-5, 2), edge=(70, -45), lh=(-1.6, -1.4, .2), note='Menebas miring, kanan atas ke kiri bawah'),
    Attack1_End=P(S, hip=(-2, 14, 0), chest=(-6, 34, 0), rh=(.35, -1.15, -1.25), d=(85, -28), edge=(150, -40), lh=(-1.65, -1.4, .3), note='Bilah terbawa ke pinggul kiri'),
    Attack2_Windup=P(S, hip=(-2, 14, 0), chest=(-5, 36, 0), rh=(.25, -1.0, -1.3), d=(110, -14), edge=(30, 15), lh=(-1.65, -1.4, .3), note='Bilah dibalik rendah di kiri'),
    Attack2_Hit=P(S, hip=(-2, 0, 0), chest=(-3, 0, 0), rh=(1.0, -.6, -1.4), d=(5, 0), edge=(-75, 35), lh=(-1.5, -1.45, .0), note='Tebasan balik naik, kiri bawah ke kanan'),
    Attack2_End=P(S, hip=(0, -14, 0), chest=(1, -28, 0), rh=(1.85, -.25, -.6), d=(-95, 25), edge=(-175, 35), lh=(-1.4, -1.3, -.5), note='Bilah terbawa naik ke samping kanan')))
POSES.update(shared(POSES['Idle'], flee=True, **BODY['p1']))
