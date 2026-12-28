from kit import P
from Shared import BODY, shared
S = dict(rf=(.78, .5, -28, 0, 0), lf=(-.6, -.55, 6, 0, 0))   # kuda-kuda semua serangan
POSES = dict(
    Idle=P(pel=(.04, -.03, 0), hip=(0, -10, 0), chest=(-3, -8, 0), rh=(.51, -1.25, -1), d=(57, 28), grip=1.36, rf=(.6, .25, -18, 0, 0), lf=(-.55, -.2, 8, 0, 0), rel=(.1, -1.3, -1.2), lel=(-1.6, -.9, .7), calm=True, note='Berdiri santai, tombak kapak menyilang di depan perut'),
    Attack1_Windup=P(**S, pel=(.05, -.1, .08), hip=(0, -28, 0), chest=(2, -38, 0), rh=(-.31, -.39, -1.68), d=(-141, 23), edge=(-60, 0), grip=.55, rel=(-.3, -.1, -.5), lel=(-.9, -1.1, 1.1), note='Badan berputar ke kanan, mata kapak tertinggal di belakang kanan'),
    Attack1_Hit=P(**S, pel=(0, -.15, -.05), hip=(-2, -4, 0), chest=(-6, -8, 0), rh=(.71, -.38, -.93), d=(22, -3), edge=(112, 0), grip=1.07, rel=(1, .4, .9), lel=(-.1, -1.2, .6), note='Menyapu mendatar ke kiri di depan badan'),
    Attack1_End=P(**S, pel=(0, -.2, -.05), hip=(-2, 20, 0), chest=(-4, 26, 0), rh=(.55, -.9, -.79), d=(108, -1), edge=(195, -35), grip=1.26, rel=(.9, 1, -0), lel=(-2, -.4, 1.1), note='Kapak terbawa sampai samping kiri badan'),
    Attack2_Windup=P(**S, pel=(0, -.1, .15), hip=(0, -30, 0), chest=(2, -42, 0), rh=(.87, -1.01, -.78), d=(0, 1), edge=(0, -90), grip=1.53, rel=(1.5, 2.2, 1), lel=(-.8, .5, -.1), note='Dada menyamping, batang ditarik ke belakang, ujung ke sasaran'),
    Attack2_Hit=P(**S, pel=(0, -.15, -.25), hip=(-4, -26, 0), chest=(-8, -36, 0), rh=(-.06, -.59, -1.47), d=(0, 3), edge=(0, -90), grip=1, rel=(1.1, -.3, 1.5), lel=(-.9, -.3, 1.4), note='Menusuk lurus ke depan'),
    Attack2_End=P(**S, pel=(0, -.1, -.12), hip=(-2, -27, 0), chest=(-5, -37, 0), rh=(.44, -.93, -.84), d=(0, -1), edge=(0, -90), grip=1.3, rel=(1.2, 1.1, .5), lel=(-.8, -.9, .3), note='Batang ditarik balik sedikit'),
    Attack3_Windup=P(**S, pel=(-.1, -.1, .1), hip=(2, -14, 0), chest=(6, -18, 0), head=(6, 0), rh=(-.09, .42, -1.68), d=(180, 55), edge=(0, 30), grip=.55, rel=(1, -.7, .7), lel=(-1.6, -.1, .5), slam=True, note='Tombak kapak diangkat tegak di atas kepala'),
    Attack3_Hit=P(**S, pel=(-.25, -.18, -.15), hip=(-7, -28, 0), chest=(-14, -36, 0), head=(-8, 0), rh=(.63, -.95, -1.13), d=(8, -30), edge=(8, -120), grip=1.13, rel=(2.9, -.5, 1.7), lel=(-.8, 1.5, .2), slam=True, note='Menghantam tegak lurus ke tanah'),
    Attack3_End=P(**S, pel=(-.25, -.18, -.15), hip=(-7, -28, 0), chest=(-12, -36, 0), head=(-8, 0), rh=(.63, -.95, -1.13), d=(8, -30), edge=(8, -120), grip=1.13, rel=(2.9, -.5, 1.7), lel=(-.8, 1.5, .2), slam=True, note='Kapak tertahan di tanah, badan mulai tegak'))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['d2']))
