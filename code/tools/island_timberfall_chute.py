# Denah awal Timberfall Chute (T3_TimberfallChute). Dari code/: python tools/island_timberfall_chute.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault World_and_Enemies 2 "Timberfall Chute"): dataran bawah berhutan redwood (0-14) terbuka ke segala arah -> tebing dengan
# TIGA gerbang (utara, tenggara, barat daya) -> dataran tengah (20) berisi tiga menara derek -> bahu (32) -> lapangan puncak (44).
# Pulau ini tidak punya lantai persegi (IslandPlansConfig.Hollow): semua pijakan = balok di sini.
# az = arah kompas (0 = -Z, 90 = +X); f = jarak dari tengah, 1 = tepi terjauh.
import math, random, sys; sys.path.insert(0,'tools')
from island_kit import Island, BOTTOM
W,Z=740,636; MIDY,SHY,TOPY,CABLE=20,32,44,74   # 4x luas Tipe 2 (user 2026-12-27; 1480 x 1272 kebesaran)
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
def pol(az,f): a=math.radians(az); return 358*f*math.sin(a),-306*f*math.cos(a)
def coast(az): a=math.radians(az); return .94+.035*math.sin(3*a+.6)+.03*math.sin(5*a+2.1)+.02*math.sin(8*a+4)
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
# --- hamparan pasir: isi, lalu tiga lingkar pelat tepi (0, -1, -2)
def reach(z,sign):   # x tepi pantai pada garis z
    best=0
    for k in range(720):
        az=k/2; x,zz=pol(az,coast(az))
        if abs(zz-z)<4 and x*sign>0: best=max(best,abs(x))
    return best
for i in range(21):
    z=-290+29*i; l,r=(min(reach(z+q,s) for q in (-13,0,13))-12 for s in (-1,1))
    if min(l,r)>30: I.shore((r-l)/2,z,l+r,31,0)
az=k=0
while az<360:
    x,z=pol(az,coast(az)); x2,z2=pol(az+4,coast(az+4)); step=4*42/math.hypot(x2-x,z2-z); m=az+step/2; x,z=pol(m,coast(m)); q=-math.degrees(math.atan2(z2-pol(az,coast(az))[1],x2-pol(az,coast(az))[0]))
    n=math.hypot(x,z); ux,uz=x/n,z/n; k+=1; put=lambda out,w,d,top: I.shore(x+ux*out,z+uz*out,w,d,top,q+(5,-6,4,-8,7)[k%5])
    put(-21,58,52,0)
    if k%2: put(8.3+k%3*3,50,30,-1.0)
    if k%4==1: put(19.6,34,24,-2.0)
    az+=step
# --- dataran tengah (Y 20): gabungan teras, beda tinggi kecil supaya tidak sebidang
C=I.terrace(0,0,216,180,MIDY,4)
LN=I.terrace(-20,-94,176,74,MIDY+.3,-6); LNE=I.terrace(107,-66,112,106,MIDY-.3,8); LE=I.terrace(118,29,90,86,MIDY+.6,-9)
LSE=I.terrace(95,75,88,80,MIDY+.15,-30); LS=I.terrace(4,118,136,108,MIDY-.45,5); LSW=I.terrace(-98,78,88,80,MIDY+.45,33)
LW=I.terrace(-123,2,86,120,MIDY-.15,6); LNW=I.terrace(-102,-80,106,92,MIDY+.75,-10)
# --- tiga gerbang: halaman gerbang (Y 8) menempel tebing, tanjakan lebar ke atas
GATES=[]
def yard(block,side,off,w,d,yaw,label):
    a=math.radians(block.get('Yaw',0)); hx,hz=block['Size'][0]/2,block['Size'][2]/2
    lx,lz={'-z':(off,-hz-d/2+8),'+x':(hx+d/2-8,off),'-x':(-hx-d/2+8,off)}[side]; x,z=turn(block['Position'][0],block['Position'][2],block.get('Yaw',0),lx,lz)
    y=I.terrace(x,z,*((w,d) if side=='-z' else (d,w)),8,yaw,label); q=I.ramp(block,side,off,28,8); GATES.append(q)
    for s,h,e in ((-1,29,0),(1,30.5,2)):   # dua batu tinggi mengapit tanjakan: satu-satunya celah = barikade
        X,Y=turn(q['Position'][0],q['Position'][2],q['Yaw'],s*(14+10.5),-1+e); I.rock(X,Y,21,34,h,q['Yaw'],'RockDark','Peak')
    return y
