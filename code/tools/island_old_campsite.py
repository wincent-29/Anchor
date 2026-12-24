# Denah awal Old Campsite (T1_OldCampsite). Dari code/: python tools/island_old_campsite.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk: dua bukit yang dipisah parit pasir. Kiri rendah = tanah lapang Beacon (Y 3); kanan-belakang tinggi = kemah kru
# yang hilang (Y 15) dengan tenda besar sebagai landmark. Naiknya memutar lewat langkan kiri (Y 8), rak bekal (Y 7,5),
# atau langkan timur (Y 6,5).
import math, sys; sys.path.insert(0,'tools')
from island_kit import Island
OPEN=('TentRoof','TentDoor')   # atap di atas kepala & kain pintu: bukan lantai
class Camp(Island):
    def solid(s): return [b for b in super().solid() if b['Name'] not in OPEN]
I=Camp(165,135); D='RockDark'
# --- pantai: 4 tingkat pasir; depan-tengah menjorok ke dalam (muara parit)
LOW,MID,BACK=-2.0,-1.0,1.1
for x,z,w,d,t,y in (
 (-62,-69,34,18,0,6),(-30,-72,36,18,MID,-5),(-46,-83,24,13,LOW,-8),(-16,-82,20,12,LOW,7),
 (14,-65,26,12,MID,4),(44,-71,34,18,0,6),(70,-66,26,18,MID,-7),(56,-83,26,13,LOW,-5),
 (-84,-46,18,30,0,7),(-87,-16,16,34,MID,-6),(-85,16,18,32,0,5),(-86,46,17,30,MID,-8),(-96,-30,12,22,LOW,12),(-96,30,12,24,LOW,-9),
 (86,-42,18,30,0,-6),(88,-12,16,34,MID,7),(90,20,16,30,LOW,-5),(86,50,18,30,0,8),(98,-26,12,20,LOW,-12),(97,42,12,20,LOW,10),
 (-62,70,32,16,0,-6),(-30,72,36,17,MID,5),(4,71,36,16,0,-4),(38,73,34,17,MID,6),(68,70,30,16,0,-7),(-46,83,24,12,LOW,8),(18,83,26,12,LOW,-7),(54,84,22,12,LOW,5)):
    I.shore(x,z,w,d,t,y)
for x,z,w,d,t,y,c in ((-79,-62,15,14,9.6,18,D),(80,-60,14,13,11.4,-16,'Rock'),(-78,62,16,15,13.2,-14,D)): I.rock(x,z,w,d,t,y,c,'Corner')
# --- teras
G=I.terrace(-30,-13,62,56,3,-3,'Quiet Clearing')
W=I.terrace(-29.5,36,62,42,8,3,'West Ledge')
S=I.terrace(46,-3.5,40,39,7.5,3,'Supply Shelf')
C=I.terrace(30,37,60,46,15,-2,'Lost Camp')
E=I.terrace(71,33,24,42,6.5,-2,'East Ledge')
I.ramp(G,'-z',-10,18,0); I.ramp(G,'+x',-9,13,0); I.ramp(G,'-x',6,12,0)
I.ramp(W,'-z',-12,12,3); I.ramp(W,'-x',4,12,0)
I.ramp(S,'-z',-4,13,0); I.ramp(S,'-x',-4,12,0)
I.ramp(C,'-x',-8,12,8); I.ramp(C,'-z',22,12,7.5); I.ramp(C,'+x',2,12,6.5)
I.ramp(E,'+z',4,11,0)
# --- tenda
def turn(x,z,y,lx,lz): a=math.radians(y); return x+lx*math.cos(a)+lz*math.sin(a), z-lx*math.sin(a)+lz*math.cos(a)
def roof(x,z,y,w,d,base,rise):
    for s in (-1,1):   # dua baji bertemu di bubungan
        px,pz=turn(x,z,y,s*w/4,0); I.add('TentRoof',(d,rise,w/2),(px,base,pz),'Ramp',y-90*s,'Canvas')
