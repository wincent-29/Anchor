# Denah awal Corsair's Hollow (T3_CorsairsHollow). Dari code/: python tools/island_corsairs_hollow.py --write [--map peta.png]
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk: tiga daratan melingkari laguna (Ref_World_Hidden_Lagoon). Tiga celah kapal berjarak +-120 derajat: selatan terbuka ke
# langit, barat laut & timur laut di bawah lengkungan batu. Tiap sisi luar punya pantai & jalan naik, jadi tidak ada sisi "benar".
# Pulau ini tidak punya lantai persegi: Part Ground hanya acuan (IslandPlansConfig.Hollow); semua pijakan = balok di sini.
# Letak dalam kutub: az = arah kompas (0 = -Z, 90 = +X), r = jarak dari tengah laguna.
import math, sys; sys.path[:0]=['tools','assets/models/source']
from island_kit import Island, BOTTOM
W,Z=540,520; RIM,UP,MID,LOW,TOP=42,29.5,17,3.6,58
GAPS=(175,290,52)   # arah tiga celah kapal
ARCH=31             # bawah lengkungan: 35 stud di atas laut, tiang kapal 29,5
OPEN=('Overhead',)  # lantai atas yang punya lantai lain (atau laut) di bawahnya
class Hollow(Island):
    upper=True
    def solid(s): return [b for b in super().solid() if s.upper or b['Name'] not in OPEN]
    def _height(s,x,z):
        top=-99
        for r in s.solid():
            if s.inside(x,z,r):
                top=max(top,s.surface(r,x,z))
        return top
I=Hollow(W,Z)
# tiap daratan digeser & dilonggarkan sendiri supaya tidak terbaca lingkaran sempurna
SHIFT={'A':(-14,16),'B':(8,-14),'C':(14,2)}
def land(az): az%=360; return 'A' if 175<=az<290 else 'C' if 52<=az<175 else 'B'
def xz(az,r,mass=None): a=math.radians(az); dx,dz=SHIFT.get(mass or land(az),(0,0)); return math.sin(a)*r+dx,-math.cos(a)*r+dz
def ring(az,r0,r1,w,top,name='Terrace',tone='Grass',base=BOTTOM,label=None,turn=0,mass=None):   # balok melintang arah az, dari jarak r0 sampai r1
    x,z=xz(az,(r0+r1)/2,mass); return I.add(name,(w,top-base,r1-r0),(x,base,z),None,round(-az+turn,2),tone,label)
# --- hamparan pasir (0) tiap daratan, lalu bibir -1 dan -2 di tepi luar
SAND=[(207,130,222,76),(226,120,224,92),(248,120,222,88),(264,140,218,58), (321.5,141,220,64),(338,120,224,90),(0,120,222,90),(17.6,130,220,71.5), (81,140,218,60),(98,120,224,90),(120,120,222,90),(142,120,222,84),(150,150,214,46)]
for az,a,b,w in SAND: ring(az,a,b,w,0,'Shore','Sand')
for i,(az,w) in enumerate(((201,30),(211,40),(222,36),(236,42),(250,38),(263,36),(271,24),(313,28),(322,38),(335,34),(348,42),(1,36),(14,40),(23,30),(76,28),(84,38),(97,36),(110,42),(123,36),(136,40),(147,32))):
    out=(9,14,6,12)[i%4]; ring(az,205,218+out,w,0,'Shore','Sand',turn=(5,-6,4,-7,6)[i%5])   # hanya setinggi 0; dari situ pasirnya melandai ke air (island_foot_hollow.py), bukan lempeng bertingkat
