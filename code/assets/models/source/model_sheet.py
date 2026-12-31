# Lembar render model final Wavebreaker & meriam baru: python model_sheet.py <folder render> <folder hasil>
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
D, OUT = sys.argv[1:3]; F = lambda n, z: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', z); PAPER, INK, MUTE = (245, 239, 225), (52, 38, 28), (112, 94, 78)
def sheet(name, w, h, title, sub, pics):
    im = Image.new('RGB', (w, h), PAPER); d = ImageDraw.Draw(im); d.text((40, 30), title, INK, F('segoeuib', 46)); d.text((42, 92), sub, MUTE, F('segoeui', 24))
    for n, x, y, a, b, cap in pics: im.paste(ImageOps.fit(Image.open(f'{D}/{n}.png').convert('RGB'), (a, b), Image.LANCZOS), (x, y)); d.text((x + 4, y + b + 8), cap, INK, F('segoeuib', 26))
    im.save(f'{OUT}/{name}.png')
sheet('Wavebreaker_1_Model', 2400, 2540, 'Model · Kapal kedua (Wavebreaker)', 'Render Blender, belum dipasang di game. Boneka kuning = pemain setinggi 5 stud. 50 × 21 stud, 3 pemain, 4 meriam.', [
    ('wb_hero2', 40, 150, 1150, 1000, 'Depan kanan'), ('wb_aft', 1210, 150, 1150, 1000, 'Belakang kiri'),
    ('wb_door', 40, 1210, 760, 570, 'Kabin & tangga luar'), ('wb_room', 820, 1210, 760, 570, 'Isi kabin'), ('wb_deck', 1600, 1210, 760, 570, 'Geladak'),
    ('wb_stern', 40, 1840, 760, 620, 'Buritan'), ('wb_bow', 820, 1840, 760, 620, 'Haluan, tiang haluan & side sail'), ('wb_top', 1600, 1840, 760, 620, 'Atas')])
sheet('ShipCannon_1_Model', 2400, 1560, 'Model · Meriam level 1 (Starter Cannon) rev 2', 'Laras 6,7 stud (dulu 4,75), lebih tebal, kereta kayu bertangga dengan 4 roda. Dipakai di kapal awal, kapal kedua, Fortress, dan kapal sekutu.', [
    ('cannon0', 40, 150, 1150, 850, 'Depan'), ('cannon1', 1210, 150, 1150, 850, 'Belakang'), ('final2', 40, 1060, 760, 440, 'Di kapal awal'), ('final6', 820, 1060, 760, 440, 'Kapal awal dari atas'), ('wb_cannon', 1600, 1060, 760, 440, 'Di kapal kedua')])
