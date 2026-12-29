# Ricochet Shot (skill Flintlock, user 2026-12-29: "bidik sebentar, lalu satu tembakan kuat"): pistol diangkat tegak, diturunkan lurus ke sasaran, ditahan, meletus dengan sentakan besar, turun santai.
# Stance sama dengan FlintlockShoot_v1 (gambar user). Tanpa isi ulang: skill tidak memakan peluru.
from pistol import pose, side
TOOL, END = 'Flintlock', 78
BEATS = dict(Angkat=9, Bidik=21, TEMBAK=34, Sentak=38, Tahan=50, Turun=64)
REST, REST_L, UP = (-1.42, .1, -1.15), (-2.1, -.7, -.4), (2.0, -.3, .1)

def motion(k):
    k.left_free(0, 1)
    for f in (0, 54): side(k, f)
    k.foot('L', 60, (-.46, -.35, .1), 38, -4); k.foot('L', 66, (-.48, .2, 0), 8); k.foot('R', 64, (.38, .84, 0), 6); k.foot('R', 70, (.46, .3, .09), -8, 3); k.foot('R', 75, (.54, -.2, 0), -20)
    pose(k, 0, 31, 20, (.95, 1.75, .15), (6, 24), REST, (2.1, -.3, -.3), REST_L, lean=(0, -2))
    pose(k, 9, 33, 23, (.98, 1.7, .95), (0, 62), REST, (2.1, -.5, -.2), REST_L, lean=(0, -4))
    pose(k, 13, 33, 24, (.98, 1.75, 1.0), (0, 60), REST, (2.1, -.5, -.2), REST_L, lean=(0, -4))
    for f in (21, 32, 34): pose(k, f, 34, 26, (.95, 2.38, .6), (0, 0), REST, UP, REST_L, lean=(0, -4))
    pose(k, 38, 32, 21, (1.16, 1.88, 1.12), (0, 62), REST, (2.2, -.4, -.1), (-2.1, -.6, -.6), lean=(2, -9), lead=1)
    pose(k, 50, 33, 23, (1.08, 2.1, .82), (0, 34), REST, (2.1, -.3, 0), REST_L, lean=(1, -6))
    pose(k, 64, 14, 8, (1.15, 1.35, -.45), (8, 0), (-1.45, .3, -1.05), (2.1, -.4, -.7), (-2.05, -.4, -.5), lean=(-1, -1), low=-.07)
    k.rest(END)
