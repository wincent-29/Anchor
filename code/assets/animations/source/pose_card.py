# Lembar titik cek 2 (gambar pose) berjudul: tangan sudah lurus & menyusul gagang seperti di game, badan avatar pemain, 5 sudut.
#   python pose_card.py <Klip pose> <keluaran.png> [piksel per kotak]      judul tiap pose = LABEL di stage/clips/<Archetype>/<Klip>.py
import importlib.util, json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, f'{HERE}/../stage']
import types; sys.modules.setdefault('build', types.SimpleNamespace(way=None, plane=None))   # berkas pose mengimpor build (bpy); di sini hanya datanya yang dibaca
import soft_hands as soft
from pose_views import main as views
from pose_check import depth, points
from rigs import retarget
from weapons import FREE, design, tool_of
def pierce(e, tool):   # senjata menembus badan (stud): boneka lalu avatar
    P = points(tool); out = []
    for d in (e, retarget(e)):
        W = {n: np.array(m) for n, m in d['frames'][0]['W'].items()}; H = W.get('Weapon', W['RightHand']); w = P @ H[:, :3].T + H[:, 3]
        out.append({n: round(float(v), 2) for n in W if 'Hand' not in n and n != 'Weapon' and (v := depth(w if n not in ('LeftLowerArm', 'RightLowerArm') else w[P[:, 2] < -2.6], W[n], d['size'][n])) > .06})
    return out
def card(name, out, px=230):
    from PIL import Image, ImageDraw, ImageFont
    sp = importlib.util.spec_from_file_location('klip', design(name)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); d = json.load(open(f'{HERE}/../{name}.json')); tool = tool_of(name); D = tempfile.mkdtemp(); clips = []
    for i, (key, f) in enumerate(m.BEATS.items()):
        F = [dict(d['frames'][f], t=0.)]; F[0]['W'] = {k: np.array(v) for k, v in F[0]['W'].items()}; e = dict(d, name=f'{tool}{key}', frames=F)
        if tool in FREE: e['soft'] = soft.run(tool + ('Idle' if key == 'Diam' else key), F)[0]
        F[0]['W'] = {k: np.array(v).tolist() for k, v in F[0]['W'].items()}; p = f'{D}/{tool}{key}.json'; json.dump(e, open(p, 'w')); clips.append(p); print(f'TEMBUS {key:12} boneka/avatar', *pierce(e, tool))
    if out == '-': return
    os.environ['LABEL'] = '0'; raw = f'{D}/raw.png'; views(raw, px, *clips); im = Image.open(raw).convert('RGB'); n = len(clips); h = im.height / n; bar = 34; font = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', s)
    W = Image.new('RGB', (im.width, round(n * (h + bar)) + 40), (207, 201, 188)); T = ImageDraw.Draw(W)
    for i, t in enumerate(('Kamera pemain', 'Kanan belakang', 'Kanan', 'Depan', 'Atas (depan = ke atas)')): T.text((i * im.width / 5 + 10, 8), t, (20, 20, 20), font(18))
    for i, key in enumerate(m.BEATS): y = round(40 + i * (h + bar)); T.rectangle((0, y, W.width, y + bar), fill=(52, 58, 72)); T.text((12, y + 4), m.LABEL[key], (255, 244, 205), font(20)); W.paste(im.crop((0, round(i * h), im.width, round((i + 1) * h))), (0, y + bar))
    W.save(out)
if __name__ == '__main__': card(sys.argv[1], sys.argv[2] if sys.argv[2] == '-' else os.path.abspath(sys.argv[2]), int((sys.argv[3:] or [230])[0]))
