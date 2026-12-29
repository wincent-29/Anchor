"""Gerak & reaksi bersama: shared(Idle) -> 10 pose. Kaki, pinggul, dada, kepala dirancang sekali; tangan & senjata ikut Idle.
   two_handed=True bila Idle memakai grip.  flat=False bila senjata rebah tegak di Death_2 (arbalest: busurnya lebar).
   lie = pinggul turun saat rebah (Death_2), kneel = saat berlutut (Rise_1), sag = dada terkulai saat rebah. Bawaan = Skeleton_d1; pakai BODY[...] untuk model lain: shared(Idle, **BODY['d3'])"""
import kit
from kit import P, A, go, rot, solve
from solid import refine as _refine

BODY = dict(p1=dict(lie=1.45), p2=dict(lie=1.42), p3=dict(lie=1.28, kneel=.8), p4=dict(lie=1.15, kneel=.75), b1=dict(lie=1.42), b2=dict(lie=1.3), b3=dict(lie=1.25, kneel=.85), b4=dict(lie=1.15, kneel=.8), d1={}, d2=dict(lie=1.4), d3=dict(lie=1.04, kneel=.8, sag=24), d4=dict(lie=1.28, kneel=.9))


def refine(poses): return _refine(kit.WHO, poses)


def put(p, hand, at):  # genggaman (rh/lh) di titik DUNIA at
    mid = go(solve(p)[0]['UpperTorso'], (0, 4.04, 0))
    cr = rot(*p['hip']) @ rot(*p['chest'])
    return P(p, **{hand: tuple(cr.T @ (A(*at) - mid))})


