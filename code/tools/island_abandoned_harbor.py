# Denah Abandoned Harbor (T2_Harbor). Dari code/: python tools/island_abandoned_harbor.py [--write] [--map peta.png]
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Arahan user (2026-12-26): pulaunya SENDIRI adalah dermaga (kayu rusak bernoda Drowned), daratan alami hanya sedikit. Tujuan utama tetap monolith
# di Harbor Square; sesudah itu bebas pergi. Side quest opsional: kapal andalan Drowned d4 berinterior (tidak bergerak), dibersihkan demi material kapal.
# Tanpa lantai persegi (IslandPlansConfig.Hollow). Air di Y -4, dermaga di Y 1,2-3,2. Tiap kawasan punya sumbu sendiri supaya tidak terbaca petak-petak;
# tinggi antar-dermaga berbeda 0,2-0,9 (bisa dijalani musuh, tidak sebidang).
import json, math, sys; sys.path[:0] = ['tools', 'assets/models/source']
import numpy as np
from island_floors import Floors, flood, node
import harbor_ship_rooms as RM
from harbor_ship_rooms import S, SHAPE as SH
W, Z = 370, 318; SEA = -4
class Harbor(Floors):
    def _height(s, x, z): return max([-99] + [s.surface(r, x, z) for r in s.solid() if s.inside(x, z, r)])
    def solid(s): return [b for b in super(Floors, s).solid() if b['Name'] not in ('ShedRoof', 'CraneArm')]
    def grid(s, step=2, head=6):   # semua lantai tiap kisi (kapal: palka, geladak, atap kabin)
        N, M = int((s.w / 2 + 30) / step), int((s.d / 2 + 30) / step); X, Y = np.meshgrid(np.arange(-N, N + 1) * step, np.arange(-M, M + 1) * step, indexing='ij'); L = []
        for r in s.solid():
            a = math.radians(r.get('Yaw', 0)); dx, dz = X - r['Position'][0], Y - r['Position'][2]; lx = dx * math.cos(a) - dz * math.sin(a); lz = dx * math.sin(a) + dz * math.cos(a)
            on = (abs(lx) < r['Size'][0] / 2 + .02) & (abs(lz) < r['Size'][2] / 2 + .02); y = r['Position'][1]; f = (lz / r['Size'][2] + .5) if r.get('Shape') else 1.; L.append((on, y, y + r['Size'][1] * f * np.ones(X.shape), bool(r.get('Shape')), r['Name']))
        G = {}; s.over = {}
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                C = [(b, float(t[i, j]), sh, n) for on, b, t, sh, n in L if on[i, j]]; T = [t for b, t, sh, n in C if not any(b2 < t + head - .1 and t2 > t + .12 for b2, t2, *_ in C if (b2, t2) != (b, t))]
                if not any(b < SEA + 1 and t > SEA for b, t, *_ in C): T.append(float(SEA))   # laut, juga di bawah dermaga
                T = sorted({round(max(t, SEA), 2) for t in T}, reverse=True); G[(i - N, j - M)] = [t for q, t in enumerate(T) if q == 0 or T[q - 1] - t > .3] or [99.]
        return G
I = Harbor(W, Z); I.rng.seed(5)
class F:   # sumbu kawasan: a = kanan, b = belakang (sebelum diputar)
    def __init__(s, x, z, yaw=0): s.x, s.z, s.y = x, z, yaw; r = math.radians(yaw); s.c, s.s = math.cos(r), math.sin(r)
    def at(s, a, b): return s.x + a * s.c + b * s.s, s.z - a * s.s + b * s.c
    def box(s, name, a, b, w, d, top, base, tone='Trunk', label=None, yaw=0): x, z = s.at(a, b); return I.add(name, (w, top - base, d), (x, base, z), None, s.y + yaw, tone, label)
    def deck(s, a, b, w, d, top, label=None, name='Dock'): return s.box(name, a, b, w, d, top, top - 1.5, 'Hull', label)
    def ramp(s, a, b, w, run, lo, hi, to, name='DockRamp', tone='Hull'):   # pusat (a, b); naik ke arah `to`: '+a' '-a' '+b' '-b'
        x, z = s.at(a, b); return I.add(name, (w, hi - lo, run), (x, lo, z), 'Ramp', s.y + {'+b': 0, '-b': 180, '+a': 90, '-a': -90}[to], tone)
    def rails(s, a, b, w, run, lo, hi, to, h):   # pagar kiri-kanan tanjakan sumbu a: baji sejajar tanjakan + kotak di kakinya
        g = 1 if to == '+a' else -1; k = min(h / (hi - lo), 1)
        for e in (-1, 1): s.ramp(a, b + e * w / 2, .6, run, lo + h, hi + h, to, 'ShipRail'); s.box('ShipRail', a - g * run * (1 - k) / 2, b + e * w / 2, run * k, .6, lo + h, lo - .3, 'Hull')
    def stage(s, a, b, top, to, w=9, l=14):   # tangga air: panggung rendah + tanjakan ke dermaga setinggi `top`. (a, b) = ujung atas tanjakan
        run = (top + 2) * 2.1; u = {'+a': (1, 0), '-a': (-1, 0), '+b': (0, 1), '-b': (0, -1)}[to]; s.ramp(a - u[0] * run / 2, b - u[1] * run / 2, w, run, -2, top, to); q = run + l / 2 - .6
        s.box('Stage', a - u[0] * q, b - u[1] * q, *((l, w + 6) if u[0] else (w + 6, l)), -2.0, -3.2, 'Hull')