# pantai dalam: barat daya (A) kecil, tenggara (C) lebar di bawah atap batu
for az,a,b,w,y in ((222,52,90,34,0),(242,54,90,34,0),(232,50,122,52,0),(222,96,122,40,0),(94,50,100,46,0),(114,46,130,50,0),(134,50,100,44,0)): ring(az,a,b,w,y,'Shore','Sand')
# semenanjung & pulau pasir kecil: garis pantai tidak pernah melingkar rapi
for az,a,b,w,y,t in ((259,200,262,46,0,8),(262,215,268,34,0,-6),(199,190,250,40,0,-10),(198,210,258,26,0,7),(128,195,250,44,0,9),(126,205,258,30,0,-7),(26,190,244,41.5,0,14),(343,200,246,46,0,-7),(341,215,254,30,0,5),(84,200,240,34,0,-9)): ring(az,a,b,w,y,'Shore','Sand',turn=t)
# --- bibir laguna (42): dinding tinggi mengelilingi laguna
A1=ring(207,73,127,52,RIM,label='West Rim'); A2=ring(257,73,125,52,RIM)
B1=ring(332,72,130,58,RIM); B2=ring(351,70,136,60,RIM,label='Crown'); B3=ring(10,73,130,58,RIM)
C1=ring(90,92,128,56,RIM); C2=ring(137,92,128,54,RIM,label='East Rim')
CROWN=ring(351,80,128,50,TOP)
I.ramp(CROWN,'-x',4,14,RIM); I.ramp(CROWN,'+x',-1.7,14,RIM)
# lengkungan di atas celah, jembatan batu di atas ngarai A, atap di atas pantai & lorong C
def span(p,q,d,label):   # balok lurus dari titik p ke q
    (x0,z0),(x1,z1)=p,q; return I.add('Overhead',(math.dist(p,q),RIM-ARCH,d),((x0+x1)/2,ARCH,(z0+z1)/2),None,round(-math.degrees(math.atan2(z1-z0,x1-x0)),2),'Grass',label)
N1=span(xz(268,100),xz(317,104),32,'West Arch'); N2=span(xz(24,104),xz(80,106),34,'East Arch')
ring(232.5,78,98,34,RIM,'Overhead',base=ARCH+2)
for az,w,r in ((90,38,64),(113.5,52,60),(137,36,64)): ring(az,r,94,w,RIM,'Overhead',base=27)
ring(113.5,92,127,56,RIM,'Overhead',base=16)
# --- teras luar: 29,5 / 17 / 4,2, bergiliran supaya tiap arah punya susunan sendiri
ring(238,101,142,40,MID); UA=ring(253,112,164,56,UP); MA=ring(219,104,166,70,MID)
UB=ring(334,116,168,62,UP); MB=ring(4,118,172,72,MID)
UC=ring(147,114,164,50,UP); MC2=ring(128.5,114,168,38,MID); UC2=ring(97,112,162,38,UP); MC=ring(77,112,166,54,MID)
for q in ((204,118,150,56),(232,118,160,96),(262,118,160,64),(320,118,160,70),(351,118,160,96),(18,116,160,66),(31,130,176,34),(86,118,150,70),(128,124,160,60),(146,122,160,50)): ring(*q,LOW)   # alas: tidak ada kantong pasir di sela teras
LA=[ring(204,140,196,60,LOW),ring(228,150,206,80,LOW,label='South Shore'),ring(254,150,204,76,LOW)]
LB=[ring(321,150,200,62,LOW),ring(343,150,206,80,LOW),ring(8,150,206,84,LOW,label='North Shore'),ring(26,140,196,48,LOW)]
LC=[ring(76,140,196,54,LOW),ring(96,150,206,78,LOW),ring(116,122,206,66,LOW,label='East Shore'),ring(140,150,204,72,LOW)]
# --- tanjakan. bibir <- 29,5 <- 17 <- 4,2 <- pasir
I.ramp(A2,'-z',-6,14,UP); I.ramp(B1,'-z',4,14,UP); I.ramp(C2,'-z',4,14,UP)
I.ramp(UA,'-x',4,14,MID); I.ramp(UB,'+x',2,14,MID)
I.ramp(UC,'-x',4,14,MID); I.ramp(UC2,'-x',4,14,MID); I.ramp(MC2,'-z',4,14,LOW)
I.ramp(MA,'-z',-14,16,LOW); I.ramp(MB,'-z',12,16,LOW); I.ramp(MC,'-z',2,16,LOW)
I.ramp(C1,'-z',14,14,UP)
for b,o in ((LA[0],-4),(LA[1],6),(LA[2],-8),(LA[2],22),(LB[0],0),(LB[1],8),(LB[2],-10),(LB[2],24),(LB[3],4),(LC[0],0),(LC[1],-10),(LC[1],20),(LC[2],8),(LC[3],-6),(LC[3],20)): I.ramp(b,'-z',o,14,0)
# ngarai A: pantai dalam -> teras 17; lorong C: pantai dalam -> Pantai Timur
x,z=xz(232.5,87); I.add('Ramp',(36,MID,34),(x,0,z),'Ramp',-232.5+180,'Path')
x,z=xz(115,117.8); I.add('Ramp',(36,LOW,8.4),(x,0,z),'Ramp',-115+180,'Path')
# --- tanjakan membaur jadi bukit (user 2026-12-24)
for b in [b for b in I.blocks if b['Name']=='Ramp'][:-2]:   # dua terakhir ada di dalam ngarai & lorong
    q=I.flank(b)
    if q: print('sisi tanpa bukit',b['Position'],q)
