# Ruang & kolisi kapal andalan Abandoned Harbor: satu sumber untuk mesh (harbor_flagship.py) dan denah pulau (tools/island_abandoned_harbor.py).
# Angka = satuan kapal d4 (skeleton_ship_shape SPEC['M']): y = 0 garis air, haluan = -z; dikali S menjadi stud dunia.
import sys, types
try: import mathutils
except ImportError: sys.modules['mathutils'] = types.SimpleNamespace(Vector=tuple)   # denah dijalankan tanpa Blender
import skeleton_ship_shape as SH
SH.legacy()   # ukuran d4 rev 3; kapal musuh d4 sudah dilebarkan
S = 1.5
SHAPE = SH.Shape(**SH.SPEC['M'])
FLOOR = 2.4                                  # lantai palka
QD = SHAPE.top(.74) + 2.8                    # geladak belakang = atap kabin
PORT = ((-1, .375, .49, FLOOR, 9.5), (1, .325, .425, FLOOR, 9.5))   # lubang muat di lambung: sisi, t awal, t akhir, bawah, atas
HATCH = (-4.42, 4.42, -3., 9.9)              # lubang geladak: x0, x1, z0, z1
HSTAIR = (-3., 9.7)                          # tangga palka: z kaki, z puncak
DOOR = (5.6, 5.5)                            # pintu kabin: lebar, tinggi
CABIN_T = (.68, 1.)
STAIR_X = 9.6                                # dua tangga ke geladak belakang
QSTAIR = (6.4, 17.0)                         # z kaki, z puncak