# ---------- daratan alami: tiga pulau kecil
def islet(x, z, w, d, yaw, shelves):
    I.shore(x, z, w, d, 0, yaw); I.shore(x + w * .12, z - d * .10, w * .74, d * 1.16, 0, yaw - 9); I.shore(x - w * .1, z + d * .06, w * 1.12, d * .66, 0, yaw + 7)
    for a, b, ww, dd, t, y in shelves: I.shore(x + a, z + b, ww, dd, t, y)
islet(-130, -110, 78, 50, 6, ((-34, -10, 32, 42, -1, 12), (4, -30, 50, 22, -1, -5), (-8, -36, 40, 20, -2, 6), (36, -8, 26, 34, -1, -9), (-42, 8, 26, 30, -2, 4)))
islet(-134, 104, 80, 58, -5, ((-38, 8, 30, 46, -1, -8), (6, 34, 58, 22, -1, 6), (-10, 40, 44, 20, -2, -4), (-44, -6, 26, 34, -2, 9), (38, 22, 26, 30, -1, 10)))
islet(132, -124, 66, 34, -8, ((28, -6, 28, 32, -1, 9), (-2, -20, 46, 18, -1, -6), (6, -25, 34, 16, -2, 5), (-30, -4, 24, 28, -1, 8)))
T1 = I.terrace(-131, -110, 44, 30, 2.8, 12); I.ramp(T1, '+z', 6, 12, 0); I.ramp(T1, '-x', 0, 12, 0); I.ramp(T1, '+x', -2, 12, 0)
T2 = I.terrace(-138, 100, 52, 38, 3.0, -7, 'Harbormaster\'s Rock'); I.ramp(T2, '+x', 4, 13, 0); I.ramp(T2, '-z', -8, 12, 0); I.ramp(T2, '+z', 8, 12, 0); I.ramp(T2, '-x', 2, 12, 0)
T3 = I.terrace(136, -122, 34, 20, 2.6, 6); I.ramp(T3, '-x', 0, 11, 0); I.ramp(T3, '+z', 6, 11, 0)
for x, z, w, d, t, y in ((-140, -119, 15, 13, 21, 20), (-116, -121, 9, 8, 14, -30), (146, -128, 12, 11, 17, 14), (-157, 90, 13, 12, 18, 33), (-158, 113, 9, 10, 12.5, -12)): I.rock(x, z, w, d, t, y, 'RockDark', 'Peak', .7)
# ---------- kapal andalan: haluan ke barat. Kisi kapal (x, z) d4 -> (a, b) = (z * S, -x * S)
B = F(8, -62, 5); wy = lambda y: y * S + SEA
def ship():
    fl, dk, qd, tq = wy(RM.FLOOR), wy(SH.D), wy(RM.QD), SH.tq
    T = [.012, .03, .055, .10, .15, .21, .275, .325, .375, .425, .49, .56, .63, .68, .70, .72, .75, .82, .89, .95, 1.]
    half = lambda t, y: SH.edge(t, y)[0] * S; A = lambda t, y=None: (SH.edge(t, y)[1] if y is not None else SH.z(t)) * S
    def floor(name, y, t0, t1, th, cut=None, label=None):   # lantai mengikuti lebar lambung, potongan per ruas t
        C = sorted({t0, t1} | {t for t in T if t0 < t < t1} | ({cut[2] / SH.L + .5, cut[3] / SH.L + .5} if cut else set()))
        for i, (p, q) in enumerate(zip(C, C[1:])):
            hp, hq = half(p, y / S - SEA / S), half(q, y / S - SEA / S)
            m = ((hp + hq) / 2 if p < .25 else max(hp, hq)) - .6; m = max(m, 1.);   # sampai ke bawah dinding: tanpa celah di tepi lambung, haluan tidak menjorok keluar
            a0, a1 = A(p, y / S - SEA / S) if p < .03 else A(p), A(q, y / S - SEA / S) if q > .97 else A(q); ca, w = (a0 + a1) / 2, abs(a1 - a0) + .1
            if cut and cut[2] - .01 <= SH.z((p + q) / 2) <= cut[3] + .01:
                e = cut[1] * S
                for g in (-1, 1): B.box(name, ca, g * (e + m) / 2, w, m - e, y, y - th, 'Hull')
            else: B.box(name, ca, 0, w, 2 * m, y, y - th, 'Hull', label if i == 2 else None)
    floor('ShipHold', fl, .10, .90, 9); floor('ShipDeck', dk, .012, 1., .9, RM.HATCH, 'Flagship'); floor('ShipDeck', qd, tq, 1., .9)
    def side(name, yy, lo, hi, t0, t1, th, gaps=(), inn=0.):   # dinding mengikuti lambung pada tinggi yy; hi(t) = puncak
        C = sorted({t0, t1} | {t for t in T if t0 < t < t1})
        for g in (-1, 1):   # g = sisi kapal (+1 = x+ = utara)
            for p, q in zip(C, C[1:]):
                if any(g == o and p >= u - 1e-6 and q <= v + 1e-6 for o, u, v, *_ in gaps): continue
                if (hi(p) + hi(q)) / 2 <= lo: continue   # tinggi negatif = tidak ada dinding di ruas ini
                (ap, bp), (aq, bq) = [(A(t, yy), -g * (half(t, yy) - inn + th / 2)) for t in (p, q)]; ln = math.hypot(aq - ap, bq - bp); B.box(name, (ap + aq) / 2, (bp + bq) / 2, ln + .5, th, (hi(p) + hi(q)) / 2, lo, 'Hull', yaw=-math.degrees(math.atan2(bq - bp, aq - ap)))
    # lambung melebar ke atas: dinding dalam dibagi dua tingkat supaya muka dalamnya = kulit dalam mesh
    side('HullWall', 3.4, -9, lambda t: wy(5.6), .10, .89, 1.5, RM.PORT, .9 * S); side('HullWall', 7.4, wy(5.6), lambda t: dk - .9, .10, .89, 1.5, RM.PORT, .9 * S)
    for u, v in ((.055, .10), (.89, .95)): side('HullWall', 5., -9, lambda t: dk - .9, u, v, 2.4, (), .9 * S)   # di luar sekat palka
    side('ShipRail', SH.D + 1.4, dk - .5, lambda t: wy(SH.top(t)) + .4, .012, tq, 1.4, (), .9); side('ShipRail', SH.D + 2.2, dk - .5, lambda t: qd - .4, tq, 1., 1.8, (), 1.8); side('ShipRail', RM.QD + 1.2, qd - .9, lambda t: wy(SH.top(t) + SH.ch(t)) + .2, tq, 1., 1.4, (), .9)
    SH.sternrows()
    def stern(yy, lo, hi, th, inn):   # dinding buritan melengkung: empat ruas
        X = [u * SH.sw(yy) for u in (-1, -.5, 0, .5, 1)]; Q_ = [(SH.S(x, yy)[2] * S - inn + th / 2, -x * S) for x in X]
        for (ap, bp), (aq, bq) in zip(Q_, Q_[1:]): B.box('ShipRail', (ap + aq) / 2, (bp + bq) / 2, th, math.hypot(aq - ap, bq - bp) + .3, hi, lo, 'Hull', yaw=math.degrees(math.atan2(aq - ap, bq - bp)))
    stern(SH.D + 2.2, dk - .5, qd - .4, 2.2, 2.5); stern(RM.QD + 1.2, qd - .9, wy(SH.top(1) + SH.hq), 1.4, .9)
    for t in (.10, .90): B.box('HullWall', A(t), 0, 1.4, 2 * half(t, 5.), dk - .9, fl - 1, 'Hull')
    hw = half(tq, SH.D + 1) - .8; dw = RM.DOOR[0] * S / 2
    for g in (-1, 1): B.box('ShipWall', A(tq), g * (hw + dw) / 2, 1.2, hw - dw, qd - .9, dk, 'Hull')
    # Ambang pintu kabin tidak diberi kolisi terpisah (atap ShipDeck sudah menutup di qd - 0.9), supaya Tide Warden (tinggi 8 stud) tidak nyangkut di pintu.
    z0, z1 = RM.HSTAIR; z0 -= .9; B.ramp((z0 + z1) / 2 * S, 0, 8.4, (z1 - z0) * S, fl, dk, '+a', 'ShipStair')
    z0, z1 = RM.QSTAIR; z0 -= .9   # baji setinggi tengah anak tangga
    for g in (-1, 1): q_ = ((z0 + z1) / 2 * S, g * RM.STAIR_X * S); B.ramp(*q_, 7.8, (z1 - z0) * S, dk, qd, '+a', 'ShipStair'); B.rails(*q_, 5.5 * S, (z1 - z0) * S, dk, qd, '+a', 3.9)
    hw_ = half(tq, RM.QD) - .9; e_ = RM.STAIR_X * S
    for p, q in ((-hw_, -e_ - 4.3), (-e_ + 4.3, e_ - 4.3), (e_ + 4.3, hw_)): B.box('ShipRail', (SH.z(tq) - .15) * S, (p + q) / 2, .8, q - p, qd + 3.9, qd - .9, 'Hull')
    x0, x1, z0, z1 = RM.HATCH
    for x in (x0, x1): B.box('ShipRail', (z0 + z1) / 2 * S, -x * S, (z1 - z0) * S, .8, dk + 3.6, dk - 1, 'Hull')
    B.box('ShipRail', z0 * S, 0, .8, (x1 - x0) * S - .8, dk + 3.6, dk - 1, 'Hull')
    for t, r in ((.21, 1.2), (.43, 1.35), (.65, 1.2), (.85, 1.0)): B.box('Mast', A(t), 0, 1.65 * r * S, 1.65 * r * S, {.21: 80, .43: 90, .65: 81, .85: 57}[t], fl, 'Trunk')
    B.box('ShipProp', A(.885), 0, 8.2, 22.2, fl + .9, fl - .4, 'Hull')
    B.box('Prop', A(.925), 0, 1.6, 8.6, qd + 7.6, qd, 'Trunk')   # kemudi kapal di geladak belakang
    for q in json.load(open('assets/models/source/harbor_flagship_solids.json')): x, y, z = q['c']; B.box('Prop', z, -x, *(q['s'][0], q['s'][2]), y + q['s'][1] - 4, y - 4.05, 'Trunk', yaw=q['yaw'] - B.y + 95)
    B.ramp(-9.6, 24.3, 14, 7.2, fl, 2., '+b', 'DockRamp'); B.ramp(-17.8, -24.8, 13, 7.6, fl, 2.2, '-b', 'DockRamp')
    B.ramp(5, 21.6, 8, 10, dk, 17.4, '+b', 'DockRamp')
