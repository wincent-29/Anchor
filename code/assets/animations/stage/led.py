# Lengan untuk klip berlimb lepas: ARAH kapak & putaran badan milik rancangan (tidak diubah), yang dicari = letak genggaman, jarak kedua tangan, putaran siku, dan geseran bahu.
# Dicari menyeluruh (banyak contoh sekaligus, numpy saja), bukan digeser sedikit dari satu tebakan, jadi pose tangan menyilang di samping badan tidak buntu.
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector as V
from rig import S, J
half = lambda n: np.array((S[n][0], S[n][2], S[n][1])) / 2   # sumbu Blender: kanan, depan, atas
_u = (-1, 0, 1); PTS = np.array([(a, b, c) for a in _u for b in _u for c in _u if (a, b, c) != (0, 0, 0)], float)
A3 = lambda m: np.array(m)[:3, :3]; T3 = lambda m: np.array(m)[:3, 3]
A1, B1, OFF = .774, .807, .501   # siku & pergelangan di bidang engsel; bahu .501 di sampingnya (r15.py)
def inside(P, C, R, h): q = np.abs(np.einsum('nki,nij->nkj', P - C[:, None], R)); return np.clip((h - q).min(2).max(1), 0, None)   # tembus terdalam (N,)
def box(C, R, h): return C[:, None] + np.einsum('nij,kj->nki', R, PTS * h)
def fold(a, b): return np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1)))
def arm(S_, W, phi, x):   # -> putaran lengan atas & bawah, siku, kelebihan jarak
    d = W - S_; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; u = d / L; c = np.clip(OFF * x / L, -.95, .95); up = np.array([0, 0, 1.]); e1 = np.cross(u, up); e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-6; e2 = np.cross(e1, u)
    X = c * u + np.sqrt(1 - c * c) * (np.cos(phi)[:, None] * e1 + np.sin(phi)[:, None] * e2); p = d - (d * X).sum(1, keepdims=True) * X; n = np.linalg.norm(p, axis=1); far = np.clip(n - .998 * (A1 + B1), 0, None) + .4 * np.clip(n - .93 * (A1 + B1), 0, None); m = np.minimum(n, .998 * (A1 + B1))
    cb = np.clip((m * m - A1 * A1 - B1 * B1) / (2 * A1 * B1), -.75, 1); sb = np.sqrt(1 - cb * cb); a, b = (A1 + B1 * cb)[:, None], (B1 * sb)[:, None]; k = np.sqrt(a * a + b * b); ph = p / n[:, None]; r = np.cross(X, ph)
    Up = (-a * ph + b * r) / k; Bk = np.cross(X, Up); U = np.stack([X, -Bk, Up], 2); E = S_ + OFF * x * X - A1 * Up; lo = W - E; lu = -lo / (np.linalg.norm(lo, axis=1, keepdims=True) + 1e-6); L_ = np.stack([X, -np.cross(X, lu), lu], 2)
    return U, L_, E, far + np.clip(np.abs(n) * 0 + (.62 - n), 0, None)