GN=yard(LN,'-z',-48,84,66,-6,'North Gate'); GSE=yard(LSE,'+x',2,80,66,-30,'Southeast Gate'); GSW=yard(LSW,'-x',-2.4,80,66,33,'Southwest Gate')
for b,s,o,w in ((GN,'-z',6,26),(GN,'+x',-14,20),(GN,'-x',-10,20),(GSE,'+x',-5,26),(GSE,'-z',14,20),(GSE,'+z',12,20),(GSW,'-x',4,26),(GSW,'-z',-13,20),(GSW,'+z',-12,20)): I.ramp(b,s,o,w,0)
# --- bahu (32) & lapangan puncak (44)
PK=I.terrace(0,0,106,118,TOPY,5,'Timberfall Peak')
SNE=I.terrace(80,-22,72,64,SHY,8); SS=I.terrace(-2,84,74,62,SHY+.3,-4); SNW=I.terrace(-80,-18,72,64,SHY-.3,-7)
I.ramp(PK,'+x',-22,22,SHY); I.ramp(PK,'+z',2,22,SHY+.3); I.ramp(PK,'-x',-18,22,SHY-.3)
I.ramp(SNE,'+z',8,20,MIDY); I.ramp(SS,'+x',6,20,MIDY-.45); I.ramp(SS,'-x',4,20,MIDY-.45); I.ramp(SNW,'+z',-8,20,MIDY-.15)
# jalan masuk keempat: batang redwood tumbang dari Old Stand
OS=I.terrace(-8,-114,46,38,TOPY-.9,4,'Old Stand'); OM=I.terrace(36,-106,54,52,SHY,-5)
I.ramp(OS,'+x',0,18,SHY); I.ramp(OM,'+x',2,20,MIDY-.3)
I.add('Bridge',(12,4,50),(-7,TOPY-4.45,-76),None,2,'Trunk','Fallen Redwood')
# --- bukit stasiun peluncur di samping tiap menara
STN=[]   # menara: pusat; stasiun: bukit
TOWER=((131,-84,8),(16,142,7),(-118,-96,-10)); HILL=((141,-26,40,36,8),(-42,144,40,38,7),(-142,-36,38,42,6))
for x,z,w,d,y in HILL: STN.append(I.terrace(x,z,w,d,MIDY+7,y))
I.ramp(STN[0],'-z',2,17,MIDY-.3); I.ramp(STN[1],'+x',-4,17,MIDY-.45); I.ramp(STN[2],'-z',0,17,MIDY+.75)
# --- kawasan dataran bawah
SAW=I.terrace(257,-7,100,88,4,5,'Sawmill Yard'); STU=I.terrace(-272,7,84,78,3.8,-8,'Giant Stump')
MIR=I.terrace(-118,220,82,62,4,-12); MIR2=I.terrace(-120,222,50,44,10.5,-8,"Mira's Lookout")
SKI=I.terrace(196,-160,88,70,3.8,28); SKI2=I.terrace(200,-162,56,44,10,24,'Skid Road')
SPL=I.terrace(140,216,86,62,3.8,-14,"Splitter's Camp"); NLA=I.terrace(26,-238,98,56,4,4,'Log Boom Landing'); SLA=I.terrace(-6,244,100,54,4,-5,'South Chute')
FAL=I.terrace(-194,-162,112,68,3.9,-34,'Fallen Giant')
H1=I.terrace(118,-226,50,42,3.9,12); H2=I.terrace(-104,-240,52,42,3.7,-10)
H5=I.terrace(263,91,46,50,3.9,-12); H6=I.terrace(-280,-82,46,46,3.7,10); H7=I.terrace(-264,94,46,46,3.7,18); H8=I.terrace(274,-88,44,44,3.6,-8)
for b,w,sides in ((SAW,22,'+x-x-z+z'),(STU,22,'+x-x-z+z'),(MIR,18,'+x-x-z+z'),(SKI,18,'+x-x-z+z'),(SPL,20,'+x-x-z+z'),(NLA,20,'+x-x-z+z'),(SLA,20,'+x-x-z+z'),(FAL,20,'+x-x-z+z'),
    *((h,15,s) for h,s in ((H1,'-z+x+z'),(H2,'-z-x+z'),(H5,'+x-x+z'),(H6,'+x-x-z'),(H7,'+x-x+z'),(H8,'+x-x-z')))):
    for k in range(0,len(sides),2):
        side=sides[k:k+2]; half=b['Size'][0 if side[1]=='z' else 2]/2-w/2-5; I.ramp(b,side,R.uniform(-.55,.55)*half,w,0)