ship()
# ---------- dermaga
B.deck(13, 41, 150, 26.4, 2.0, 'Flagship Berth'); B.deck(20, -40.6, 136, 24, 2.2); B.deck(99, 0, 26, 118, 1.55)
B.box('Loft', 17, 35.2, 34, 18, 17.4, 16.2, 'Hull', 'Loading Loft'); B.ramp(49.4, 39.6, 9, 31, 2., 17.4, '-a', 'LoftRamp')
for x in (-16, 0, 16):   # tiang, sokong, & pagar panggung muat
    for z in (-8, 8): B.box('Prop', 17 + x, 35.2 + z, 1.6, 1.6, 16.2, 1.8, 'Trunk')
    if x: B.box('Prop', 17 + x, 35.2 - 5.8, .8, 3.4, 7.2, 1.8, 'Trunk')
B.box('ShipRail', 17, 43.8, 34, .6, 20.8, 17.2, 'Hull'); B.rails(49.4, 39.6, 9.2, 31, 2., 17.4, '-a', 3.5)
Q = F(-20, 60, -4); Q.box('Quay', 0, 0, 108, 74, 3.2, -14, 'RockDark', 'Harbor Square'); Q.box('Dais', 0, 4, 22, 22, 3.95, 2, 'RockLight')
F(-44, 10, 0).deck(0, 0, 18, 52, 2.55); F(16, 7, 3).deck(0, 0, 16, 54, 2.6)
P = F(-132, -14, 9); P.deck(0, -6, 22, 138, 1.5, 'Wreck Row'); P.deck(-31, -50, 44, 14, 1.15); P.deck(-31, 47, 44, 14, 1.2)
F(-86, -17, 3).deck(0, 0, 84, 18, 1.78); F(-98, 45, -3).deck(0, 0, 58, 16, 2.32)
E_ = F(147, -36, -7); E_.deck(0, 0, 62, 118, 1.35, 'Salvage Pier')
H = F(112, 72, 6); H.deck(0, 0, 96, 76, 2.25, 'Old Warehouse'); F(49.5, 62, -4).deck(0, 0, 40, 20, 2.75); F(138, 30, 2).deck(0, 0, 20, 34, 1.8)
D = F(-6, 131, 3); D.deck(0, 0, 132, 18, 1.4, 'Fishermen\'s Walk'); F(-42, 109, 0).deck(0, 0, 14, 36, 2.35); F(14, 109, -3).deck(0, 0, 14, 36, 2.4); F(70, 115, 22).deck(0, 0, 34, 14, 1.85)
# jembatan ke pulau kecil
F(-88, 84, 5).deck(0, 0, 32, 14, 2.4); F(-88, 84, 5).ramp(-18.5, 0, 12, 5.4, 0, 2.4, '+a')
P.ramp(0, -77.4, 16, 5, 0, 1.5, '+b'); P.ramp(0, 65.4, 16, 5, 0, 1.5, '-b'); E_.ramp(-4, -61.6, 16, 5, 0, 1.35, '+b')
# ---------- tangga air: tiap arah datang bisa dinaiki dari laut
for f, a, b, t, to in ((P, -53, -50, 1.15, '+a'), (P, -53, 47, 1.2, '+a'), (P, -11, 22, 1.5, '+a'), (P, -11, -26, 1.5, '+a'), (B, -44, -52.6, 2.2, '+b'), (B, 6, -52.6, 2.2, '+b'), (B, 60, -52.6, 2.2, '+b'), (E_, 31, -36, 1.35, '-a'), (E_, 31, 4, 1.35, '-a'), (E_, 31, 44, 1.35, '-a'),
        (H, 48, -14, 2.25, '-a'), (H, 48, 22, 2.25, '-a'), (H, 30, 38, 2.25, '-b'), (H, -8, 38, 2.25, '-b'), (D, -52, 9, 1.4, '-b'), (D, -14, 9, 1.4, '-b'), (D, 26, 9, 1.4, '-b'), (D, 58, 9, 1.4, '-b'), (F(-44, 10, 0), 9, 4, 2.55, '-a'), (D, -66, 0, 1.4, '+a')): f.stage(a, b, t, to)
