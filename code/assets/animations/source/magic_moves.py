# Animasi 5 jurus Arcane Staff (showcase). Ketukannya dibaca dari src/magiclab/Shared/MagicConfig.luau. Jalankan: python magic_moves.py [Nama ...]
# Hasil: ../Magic<Nama>.json + .rbxmx. Tongkat dipegang tangan kanan, `blade` = arah ujung kristalnya.
import os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); CODE = f'{HERE}/../../..'
from animate import *
tmp = tempfile.mktemp('.json'); subprocess.run([sys.executable, f'{CODE}/assets/models/source/luau_config.py', f'{CODE}/src/magiclab/Shared/MagicConfig.luau', tmp], check=True)
BEATS = {n: m['Beat'] for n, m in json.load(open(tmp))['Moves'].items()}
line = lambda t: t; punch = out(3)
P = lambda **k: {**idle, **k}
idle = dict(pelvis=(0, -.06, 0), hip=(0, -6, 0), waist=(-2, -4, 0), rh=(1.6, 2.7, -.9), blade=(0, 1, -.12), lh=(-1.5, 2.35, -.25), rf=(.6, 0, .25, 0, -15), lf=(-.55, 0, -.2, 0, 5), head=(0, 0))
shake = lambda a, b, k=1: (lambda t, v: (v['rh'].__iadd__(np.array([0, np.sin(t * 95), np.cos(t * 81)]) * .035 * k * min(1, (t - a) / (b - a))), v['lh'].__iadd__(np.array([np.sin(t * 90), np.cos(t * 77), 0]) * .03 * k * min(1, (t - a) / (b - a)))) if a < t < b else None)
crouch = dict(rf=(.75, 0, .75, 0, -35), lf=(-.7, 0, -.6, 0, 8)); wide = dict(rf=(1.0, 0, .55, 0, -35), lf=(-.95, 0, -.35, 0, 22))

def burst(B):
    gather = P(pelvis=(0, -.62, .1), hip=(-16, -14, 0), waist=(-24, -10, 0), rh=(.55, 3.0, -1.15), blade=(-.45, 1, .1), lh=(-.35, 3.15, -1.25), head=(-14, 0), **crouch)
    open_ = P(pelvis=(0, -.1, -.15), hip=(8, 0, 0), waist=(16, 0, 0), rh=(2.45, 4.55, .35), blade=(.75, 1, .25), lh=(-2.45, 4.55, .35), head=(14, 0), **wide)
    cross = P(pelvis=(0, -.5, 0), hip=(-12, 0, 0), waist=(-18, 0, 0), rh=(.75, 4.3, -1.3), blade=(-.5, 1, -.2), lh=(-.75, 4.1, -1.35), head=(-10, 0), **wide)
    blast = {**open_, 'pelvis': (0, -.28, 0), 'waist': (20, 0, 0), 'rh': (2.6, 4.2, .5), 'lh': (-2.6, 4.2, .5), 'blade': (1, .8, .3)}
    e = B['End']; return [(0, idle, smooth), (.24, gather, smooth), (B['Flash'], open_, inn(1.5)), (.6, {**open_, 'waist': (19, 0, 0)}, out(2)), (B['Blast'] - .07, cross, smooth), (B['Blast'] + .03, blast, line),
                          (B['Blast'] + .4, {**blast, 'pelvis': (0, -.34, .06)}, out(2)), (e - .15, idle, smooth), (e, idle, smooth)], None, (.2, B['Blast'] + .2)
def orb(B):
    wind = P(pelvis=(.1, -.45, .4), hip=(0, -38, 0), waist=(2, -30, 0), rh=(1.9, 4.1, 1.0), blade=(.2, .9, .6), lh=(-.35, 3.9, -1.75), head=(0, 0), rf=(.75, 0, 1.15, 0, -50), lf=(-.45, 0, -.75, 0, 0))
    thrust = P(pelvis=(0, -.55, -.5), hip=(-12, 26, 0), waist=(-8, 26, 0), rh=(.65, 4.1, -2.75), blade=(0, .28, -1), lh=(-1.75, 3.1, .85), head=(2, 0), rf=(.6, .12, 1.1, -38, -20), lf=(-.5, 0, -1.35, 0, 0))
    recoil = {**thrust, 'pelvis': (0, -.45, -.12), 'hip': (2, 12, 0), 'waist': (8, 14, 0), 'rh': (.95, 4.55, -2.1), 'blade': (.1, .75, -1), 'rf': (.65, 0, 1.2, 0, -35)}
    s, e = B['Star'], B['End']; return [(0, idle, smooth), (s - .1, wind, smooth), (s, thrust, line), (B['Burst'], {**thrust, 'pelvis': (0, -.6, -.55)}, line), (B['Burst'] + .12, recoil, out(2)), (1.25, {**recoil, 'rh': (.95, 4.35, -2.2)}, smooth), (e - .1, idle, smooth), (e, idle, smooth)], shake(B['Burst'], 1.25, 1.2), (.2, .75)
