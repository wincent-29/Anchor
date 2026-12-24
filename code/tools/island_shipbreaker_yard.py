# Denah awal Shipbreaker Yard (T2_ShipbreakerYard). Dari code/: python tools/island_shipbreaker_yard.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 6): galangan datar di tengah (Y 5) dengan monolith rusak. Satu kapal besar terbelah dua:
# haluan di timur laut, buritan di barat daya, ujung potongannya sama-sama menganga ke galangan. Di sela dan di luarnya
# enam kawasan rendah (Y 2,4-3,6) yang turun ke pantai di segala arah.
# Rev 2 (user 2026-12-24, "galangan tersembunyi"): tiga bukit batu lepas menutup galangan dari utara (Y 16,8), barat (Y 13,2), dan
# tenggara (Y 10,6). Galangan baru terbuka di sela-selanya, dan dari sela itu pula musuh kabut datang. Tiap bukit bisa dinaiki.
# Tanaman = set MistForest (Assets.ThemePlants); kotak daun hanya tampil di layout polos.
import math, sys; sys.path[:0]=['tools','assets/models/source']
from island_kit import Island
OPEN=('ShedRoof','CraneArm')   # di atas kepala: bukan lantai
K=1.32   # user 2026-12-24: luas 1,75x denah pertama (280 x 240). Angka letak di bawah = denah pertama, dikali K di sini
class Yard(Island):
    def terrace(s,x,z,w,d,top,yaw=0,label=None): return super().terrace(x*K,z*K,w*K,d*K,top,yaw,label)
    def pad(s,x,z,w,d,h,y): return super().pad(x*K,z*K,w*K,d*K,h,y)
    def ramp(s,b,side,offset,width,bottom): return super().ramp(b,side,offset*K,width*1.15,bottom)
    def solid(s): return [b for b in super().solid() if b['Name'] not in OPEN]
W,Z=370,318
I=Yard(W,Z); D='RockDark'
hill=lambda *q: Island.terrace(I,*q); climb=lambda *q: Island.ramp(I,*q)   # angka asli, tanpa pengali K
# --- pantai: 3 tingkat pasir (0, -1, -2), beda 1. Pelat -2 hanya di luar pelat -1
LOW,MID=-2.0,-1.0
TILT=(6,-5,8,-7,4,-8,5,-4)
for side in range(4):
    span,edge=((W,Z/2),(Z,W/2))[side%2]; n=round(span/36); q=span/n
    for i in range(n):
        t=-span/2+q*(i+.5)+(3,-4,2,0)[(i+side)%4]; low=(i+side)%2==0; k=TILT[(i*3+side)%8]
        def put(out,w,d,top):
            x,z=((t,-(edge+out)),(edge+out,t),(-t,edge+out),(-(edge+out),-t))[side]
            I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        far=(0,6,3,8,1)[(i*2+side)%5]; put(far,38,20,MID if low else 0)
        if low: put(far+12,28,14,LOW)