# ---------- bangunan. Dinding = HouseWall, atap = ShedRoof (bukan pijakan)
def house(f, a, b, w, d, base, h, gaps, roof, rise, half=1.):   # gaps[sisi] = (tengah, lebar) bukaan; half = bagian atap yang masih utuh
    t = 1.2
    for s_, (ln, off) in {'-b': (w, -d / 2), '+b': (w, d / 2), '-a': (d - 2 * t, -w / 2), '+a': (d - 2 * t, w / 2)}.items():
        cuts = [(-ln / 2, ln / 2)]
        for c, g in gaps.get(s_, ()): cuts = [q for p0, p1 in cuts for q in ((p0, min(p1, c - g / 2)), (max(p0, c + g / 2), p1)) if q[1] - q[0] > .4]
        for p0, p1 in cuts:
            m, l = (p0 + p1) / 2, p1 - p0; o = off - math.copysign(t / 2, off); f.box('HouseWall', *((a + m, b + o, l, t) if s_[1] == 'b' else (a + o, b + m, t, l)), base + h, base - .4, 'Trunk')
    if roof:
        ww = w * half + 3; aa = a - w * (1 - half) / 2 - (0 if half == 1 else .5)
        for g in (-1, 1): x, z = f.at(aa, b + g * (d / 4 + .8)); I.add('ShedRoof', (ww, rise, d / 2 + 1.6), (x, base + h, z), 'Ramp', f.y + (0 if g < 0 else 180), 'CanvasDark')