def tent(x,z,b,y,w=11,d=12):   # tenda kecil: pejal, pintunya menghadap -Z lokal
    I.add('TentBody',(w,9.1,d),(x,b-.5,z),None,y,'Canvas'); roof(x,z,y,w+1.4,d+1.4,b+8.5,5.3)   # >= NoStand.MinHeight: atapnya ikut berpenghalang
    px,pz=turn(x,z,y,0,-d/2); I.add('TentDoor',(4.4,6.6,.6),(px,b,pz),None,y,'CanvasDark')
TX,TZ,TB,TY=37,50.6,15,-4    # tenda besar: bisa dimasuki, bukaan depan 23 stud
for s in (-1,1):
    px,pz=turn(TX,TZ,TY,s*12.5,0); I.add('TentWall',(2,12.5,17),(px,TB-.5,pz),None,TY,'Canvas')
px,pz=turn(TX,TZ,TY,0,8.2); I.add('TentWall',(23,12.2,2.6),(px,TB-.5,pz),None,TY,'CanvasDark')
roof(TX,TZ,TY,30,19.5,TB+11.7,13)
I.blocks[-1]['Label']='Captain\'s Tent'
for x,z,b,y in ((12.5,53,15,-24),(-49,46,8,-62),(-55,-30,3,-118),(60.6,-17.3,7.5,93)): tent(x,z,b,y)
# tiang bendera kemah + kain robek
I.add('TentPole',(1.4,31,1.4),(20.6,14.5,51),None,12,'Trunk'); I.add('TentDoor',(8,5,.5),(25,38,51.6),None,-8,'CanvasDark')
# --- bekas api unggun & balok duduk (setinggi langkah)
FX,FZ=24,29
I.rock(FX,FZ,5,5,15.7,20,D,'FirePit',14.5); I.rock(FX,FZ,2.6,2.6,16.05,50,'Trunk','FirePit',14.5)
for x,z,w,d,y in ((15.5,30,2,8,8),(25,37,8,2,-6),(31.5,25,2,7,-24)): I.rock(x,z,w,d,15.95,y,'Trunk','CampLog',14.5)
# --- rumput di lantai terendah
for x,z,w,d,h,y in ((-62,-52,28,18,.5,6),(-12,-55,24,14,.6,-5),(50,-49,36,20,.55,4),(-72,-8,12,30,.5,-4),(72,-28,14,30,.6,6)): I.pad(x,z,w,d,h,y)
for x,z,w,d,b,y in ((-84,17,9,20,0,5),(-60,70,22,8,0,-6),(3,71,26,8,0,-4),(87,-42,9,18,0,-6),(-30,-73,22,8,MID,-5),(40,74,20,8,MID,6)): I.turf(x,z,w,d,b,y)
# --- batu: puncak di pinggir belakang (lebih rendah dari tenda), batu persembunyian
for x,z,w,d,t,y,c in ((57.2,55.2,12,12,26,6,D),(-6,54,12,12,24.5,-8,'Rock'),(-55,24,10,11,18,12,D)): I.rock(x,z,w,d,t,y,c,'Peak')
for x,z,b,w,h,d,y in ((20.2,56.4,15,8,8.8,9,0),(-18,-31,3,8,8.6,6,18),(-51,-6,3,6,8.8,8,-14),(-10,4,3,8,8.7,6,-22),(14,-34,0,8,9.2,7,28),(31,8,7.5,6,8.6,6,-15),(-24,24,8,8,8.6,6,14),(74,17,6.5,7,8.6,6,-20),(-36,-56,0,8,9,6,-12),(38,-46,.55,8,8.8,7,22)):
    I.rock(x,z,w,d,b+h,y,D,'Boulder',b-.6)
# --- pohon
def tree(x,z,b,h,y):
    I.add('TreeTrunk',(4,h,4),(x,b-.5,z),None,y,'Trunk'); c=h*.62
    I.add('TreeLeaves',(c,h*.34,c*.86),(x,b+h*.72,z),None,y+12,'Leaves'); I.add('TreeLeaves',(c*.66,h*.24,c*.7),(x+1.5,b+h*1.03,z-1),None,y+40,'Leaves')
