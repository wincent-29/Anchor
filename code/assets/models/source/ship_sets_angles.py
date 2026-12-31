# Lembar banyak sudut per komponen untuk acuan modelling: python ship_sets_angles.py <folder sudut> <folder render utama> <folder hasil di vault>
import sys, os, json
A, MAIN, DST = sys.argv[1:4]; sys.argv = ['x', MAIN, DST]; HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(f'{HERE}/ship_sets_sheet.py', encoding='utf8').read().split("page('0_Kapal")[0]); os.makedirs(DST, exist_ok=True)
INFO = {}; [INFO.update(json.load(open(f'{A}/info_{k}.json'))) for k in 'schf']
UNIT = dict(s='Sail', c='Cannon', h='Wheel', f='Figurehead'); FRONT = dict(s='Depan (arah haluan)', c='Depan (moncong)', h='Depan (sisi juru mudi)', f='Depan (arah laut)')
NOTE = dict(s='Tanpa tiang: tiang milik Hull.', c='Roda di lantai geladak. MODEL FINAL: perbesar 1,25× (samakan dengan StarterCannon baru, laras 6,65 stud).', h='Alas di lantai geladak.', f='Bagian belakang & sulur masuk / menempel ke haluan.')
HEX = {}
for k in 'schf':
    for key, nm, t, au in SETS:
        i = INFO[f'a_{k}_{key}']; W, H = 2160, 1130; s = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(s); d.text((40, 26), f'{nm} {UNIT[k]}', TXT, F('segoeuib', 46)); x = 40; tn, tc = TAG[t]
        dim = f"Lebar {i['w']} × tinggi {i['h']} × panjang {i['l']} stud".replace('.', ','); d.text((40, 88), f'{tn} · {dim} · {NOTE[k]}', MUTE, T)
        c = Image.new('RGB', (700, 800), CARD); place(c, f'{k}_{key}', (0, 60, 700, 660) if k == 'f' else (20, 60, 660, 680), au, t, k, key + k, crop=k != 'f', cover=k == 'f'); s.paste(c, (40, 140)); d.rectangle([40, 140, 739, 939], outline=tc, width=4); d.text((60, 890), 'Sasaran akhir' + (' (dengan aura)' if au else ''), TXT, SM)
        for j, (v, cap) in enumerate((('front', FRONT[k]), ('side', 'Samping'), ('back', 'Belakang'), ('top', 'Atas'), ('q1', '3/4 depan'), ('q2', '3/4 belakang'))):
            x, y = 760 + j % 3 * 460, 140 + j // 3 * 405; p = Image.new('RGB', (445, 395), CARD); a = Image.open(f'{A}/a_{k}_{key}_{v}.png').convert('RGBA').resize((375, 375), Image.LANCZOS); p.paste(a, (35, 4), a); s.paste(p, (x, y)); d.text((x + 12, y + 360), cap, MUTE, SM)
        for j, (m, h) in enumerate(i['pal']):
            x = 40 + j % 10 * 210; y = 962 + j // 10 * 80; d.rounded_rectangle([x, y, x + 54, y + 54], 8, fill=h, outline=LINE, width=2); d.text((x + 64, y - 2), m, TXT, SM); d.text((x + 64, y + 26), h, MUTE, F('segoeui', 21)); HEX[m] = h
        s.save(f'{DST}/{nm.replace(" ", "")}_{UNIT[k]}.jpg', quality=88)
json.dump(dict(hex=HEX, info=INFO), open(f'{A}/all.json', 'w'))