for x,z,w,d,y in ((184,-158,38,28,-38),(183,158,40,26,37),(-184,158,36,30,-44),(-185,-157,40,26,36)): I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)   # sudut
# --- galangan & kawasan
G=I.terrace(0,0,86,74,5,-6,'Breaking Yard')
T=I.terrace(-76,-66,70,50,3.2,11,'Timber Yard'); L=I.terrace(8,-84,64,42,3.5,-8)
S=I.terrace(95,10,56,58,2.8,8,'Slipway'); H=I.terrace(62,78,70,44,3.4,-11,'Shipwright\'s Workshop')
O=I.terrace(-22,84,64,48,2.6,8,'Watch Post'); V=I.terrace(-101,8,50,58,3,-10,'Salvage Heap')
F=I.terrace(112,-84,36,38,2.4,16,'Cargo Flats')
I.ramp(G,'-z',-4,18,0); I.ramp(G,'+z',8,18,0); I.ramp(G,'+x',6,16,0); I.ramp(G,'-x',-6,16,0); I.ramp(G,'-z',-31,12,0); I.ramp(G,'+z',33,12,0)
I.ramp(T,'-z',8,14,0); I.ramp(T,'-x',-4,14,0); I.ramp(T,'+x',8,14,0)
I.ramp(L,'-z',-14,14,0); I.ramp(L,'-x',4,12,0); I.ramp(L,'+z',10,14,0); 
I.ramp(S,'+x',2,26,-1); I.ramp(S,'-z',-6,14,0); I.ramp(S,'+z',6,14,0); I.ramp(S,'-x',-2,14,0)
I.ramp(H,'+z',-12,14,0); I.ramp(H,'-z',6,14,0); I.ramp(H,'-x',2,12,0)
I.ramp(O,'+z',10,14,0); I.ramp(O,'-x',4,12,0); I.ramp(O,'-z',4,14,0)
I.ramp(V,'-x',4,14,0); I.ramp(V,'+x',21,14,0)
I.ramp(F,'-z',-4,12,0); I.ramp(F,'+x',6,12,0); I.ramp(F,'+z',4,12,0)
# --- tiga bukit: kaki -> punggung -> puncak tempat melihat galangan. Punggung hanya masuk 1,5-3 stud ke bawah puncak & lebih sempit,
# supaya bibir rumputnya tidak menembus muka tebing puncak
N1=hill(-1.5,-107,29,28,9.6,-3); N2=hill(27,-107.5,31,31,16.8,5,'Lookout Hill'); N3=hill(19,-93,36,17,10.1,-11)
W1=hill(-134,-37,52,35,8.8,6); W2=hill(-98,-36,27,37,15.4,-3,'Gull Rock'); W3=hill(-99,-55,32,16,9.3,13); W4=hill(-149.8,-41,24,26,13.4,2)
S0=hill(151,91,60,54,3.6,5); S1=hill(143,83.5,35,35,11.2,-12,'Broken Tooth'); S3=hill(134,98,22,19,15.4,9)
R0=hill(-143,99,60,50,3.2,9); R1=hill(-149,102,36,31,9.4,-8,'Salvage Bluff')   # dua bahu rendah: barat daya & selatan
P1=hill(24,117,28,44,8.9,-7,'South Bluff')
MAIN=[climb(N1,'-x',2,14,3.5),climb(W1,'+z',14,14,3.0),climb(S1,'+x',-2,14,3.6),climb(R1,'+x',-4,13,3.2)]
climb(N1,'-z',0,12,3.5); climb(N2,'-x',0,12,9.6); climb(W1,'-z',9,13,3.2); climb(W2,'-x',0,12,8.8); climb(W4,'+x',0,11,8.8); climb(S3,'+x',0,11,11.2); climb(S1,'+z',11,12,3.6)
climb(S0,'+x',4,14,0); climb(S0,'+z',6,14,0); climb(R0,'-x',6,14,0); climb(R0,'+z',-10,14,0); climb(R0,'-z',-8,13,0); climb(R1,'-z',4,12,3.2)
climb(P1,'-x',-14,12,2.6); climb(P1,'+x',-11,11,3.4)
for b in MAIN:   # tanjakan utama membaur jadi bukit (Island_SOP 2.2)
    q=I.flank(b)
    if q: print('sisi tanpa bukit',b['Position'],q)
# --- kapal terbelah: bentuknya di source/shipbreaker_hull.py. t = sepanjang badan kapal dari pusat galangan (+ = haluan), s = ke samping
import shipbreaker_hull as SH
from shipbreaker_hull import YAW,UX,UZ,VX,VZ
def ship(name,t,s,w,l,top,tone='Hull'): x,z=SH.xz(t,s); return I.rock(x,z,w,l,top,YAW,tone,name)
for q in (1,-1):   # ruang palka terbuka di tiap potongan: lantai, dua dinding, sekat belakang = badan pejal
    ship('Hold',q*74.85,0,31.7,45.7,5.12,'HullDark')   # menjorok ke galangan supaya tidak ada kantong di sudutnya
    for s in (-1,1): ship('HullWall',q*83.8,s*16.4,4.2,26.4,SH.rail(q*90),'Hull')
    for t,h in ((65.3,28.8),(53.5,22.2)):   # rusuk: sela 9 stud, bisa dilewati pemain & musuh
        for s in (-1,1): ship('HullRib',q*t,s*16.6,3,2.8,h,'HullDark')
    E=SH.BOW if q>0 else SH.STERN
    for i,(t0,t1) in enumerate(zip(E,E[1:])):   # badan: inti di tengah + panel samping yang mengikuti lengkung lambung
        m=(t0+t1)/2; h0,h1=SH.half(t0),SH.half(t1); top=SH.rail(m)+.14*(i%3); w=2*min(h0,h1)-3
        ship('Hull',m,0,w,abs(t1-t0)+.4,top-3)
        for s in (-1,1):
            (x0,z0),(x1,z1)=SH.xz(t0,s*(h0-1.5)),SH.xz(t1,s*(h1-1.5))
            I.rock((x0+x1)/2,(z0+z1)/2,3,math.dist((x0,z0),(x1,z1))+1,top+(.06 if s>0 else -.02)*2,math.degrees(math.atan2(x1-x0,z1-z0)),'Hull','Hull')