I.ramp(MIR2,'+x',-3,15,4); I.ramp(MIR2,'-z',6,15,4); I.ramp(SKI2,'-x',2,15,3.8); I.ramp(SKI2,'+z',-4,15,3.8)
RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; STUCK=[(b['Position'],f) for b in RAMPS if b not in GATES for f in [I.flank(b,ledge=False)] if f]
# --- lantai hutan: lembar rumput bertingkat, beda <= 1 stud, jadi dijalani tanpa tanjakan
def sheet(x,z,w,d,top,yaw,tone='Grass',tries=(0,.11,-.11,.2,-.22)):
    for t in tries:
        b=I.pad(x,z,w,d,round(top+t,2),yaw,tone); flat=[c for c in near(x,z,math.hypot(w,d)/2) if c is not b and not c.get('Shape') and abs(c['Position'][1]+c['Size'][1]-top-t)<.1]
        if not any(I.overlap(b,c) or I.overlap(c,b) for c in flat): return b
        I.blocks.pop(); I.bins=None
def near(x,z,r): return [c for c in I.solid() if math.dist((x,z),(c['Position'][0],c['Position'][2]))<r+math.hypot(c['Size'][0],c['Size'][2])/2]
def edge(x,z):   # 1 = garis pantai
    az=math.degrees(math.atan2(x/358,-z/306)); return math.hypot(x/358,z/306)/coast(az)
