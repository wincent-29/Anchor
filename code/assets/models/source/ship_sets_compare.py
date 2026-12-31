# Banding render model final (atas) dengan lembar sketsa terkunci (bawah). python ship_sets_compare.py <set> <slot> <folder kerja>
import sys, os
from PIL import Image, ImageDraw
SHEET = dict(marlin='Marlin', turtle='Ironshell', ram='Ramhorn', shark='Reefshark', eagle='SeaEagle', lion='Lionheart', lantern='LanternMaiden', bull='EmberBull', storm='Stormcaller', moon='Moontide')
s, slot, W = sys.argv[1:4]; ref = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../vault/References/Ship_Sets', f'{SHEET[s]}_{dict(sail="Sail", cannon="Cannon", helm="Wheel", figurehead="Figurehead")[slot]}.jpg')).convert('RGB')
ref = ref.resize((1660, round(ref.height * 1660 / ref.width))); T = 330; out = Image.new('RGB', (1660, 2 * T + 20 + ref.height), (52, 64, 75)); d = ImageDraw.Draw(out)
def put(n, x, y, z):
    p = f'{W}/{slot}_{n}.png'
    if os.path.exists(p): im = Image.open(p).convert('RGB'); im.thumbnail((z, z)); out.paste(im, (x, y)); d.text((x + 6, y + 6), 'MODEL ' + n, fill=(255, 255, 0))
put('main', 0, 0, 2 * T)
for i, n in enumerate(('front', 'side', 'back', 'top', 'q1', 'q2')): put(n, 2 * T + 4 + i % 3 * (T + 3), i // 3 * (T + 3), T)
out.paste(ref, (0, 2 * T + 20)); out.save(f'{W}/{slot}_banding.jpg', quality=90); print(f'{W}/{slot}_banding.jpg')