# --- kapal setengah jadi di pantai dalam C, dermaga kecil, derek di bibir atap (bentuknya: source/island_extra_CorsairsHollow.py)
SHIP=(103,73); SX,SZ=xz(*SHIP); SYAW=-103+4
def aboard(t,q): a=math.radians(SYAW); return SX+t*math.cos(a)+q*math.sin(a),SZ-t*math.sin(a)+q*math.cos(a)   # t = sepanjang kapal, q = ke darat
for t,l,w,h in ((-19,14,8,12),(-5,14.3,13,11.4),(9,14.6,12.6,11.8),(21,10,7.6,13)): x,z=aboard(t,0); I.add('Hull',(l,h,w),(x,0,z),None,round(SYAW,2),'Hull','Unfinished Ship' if t==-5 else None)
x,z=xz(131,38); I.add('Platform',(8,3,26),(x,-2.4,z),None,-131,'Trunk')
x,z=xz(116,67); I.rock(x,z,2.2,2.2,RIM+10,-116,'Trunk','Crane',RIM-.5)
# --- batu tegak: puncak di bibir laguna (siluet) & batu besar di teras bawah
def peak(az,r,w,d,h,turn,tone='Rock',name='Peak'): x,z=xz(az,r); b=I.height(x,z); return I.rock(x,z,w,d,b+h,turn,tone,name,b-3)
for q in ((206,92,17,15,17,12),(262,84,15,14,11,-18,'RockDark'),(243,112,10,9,10,30),(324,84,16,14,13,25),(19,112,16,14,16,-14,'RockDark'),(83,119,14,13,14,16),(146,102,20,17,21,-10,'RockDark'),(129,77,11,10,12,20),
    (238,198,10,12,13,20),(214,194,9,8,11,-15,'RockDark'),(266,176,9,10,12,8),(330,192,11,9,13,-22),(356,196,9,10,11,14,'RockDark'),(18,186,10,9,13,-8),(90,196,10,11,13,18,'RockDark'),(107,196,8,9,11,-20),(150,192,10,9,12,12)): peak(*q)
for b,t,q,w,d,h,y in ((N1,-9,10,15,10,10.5,8),(N2,12,-10.5,17,11,12.5,-6)):   # bongkah di pinggir lengkungan: punggungnya tidak rata, jalannya tetap lapang
    a=math.radians(b['Yaw']); x,z=b['Position'][0]+t*math.cos(a)+q*math.sin(a),b['Position'][2]-t*math.sin(a)+q*math.cos(a); I.rock(x,z,w,d,RIM+h,b['Yaw']+y,'Rock','Peak',RIM-3)