L1=[]; L2=[]
for gx in range(-330,331,54):
    for gz in range(-275,276,50):
        x,z=gx+R.uniform(-9,9)+(27 if (gz//50)%2 else 0),gz+R.uniform(-8,8)
        if edge(x,z)>.84 or I.height(x,z)>9.5: continue
        b=sheet(x,z,R.uniform(58,76),R.uniform(52,68),.72,R.uniform(-14,14)); L1+=[b] if b else []
for b in L1:
    if R.random()<.5: x,_,z=b['Position']; c=sheet(x+R.uniform(-8,8),z+R.uniform(-8,8),R.uniform(30,42),R.uniform(28,38),b['Size'][1]+.8,R.uniform(-20,20)); L2+=[c] if c else []
for b in L2:
    if R.random()<.4: x,_,z=b['Position']; sheet(x,z,R.uniform(17,23),R.uniform(16,21),b['Size'][1]+.8,R.uniform(-25,25))
# --- jalan setapak tanah merah: lingkar keliling + cabang ke tiap pantai & gerbang
TRAIL=[]
def trail(pts,w=10):
    for (x1,z1),(x2,z2) in zip(pts,pts[1:]):
        n=max(1,round(math.dist((x1,z1),(x2,z2))/15))
        for i in range(n):
            u=(i+.5)/n; x,z=x1+(x2-x1)*u+R.uniform(-2,2),z1+(z2-z1)*u+R.uniform(-2,2); h=I.height(x,z); TRAIL.append((x,z))
            yaw=math.degrees(math.atan2(x2-x1,z2-z1))+R.uniform(-5,5); hs=[I.height(*turn(x,z,yaw,a,b)) for a in (-w/2,0,w/2) for b in (-9,-4.5,0,4.5,9)]
            if max(hs)-min(hs)>1.05 or any(I.inside(x,z,b,4) for b in RAMPS): continue
            y0=0 if h<4 else h-1
            for t in (.14,.26,.38):
                b=I.add('Pad',(w,round(max(hs)+t-y0,2),19),(x,y0,z),None,yaw,'Path'); top=max(hs)+t
                if not any(abs(c['Position'][1]+c['Size'][1]-top)<.1 and not c.get('Shape') and I.overlap(b,c) for c in near(x,z,15) if c is not b): break
                I.blocks.pop(); I.bins=None
LOOP=[pol(a,.70+.03*math.sin(math.radians(a*4))) for a in range(0,361,15)]; trail(LOOP)
g=lambda b,s,o,out: (lambda hx,hz:turn(b['Position'][0],b['Position'][2],b.get('Yaw',0),*{'-z':(o,-hz-out),'+z':(o,hz+out),'+x':(hx+out,o),'-x':(-hx-out,o)}[s]))(b['Size'][0]/2,b['Size'][2]/2)
trail([pol(350,.88),pol(350,.7),g(GN,'-z',6,20)]); trail([pol(120,.88),pol(120,.7),g(GSE,'+x',-5,20)]); trail([pol(238,.88),pol(238,.7),g(GSW,'-x',4,20)])
for a in (45,90,140,180,218,270,318): trail([pol(a,.88),pol(a,.7)])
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
BX,BZ=-3,-36
def cage(s=20,h=29):
    for a in (-1,1):
        for b in (-1,1): I.add('Cage',(3.4,h,3.4),(BX+a*s/2,TOPY,BZ+b*s/2),None,0,'Trunk')
    for i in range(6):
        y=TOPY+1+i*4.6
        for q in (-1,1): I.add('Cage',(s+6,2.6,2.6),(BX,y,BZ+q*(s/2-.2)),None,0,'Trunk'); I.add('Cage',(2.6,2.6,s+6),(BX+q*(s/2-.2),y+1.3,BZ),None,0,'Trunk')
    for i in range(5): I.add('Cage',(3,2.4,s+4),(BX-s/2+2+i*(s-4)/4,TOPY+h-1,BZ),None,0,'Trunk')
    I.blocks[-3]['Label']='Beacon Cage'
cage(); I.add('Wedge',(5,5,7),(BX,TOPY,BZ+16),'Ramp',180,'Signal','Last Wedge')
stand('Chest',BX+22,BZ+2,8,6,4.6,12,'Metal','Legendary Chest')
# --- menara derek rangka A: tiga tingkat mengecil, kabel tegang ke puncak sangkar
for n,(x,z,y) in enumerate(TOWER):
    b=I.height(x,z); H=CABLE-b
    for lv,(r,u) in enumerate(((11,0),(7.6,1),(4.2,2))):
        for a in (-1,1):
            for c in (-1,1): X,Y=turn(x,z,y,a*r,c*r); I.add('Post',(3.4-.5*lv,H/3+.6,3.4-.5*lv),(X,b+H/3*u-(.5 if not lv else 0),Y),None,y,'Trunk')
        deck('TowerDeck',x,z,2*r+(7-lv*1.6),2*r+(7-lv*1.6),b+H/3*(u+1)-.5,y)
    I.blocks[-1]['Label']=('Northeast','South','Northwest')[n]+' Winch Tower'
    I.add('Cable',(8,3.6,3.6),(x,CABLE,z),None,y,'Metal'); l=math.dist((x,z),(BX,BZ)); cable((x,CABLE,z),(BX,CABLE,BZ),1,1.8)
    # stasiun: rel ke laut (gelap) & rel ke menara (kuning), tuas, kayu bermuatan
    sx,sz=STN[n]['Position'][0],STN[n]['Position'][2]; sy=I.height(sx,sz); out=math.atan2(sx,sz)
    for tx,tz,tone in ((sx+math.sin(out)*15,sz+math.cos(out)*15,'HullDark'),(sx+(x-sx)*.27,sz+(z-sz)*.27,'Signal')):
        yw=math.degrees(math.atan2(tx-sx,tz-sz)); I.add('ChuteRail',(7,.6,math.dist((sx,sz),(tx,tz))+3),((sx+tx)/2,sy+.05+(.35 if tone=='Signal' else 0),(sz+tz)/2),None,yw,tone)
    a=math.atan2(sx-x,sz-z); I.add('LogPile',(6,6,15),(sx+math.sin(a)*6,sy-.4,sz+math.cos(a)*6),None,math.degrees(a)+90,'Trunk','Chute Station')
    X,Y=sx+math.cos(a)*13,sz-math.sin(a)*13; I.add('Switch',(1.4,5,1.4),(X,I.height(X,Y),Y),None,0,'Signal')
    ox,oz=pol(math.degrees(math.atan2(sx/358,-sz/306)),1.0); cable((sx,sy+20,sz),(ox,-2,oz),9); I.add('Post',(2.6,21,2.6),(sx+math.sin(a)*15,sy-.5,sz+math.cos(a)*15),None,0,'Trunk')
    I.add('Buoy',(7,5,7),(ox,-6,oz),None,20,'Signal')
# --- empat kabel turun dari puncak ke pantai (Ride Chute)
RIDE=((24,-54,6,'North'),(49,14,90,'East'),(-16,54,184,'South'),(-49,16,270,'West')); LINES=[]
for x,z,a,name in RIDE:
    ox,oz=pol(a,.86); cable((x,TOPY+9,z),(ox,I.height(ox,oz)+10,oz),10,1.3,'Metal'); LINES.append(((x,z),(ox,oz)))
    if name!='North': I.add('Post',(2.4,11,2.4),(x,TOPY-.5,z),None,0,'Trunk')
    stand('Post',ox,oz,2.4,2.4,11)['Label']=name+' Ride End'
# --- barikade gerbang (tembus sampai kodenya ada), pasak & kayu siap meluncur di bibir tebing
for blk,side,off in ((LN,'-z',-48),(LSE,'+x',2),(LSW,'-x',-2.4)):
    r=next(b for b in I.blocks if b['Name']=='Ramp' and b['Size'][0]==28 and I.inside(*g(blk,side,off,10),b)); yw=r['Yaw']; bx,bz=r['Position'][0],r['Position'][2]
    fx,fz=turn(bx,bz,yw,0,-r['Size'][2]/2-3); I.add('Barricade',(29,10,3),(fx,8,fz),None,yw,'HullDark','Barricade')
    for q in (-1,1): X,Y=turn(bx,bz,yw,q*21,r['Size'][2]/2+11); stand('LogPile',X,Y,9,9,9,yw,'Trunk')
    X,Y=turn(bx,bz,yw,19,-r['Size'][2]/2-7); I.add('Wedge',(5,5,7),(X,8,Y),'Ramp',yw,'Signal','Cut Wedge')
# --- Sawmill Yard
def on(b,lx,lz): return turn(b['Position'][0],b['Position'][2],b.get('Yaw',0),lx,lz)
x,z=on(SAW,-18,-20); shed(x,z,5,56,32,13,7); stand('SawRack',x,z,36,6,8,5,'HullDark')
x,z=on(SAW,31,-24); stand('HouseWall',x,z,26,24,14,5,'Hull',"Bram's Roof"); BRAM=(x,z)
for lx,lz,w,d,y in ((-30,24,30,10,0),(-30,37,24,8,3),(37,12,9,24,0),(10,36,8,8,20),(-45,4,7,7,10),(14,10,8,7,-12)): x,z=on(SAW,lx,lz); stand('LogPile' if max(w,d)>20 else 'Crates',x,z,w,d,8,5+y,'Trunk' if max(w,d)>20 else 'HullDark')
# --- tunggul raksasa & lapak pedagang
x,z=on(STU,-8,-6); stand('Stump',x,z,32,32,14,20,'Trunk','Giant Stump'); I.add('Stump',(31.4,13.5,31.4),(x,I.blocks[-1]['Position'][1],z),None,65,'Trunk')
x,z=on(STU,25,12); shed(x,z,-8,22,16,11,5); MER=on(STU,25,9.5); x,z=on(STU,25,15.4); stand('Chest',x,z,14,3,4.4,-8,'HullDark')
# --- menara Mira: pintunya diganjal dua batang kayu
x,z=on(MIR2,-8,-3); b=I.height(x,z)
for a in (-1,1):
    for c in (-1,1): X,Y=turn(x,z,-8,a*7,c*7); I.add('Post',(2.4,24,2.4),(X,b-.5,Y),None,-8,'Trunk')
deck('LookoutDeck',x,z,19,19,b+23,-8,label="Mira's Tower"); MIRA=(x,z)
for q in (-1,1): X,Y=turn(x,z,-8,12.5,q*6); stand('LogPile',X,Y,6,10,7,-8,'Trunk'); X,Y=turn(x,z,-8,18,q*6); I.add('Wedge',(4,4,5),(X,b,Y),'Ramp',90-8,'Signal')
# --- batang tumbang raksasa yang bisa dilewati di dalamnya
x,z=on(FAL,0,-3); fy=-34; b=I.height(x,z)
for q in (-1,1): X,Y=turn(x,z,fy,0,q*9.5); I.add('LogWall',(84,14,4.5),(X,b-.5,Y),None,fy,'Trunk')
I.add('LogRoof',(84,4.5,23),(x,b+13.5,z),None,fy,'Trunk','Hollow Redwood')
# --- jalur seret kayu, tumpukan kayu pantai, papan peta, kemah
x,z=on(SKI2,3,-7); stand('LogPile',x,z,34,9,9,24,'Trunk')
for i in range(4): X,Y=on(SKI,-28+16*i,-28); stand('CampLog',X,Y,3,11,.9,28)
for b,rows in ((NLA,((-38,-6,10,30),(-25,-4,9,27),(33,-8,28,10))),(SLA,((38,4,10,30),(25,6,9,27),(-34,-8,28,10)))):
    for lx,lz,w,d in rows: x,z=on(b,lx,lz); stand('LogPile',x,z,w,d,8.6,b.get('Yaw',0)+lx%5-2)
x,z=on(NLA,3,-14); I.add('Wedge',(5,5,7),(x,I.height(x,z),z),'Ramp',0,'Signal','Cut Wedge')
x,z=on(SLA,0,12); stand('Post',x,z,12,2,10,-5,'HullDark','Treasure Map Board'); MAPB=on(SLA,0,6)
for lx,lz,y in ((-28,12,10),(-6,18,-14),(27,-15,28)): x,z=on(SPL,lx,lz); shed(x,z,y,15,12,9,5)
for lx,lz in ((0,-8),(10,-3),(1,3)): x,z=on(SPL,lx,lz); stand('CampLog',x,z,8,2.2,.9,lx*7)
for lx,lz,q in ((34,14,10),(37,2,7),(18,22,8)): x,z=on(SPL,lx,lz); stand('Stump',x,z,q,q,8.6,lx)
# --- titik isi
def at(*q): return [(round(x,2),round(I.height(round(x,2),round(z,2)),3),round(z,2)) for x,z in q]
one=lambda x,z: dict(Position=at((x,z))[0])
I.groups['Places']={'Beacon':dict(Position=(BX,TOPY,BZ)),'Arrival':one(*pol(8,.9)),'Merchant':one(MER[0],MER[1]),'MapBoard':one(*MAPB),'LastWedge':one(BX,BZ+22),'LegendaryChest':one(BX+22,BZ+8)}
E=[(0,24),(-15,8),(15,8),(-18,32),(18,32),(-36,-4),(36,-4),(-30,46),(30,46)]                                     # E01 kapten, 02-05 pengawal, 06-09 bantuan
E+=[on(GN,8,-8),on(GN,-12,-12),on(GN,0,-24),on(GSE,14,-10),on(GSE,20,10),on(GSW,-14,-10),on(GSW,-20,10)]              # E10-16 tiga gerbang
def camp(x,z,y): return [turn(x,z,y,q*math.sin(math.radians(a)),q*math.cos(math.radians(a))) for a,q in ((0,20),(50,24),(90,20),(130,24),(180,20),(230,24),(270,20),(310,24))]
for x,z,y in TOWER: E+=camp(x,z,y+12)                                                                                    # E17-40 delapan per menara
E[32:32]=[on(SAW,14,0),on(SAW,26,6),on(SAW,0,14)]                                                                        # E33-35 Sawmill; menara ketiga jadi E36-43
I.points('Enemy','E',at(*E)); I.points('Guard','G',at(BRAM,MIRA))
I.points('Tool','T',at((-40,-44),(42,48),(-16,-120),(152,-38),(-32,150),on(SAW,-18,-1),on(STU,14,-24),on(MIR2,14,14),on(SKI2,-16,12),on(FAL,10,-3),on(SPL,-20,-20),on(NLA,8,14),on(H5,0,0),on(H6,0,0)))
CON=[(-42,42),(44,-46),(20,-88),(44,-122),(102,-6),(-104,-2),(-28,98),(96,62),(-84,74),(-44,-84),(148,34),(-150,24),(58,130),(152,-104)]
CON+=[on(b,lx,lz) for b,lx,lz in ((GN,-34,-22),(GN,34,-20),(GSE,24,30),(GSE,22,-32),(GSW,-22,32),(GSW,-22,-32),(SAW,0,30),(SAW,42,34),(SAW,-44,-38),(STU,32,-28),(STU,-30,30),(MIR,28,-24),(MIR2,18,-14),(SKI,-36,26),(SKI2,20,14),(FAL,-22,-3),(FAL,42,24),(SPL,-10,-24),(SPL,36,24),(NLA,18,18),(NLA,-42,18),(SLA,40,-18),(SLA,-12,-20),(H1,10,-9),(H2,-12,8),(H5,12,14),(H6,-12,-12),(H7,10,9),(H8,-9,11))]
I.points('Container','C',at(*CON))
I.points('Mark','M',at(pol(24,.84),pol(66,.84),pol(108,.84),pol(136,.84),pol(192,.86),pol(236,.84),pol(292,.84),pol(334,.84)))
# --- redwood raksasa: rimbun di dataran bawah, sisakan alur pandang di bawah kabel, arena, jalan, & titik isi
SPOT=[(v['Position'][0],v['Position'][2]) for g_ in I.groups.values() for v in g_.values()]; TREES=[]
def seg(p,a,b): dx,dz=b[0]-a[0],b[1]-a[1]; t=max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dz)/(dx*dx+dz*dz))); return math.dist(p,(a[0]+dx*t,a[1]+dz*t))
LINES+=[((x,z),(BX,BZ)) for x,z,_ in TOWER]+[((s['Position'][0],s['Position'][2]),pol(math.degrees(math.atan2(s['Position'][0]/358,-s['Position'][2]/306)),1)) for s in STN]
STAND=[b for b in I.blocks if b['Name'] in ('LogPile','Post','ShedRoof','HouseWall','Crates','Stump','LogWall','LogRoof','SawRack','Bridge','Cage','CampLog','LookoutDeck')]
VIEW=[((BX,BZ),(380*math.sin(math.radians(a)),-380*math.cos(math.radians(a)))) for a in range(0,360,30)]   # dari tiap arah laut sangkarnya terlihat di sela batang
TOWVIEW=[((x,z),(x*2.9,z*2.9)) for x,z,_ in TOWER]
KIND=dict(Giant=(25,240),Tall=(15,165),Young=(6.5,72))   # tebal & tinggi cetakan ukuran 1 (assets/models/source/redwood_forest.py)
def redwood(kind,x,z,k):
    w=KIND[kind][0]*k; r=w*.7; ys=[I.height(x+r*math.cos(t),z+r*math.sin(t)) for t in [q*math.pi/6 for q in range(12)]]; y=I.height(x,z)
    if min(ys)<y-1.2 or max(ys)>y+1.2 or edge(x,z)>(.89 if w>12 else .92): return
    if any(math.dist((x,z),p)<w*.75+4.5 for p in SPOT) or any(math.dist((x,z),t[1:3])<(w+t[4])*.62+(9 if w>12 else 6) for t in TREES) or any(seg((x,z),*l)<w/2+9 for l in LINES) or any(seg((x,z),*l)<w*.85+2 for l in VIEW) or any(seg((x,z),*l)<w/2+(14 if w>12 else 11) for l in TOWVIEW): return
    if any(math.dist((x,z),t)<w*.7+5 for t in TRAIL) or any(I.inside(x,z,b,r+4) for b in RAMPS+STAND) or any(I.inside(x,z,b,r+1) for b in I.blocks if b['Name']=='Flank'): return
    if y>TOPY-2: return
    TREES.append((kind,x,z,k,w,y)); return True
