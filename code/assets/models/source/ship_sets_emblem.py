# Garis lambang layar yang menyala, dipakai bersama gambar kain (ship_sets_flags.py) & mesh Glow (ship_sets_sail.py). Koordinat lambang: x -1..1, y -1..1 (atas +).
import math
def _ray(t, a, b, w): d = (math.sin(t), math.cos(t) * 1.05); n = (math.cos(t), -math.sin(t) * 1.05); o = lambda r, q: (d[0] * r + n[0] * q, d[1] * r + n[1] * q + .0); return [o(a, -w * .5), o(a + (b - a) * .22, -w), o(b, 0), o(a + (b - a) * .22, w), o(a, w * .5)]
LANTERN_RAYS = [_ray(math.pi * i / 8, .76 if i == 0 else .50 if i % 2 else .53, .98 if i == 0 else .70 if i % 2 else .92, .022 if i % 2 else .030) for i in range(16)]   # panjang-pendek berselang, simetris; yang di atas mulai di luar gantungan
LANTERN_FLAME = [(0, .155), (.035, .08), (.085, .0), (.098, -.085), (.07, -.165), (0, -.205), (-.07, -.165), (-.098, -.085), (-.075, -.01), (-.03, .05)]
BULL_EYES = [[(s * x, y) for x, y in ((.07, .035), (.13, .088), (.20, .108), (.19, .065), (.145, .030), (.095, .018))] for s in (-1, 1)]
BULL_CRACKS = [[(.02, .43), (.055, .33), (-.02, .25), (.03, .13), (-.025, .0), (.02, -.12), (-.01, -.22)], [(-.02, .25), (-.09, .30), (-.12, .26)], [(.03, .13), (.075, .145)], [(-.025, .0), (-.07, -.05), (-.06, -.13)],
               [(.33, .30), (.41, .255), (.47, .32), (.56, .285), (.63, .36)], [(-.30, .25), (-.38, .32), (-.46, .265), (-.54, .33), (-.66, .32)], [(.72, .42), (.78, .53), (.76, .60), (.83, .68)], [(-.74, .47), (-.80, .56), (-.77, .66), (-.825, .74)]]
