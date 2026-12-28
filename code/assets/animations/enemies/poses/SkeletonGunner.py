from kit import P
from Shared import BODY, shared
DOWN = (0, -90)   # perut senapan ke bawah
STAND = P(pel=(0, -.05, 0), rf=(.65, .32, -26, 0, 0), lf=(-.55, -.35, 6, 0, 0))   # satu kuda-kuda untuk semua aksi
OUT = (-1, -.5, .3)   # siku kiri keluar dari rusuk
AIM = P(STAND, hip=(-2, -14, 0), chest=(-4, -24, 0), head=(-6, 0), rh=(.12, -.08, -1.08), d=(0, 0), edge=DOWN, grip=.9, lup=(-60, -75), lel=(-.4, -1, 0), rel=(1, -.1, .2),
        note='Popor di bahu kanan, laras lurus ke depan')
POSES = dict(
    Idle=P(calm=True, pel=(.05, -.05, 0), hip=(0, -6, 0), chest=(-8, -4, 0), head=(-5, 0), rh=(.75, -1.5, -.98), d=(78, 14), edge=(78, -76), grip=1.1, lel=OUT,
           rf=(.6, .15, -16, 0, 0), lf=(-.55, -.18, 8, 0, 0), note='Senapan menyilang rendah di depan perut'),
    Aim=AIM,
    Shoot=P(AIM, pel=(0, -.05, .12), hip=(0, -15, 0), chest=(4, -28, 0), head=(0, 0), rh=(.16, -.04, -1.0), d=(0, 9), edge=(0, -81),
            note='Bahu terdorong ke belakang, laras terangkat'),
    Reload=P(STAND, hip=(-2, -8, 0), chest=(-8, -10, 0), head=(-14, 8), rh=(.6, -1.55, -1.15), d=(22, 62), edge=(22, -28), grip=1.75, lel=OUT, rel=(1, -.4, .5),
             note='Laras tegak miring, tangan kiri mengisi dekat ujung laras'),
    Bash_Windup=P(STAND, hip=(-2, -16, 0), chest=(-4, -20, 0), head=(-5, 0), rh=(1.08, -1.2, -.72), d=(0, 30), edge=(0, -60), grip=1.1, lel=OUT,
                  note='Senapan ditarik ke pinggul kanan, popor di belakang'),
    Bash_Hit=P(STAND, hip=(-4, 6, 0), chest=(-7, 20, 0), head=(-4, 0), rh=(.5, -.55, -1.48), d=(143, 42), edge=(0, -60), grip=.9, lel=OUT,
               note='Popor didorong ke depan'))
POSES.update(shared(POSES['Idle'], two_handed=True, **BODY['d1']))