def grow(kind,n,size,area,tries=9000):
    done=0
    for _ in range(tries):
        if done==n: break
        a=R.uniform(0,360); done+=bool(redwood(kind,*pol(a,math.sqrt(R.uniform(area[0]**2,area[1]**2))),R.uniform(*size)))
    print(f'redwood {kind} {size} {area}: {done}/{n}')
grow('Giant',9,(1.02,1.2),(.5,.9),20000); grow('Giant',8,(.86,1.0),(.5,.9),20000); grow('Giant',4,(.8,.95),(.25,.5)); grow('Tall',26,(.85,1.2),(.45,.9)); grow('Tall',10,(.8,1.05),(.15,.5)); grow('Young',34,(.8,1.35),(.2,.9))
for i,(kind,x,z,k,w,y) in enumerate(TREES):
    a=(i*137)%360; h=KIND[kind][1]*k; x,z=round(x,2),round(z,2)
    if w>11: I.add('TreeTrunk',(round(w*1.18,1),round(w*.5,1),round(w*1.18,1)),(x,y-1,z),None,a+45,'Trunk')   # pangkal melebar
    I.add('TreeTrunk',(round(w*.86,1),round(h*.7),round(w*.86,1)),(x,y-1,z),None,a,'Trunk')
    I.decor.append(dict(Name='Redwood'+kind,Position=(x,round(y-.3,2),z),Yaw=a,Scale=round(k,3)))
