# Kaki terkunci selama menyerang (vault Combat_Feel_Rules 2.10): satu kuda-kuda lebar, kiri depan & kanan belakang, letaknya tetap terhadap badan.
# Dipakai rancangan di clips/: enter() di awal combo, step() saat Motion, leave() sesudah pukulan selesai.
FRONT, BACK = (-.56, 1.15), (.62, -.85)   # (kanan, depan) terhadap badan
YAW = dict(L=8, R=-36)
TALL = ((-.55, .62), (.6, -.6))   # kuda-kuda tegak untuk klip berlimb lepas (2026-12-24): pinggul hampir tidak turun
def tall_enter(k, at=9):
    (a, b), (c, d) = TALL; k.foot('R', 1, (.56, -.3, 0), -26); k.foot('R', 4, (.58, -.46, .08), -30, -6); k.foot('R', 7, (c, d, 0), YAW['R'])
    k.foot('L', 3, (-.48, .28, .0), 4); k.foot('L', at - 3, (-.52, .48, .12), 7, 6); k.foot('L', at, (a, b, 0), YAW['L'])
def tall_step(k, a, b, D, lift=.2):
    x, y = TALL[0]; k.foot('L', a - 1, (x, y, 0), YAW['L']); k.foot('L', round(a + (b - a) * .4), (x, y + D * .72, lift), YAW['L'], 8); k.foot('L', round(a + (b - a) * .72), (x, D + y, 0), YAW['L'])
    x, y = TALL[1]; k.foot('R', a, (x, y, 0), YAW['R']); up = .12 if D > 2.5 else .04; k.foot('R', round(a + (b - a) * .4), (x, y + D * .5, up), YAW['R'], -24); k.foot('R', round(a + (b - a) * .7), (x, y + D * .84, up), YAW['R'], -20); k.foot('R', b + 2, (x, D + y, 0), YAW['R'], -8)
def tall_leave(k, f, D, at):
    (a, b), (c, d) = TALL; k.foot('L', f, (a, D + b, 0), YAW['L']); k.foot('L', f + 6, (-.52, D + .46, .1), 7, -6); k.foot('L', f + 12, (-.48, D + .28, 0), 6)
    k.foot('R', f + 3, (c, D + d, 0), YAW['R'], -8); k.foot('R', f + 9, (.58, D - .46, .1), -30, -8); k.foot('R', min(f + 15, at), (.56, D - .3, 0), -26)
def enter(k, at=9):   # dari berdiri santai ke kuda-kuda; kaki belakang duluan
    k.foot('R', 1, (.56, -.3, 0), -26); k.foot('R', 4, (.6, -.62, .12), -32, -8); k.foot('R', 7, (*BACK, 0), YAW['R'])
    k.foot('L', 3, (-.48, .3, .02), 4); k.foot('L', at - 3, (-.52, .8, .2), 7, 6); k.foot('L', at, (*FRONT, 0), YAW['L'])
def step(k, a, b, D, lift=.2):   # badan melaju D stud pada bingkai a..b: kaki depan melangkah duluan, kaki belakang terseret di ujung jari
    x, y = FRONT; k.foot('L', a - 1, (x, y, 0), YAW['L']); k.foot('L', round(a + (b - a) * .4), (x, y + D * .72, lift), YAW['L'], 8); k.foot('L', round(a + (b - a) * .72), (x, D + y, 0), YAW['L'])
    x, y = BACK; k.foot('R', a, (x, y, 0), YAW['R']); up = .12 if D > 2.5 else 0; k.foot('R', round(a + (b - a) * .35), (x, y + D * .44, up), YAW['R'], -30); k.foot('R', round(a + (b - a) * .62), (x, y + D * .76, up), YAW['R'], -26); k.foot('R', b + 2, (x, D + y, 0), YAW['R'], -14)
def leave(k, f, D, at):   # dari kuda-kuda kembali ke pose diam
    k.foot('L', f, (FRONT[0], D + FRONT[1], 0), YAW['L']); k.foot('L', f + 6, (-.52, D + .75, .14), 7, -8); k.foot('L', f + 12, (-.48, D + .28, 0), 6)
    k.foot('R', f + 3, (BACK[0], D + BACK[1], 0), YAW['R'], -14); k.foot('R', f + 9, (.6, D - .6, .12), -30, -10); k.foot('R', min(f + 15, at), (.56, D - .3, 0), -26)
