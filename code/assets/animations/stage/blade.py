# Pose bersama combo Blade (Cutlass): satu fungsi `pose` = semua sendi atas pada satu bingkai. Badan ditulis `lead` bingkai lebih awal daripada senjata.
from build import way
from one_hand import free
def pose(k, f, hips, chest, head, hand, d, edge, off, elbow_r, elbow_l, low=-.1, lead=0):   # hips = putaran, chest = (tunduk, putar, miring); lead = badan lebih dulu sekian bingkai
    b = max(0, f - lead); k.body('HIPS', max(0, b - lead // 2), (0, hips, 0), (0, 0, low)); k.body('CHEST', b, chest); k.body('HEAD', f, head)
    k.weapon(f, hand, d, edge=edge if len(edge) == 3 else way(*edge)); k.elbow('R', f, elbow_r); free(k, f, off, elbow_l); k.elbow('L', f, elbow_l)
def along(*dirs):   # arah mata bilah tiap pose ayunan = arah geraknya sendiri (selisih arah sebelum & sesudahnya)
    y = [way(*d) for d in dirs]; return [y[min(i + 1, len(y) - 1)] - y[max(i - 1, 0)] for i in range(len(y))]
FRONT, BACK = ((-.6, .62, 0), 8), ((.66, -.6, 0), -34)
def enter(k):   # dari pose diam ke kuda-kuda ringan: dua langkah kecil sebelum pedang jatuh
    k.foot('L', 2, (-.54, .42, .1), 8); k.foot('L', 5, *FRONT); k.foot('R', 4, (.6, -.4, .08), -28); k.foot('R', 8, *BACK)
def hold(k, a, b):
    for f in (a, b): k.foot('L', f, *FRONT); k.foot('R', f, *BACK)
def leave(k, a, end):   # kembali ke pose diam, satu kaki per waktu
    k.foot('L', a, *FRONT); k.foot('R', a + 5, *BACK); k.foot('L', a + 5, (-.54, .42, .09), 8); k.foot('L', a + 10, (-.48, .2, 0), 8); k.foot('R', a + 10, (.6, -.4, .09), -28); k.rest(end)
