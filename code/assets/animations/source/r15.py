# Rig R15 bawaan Roblox (ukuran & sendi dibaca dari Studio 2026-12-20) + IK tangan/kaki. Sumbu Roblox: Y atas, -Z depan, 1 unit = 1 stud.
# World part1 = World part0 * C0 * T * C1^-1; T = isi Pose.CFrame di KeyframeSequence.
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R

HIP_Y = 3.192  # tinggi pusat HumanoidRootPart dari tanah
SIZE = dict(Head=(1.159, 1.182, 1.161), UpperTorso=(1.943, 1.698, 1.004), LowerTorso=(1.991, .401, 1.004))
for s in ('Left', 'Right'):
    SIZE.update({s + 'UpperArm': (1.001, 1.242, 1.002), s + 'LowerArm': (1.001, 1.118, 1.002), s + 'Hand': (.984, .316, 1.028),
                 s + 'UpperLeg': (.993, 1.363, .973), s + 'LowerLeg': (.993, 1.301, .973), s + 'Foot': (1.009, .312, 1.001)})
J = [('LowerTorso', 'HumanoidRootPart', (0, -1, 0), (0, -.2, 0)), ('UpperTorso', 'LowerTorso', (0, .2, 0), (0, -.849, 0)),
     ('Head', 'UpperTorso', (0, .849, 0), (0, -.576, 0))]
for s, x in (('Left', -1), ('Right', 1)):
    J += [(s + 'UpperArm', 'UpperTorso', (.972 * x, .598, 0), (-.501 * x, .419, 0)), (s + 'LowerArm', s + 'UpperArm', (0, -.355, 0), (0, .275, 0)),
          (s + 'Hand', s + 'LowerArm', (0, -.532, 0), (0, .132, 0)), (s + 'UpperLeg', 'LowerTorso', (.498 * x, -.2, 0), (0, .471, 0)),
          (s + 'LowerLeg', s + 'UpperLeg', (0, -.449, 0), (0, .413, 0)), (s + 'Foot', s + 'LowerLeg', (0, -.596, 0), (0, .106, 0))]
J = {n: (p, np.array(a, float), np.array(b, float)) for n, p, a, b in J}
GRIP = np.array([0, -.158, 0])  # RightGripAttachment; bilah menunjuk ke -Z tangan

def step(parent, name, rot, off=np.zeros(3)):  # parent = (Rot 3x3, pos)
    _, c0, c1 = J[name]; r = parent[0] @ rot
    return r, parent[1] + parent[0] @ (c0 + off) - r @ c1

rv = lambda v: R.from_rotvec(v).as_matrix()
eul = lambda p, y, r: R.from_euler('YXZ', [y, p, r], degrees=True).as_matrix()

def solve_arm(torso, side, hand, blade, guess):
    x = 1 if side == 'Right' else -1
    rest = np.array([0, 0, .25 * x, .35, 0, 0, 0])
    def chain(q):
        ua = step(torso, side + 'UpperArm', rv(q[:3])); la = step(ua, side + 'LowerArm', rv([q[3], 0, 0])); h = step(la, side + 'Hand', rv(q[4:]))
        return ua, la, h
    def err(q):
        ua, la, h = chain(q); g = h[1] + h[0] @ GRIP
        e = [(g - hand) * 4]
        if blade is not None: e.append((-h[0][:, 2] - blade) * 2.5)
        e.append([min(q[3], 0) * 6, max(q[3] - 2.4, 0) * 6])                       # siku hanya menekuk ke depan
        e.append((ua[1][0] * 0 + min((torso[0].T @ (la[1] - torso[1]))[0] * x - .75, 0)) * np.ones(1) * 3)  # siku tidak menembus badan
        e.append((q - rest) * np.array([.1, .12, .12, .05, .22, .22, .22])); e.append((q - guess) * .06)
        return np.concatenate([np.atleast_1d(v) for v in e])
    q = least_squares(err, guess, max_nfev=200).x
    return q, chain(q), np.linalg.norm(chain(q)[2][1] + chain(q)[2][0] @ GRIP - hand)

def solve_leg(pelvis, side, ankle, footrot, pole):
    _, c0, _ = J[side + 'UpperLeg']; hip = pelvis[1] + pelvis[0] @ c0; a, b = .92, 1.009
    d = ankle - hip; L = np.linalg.norm(d); miss = max(L - (a + b) * .999, 0); L = min(L, (a + b) * .999); u = d / np.linalg.norm(d)
    f = pole - u * (pole @ u); f /= np.linalg.norm(f); c = (a * a + L * L - b * b) / (2 * a * L); knee = hip + u * a * c + f * a * np.sqrt(max(1 - c * c, 0))
    foot = hip + u * L
    def frame(top, bot):
        y = (top - bot) / np.linalg.norm(top - bot); z = -(pole - y * (pole @ y)); z /= np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1)
    ul = frame(hip, knee); ll = frame(knee, foot)
    U = step(pelvis, side + 'UpperLeg', pelvis[0].T @ ul); Lw = step(U, side + 'LowerLeg', ul.T @ ll); F = step(Lw, side + 'Foot', ll.T @ footrot)
    return (pelvis[0].T @ ul, ul.T @ ll, ll.T @ footrot), (U, Lw, F), miss
