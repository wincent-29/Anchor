"""Ketiga pelempar harpun: dibawa dua tangan, dilempar satu tangan dari atas bahu. Shoot = lepasnya lemparan; Reload = tangan kosong mengambil harpun dari punggung."""
from kit import P
from Shared import BODY, shared
from solid import refine
def harpoon(e, body, lean, side):   # side = lebar kuda-kuda
    F = dict(pel=(0, -.05, 0), rf=(side + .2, .5, -30, 0, 0), lf=(-side - .1, -.5, 4, 0, 0))   # kaki kiri di depan: kuda-kuda melempar
    Q = refine(e, dict(
        Idle=P(calm=True, grip=.85, pel=(.05, -.05, 0), hip=(-3, -6, 0), chest=(-lean, -4, 0), head=(-6, 0), rh=(.95, -1.35, -.95), d=(52, 14), rf=(side + .06, .16, -14, 0, 0), lf=(-side, -.18, 10, 0, 0), note='Harpun menyilang rendah di depan perut'),
        Aim=P(**F, hip=(0, -22, 0), chest=(3, -34, 0), head=(-4, 0), rh=(1.75, .75, .15), d=(0, 4), lh=(-1.3, -.35, -1.35), ld=(0, 10), rel=(1, -.4, .5), lel=(-.6, -.8, .2), note='Harpun di atas bahu, tangan kiri menunjuk sasaran'),
        Shoot=P(**F, hip=(-4, 10, 0), chest=(-10, 20, 0), head=(-5, 0), rh=(1.15, .1, -1.35), d=(0, -8), lh=(-1.6, -1.3, .15), rel=(1, -.4, .3), note='Badan memutar ke depan, tangan lepas lurus ke sasaran'),
        Reload=P(**F, hip=(-2, -10, 0), chest=(-4, -20, 0), head=(-8, 0), rh=(1.7, .35, .35), d=(-20, 50), lh=(-1.5, -1.45, -.4), rel=(1, -.2, .2), note='Tangan kanan meraih harpun baru dari balik bahu'),
        Bash_Windup=P(**F, grip=.95, hip=(0, -24, 0), chest=(-2, -34, 0), head=(-4, 0), rh=(1.25, -1.15, -.35), d=(0, 2), note='Harpun ditarik ke pinggang, ujung ke sasaran'),
        Bash_Hit=P(**F, grip=.8, hip=(-4, -4, 0), chest=(-8, -10, 0), head=(-4, 0), rh=(.95, -.85, -1.35), d=(0, 2), note='Menusuk pendek dengan dua tangan')))
    Q.update(shared(Q['Idle'], two_handed=True, **BODY[body])); return Q
