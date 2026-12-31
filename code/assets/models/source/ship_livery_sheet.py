# Lembar sketsa Livery Bridging: python ship_livery_sheet.py <folder render> <folder hasil>
import sys, os
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1:3]; F = lambda n, b=0: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if b else 'segoeui.ttf'), n)
COL = [('starter', 'SEKARANG', 'Kayu polos', (104, 112, 122), 'Lambung bawaan, tanpa Livery.'),
       ('ironbound', 'BRIDGING I', 'Ironbound', (92, 108, 122), 'Kayu tua, satu pita cat biru abu, sabuk & siku besi berpaku.'),
       ('navalbrass', 'BRIDGING II', 'Naval Brass', (156, 110, 48), 'Cat arang, pita krem berjendela meriam, lis & siku kuningan.'),
       ('gilded', 'BRIDGING III', 'Gilded', (184, 138, 44), 'Cat navy, lis emas ganda, ukiran sulur emas di haluan & buritan.')]
W, G, M = 760, 18, 40
def sheet(ship, title, fn):
    rows = [('hero', int(W * 1000 / 1200), 'Utuh, dengan Sail, Cannon, & Helm setingkat'), ('side', int(W * (620 if ship == 'W' else 520) / 1600), 'Samping'), ('bow', int(W * 800 / 1200), 'Haluan'), ('stern', int(W * 800 / 1200), 'Buritan')]
    H = 300 + sum(h + 44 for _, h, _ in rows) + 20; im = Image.new('RGB', (M * 2 + W * 4 + G * 3, H), (24, 30, 37)); d = ImageDraw.Draw(im)
    d.text((M, 26), title, font=F(46, 1), fill=(245, 236, 215)); d.text((M, 88), 'Tampilan saja, tanpa buff. Terbuka setelah Sail, Cannon, & Helm setingkat terkumpul.', font=F(25), fill=(176, 186, 196))
    for i, (key, tag, name, c, note) in enumerate(COL):
        x = M + i * (W + G); d.rounded_rectangle((x, 138, x + W, 282), 12, fill=(36, 44, 53), outline=c, width=3); w = d.textlength(tag, font=F(22)); d.rounded_rectangle((x + 16, 154, x + 36 + w, 190), 8, fill=c); d.text((x + 26, 156), tag, font=F(22), fill=(255, 255, 255)); d.text((x + 52 + w, 149), name, font=F(30, 1), fill=(245, 236, 215)); d.text((x + 16, 218), note, font=F(23), fill=(200, 207, 214)); y = 300
        for v, h, lab in rows:
            im.paste(Image.open(f'{SRC}/livery_{ship}_{key}_{v}.png').convert('RGB').resize((W, h), Image.LANCZOS), (x, y))
            if i == 0: d.text((x, y + h + 5), lab, font=F(23), fill=(230, 200, 120))
            y += h + 44
    im.save(f'{OUT}/{fn}', quality=88)
sheet('S', 'Livery Bridging · Kapal awal', 'LiveryBridging_1_KapalAwal.jpg'); sheet('W', 'Livery Bridging · Wavebreaker', 'LiveryBridging_2_Wavebreaker.jpg')
