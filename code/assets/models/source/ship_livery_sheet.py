# Lembar sketsa Livery Bridging: python ship_livery_sheet.py <folder render> <folder hasil>
import sys, os
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1:3]; F = lambda n, b=0: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if b else 'segoeui.ttf'), n)
COL = [('starter', 'SEKARANG', 'Kayu polos', (104, 112, 122), 'Lambung bawaan, tanpa Livery.'),
       ('ironbound', 'BRIDGING I', 'Ironbound', (92, 108, 122), 'Kayu diminyaki, tiga sabuk besi per sisi. Tanpa cat.'),
       ('navalbrass', 'BRIDGING II', 'Naval Brass', (156, 110, 48), 'Satu pita cat krem kusam + satu lis perunggu tipis.'),
       ('gilded', 'BRIDGING III', 'Gilded', (184, 138, 44), 'Navy kusam di lambung atas + satu lis emas redup.')]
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
def themed(key, name, tag, c, note):   # satu set tematik: kedua kapal berdampingan
    rows = [('hero', int(W * 1000 / 1200)), ('aft', int(W * 1000 / 1200)), ('side', int(W * 620 / 1600)), ('bow', int(W * 800 / 1200)), ('stern', int(W * 800 / 1200))]
    im = Image.new('RGB', (M * 2 + W * 2 + G, 210 + sum(h + G for _, h in rows) + 20), (24, 30, 37)); d = ImageDraw.Draw(im); d.text((M, 26), f'Livery {name}', font=F(46, 1), fill=(245, 236, 215)); w = d.textlength(f'Livery {name}', font=F(46, 1)); q = d.textlength(tag, font=F(22))
    d.rounded_rectangle((M + w + 24, 40, M + w + 48 + q, 78), 8, fill=c); d.text((M + w + 36, 43), tag, font=F(22), fill=(255, 255, 255)); d.text((M, 92), note, font=F(24), fill=(176, 186, 196))
    for i, (s, lab) in enumerate((('S', 'Kapal awal'), ('W', 'Wavebreaker'))):
        x = M + i * (W + G); y = 190; d.text((x, 144), lab, font=F(28, 1), fill=(230, 200, 120))
        for v, h in rows:
            r = Image.open(f'{SRC}/livery_{s}_{key}_{v}.png').convert('RGB'); r = r.resize((W, round(r.height * W / r.width)), Image.LANCZOS); im.paste(r, (x, y + (h - r.height) // 2)); y += h + G
    im.save(f"{OUT}/Livery_{name.replace(' ', '')}.jpg", quality=88)
if len(sys.argv) > 3 and sys.argv[3] == 'ram': themed('ram', 'Ramhorn', 'TINGKAT I', (84, 122, 62), 'Punggung oker kulit samak, pita gading berukir tanduk domba, lambung bawah cokelat gelap, lis & gelang kuningan.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'shark': themed('shark', 'Reefshark', 'TINGKAT II', (46, 104, 164), 'Punggung abu gunmetal, pita gading berderet gigi hiu, satu garis merah tua, lambung bawah teal nyaris hitam, lis & gelang baja.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'marlin': themed('marlin', 'Marlin', 'TINGKAT I', (84, 122, 62), 'Punggung biru laut, pita gading berpuncak ombak, lambung bawah navy, lis & gelang baja.'); sys.exit()   # lembar set tematik: argumen ke-3 = kunci set
if len(sys.argv) > 3 and sys.argv[3] == 'eagle': themed('eagle', 'Sea Eagle', 'TINGKAT II', (46, 104, 164), 'Punggung hitam arang hangat, pita gading berhampar bulu sayap berujung kuningan, lambung bawah cokelat sangat gelap.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'turtle': themed('turtle', 'Ironshell', 'TINGKAT I', (84, 122, 62), 'Punggung hijau laut, pita gading bersisik tempurung segi enam, lambung bawah gelap, lis & gelang perunggu.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'lion': themed('lion', 'Lionheart', 'TINGKAT II', (46, 106, 168), 'Punggung marun, pita gading berukir surai marun yang mengalir ke buritan, lambung bawah cokelat gelap, lis ganda & gelang emas tua.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'bull': themed('bull', 'Ember Bull', 'TINGKAT III', (126, 62, 150), 'Punggung arang, pita merah hangus dengan retakan bara yang menyala, lambung bawah nyaris hitam, lis & gelang besi.'); sys.exit()
if len(sys.argv) > 3 and sys.argv[3] == 'lantern': themed('lantern', 'Lantern Maiden', 'TINGKAT III', (126, 62, 150), 'Punggung biru malam, pita navy berderet jendela lancip menyala, lis ganda & gelang kuningan tua.'); sys.exit()
sheet('S', 'Livery Bridging rev 2 · Kapal awal', 'LiveryBridging_1_KapalAwal.jpg'); sheet('W', 'Livery Bridging rev 2 · Wavebreaker', 'LiveryBridging_2_Wavebreaker.jpg')
