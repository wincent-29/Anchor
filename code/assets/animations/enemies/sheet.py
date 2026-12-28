"""Lembar untuk dinilai user: python sheet.py <keluaran.jpg> <judul> <kolom> <EnemyId>:<Pose>[=keterangan] ...   (tiap kotak = serong depan + tampak samping)"""
import os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); PX, PY = 380, 371
def main(out, title, cols, *items):
    tmp = tempfile.mkdtemp(); cells = {}; want = {}; cols = int(cols)
    for i in items: e, _, n = i.partition(':'); want.setdefault(e, []).append(n.partition('=')[0])
    for e, names in want.items():
        for k in range(0, len(names), 6):
            part = names[k:k + 6]; r = subprocess.run([sys.executable, f'{HERE}/kit.py', f'{tmp}/a.png', e, *part], capture_output=True, text=True, encoding='utf8', env=dict(os.environ, NOLABEL='1')); print(e, '\n'.join(q for q in r.stdout.splitlines() if 'PERIKSA' in q or 'tembus' in q), r.stderr[-600:])
            im = Image.open(f'{tmp}/a.png').convert('RGB'); w, h = im.width / 5, im.height / len(part)
            for j, n in enumerate(part): cells[e, n] = [im.crop((int(w * c), int(h * j), int(w * (c + 1)), int(h * (j + 1)))).resize((PX, PY)) for c in (0, 2)]
    W, H = 2 * PX - 100, PY + 44; big, small = (ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', s) for s in (34, 21)); rows = -(-len(items) // cols); im = Image.new('RGB', (W * cols, H * rows + 64), (236, 238, 242)); d = ImageDraw.Draw(im); d.text((18, 10), title, fill=(25, 30, 45), font=big)
    for q, i in enumerate(items):
        e, _, n = i.partition(':'); n, _, note = n.partition('='); x, y = q % cols * W, 64 + q // cols * H; a, b = cells[e, n]; box = Image.new('RGB', (W - 8, PY), a.getpixel((3, 60))); box.paste(a.crop((15, 0, 365, PY)), (0, 0)); box.paste(b.crop((10, 0, 370, PY)), (330, 0)); im.paste(box, (x + 4, y + 34)); d.text((x + 10, y + 5), f'{q + 1}. {note or n}', fill=(25, 30, 45), font=small)
    im.save(out, quality=88); print(im.size)
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main(*sys.argv[1:])