house(H, 10, 6, 56, 38, 2.25, 13, {'-b': ((-4, 16),), '-a': ((0, 13),), '+b': ((14, 14),), '+a': ((8, 22),)}, True, 9, .64)
for a in (-8, 10, 28): 
    for b in (-6, 18): H.box('Post', a, b, 1.8, 1.8, 15.2, 2, 'Trunk')
O = F(-141, 101, -7); house(O, 0, 0, 24, 18, 3.0, 9.6, {'+a': ((0, 8),), '-b': ((-5, 7),)}, True, 7)
house(D, -34, -1.5, 16, 12, 1.4, 8.6, {'+b': ((0, 8),), '-b': ((3, 6),)}, True, 5); house(D, 40, -1.5, 18, 12, 1.4, 8.6, {'+b': ((-2, 9),), '-a': ((0, 6),)}, True, 5)
# ---------- bangkai kapal & tumpukan hasil panen (tidak dipijak: NoStand)
P.box('Hull', -33, -2, 20, 66, 11, -14, 'Hull', 'Stripped Brigantine'); F(-13, 8, 12).box('Hull', 0, 0, 13, 20, 6, -14, 'Hull')
E_.box('Hull', 12, -30, 16, 44, 14.5, 1.2, 'Hull', 'Keel Rack')
for x, z, y, w, d, t in ((-86, 15, 74, 16, 36, 9), (58, -132, -72, 17, 46, 9), (41, 92, 24, 11, 19, 6), (150, 134, 48, 16, 44, 9), (-70, 146, -62, 12, 24, 6)): F(x, z, y).box('Hull', 0, 0, w, d, t, -14, 'Hull')   # urutannya sama dengan WRECKS di source/harbor_docks.py
def pile(f, a, b, w, d, h, kind, yaw=0): x, z = f.at(a, b); y = max(I.surface(r, x, z) for r in I.solid() if I.inside(x, z, r) and r['Name'] in ('Dock', 'Quay', 'Shore', 'Terrace')); r = f.box('Salvage', a, b, w, d, y + h, y - .4, 'Hull', None, yaw); r['Kind'] = kind; return r
PILES = [pile(*q) for q in ((E_, -18, -44, 22, 9, 5.4, 'spars', 4), (E_, 14, 10, 20, 8, 5.2, 'spars', 88), (E_, -13, -21, 10, 12, 5.2, 'cannons', 0), (E_, 18, 42, 14, 10, 5.4, 'sails', -8), (E_, -18, 38, 12, 9, 6., 'wheels', 6), (E_, -15, 12, 9, 9, 6.6, 'crates', 12),
    (B, -48, 46, 18, 8, 5.4, 'spars', -3), (B, -36, 34, 9, 8, 5.2, 'boards', 8), (B, 66, 33, 12, 9, 5.4, 'sails', 5), (B, 60, 50, 11, 6, 5.2, 'boards', -4), (B, 34, -46, 14, 8, 5.4, 'sails', 4), (B, -36, -44, 10, 9, 5.2, 'cannons', 90), (B, 70, -45, 10, 9, 6.6, 'crates', -9), (B, 101, 34, 9, 9, 6., 'wheels', 80), (B, 104, -30, 9, 16, 5.4, 'anchors', 0),
    (H, 28, -8, 11, 9, 6.6, 'crates', 0), (H, -10, 19, 13, 7, 5.4, 'sails', 0), (H, 29, 18, 8, 9, 5.2, 'cannons', 0), (H, -36, -26, 14, 8, 5.4, 'boards', 10), (H, -34, 26, 10, 9, 6.6, 'crates', -12), (H, 40, -28, 10, 10, 6., 'anchors', 20),
    (Q, -44, -26, 10, 9, 6.6, 'crates', 14), (Q, 44, 26, 10, 9, 6.6, 'crates', -10), (Q, 42, -28, 12, 7, 5.2, 'boards', 40), (Q, -44, 28, 12, 8, 5.4, 'sails', -40), (P, 5, -44, 9, 12, 5.2, 'boards', 90), (P, 5, 36, 9, 10, 5.4, 'anchors', 90), (P, 5, -8, 8, 8, 6.6, 'crates', 8), (D, 4, 4, 9, 7, 6., 'nets', 0), (D, -56, -4, 9, 7, 6., 'nets', 0))]
