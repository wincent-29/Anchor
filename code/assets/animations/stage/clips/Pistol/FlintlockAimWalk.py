# Membidik sambil MELANGKAH: pinggul lurus (kakinya klip jalan), dada menyamping 50 derajat, lengan lurus. Yang diunggah hanya badan atas (tool_clips.py).
from one_hand import stand
from pistol import pose
TOOL, END, HOME = 'Flintlock', 192, 'CutlassIdle'
EXTRA = 0
BEATS = {}

def motion(k):
    k.left_free(0, 1)
    for f, b in ((0, 0), (48, 1), (96, 0), (144, -1), (192, 0)):
        stand(k, f, False); pose(k, f, 0, 50, (.95, 2.3, .6 + .012 * b), (0, 0), (-1.42, .1, -1.15 + .015 * b), (2.0, -.3, .1), (-2.1, -.7, -.4), lean=(.6 * b, -2), low=-.05)