ship('Hull',150.4,0,8,4,33.9); ship('Hull',-135.6,0,2*SH.half(-137)-1,3,41.5)
ship('Mast',121.4,0,3.4,3.4,69.6,'Trunk')['Label']='Bow Wreck'; ship('Mast',-108.2,0,3.4,3.4,55.2,'Trunk')['Label']='Stern Wreck'
# --- bengkel tukang kapal: atap di atas tiang, terbuka di semua sisi
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
BX,BZ,BY=70*K,79*K,-11
for lx in (-18,18):
    for lz in (-12,12): px,pz=turn(BX,BZ,BY,lx,lz); I.rock(px,pz,2,2,15.4,BY,'Trunk','Post',2.9)
for q in (-1,1): px,pz=turn(BX,BZ,BY,0,q*7.75); I.add('ShedRoof',(43,7,15.5),(px,15.4,pz),'Ramp',BY+(0 if q<0 else 180),'CanvasDark')
# --- pos jaga: pagar kayu dengan bukaan lebar di tiap sisi, terbuka ke laut; gudang senjata berjeruji di sudutnya
PX,PZ,PY=-22*K,84*K,8
def post(name,lx,lz,w,d,h,tone='Trunk'): px,pz=turn(PX,PZ,PY,lx*K,lz*K); w,d=(max(v*K,2) if v>2 else 2 for v in (w,d)); return I.rock(px,pz,w,d,2.6+h,PY,tone,name,2.1)
for lx,lz,w,d in ((-20,-17,14,2),(20,-17,14,2),(-23,17,8,2),(-27,-11,2,10),(-27,11,2,10)): post('Palisade',lx,lz,w,d,9)
post('Armory',-20.5,-10.5,11,11,9.4,'HullDark')['Label']='Locked Armory'
# --- derek galangan: tiang di pinggir arena, lengannya jauh di atas kepala
for x,z,y in ((-31,-25,40),(32,24,215)):
    x,z=x*K,z*K; I.rock(x,z,3.6,3.6,38,y,'Trunk','Crane'); px,pz=turn(x,z,y,0,-8); I.add('CraneArm',(2,2,24),(px,36,pz),None,y,'Trunk')
# --- tumpukan kayu & barang bongkaran: >= 8 stud di atas pijakan
for x,z,w,d,y in ((-54,-78,8,16,8),(-112,24,14,10,20),(92,-12,14,8,-10),(118,-74,12,9,12),(47,93,8,14,-4)):
    x,z=x*K,z*K; b=I.height(x,z); I.rock(x,z,w*1.15,d*1.15,b+8.8,y,'Trunk' if x<0 else 'HullDark','LogPile',b-.6)
for x,z,w,d,y in ((-86,-56,14,2,24),(-62,-64,2,12,14),(-96,6,12,2,-20),(84,22,2,12,18),(-8,66,2,9,0),(46,66,12,2,10),(-54,-46,12,2,30),(30,-58,2,10,-25),(66,30,11,2,15),(-70,42,2,10,20),(86,-34,10,2,-35),(-122,80,2,11,40),(20,104,12,2,-18)):
    x,z=x*K,z*K; b=I.height(x,z); I.rock(x,z,w,d,b+.95,y,'Trunk','CampLog',b-.5)
# --- lantai hutan di sela kawasan
for x,z,w,d,h,y in ((-28,-60,24,28,.7,6),(-62,-24,26,22,.6,-7),(62,-2,16,30,.55,5),(-114,-34,34,22,.7,-6),(-78,96,30,28,.65,-5),(20,58,26,18,.66,6),(74,-102,30,20,.6,6),(120,-44,26,28,.55,-5),(-40,-104,26,18,.5,5),(-58,20,18,26,.5,4),(40,-118,34,14,.5,-4),(-26,116,30,10,.55,5),(100,104,34,22,.65,-8),(-104,-116,22,18,.55,9),(42,-46,14,18,.5,-7),(-34,48,14,12,.5,9)): I.pad(x,z,w,d,h,y)
# --- batu: puncak lepas dengan sela pandang
for x,z,w,d,t,y in ((166,-45,14,13,21,-18),): I.rock(x,z,w,d,t,y,D,'Peak',.7)
# mahkota batu di tiap bukit: siluet dari laut & penutup galangan; menyatu dengan kulit tebing (cliff_kit PEAKS)
# pilar dari kaki tebing sampai melewati puncaknya: (x, z, lebar, dalam, puncak, putaran, kaki)
for x,z,w,d,t,y,b in ((41,-119,15,14,30,24,4),(-15,-93,9,8,18.4,-20,4),(-93,-12.5,14,16,26,-9,.7),(-97.5,13,12,15,15.4,14,.7),(-72,-86.5,13,12,17,22,.7),(112,129,15,12,17.5,-9,.7),(-159,-53,15,14,25,16,.7),(-121,-54,8,9,17.6,30,4),(127,105,13,14,26,12,4),(-164,112,14,13,22,-14,4),(33,136,12,11,19.5,20,.7),(168,-131.5,15,13,21,28,.7)): I.rock(x,z,w,d,t,y,'Rock','Peak',b)
# --- pohon (balok polos)
def tree(x,z,h,y):
    x,z=x*K,z*K; b=I.height(x,z); I.add('TreeTrunk',(4,h,4),(x,b-.5,z),None,y,'Trunk'); c=h*.62
    I.add('TreeLeaves',(c,h*.34,c*.86),(x,b+h*.72,z),None,y+12,'Leaves'); I.add('TreeLeaves',(c*.66,h*.24,c*.7),(x+1.5,b+h*1.03,z-1),None,y+40,'Leaves')