def dive(B):
    load = P(pelvis=(0, -.95, .1), hip=(-30, -6, 0), waist=(-18, 0, 0), rh=(1.75, 2.3, .9), blade=(.1, .3, 1), lh=(-1.75, 2.3, .9), head=(-25, 0), rf=(.65, 0, .5, 0, -15), lf=(-.65, 0, -.3, 0, 12))
    air = P(pelvis=(0, .1, 0), hip=(10, -18, 0), waist=(14, -20, 0), rh=(1.7, 5.15, .75), blade=(.1, .7, 1), lh=(-1.7, 4.3, -1.1), head=(-18, 0), rf=(.55, .95, -.65, -10, 0), lf=(-.5, .35, .75, -50, 5))
    dash = P(pelvis=(0, 0, -.1), hip=(-64, 10, 0), waist=(-10, 14, 0), rh=(.6, 2.6, -3.1), blade=(0, -.35, -1), lh=(-1.6, 3.5, -.1), head=(-18, 0), rf=(.5, 1.9, 1.75, -52, 0), lf=(-.5, 2.3, 1.45, -48, 5))
    hit = P(pelvis=(0, -1.05, -.15), hip=(-42, 12, 0), waist=(-30, 12, 0), rh=(.55, 1.6, -2.35), blade=(0, -1, -.45), lh=(-2.0, 2.9, -.2), head=(-10, 0), rf=(.7, .12, 1.15, -42, -10), lf=(-.6, 0, -1.0, 0, 5))
    blast = {**hit, 'pelvis': (0, -1.15, 0), 'waist': (-34, 12, 0), 'lh': (-1.0, 3.6, -1.2), 'rh': (.5, 1.5, -2.35)}
    e = B['End']; return [(0, idle, smooth), (.14, load, smooth), (.34, air, out(2)), (B['Star'], {**air, 'pelvis': (0, .05, .1), 'waist': (18, -26, 0)}, smooth), (B['Dash'] + .05, dash, line), (B['Hit'] - .04, dash, line), (B['Hit'], hit, line), (B['Blast'], {**hit, 'pelvis': (0, -1.12, -.1)}, out(2)),
                          (B['Blast'] + .08, blast, line), (B['Clear'], {**blast, 'lh': (-1.05, 3.4, -1.15)}, smooth), (e - .1, idle, smooth), (e, idle, smooth)], shake(B['Hit'], B['Blast'], 1.4), (.1, 1.5)
def pillar(B):
    low = P(pelvis=(0, -.7, .05), hip=(-20, -16, 0), waist=(-22, -12, 0), rh=(1.35, 2.15, -1.4), blade=(-.1, -.25, -1), lh=(-1.1, 2.0, -1.5), head=(-6, 0), **wide)
    up = P(pelvis=(0, -.12, -.2), hip=(6, 4, 0), waist=(14, 4, 0), rh=(1.35, 5.25, -.1), blade=(0, 1, -.15), lh=(-1.6, 4.95, -.35), head=(16, 0), **wide)
    hold = {**up, 'pelvis': (0, -.3, 0), 'waist': (18, 4, 0), 'rh': (1.4, 5.0, .15), 'lh': (-1.7, 4.8, -.05)}; cut = P(pelvis=(0, -.5, -.2), hip=(-14, 20, 0), waist=(-14, 22, 0), rh=(.2, 2.6, -2.3), blade=(-.8, .1, -.8), lh=(-1.9, 3.0, .5), head=(4, 0), **wide)
    f, e = B['Fade'], B['End']; return [(0, idle, smooth), (B['Mark'] - .1, low, smooth), (B['Mark'], low, smooth), (B['Erupt'] + .05, up, line), (1.2, hold, smooth), (f - .08, {**hold, 'waist': (21, 4, 0)}, smooth), (f + .08, cut, line), (f + .3, {**cut, 'pelvis': (0, -.55, -.2)}, out(2)), (e - .08, idle, smooth), (e, idle, smooth)], shake(.7, f, 1.2), (.25, .8)
