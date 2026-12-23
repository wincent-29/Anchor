# Asisten pose: di tiap pose kunci, geser tangan / sudut senjata / siku / tangan kiri SESEDIKIT mungkin sampai tidak ada yang menembus.
# Hanya menulis ulang kunci (kurva tetap jarang & bisa diubah di Blender). Badan, kepala, kaki tidak disentuh.
import math
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector as V
from rig import S
_u = np.linspace(-1, 1, 5); BOX = np.array([(a, b, c) for a in _u for b in _u for c in _u if max(abs(a), abs(b), abs(c)) == 1])
half = lambda n: np.array((S[n][0], S[n][2], S[n][1])) / 2
ARM = [(s + a, n) for s, o in (('Right', 'Left'), ('Left', 'Right')) for a in ('LowerArm', 'Hand') for n in ('UpperTorso', 'LowerTorso', 'Head', 'RightUpperLeg', 'LeftUpperLeg')] + [('RightLowerArm', 'LeftLowerArm'), ('RightHand', 'LeftLowerArm')]
class Relax:
    def __init__(self, rig, ground=.08):   # ground = seberapa dalam senjata boleh masuk tanah (klip hantaman: menancap)
        self.r = rig; self.ground = ground; hand = rig.pb['WEAPON'].matrix.inverted(); P = []
        for o in rig.weapon: v = np.array([(hand @ o.matrix_world @ x.co)[:] for x in o.data.vertices]); P.append(v)
        P = np.vstack(P); i = [int(P[:, 1].argmin())]; d = np.linalg.norm(P - P[i[0]], axis=1)
        for _ in range(159): i.append(int(d.argmax())); d = np.minimum(d, np.linalg.norm(P - P[i[-1]], axis=1))
        self.P = P[i]; ys = np.linspace(P[:, 1].min(), P[:, 1].max(), 24); self.P = np.vstack([self.P, [(dx, y, dz) for y in ys for dx, dz in ((0, 0), (.13, 0), (-.13, 0))]])
    def mats(self): bpy.context.view_layer.update(); return {n: np.array(o.matrix_world) for n, o in self.r.parts.items()}
    def cost(self, full=False):
        M = self.mats(); bad = []
        def depth(P, n, tol): m = M[n]; q = np.abs((P - m[:3, 3]) @ m[:3, :3]); d = np.minimum((half(n) - q).min(1), 9); bad.append((max(float(d.max()) - tol, 0), n)); return bad[-1][0]
        W = np.array(self.r.o.matrix_world @ self.r.pb['WEAPON'].matrix); w = self.P @ W[:3, :3].T + W[:3, 3]; c = 0
        c += max(-self.ground - float(w[:, 2].min()), 0) ** 2 * 30   # senjata tidak masuk tanah
        for n in S:
            if n in ('RightHand', 'RightLowerArm', 'LeftHand'): continue
            c += depth(w if n != 'LeftLowerArm' else w[self.P[:, 1] > .6], n, .04) ** 2 * 60
        for a, n in ARM: m = M[a]; c += depth(BOX * half(a) * .92 @ m[:3, :3].T + m[:3, 3], n, .16 if n == 'UpperTorso' else .12) ** 2 * 40
        t = M['UpperTorso']
        for a in ('RightLowerArm', 'LeftLowerArm'): h = float((np.array(self.r.pb[a].head) - t[:3, 3]) @ t[:3, 2]); c += max(h - .55, 0) ** 2 * 8   # siku tidak naik melewati bahu
        pb = self.r.pb; miss = max((pb['RightLowerArm'].tail - pb['HAND_R'].head).length, (pb['LeftLowerArm'].tail - pb['HAND_L'].head).length); c += max(miss - .01, 0) ** 2 * 300; c += max(-pb['HAND_L'].location.y - 1.33, 0) ** 2 * 200   # tangan kiri tidak melewati ujung gagang
        return (c, max(bad)[0], max(bad)[1], miss) if full else c
    def pose(self, frame, reach=1., near=None, tight=1.):   # -> (sebelum, sesudah) tembus terdalam
        sc = bpy.context.scene; sc.frame_set(frame); pb = self.r.pb; w, l = pb['WEAPON'], pb['HAND_L']; er, el = pb['ELBOW_R'], pb['ELBOW_L']; bpy.context.view_layer.update()
        w0, l0, e0 = w.matrix_basis.copy(), l.location.copy(), (er.location.copy(), el.location.copy()); keep = np.array([.9, .9, .9, 1.1, 1.1, .5, .3, .3, .3, .3, .3, .3]); ax = w.rotation_quaternion.normalized(); before = self.cost(True)
        def put(x):
            q = ax @ Quaternion((1, 0, 0), x[3]) @ Quaternion((0, 0, 1), x[4]); w.location = w0.translation + V(x[:3]); w.rotation_quaternion = q; l.location = l0 + V((0, x[5], 0)); er.location = e0[0] + V(x[6:9]); el.location = e0[1] + V(x[9:12])
        near = np.zeros(12) if near is None else near   # pose berdekatan digeser searah, supaya pose yang ditahan tidak goyah
        def f(x): put(x); return self.cost() + float((((x - near) * keep) ** 2).sum()) * .12 * tight / reach
        x, best = self.descend(f, near.copy())
        if self.clash(put, x) > .05:   # buntu di arah siku yang salah: coba arah siku lain
            for dz in ((1.2, 0), (0, 1.2), (-1.2, -1.2), (0, -1.2)):
                y = near.copy(); y[8] += dz[0]; y[11] += dz[1]; y, c = self.descend(f, y)
                if c < best - 1e-4: x, best = y, c
        put(x); after = self.cost(True); g = lambda p, k: p.keyframe_insert(k, frame=frame, group=p.name)
        for p in (w, l, er, el): g(p, 'location')
        g(w, 'rotation_quaternion'); return before, after, x
    def clash(self, put, x): put(x); return self.cost(True)[1]
    def descend(self, f, x):
        best = f(x); step = np.array([.15, .15, .15, .15, .15, .15, .7, .7, .7, .7, .7, .7])
        for _ in range(5):
            moved = True; n = 0
            while moved and n < 4:
                moved = False; n += 1
                for i in range(12):
                    for s in (1, -1):
                        y = x.copy(); y[i] += s * step[i]
                        if abs(y[5]) > .35 or abs(y[3]) > .6 or abs(y[4]) > .6: continue
                        c = f(y)
                        if c < best - 1e-5: best, x, moved = c, y, True; break
            step = step / 2
        return x, best
    def run(self, frames, end, extra=8, talk=True, exact=()):   # exact = pose yang tidak mewarisi geseran pose sebelumnya (arah bilahnya harus persis seperti rancangan)
        x, last = None, -99
        for f in frames:
            if f in exact: x = None
            b, a, x = self.pose(f, near=None if x is None else x * max(0, 1 - max(f - last - 4, 0) / 30), tight=1 if x is None else max(1, 12 / (f - last))); last = f
            T = self.r.parts['UpperTorso'].matrix_world; m = self.r.pb['WEAPON'].matrix; h = T.inverted() @ m.translation; y = m.to_3x3() @ V((0, 1, 0))   # hasil dalam satuan rancangan, supaya bisa disalin balik ke k.weapon
            talk and print(f'EKSPOR-POSE {f:3d}: tembus {b[1]:.2f} {b[2]} -> {a[1]:.2f} {a[2] if a[1] > .02 else ""}, geser {np.linalg.norm(x[:3]):.2f}, putar {math.degrees(np.linalg.norm(x[3:5])):.0f} | tangan ({h.x:.2f}, {h.y:.2f}, {h.z:.2f}) arah ({math.degrees(math.atan2(-y.x, y.y)):.0f}, {math.degrees(math.asin(max(-1, min(1, y.z)))):.0f})')
        self.smooth(); done = set(frames)
        for _ in range(extra):   # di antara kunci: tambah kunci hanya di bingkai terburuk
            sc = bpy.context.scene; c = []
            for f in range(2, end - 1):
                near = sorted(abs(f - q) for q in done | {0, end})
                if near[0] < 1 or near[0] < 2 and near[1] > 2: continue   # kunci menempel di tengah gerakan pelan = tersentak
                sc.frame_set(f); c.append((self.cost(), f))
            v, f = max(c)
            if v < .4: break
            b, a, x = self.pose(f, .5, tight=2); done.add(f); self.smooth(); talk and print(f'EKSPOR-POSE +{f:2d}: tembus {b[1]:.2f} -> {a[1]:.2f}, geser {np.linalg.norm(x[:3]):.2f}')
    def smooth(self):
        from build import curves
        for c in curves(self.r.o):
            if 'ROOT' in c.data_path: continue
            for k in c.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            c.update()