# --- titik isi. Penjaga Beacon dulu (E01-E06), lalu per kawasan
def at(*q):
    out=[]
    for az,r in q:
        best=None
        for d in range(0,16,2):   # geser ke tempat datar terdekat
            for k in range(1 if d==0 else 12):
                x,z=xz(az,r); x,z=round(x+d*math.sin(k*math.pi/6),2),round(z+d*math.cos(k*math.pi/6),2); h=I.height(x,z)
                if h>-3 and all(abs(I.height(x+u,z+v)-h)<.6 for u in (-3,0,3) for v in (-3,0,3)): best=(x,round(h,3),z); break
            if best: break
        else: print('titik tanpa tempat',az,r); best=(x,round(h,3),z)
        out.append(best)
    return out
bx,by,bz=at((351,104))[0]
I.groups['Places']={'Beacon':dict(Position=(bx,by,bz)),'Arrival':dict(Position=at((228,210))[0])}
I.points('Enemy','E',at((344,97),(358,97),(344,113),(358,113),(351,88),(351,120), (222,180),(230,190),(234,176),(224,196)))
low=at((228,62),(238,62))   # pantai dalam A
I.upper=False
EN=at((92,58),(108,57),(122,58),(126,70),(116,86))   # pantai dalam C, di bawah atap batu
CL=at((88,80),(134,76),(116,54),(104,87)); TL=at((94,88),(130,84)); GL=at((122,82)); ML=at((121,68))
I.upper=True
add=lambda g,p,L:[I.groups.setdefault(g,{}).__setitem__(f'{p}{len(I.groups[g])+1:02d}',dict(Position=q)) for q in L]
add('Enemy','E',EN); add('Enemy','E',at((114,170),(122,184),(108,186),(120,200), (340,184),(348,194),(4,192),(12,180), (252,148),(243,132)))
I.points('Tool','T',TL+low[:1]+at((254,86),(140,112),(256,182),(74,170),(328,150),(16,150),(200,170)))
I.points('Container','C',CL+low[1:]+at((213,112),(262,100),(336,96),(22,108),(88,108),(212,150),(226,152),(246,196),(196,176),(262,236),(324,176),(338,196),(24,176),(8,164),(352,234),(86,198),(98,176),(146,184),(128,232),(138,146)))
I.points('Mark','M',ML+at((206,220),(258,214),(326,212),(16,214),(94,214),(140,212)))
I.points('Guard','G',GL+at((138,100)))
# --- tanaman tropis (kit AO, sama dengan Lobby & Three Palms): palem di pantai & bibir, semak berkelompok di kaki tebing
PALMS=('AO_PalmTall','AO_PalmTwin','AO_PalmTall'); spots=lambda:[v['Position'] for g in I.groups.values() for v in g.values()]
def palms(*q):
    for i,(az,r,s) in enumerate(q):
        x,z=xz(az,r); h=I.height(x,z)
        if h<-3 or any(math.dist((x,z),(p[0],p[2]))<6 for p in spots()) or any(b.get('Shape') and I.inside(x,z,b,4) for b in I.blocks) or any(I.inside(x,z,b,3) for b in I.blocks if b['Name']=='Peak'): print('palem dilewati',az,r); continue
        I.plant(PALMS[i%3],x,z,s)
palms((198,186,1.05),(207,204,.9),(218,206,1.12),(234,206,.95),(246,206,1.08),(262,206,.9),(259,240,1.15),(262,252,.95),(188,228,1.1),(272,196,.9),
    (314,190,1.1),(320,206,.92),(334,208,1.05),(345,232,1.14),(343,244,.93),(356,206,1),(10,208,1.1),(24,204,.9),(30,226,1.12),(22,190,.98),
    (72,196,1.08),(82,214,.95),(84,232,1.12),(100,206,.9),(112,208,1.1),(128,238,1.13),(126,222,.94),(136,206,1.02),(152,200,1.1),(156,184,.92),
    (222,66,.9),(243,66,1.05),
    (208,108,.9),(217,84,1.05),(256,112,.95),(246,88,.85),(330,120,.95),(338,82,.9),(4,124,.98),(14,82,.88),(92,122,.9),(140,96,.95),(133,120,.85),(104,74,.9),(118,68,.8),
    (240,158,.9),(211,160,1),(230,122,.9),(326,160,1),(345,160,.9),(18,164,.95),(352,146,.9),(94,150,1),(78,152,.9),(148,158,.95),(136,158,.9))