for b in I.blocks:
    b['Yaw']=round(b.get('Yaw',0)%360,1); b['Position']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Position'])); b['Size']=tuple(round(v,1 if i!=1 else 2) for i,v in enumerate(b['Size']))
    b['Yaw']=round(b['Yaw']) if b['Name'] in ('TreeTrunk',) else b['Yaw']
    if not b['Yaw']: del b['Yaw']
I.bins=None
def under():
    # tanaman bawah: pakis di kaki pohon, semak di lereng tanjakan, hamparan di sela jalan
    I.memo=None
    for kind,x,z,k,w,y in TREES:
        if kind!='Young' or R.random()<.35: I.cluster(x,z,w*.75+7,3 if kind=='Giant' else 2,('RedwoodFern','RedwoodSorrel','RedwoodFern','RedwoodHuckle'))
    for _ in range(70):
        x,z=pol(R.uniform(0,360),math.sqrt(R.uniform(.12,.74))); I.cluster(x,z,9,2,('RedwoodFern','RedwoodSorrel','RedwoodHuckle') if R.random()<.7 else ('RedwoodSorrel','RedwoodFern'))
    I.shrub(('RedwoodFern','RedwoodHuckle','RedwoodFern'))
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
    up=[c for c in seen if 18.5<h(c)<26 and abs(c[0]*step)<165 and abs(c[1]*step)<150]
    return [f'gerbang bocor: dataran tengah tercapai di sekitar ({up[0][0]*2}, {up[0][1]*2}), {len(up)*4} stud persegi'] if up else []
