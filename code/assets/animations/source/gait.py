# Siklus jalan & sprint dari SENDI (paha, lutut, telapak), bukan dari letak telapak. Kaki avatar hanya +-2 stud sedangkan badan melaju
# 16-26 stud/dtk: telapak yang dipatok ke tanah memaksa badan jongkok & kedua kaki menumpuk. Tinggi pinggul dihitung dari kaki yang menapak.
# Fase 0 = telapak kanan mendarat, 0,5 = kiri. Sudut derajat terhadap DUNIA: paha + = ke depan, lutut + = menekuk, telapak + = ujung jari naik.
import numpy as np
from scipy.interpolate import CubicSpline
import r15, rigs
from r15 import eul
N = 240
#   T siklus (dtk)  off = fase lepas landas  hop = tinggi melayang (stud)  leg = kunci (fase, paha, lutut, telapak)
#   lean = condong badan  yaw/twist = putaran pinggul & dada  roll/side = pinggul miring & bergeser ke kaki tumpu  nod = dada menyerap pendaratan
GAITS = dict(
    walk=dict(T=.6, off=.37, hop=.1, lean=-6, yaw=6, twist=11, roll=2.5, side=.05, nod=1.6, wide=2.5, leg=[
        (0, 30, 10, 10), (.08, 24, 24, 0), (.19, 5, 24, 0), (.29, -14, 14, -10), (.37, -27, 14, -36), (.48, -24, 54, -72), (.61, 4, 90, -70), (.75, 32, 72, -26), (.89, 38, 26, 6)]),
    sprint=dict(T=28 / 60, off=.31, hop=.2, lean=-20, yaw=8, twist=15, roll=2.5, side=.04, nod=2, wide=2, leg=[
        (0, 33, 20, 4), (.07, 24, 32, 0), (.16, 2, 30, -3), (.24, -20, 16, -22), (.31, -37, 12, -52), (.42, -32, 60, -92), (.55, 8, 112, -92), (.7, 56, 102, -42), (.83, 63, 64, -8), (.93, 47, 30, 4)]))
def smooth(a, s):   # rata-rata melingkar
    k = np.fft.fftfreq(len(a)) * len(a); return np.fft.ifft(np.fft.fft(a, axis=0) * np.exp(-.5 * (2 * np.pi * k * s) ** 2).reshape(-1, *[1] * (a.ndim - 1)), axis=0).real
def feet(rig, hip, thigh, knee, foot, side, wide):   # titik terendah telapak terhadap HumanoidRootPart, pinggul di letak bawaan
    x = 1 if side == 'Right' else -1; W = rig.J; go = lambda p, n, r: (p[0] @ r, p[1] + p[0] @ W[n][1] - p[0] @ r @ W[n][2])
    w = go((np.eye(3), np.zeros(3)), 'LowerTorso', hip)
    for n, r in zip(('UpperLeg', 'LowerLeg', 'Foot'), joints(hip, thigh, knee, foot, x * wide)): w = go(w, side + n, r)
    z = np.array(rig.SIZE[side + 'Foot']) / 2; return min((w[1] + w[0] @ (z * [a, -1, b]))[1] for a in (-1, 1) for b in (-1, 1))
def joints(hip, thigh, knee, foot, out, aim=0.):   # aim = arah langkah terhadap pinggul (menyamping): bidang ayun paha diputar, lutut tetap menekuk ke depan
    u = hip.T @ eul(0, aim, 0) @ eul(thigh, 0, 0) @ eul(0, -aim, 0) @ eul(0, 0, out) if aim else hip.T @ yawed(hip) @ eul(thigh, 0, out)
    k = eul(-knee, 0, 0); return u, k, (hip @ u @ k).T @ yawed(hip) @ eul(foot * np.cos(np.radians(aim)), 0, 0)
def yawed(hip): a = np.degrees(np.arctan2(-hip[0, 2], hip[2, 2])) * -1; return eul(0, a * .35, 0)   # lutut hampir lurus ke depan walau pinggul berputar
class Gait:
    def __init__(s, kind):
        g = s.g = GAITS[kind]; s.T = g['T']; k = np.array(g['leg'] + [(1, *g['leg'][0][1:])], float); p = s.p = np.arange(N) / N
        s.leg = smooth(CubicSpline(k[:, 0], k[:, 1:], bc_type='periodic')(p), .012)
        c = lambda n, lag: np.cos(2 * np.pi * n * (p - lag)); st = c(1, g['off'] / 2)   # st: 1 = bertumpu di kaki kanan
        s.hip = np.stack([g['lean'] * .35 + 0 * p, g['yaw'] * c(1, .0), g['roll'] * st], 1); s.x = g['side'] * st
        land = c(2, .13); s.wst = np.stack([g['lean'] * .65 - g['nod'] * land, -(g['yaw'] + g['twist']) * c(1, .03), -g['roll'] * 1.2 * st], 1); s.head = np.stack([-1 + .8 * c(2, .16), 2 * c(1, .08)], 1)
        def ground(rig):   # geser pinggul supaya telapak terendah tepat di tanah
            Y = np.array([[-rig.HIP_Y - feet(rig, eul(*s.hip[i]), *s.leg[(i + o) % N], side, g['wide']) for side, o in (('Right', 0), ('Left', N // 2))] for i in range(N)]); return Y[:, 0] * r15.HIP_Y / rig.HIP_Y
        s.need = {n: ground(r) for n, r in (('r15', r15), ('avatar', rigs))}; stance = .3 * s.need['r15'] + .7 * s.need['avatar']
        off = g['off']; a, b = round(off * N), N // 2; y = stance.copy(); u = (np.arange(a, b) - a) / (b - a); y[a:b] = stance[a] * (1 - u) + stance[0] * u + g['hop'] * 4 * u * (1 - u); y[b:] = y[:b]; s.y = smooth(y, .022)
    def at(s, t):
        f = (t / s.T % 1) * N; i, w = int(f) % N, f - int(f); L = lambda a, o=0: a[(i + o) % N] * (1 - w) + a[(i + o + 1) % N] * w
        return dict(right=L(s.leg), left=L(s.leg, N // 2), hip=L(s.hip), wst=L(s.wst), head=L(s.head), pel=np.array([L(s.x), L(s.y), 0.]), wide=s.g['wide'])
_done = {}
def gait_of(kind):
    if kind not in _done: _done[kind] = Gait(kind)
    return _done[kind]
if __name__ == '__main__':
    for k in GAITS:
        g = gait_of(k); n = round(g.g['off'] * N); print(k, 'pinggul', g.y.min().round(2), g.y.max().round(2), '| telapak terhadap tanah selama menapak:', {r: ((g.y - q)[:n].min().round(2), (g.y - q)[:n].max().round(2)) for r, q in g.need.items()})