class Led:
    def __init__(self, rig, end, limit=.45, ground=.08, margin=0):   # margin = jarak tambahan senjata ke dada (dada avatar lebih tebal daripada boneka)
        self.r = rig; self.margin = margin; self.end = end; self.limit = limit; self.ground = ground; B = rig.o.data.bones; g = lambda a, b: np.array(B[a].matrix_local.inverted() @ B[b].matrix_local); self.wR, self.wL = g('WEAPON', 'HAND_R'), g('WEAPON', 'HAND_L')
        hand = rig.pb['WEAPON'].matrix.inverted(); P = np.vstack([np.array([(hand @ o.matrix_world @ x.co)[:] for x in o.data.vertices]) for o in rig.weapon]); i = [int(P[:, 1].argmin())]; d = np.linalg.norm(P - P[i[0]], axis=1)
        for _ in range(44): i.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(P - P[i[-1]], axis=1))
        lo = P[:, 1].min(); self.far = min(1.15, -lo - .23); self.P = np.vstack([P[i], [(a, y, c) for y in (lo, lo + .25, lo + .5, lo + .8, lo + 1.3, lo + 2) for a, c in ((.11, 0), (-.11, 0), (0, .11), (0, -.11))]]); self.rng = np.random.default_rng(4)
    def parts(self, x, R, Lq, llx, llz, Bd):
        N = len(x); hC = x[:, :3]; Rw = np.repeat(R[None], N, 0); out = {}
        for s, k, sg, o, phi in (('Right', self.wR, 1, x[:, 4:7], x[:, 10]), ('Left', self.wL, -1, x[:, 7:10], x[:, 11])):
            if s == 'Right': H = np.repeat((R @ k[:3, :3])[None], N, 0); wr = hC + (R @ k[:3, 3])
            else: H = np.repeat((R @ k[:3, :3] @ Lq)[None], N, 0); loc = np.stack([np.full(N, llx), -x[:, 3], np.full(N, llz)], 1); wr = hC + (R @ k[:3, 3]) + loc @ (R @ k[:3, :3]).T
            Sh = np.array([.972 * sg, 0, .598]) + o; U, L, E, far = arm(Sh, wr, phi, sg)
            out[s] = dict(sh=Sh, U=U, L=L, H=H, E=E, wr=wr, far=far, cU=Sh - np.einsum('nij,j->ni', U, np.array([-.501 * sg, 0, .419])), cL=E - L[:, :, 2] * .275, cH=wr - H[:, :, 2] * .132)
        return out
    def cost(self, x, R, h0, g0, prev, Lq, llx, llz, Bd, down, floor, full=False):
        q = self.parts(x, R, Lq, llx, llz, Bd); r, l = q['Right'], q['Left']; N = len(x); one = lambda n: (np.repeat(Bd[n][1][None], N, 0), np.repeat(Bd[n][0][None], N, 0), half(n)); rep = {}
        w = x[:, None, :3] + (self.P @ R.T)[None]; add = lambda k, v, tol, wt: rep.__setitem__(k, (np.clip(v - tol, 0, None) ** 2 * wt, v))
        for s, a in (('Right', r), ('Left', l)):
            low, hd = box(a['cL'], a['L'], half(s + 'LowerArm') * .92), box(a['cH'], a['H'], half(s + 'Hand') * .92)
            for n in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg'): add(s + 'bawah>' + n, np.maximum(inside(low, *one(n)), inside(hd, *one(n))), .1, 90)
            add(s + 'atas>dada', inside(box(a['cU'], a['U'], half(s + 'UpperArm') * .92), *one('UpperTorso')), .2, 40); add(s + 'atas>kepala', inside(box(a['cU'], a['U'], half(s + 'UpperArm') * .92), *one('Head')), .1, 60)
            add(s + 'jauh', a['far'], 0, 400); add(s + 'lipat', fold(a['L'][:, :, 2], a['H'][:, :, 2]) / 90, .85, 1.6); add(s + 'siku', a['E'][:, 2], .3, 6); o = np.linalg.norm(a['sh'] - [.972 * (1 if s == 'Right' else -1), 0, .598], axis=1); add(s + 'geser', o, self.limit, 200); rep[s + 'hemat'] = (.8 * o * o, o)
            add(s + 'ketiak', (a['E'][:, 0] * (1 if s == 'Right' else -1)) * -1, -.45, 1.0)
        lo_, hd_ = box(l['cL'], l['L'], half('LeftLowerArm') * .92), box(l['cH'], l['H'], half('LeftHand') * .92); RU, RL = (r['cU'], r['U'], half('RightUpperArm')), (r['cL'], r['L'], half('RightLowerArm'))
        add('kiri>kananbawah', np.maximum(inside(lo_, *RL), inside(hd_, *RL)), .15, 100); add('kiri>kananatas', np.maximum(inside(lo_, *RU), inside(hd_, *RU)), .2, 40)
        add('tangankanan>kiribawah', inside(box(r['cH'], r['H'], half('RightHand') * .92), l['cL'], l['L'], half('LeftLowerArm')), .12, 60)
        for n in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg', 'RightLowerLeg', 'LeftLowerLeg'): add('kapak>' + n, inside(w, one(n)[0], one(n)[1], half(n) + (self.margin if n == 'UpperTorso' else 0)), .03, 220)
        add('kapak>atasR', inside(w, *RU), .1, 80); add('kapak>atasL', inside(w, l['cU'], l['U'], half('LeftUpperArm')), .1, 80); add('kapak>bawahL', inside(w[:, self.P[:, 1] > .6], l['cL'], l['L'], half('LeftLowerArm')), .1, 60)
        add('tanah', floor - (w @ down).min(1), self.ground, 40); rep['rancangan'] = (((x[:, :3] - h0) ** 2).sum(1) * 1.0 + (x[:, 3] - g0) ** 2 * 2, x[:, 3])
        for i, (p, t) in enumerate(prev or ()):   # tetangga yang sudah selesai: letak tangan & siku menyambung (p = isi x, tangan rancangan, siku kanan, siku kiri)
            e = ((r['E'] - p[15:18]) ** 2).sum(1) + ((l['E'] - p[18:21]) ** 2).sum(1); rep[f'sambung{i}'] = (t * (((x[:, :3] - h0) - (p[:3] - p[12:15])) ** 2).sum(1) + t * .8 * e + t * .5 * ((x[:, 4:10] - p[4:10]) ** 2).sum(1) + t * (x[:, 3] - p[3]) ** 2, np.sqrt(e))
        c = sum(v[0] for v in rep.values()); return (c, rep, q) if full else c
    def solve(self, f, h0, g0, prev):
        sc = bpy.context.scene; sc.frame_set(f); pb = self.r.pb; Ci = pb['CHEST'].matrix.inverted(); C0 = self.r.parts['UpperTorso'].matrix_world.inverted(); R = A3(C0 @ pb['WEAPON'].matrix); Bd = {n: (A3(C0 @ self.r.parts[n].matrix_world), T3(C0 @ self.r.parts[n].matrix_world)) for n in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg', 'RightLowerLeg', 'LeftLowerLeg')}
        w = self.r.parts['UpperTorso'].matrix_world; down = np.array(w)[2, :3]; floor = -float(np.array(w)[2, 3]); hl = pb['HAND_L']; Lq = A3(hl.matrix_basis); llx, llz = hl.location.x, hl.location.z
        lo = np.array([*(h0 - .6), .55, *[-self.limit] * 6, -math.pi, -math.pi]); hi = np.array([*(h0 + .6), self.far, *[self.limit] * 6, math.pi, math.pi]); args = (R, h0, g0, prev, Lq, llx, llz, Bd, down, floor); best = None
        for seed in range(3):   # pose sulit (biaya > 0,8) dicoba lagi dari contoh lain
            if seed > 1 and best[0] < .8: break
            n = 1500; x = self.rng.uniform(lo, hi, (n, 12)); sd = (hi - lo) / 5
            if seed % 2 and prev: p = prev[(seed // 2) % len(prev)][0]; mu = p[:12].copy(); mu[:3] += h0 - p[12:15]; x = np.clip(self.rng.normal(mu, sd * .4, (n, 12)), lo, hi)
            for it in range(14):
                c = self.cost(x, *args); i = np.argsort(c)[:45 if it < 6 else 16]; e = x[i]
                if best is None or c[i[0]] < best[0]: best = (float(c[i[0]]), x[i[0]].copy())
                ref = e[0]; d = e - ref; d[:, 10:] = np.angle(np.exp(1j * d[:, 10:])); mu = ref + d.mean(0); sd = d.std(0) + .004; x = np.r_[e[:4], np.clip(self.rng.normal(mu, sd * 1.15, (600, 12)), np.r_[lo[:10], -9, -9], np.r_[hi[:10], 9, 9])]
        c, x = best; _, rep, q = self.cost(x[None], *args, full=True); return c, np.r_[x, h0, q['Right']['E'][0], q['Left']['E'][0]], rep, q
    def run(self, keys, anchor=None, kept=(), talk=True, gap=7):   # keys = [(bingkai, tangan rancangan, jarak genggaman)]; kept = pose yang sudah jadi (awal, akhir, k.keep), hanya jadi tetangga; anchor = pose tersulit, diselesaikan dulu lalu merambat ke dua arah
        r = self.r; pb = r.pb; K = {f: (np.array(h, float), g) for f, h, g in keys}; F = sorted(K); X = {}; anchor = anchor if anchor in K else F[0]
        def seen(f):   # pose yang sudah ada -> bentuk yang sama dengan hasil solve
            bpy.context.scene.frame_set(f); C0 = r.parts['UpperTorso'].matrix_world.inverted(); B = r.o.data.bones; h = np.array(C0 @ pb['WEAPON'].matrix.translation); o = [np.array(B[s + 'UpperArm'].matrix_local.to_3x3() @ pb[s + 'UpperArm'].location) for s in ('Right', 'Left')]; e = [np.array(C0 @ pb[s + 'LowerArm'].head) for s in ('Right', 'Left')]; return np.r_[h, -pb['HAND_L'].location.y, o[0], o[1], 0, 0, h, e[0], e[1]]
        old = {f: seen(f) for f in kept}
        def do(f, h0, g0, near, tag=''):
            c, x, rep, q = self.solve(f, h0, g0, [({**old, **X}[n], min(2.5, 9 / abs(f - n))) for n in near]); X[f] = x
            top = sorted(((k, v[0][0], v[1][0]) for k, v in rep.items()), key=lambda z: -z[1])[:3]; talk and print(f'EKSPOR-LENGAN {tag}{f:3d}: biaya {c:.2f} tangan ({x[0]:.2f}, {x[1]:.2f}, {x[2]:.2f}) jarak {x[3]:.2f} bahu {np.linalg.norm(x[4:7]):.2f}/{np.linalg.norm(x[7:10]):.2f} | ' + ', '.join(f'{k} {b:.2f}' for k, a, b in top if a > .02))
        if all(np.allclose(K[f][0], K[F[0]][0]) for f in F):   # pose diam: satu lengan untuk semua napasnya
            do(F[0], *K[F[0]], ()); X = {f: X[F[0]] for f in F}
        else:
            i = F.index(anchor); do(anchor, *K[anchor], ()); low, high = [k for k in kept if k < F[0]], [k for k in kept if k > F[-1]]
            for f, n in [(F[j], F[j - 1]) for j in range(i + 1, len(F))] + [(F[j], F[j + 1]) for j in range(i - 1, -1, -1)]: do(f, *K[f], (n, *(low[-1:] if f == F[0] else ()), *(high[:1] if f == F[-1] else ())))
            X.update({f: old[f] for f in (*low, *high)}); F = sorted({*F, *low, *high})
            for a, b in zip(F, F[1:]):   # sela yang panjang: pose tengah, supaya lengan tidak memotong badan di antaranya
                if b - a >= gap: do((a + b) // 2, (X[a][:3] + X[b][:3]) / 2, (X[a][3] + X[b][3]) / 2, (a, b), '+')
        done = [(f, X[f], dict(Right=X[f][15:18], Left=X[f][18:21])) for f in sorted(X) if f not in old]
        put = lambda n, f, *ks: [pb[n].keyframe_insert(k, frame=f, group=n) for k in ks]; B = r.o.data.bones
        for f, x, el in done:
            bpy.context.scene.frame_set(f); C0 = r.parts['UpperTorso'].matrix_world.copy(); m = pb['WEAPON'].matrix.copy(); m.translation = C0 @ V(x[:3]); r.world('WEAPON', m); pb['HAND_L'].location.y = -x[3]
            for s, o in (('Right', x[4:7]), ('Left', x[7:10])): r.shoulder(s, o)
            bpy.context.view_layer.update()
            for s, k in (('Right', '_R'), ('Left', '_L')): a = pb[s + 'UpperArm'].head.copy(); r.aim(s + 'LowerArm', 'ELBOW' + k, a, pb['HAND' + k].matrix.translation.copy(), C0 @ V(el[s]), 1.6); put('ELBOW' + k, f, 'location'); put(s + 'UpperArm', f, 'location')
            put('WEAPON', f, 'location'); put('HAND_L', f, 'location')
        self.smooth(); end = self.end; at = {}
        def elbow(s): return np.array(r.parts['UpperTorso'].matrix_world.inverted() @ pb[s + 'LowerArm'].head)
        for f, x, el in done: at[f] = el
        for f in {0, end, *kept}:
            if f not in at: bpy.context.scene.frame_set(f); at[f] = {s: elbow(s) for s in ('Right', 'Left')}
        G = sorted(at); n = 0
        for a, b_ in zip(G, G[1:]):   # siku yang menekuk dalam bisa terpelintir di antara dua kunci: bandingkan dengan jalur seharusnya; menyimpang = seluruh sela itu dikunci
            for s, k in (('Right', '_R'), ('Left', '_L')):
                Q = []; bad = False
                for f in range(a + 1, b_): w = (f - a) / (b_ - a); w = w * w * (3 - 2 * w); want = at[a][s] * (1 - w) + at[b_][s] * w; bpy.context.scene.frame_set(f); bad |= np.linalg.norm(elbow(s) - want) > .1; Q.append((f, want))
                for f, want in Q if bad else (): bpy.context.scene.frame_set(f); r.aim(s + 'LowerArm', 'ELBOW' + k, pb[s + 'UpperArm'].head.copy(), pb['HAND' + k].matrix.translation.copy(), r.parts['UpperTorso'].matrix_world @ V(want), 1.6); put('ELBOW' + k, f, 'location'); n += 1
        self.smooth(); talk and print('EKSPOR-SIKU', n, 'kunci tambahan')
    def smooth(self):
        r = self.r
        from build import curves
        for c in curves(r.o):
            if 'ROOT' in c.data_path: continue
            for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()