for az,r,q,n in ((200,150,8,5),(212,186,9,5),(222,166,7,4),(236,186,9,5),(248,172,8,5),(262,190,8,5),(256,158,6,4),(270,142,6,3),(226,140,7,4),(214,122,7,4),(207,100,7,5),(218,96,6,3),(256,96,8,5),(246,78,5,3),(244,120,6,4),(252,136,7,4),
    (314,164,8,5),(324,192,8,5),(336,176,8,4),(348,176,8,4),(0,178,8,5),(14,190,8,5),(26,158,8,5),(310,142,6,3),(340,146,7,4),(328,136,6,4),(8,140,8,5),(356,130,6,3),(326,96,7,5),(334,110,7,4),(6,96,7,4),(16,100,7,5),(351,128,6,3),(304,100,8,4),(280,100,8,4),
    (72,160,8,5),(80,180,8,5),(94,186,8,5),(104,166,8,5),(116,150,7,4),(114,194,8,5),(134,186,8,5),(148,172,8,5),(142,150,6,4),(92,142,7,4),(80,130,7,4),(84,112,6,4),(98,106,7,5),(112,100,7,4),(126,98,7,5),(142,116,7,4),(134,82,7,4),(94,78,7,4),(38,104,8,4),(66,104,8,4)):
    x,z=xz(az,r); I.cluster(x,z,q,n)
I.upper=True
I.decor[:]=[d for d in I.decor if min(abs(d['Position'][1]+.05-h) for h in (0,LOW,MID,UP,RIM,TOP))<.1 and min(I.height(d['Position'][0]+u,d['Position'][2]+v) for u,v in ((1.8,0),(-1.8,0),(0,1.8),(0,-1.8)))>d['Position'][1]-1]   # tidak di puncak batu, tidak menjorok dari bibir
I.shrub()
# --- pemeriksaan dua lantai (atap batu, jembatan, lengkungan): simpul = (i, j, tinggi)
import numpy as np
def raster(blocks,step=1):   # tinggi lantai seluruh pulau sekaligus
    N,M=int((W/2+30)/step),int((Z/2+30)/step); X,Y=np.meshgrid(np.arange(-N,N+1)*step,np.arange(-M,M+1)*step,indexing='ij'); H=np.full(X.shape,-99.)
    for r in blocks:
        a=math.radians(r.get('Yaw',0)); dx,dz=X-r['Position'][0],Y-r['Position'][2]; lx=dx*math.cos(a)-dz*math.sin(a); lz=dx*math.sin(a)+dz*math.cos(a)
        y=r['Position'][1]+r['Size'][1]*(np.minimum(lx/r['Size'][0]+.5,.5-lz/r['Size'][2]) if r.get('Shape')=='Corner' else (lz/r['Size'][2]+.5) if r.get('Shape') else 1); H=np.where((abs(lx)<r['Size'][0]/2+.02)&(abs(lz)<r['Size'][2]/2+.02),np.maximum(H,y),H)
    return H
def grid(step=2):
    I.upper=True; A=raster(I.solid(),step); I.upper=False; B=raster(I.solid(),step); I.upper=True; N,M=A.shape[0]//2,A.shape[1]//2
    for b in OVER: B=np.where((raster([b],step)>-50)&(B+6>b['Position'][1]),-99,B)   # tanpa ruang kepala
    G={}
    for i in range(A.shape[0]):
        for j in range(A.shape[1]):
            h,l=max(float(A[i,j]),-4.),max(float(B[i,j]),-4.); G[(i-N,j-M)]=[h] if abs(h-l)<.3 else [h,l]
    return G
