# Lembar pratinjau kapal musuh -> ../previews/<Faksi>Ships{,_detail}.jpg.  python enemy_ship_preview.py <folder render> <Skeleton|Drowned|Pirate>
import sys, os
from PIL import Image, ImageDraw, ImageFont
S, RACE = sys.argv[1:3]; OUT = os.path.dirname(os.path.abspath(__file__)) + '/../previews'
f, g = ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', 40), ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 30)
def sheet(out, C, h, cols=2, w=1400, b=70):
    W = Image.new('RGB', (w * cols, (h + b) * -(-len(C) // cols)), (244, 238, 224)); d = ImageDraw.Draw(W)
    for i, (n, v, t, u) in enumerate(C):
        x, y = (i % cols) * w, (i // cols) * (h + b); im = Image.open(f'{S}/{RACE}Ship_d{n}_{v}_0.png').convert('RGB'); k = max(w / im.width, h / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); a, c = (im.width - w) // 2, (im.height - h) // 2
        W.paste(im.crop((a, c, a + w, c + h)), (x, y + b)); d.text((x + 24, y + 8), t, font=f, fill=(40, 32, 24)); d.text((x + 48 + d.textlength(t, font=f), y + 16), u, font=g, fill=(110, 90, 70))
    W.save(f'{OUT}/{out}.jpg', quality=88)
sheet(f'{RACE}Ships', [(1, 'hero', 'd1 · Sloop', '1 tiang · 38 stud · 2 meriam per sisi'), (2, 'hero', 'd2 · Brigantine', '2 tiang · 54 stud · 3 meriam per sisi'), (3, 'hero', 'd3 · Galleon', '3 tiang · 73 stud · 5 meriam per sisi'), (4, 'hero', "d4 · Man o' War", '4 tiang · 95 stud · 7 meriam per sisi')], 1080)
DETAIL = dict(Skeleton=[(3, 'bow', 'd3 · Kepala haluan', 'terbenam di haluan'), (4, 'bow', 'd4 · Kepala haluan', 'sama dengan d3, lebih besar'), (3, 'face', 'd3 · Dari depan', ''), (4, 'prow', 'd4 · Dari samping', ''), (3, 'waist', 'd3 · Inti kabut', 'kecil & redup'), (4, 'waist', 'd4 · Inti kabut', ''), (2, 'stern', 'd2 · Jendela buritan', ''), (4, 'stern', 'd4 · Jendela buritan', '')],
              Drowned=[(1, 'bow', 'd1 · Haluan', 'jangkar berkarat, lumut di garis air'), (2, 'bow', 'd2 · Haluan', 'bongkah teritip, jenggot rumput laut'), (3, 'bow', 'd3 · Haluan', 'kepala ikan laut dalam, umpan = lentera'), (3, 'face', 'd3 · Dari depan', ''), (4, 'bow', 'd4 · Haluan', 'cangkang berduri, tanduk hiu gergaji'), (4, 'waist', 'd4 · Lambung', 'karang tumbuh dari papan bolong'), (3, 'back', 'd3 · Dari belakang', 'layar & pagar bersirip'), (4, 'back', 'd4 · Dari belakang', 'mahkota karang, lentera di tiang patah')],
              Pirate=[(1, 'bow', 'd1 · Haluan', 'jangkar berkarat, cat merah terkelupas'), (2, 'bow', 'd2 · Haluan', 'mata kapak besi, kulit berpaku'), (3, 'bow', 'd3 · Haluan', 'burung pemangsa bersayap'), (3, 'face', 'd3 · Dari depan', ''), (4, 'bow', 'd4 · Haluan', 'banteng menggeram, pelat besi'), (4, 'face', 'd4 · Dari depan', ''), (2, 'waist', 'd2 · Lambung', 'kait serbu tergantung di pagar'), (4, 'back', 'd4 · Dari belakang', 'tiga bendera rampasan')])
sheet(f'{RACE}Ships_detail', DETAIL[RACE], 800)