KIND = [(r['Position'], r.pop('Kind')) for r in PILES]
E_.box('Crane', -4, -8, 5, 5, 40, 1, 'Trunk', 'Harbour Crane'); B.box('Crane', 30, 40, 3.4, 3.4, 36, 1.6, 'Trunk'); H.box('Crane', -40, 4, 4, 4, 30, 2, 'Trunk')
for f, a, b, w, turn, y in ((E_, -4, -8, 5, 150, 1.35), (B, 30, 40, 3.4, 200, 2.), (H, -40, 4, 4, 20, 2.25)): f.box('Prop', a, b, 1.3 * w, 1.3 * w, y + 9, y - .2, 'Trunk', yaw=turn - f.y)   # kaki derek melebar & diputar (harbor_docks.py)
for z in (-15, -7, 1, 9, 16):   # penyangga Keel Rack
    for x in (-1, 1): E_.box('Prop', 12 + x * 9.6, -30 + z, 2.8, 1.1, 6.5, 1.2, 'Trunk')
for q in json.load(open('assets/models/source/harbor_docks_solids.json')): x, y, z = q['c']; I.add('Prop', q['s'], (x, y, z), None, q['yaw'], 'Trunk')
for f, a, b in ((Q, -24, -20), (Q, 26, -20), (Q, -26, 26), (Q, 26, 28), (B, -30, 50), (B, 84, 48), (B, -20, -48), (B, 84, -46), (P, 8, 14), (P, 8, -28), (E_, 26, -14), (E_, -26, 26), (H, -42, -34), (H, 42, 34), (D, -14, -7), (D, 22, -7)):
    x, z = f.at(a, b); f.box('LampPost', a, b, 1.4, 1.4, I.height(x, z) + 10, I.height(x, z) - .4, 'Trunk')