OVER=[b for b in I.blocks if b['Name'] in OPEN]
def flood(G,start,ok,dist=False,step=2):
    import heapq
    seen={start:0}; todo=[(0,start)]
    while todo:
        d,(i,j,h)=heapq.heappop(todo)
        if d>seen[(i,j,h)]: continue
        for u,v in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            for k in G.get((i+u,j+v),()):
                c=(i+u,j+v,k); e=d+step*math.hypot(u,v)
                if ok(h,k,math.hypot(u,v)) and e<seen.get(c,1e9): seen[c]=e; heapq.heappush(todo,(e,c))
    return seen
def node(G,p,step=2): i,j=round(p[0]/step),round(p[2]/step); return (i,j,min(G[(i,j)],key=lambda h:abs(h-p[1])))
def report():
    bad=[]
    for g,items in I.groups.items():
        for k,v in items.items():
            x,y,z=v['Position']; hs=[]
            for up in (True,False): I.upper=up; I.memo=None; hs.append(I.height(x,z))
            if min(abs(h-y) for h in hs)>.05: bad.append(f'{g}.{k}: tinggi {y} lantai {hs}')
            I.upper=abs(hs[1]-y)>.1
            if y<-3: bad.append(f'{g}.{k}: di laut')
            if g!='Places' and any(I.height(x+u,z+w)>y+1.2 for u in (-2.5,0,2.5) for w in (-2.5,0,2.5)): bad.append(f'{g}.{k}: mepet balok')
    I.upper=True; H=raster(I.solid()); hh=lambda x,z:H[min(max(int(round(x+H.shape[0]//2)),0),H.shape[0]-1),min(max(int(round(z+H.shape[1]//2)),0),H.shape[1]-1)]
    flat=[r for r in I.blocks if not r.get('Shape')]
    for i,a in enumerate(flat):
        for b in flat[i+1:]:
            if a.get('Tone')==b.get('Tone') and a.get('Tone') in ('Sand','Grass') : continue   # setingkat = satu hamparan (sheet)
            if abs(a['Position'][1]+a['Size'][1]-b['Position'][1]-b['Size'][1])<.1 and I.overlap(a,b): bad.append(f"sebidang {a['Name']} {a['Position']} & {b['Name']} {b['Position']}")
    G=grid(); s=node(G,I.groups['Places']['Arrival']['Position'])
    walk=lambda a,b,q:b>-3.9 and abs(b-a)<=1.05*q; enemy=flood(G,s,walk)
    N=min(k[0] for k in G); player=flood(G,(N,min(k[1] for k in G),-4),lambda a,b,q:b-a<=7.4)
    lost={c for c in player if c[2]>-3.9 and c not in enemy and not any((c[0]+u,c[1]+v,k) in enemy and abs(k-c[2])<1.05 for u in (-1,0,1) for v in (-1,0,1) for k in G.get((c[0]+u,c[1]+v),()))}
    PK=[b for b in I.blocks if b['Name'] in ('Peak','Hull','Flank')]; lost={c for c in lost if not any(I.inside(c[0]*2,c[1]*2,b,1) for b in PK)}   # puncaknya berpenghalang
    while lost:
        todo=[lost.pop()]; grp=list(todo)
        while todo:
            i,j,h=todo.pop()
            for c in [c for c in lost if abs(c[0]-i)<=1 and abs(c[1]-j)<=1 and abs(c[2]-h)<1.5]: lost.discard(c); todo.append(c); grp.append(c)
        i,j,h=grp[len(grp)//2]; len(grp)>6 and bad.append(f'AI tidak bisa ke ({i*2}, {j*2}) lantai {h:.1f}, {len(grp)*4} stud2')
    back=flood(G,(N,min(k[1] for k in G),-4),lambda a,b,q:a-b<=7.4)   # dari mana saja bisa kembali ke laut
    stuck=[c for c in player if c not in back]; print('terjebak',len(stuck),stuck[:3])
    far=flood(G,node(G,(bx,by,bz)),walk); sec=lambda p:far.get(node(G,p),1e9)/16
    print('ke Beacon (detik):',' '.join(f'{g[0]}{k[1:]}={sec(v["Position"]):.0f}' for g in ('Tool','Guard','Enemy') for k,v in I.groups[g].items()))
    # tiap arah datang setara: tepi mudah dinaiki, tidak tertutup dinding, Beacon terlihat; celah laut dihitung terbuka
    table=[];seen=0
    for k in range(12):
        easy=wall=gap=0;best=1e9
        for t in range(-6,7):
            a=math.radians(30*k+t*30/13);dx,dz=math.sin(a),-math.cos(a);r=330;h=-99
            while r>120 and h<-50: r-=1;h=hh(dx*r,dz*r)
            if r<=122: gap+=1;continue
            easy+=h<=.1;p=h;st=False
            for q in range(1,46):
                n=hh(dx*(r-q),dz*(r-q));st=st or n-p>4;p=n
            wall+=st;c=(round(dx*(r-3)/2),round(dz*(r-3)/2))
            best=min([best]+[far.get((*c,h),1e9)/16 for h in G.get(c,())])
        a=math.radians(30*k);ex,ez=math.sin(a)*300,-math.cos(a)*300;ok=all(hh(ex+(bx-ex)*i/150,ez+(bz-ez)*i/150)<=12+(by+20-12)*i/150 for i in range(1,146));seen+=ok
        table.append(f'{30*k}: pantai {(easy+gap)/13:.0%} dinding {wall/13:.0%} celah {gap/13:.0%} {best:.0f}dtk {"lihat" if ok else "-"}')
        if (easy+gap)/13<.45 or wall/13>.45: bad.append('arah '+table[-1])
    if seen<8: bad.append('Beacon kurang terlihat')
    print(' | '.join(table)); print('Beacon terlihat dari',seen,'arah; balok',len(I.blocks),'tanaman',len(I.decor))
    print('\n'.join(bad) or 'BERSIH'); return bad
def draw(path):
    from PIL import Image
    def shade(h): return (40,110,150) if h<-50 else (232,214,168) if h<3 else tuple(int(c*(.45+.55*min(h/58,1))) for c in (120,200,90))
    out=[]
    for up in (True,False):
        I.upper=up; H=raster(I.solid(),2); im=Image.new('RGB',H.shape); im.putdata([shade(h) for h in H.T.ravel()])
        for g,c in (('Enemy',(230,40,40)),('Container',(120,70,20)),('Tool',(40,90,255)),('Mark',(255,220,0)),('Guard',(0,255,120)),('Places',(255,0,255))):
            for v in I.groups[g].values():
                if abs(I.height(v['Position'][0],v['Position'][2])-v['Position'][1])<.2:
                    for u in (0,1):
                        for w in (0,1): im.putpixel((int(v['Position'][0]/2+im.width/2)+u,int(v['Position'][2]/2+im.height/2)+w),c)
        for d in I.decor: im.putpixel((int(d['Position'][0]/2+im.width/2),int(d['Position'][2]/2+im.height/2)),(10,60,20))
        out.append(im.resize((im.width*2,im.height*2),0))
    s=Image.new('RGB',(out[0].width*2,out[0].height)); s.paste(out[0],(0,0)); s.paste(out[1],(out[0].width,0)); s.save(path); I.upper=True
if __name__=='__main__':
    if '--debug' in sys.argv:
        G=grid(); f=flood(G,node(G,(bx,by,bz)),lambda a,b,q:b>-3.9 and abs(b-a)<=1.05*q)
        for t in range(0,21): x=N2['Position'][0]+(t-10)*5.2*math.cos(math.radians(-N2['Yaw'])); z=N2['Position'][2]+(t-10)*5.2*math.sin(math.radians(-N2['Yaw'])); print(round(x),round(z),G[(round(x/2),round(z/2))],node(G,(x,42,z)) in f)
    bad=report()
    if '--map' in sys.argv: draw(sys.argv[sys.argv.index('--map')+1])
    if '--write' in sys.argv and not bad: I.write('CorsairsHollow')
