# Denah awal Timberfall Chute (T3_TimberfallChute). Dari code/: python tools/island_timberfall_chute.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault World_and_Enemies 2 "Timberfall Chute"): dataran bawah berhutan redwood (0-12) terbuka ke segala arah -> tebing dengan
# TIGA gerbang (utara, tenggara, barat daya) -> dataran tengah (26) berisi tiga menara derek -> bahu (43) -> lapangan puncak (60).
# Pulau ini tidak punya lantai persegi (IslandPlansConfig.Hollow): semua pijakan = balok di sini.
# az = arah kompas (0 = -Z, 90 = +X); f = jarak dari tengah, 1 = tepi terjauh.
import math, random, sys; sys.path.insert(0,'tools')
from island_kit import Island, BOTTOM
W,Z=1480,1272; MIDY,SHY,TOPY,CABLE=26,43,60,94
OPEN=('ShedRoof','TowerDeck','LogRoof','Cable','Cage','Barricade','Wedge','Buoy','Switch','ChuteRail','Chest')   # di atas kepala, bisa dibuka, atau hanya tampilan
class Big(Island):
    """Pulau besar: tinggi lantai dicari lewat petak 40 stud supaya pemeriksaan tidak menyapu semua balok."""
    open=OPEN; bins=None
    def solid(s): return [b for b in super().solid() if b['Name'] not in s.open]
    def index(s):
        s.bins={}
        for b in s.solid():
            r=math.hypot(b['Size'][0],b['Size'][2])/2; x,_,z=b['Position']
            for i in range(int((x-r)//40),int((x+r)//40)+1):
                for j in range(int((z-r)//40),int((z+r)//40)+1): s.bins.setdefault((i,j),[]).append(b)
        s.count=len(s.blocks)
    def _height(s,x,z):
        if s.bins is None or s.count!=len(s.blocks): s.index()
        return max((s.surface(b,x,z) for b in s.bins.get((int(x//40),int(z//40)),()) if s.inside(x,z,b)),default=-99)
    def raster(s,step=2):
        # Tinggi seluruh petak 2 stud sekaligus (numpy), hasilnya sama dengan _height; mengisi simpanan height()
        import numpy as np
        nx,nz=W//4+14,Z//4+14; H=np.full((2*nx+1,2*nz+1),-99.0)
        for b in s.solid():
            w,h,d=b['Size']; x0,y0,z0=b['Position']; q=math.hypot(w,d)/2; i0,i1=max(-nx,int((x0-q)//step)),min(nx,int((x0+q)//step)+1); j0,j1=max(-nz,int((z0-q)//step)),min(nz,int((z0+q)//step)+1)
            if i0>i1 or j0>j1: continue
            X,Y=np.meshgrid(np.arange(i0,i1+1)*step-x0,np.arange(j0,j1+1)*step-z0,indexing='ij'); a=math.radians(b.get('Yaw',0)); u,v=(X*math.cos(a)-Y*math.sin(a))/w,(X*math.sin(a)+Y*math.cos(a))/d
            top=y0+h*(np.minimum(u+.5,.5-v) if b.get('Shape')=='Corner' else v+.5 if b.get('Shape') else 1); part=H[i0+nx:i1+nx+1,j0+nz:j1+nz+1]
            np.maximum(part,np.where((abs(u)<.5)&(abs(v)<.5),top,-99),out=part)
        L=H.tolist(); s.memo={(i*step,j*step):L[i+nx][j+nz] for i in range(-nx,nx+1) for j in range(-nz,nz+1)}
    def prefill(s): s.raster(); return s.memo
I=Big(W,Z); R=random.Random(11)
def pol(az,f): a=math.radians(az); return 716*f*math.sin(a),-612*f*math.cos(a)
def coast(az): a=math.radians(az); return .94+.035*math.sin(3*a+.6)+.03*math.sin(5*a+2.1)+.02*math.sin(8*a+4)
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
# --- hamparan pasir: isi, lalu tiga lingkar pelat tepi (0, -1, -2)
def reach(z,sign):   # x tepi pantai pada garis z
    best=0
    for k in range(720):
        az=k/2; x,zz=pol(az,coast(az))
        if abs(zz-z)<6 and x*sign>0: best=max(best,abs(x))
    return best
for i in range(30):
    z=-580+40*i; l,r=(min(reach(z+q,s) for q in (-18,0,18))-14 for s in (-1,1))
    if min(l,r)>40: I.shore((r-l)/2,z,l+r,42,0)
az=k=0
while az<360:
    x,z=pol(az,coast(az)); x2,z2=pol(az+4,coast(az+4)); step=4*52/math.hypot(x2-x,z2-z); m=az+step/2; x,z=pol(m,coast(m)); q=-math.degrees(math.atan2(z2-pol(az,coast(az))[1],x2-pol(az,coast(az))[0]))
    n=math.hypot(x,z); ux,uz=x/n,z/n; k+=1; put=lambda out,w,d,top: I.shore(x+ux*out,z+uz*out,w,d,top,q+(5,-6,4,-8,7)[k%5])
    put(-26,72,64,0)
    if k%2: put(8+k%3*3,60,34,-1.0)
    if k%4==1: put(21,40,26,-2.0)
    az+=step
# --- dataran tengah (Y 26): gabungan teras, beda tinggi kecil supaya tidak sebidang
C=I.terrace(0,0,430,360,MIDY,4)
LN=I.terrace(-12,-196,284,150,MIDY+.3,-6); LNE=I.terrace(214,-118,204,184,MIDY-.3,14); LE=I.terrace(236,58,160,170,MIDY+.6,-9)
LSE=I.terrace(190,150,170,150,MIDY+.15,-30); LS=I.terrace(8,206,250,150,MIDY-.45,7); LSW=I.terrace(-196,155,170,150,MIDY+.45,33)
LW=I.terrace(-246,-22,150,196,MIDY-.15,8); LNW=I.terrace(-190,-150,190,160,MIDY+.75,-15)
# --- tiga gerbang: halaman gerbang (Y 10) menempel tebing, tanjakan lebar ke atas
GATES=[]
def yard(block,side,off,w,d,yaw,label):
    a=math.radians(block.get('Yaw',0)); hx,hz=block['Size'][0]/2,block['Size'][2]/2
    lx,lz={'-z':(off,-hz-d/2+8),'+x':(hx+d/2-8,off),'-x':(-hx-d/2+8,off)}[side]; x,z=turn(block['Position'][0],block['Position'][2],block.get('Yaw',0),lx,lz)
    y=I.terrace(x,z,*((w,d) if side=='-z' else (d,w)),10,yaw,label); q=I.ramp(block,side,off,28,10); GATES.append(q)
    for s,h,e in ((-1,37,0),(1,41,2)):   # dua batu tinggi mengapit tanjakan: satu-satunya celah = barikade
        X,Y=turn(q['Position'][0],q['Position'][2],q['Yaw'],s*(14+10.5),-1+e); I.rock(X,Y,21,38,h,q['Yaw'],'RockDark','Peak')
    return y
GN=yard(LN,'-z',-58,150,138,-6,'North Gate'); GSE=yard(LSE,'+x',4,146,134,-30,'Southeast Gate'); GSW=yard(LSW,'-x',-4,150,136,33,'Southwest Gate')
for b,s,o,w in ((GN,'-z',14,30),(GN,'+x',-22,24),(GN,'-x',-14,24),(GSE,'+x',-10,30),(GSE,'-z',24,24),(GSE,'+z',20,24),(GSW,'-x',8,30),(GSW,'-z',-22,24),(GSW,'+z',-20,24)): I.ramp(b,s,o,w,0)
# --- bahu (43) & lapangan puncak (60)
PK=I.terrace(0,0,152,176,TOPY,5,'Timberfall Peak')
SNE=I.terrace(128,-46,116,104,SHY,8); SS=I.terrace(6,138,124,108,SHY+.3,-4); SNW=I.terrace(-128,-34,112,104,SHY-.3,-7)
I.ramp(PK,'+x',-40,26,SHY); I.ramp(PK,'+z',4,26,SHY+.3); I.ramp(PK,'-x',-30,26,SHY-.3)
I.ramp(SNE,'+z',14,24,MIDY); I.ramp(SNE,'+x',-8,22,MIDY-.1); I.ramp(SS,'+x',12,24,MIDY); I.ramp(SS,'-x',18,24,MIDY); I.ramp(SNW,'+z',-10,24,MIDY); I.ramp(SNW,'-x',-6,22,MIDY-.1)
# jalan masuk keempat: batang redwood tumbang dari Old Stand
OS=I.terrace(-20,-212,56,48,TOPY-.9,4,'Old Stand'); OM=I.terrace(40,-208,78,60,SHY,-5)
I.ramp(OS,'+x',0,20,SHY); I.ramp(OM,'+x',4,22,MIDY)
I.add('Bridge',(15,4,112),(-15,TOPY-4.45,-137),None,2,'Trunk','Fallen Redwood')
# --- bukit stasiun peluncur di samping tiap menara
STN=[]   # menara: pusat; stasiun: bukit
TOWER=((262,-160,14),(24,236,7),(-232,-184,-15)); HILL=((286,-68,52,46,14),(-74,232,52,46,7),(-276,-74,46,52,8))
for x,z,w,d,y in HILL: STN.append(I.terrace(x,z,w,d,MIDY+7,y))
I.ramp(STN[0],'-x',0,18,MIDY-.3); I.ramp(STN[1],'+x',-4,18,MIDY-.45); I.ramp(STN[1],'-z',-6,16,MIDY-.45); I.ramp(STN[2],'+x',0,18,MIDY-.15); I.ramp(STN[0],'+z',-4,16,MIDY-.3)
# --- kawasan dataran bawah
SAW=I.terrace(528,-14,190,164,6,5,'Sawmill Yard'); STU=I.terrace(-548,14,150,136,5,-8,'Giant Stump')
MIR=I.terrace(-380,398,150,120,7,-20); MIR2=I.terrace(-388,404,84,70,14,-14,"Mira's Lookout")
SKI=I.terrace(398,-330,164,130,6,28); SKI2=I.terrace(388,-322,96,76,13,24,'Skid Road')
SPL=I.terrace(398,366,170,124,5,-18,"Splitter's Camp"); NLA=I.terrace(26,-484,170,92,4,4,'Log Boom Landing'); SLA=I.terrace(-6,484,176,92,4,-5,'South Chute')
FAL=I.terrace(-378,-296,196,120,5,-24,'Fallen Giant')
H1=I.terrace(232,-452,92,74,5,12); H2=I.terrace(-236,-470,96,78,6,-10); H3=I.terrace(226,470,96,72,5.4,14); H4=I.terrace(-206,470,90,70,4.6,-16)
H5=I.terrace(560,168,84,92,5,-12); H6=I.terrace(-562,-164,86,90,5.6,10); H7=I.terrace(-560,204,86,84,4.8,18); H8=I.terrace(556,-192,82,84,5.2,-8)
for b,w,sides in ((SAW,26,'+x-x-z+z'),(STU,24,'+x-x-z+z'),(MIR,22,'+x-x-z+z'),(SKI,22,'+x-x-z+z'),(SPL,24,'+x-x-z+z'),(NLA,24,'+x-x-z+z'),(SLA,24,'+x-x-z+z'),(FAL,24,'+x-x-z+z'),
    *((h,18,s) for h,s in ((H1,'-z+x+z'),(H2,'-z-x+z'),(H3,'+z+x-z'),(H4,'+z-x-z'),(H5,'+x-x+z'),(H6,'+x-x-z'),(H7,'+x-x+z'),(H8,'+x-x-z')))):
    for k in range(0,len(sides),2):
        side=sides[k:k+2]; half=b['Size'][0 if side[1]=='z' else 2]/2-w/2-8; I.ramp(b,side,R.uniform(-.55,.55)*half,w,0)
I.ramp(MIR2,'+x',-6,18,7); I.ramp(MIR2,'-z',10,18,7); I.ramp(SKI2,'-x',4,18,6); I.ramp(SKI2,'+z',-8,18,6)
RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; STUCK=[(b['Position'],f) for b in RAMPS if b not in GATES for f in [I.flank(b,ledge=False)] if f]
# --- lantai hutan: lembar rumput bertingkat, beda <= 1 stud, jadi dijalani tanpa tanjakan
def sheet(x,z,w,d,top,yaw,tone='Grass',tries=(0,.11,-.11,.2,-.22)):
    for t in tries:
        b=I.pad(x,z,w,d,round(top+t,2),yaw,tone); flat=[c for c in near(x,z,math.hypot(w,d)/2) if c is not b and not c.get('Shape') and abs(c['Position'][1]+c['Size'][1]-top-t)<.1]
        if not any(I.overlap(b,c) or I.overlap(c,b) for c in flat): return b
        I.blocks.pop(); I.bins=None
def near(x,z,r): return [c for c in I.solid() if math.dist((x,z),(c['Position'][0],c['Position'][2]))<r+math.hypot(c['Size'][0],c['Size'][2])/2]
def edge(x,z):   # 1 = garis pantai
    az=math.degrees(math.atan2(x/716,-z/612)); return math.hypot(x/716,z/612)/coast(az)
L1=[]; L2=[]
for gx in range(-660,661,88):
    for gz in range(-550,551,84):
        x,z=gx+R.uniform(-16,16)+(44 if (gz//84)%2 else 0),gz+R.uniform(-14,14)
        if edge(x,z)>.87 or I.height(x,z)>9.5: continue
        b=sheet(x,z,R.uniform(92,122),R.uniform(84,108),.72,R.uniform(-14,14)); L1+=[b] if b else []
for b in L1:
    if R.random()<.5: x,_,z=b['Position']; c=sheet(x+R.uniform(-8,8),z+R.uniform(-8,8),R.uniform(44,64),R.uniform(40,58),b['Size'][1]+.8,R.uniform(-20,20)); L2+=[c] if c else []
for b in L2:
    if R.random()<.4: x,_,z=b['Position']; sheet(x,z,R.uniform(22,32),R.uniform(20,30),b['Size'][1]+.8,R.uniform(-25,25))
# --- jalan setapak tanah merah: lingkar keliling + cabang ke tiap pantai & gerbang
TRAIL=[]
def trail(pts,w=13):
    for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
        n=max(1,round(math.dist((x1,z1),(x2,z2))/21))
        for i in range(n):
            u=(i+.5)/n; x,z=x1+(x2-x1)*u+R.uniform(-3,3),z1+(z2-z1)*u+R.uniform(-3,3); h=I.height(x,z); TRAIL.append((x,z))
            yaw=math.degrees(math.atan2(x2-x1,z2-z1))+R.uniform(-5,5); hs=[I.height(*turn(x,z,yaw,a,b)) for a in (-w/2,0,w/2) for b in (-12,-6,0,6,12)]
            if max(hs)-min(hs)>1.05 or any(I.inside(x,z,b,4) for b in RAMPS): continue
            y0=0 if h<4 else h-1
            for t in (.14,.26,.38):
                b=I.add('Pad',(w,round(max(hs)+t-y0,2),25),(x,y0,z),None,yaw,'Path'); top=max(hs)+t
                if not any(abs(c['Position'][1]+c['Size'][1]-top)<.1 and not c.get('Shape') and I.overlap(b,c) for c in near(x,z,20) if c is not b): break
                I.blocks.pop(); I.bins=None
LOOP=[pol(a,.70+.03*math.sin(math.radians(a*4))) for a in range(0,361,15)]; trail(LOOP)
g=lambda b,s,o,out: (lambda hx,hz:turn(b['Position'][0],b['Position'][2],b.get('Yaw',0),*{'-z':(o,-hz-out),'+z':(o,hz+out),'+x':(hx+out,o),'-x':(-hx-out,o)}[s]))(b['Size'][0]/2,b['Size'][2]/2)
trail([pol(0,.88),pol(2,.7),g(GN,'-z',14,24)]); trail([pol(120,.88),pol(120,.7),g(GSE,'+x',-10,24)]); trail([pol(238,.88),pol(238,.7),g(GSW,'-x',8,24)])
for a in (45,90,150,180,205,270,318): trail([pol(a,.88),pol(a,.7)])
# --- pembantu benda: berdiri di lantai tempatnya
def stand(name,x,z,w,d,h,yaw=0,tone='Trunk',label=None,sink=.5): b=I.height(x,z); return I.add(name,(w,h+sink,d),(x,b-sink,z),None,yaw,tone,label)
def deck(name,x,z,w,d,y,yaw=0,tone='HullDark',t=1,label=None): return I.add(name,(w,t,d),(x,y,z),None,yaw,tone,label)
def cable(a,b,n,w=1.6,tone='Metal'):
    # satu balok miring dari a ke b
    flat=math.dist((a[0],a[2]),(b[0],b[2])); q=I.add('Cable',(w,w,math.dist(a,b)),tuple((a[k]+b[k])/2 for k in range(3)),None,math.degrees(math.atan2(b[0]-a[0],b[2]-a[2])),tone)
    p=round(math.degrees(math.atan2(a[1]-b[1],flat)),2)
    if p: q['Pitch']=p
def shed(x,z,yaw,w,d,eave,rise):
    b=I.height(x,z)
    for px in (-w/2+1.6,0,w/2-1.6):
        for pz in (-d/2+1.6,d/2-1.6): X,Y=turn(x,z,yaw,px,pz); I.add('Post',(2,eave+.5,2),(X,b-.5,Y),None,yaw,'Trunk')
    for q in (-1,1): X,Y=turn(x,z,yaw,0,q*d/4); I.add('ShedRoof',(w+3,rise,d/2),(X,b+eave,Y),'Ramp',yaw+(0 if q<0 else 180),'CanvasDark')
# --- sangkar Beacon di puncak: dinding balok bersusun, pasak terakhir di depannya
BX,BZ=-3,-46
def cage(s=26,h=34):
    for a in (-1,1):
        for b in (-1,1): I.add('Cage',(4,h,4),(BX+a*s/2,TOPY,BZ+b*s/2),None,0,'Trunk')
    for i in range(7):
        y=TOPY+1+i*4.7
        for q in (-1,1): I.add('Cage',(s+7,3,3),(BX,y,BZ+q*(s/2-.2)),None,0,'Trunk'); I.add('Cage',(3,3,s+7),(BX+q*(s/2-.2),y+1.5,BZ),None,0,'Trunk')
    for i in range(5): I.add('Cage',(3.6,2.6,s+4),(BX-s/2+3+i*(s-6)/4,TOPY+h-1,BZ),None,0,'Trunk')
    I.blocks[-3]['Label']='Beacon Cage'
cage(); I.add('Wedge',(5,5,7),(BX,TOPY,BZ+19),'Ramp',180,'Signal','Last Wedge')
stand('Chest',BX+24,BZ+4,8,6,4.6,12,'Metal','Legendary Chest')
# --- menara derek rangka A: tiga tingkat mengecil, kabel tegang ke puncak sangkar
for n,(x,z,y) in enumerate(TOWER):
    b=I.height(x,z); H=CABLE-b
    for lv,(r,u) in enumerate(((13,0),(9,1),(5,2))):
        for a in (-1,1):
            for c in (-1,1): X,Y=turn(x,z,y,a*r,c*r); I.add('Post',(4-.6*lv,H/3+.6,4-.6*lv),(X,b+H/3*u-(.5 if not lv else 0),Y),None,y,'Trunk')
        deck('TowerDeck',x,z,2*r+(8-lv*2),2*r+(8-lv*2),b+H/3*(u+1)-.5,y)
    I.blocks[-1]['Label']=('Northeast','South','Northwest')[n]+' Winch Tower'
    I.add('Cable',(9,4,4),(x,CABLE,z),None,y,'Metal'); l=math.dist((x,z),(BX,BZ)); cable((x,CABLE,z),(BX,CABLE,BZ),max(2,round(l/90)),2.2)
    # stasiun: rel ke laut (gelap) & rel ke menara (kuning), tuas, kayu bermuatan
    sx,sz=STN[n]['Position'][0],STN[n]['Position'][2]; sy=I.height(sx,sz); out=math.atan2(sx,sz)
    for tx,tz,tone in ((sx+math.sin(out)*20,sz+math.cos(out)*20,'HullDark'),(sx+(x-sx)*.33,sz+(z-sz)*.33,'Signal')):
        yw=math.degrees(math.atan2(tx-sx,tz-sz)); I.add('ChuteRail',(8,.6,math.dist((sx,sz),(tx,tz))+4),((sx+tx)/2,sy+.05+(.35 if tone=='Signal' else 0),(sz+tz)/2),None,yw,tone)
    a=math.atan2(sx-x,sz-z); I.add('LogPile',(8,8,20),(sx+math.sin(a)*8,sy-.4,sz+math.cos(a)*8),None,math.degrees(a)+90,'Trunk','Chute Station')
    X,Y=sx+math.cos(a)*15,sz-math.sin(a)*15; I.add('Switch',(1.4,5,1.4),(X,I.height(X,Y),Y),None,0,'Signal')
    ox,oz=pol(math.degrees(math.atan2(sx/716,-sz/612)),1.0); cable((sx,sy+24,sz),(ox,-2,oz),9); I.add('Post',(3,25,3),(sx+math.sin(a)*19.5,sy-.5,sz+math.cos(a)*19.5),None,0,'Trunk')
    I.add('Buoy',(8,5,8),(ox,-6,oz),None,20,'Signal')
# --- empat kabel turun dari puncak ke pantai (Ride Chute)
RIDE=((8,-80,3,'North'),(70,30,90,'East'),(-30,82,183,'South'),(-70,34,270,'West')); LINES=[]
for x,z,a,name in RIDE:
    ox,oz=pol(a,.86); cable((x,TOPY+9,z),(ox,I.height(ox,oz)+10,oz),10,1.3,'Metal'); LINES.append(((x,z),(ox,oz)))
    if name!='North': I.add('Post',(2.4,11,2.4),(x,TOPY-.5,z),None,0,'Trunk')
    stand('Post',ox,oz,2.4,2.4,11)['Label']=name+' Ride End'
# --- barikade gerbang (tembus sampai kodenya ada), pasak & kayu siap meluncur di bibir tebing
for blk,side,off in ((LN,'-z',-58),(LSE,'+x',4),(LSW,'-x',-4)):
    r=next(b for b in I.blocks if b['Name']=='Ramp' and b['Size'][0]==28 and I.inside(*g(blk,side,off,10),b)); yw=r['Yaw']; bx,bz=r['Position'][0],r['Position'][2]
    fx,fz=turn(bx,bz,yw,0,-r['Size'][2]/2-3); I.add('Barricade',(29,10,3),(fx,10,fz),None,yw,'HullDark','Barricade')
    for q in (-1,1): X,Y=turn(bx,bz,yw,q*24,r['Size'][2]/2+16); stand('LogPile',X,Y,11,11,11,yw,'Trunk')
    X,Y=turn(bx,bz,yw,19,-r['Size'][2]/2-7); I.add('Wedge',(5,5,7),(X,10,Y),'Ramp',yw,'Signal','Cut Wedge')
# --- Sawmill Yard
def on(b,lx,lz): return turn(b['Position'][0],b['Position'][2],b.get('Yaw',0),lx,lz)
x,z=on(SAW,-34,-42); shed(x,z,5,72,40,15,8); stand('SawRack',x,z,44,7,9,5,'HullDark')
x,z=on(SAW,58,-44); stand('HouseWall',x,z,34,30,17,5,'Hull',"Bram's Roof"); BRAM=(x,z)
x,z=on(SAW,36,-52); stand('Post',x,z,2,2,26,5); 
for lx,lz,w,d,y in ((-60,46,40,12,0),(-60,62,34,10,3),(66,26,12,38,0),(20,64,10,10,20),(-84,6,9,9,10),(82,-10,9,8,-12)): x,z=on(SAW,lx,lz); stand('LogPile' if max(w,d)>20 else 'Crates',x,z,w,d,9.4,5+y,'Trunk' if max(w,d)>20 else 'HullDark')
# --- tunggul raksasa & lapak pedagang
x,z=on(STU,-14,-12); stand('Stump',x,z,46,46,15,20,'Trunk','Giant Stump'); stand('Stump',x,z,45,45,14,65,'Trunk')
x,z=on(STU,40,18); shed(x,z,-8,30,20,12,6); MER=(x,z); x,z=on(STU,40,30); stand('Chest',x,z,18,4,5.2,-8,'HullDark')
# --- menara Mira: pintunya diganjal dua batang kayu
x,z=on(MIR2,-12,-4); b=I.height(x,z)
for a in (-1,1):
    for c in (-1,1): X,Y=turn(x,z,-14,a*8,c*8); I.add('Post',(2.6,24,2.6),(X,b-.5,Y),None,-14,'Trunk')
deck('LookoutDeck',x,z,22,22,b+23,-14,label="Mira's Tower"); MIRA=(x,z)
for q in (-1,1): X,Y=turn(x,z,-14,14.5,q*8); stand('LogPile',X,Y,8,14,8.4,-14,'Trunk'); X,Y=turn(x,z,-14,21,q*8); I.add('Wedge',(4,4,5),(X,b,Y),'Ramp',90-14,'Signal')
# --- batang tumbang raksasa yang bisa dilewati di dalamnya
x,z=on(FAL,0,-6); fy=-24; b=I.height(x,z)
for q in (-1,1): X,Y=turn(x,z,fy,0,q*12); I.add('LogWall',(150,19,5),(X,b-.5,Y),None,fy,'Trunk')
I.add('LogRoof',(150,5,29),(x,b+18.5,z),None,fy,'Trunk','Hollow Redwood'); X,Y=turn(x,z,fy,-88,0); 
# --- jalur seret kayu, tumpukan kayu pantai, papan peta, kemah
x,z=on(SKI2,8,-6); stand('LogPile',x,z,50,12,10,24,'Trunk')
for i in range(5): X,Y=on(SKI,-50+25*i,-52); stand('CampLog',X,Y,4,22,.9,28)
for b,rows in ((NLA,((-52,-14,12,44),(-36,-12,11,40),(50,-10,44,12))),(SLA,((52,10,12,44),(36,12,11,40),(-56,-8,44,12)))):
    for lx,lz,w,d in rows: x,z=on(b,lx,lz); stand('LogPile',x,z,w,d,10,b.get('Yaw',0)+lx%5-2)
x,z=on(NLA,8,-24); I.add('Wedge',(5,5,7),(x,I.height(x,z),z),'Ramp',0,'Signal','Cut Wedge')
x,z=on(SLA,0,20); stand('Post',x,z,12,2,10,-5,'HullDark','Treasure Map Board'); MAPB=on(SLA,0,14)
for lx,lz,y in ((-46,18,10),(-14,30,-14),(44,-20,28)): x,z=on(SPL,lx,lz); shed(x,z,y,20,16,10,6)
for lx,lz in ((0,-10),(16,-2),(4,6)): x,z=on(SPL,lx,lz); stand('CampLog',x,z,9,2.4,.9,lx*7)
for lx,lz,s in ((62,24,14),(70,-6,11),(18,40,12)): x,z=on(SPL,lx,lz); stand('Stump',x,z,s,s,9.2,lx)
# --- titik isi
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
I.groups['Places']={'Beacon':dict(Position=(BX,TOPY,BZ)),'Arrival':one(*pol(8,.9)),'Merchant':one(MER[0],MER[1]),'MapBoard':one(*MAPB),'LastWedge':one(BX,BZ+25),'LegendaryChest':one(BX+24,BZ+10)}
E=[(0,30),(-22,8),(22,10),(-26,42),(26,40),(-46,-20),(46,-24),(-40,66),(42,66)]                                    # E01 kapten, 02-05 pengawal, 06-09 bantuan
E+=[on(GN,14,-24),on(GN,-14,-28),on(GN,0,-40),on(GSE,24,-12),on(GSE,28,14),on(GSW,-24,-10),on(GSW,-28,14)]            # E10-16 tiga gerbang
def camp(x,z,sx,sz): d=math.dist((x,z),(sx,sz)); ux,uz=(sx-x)/d,(sz-z)/d; return [(x+ux*a-uz*b,z+uz*a+ux*b) for a,b in ((24,-10),(24,10),(32,-22),(32,22),(42,0),(40,-14),(40,14),(20,-26))]
for (x,z,_),s in zip(TOWER,STN): E+=camp(x,z,s['Position'][0],s['Position'][2])                                       # E17-40 delapan per menara
E[32:32]=[on(SAW,20,0),on(SAW,38,8),on(SAW,4,14)]                                                                       # E33-35 Sawmill; menara ketiga jadi E36-43
I.points('Enemy','E',at(*E)); I.points('Guard','G',at(BRAM,MIRA))
I.points('Tool','T',at((-52,-60),(52,70),(-26,-222),(298,-86),(-62,246),on(SAW,-34,-8),on(STU,16,-44),on(MIR2,22,18),on(SKI2,-30,20),on(FAL,20,-6),on(SPL,-20,-30),on(NLA,8,20),on(H5,0,0),on(H6,0,0)))
CON=[(-58,70),(58,-70),(58,-190),(56,-222),(140,-30),(-140,-20),(20,164),(160,90),(-150,90),(-60,-140),(300,30),(-290,20),(110,240),(280,-90)]
CON+=[on(b,lx,lz) for b,lx,lz in ((GN,-56,-50),(GN,56,-40),(GSE,50,50),(GSE,48,-54),(GSW,-48,54),(GSW,-46,-54),(SAW,-20,40),(SAW,84,64),(SAW,-80,-66),(STU,56,-46),(STU,-56,50),(MIR,60,-42),(MIR2,28,-22),(SKI,-66,44),(SKI2,36,24),(FAL,-40,-6),(FAL,60,40),(SPL,-30,-46),(SPL,40,46),(NLA,28,28),(NLA,-72,30),(SLA,70,-30),(SLA,-20,-32),(H1,20,-16),(H2,-22,14),(H3,24,10),(H4,-20,-14),(H5,20,22),(H6,-20,-22),(H7,18,16),(H8,-16,20))]
I.points('Container','C',at(*CON))
I.points('Mark','M',at(pol(28,.8),pol(72,.8),pol(108,.8),pol(158,.82),pol(198,.8),pol(252,.82),pol(296,.76),pol(338,.8)))
# --- redwood raksasa: rimbun di dataran bawah, sisakan alur pandang di bawah kabel, arena, jalan, & titik isi
SPOT=[(v['Position'][0],v['Position'][2]) for g_ in I.groups.values() for v in g_.values()]; TREES=[]
def seg(p,a,b): dx,dz=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz))); return math.dist(p,(a[0]+dx*t,a[1]+dz*t))
LINES+=[((x,z),(BX,BZ)) for x,z,_ in TOWER]+[((s['Position'][0],s['Position'][2]),pol(math.degrees(math.atan2(s['Position'][0]/716,-s['Position'][2]/612)),1)) for s in STN]
STAND=[b for b in I.blocks if b['Name'] in ('LogPile','Post','ShedRoof','HouseWall','Crates','Stump','LogWall','LogRoof','SawRack','Bridge','Cage','CampLog','LookoutDeck')]
VIEW=[((BX,BZ),(760*math.sin(math.radians(a)),-760*math.cos(math.radians(a)))) for a in range(0,360,30)]   # dari tiap arah laut sangkarnya terlihat di sela batang
TOWVIEW=[((x,z),(x*2.9,z*2.9)) for x,z,_ in TOWER]
def redwood(x,z,w,h):
    r=w*.68; ys=[I.height(x+r*math.cos(t),z+r*math.sin(t)) for t in [k*math.pi/6 for k in range(12)]]; y=I.height(x,z)
    if min(ys)<y-1.2 or max(ys)>y+1.2 or edge(x,z)>.93: return
    if any(math.dist((x,z),p)<w*.7+7 for p in SPOT) or any(math.dist((x,z),t[:2])<(w+t[2])*.7+16 for t in TREES) or any(seg((x,z),*l)<w/2+15 for l in LINES) or any(seg((x,z),*l)<w/2+5 for l in VIEW) or any(seg((x,z),*l)<max(w/2,0 if w>12 else w*1.7)+(30 if w>12 else 22) for l in TOWVIEW): return
    if any(math.dist((x,z),t)<w*.7+8 for t in TRAIL) or any(I.inside(x,z,b,r+7) for b in RAMPS+STAND) or any(I.inside(x,z,b,r+2) for b in I.blocks if b['Name']=='Flank'): return
    if y>58 or (y>20 and w>20 and R.random()<.3): return
    TREES.append((x,z,w,h,y)); return True
def grow(n,size,tall,area,tries=9000):
    done=0
    for _ in range(tries):
        if done==n: break
        a=R.uniform(0,360); done+=bool(redwood(*pol(a,math.sqrt(R.uniform(area[0]**2,area[1]**2))),round(R.uniform(*size),1),round(R.uniform(*tall))))
    print(f'redwood {size}: {done}/{n}')
grow(34,(26,34),(260,320),(.4,.86)); grow(6,(24,28),(230,260),(.2,.45)); grow(52,(15,22),(170,230),(.35,.9)); grow(14,(15,19),(160,200),(.15,.42)); grow(46,(6.5,9.5),(72,105),(.3,.86))
for i,(x,z,w,h,y) in enumerate(TREES):
    a=(i*137)%360
    if w>20: I.add('TreeTrunk',(round(w*1.3,1),round(w*.6,1),round(w*1.3,1)),(round(x,1),y-1,round(z,1)),None,a+45,'Trunk')   # pangkal melebar
    I.add('TreeTrunk',(w,round(h*.8),w),(round(x,1),y-1,round(z,1)),None,a,'Trunk')
    for k,(u,r,t) in enumerate(((.46,2.6,.28),(.72,1.6,.28)) if w>12 else ((.35,3.4,.65),)): r=max(r*w,h*.21*(1-.35*k)); I.add('TreeLeaves',(round(r,1),round(h*t),round(r,1)),(round(x,1),round(y+h*u),round(z,1)),None,(a+30*k)%360,'Leaves')
for b in I.blocks:
    b['Yaw']=round(b.get('Yaw',0)%360,1); b['Position']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Position'])); b['Size']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Size']))
    b['Yaw']=round(b['Yaw']) if b['Name'] in ('TreeTrunk','TreeLeaves') else b['Yaw']
    if not b['Yaw']: del b['Yaw']
I.bins=None
def patch():
    # lubang sempit di sela bukit tanjakan & dinding: ditutup batu setinggi tetangganya yang terendah
    import re
    n=0
    for _ in range(4):
        I.raster(); holes=[tuple(map(int,re.search(r'\((-?\d+), (-?\d+)\)',m).groups())) for m in I.traps()]
        for x,z in holes:
            top=min(I.height(x+u,z+v) for u,v in ((3,0),(-3,0),(0,3),(0,-3)) if I.height(x+u,z+v)>I.height(x,z)+3) if any(I.height(x+u,z+v)>I.height(x,z)+3 for u,v in ((3,0),(-3,0),(0,3),(0,-3))) else I.height(x,z)+1
            y=I.height(x,z); I.add('Fill',(6,round(top-y+.6,2),6),(x,round(y-.8,2),z),None,20,'RockDark'); n+=1
        if not holes: break
    print('lubang ditutup',n); I.raster()
def locked():
    """Selama barikade berdiri, pemain (lompat 7,4) tidak boleh sampai ke dataran tengah dari pantai."""
    step=2; nx,nz=W//4+12,Z//4+12; hh={}; gate=[b for b in I.blocks if b['Name']=='Barricade']; h=lambda c: hh.setdefault(c,max(I.height(c[0]*step,c[1]*step),-4))
    shut=lambda c: any(I.inside(c[0]*step,c[1]*step,b,1) for b in gate); seen={(-nx,-nz)}; todo=[(-nx,-nz)]
    while todo:
        c=todo.pop()
        for u,v in ((1,0),(-1,0),(0,1),(0,-1)):
            d=(c[0]+u,c[1]+v)
            if abs(d[0])<=nx and abs(d[1])<=nz and d not in seen and h(d)-h(c)<=7.4 and h(d)<100 and not shut(d): seen.add(d); todo.append(d)
    up=[c for c in seen if 24<h(c)<34 and abs(c[0]*step)<330 and abs(c[1]*step)<290]
    return [f'gerbang bocor: dataran tengah tercapai di sekitar ({up[0][0]*2}, {up[0][1]*2}), {len(up)*4} stud persegi'] if up else []
def report():
    bad=[]; P=[v['Position'] for v in I.groups['Enemy'].values()]; zone=lambda i: next(n for n,k in enumerate((9,12,14,16,24,32,35,43)) if i<k)
    for i,p in enumerate(P):
        for j,q in enumerate(P[:i]):
            if zone(i)!=zone(j) and math.dist(p,q)<60: bad.append(f'E{j+1:02d}-E{i+1:02d}: beda kelompok hanya {math.dist(p,q):.0f} stud')
    r=next((r-1 for r in range(3,70) if any(abs(I.height(4+math.cos(t/24*math.pi)*r,28+math.sin(t/24*math.pi)*r)-TOPY)>.3 for t in range(48))),70); print('lapangan puncak kosong sampai jari-jari',r)
    if r<32: bad.append(f'lapangan puncak hanya jari-jari {r}')
    if '--write' not in sys.argv or 1: bad+=locked()
    walk=I.walk_from(BX,BZ+30); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g_ in ('Places','Tool','Guard','Mark','Enemy','Container'):
        far=[k for k,v in I.groups[g_].items() if c(v['Position'])>200]
        if far: print('tidak tersambung jalan:',g_,far)
    print('dari puncak (detik):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in I.groups['Mark'].items())); print('samping tanjakan yang tidak muat:',len(STUCK)); print('\n'.join(bad)); return bad
if __name__=='__main__':
    I.far=75
    patch()
    if '--draft' in sys.argv: I.write('TimberfallChute'); sys.exit()   # tulis tanpa periksa, untuk dirender selagi pemeriksa jalan
    I.see=9; part=next((a[7:] for a in sys.argv if a.startswith('--part=')),'')   # --part=bentuk / --part=isi: dua separuh yang bisa jalan bersamaan
    bad=[] if part=='isi' else [b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]
    if part!='bentuk': bad+=report()   # serpihan <= 8 stud persegi: terlalu sempit untuk berdiri; diuji lagi di Play
    from collections import Counter; print(Counter(b['Name'] for b in I.blocks).most_common())
    if '--write' in sys.argv and not part and (not bad or '--force' in sys.argv): I.write('TimberfallChute')