def report():
    bad=[]; P=[v['Position'] for v in I.groups['Enemy'].values()]; zone=lambda i: next(n for n,k in enumerate((9,12,14,16,24,32,35,43)) if i<k)
    for i,p in enumerate(P):
        for j,q in enumerate(P[:i]):
            if zone(i)!=zone(j) and math.dist(p,q)<40: bad.append(f'E{j+1:02d}-E{i+1:02d}: beda kelompok hanya {math.dist(p,q):.0f} stud')
    r=next((r-1 for r in range(3,70) if any(abs(I.height(2+math.cos(t/24*math.pi)*r,22+math.sin(t/24*math.pi)*r)-TOPY)>.3 for t in range(48))),70); print('lapangan puncak kosong sampai jari-jari',r)
    if r<32: bad.append(f'lapangan puncak hanya jari-jari {r}')
    if '--write' not in sys.argv or 1: bad+=locked()
    walk=I.walk_from(BX,BZ+24); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g_ in ('Places','Tool','Guard','Mark','Enemy','Container'):
        far=[k for k,v in I.groups[g_].items() if c(v['Position'])>200]
        if far: print('tidak tersambung jalan:',g_,far)
    print('dari puncak (detik):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in I.groups['Mark'].items())); print('samping tanjakan yang tidak muat:',len(STUCK)); print('\n'.join(bad)); return bad
if __name__=='__main__':
    I.far=40
    patch(); under(); I.raster()
    if '--draft' in sys.argv: I.write('TimberfallChute'); sys.exit()   # tulis tanpa periksa, untuk dirender selagi pemeriksa jalan
    I.see=9; part=next((a[7:] for a in sys.argv if a.startswith('--part=')),'')   # --part=bentuk / --part=isi: dua separuh yang bisa jalan bersamaan
    bad=[] if part=='isi' else [b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]
    if part!='bentuk': bad+=report()   # serpihan <= 8 stud persegi: terlalu sempit untuk berdiri; diuji lagi di Play
    from collections import Counter; print(Counter(b['Name'] for b in I.blocks).most_common())
    if '--write' in sys.argv and not part and (not bad or '--force' in sys.argv): I.write('TimberfallChute')
