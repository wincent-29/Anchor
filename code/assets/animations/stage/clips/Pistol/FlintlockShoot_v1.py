# Tembakan Flintlock: mulai langsung di pose membidik yang menyamping (gambar user 2026-12-29), meletus, tersentak, isi ulang di depan dada, kembali santai.
# Config nanti: Hit 0,06; kaki terkunci s/d 0,45; CancelAt 1,1 (jeda antar tembakan). Bingkai 0 = pose membidik (sumber klip Aim).
import math
from pistol import pose, side
TOOL, END = 'Flintlock', 78
BEATS = dict(TEMBAK=4, Sentak=8, Tahan=16, Moncong=36, Tekan=42, Lepas=54, SiapLagi=66)
REST, REST_L, UP = (-1.42, .1, -1.15), (-2.1, -.7, -.4), (2.0, -.3, .1)
RAM = (-.24, 1.5, .58); ALONG = (-.77, .38, .52)   # tangan kiri di moncong & arah laras (ruang dada)

def motion(k):
    k.left_free(0, 1)
    for f in (0, 48): side(k, f)
    k.foot('L', 53, (-.46, -.35, .1), 38, -4); k.foot('L', 59, (-.48, .2, 0), 8); k.foot('R', 58, (.38, .84, 0), 6); k.foot('R', 63, (.46, .3, .09), -8, 3); k.foot('R', 69, (.54, -.2, 0), -20)
    aim = lambda f: pose(k, f, 34, 26, (.95, 2.38, .6), (0, 0), REST, UP, REST_L, lean=(0, -4))
    aim(0); aim(4)
    pose(k, 8, 33, 23, (1.12, 2.05, .95), (0, 46), REST, (2.2, -.4, -.1), REST_L, lean=(1, -7), lead=1)
    pose(k, 16, 33, 24, (1.05, 2.2, .72), (0, 22), REST, (2.1, -.3, 0), REST_L, lean=(0, -5))
    r = lambda s: tuple(a + b * s for a, b in zip(RAM, ALONG)); hold = lambda f, off, up=0: pose(k, f, 30, 14, (.35, 1.35, -.55 + up), (108, 28), off, (2.2, .1, -.8), (-2.0, .4, -.5), lean=(-3, 0), head=(-6, 4, 0))
    pose(k, 26, 31, 18, (.7, 1.8, .0), (55, 30), (-1.35, .75, -.5), (2.2, -.1, -.5), (-2.1, -.1, -.6), lean=(-2, -2), head=(-3, 2, 0))
    hold(34, r(.42)); hold(38, r(.45)); hold(42, r(.0), -.03); hold(45, r(.38)); hold(49, r(.0), -.03); hold(52, r(.3))
    pose(k, 60, 12, 6, (1.1, 1.15, -.75), (30, -5), (-1.45, .6, -.85), (2.1, -.4, -.8), (-2.0, -.2, -.6), lean=(-2, 0), low=-.07)
    k.rest(END)