# ---------- titik isi
bx, bz = Q.at(0, 4); I.groups['Places'] = {'Beacon': dict(Position=(round(bx, 2), 3.95, round(bz, 2))), 'Arrival': dict(Position=None)}
def spot(f, a, b, y=None): x, z = f.at(a, b); x, z = round(x, 2), round(z, 2); return (x, round(I.height(x, z) if y is None else y, 3), z)
I.groups['Places']['Arrival']['Position'] = spot(D, 20, 4)
fl, dk = wy(RM.FLOOR), wy(SH.D); sh = lambda t, b, y: spot(B, SH.z(t) * S, b, y)
I.points('Enemy', 'E', [spot(Q, *q) for q in ((-18, -8), (18, -8), (-18, 16), (18, 18), (0, -16), (0, 28))] + [spot(P, *q) for q in ((-2, -20), (2, 4), (-3, 26), (-26, 47))] + [spot(E_, *q) for q in ((-6, -28), (4, 24), (-10, 48), (18, 26))] + [spot(H, *q) for q in ((-4, 6), (18, 6), (6, -28), (18, 30))])
I.points('ShipEnemy', 'S', [sh(.17, -8, fl), sh(.27, 8, fl), sh(.46, 14, fl), sh(.60, -12, fl), sh(.72, 5, fl), sh(.80, -6, fl), sh(.24, -9, dk), sh(.33, 10, dk), sh(.42, -15, dk), sh(.90, 10, dk)])
I.points('ShipBoss', 'B', [sh(.79, 0, dk)]); I.points('ShipLoot', 'L', [sh(.84, -9, fl), sh(.84, 9, fl), sh(.80, 0, fl), sh(.70, -8, fl), sh(.70, 8, fl), sh(.92, -9, dk), sh(.92, 10, dk)])
I.points('Tool', 'T', [spot(H, 24, 6), spot(H, 2, 20), spot(E_, 24, -48), spot(P, -48, -50), spot(D, -34, -2.5), sh(.13, 10, fl), spot(O, 1, -5), spot(B, 24, 34, 17.4)])
I.points('Container', 'C', [spot(f, a, b) for f, a, b in ((Q, -36, -8), (Q, 36, 8), (Q, -14, 32), (B, -52, 32), (B, 44, 32), (B, 0, -44), (B, 52, -36), (B, 96, 8), (P, -44, 47), (P, -18, -50), (P, 5, 56), (E_, 24, -4), (E_, -26, -30), (E_, 2, 52), (H, -22, 30), (H, -2, -10), (H, 32, 30), (D, 40, -2), (D, -44, 4), (O, 6, -5))])
I.points('Mark', 'M', [(x, round(I.height(x, z), 3), z) for x, z in ((-108, -104), (-154, -106), (-108, 118), (-164, 101), (114, -120), (158, -118))])
I.points('Guard', 'G', [spot(O, -4, -1)]); I.points('FogSpawn', 'F', [spot(f, a, b) for f, a, b in ((B, -24, 38), (B, 80, 38), (P, 2, 48), (F(-98, 45, -3), 0, 0), (F(49, 62, -4), 8, 0), (H, -40, -12), (D, -40, 7), (D, 22, 6))])
# ---------- tanaman tropis hanya di tanah alami
for x, z, h in ((-122, -98, .95), (-148, -104, 1.1), (-112, -112, .85), (-126, 86, 1.05), (-120, 112, .95), (-150, 122, 1.1), (-166, 108, .9), (124, -128, .95), (150, -113, 1.05), (112, -128, .85)):
    if I.height(x, z) > -.2: I.plant('AO_PalmTall' if h > 1 else 'AO_PalmTwin', x, z, h)
