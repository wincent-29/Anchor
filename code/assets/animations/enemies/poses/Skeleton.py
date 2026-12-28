from kit import P
from Shared import BODY, shared
ATK = P(pel=(0, -.05, 0), head=(-4, 0), rf=(.68, .28, -20, 0, 0), lf=(-.62, -.28, 8, 0, 0))   # satu kuda-kuda untuk kedua pukulan
POSES = dict(
    Idle=P(calm=True, pel=(.05, -.05, 0), hip=(0, -8, 0), chest=(-8, -4, 0), head=(-5, 0), rh=(1.32, -1.66, -.28), d=(-10, -38), lh=(-1.25, -1.68, -.2),
           rf=(.6, .15, -16, 0, 0), lf=(-.55, -.18, 8, 0, 0), note='Berdiri longgar agak bungkuk, pedang menggantung di samping'),
    Attack1_Windup=P(ATK, hip=(-2, -20, 0), chest=(-4, -35, 0), rh=(1.6, -.5, -.1), d=(-125, 15), edge=(-35, 0), lh=(-1.0, -1.3, -.85),
                     note='Badan berputar ke kanan, bilah tertinggal di belakang'),
    Attack1_Hit=P(ATK, hip=(-4, 6, 0), chest=(-6, 14, 0), rh=(.5, -.6, -1.55), d=(-5, 0), edge=(85, 0), lh=(-1.35, -1.6, -.15),
                  note='Bilah mendatar melewati depan, dari kanan ke kiri'),
    Attack1_End=P(ATK, hip=(-3, 14, 0), chest=(-5, 40, 0), rh=(-.18, -.88, -1.26), d=(115, -5), edge=(205, -20), lh=(-1.35, -1.68, .15),
                  note='Bilah terbawa ke samping kiri, melewati arah dada'),
    Attack2_Windup=P(ATK, hip=(-2, 15, 0), chest=(-4, 42, 0), rh=(-.25, -.42, -1.42), d=(122, 22), edge=(32, 0), lh=(-1.35, -1.68, .15),
                     note='Dari akhir pukulan 1: bilah dibalik dan naik sedikit di kiri'),
    Attack2_Hit=P(ATK, hip=(-4, 0, 0), chest=(-6, -2, 0), rh=(.75, -.7, -1.5), d=(5, -6), edge=(-85, -12), lh=(-1.3, -1.6, -.15),
                  note='Tebasan balik melewati depan, dari kiri ke kanan'),
    Attack2_End=P(ATK, hip=(-3, -14, 0), chest=(-5, -32, 0), rh=(1.95, -1.0, -.4), d=(-105, -18), edge=(-195, -50), lh=(-1.15, -1.5, -.5),
                  note='Bilah terbawa rendah ke samping kanan'))
POSES.update(shared(POSES['Idle'], **BODY['d1']))
