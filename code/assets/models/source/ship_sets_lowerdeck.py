# Layar & sulur haluan satu set untuk kapal berdek bawah: T = Tradewind, V = Sovereign, F / G / H = kapal ke-5 / 6 / 7. Palang, panji, & hiasannya sama dengan ship_sets_sail.py.
#   HULL=3..7 blender --background --python ship_sets_lowerdeck.py -- <folder .blend> <folder kerja berisi tex2/> <set>
# Hasil: SetLD_<set>_<T|V|F|G|H>.blend berisi Sail<k>_{Flag,Paint,Jib} (titik asal SailSlot) & Scroll<k>_Paint (titik asal FigureheadSlot). Digabung ship_sets_merge.py.
# SHIP_KITS = folder <Kapal>Kit.blend lain (bawaan: folder models); dipakai sulur untuk menempel di lambung.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ship_sets_sail import *
import ship_sets_sail as SS, ship_sets_figurehead as FH, lowerdeck_ship_shape as L
w = {3: 'T', 4: 'V', 5: 'F', 6: 'G', 7: 'H'}[L.HULL]; look = LOOK[SET]; MZ0 = L.MASTS[0][0]; at = lambda x, y, z: V((x, y - L.DECK, z - MZ0)); q = (L.W / 10.5) ** .7; f = 1.2 * q; full = {}
def cleat(z, s):   # tambatan tali: tutup pagar lambung, atau pagar atap kabin bila z di buritan
    if z > L.Z0: p = L.wall(z, L.ROOF, s, -.3); return at(p[0], L.ROOF + L.RAIL + .1, p[2])
    y = (L.railtop(z) if L.FCAB else L.main(z) + L.RAIL - L.WALL) + .1; return at(*(L.skin(z, L.main(z), s, -.3)[0], y, L.lean(z, y)) if L.FCAB else L.skin(z, y, s, -.3))
def add(k):
    for g, F in k.f.items(): full.setdefault(g, []).extend(F)
for i, (mz, mt) in enumerate(L.MASTS):
    y, h, w0, w1 = L.SAILS[i]; cz = L.CLEWS[i]
    s_ = dict(y=y + .35 - L.DECK, z=-1.27 * q, r=.5 * q, end=w0 / 2 + .6, w=(w0 / 2, w1 / 2), drop=.35, h=h, arch=1.4, belly=h * .165, top=(mt - L.DECK, .43 * q), f=f, clew=lambda s, cz=cz, mz=mz: cleat(cz, s) - V((0, 0, mz - MZ0)))
    SHIPS['LD'] = s_; k = mainsail('LD', look); EXTRA.get(SET, lambda *a: 0)(k, s_)
    for F in k.f.values(): F[:] = [([p + V((0, 0, mz - MZ0)) for p in pts], uv, sm) for pts, uv, sm in F]
    add(k)
H, B, A = [at(*p) for p in L.JIB]; z = L.JIB[2][2] - .9; mz, mt = L.MASTS[0]
add(triangle('x', look, H, B, A, [(H, at(0, mt - 4.6, mz - .4), .1), (B, B + V((0, -.55, -.6)), .13)] + [(A, cleat(z, s), .1) for s in (-1, 1)], w=q))
if L.BACK:   # back sail di buritan: bertumpu di bom, gambarnya dibalik supaya menghadap haluan
    H, B, A = [at(*p) for p in L.BACK]; mz, mt = L.MASTS[-1]; e = (B - A).normalized(); dn = V((0, -.72, 0)); aft = L.lean(L.STERN, L.TY) - .1
    k = triangle('x', look, H, B, A, [(H, at(0, mt - 8.2, mz + .45), .1), (B + e * .9, at(0, mt - 5.5, mz + .4), .1)] + [(B + dn * 1.5, at(s * 5.5, L.TY + L.RAIL + .1, aft), .1) for s in (-1, 1)], True, q * .9)
    p, r = A - e * 1.5 + dn, B + e * 1.0 + dn; d = r - p; spun(k, p, d, [(.42, 0), (.46, d.length)], look['yard'], 8, True); spun(k, r - e * .3, e, [(.46, 0), (.60, 0), (.60, .55), (.2, 1.0), (0, 1.0)], look['tip'], 8)
    for t in (.06, .5, .95): c = A.lerp(B, t) + dn - e * .12; spun(k, c, e, [(.44, 0), (.62, 0), (.62, .24), (.44, .24)], look.get('rope', 'rope'), 8)
    add(k)
k = SK('Sail' + w, 8); [k.f.setdefault(g, []).extend(F) for g, F in full.items()]; k.done()
CHECKS = [('Sail' + w,)]
if SET in FH.SCROLL: FH.scroll(w, *FH.SCROLL[SET]); CHECKS.append(('Scroll' + w,))
bpy.context.view_layer.update(); bad = sum(len(checks(c, stop=False)[0]) for c in CHECKS); print('ZFIGHT TOTAL', bad)
for o in bpy.data.objects:
    if o.type == 'MESH': print('MESH', o.name, len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/SetLD_{SET}_{w}.blend')
