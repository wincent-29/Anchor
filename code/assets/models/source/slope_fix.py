# Mengacak ulang tanjakan alami yang bertumpuk (zfight). python slope_fix.py <nama plan> <log check> ; keluar 1 bila ada yang diubah.
# Baris ZFIGHT di log menyebut titiknya; tanjakan terdekat diberi angka acak baru di slope_seed.json. Lalu jalankan check lagi.
import sys,re,json,os,math
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);import luau_config
name,log=sys.argv[1:3];B=[b for b in luau_config.load(f'{H}/../../../src/shared/Config/Plans/{name}Plan.luau')['Blocks'] if b.get('Shape')=='Ramp' and b['Name']=='Ramp'];f=H+'/slope_seed.json';S=json.load(open(f,encoding='utf8'));hit=set()
for l in open(log,encoding='utf8',errors='replace'):
    if '| jarak' not in l:continue
    for x,y,z in re.findall(r'di \((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)',l):
        b=min(B,key=lambda b:math.dist((float(x),float(z)),(b['Position'][0],b['Position'][2])))
        if math.dist((float(x),float(z)),(b['Position'][0],b['Position'][2]))<16:hit.add(f"{name} {b['Position'][0]:.1f} {b['Position'][2]:.1f}")
for h in hit:S[h]=S.get(h,0)+1
json.dump(S,open(f,'w',encoding='utf8'),indent=0,sort_keys=True);print(name,'diacak ulang',len(hit));sys.exit(1 if hit else 0)
