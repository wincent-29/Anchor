from kit import P
from Shared import BODY, shared
FEET = dict(rf=(.62, .28, -22, 0, 0), lf=(-.55, -.24, 6, 0, 0))   # satu kuda-kuda untuk seluruh combo
BACK = dict(lh=(-1.3, -1.55, .25), ld=(0, -10), **FEET)   # tangan kiri rapi di samping belakang saat dada maju
SIDE = dict(lh=(-1.35, -1.5, -.35), ld=(-20, -15), **FEET)   # tangan kiri turun di samping saat dada mundur
POSES = dict(
    Idle=P(calm=True, hip=(0, -6, 0), chest=(1, -4, 0), head=(-2, 0), rh=(1.4, -1.55, -.35), d=(-14, -30), lh=(-1.3, -1.65, -.12), ld=(4, -8), rf=(.6, .12, -16, 0, 0), lf=(-.5, -.1, 6, 0, 0),
           note='perwira berdiri tegap, pedang turun di samping, tangan kiri lurus rapi'),
    Attack1_Windup=P(hip=(0, -20, 0), chest=(1, -28, 0), rh=(1.55, .45, -.25), d=(-165, 45), edge=(10, 45), **SIDE, note='pedang terangkat di atas bahu kanan'),
    Attack1_Hit=P(hip=(-2, 10, 0), chest=(-4, 16, 0), rh=(.35, -.55, -1.55), d=(-5, 8), edge=(75, -40), **BACK, note='bilah memotong miring ke kiri bawah di depan'),
    Attack1_End=P(hip=(-2, 16, 0), chest=(-5, 32, 0), rh=(.05, -1.05, -1.45), d=(66, -20), edge=(140, -45), **BACK, note='bilah terbawa ke samping pinggul kiri'),
    Attack2_Windup=P(hip=(0, 18, 0), chest=(-2, 36, 0), rh=(.08, -.7, -1.7), d=(120, 4), edge=(30, 0), **BACK, note='bilah dibalik, siap menebas balik dari kiri'),
    Attack2_Hit=P(hip=(-1, -4, 0), chest=(-3, -6, 0), rh=(.95, -.55, -1.6), d=(28, 0), edge=(-62, 0), **BACK, note='tebasan mendatar lewat depan'),
    Attack2_End=P(hip=(0, -18, 0), chest=(-2, -28, 0), rh=(2.15, -.75, -.85), d=(-54, -8), edge=(-140, -15), **SIDE, note='bilah terbawa ke samping kanan'),
    Attack3_Windup=P(hip=(0, -18, 0), chest=(1, -24, 0), rh=(1.75, -.85, -.1), d=(0, 2), edge=(0, -88), **SIDE, note='pedang ditarik ke pinggang, ujung lurus ke sasaran'),
    Attack3_Hit=P(hip=(-3, 14, 0), chest=(-6, 22, 0), rh=(.95, -.48, -1.85), d=(0, 3), edge=(0, -87), **BACK, note='lengan dan bilah satu garis lurus ke depan'),
    Attack3_End=P(hip=(-2, 12, 0), chest=(-5, 18, 0), rh=(.95, -.7, -1.6), d=(0, -3), edge=(0, -93), **BACK, note='tusukan ditahan sebentar, lengan mulai melunak'),
)
POSES.update(shared(POSES['Idle'], **BODY['d3']))
