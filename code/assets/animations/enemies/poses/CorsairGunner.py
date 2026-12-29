from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Sepasang flintlock, ditembakkan bergantian: Shoot = kanan, Shoot2 = kiri.
S = P(head=(-2, 0), rf=(.65, .25, -20, 0, 0), lf=(-.62, -.3, 14, 0, 0))
def G(y, p): q = gun(y, p); return dict(ld=q['d'], ledge=q['edge'])
POSES = refine('CorsairGunner', dict(
    Idle=P(calm=True, hip=(0, 6, 0), chest=(1, -6, 0), head=(-1, 0), rh=(1.45, -1.45, -.4), **gun(-8, -40), lh=(-1.45, -1.45, -.35), **G(8, -40), rf=(.55, -.15, -12, 0, 0), lf=(-.58, .15, 20, 0, 0), note='Kedua pistol turun di samping'),
    Aim=P(S, hip=(0, 0, 0), chest=(0, 0, 0), rh=(1.15, -.15, -1.45), **gun(0, 0), lh=(-1.15, -.25, -1.4), **G(0, 0), note='Kedua laras lurus ke sasaran'),
    Shoot=P(S, hip=(1, -4, 0), chest=(2, -10, 0), rh=(1.2, .2, -1.2), **gun(0, 26), lh=(-1.15, -.25, -1.4), **G(0, 0), note='Pistol kanan terpental'),
    Shoot2=P(S, hip=(1, 4, 0), chest=(2, 10, 0), rh=(1.15, -.15, -1.45), **gun(0, 0), lh=(-1.2, .2, -1.2), **G(0, 26), note='Pistol kiri terpental'),
    Reload=P(S, hip=(0, 0, 0), chest=(-4, 0, 0), head=(-14, 0), rh=(.95, -.9, -1.15), **gun(15, 55), lh=(-.95, -.9, -1.15), **G(-15, 55), note='Kedua pistol ditegakkan di depan dada, diisi'),
    Bash_Windup=P(S, hip=(0, -14, 0), chest=(0, -30, 0), rh=(1.6, .5, -.2), d=(180, 60), edge=(0, 30), lh=(-1.35, -1.0, -.8), **G(5, -10), note='Pistol kanan terangkat di samping kepala'),
    Bash_Hit=P(S, hip=(-3, 10, 0), chest=(-5, 22, 0), rh=(.95, -.45, -1.45), d=(10, 35), edge=(10, -55), lh=(-1.65, -1.2, .1), **G(25, -25), note='Memukul dengan pistol kanan')))
POSES.update(shared(POSES['Idle'], flee=True, **BODY['p3']))