def sphere(B):
    low = P(pelvis=(0, -.6, .1), hip=(-18, -10, 0), waist=(-20, -8, 0), rh=(1.2, 2.3, -1.3), blade=(0, .2, -1), lh=(-1.1, 2.2, -1.35), head=(-6, 0), **crouch)
    up = P(pelvis=(0, -.08, 0), hip=(4, 0, 0), waist=(12, 0, 0), rh=(1.25, 5.4, .05), blade=(0, 1, 0), lh=(-1.45, 5.2, -.05), head=(22, 0), **wide)
    strain = {**up, 'pelvis': (0, -.5, .1), 'waist': (20, 0, 0), 'rh': (1.4, 4.85, .35), 'lh': (-1.6, 4.7, .3)}
    pull = P(pelvis=(.05, -.5, .45), hip=(4, -30, 0), waist=(4, -28, 0), rh=(1.7, 4.9, .85), blade=(.1, 1, .6), lh=(-.4, 4.4, -1.6), head=(6, 0), rf=(.8, 0, 1.15, 0, -50), lf=(-.5, 0, -.75, 0, 0))
    throw = P(pelvis=(0, -.65, -.55), hip=(-20, 26, 0), waist=(-16, 26, 0), rh=(.6, 3.3, -2.75), blade=(0, -.12, -1), lh=(-1.8, 3.0, .9), head=(4, 0), rf=(.6, .12, 1.1, -38, -20), lf=(-.5, 0, -1.35, 0, 0))
    press = P(pelvis=(0, -.72, -.1), hip=(-10, 4, 0), waist=(-6, 2, 0), rh=(.65, 4.05, -2.5), blade=(0, .35, -1), lh=(-.55, 4.0, -2.45), head=(2, 0), rf=(.75, 0, 1.15, 0, -35), lf=(-.6, 0, -.95, 0, 0))
    blown = P(pelvis=(0, -.75, .35), hip=(-8, -20, 0), waist=(-12, -14, 0), rh=(.8, 4.6, -1.3), blade=(-1, .5, -.1), lh=(-.45, 4.75, -1.35), head=(-14, 12), rf=(.85, 0, 1.25, 0, -50), lf=(-.6, 0, -.65, 0, 0))
    d, e = B['Detonate'], B['End']; return [(0, idle, smooth), (.28, low, smooth), (.55, up, out(2)), (B['Strike'] - .1, strain, inn(1.4)), (B['Strike'], {**up, 'waist': (22, 0, 0)}, line), (B['Return'], {**up, 'waist': (18, 0, 0)}, smooth), (B['Land'] - .2, pull, smooth), (B['Land'], throw, inn(1.5)),
                              (B['Land'] + .4, press, smooth), (d - .05, {**press, 'pelvis': (0, -.8, .1), 'waist': (2, 2, 0)}, smooth), (d + .08, blown, line), (d + 1.1, {**blown, 'pelvis': (0, -.8, .3)}, smooth), (e - .2, idle, smooth), (e, idle, smooth)], (lambda t, v: (shake(.8, B['Strike'], 2)(t, v), shake(B['Land'] + .4, d, 2.2)(t, v))), (4.4, 4.9)

def sheet(name):  # lembar siluet 12 bingkai dari samping-depan
    from PIL import Image, ImageDraw
    d = json.load(open(f'{HERE}/../Magic{name}.json')); F = d['frames']; S = 250; W = Image.new('RGB', (6 * S, 2 * S), (38, 40, 52)); c, s = np.cos(.75), np.sin(.75); cam = np.array([[c, 0, s], [-s * .25, 1, c * .25], [-s, -.25, c]])
    for k in range(12):
        f = F[round(k / 11.5 * (len(F) - 1))]; D = ImageDraw.Draw(W); o = np.array([k % 6 * S + S / 2, k // 6 * S + S - 40]); faces = []
        for n, m in f['W'].items():
            M = np.array(m); h = np.array(d['size'][n]) / 2
            for ax in range(3):
                for sg in (-1, 1):
                    a, b = [x for x in range(3) if x != ax]; V = []
                    for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = np.zeros(3); v[ax] = sg; v[a] = p; v[b] = q; V.append(cam @ (M[:, :3] @ (v * h) + M[:, 3]))
                    V = np.array(V); nn = cam @ (M[:, ax] * sg); faces.append((V[:, 2].mean(), V, nn, n))
        H = np.array(f['W']['RightHand']); g = H[:, :3] @ np.array([0, -.158, 0]) + H[:, 3]; t0, t1 = [cam @ (g - H[:, 2] * L) for L in (-2.2, 3.2)]; D.line([tuple(o + np.array([v[0], -v[1]]) * 27) for v in (t0, t1)], fill=(230, 180, 70), width=4); e = o + np.array([t1[0], -t1[1]]) * 27; D.ellipse((*(e - 7), *(e + 7)), fill=(255, 60, 110))
        for _, V, nn, n in sorted(faces, key=lambda x: x[0]):
            if nn[2] > 0: L = .45 + .5 * max(0, nn @ np.array([-.4, .7, .6])); base = np.array((120, 160, 235) if 'Right' in n else (205, 210, 225)); D.polygon([tuple(o + np.array([v[0], -v[1]]) * 27) for v in V], fill=tuple(int(x * L) for x in base))
        D.text((k % 6 * S + 5, k // 6 * S + 5), f"{name} {f['t']:.2f}", fill='yellow')
    return W
if __name__ == '__main__':
    ALL = dict(Burst=burst, Orb=orb, Dive=dive, Pillar=pillar, Sphere=sphere); pages = []
    for n in sys.argv[1:] or ALL:
        K, g, fast = ALL[n](BEATS[n]); build(f'Magic{n}', BEATS[n], BEATS[n]['End'], K, g, fast=fast, heal=True); subprocess.run([sys.executable, f'{HERE}/to_rbxmx.py', f'{HERE}/../Magic{n}.json', f'{HERE}/../Magic{n}.rbxmx'], check=True); pages.append(sheet(n))
    from PIL import Image
    W = Image.new('RGB', (1500, 500 * len(pages))); [W.paste(p, (0, 500 * i)) for i, p in enumerate(pages)]; W.save(f'{HERE}/../previews/MagicMoves_sheet.png')