class RelaxDual(Relax):   # Dual Dagger: dua senjata, tiap tangan digeser sendiri. frames = [(bingkai, 'WEAPON' | 'WEAPON_L')]
    def cost(self, full=False):
        M = self.mats(); bad = [(0, '')]; c = 0; pb = self.r.pb; flat = self.level
        def depth(P, n, tol, who=''): m = M[n]; q = np.abs((P - m[:3, 3]) @ m[:3, :3]); d = np.minimum((half(n) - q).min(1), 9); bad.append((max(float(d.max()) - tol, 0), who + n)); return bad[-1][0]
        for w, s in (('WEAPON', 'Right'), ('WEAPON_L', 'Left')):
            W = np.array(self.r.o.matrix_world @ pb[w].matrix); p = self.P @ W[:3, :3].T + W[:3, 3]
            if flat: c += max(-self.ground - float(p[:, 2].min()), 0) ** 2 * 30
            for n in S:
                if n not in (s + 'Hand', s + 'LowerArm'): c += depth(p, n, .04, s[0] + '>') ** 2 * 60
        for a, n in ARM: m = M[a]; c += depth(BOX * half(a) * .92 @ m[:3, :3].T + m[:3, 3], n, .16 if n == 'UpperTorso' else .12, a + '>') ** 2 * 40
        t = M['UpperTorso']
        for a in ('RightLowerArm', 'LeftLowerArm'): h = float((np.array(pb[a].head) - t[:3, 3]) @ t[:3, 2]); c += max(h - .55, 0) ** 2 * 8
        miss = max((pb['RightLowerArm'].tail - pb['HAND_R'].head).length, (pb['LeftLowerArm'].tail - pb['HAND_L'].head).length); c += max(miss - .01, 0) ** 2 * 300
        return (c, max(bad)[0], max(bad)[1], miss) if full else c
    def fix(self, frame, n, near, tight=1.):
        sc = bpy.context.scene; sc.frame_set(frame); pb = self.r.pb; w, e = pb[n], pb['ELBOW_L' if n == 'WEAPON_L' else 'ELBOW_R']; bpy.context.view_layer.update(); self.level = abs(math.sin(pb['FLIP'].rotation_euler.x / 2)) < .05
        w0, e0 = w.location.copy(), e.location.copy(); ax = w.rotation_quaternion.normalized(); keep = np.array([.9, .9, .9, 1.1, 1.1, .3, .3, .3]); before = self.cost(True); near = np.zeros(8) if near is None else near
        def put(x): w.location = w0 + V(x[:3]); w.rotation_quaternion = ax @ Quaternion((1, 0, 0), x[3]) @ Quaternion((0, 0, 1), x[4]); e.location = e0 + V(x[5:8])
        def f(x): put(x); return self.cost() + float((((x - near) * keep) ** 2).sum()) * .12 * tight
        def descend(x):
            best = f(x); step = np.array([.15] * 5 + [.7] * 3)
            for _ in range(5):
                for _ in range(4):
                    moved = False
                    for i in range(8):
                        for s in (1, -1):
                            y = x.copy(); y[i] += s * step[i]
                            if abs(y[3]) > .6 or abs(y[4]) > .6: continue
                            v = f(y)
                            if v < best - 1e-5: best, x, moved = v, y, True; break
                    if not moved: break
                step = step / 2
            return x, best
        x, best = descend(near.copy())
        if self.clash(put, x) > .05:
            for d in ((0, 0, 1.2), (0, 0, -1.2), (0, 1.2, 0)):
                y, v = descend(near + np.array([0] * 5 + list(d)))
                if v < best - 1e-4: x, best = y, v
        put(x); after = self.cost(True)
        for p in (w, e): p.keyframe_insert('location', frame=frame, group=p.name)
        w.keyframe_insert('rotation_quaternion', frame=frame, group=n); return before, after, x
    def run(self, frames, end, extra=10, talk=True):
        last = {}; done = {}
        def do(f, n, tag='', tight=None):
            x, g = last.get(n, (None, -99)); b, a, x = self.fix(f, n, None if x is None or tag else x * max(0, 1 - max(f - g - 4, 0) / 30), tight or (1 if x is None else max(1, 12 / max(f - g, 1)))); done.setdefault(n, set()).add(f)
            if not tag: last[n] = x, f
            T = self.r.parts['UpperTorso'].matrix_world; m = self.r.pb[n].matrix; F = self.r.pb['FLIP'].matrix.to_3x3().inverted(); h = T.inverted() @ m.translation; y = F @ m.to_3x3() @ V((0, 1, 0)); k = [math.degrees(float(v)) for v in x[3:5]]
            talk and print(f'EKSPOR-POSE {tag}{f:3d} {"KIRI " if n == "WEAPON_L" else "KANAN"}: tembus {b[1]:.2f} {b[2]} -> {a[1]:.2f} {a[2] if a[1] > .02 else ""}, geser {np.linalg.norm(x[:3]):.2f}, putar {np.linalg.norm(k):.0f}, tak sampai {a[3]:.2f} | tangan ({h.x:.2f}, {h.y:.2f}, {h.z:.2f}) arah ({math.degrees(math.atan2(-y.x, y.y)):.0f}, {math.degrees(math.asin(max(-1, min(1, y.z)))):.0f})')
        for f, n in sorted(set(frames)): do(f, n)
        self.smooth(); skip = set()
        for _ in range(extra):   # di antara kunci: tambah kunci hanya di bingkai terburuk, untuk tangan yang menembus
            sc = bpy.context.scene; c = []
            for f in range(2, end - 1):
                if f in skip: continue
                sc.frame_set(f); self.level = abs(math.sin(self.r.pb['FLIP'].rotation_euler.x / 2)) < .05; c.append((self.cost(), f))
            v, f = max(c)
            if v < .4: break
            sc.frame_set(f); who = self.cost(True)[2]; n = 'WEAPON_L' if who.startswith(('L>', 'Left')) else 'WEAPON'
            if min((abs(f - q) for q in done.get(n, {-99})), default=99) < 2: skip.add(f); continue
            do(f, n, '+', 2); skip.add(f); self.smooth()
