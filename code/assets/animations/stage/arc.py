# Ayunan MELENGKUNG mengikuti badan (user 2026-12-24): tiap pose punya bidang ayunannya sendiri, dari arah pose sebelum & sesudahnya, jadi mata bilah selalu menghadap jalur lengkungnya.
from build import way
def arc(k, keys):   # keys = [(bingkai, tangan kanan di ruang dada, (yaw + = kiri, pitch + = naik))]; pakai pose rapat (<= 65 derajat) di bagian yang cepat
    D = [way(*d) for _, _, d in keys]; f = [q[0] for q in keys]; sp = [D[i].angle(D[i + 1]) / (f[i + 1] - f[i]) for i in range(len(D) - 1)]; top = max(sp); fast = [i for i, v in enumerate(sp) if v > .3 * top]; a, b = fast[0], fast[-1] + 1
    N = {i: D[max(i - 1, a)].cross(D[min(i + 1, b)]).normalized() for i in range(a, b + 1)}
    for i, (t, hand, d) in enumerate(keys): k.weapon(t, hand, d, plane=N[min(max(i, a), b)])