for x,z,h,y in ((-25,-66,30,20),(-14,-96,27,15),(60,-88,26,40),(128,-50,28,20),(-20,-58,26,65),(62,8,25,45),(-60,14,25,30),(-88,100,30,25),(-68,86,24,60),(14,60,24,20),(26,57,25,35),(-128,-10,25,25),(112,-42,24,65),(122,30,26,50),(-104,-115,27,25),(60,112,28,30),(-109,-20,22,40),(4,-89,24,30),(119,54,22,55),(-117,68,24,10),(14,86,23,70)): tree(x,z,h,y)
# --- titik isi. Penjaga galangan dulu (E01-E06), lalu per kawasan; jumlah & jenisnya diputuskan user
at=lambda *q:[(round(x*K,2),round(I.height(round(x*K,2),round(z*K,2)),3),round(z*K,2)) for x,z in q]
I.groups['Places']={'Beacon':dict(Position=(0,5,0)),'Arrival':dict(Position=at((-14,-114))[0])}
I.points('Enemy','E',at((-13,-9),(13,-9),(-13,10),(13,10),(0,-18),(0,18), (-84,-66),(-72,-74),(-67,-66.3),(-95.5,-60.6), (88,2),(100,14),(94,26),(106,2),
    (-22,78),(-12,88),(-30,90),(-20,96),(-10,79), (-106,8),(-94,14),(-110,12),(-100,28), (112,-82),(106,-74)))
I.points('Tool','T',at((66*UX,66*UZ),(-66*UX,-66*UZ),(-38,88),(18,-82),(-104,-60),(79,63.4),(112,18),(-116,-4)))
I.points('Container','C',at((63*UX+7*VX,63*UZ+7*VZ),(-63*UX+7*VX,-63*UZ+7*VZ),(-28,2),(28,4),(-56,-52),(-84,-82),(-3,-73.5),(-11,-88),(80,-8),(92,34),(72,94),(47.6,78.7),(-2,96),(-26,70),(-88,30),(-100,33),(120,-90),(98,-80),(-124,61),(103.6,71)))
I.points('Mark','M',at((-37,-80),(118,-54),(-78,104),(101.5,90),(-130.5,-21),(34,108)))
I.points('Guard','G',at((65.4,60.8)))
I.points('FogSpawn','F',at((-54,-34),(20,-52),(72,-34),(60,38),(-6,54),(-68,34),(-64,4),(52,-10)))

# --- pohon & semak MistForest: jenis pohon bergilir, tingginya mengikuti balok batangnya
TRUNKS=[b for b in I.blocks if b['Name']=='TreeTrunk']; KINDS=('MistGiant','MistStilt','MistGiant','MistSnag')
P=(('MistMushroom','MistMoss','MistFern'),('MistFern','MistMoss','MistFern','MistMushroom'),('MistMoss','MistFern'),('MistFern','MistFern','MistMoss'))
SPOTS=[(b['Position'][0]/K+u,b['Position'][2]/K+v,5,3) for i,b in enumerate(TRUNKS) for u,v in (((7,3),(-4,-6),(3,7))[i%3],)]+[   # semak di kaki pohon, lalu di pinggir kawasan
    (-100,-84,7,4),(-50,-50,6,4),(-60,-84,6,4),(-100,-52,6,3),(28,-98,6,4),(-16,-72,6,3),(30,-72,6,3),(74,-12,6,4),(116,30,6,4),(114,-10,6,3),(78,34,6,4),
    (94,96,6,4),(36,64,6,4),(34,90,6,3),(88,62,6,3),(-50,102,6,4),(4,102,6,3),(6,66,5,3),(-118,-14,6,4),(-82,-14,6,3),(-120,30,6,3),(-84,34,6,4),(126,-96,5,3),(100,-68,5,3),(98,-98,5,3),
    (-38,-34,5,3),(36,-32,5,2),(-38,30,4,2),(38,32,5,3),(-34,48,6,4),(42,-46,5,3),(-58,20,6,4),(-116,54,7,4),(112,60,7,4),(74,-102,7,4),(-40,-104,6,4),(100,104,7,4)]
