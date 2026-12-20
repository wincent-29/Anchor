# JSON animasi -> KeyframeSequence (.rbxmx) untuk diunggah lewat Open Cloud (assetType "Animation").
# Pakai: python to_rbxmx.py <json> <out.rbxmx>. 60 fps di sekitar tebasan, 30 fps di bagian lambat. Dash digerakkan kode, bukan animasi.
import json, sys
from scipy.spatial.transform import Rotation as R

d = json.load(open(sys.argv[1])); B = d['beats']; uid = 0
KIDS = {'HumanoidRootPart': ['LowerTorso'], 'LowerTorso': ['UpperTorso', 'LeftUpperLeg', 'RightUpperLeg'], 'UpperTorso': ['Head', 'LeftUpperArm', 'RightUpperArm']}
for s in ('Left', 'Right'):
    KIDS.update({s + 'UpperArm': [s + 'LowerArm'], s + 'LowerArm': [s + 'Hand'], s + 'UpperLeg': [s + 'LowerLeg'], s + 'LowerLeg': [s + 'Foot']})

def item(cls, props, kids=''):
    global uid; uid += 1
    return f'<Item class="{cls}" referent="R{uid}"><Properties>{props}</Properties>{kids}</Item>'

def pose(fr, part):
    root = part == 'HumanoidRootPart'
    m = R.from_quat(fr['T'][part] if not root else [0, 0, 0, 1]).as_matrix().ravel(); p = fr['pelvis'] if part == 'LowerTorso' else (0, 0, 0)
    cf = ''.join(f'<{k}>{v:.5f}</{k}>' for k, v in zip(('X', 'Y', 'Z', *(f'R{i}{j}' for i in range(3) for j in range(3))), (*p, *m)))
    return item('Pose', f'<string name="Name">{part}</string><CoordinateFrame name="CFrame">{cf}</CoordinateFrame><token name="EasingStyle">0</token>'
                f'<token name="EasingDirection">0</token><float name="Weight">{0 if root else 1}</float>', ''.join(pose(fr, k) for k in KIDS.get(part, [])))

lo, hi = d.get('fast') or (B['Charged'], B['Recover'])
keep = [f for i, f in enumerate(d['frames']) if i % 2 == 0 or lo - .02 <= f['t'] <= hi + .02 or i == len(d['frames']) - 1]
frames = ''.join(item('Keyframe', f'<string name="Name">Keyframe</string><float name="Time">{f["t"]:.5f}</float>', pose(f, 'HumanoidRootPart')) for f in keep)
seq = item('KeyframeSequence', f'<string name="Name">{d.get("name", "CutlassSlashDash")}</string><bool name="Loop">false</bool><token name="Priority">4</token>', frames)
open(sys.argv[2], 'w').write(f'<roblox version="4">{seq}</roblox>'); print(len(keep), 'keyframe')
