# Menyimpan klip: .json (diperiksa & digambar) + .rbxmx (diunggah). Dipakai pose_kit.py dan stage/build.py (Blender), jadi hanya butuh numpy.
import json, os, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 60
def put(path, text):   # tulis utuh lalu ganti nama; diulang bila berkas sedang dibaca program lain (Rojo, antivirus)
    for k in range(20):
        try: open(path + '.tmp', 'w').write(text); os.replace(path + '.tmp', path); return
        except OSError: time.sleep(.15)
    raise OSError(path)
KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s in ('Left', 'Right'): KIDS.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})
def save(name, F, loop, only=None, prio=None, size=None):   # .json (untuk lembar cek) + .rbxmx (untuk diunggah). only = sendi yang digerakkan
    if only is None: put(f'{HERE}/../{name}.json', json.dumps(dict(name=name, fps=FPS, size=size, frames=[dict(t=f['t'], two=round(f.get('two', 0), 3), pelvis=[float(x) for x in f['pelvis']], W={n: [[round(float(x), 4) for x in (*w[0][k], w[1][k])] for k in range(3)] for n, w in f['W'].items()}) for f in F])))
    uid = 0
    def item(cls, props, kids=''): nonlocal uid; uid += 1; return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(f, n):
        on = n != 'HumanoidRootPart' and (only is None or n in only); m = (f['T'][n] if on else np.eye(3)).ravel(); p = f['pelvis'] if on and n == 'LowerTorso' else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(on)}</float>', ''.join(pose(f, k) for k in KIDS.get(n, [])))
    gap = 2 if not loop or F[-1]['t'] < 1 else 6; keep = [f for i, f in enumerate(F) if i % gap == 0 or i == len(F) - 1 or not loop and .2 < f['t'] < .95]
    seq = item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{prio or (2 if loop else 4)}</token>', ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep))
    put(f'{HERE}/../{name}.rbxmx', f'<roblox version="4">{seq}</roblox>')
