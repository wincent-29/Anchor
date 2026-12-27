# Denah awal Sailor's Rest (T2_SailorsRest). Dari code/: python tools/island_sailors_rest.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (Island_SOP 2.3 & 6): satu bukit makam di tengah. Jalan makam melilit bukit satu putaran penuh, dari rumah api di kaki
# selatan (Y 4) sampai monolith di puncak (Y 25), tepat di atas rumah api tadi. Tiga jalan potong: lereng timur, lereng tugu
# (utara), dan jalan barat lewat bahu bukit. Tanah lapang di utara = arena kapten kabut (haluan kapal raksasanya dihapus user 2026-12-27).
# Kutub: az 0 = -Z, 90 = +X. Balok lingkar: -z = ke luar, +x = arah az bertambah. Rute naik = az berkurang.
import math, random, sys; sys.path[:0]=['tools','assets/models/source']
from island_kit import Island
ABOVE=('ShedRoof','Mast')   # di atas kepala: bukan lantai
class Rest(Island):
    def solid(s): return [b for b in super().solid() if b['Name'] not in ABOVE]
    look=False   # penopang tebing (BendRock) & nisan dijaga penghalang tak terlihat di game (NoStand): bukan pijakan, tetapi tidak menutup pandangan
    def surface(s,b,x,z): return 60 if b['Name'] in ('BendRock','GraveMarker') and not s.look else super().surface(b,x,z)
    def around(s,*a,**k):
        m=s.memo; s.look=True; s.memo=None if m is None else {}
        try: return super().around(*a,**k)
        finally: s.look=False; s.memo=m
    bins=None
    def _height(s,x,z):   # sama dengan induknya, tetapi hanya memeriksa balok di petak 16 stud itu (pemeriksaan jauh lebih cepat)
        if s.memo is None: return super()._height(x,z)
        if s.bins is None or s.bins[0]!=len(s.blocks):
            g={}
            for b in s.solid():
                q=math.hypot(b['Size'][0],b['Size'][2])/2; X,_,Z_=b['Position']
                for i in range(int((X-q)//16),int((X+q)//16)+1):
                    for j in range(int((Z_-q)//16),int((Z_+q)//16)+1): g.setdefault((i,j),[]).append(b)
            s.bins=(len(s.blocks),g)
        top=0 if abs(x)<s.w/2 and abs(z)<s.d/2 else -99
        for b in s.bins[1].get((int(x//16),int(z//16)),()):
            if s.inside(x,z,b): top=max(top,s.surface(b,x,z))
        return top
W,Z=370,318; I=Rest(W,Z); D='RockDark'
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
def polar(az,r): a=math.radians(az); return math.sin(a)*r*1.12, -math.cos(a)*r
# --- pantai: 3 tingkat pasir (0, -1, -2), beda 1
LOW,MID=-2.0,-1.0; TILT=(5,-7,8,-4,6,-8,4,-5)
for side in range(4):
    span,edge=((W,Z/2),(Z,W/2))[side%2]; n=round(span/36); q=span/n
    for i in range(n):
        t=-span/2+q*(i+.5)+(-3,2,4,-1)[(i+side)%4]; low=(i+side)%2==0; k=TILT[(i*3+side*5)%8]
        def put(out,w,d,top):
            x,z=((t,-(edge+out)),(edge+out,t),(-t,edge+out),(-(edge+out),-t))[side]
            I.shore(x,z,*((w,d) if side%2==0 else (d,w)),top,k)
        far=(5,0,7,2,4)[(i*2+side)%5]; put(far,38,20,MID if low else 0)
        if low: put(far+12,28,14,LOW)
for x,z,w,d,y in ((184,-158,38,28,-38),(183,157,40,26,35),(-184,158,36,30,-44),(-185,-157,40,26,36)): I.rock(x,z,w,d,MID,y,'Sand','Shore',-14.4)
# --- bukit: enam teras melilit, lalu puncak. (az, jarak, panjang, dalam, tinggi, putaran tambahan, nama)
TOP=25.0
RING=[(202,58,84,60,4.6,3,None),(143,60,74,60,8.0,-4,"Lower Graves"),(86,62,74,60,11.4,4,"East Graves"),
      (30,66,90,80,14.8,-2,"Captain's Ground"),(-32,60,80,62,18.2,4,"North Graves"),(-92,61,72,58,21.6,-3,"Last Mile")]
S=[]
for az,r,w,d,y,t,label in RING: x,z=polar(az,r); S.append(I.terrace(x,z,w,d,y,-az+t,label))
for k in range(5):   # sudut luar di antara dua teras: menutup celah & jadi bahu tanjakan jalan
    (a0,_,_,_,y0,_,_),(a1,*_)=RING[k:k+2]; x,z=polar((a0+a1)/2+3,79); I.terrace(x,z,38,40,y0-.3,-(a0+a1)/2+6,name='Terrace')
CROWN=I.terrace(0,0,82,70,TOP,5,"Watch Hill")
# bahu bukit di barat & barat laut: memecah dinding tinggi jadi dua undakan
WS=I.terrace(-104,-2,44,94,10.4,4); NS=I.terrace(-78,-76,74,58,9.2,33)
# --- kawasan rendah
F=I.terrace(-40,112,86,56,3.9,-5,'Fire House')
A=I.terrace(104,100,76,58,3.2,8,'Driftwood Landing')
K=I.terrace(144,2,48,68,2.8,-6,'Keel Garden')
E_=I.terrace(126,-98,62,48,3.0,10,'Lost Crew')
N=I.terrace(14,-130,72,36,2.6,-5)
Q=I.terrace(-116,-112,66,46,3.3,9,'Quiet Corner')
G=I.terrace(-150,6,44,62,2.9,-4,"Gravekeeper's Hut")
B=I.terrace(-130,96,54,48,2.7,-9)
for b,s,o,w,y in ((F,'+z',-10,18,0),(F,'-x',2,16,0),(F,'+x',6,16,0),(A,'+z',8,18,0),(A,'+x',-4,16,0),(A,'-z',-16,14,0),(A,'-x',10,14,0),
    (K,'+x',6,22,-1),(K,'-z',-4,14,0),(K,'+z',6,14,0),(E_,'-z',8,16,0),(E_,'+x',-4,14,0),(E_,'-x',2,14,0),(E_,'+z',-8,14,0),(N,'-z',-12,18,0),(N,'+x',2,12,0),(N,'-x',0,12,0),
    (Q,'-z',-8,16,0),(Q,'-x',4,16,0),(Q,'+z',-14,14,0),(G,'-x',-6,20,-1),(G,'-z',4,14,0),(G,'+z',-2,14,0),(B,'+z',6,16,0),(B,'-x',-4,14,0),(B,'-z',6,14,0),(B,'+x',-6,14,0)): I.ramp(b,s,o,w,y)
ROAD=[I.ramp(S[k+1],'+x',o,20,S[k]['Position'][1]+S[k]['Size'][1]) for k,o in enumerate((2,0,-2,2,0))]+[I.ramp(CROWN,'-x',2,20,21.6)]   # jalan utama
CUTS=[I.ramp(CROWN,'+x',-9,13,11.4),I.ramp(CROWN,'-z',-10,13,14.8)]   # jalan potong: timur, lalu tugu
OUT=[I.ramp(S[1],'-z',4,16,0),I.ramp(S[2],'-z',-8,16,2.8),I.ramp(S[3],'-z',-24,16,0),I.ramp(S[4],'-z',4,15,9.2),I.ramp(NS,'-z',-6,16,0),I.ramp(WS,'+z',-2,15,0),I.ramp(WS,'-x',-20,15,2.9),I.ramp(S[0],'+x',-8,16,0)]   # naik dari luar
for q in ROAD[1:]+CUTS+OUT:
    e=I.flank(q,ledge=False)
    if e: print('sisi tanpa bukit',q['Position'],e)
# --- rumah api: atap di atas dua dinding ujung; kedua sisi panjangnya terbuka, tungku berdiri di tengah
FX,FZ,FY=-42,112,-5; fb=3.9
def part(c,name,lx,lz,w,h,d,y,yaw=0,tone='RockLight',shape=None): x,z=turn(c[0],c[1],c[2],lx,lz); return I.add(name,(w,h,d),(x,y,z),shape,c[2]+yaw,tone)
FC=(FX,FZ,FY); part(FC,'Dais',0,0,40,1.4,30,fb-.5)
for q in (-1,1): part(FC,'HallWall',q*16,0,2.4,12.6,22,fb+.4)
for q in (-1,1): part(FC,'ShedRoof',0,q*6.75,39,8,13.5,fb+13,0 if q<0 else 180,'CanvasDark')['Shape']='Ramp'
part(FC,'Hearth',0,0,7,26,6,fb+.4,0,D)['Label']='Warning Fire'
# --- rumah penjaga makam: gubuk pejal, pintunya hanya gambar; atap pelana
HC=(-152,14,-94); hb=2.9
part(HC,'HallCore',0,0,20,11,14,hb-.5,0,'HullDark')
for q in (-1,1): part(HC,'HallRoof',0,q*4.5,24,6.5,9,hb+10.4,0 if q<0 else 180,'CanvasDark','Ramp')
# --- makam kapten: pelataran batu rendah + batu nisan besar di ujungnya; musuh bangkit di depannya. Makam awak: lihat bawah
def stone(x,z,y,w,h,d): I.rock(x,z,w,d,I.height(x,z)+h,y,D,'GraveMarker',I.height(x,z)-.5)   # >= 4,5 di atas tanah: dijaga NoStand
def tomb(x,z,y,w,h):
    b=I.height(x,z); I.add('Dais',(13,1.35,17),(x,b-.5,z),None,y,'RockLight'); stone(*turn(x,z,y,0,5.6),y,w,h,1.7)
TOMBS=[(*polar(148,74),30,5.4,8.6),(*polar(92,80),100,6.2,7.4),(*polar(-38,74),215,4.8,9.2),(-116,-116,190,5.8,8.0),(134,-104,150,5.0,8.8),(-134,98,300,6.0,7.8)]
for t in TOMBS: tomb(*t)
# --- tiang lentera padam sepanjang jalan utama (tepi luar), dari rumah api sampai puncak
TRAIL=[(-14,84),polar(170,80),polar(120,82),polar(62,84),polar(52,58),polar(-8,56),polar(-62,78),polar(-76,52),(-34,20)]
for i,(x,z) in enumerate(TRAIL): b=I.height(x,z); I.rock(x,z,1.4,1.4,b+9.6,i*37%90,'Trunk','LampPost',b-.5)
# --- penopang batu di kaki tebing selatan puncak: memecah tembok rata di atas rumah api (dalamnya <= 3,3; tingginya tak sama)
for lx,top,w,d in ((-37,11.5,8.6,2.9),(-27,17.8,10.4,2.6),(-10,12.6,7.8,2.7),(-3,15.2,9.4,3.3),(14,19.8,11,2.5),(25,13.4,8.6,3.2),(35,16.4,8.6,2.8)):
    x,z=turn(0,0,5,lx,35+d/2-.6); I.add('BendRock',(w,top-1,d+1.2),(x,1,z),None,5,'RockDark')
# --- padang di sela kawasan
for x,z,w,d,h,y in ((66,-126,50,42,.7,8),(88,-106,40,34,.88,-7),(164,-54,36,54,.55,6),(160,54,42,44,.7,-8),(118,50,40,40,.88,-9),(44,124,52,42,.55,7),(66,146,44,20,.75,-4),(-100,134,48,30,.7,6),(-166,58,34,54,.7,-7),(-168,-62,32,56,.55,8),(-140,-64,44,38,.75,-9),(-56,-132,46,38,.65,7),(166,118,28,42,.55,9),(148,-140,46,20,.75,-6),(-106,58,40,34,.5,10),(-84,-138,30,20,.85,-6),(-168,122,26,34,.6,7),(8,100,30,40,.8,6)): I.pad(x,z,w,d,h,y)
# --- batu alam lepas: di sudut lilitan bukit & di sela kawasan, tidak berjajar
for x,z,w,d,t,y,c in ((*polar(254,68),13,12,34,20,D),(*polar(174,93),11,12,17,-24,'Rock'),(*polar(59.5,92),16,16,24.5,14,D),(*polar(-62,96),14,13,29.5,-18,'Rock'),(170,84,12,13,18,22,D),(-176,-92,11,10,14,-16,'Rock'),(-88,-146,11,12,16,28,D),(150,-150,11,10,14,-30,'Rock'),(76,146,11,10,15,16,D)): I.rock(x,z,w,d,t,y,c,'Peak')
def boulder(x,z,w,d,h,y,tone=D): b=I.height(x,z); I.rock(x,z,w,d,b+h,y,tone,'Boulder',b-.6)
for a in ((30,24,7,6,9,20),(-26,-26,6.5,7,9.4,-30),(78,84,7,8,9.2,24),(-104,-128,7,7,9,-14)): boulder(*a)
# --- pohon MistForest (balok polos; kotak daun hanya tampil di layout polos)
KINDS=('MistGiant','MistStilt','MistGiant','MistSnag')
def tree(x,z,h,y):
    b=I.height(x,z); I.add('TreeTrunk',(4,h,4),(x,b-.5,z),None,y,'Trunk'); c=h*.62
    I.add('TreeLeaves',(c,h*.34,c*.86),(x,b+h*.72,z),None,y+12,'Leaves'); I.add('TreeLeaves',(c*.66,h*.24,c*.7),(x+1.5,b+h*1.03,z-1),None,y+40,'Leaves')
TREES=((-78,128,27,20),(-68,136,24,60),(24,106,25,35),(36,120,26,10),(48,136,24,50),(134,116,27,25),(140,104,23,70),(82,122,25,15),(166,46,26,40),(166,-30,25,20),(168,-56,27,55),(168,-108,25,30),(100,-116,26,65),(70,-134,27,15),(82,-116,23,45),
    (46,-140,24,25),(-36,-128,26,35),(-56,-138,25,60),(-144,-104,27,20),(-140,-68,25,40),(-172,-58,24,10),(-170,44,26,30),(-168,72,24,65),(-158,116,27,25),(-104,132,24,50),(-82,66,25,15),(-90,-116,24,30),(120,30,24,20),(*polar(118,62),24,30),(*polar(-30,46),23,20))
for t in TREES: tree(*t)
# --- titik isi. Musuh: puncak (E01-04), rumah api (E05-09), Driftwood Landing (E10-12), tugu (E13-14)
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
f=lambda lx,lz: turn(*FC,lx,lz)
I.groups['Places']={'Beacon':dict(Position=(0,TOP,0)),'Arrival':one(-6,146),'LanternStand':one(*f(0,-7.4)),'FogCaptain':one(*polar(35,72)),**{f'Tomb{i+1:02d}':one(*turn(x,z,y,0,-3)) for i,(x,z,y,*_) in enumerate(TOMBS)}}
I.points('Enemy','E',at((-15,-12),(15,-10),(-12,15),(13,15),f(-11,-18),f(11,-18),f(-10,8),f(10,8),f(26,2),(96,92),(112,108),(100,114),(60,-62),(38,-70)))
I.points('Tool','T',at(f(-10.5,0),(50.59,-93.47),(-30,-6),(158,-6),(-160,-12),(136,-114),(-140,-112),polar(150,48)))
I.points('Container','C',at((30,-22),(-20,28),f(-34,8),f(30,-14),polar(194,56),polar(124,50),polar(112,82),polar(74,78),polar(8,92),polar(-50,64),polar(-104,54),(128,82),(76,98),(134,18),(108,-108),(94,-124),(-92,-88),(-138,-94),(-134,30),(-144,86)))
I.points('Mark','M',at((98,-108),(168,66),(-94,134),(-138,-60),(-164,30),(46,120)))
I.points('Guard','G',at(turn(*HC,0,-13.5)))
I.points('FogSpawn','F',at(polar(182,72),(56,96),(118,46),(86,-96),polar(14,92),(-100,-66),(-112,-12),polar(-74,66)))
# --- makam awak: barisan tak rapi di kedua sisi jalan makam & di kawasan rendah. Nisan = batu alam bergores garis (tanpa jangkar, kemudi, patung: user 2026-12-27)
ROAD_=[[(-10,134),(-12,96),polar(196,64),polar(170,61),polar(143,60),polar(115,61),polar(86,62),polar(58,62),polar(34,66),polar(0,62),polar(-32,60),polar(-62,60),polar(-92,60),(-50,3),(-14,1)],   # sama dengan works() di island_extra_SailorsRest.py
    [(38,-13),(12,-4)],[(-11,-33),(-4,-12)],[(92,98),(66,70)],[(150,2),(108,-14),(84,-20)],[(118,-98),(92,-86)],[(-146,14),(-112,2)],[(-108,-104),(-86,-84)],[(-120,96),(-84,104)]]
def off(p,a,b): u=max(0,min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/math.dist(a,b)**2)); return math.dist(p,(a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
G_=random.Random(41); GRAVES=[]; SPOT=[(v['Position'],5.5 if g in ('Enemy','Places') else 4) for g,q in I.groups.items() for v in q.values()]; MOUND=(3.8,6.6)
def grave(x,z,y):   # y: sisi depan nisan = -z, gundukannya di depan
    foot=[turn(x,z,y,u,v) for u in (-2.1,0,2.1) for v in (1.1,-1.6,-4.6,-7.8)]; h=[I.height(*p) for p in foot]
    if max(h)-min(h)>.02 or h[0]<.4 or math.dist((x,z),polar(35,72))<28: return
    if any(I.inside(*p,b,3 if b['Name'] in ('Dais','Hull','HallCore') else 1.4) for p in foot for b in I.blocks if b.get('Shape') or b['Name'] in ('Dais','Hull','HallCore','LampPost','Peak','Boulder','TreeTrunk','BendRock')): return
    if any(math.dist(p,(q[0],q[2]))<r for p in foot for q,r in SPOT) or any(off(p,a,b)<(3.4 if n==0 else 2.6) for p in foot for n,R in enumerate(ROAD_) for a,b in zip(R,R[1:])): return
    if any(math.dist(p,q)<2.5 for p in foot for e in GRAVES for q in e[1]): return
    GRAVES.append(((x,z,y),foot))
def row(x,z,y,n,gap):   # n makam berjajar sepanjang x lokal, jarak & arahnya sedikit tak sama
    for i in range(n):
        if G_.random()>.12: grave(*turn(x,z,y,(i-(n-1)/2)*gap+G_.uniform(-.7,.7),G_.uniform(-1.1,1.1)),y+G_.uniform(-9,9))
ax,az_=polar(35,72); BIG=turn(ax,az_,0,31*math.sin(math.radians(40)),-31*math.cos(math.radians(40)))   # lengkungan makam di tepi arena kapten, satu nisan besar di tengahnya
grave(*BIG,140)
for q,a in ((33,0),(33,18),(32,-22),(33,62),(32,82),(34,100),(33,-42),(42,22),(42,56),(43,38)): grave(ax+q*math.sin(math.radians(a)),az_-q*math.cos(math.radians(a)),180-a+G_.uniform(-8,8))
for a in range(-100,215,5):   # sepanjang jalan makam: baris luar menghadap ke jalan, baris dalam menghadap ke luar
    for q in (84,75): grave(*polar(a+G_.uniform(-1,1),q+G_.uniform(-1.5,1.5)),180-a+G_.uniform(-9,9))
    grave(*polar(a+G_.uniform(-1,1),46+G_.uniform(-1,1)),-a+G_.uniform(-9,9))
for t,n,rows in ((Q,9,4),(K,6,6),(E_,8,4),(A,10,5),(N,10,3),(B,7,4),(G,6,6),(WS,6,8),(NS,9,5),(F,11,5),*((b,max(int((b['Size'][0]-8)/7),1),max(int((b['Size'][2]-4)/11),1)) for b in I.blocks[:] if b['Name']=='Pad' and b['Position'][0]*b['Position'][2]<0)):   # kawasan rendah: petak makam mengikuti arah terasnya
    x,_,z=t['Position']; y=t.get('Yaw',0); w=(t['Size'][0]-8)/n
    for k in range(rows): row(*turn(x,z,y,G_.uniform(-1.5,1.5),(k-(rows-1)/2)*(t['Size'][2]-6)/rows+3),y+(0,180)[k%2 and rows>3],n,w)
for (x,z,y),_ in GRAVES:
    stone(x,z,y,5.8,10.5,1.7) if (x,z)==BIG else stone(x,z,y,G_.uniform(2.5,3.7),G_.uniform(4.5,6.1),G_.uniform(1.0,1.35))
    mx,mz=turn(x,z,y,0,-4.6); b=I.height(mx,mz); I.rock(mx,mz,*MOUND,b+.7,y,'Path','GraveMound',b-.5)
# --- tanaman bawah: di kaki pohon, lalu di pinggir kawasan
TR=[b for b in I.blocks if b['Name']=='TreeTrunk']
P=(('MistMushroom','MistMoss','MistFern'),('MistFern','MistMoss','MistFern','MistMushroom'),('MistMoss','MistFern'),('MistFern','MistFern','MistMoss'))
SPOTS=[(b['Position'][0]+u,b['Position'][2]+v,7,3) for i,b in enumerate(TR) for u,v in (((8,3),(-5,-7),(3,8))[i%3],)]+[(*polar(a,r),7,3) for a,r in ((152,84),(112,84),(80,50),(40,46),(20,86),(-10,84),(-44,84),(-84,84),(-110,60),(194,82),(216,70))]+[(28,28,6,3),(-32,-24,6,3),(34,-14,5,2),(76,108,6,3),(130,-80,6,3),(158,16,6,3),(-150,-20,6,3),(-100,-122,6,3),(-116,78,6,3),(-72,104,6,3),(-108,-20,6,3),(-84,-72,6,3),(168,120,7,3),(-168,124,6,3),(150,-139,5,3),(-104,136,6,3)]
for x,z,r,n in SPOTS: I.cluster(x,z,r,n,P[int(abs(x*5+z*3))%4])
KEEP=[b for b in I.blocks if b['Name'] in ('Hull','Dais','HallWall','HallCore','Hearth','GraveMarker','GraveMound','LampPost','Peak','Boulder')]
near=lambda x,z:[I.height(x+u,z+v) for u,v in ((2.2,0),(-2.2,0),(0,2.2),(0,-2.2))]
I.decor[:]=[d for d in I.decor for x,y,z in (d['Position'],) if not any(I.inside(x,z,b,1.6) for b in KEEP) and min(near(x,z))>y-.35 and math.dist((x,z),(0,0))>25]
for i,b in enumerate(TR):   # kolisi batang mengikuti model pohonnya (sama dengan Shipbreaker Yard)
    name=KINDS[i%4]; x,y,z=b['Position']; scale=round(b['Size'][1]/(27 if name=='MistGiant' else 26),2); w=dict(MistGiant=4.2,MistStilt=3.4,MistSnag=3)[name]*scale
    b['Size']=(round(w,2),12 if name=='MistStilt' else b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(3.2 if name!='MistStilt' else 6)**2]
    I.decor.append(dict(Name=name,Position=(x,round(y+.45,2),z),Yaw=(i*137)%360,Scale=scale))
def report():
    bad=[]; P_=lambda g:[(k,v['Position']) for k,v in I.groups[g].items()]; E=P_('Enemy'); zone=lambda i:next(n for n,k in enumerate((4,9,12,14)) if i<k)
    want=dict(Enemy=14,FogSpawn=8,Tool=8,Guard=1,Container=20,Mark=6)
    bad+=[f'{g}: {len(I.groups[g])}, seharusnya {n}' for g,n in want.items() if len(I.groups[g])!=n]
    for i,(a,p) in enumerate(E):
        for j,(b,q) in enumerate(E):
            d=math.hypot(p[0]-q[0],p[2]-q[2])
            if i<j and zone(i)!=zone(j) and d<60: bad.append(f'{a}-{b}: beda kelompok hanya {d:.0f} stud')
    far=I.walk_from(0,0); c=lambda p:far.get((round(p[0]/2),round(p[2]/2)),1e9)
    print('jalan ke Beacon (detik):',' '.join(f'{k}={c(p)/16:.1f}' for g in ('Places','Tool','Enemy','Guard','FogSpawn') for k,p in P_(g)))
    for g in I.groups:
        for k,p in P_(g):
            if c(p)>9e8: bad.append(f'{g}.{k}: tidak bisa dijalani ke Beacon')
    # panjang tiap jalan pembawa lentera: tutup jalan lain, ukur ulang
    lamp=I.groups['Places']['LanternStand']['Position']; full=list(I.blocks); names=dict(timur=[CUTS[0]],tugu=[CUTS[1]],barat=[OUT[3]]); road={}
    for k in ('timur','tugu','barat','utama'):
        shut=[id(b) for n,q in names.items() if n!=k for b in q]; cut=[b for b in full if id(b) in shut]
        gone=[b for b in full if b['Name']=='Flank' and any(math.dist(b['Position'][::2],q['Position'][::2])<18 for q in cut)]
        I.blocks=[b for b in full if id(b) not in shut and b not in gone]; I.memo={}; I.bins=None; road[k]=I.walk_from(0,0).get((round(lamp[0]/2),round(lamp[2]/2)),1e9)
    I.blocks=full; I.memo={}; I.bins=None; print('rumah api -> monolith (stud):',{k:round(v) for k,v in road.items()})
    if not road['timur']+30<road['utama']: bad.append('jalan potong timur tidak lebih pendek')
    if not road['tugu']+30<road['utama']: bad.append('jalan potong tugu tidak lebih pendek')
    for (n,x,z,y) in (('puncak',0,0,TOP),('tugu',*polar(35,72),14.8)):
        r=next((r-1 for r in range(5,60) if any(abs(I.height(x+math.cos(t/24*math.pi)*r,z+math.sin(t/24*math.pi)*r)-y)>.2 for t in range(48))),60); print('arena',n,'kosong sampai jari-jari',r)
        if r<22: bad.append(f'{n}: arena hanya jari-jari {r}')
    for i,b in enumerate(TR):
        for q in I.blocks:
            if q['Name'] in ('Hull','HallWall','HallCore','ShedRoof','GraveMarker','LampPost','Peak','Boulder','Dais','Ramp') and I.inside(b['Position'][0],b['Position'][2],q,2.5): bad.append(f"pohon {i} ({b['Position'][0]:.0f}, {b['Position'][2]:.0f}) menempel {q['Name']}")
    marks=[b for b in I.blocks if b['Name']=='GraveMarker']
    for b in marks:
        for q in I.blocks:
            if q['Name'] in ('Ramp','Flank','LampPost','Peak','Hull','HallCore','Boulder') and I.inside(b['Position'][0],b['Position'][2],q,2.5): bad.append(f"nisan ({b['Position'][0]:.0f}, {b['Position'][2]:.0f}) menempel {q['Name']}")
    print('makam',len(marks))
    if len(marks)<100: bad.append('makam kurang dari 100')
    print('tanaman',len(I.decor)); print('\n'.join(bad)); return bad
def draw(path,k=3):   # peta dari atas: tinggi, balok, titik isi
    from PIL import Image,ImageDraw
    im=Image.new('RGB',(430*k,380*k),(60,120,150)); d=ImageDraw.Draw(im); at=lambda x,z:((x+215)*k,(z+190)*k); I.memo={}
    for i in range(-107,108):
        for j in range(-95,95):
            h=I.height(i*2,j*2)
            if h>-50: v=min(max(h,0)/24,1); d.rectangle((*at(i*2-1,j*2-1),*at(i*2+1,j*2+1)),fill=(226,208,160) if h<.5 else (int(90+130*v),int(120+90*v),int(70+110*v)) if h<22 else (70,70,80))
    I.memo=None
    for b in I.blocks:
        x,_,z=b['Position']; q=[at(*turn(x,z,b.get('Yaw',0),u*b['Size'][0]/2,v*b['Size'][2]/2)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]; n=b['Name']
        if n in ('Shore','TreeLeaves'): continue
        d.polygon(q,outline=dict(Ramp=(255,255,255),Flank=(170,170,170),Hull=(150,60,20),TreeTrunk=(10,60,20),Terrace=(40,70,30)).get(n,(30,30,30)))
    for g,c in dict(Places=(255,0,255),Enemy=(230,30,30),FogSpawn=(255,255,255),Tool=(40,90,255),Container=(110,60,10),Mark=(255,220,0),Guard=(0,255,120)).items():
        for n,v in I.groups[g].items(): x,_,z=v['Position']; X,Y=at(x,z); d.ellipse((X-5,Y-5,X+5,Y+5),fill=c,outline=(0,0,0)); d.text((X+6,Y-5),n,fill=(0,0,0))
    im.save(path)
if __name__=='__main__':
    if '--map' in sys.argv: draw(sys.argv[sys.argv.index('--map')+1])
    I.far=24   # jalan lilitan sengaja memutar; sisi rumah api paling jauh
    bad=I.check()+report(); print('HASIL',len(bad) or 'BERSIH')
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('SailorsRest')