def shared(idle, two_handed=False, flat=True, lie=1.55, kneel=.95, sag=6, rest=None, flee=False):
    ih, ic = idle['hip'], idle['chest']

    def pose(note, hip, chest, right=(0, 0, 0), left=(0, 0, 0), dip=0, turn=0, lift=0, away=0, low=-90, **k):
        """hip & chest: (pitch mutlak, yaw tambahan, roll); right/left: geser tangan; dip/turn: tambahan pitch/yaw senjata; low: batas turun ujungnya (tanah)."""
        yaw = hip[1] + chest[1] + turn
        d = (idle['d'][0] + yaw, max(idle['d'][1] + dip, low))
        edge = idle['edge'] and (idle['edge'][0] + yaw, idle['edge'][1])
        if two_handed:
            right = (right[0], right[1] + lift, right[2] - away)  # senjata panjang dijauhkan dari dada & paha
        add = lambda a, b: tuple(x + y for x, y in zip(a, b))
        return P(idle, **{**dict(note=note, calm=False, hip=(hip[0], ih[1] + hip[1], hip[2]), chest=(chest[0], ic[1] + chest[1], chest[2]),
                                 rh=add(idle['rh'], right), lh=add(idle['lh'], left), d=d, edge=edge), **k})

    def step(note, s, stride, back, lift, lean, sway, arm, drop):  # s=1 kaki kanan mendarat, -1 kaki kiri
        front, rear = (-stride, 0, .05, 10), (back, 0, lift, -lift * 80)
        foot = lambda x, f: (x, *f)
        swing = min(arm * .2 * s, 0) if two_handed else arm * .6 * s
        loose = {} if two_handed else dict(rel=(.15, -.4, 1), lel=(-.15, -.4, 1))
        return pose(note, (lean * .4, 6 * s, 0), (lean * .6, -sway * s, 0), pel=(0, drop, 0), head=(-3, 0),
                    right=(0, 0, swing), away=.08, left=(0, abs(arm) * .25, -arm * s), dip=3 * s,
                    rf=foot(.5, front if s > 0 else rear), lf=foot(-.5, rear if s > 0 else front), **loose)

    walk = lambda n, s: step(n, s, .38, .42, .2, -6, 11, .4, -.05)
    chase = lambda n, s: step(n, s, .84, 1.05, .65, -14, 16, .65, -.17)
    out = dict(
        Walk_A=walk('Jalan santai, kaki kanan mendarat', 1), Walk_B=walk('Jalan santai, kaki kiri mendarat', -1),
        Chase_A=chase('Mengejar, kaki kanan mendarat', 1), Chase_B=chase('Mengejar, kaki kiri mendarat', -1),
        Hit=pose('Tersentak pendek ke belakang, telapak tetap', (4, 0, 0), (11, -8, 0), pel=(0, -.03, .14), head=(8, 0),
                 left=(-.05, .3, -.5), right=(0, .1, -.1) if two_handed else (.1, .02, .25), dip=8 if two_handed else -4),
        Stagger=pose('Terhuyung setengah langkah ke belakang, masih berdiri', (4, -8, 2), (9, -10, 4), pel=(.05, -.1, .4), head=(10, 0),
                     left=(-.35, .55, -.45), right=(.1, .15, -.1) if two_handed else (.2, .05, .3), dip=14 if two_handed else 2, rf=(.6, .85, -20, 0, 0), lf=(-.55, -.15, 6, 0, 0)),
        Death_1=pose('Lutut lemas, kepala & senjata terkulai', (-6, 0, 0), (-11, 4, 3), pel=(0, -.25, .05), head=(-32, 8),
                     left=(.05, -.1, 0), right=(0, -.12, .05), dip=-4, lift=.2, away=.25, low=-34))
    fall = P(note='Runtuh rebah di tanah, senjata tergeletak di samping', pel=(0, -lie, .9), hip=(-80, 4, 0), chest=(-sag, 8, 0), head=(-62, 28),
             d=(25, 0), edge=(-65, 0) if flat else (25, -90), ld=(-30, 0), rf=(.75, 2.86, -20, 0, -150), lf=(-.65, 2.84, 25, 0, -150),
             rel=(.3, -.3, -1), lel=(-.3, -.3, -1))
    out['Death_2'] = put(put(fall, 'rh', (2.3, rest or (.2 if flat else .45), -1.75)), 'lh', (-2.3, .25, -1.35))
    out['Rise_1'] = pose('Berlutut satu kaki, bangkit dari tanah', (-14, 0, 0), (-18, 0, 0), pel=(0, -kneel, .1), head=(-15, 0), dip=12, low=-17, lift=.4, away=.35,
                         rf=(.6, -.5, -10, 0, 0), lf=(-.5, 1.0, 5, .55, -55))
    out['Rise_2'] = pose('Hampir tegak, kepala terangkat', (-6, 0, 0), (-9, 0, 0), pel=(0, -.25, .05), head=(-8, 0), dip=4, lift=.05, away=.15,
                         rf=(.58, -.25, -10, 0, 0), lf=(-.55, .4, 8, .12, -10))
    if kit.BLOCKY:   # badan balok: tangan diselaraskan lagi untuk pose reaksi
        out.update(refine({n: out[n] for n in ('Hit', 'Stagger', 'Death_1', 'Rise_1', 'Rise_2')}))
    if flee:   # Raiders tidak larut: berlutut, membanting bom asap dengan tangan kiri, lalu hilang di balik asapnya
        K = P(out['Rise_1'], note='Berlutut, tangan kiri terangkat memegang bom asap', grip=None, lup=None, ledge=None, head=(-6, 0), hip=(-6, 0, 0), chest=(-8, -12, 0), ld=(0, 60), lh=(-1.7, .55, -.5), lel=(-1, -.4, .4))
        out.update(refine(dict(Bomb=K, Death_2=P(K, note='Bom asap dibanting ke tanah di depannya', chest=(-14, 14, 0), head=(-18, 0), lh=(-1.0, -1.35, -1.25), ld=(0, -50)))))
    return out


IDLE = P(calm=True, hip=(0, -5, 0), chest=(-3, -5, 0), head=(-3, 0), rh=(1.3, -1.5, -.5), d=(8, -20), lh=(-1.2, -1.65, -.2), rf=(.58, .12, -12, 0, 0), lf=(-.55, -.1, 8, 0, 0))
POSES = {} if kit.BLOCKY else shared(IDLE)   # contoh untuk uji alat (Skeleton)
