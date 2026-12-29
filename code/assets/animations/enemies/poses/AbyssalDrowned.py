from kit import P, gun
from Shared import BODY, shared
from solid import refine
# Sabit dari lengan jangkar, dua tangan. Paling luwes di antara Drowned: menuai, bukan menghantam. Bilah = sisi edge.
S = P(grip=-.8, head=(-4, 0), pel=(0, -.05, 0), rf=(.75, .45, -26, 0, 0), lf=(-.7, -.45, 8, 0, 0))
POSES = refine('AbyssalDrowned', dict(
    Idle=P(calm=True, grip=-.78, pel=(.04, -.04, 0), hip=(-3, -6, 0), chest=(-9, -4, 0), head=(-6, 0), rh=(.55, -1.1, -1.15), d=(-48, 48), edge=(-60, -40), rf=(.58, .18, -14, 0, 0), lf=(-.55, -.18, 8, 0, 0), note='Bungkuk mengendap, sabit tegak miring di depan badan'),
    Attack1_Windup=P(S, hip=(-2, -26, 0), chest=(-3, -36, 0), rh=(.6, -.8, -1.3), d=(-125, 20), edge=(-35, 0), note='Sabit ditarik lebar ke belakang kanan'),
    Attack1_Hit=P(S, hip=(-4, 12, 0), chest=(-7, 18, 0), rh=(.45, -.95, -1.45), d=(-5, -6), edge=(85, 0), note='Menuai mendatar, kanan ke kiri'),
    Attack1_End=P(S, hip=(-3, 22, 0), chest=(-6, 30, 0), rh=(.15, -.95, -1.4), d=(88, 0), edge=(178, 0), note='Sabit terbawa ke samping kiri'),
    Attack2_Windup=P(S, hip=(-1, 6, 0), chest=(-1, 14, 0), rh=(.55, -.55, -1.2), d=(5, 38), edge=(5, -52), note='Sabit ditegakkan di depan, siap menjangkau'),
    Attack2_Hit=P(S, hip=(-4, 10, 0), chest=(-9, 22, 0), rh=(.7, -.45, -1.8), d=(0, 8), edge=(0, -82), note='Menjangkau jauh, bilah mengait di belakang sasaran'),
    Attack2_End=P(S, hip=(-1, -14, 0), chest=(1, -22, 0), rh=(.75, -1.05, -1.15), d=(-14, 14), edge=(-14, -76), note='Mengait: sabit ditarik ke arah badan, badan mundur'),
    Attack3_Windup=P(S, slam=True, hip=(4, 0, 0), chest=(8, 0, 0), head=(2, 0), rh=(.15, .65, -1.25), d=(180, 62), edge=(0, 28), note='Sabit terangkat tinggi, bilah menghadap depan'),
    Attack3_Hit=P(S, slam=True, hip=(-6, 8, 0), chest=(-12, 12, 0), rh=(.45, -.75, -1.55), d=(0, 6), edge=(0, -84), note='Ujung bilah menancap lurus ke bawah'),
    Attack3_End=P(S, slam=True, hip=(-6, 8, 0), chest=(-13, 12, 0), rh=(.5, -.85, -1.4), d=(0, 4), edge=(0, -86), note='Bilah ditarik sedikit ke arah badan')))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['b3']))
