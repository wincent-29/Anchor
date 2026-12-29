from kit import P, gun
from Shared import BODY, shared
from solid import refine
S = P(head=(-2, 0), rf=(.55, -.45, -6, 0, 0), lf=(-.62, .5, 34, 0, 0))   # menyamping, kaki kanan di depan
POSES = refine('PirateGunner', dict(
    Idle=P(calm=True, pel=(-.05, -.03, 0), hip=(0, 6, 0), chest=(1, -10, 0), head=(-1, 0), rh=(1.45, -1.5, -.4), **gun(-6, -42), lh=(-1.4, -1.6, -.05), rf=(.62, -.15, -14, 0, 0), lf=(-.6, .18, 16, 0, 0), note='Santai, pistol menghadap ke bawah di samping'),
    Aim=P(S, hip=(0, 14, 0), chest=(0, 26, 0), rh=(1.25, -.15, -1.4), **gun(0, 0), lh=(-1.55, -1.45, .2), note='Lengan lurus, laras ke sasaran, badan menyamping'),
    Shoot=P(S, hip=(1, 12, 0), chest=(4, 20, 0), head=(1, 0), rh=(1.3, .2, -1.2), **gun(0, 26), lh=(-1.55, -1.4, .1), note='Laras terpental ke atas'),
    Reload=P(S, hip=(0, 4, 0), chest=(-5, 2, 0), head=(-16, 0), rh=(.75, -1.0, -1.15), **gun(35, 45), lh=(-.55, -.85, -1.35), ld=(-30, 20), note='Pistol di depan perut, tangan kiri mengisi moncong'),
    Bash_Windup=P(S, hip=(0, -10, 0), chest=(0, -26, 0), rh=(1.6, .5, -.2), d=(180, 60), edge=(0, 30), lh=(-1.4, -1.2, -.6), note='Pistol terangkat di samping kepala'),
    Bash_Hit=P(S, hip=(-3, 12, 0), chest=(-6, 24, 0), rh=(.95, -.45, -1.45), d=(10, 35), edge=(10, -55), lh=(-1.65, -1.4, .2), note='Memukul dengan pistol, kanan atas ke depan')))
POSES.update(shared(POSES['Idle'], flee=True, **BODY['p1']))
