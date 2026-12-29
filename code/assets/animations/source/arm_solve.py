# Lengan R15 dihitung banyak sekaligus (numpy): arm() = bahu & pergelangan -> putaran lengan; inside() = tembus terdalam. Sumbu Blender (kanan, depan, atas).
# Dipakai stage/led.py dan soft_hands.py.
import numpy as np
_u = (-1, 0, 1); PTS = np.array([(a, b, c) for a in _u for b in _u for c in _u if (a, b, c) != (0, 0, 0)], float)
A1, B1, OFF = .774, .807, .501   # siku & pergelangan di bidang engsel; bahu .501 di sampingnya (r15.py)
def inside(P, C, R, h): q = np.abs(np.einsum('nki,nij->nkj', P - C[:, None], R)); return np.clip((h - q).min(2).max(1), 0, None)   # tembus terdalam (N,)
def box(C, R, h): return C[:, None] + np.einsum('nij,kj->nki', R, PTS * h)
def fold(a, b): return np.degrees(np.arccos(np.clip((a * b).sum(1), -1, 1)))
def arm(S_, W, phi, x):   # -> putaran lengan atas & bawah, siku, kelebihan jarak
    d = W - S_; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; u = d / L; c = np.clip(OFF * x / L, -.95, .95); up = np.array([0, 0, 1.]); e1 = np.cross(u, up); e1 /= np.linalg.norm(e1, axis=1, keepdims=True) + 1e-6; e2 = np.cross(e1, u)
    X = c * u + np.sqrt(1 - c * c) * (np.cos(phi)[:, None] * e1 + np.sin(phi)[:, None] * e2); p = d - (d * X).sum(1, keepdims=True) * X; n = np.linalg.norm(p, axis=1); far = np.clip(n - .998 * (A1 + B1), 0, None) + .4 * np.clip(n - .93 * (A1 + B1), 0, None); m = np.minimum(n, .998 * (A1 + B1))
    cb = np.clip((m * m - A1 * A1 - B1 * B1) / (2 * A1 * B1), -.75, 1); sb = np.sqrt(1 - cb * cb); a, b = (A1 + B1 * cb)[:, None], (B1 * sb)[:, None]; k = np.sqrt(a * a + b * b); ph = p / n[:, None]; r = np.cross(X, ph)
    Up = (-a * ph + b * r) / k; Bk = np.cross(X, Up); U = np.stack([X, -Bk, Up], 2); E = S_ + OFF * x * X - A1 * Up; lo = W - E; lu = -lo / (np.linalg.norm(lo, axis=1, keepdims=True) + 1e-6); L_ = np.stack([X, -np.cross(X, lu), lu], 2)
    return U, L_, E, far + np.clip(np.abs(n) * 0 + (.62 - n), 0, None)
