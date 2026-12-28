from kit import P
from Shared import BODY, shared
# grip = tangan kiri di belakang tangan kanan (bawaan model). Pedang bermata dua: mata yang sama memimpin sapuan & sapuan balik, jadi tidak diputar di genggaman
Idle = P(calm=True, note='Berdiri tenang dan berwibawa, claymore rendah di depan', grip=-.95, hip=(0, -5, 0), chest=(-2, -7, 0), head=(-3, 0),
         rh=(.37, -1.13, -1.52), d=(-47, -35), edge=(-95, -146), rel=(.55, -.82, -.13), lel=(-.48, -.56, -.84), rf=(.68, .2, -18, 0, 0), lf=(-.62, -.15, 10, 0, 0))
S = P(grip=-.95, rf=(.78, .5, -28, 0, 0), lf=(-.72, -.45, 8, 0, 0))   # satu kuda-kuda untuk seluruh combo
POSES = dict(
    Idle=Idle,
    Attack1_Windup=P(S, note='Badan berputar ke kanan, pedang jauh di belakang kanan: sapuan akan datang', hip=(0, -25, 0), chest=(0, -30, 0),
                     rh=(.57, -.97, -1.73), d=(-125, 18), edge=(-36, -24), rel=(.64, -.5, .84), lel=(-.52, -.1, -.25)),
    Attack1_Hit=P(S, note='Sapuan mendatar, bilah lurus ke sasaran', hip=(-2, 18, 0), chest=(-4, 22, 0),
                  rh=(.34, -.92, -1.69), d=(-1, -3), edge=(90, -3), rel=(.23, -.57, .93), lel=(-1.03, -.28, -.52)),
    Attack1_End=P(S, note='Bilah terbawa ke samping kiri', hip=(-2, 25, 0), chest=(-3, 30, 0),
                  rh=(-.03, -.61, -1.63), d=(94, 18), edge=(211, -40), rel=(.86, -.65, -.07), lel=(.46, -.91, .4)),
    Attack2_Windup=P(S, note='Pedang ditarik lebih jauh dan naik di kiri: sapuan balik akan datang', hip=(0, 28, 0), chest=(0, 32, 0),
                     rh=(-.16, -.53, -1.48), d=(111, 28), edge=(202, -44), rel=(.74, -.35, -.74), lel=(1.79, .54, .81)),
    Attack2_Hit=P(S, note='Sapuan balik, bilah lurus ke sasaran', hip=(-2, -2, 0), chest=(-4, 10, 0),
                  rh=(.77, -.78, -1.96), d=(-10, -2), edge=(98, -25), rel=(.32, -1.77, .76), lel=(-.75, -.49, 1.13)),
    Attack2_End=P(S, note='Bilah terbawa ke samping kanan', hip=(-2, -24, 0), chest=(-3, -28, 0),
                  rh=(.38, -1.26, -1.4), d=(-112, -5), edge=(-21, -23), rel=(.62, -.52, .79), lel=(-1.03, .78, .34)),
    Attack3_Windup=P(S, note='Pedang tinggi di atas kepala: hantaman akan datang', slam=True, hip=(6, 0, 0), chest=(13, 0, 0), head=(2, 0),
                     rh=(.04, .78, -1.84), d=(180, 66), edge=(0, 45), rel=(.38, -.47, .79), lel=(-.5, -.48, .96)),
    Attack3_Hit=P(S, note='Menghantam tegak lurus di tengah', slam=True, hip=(-5, 10, 0), chest=(-7, 16, 0),
                  rh=(.86, -.93, -1.87), d=(0, -10), edge=(0, -105), rel=(.06, -.52, .85), lel=(-.4, -.68, -.01)),
    Attack3_End=P(S, note='Pedang tertahan rendah di depan, berat', slam=True, hip=(-6, 10, 0), chest=(-9, 16, 0),
                  rh=(.9, -1.02, -1.84), d=(0, -18), edge=(0, -118), rel=(.42, -.24, .93), lel=(-.49, -.31, .86)))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['d4']))
