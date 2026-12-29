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
# Bahu yang digeser sedikit dari badan (ide user 2026-12-23, lazim di game Roblox lain): lengan tidak masuk ke torso. Tidak disimpan terpisah,
# dibaca dari letak lengan atas terhadap sendinya. Klip tanpa geseran = 0.
SHOULDER = {s + 'UpperArm': (np.array([.972 * x, .598, 0]), np.array([-.501 * x, .419, 0])) for s, x in (('Left', -1), ('Right', 1))}   # = r15.J
HIP = {s + 'UpperLeg': (np.array([.498 * x, -.2, 0]), np.array([0, .471, 0])) for s, x in (('Left', -1), ('Right', 1))}   # pangkal kaki juga boleh lepas (user 2026-12-24)
def doll():
    from r15 import SIZE   # butuh scipy, yang tidak ada di Python Blender (di sana ukuran badan selalu dikirim)
    return SIZE
LOOSE = {**SHOULDER, **HIP}; HOLDER = {n: 'UpperTorso' if n in SHOULDER else 'LowerTorso' for n in LOOSE}
def detach(W, n):   # W = {bagian: (putar, pusat)} -> geseran pangkal lengan / kaki di ruang dada / pinggul (stud)
    a, b = LOOSE[n]; U, A = W[HOLDER[n]], W[n]; o = U[0].T @ (A[1] + A[0] @ b - U[1]) - a; return o if np.abs(o).max() > .004 else np.zeros(3)
def handle(W, name):   # senjata di sendi sendiri (soft_hands.py): isi Motor6D Handle, C0 = Grip
    from weapons import GRIP, tool_of
    g = np.array(GRIP[tool_of(name)]); H, V = W['RightHand'], W['Weapon']; r = H[0].T @ V[0]; return r, r @ g + H[0].T @ (V[1] - H[1]) - g
def save(name, F, loop, only=None, prio=None, size=None, soft=None):   # .json (untuk lembar cek) + .rbxmx (untuk diunggah). only = sendi yang digerakkan
    if only is None: put(f'{HERE}/../{name}.json', json.dumps(dict(name=name, fps=FPS, size=size or doll(), **(dict(soft=[round(float(x), 4) for x in soft]) if soft else {}), frames=[dict(t=f['t'], two=round(f.get('two', 0), 3), pelvis=[float(x) for x in f['pelvis']], W={n: [[round(float(x), 4) for x in (*w[0][k], w[1][k])] for k in range(3)] for n, w in f['W'].items()}) for f in F])))
    from weapons import FREE, tool_of
    uid = 0; loose = tool_of(name) in FREE   # FreeWeapon: hanya senjata bersendi sendiri yang punya Pose Handle
    def item(cls, props, kids=''): nonlocal uid; uid += 1; return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'
    def pose(f, n):
        if n == 'Handle': m, p = handle(f['W'], name); m = m.ravel(); on = only is None or n in only
        else: m = None
        if m is None: on = n != 'HumanoidRootPart' and (only is None or n in only); m = (f['T'][n] if on else np.eye(3)).ravel(); p = f['pelvis'] if on and n == 'LowerTorso' else detach(f['W'], n) if on and n in LOOSE else (0, 0, 0)
        cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
        return item('Pose', f'<string name="Name">{n}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token><token name="EasingDirection">0</token><float name="Weight">{int(on)}</float>', ''.join(pose(f, k) for k in KIDS.get(n, []) + (['Handle'] if n == 'RightHand' and 'Weapon' in f['W'] and loose else [])))
    gap = 2 if not loop or F[-1]['t'] < 1 else 6; keep = [f for i, f in enumerate(F) if not loop or i % gap == 0 or i == len(F) - 1]   # serangan: semua bingkai (dulu 30 per detik, geraknya bertangga)
    seq = item('KeyframeSequence', f'<string name="Name">{name}</string><bool name="Loop">{str(loop).lower()}</bool><token name="Priority">{prio or (2 if loop else 4)}</token>', ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep))
    put(f'{HERE}/../{name}.rbxmx', f'<roblox version="4">{seq}</roblox>')