KIND=[]
for x,z,b,h,y,name,scale,yaw in ((-69,-48,.5,28,30,'MistGiant',1.06,75),(-55,12,3,26,10,'MistStilt',.9,310),(-20,49,8,28,45,'MistGiant',.9,160),(-41,29,8,24,20,'MistSnag',.86,20),
    (60,-57,0,29,15,'MistStilt',1.08,215),(62,3,7.5,24,60,'MistGiant',.85,280),(77,46,6.5,24,35,'MistStilt',.98,60),(72,-22,.6,25,5,'MistSnag',1.06,130),(-73,-14,.5,24,25,'MistSnag',.95,240)):
    tree(x,z,b,h,y); KIND.append((name,scale,yaw))
# --- titik isi: di tempat terbuka saja, atap tenda dianggap lantai oleh World/Surface
I.groups['Places']={'Beacon':dict(Position=(-28,3,-10)),'Arrival':dict(Position=(-24,0,-62))}
I.points('Enemy','E',[(-42,3,-24),(-19,3,-23),(-50,3,1),(-13,3,-3),(-30,3,4),(-7,3,-17), (-37,8,41),(46,7.5,-12),(20,15,42),(38,15,34)])
I.points('Tool','T',[(48,15,33),(-10,8,40),(60,7.5,-4),(68,6.5,24),(-54,3,-13)])
I.points('Container','C',[(14,15,40),(45,15,21),(32,7.5,0),(51,7.5,-7),(40,7.5,4),(-50,8,32),(-34,8,50),(-6,3,-34),(-44,3,-36),(67,6.5,51),(52,.55,-52),(-66,.5,-54)])
I.points('Mark','M',[(9,15,26),(-26,8,33),(-18,3,7)])
PLANTS=(('MistMushroom','MistMoss','MistFern'),('MistFern','MistMoss','MistFern','MistMushroom'),('MistMoss','MistFern'),('MistFern','MistFern','MistMoss'))
for x,z,r,n in ((-14,-30,6,4),(-47,-4,6,4),(-50,8,7,5),(-14,8,6,4),(-56,-21,5,3),(-22,28,6,4),(-22,51,7,5),(-52,38,6,4),(-8,46,5,3),(4,46,6,4),(16,56,5,3),(50,45,6,4),(54,18,5,3),(33,-20,5,3),(60,4,6,4),(56,-20,5,3),(76,20,6,4),(78,46,6,4),
    (-66,-50,9,6),(-10,-56,7,4),(46,-52,9,6),(62,-46,6,3),(-72,-10,8,5),(72,-28,8,5),(-84,17,6,3),(-60,70,8,4),(3,71,8,4),(87,-42,6,3),(-30,-73,7,3),(40,74,6,3)):
    I.cluster(x,z,r,n,PLANTS[int(abs(x*5+z*3))%len(PLANTS)])
KEEP=[b for b in I.blocks if b['Name'].startswith('Tent') or b['Name'] in('CampLog','FirePit','Boulder','Peak','Corner')]
I.decor[:]=[d for d in I.decor if not any(I.inside(d['Position'][0],d['Position'][2],b,1.6) for b in KEEP) and not(TX-13<d['Position'][0]<TX+13 and TZ-14<d['Position'][2]<TZ+9)]
# kolisi batang mengikuti model pohonnya (sama dengan Mossy Hollow)
TRUNKS=[b for b in I.blocks if b['Name']=='TreeTrunk']; assert len(TRUNKS)==len(KIND)
for b,(name,scale,yaw) in zip(TRUNKS,KIND):
    x,y,z=b['Position']; w=dict(MistGiant=4.2,MistStilt=3.4,MistSnag=3)[name]*scale
    b['Size']=(round(w,2),12 if name=='MistStilt' else b['Size'][1],round(w,2))
    I.decor=[d for d in I.decor if (d['Position'][0]-x)**2+(d['Position'][2]-z)**2>(3.2 if name!='MistStilt' else 6)**2]
    I.decor.append(dict(Name=name,Position=(x,y+.45,z),Yaw=yaw,Scale=scale))
if __name__=='__main__' and not I.check() and '--write' in sys.argv: I.write('OldCampsite')