for x, z, r, n in ((-131, -104, 12, 6), (-145, -112, 8, 4), (-118, -110, 7, 4), (-124, 94, 9, 5), (-150, 86, 8, 4), (-142, 114, 9, 5), (-122, 106, 7, 4), (132, -118, 9, 5), (142, -118, 7, 4)): I.cluster(x, z, r, n)
KEEP = [b for b in I.blocks if b['Name'] in ('HouseWall', 'Peak')]; I.decor[:] = [d for d in I.decor if not any(I.inside(d['Position'][0], d['Position'][2], b, 1.6) for b in KEEP) and not I.inside(d['Position'][0], d['Position'][2], dict(Position=(O.x, 0, O.z), Size=(24, 1, 18), Yaw=O.y), 2)]
# ---------- pemeriksaan
def report():
    bad = []; G = I.grid(); walk = lambda a, b, q: -3.9 < b < 90 and abs(b - a) <= 1.05 * q
    def near(p): i, j = round(p[0] / 2), round(p[2] / 2); return min(((i + u, j + v, h) for u in (-1, 0, 1) for v in (-1, 0, 1) for h in G.get((i + u, j + v), ())), key=lambda c: abs(c[2] - p[1]) * 4 + abs(c[0] - p[0] / 2) + abs(c[1] - p[2] / 2))
    far = flood(G, near((bx, 3.95, bz)), walk, True); sec = lambda p: far.get(near(p), 1e9) / 16
    for g, items in I.groups.items():
        for k, v in items.items():
            p = v['Position']; c = near(p)
            if abs(c[2] - p[1]) > .8: bad.append(f'{g}.{k} {p}: lantai terdekat {c[2]}')
            elif sec(p) > 60: bad.append(f'{g}.{k} {p}: tidak terjangkau dari Beacon')
    print('ke Beacon (detik):', ' '.join(f'{g}{k[1:]}={sec(v["Position"]):.0f}' for g in ('Tool', 'Container', 'Guard', 'Enemy', 'FogSpawn', 'ShipEnemy', 'ShipBoss', 'ShipLoot', 'Mark') for k, v in I.groups[g].items()))
    flat = [r for r in I.blocks if not r.get('Shape')]; walkable = ('Dock', 'Quay', 'Stage', 'Dais', 'Loft', 'Shore', 'Terrace', 'ShipDeck', 'ShipHold')
    for i, a in enumerate(flat):
        for b in flat[i + 1:]:
            if a['Name'] not in walkable or b['Name'] not in walkable or (a.get('Tone') == b.get('Tone') == 'Sand') or a['Name'][:4] == b['Name'][:4] == 'Ship': continue
            if abs(a['Position'][1] + a['Size'][1] - b['Position'][1] - b['Size'][1]) < .1 and I.overlap(a, b): bad.append(f"sebidang {a['Name']} {a['Position']} & {b['Name']} {b['Position']}")
    lost = I.lost(G, near(I.groups['Places']['Arrival']['Position']), ('Peak', 'Hull', 'HullWall', 'Salvage', 'HouseWall', 'Crane', 'LampPost', 'Mast', 'ShipRail', 'ShipWall', 'ShipProp', 'Post', 'Prop')); bad += lost
    H_ = I.floor(); hh = lambda x, z: H_[min(max(int(round(x + H_.shape[0] // 2)), 0), H_.shape[0] - 1), min(max(int(round(z + H_.shape[1] // 2)), 0), H_.shape[1] - 1)]; row = []; seen = 0
    for k in range(12):
        easy = n = wall = 0; best = 1e9
        for t in range(-6, 7):
            q = math.radians(30 * k + t * 30 / 13); dx, dz = math.sin(q), -math.cos(q); r = 300
            while r > 30 and hh(dx * r, dz * r) < -50: r -= .5
            n += 1; e = [hh(dx * (r - u), dz * (r - u)) for u in range(0, 45)]; easy += any(-50 < v <= -.9 or v == 0 for v in e[:22]); wall += any(v > 8 for v in e)
            for u in range(0, 24, 2): c = (round(dx * (r - u) / 2), round(dz * (r - u) / 2)); best = min([best] + [far.get((*c, h), 1e9) / 16 for h in G.get(c, ())])
        q = math.radians(30 * k); ex, ez = math.sin(q) * 280, -math.cos(q) * 280; ok = all(hh(ex + (bx - ex) * i / 200, ez + (bz - ez) * i / 200) <= 12 + (3.95 + 20 - 12) * i / 200 for i in range(1, 188)); seen += ok
        row.append(f'{30 * k}: naik {easy / n:.0%} dinding {wall / n:.0%} {best:.0f}dtk {"lihat" if ok else "-"}')
    print(' | '.join(row)); print('Beacon terlihat dari', seen, 'arah; balok', len(I.blocks), 'tanaman', len(I.decor))
    dist = [math.dist(a['Position'], b['Position']) for a in list(I.groups['Enemy'].values())[:6] for b in list(I.groups['Enemy'].values())[6:]]; print('kelompok monolith ke kelompok lain (min stud)', round(min(dist)))
    print('\n'.join(map(str, bad)) or 'BERSIH'); return bad
if __name__ == '__main__':
    bad = report()
    if '--map' in sys.argv: I.open = ('ShipDeck', 'Loft', 'ShipRail', 'ShipWall', 'Mast'); I.draw(sys.argv[sys.argv.index('--map') + 1], 20)
    if not bad and '--write' in sys.argv or '--force' in sys.argv: I.write('AbandonedHarbor'); json.dump(KIND, open('assets/models/source/harbor_piles.json', 'w'))