SPOTS+=[(x/K,z/K,q,n) for x,z,q,n in ((-145,-32,6,4),(-112,-58,5,3),(-160,95,5,3),(-140,112,5,4),(20,128,6,4),(30,112,5,3),(30,-90,5,3),(-8,-112,5,3),(150,72,6,4),(174,108,6,3),(134,93,4,2),(-126,82,6,4),(60,-90,5,3),(100,-140,6,3),(70,-158,6,3),(142,140,6,3))]   # di bukit & kakinya
for x,z,q,n in SPOTS: I.cluster(x*K,z*K,q*K,n,P[int(abs(x*5+z*3))%4])
KEEP=[b for b in I.blocks if b['Name'] in ('Hull','HullWall','HullRib','Hold','Post','Palisade','Armory','Crane','LogPile','CampLog','Peak')]
near=lambda x,z:[I.height(x+u,z+v) for u,v in ((2.2,0),(-2.2,0),(0,2.2),(0,-2.2))]
I.decor[:]=[d for d in I.decor for x,y,z in (d['Position'],) if not any(I.inside(x,z,b,1.8) for b in KEEP) and min(near(x,z))>y-.35]
for i,b in enumerate(TRUNKS):   # kolisi batang mengikuti model pohonnya (sama dengan Old Campsite)
    name=KINDS[i%4]; x,y,z=b['Position']; scale=round(b['Size'][1]/(27 if name=='MistGiant' else 26),2); w=dict(MistGiant=4.2,MistStilt=3.4,MistSnag=3)[name]*scale
    b['Size']=(round(w,2),12 if name=='MistStilt' else b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(3.2 if name!='MistStilt' else 6)**2]
    I.decor.append(dict(Name=name,Position=(x,round(y+.45,2),z),Yaw=(i*137)%360,Scale=scale))
I.shrub(('MistFern','MistMoss','MistFern'))   # semak di lereng bukit tanjakan utama
for d in I.decor[-6:]:
    if d['Name'] in ('MistFern','MistMoss') and d['Scale']>1.05: d['Scale']=round(d['Scale']*.62,2)   # shrub() memakai ukuran pakis Fortress
def report():
    bad=[]; P=lambda g:[(k,v['Position']) for k,v in I.groups[g].items()]; E=P('Enemy')
    zone=lambda i:next(n for n,k in enumerate((6,10,14,19,23,25)) if i<k)
    for i,(a,p) in enumerate(E):
        for j,(b,q) in enumerate(E):
            d=math.hypot(p[0]-q[0],p[2]-q[2])
            if i<j and zone(i)!=zone(j) and d<60: bad.append(f'{a}-{b}: beda kelompok hanya {d:.0f} stud')
    for k,p in P('FogSpawn'):
        if math.hypot(p[0],p[2])<45: bad.append(f'{k}: terlalu dekat monolith')
    for b in (N2,W2,S1):   # tempat melihat galangan: >= 50 stud dari musuh terdekat
        x,_,z=b['Position']; d,k=min((math.hypot(p[0]-x,p[2]-z),k) for k,p in E); print('puncak',b['Label'],'musuh terdekat',k,round(d))
    far=I.walk_from(0,0); c=lambda p:far.get((round(p[0]/2),round(p[2]/2)),1e9)
    print('jalan dari monolith (detik):',' '.join(f'{g[0]}{k[1:]}={c(p)/16:.1f}' for g in ('FogSpawn','Tool','Guard') for k,p in P(g)))
    clear=[r for r in range(4,70) if all(abs(I.height(math.cos(t/30*math.pi)*r,math.sin(t/30*math.pi)*r)-5)<.2 for t in range(60))]
    print('tanaman',len(I.decor)); print('arena datar & kosong sampai jari-jari',next((r-1 for r in range(4,70) if r not in clear),69)); print('\n'.join(bad)); return bad
if __name__=='__main__':
    I.far=18   # Tipe 2: pantai -> Beacon 10-18 detik (Island_SOP 3)
    bad=I.check()+report()
    if not bad and '--write' in sys.argv: I.write('ShipbreakerYard')
