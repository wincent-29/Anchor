# Apakah senjata yang dibawa menutupi titik bidik (tengah layar)? Dihitung dari kamera pemain asli (Play, shiftlock, jarak bawaan) di badan avatar.
# python aim_clear.py CaptainsGreatswordIdle [Klip ...]   -> jarak terdekat senjata ke tengah layar (piksel dari tinggi 653) di semua bingkai; di bawah 6 = menutupi
import json, os, sys
import numpy as np
from pose_check import points, TOOLS
from rigs import retarget, HIP_Y
HERE = os.path.dirname(os.path.abspath(__file__)); CAM = np.array([1.75, 5.025, 11.996]); PITCH = np.radians(-15); FOV, H = 70, 653   # letak kamera terhadap HumanoidRootPart
def screen(p):   # titik dunia (klip) -> piksel dari tengah layar (kanan, atas), dan kedalaman
    q = p - np.array([0, HIP_Y, 0]) - CAM; c, s = np.cos(PITCH), np.sin(PITCH); d = -q[:, 2] * c + q[:, 1] * s; up = q[:, 1] * c + q[:, 2] * s; f = H / 2 / np.tan(np.radians(FOV / 2)); return np.c_[q[:, 0], up] / d[:, None] * f, d
def clear(name):
    tool = next(t for t in TOOLS if name.startswith(t)); d = retarget(json.load(open(f'{HERE}/../{name}.json'))); P = points(tool); best = (9e9, 0)
    for f in d['frames'][::3]:
        M = np.array(f['W']['RightHand']); s, _ = screen(P @ M[:, :3].T + M[:, 3]); best = min(best, (float(np.linalg.norm(s, axis=1).min()), f['t'])); 
        if f is d['frames'][0]: tip = s[P[:, 2].argmin()]
    return best, tip
if __name__ == '__main__':
    for n in sys.argv[1:]: (m, t), tip = clear(n); print('LULUS' if m >= 6 else 'GAGAL', n, f'{m:.0f} px @{t:.2f}; ujung bilah {tip.round()}')
