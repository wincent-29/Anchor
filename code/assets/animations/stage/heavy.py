# Pose bersama combo dua tangan cepat (Boarding Axe): satu fungsi `pose` = badan + senjata + siku pada satu bingkai. Badan ditulis `lead` bingkai lebih awal.
# Lengan & bahu yang lepas dicari led.py (k.loose dipanggil paling akhir di tiap klip).
from build import way
from stance import TALL, YAW
OUT, L_IN = (2.4, -.3, -1.0), (-1.8, .8, -1.4)
CROSS, L_OUT = (2.2, .6, -1.6), (-2.2, .2, -1.4)   # senjata di sisi kiri
HIGH, L_HIGH = (2.2, .8, .2), (-2.2, .8, .2)       # senjata di atas kepala
def body(k, f, hips, chest, low=-.12, fwd=0, lead=1):
    b = max(0, f - lead); k.body('HIPS', max(0, b - lead // 2), (0, hips, 0), (0, fwd, low)); k.body('CHEST', b, chest); k.body('HEAD', f, (0, 0, 0))
def pose(k, f, hips, chest, hand, d, elbows=(OUT, L_IN), edge=None, plane=None, grip=.75, **kw):
    body(k, f, hips, chest, **kw); k.weapon(f, hand, d, edge=edge, plane=plane); k.grip(f, grip); k.elbow('R', f, elbows[0]); k.elbow('L', f, elbows[1])
def along(*dirs):   # mata senjata menghadap arah geraknya sendiri
    y = [way(*d) for d in dirs]; return [y[min(i + 1, len(y) - 1)] - y[max(i - 1, 0)] for i in range(len(y))]
def enter(k):   # diam -> kuda-kuda tegak, dua langkah kecil
    (a, b), (c, d) = TALL; k.foot('L', 2, (-.5, .42, .1), 8); k.foot('L', 6, (a, b, 0), 8); k.foot('R', 4, (.58, -.42, .08), -28); k.foot('R', 9, (c, d, 0), YAW['R'])
def hold(k, *frames):
    (a, b), (c, d) = TALL
    for f in frames: k.foot('L', f, (a, b, 0), 8); k.foot('R', f, (c, d, 0), YAW['R'])
def leave(k, a, end):   # kuda-kuda -> diam, satu kaki per waktu
    (x, y), (c, d) = TALL; k.foot('L', a, (x, y, 0), 8); k.foot('R', a + 5, (c, d, 0), YAW['R']); k.foot('L', a + 5, (-.5, .42, .09), 8); k.foot('L', a + 10, (-.48, .28, 0), 6); k.foot('R', a + 10, (.58, -.42, .09), -28); k.rest(end)
