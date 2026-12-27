# Denah awal Redtide Hold (DS3_RedtideHold, pulau 3 cerita Distress Signal). Dari code/: python tools/island_redtide_hold.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (user 2026-12-27, vault Content_Lists/Distress_Signal 2.4): SATU benteng besar yang hampir menutupi pulaunya; tanah asli cuma karang di
# tepi. Ruang terbuka hanya halaman depan & teras. TIGA LANTAI (user 2026-12-27): L1 (Y 4) halaman, aula, sayap, penjara; L2 (Y 18) galeri di
# atas massa pejal + sayap atas; L3 (Y 34) teras laksamana & Beacon di atas galeri. Empat menara meriam di sudut, puncaknya paling tinggi.
# Jalan: dermaga -> halaman -> aula -> tangga kembar -> galeri -> dua tangga -> teras. Pintu belakang barat -> penjara -> tangga sempit -> galeri.
# Lantai yang bertumpuk (`UpperDeck`: sayap atas & teras) tidak terbaca peta tinggi, jadi dilewati pemeriksa di sini dan diuji dengan
# mesin jalur Roblox di Play. Titik di atasnya memakai tinggi tetap dan baru dimasukkan sesudah pemeriksaan.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, seg
W,Z=370,318; FL,TER,TOP=4,18,34                    # lantai 1, 2, 3
HX,FZ,KZ,BZ_=112,-90,-40,102                      # tembok samping; tembok depan; muka bangunan; tembok belakang
Big.skip=('ShedRoof','FortRoof','FortUpper','Lantern','UpperDeck','GateFrame','GateHold','Flag')
Big.nostand=('FortWall','FortUpper','FortBase','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower','Cannon','Cage','Bunks')
I=Big(W,Z,((.02,3,2.4),(.02,5,.6)),53); R=I.r; T=I.terrace; pt=I.pol
I.beach(.6); I.groups['Places']={'Arrival':dict(Position=(0,0,-116))}
for x in (-1,1):
    for z,y in ((-92,1),(100,-1)):                                         # tepi pasir melingkari menara sudut: pelat kecil bersilang, bukan satu kotak besar
        for dx,dz,w,d,top,q in ((0,0,46,50,0,20),(8,-9*y*-1,34,38,0,-16),(-14,-12*y,36,30,0,38),(11,3,40,44,-1,31),(-4,-10*y,48,34,-1,6),(13,-4*y,34,46,-2,12)): I.shore(x*(118+dx),z+dz,w,d,top,x*q*y)
F=T(0,(FZ+BZ_)/2,2*HX+6,BZ_-FZ+6,FL,0,'Redtide Hold'); F['Tone']='RockDark'
KEEP=T(0,(KZ+79+BZ_)/2,148,BZ_-KZ-79,TER,0,'Gallery'); KEEP['Tone']='Path'
LAND=T(-80.5,84.5,15,18,TER-.12,0); LAND['Tone']='RockDark'
MAIN=I.ramp(F,'-z',0,24,0); BACK=I.ramp(F,'-x',58,14,0)
STAIR=[I.add('Ramp',(14,TER-FL,30),(x,FL,25),'Ramp',0,'RockDark') for x in (-25,25)]+[I.add('Ramp',(14,TER-.12-FL,30),(-81,FL,61),'Ramp',0,'RockDark')]
UP=[I.add('Ramp',(14,TOP-TER,32),(x,TER,63),'Ramp',0,'RockDark') for x in (-66,66)]
# --- tembok: ruas lurus dengan bukaan pintu & jendela; ambang di atasnya. `FortBase` = tembok L1 yang di atasnya masih ada L2 (puncaknya
# rata lantai, jadi tanpa penghalang; penghalangnya akan menutup pintu L2)
TICK=[0]
def wall(axis,at,a,b,top,doors=(),base=FL,th=4,tone='Rock',lintel=12,name='FortWall',win=()):
    TICK[0]+=1; top+=(TICK[0]%7)*.13 if name!='FortBase' else 0; cuts=sorted([(c,w,0) for c,w in doors]+[(c,w,1) for c,w in win]); edges=[a]+[e for c,w,_ in cuts for e in (c-w/2,c+w/2)]+[b]
    put=lambda n,p,q,y0,y1,t,k=None: I.add(n,((q-p) if axis=='x' else t,round(y1-y0,2),t if axis=='x' else (q-p)),((p+q)/2 if axis=='x' else at,y0,at if axis=='x' else (p+q)/2),None,0,k or tone)
    for p,q in zip(edges[::2],edges[1::2]):
        if q-p>.5: put(name,p,q,base-.5,top,th)
    for c,w,sill in cuts:
        if sill: put('FortUpper' if name=='FortUpper' else 'FortWall',c-w/2,c+w/2,base-.5,base+(8 if base==FL else 5.5),th-.5)     # L1 = celah panah, terlalu tinggi untuk dilompati
        if top>base+lintel+1: put('GateFrame',c-w/2,c+w/2,base+lintel,top-.2,th-.6,None if sill else 'HullDark')
BASE=dict(name='FortBase',lintel=10.5); UPP=dict(name='FortUpper',base=TER,th=3.4,lintel=11)      # tembok L2 di atas ruangan L1: di peta tinggi akan menutup pintu di bawahnya, jadi dilewati
wall('x',FZ,-HX,HX,19,[(0,18)],th=5,lintel=13)                              # tembok halaman
for s in (-1,1): wall('z',s*HX,FZ+2,KZ-1,18)
R2=33                                                                       # puncak tembok L2 = bawah atap sayap
for s in (-1,1):
    X=lambda a,b: sorted((s*a,s*b))
    wall('x',KZ,*X(32,HX+2),TER,[(s*72,10)],win=[(s*50,6),(s*94,6)],**BASE); wall('x',KZ,*X(32.4,HX+1.6),R2,win=[(s*52,7),(s*72,7),(s*92,7)],**UPP)   # muka bangunan: dua lantai berjendela
    wall('z',s*HX,KZ+1,23,TER-.15,win=[(-20,6),(4,6)],**BASE); wall('z',s*HX,KZ+1,23,R2,win=[(-22,7),(6,7)],**UPP)
    wall('x',24,*X(35,HX-1),TER,[(s*92,10)],tone='RockLight',**BASE); wall('x',24,*X(35,HX-1),R2,[(s*55,11)],tone='RockLight',**UPP)
    wall('z',s*HX,22,BZ_-1,R2,[(70,10)] if s<0 else (),win=[(46,6)],lintel=11); wall('x',BZ_,*X(73,HX+2),R2)
    wall('z',s*34,KZ+1,40.5,40,[(-14,11)],tone='RockLight',lintel=11)
    wall('z',s*75.1,40,BZ_-1,R2-.6,[(86,10)] if s<0 else (),base=TER,th=2.6,tone='RockLight',lintel=11)
    wall('x',41.2,*X(36,74),R2-.6,[(s*55,11)],base=TER,th=2.4,tone='RockLight',lintel=11)
wall('x',KZ,-32,32,40,[(0,16)],lintel=14)                                   # pintu aula
wall('x',BZ_,-75,75,TER+.0,name='FortBase'); wall('x',BZ_,-75,75,R2-.8,base=TER,th=3.4,lintel=11,win=[(x,17) for x in (-54,-27,0,27,54)])   # galeri berjendela ke laut selatan
wall('x',41.2,-34,34,R2-.6,[(-25,14),(25,14)],base=TER,th=2.4,tone='RockLight',lintel=11)
# --- lantai atas: sayap L2, lalu teras L3 dengan dua lubang tangga
def deck(x1,x2,z1,z2,top,th,tone='Hull',label=None): I.add('UpperDeck',(x2-x1,th,z2-z1),((x1+x2)/2,top-th,(z1+z2)/2),None,0,tone,label)
for s in (-1,1):
    a,b=sorted((s*35.9,s*(HX-1.8))); deck(a,b,KZ+1.8,22.2,TER,1.5,'Hull','Upper Wing'); a,b=sorted((s*35.9,s*75.4)); deck(a,b,22.2,40.2,TER,1.5)
    a,b=sorted((s*36.2,s*(HX-1.8))); 
RAIL=lambda axis,at,a,b: wall(axis,at,a,b,TOP+4.6,base=TOP,th=1.8,tone='RockDark')
deck(-58.6,58.6,40.2,BZ_+1.6,TOP,2,'Path','Admiral Terrace')
for s in (-1,1):
    a,b=sorted((s*58.6,s*76.6)); deck(a,b,79,BZ_+1.6,TOP,2,'Path'); a,b=sorted((s*73.4,s*76.6)); deck(a,b,40.2,79,TOP,2,'RockDark'); a,b=sorted((s*58.6,s*73.4)); deck(a,b,40.2,44.6,TOP,2,'RockDark')
    RAIL('z',s*57.7,44.5,78.4); RAIL('z',s*75.6,41.4,BZ_+.6); RAIL('x',41,*sorted((s*30,s*75)))
RAIL('x',BZ_+.6,-75,75); RAIL('x',41.1,-30,30)
for x in (-34,0,34):
    for z in (60,86): I.stand('Post',x,z,3.4,3.4,TOP-TER-1.5)
# --- daun pintu: gerbang utama & pintu belakang (kodenya belum ada, jadi tembus)
I.add('GateHold',(18,13,2),(0,FL-.5,FZ),None,0,'Hull','Main Gate'); I.add('GateHold',(2,11.8,10),(-HX,FL-.5,70),None,0,'Hull','Postern')
for x in (-13,13): I.add('FortWall',(8,25,9),(x,FL-.5,FZ),None,0,'RockDark')
for i in range(-6,7):                                                      # gigi tembok depan & belakang
    if abs(i)>1: I.add('FortWall',(6,2.6,5.4),(i*15,18.6,FZ),None,0,'RockDark')
    if abs(i)<5: I.add('FortWall',(6,2.4,2.4),(i*15.5,TOP+4.2,BZ_+.6),None,0,'RockDark')
# --- atap: aula berpelana tinggi di atas tiang (celah cahaya), sayap beratap papan dengan celah
for z in (-36,-10,14,36):
    for x in (-34,34): I.add('Post',(2.4,6.5,2.4),(x,39.5,z),None,0,'Trunk')
I.roof(0,1,90,86,76,45.8,16,'CanvasDark')
def lid(x1,x2,z1,z2,y,gap):
    m=(z1+z2)/2
    for a,b in ((z1,m-gap/2),(m+gap/2,z2)): I.add('FortRoof',(x2-x1,2,b-a),((x1+x2)/2,y,(a+b)/2),None,0,'HullDark')
for s in (-1,1):
    lid(*sorted((s*36.2,s*(HX+3))),KZ-3,22,R2+1,9); lid(*sorted((s*77.4,s*(HX+3))),22.2,BZ_+3,R2+1.4,12); a,b=sorted((s*36.2,s*77.2)); I.add('FortRoof',(b-a,2,17.8),((a+b)/2,R2+1.1,31.1),None,0,'HullDark')
# --- empat menara meriam: tubuh batu pejal, dek papan, dua meriam menghadap laut. Hanya bisa dihancurkan meriam kapal
TOWERS=[]
for i,(x,z) in enumerate(((-110,-88),(110,-88),(110,100),(-110,100))):
    n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=round(math.degrees(math.atan2(-ux,-uz)))
    I.add('Watchtower',(32,11+i*.2,32),(x,-4,z),None,0,'RockDark'); I.add('Watchtower',(27,68,27),(x,-4,z),None,0,'Rock','Cannon Tower '+'ABCD'[i]); I.add('Watchtower',(29.4,2.2,29.4),(x,33+i*.15,z),None,0,'RockDark'); I.add('Watchtower',(34,2.6,34),(x,64,z),None,0,'HullDark')
    px,pz=uz,-ux
    for e in (-7,7): I.add('Cannon',(4,4.2,13),(x+px*e+ux*7,66.6,z+pz*e+uz*7),None,yaw,'Metal')
    for e in (-1,1):
        for g in (-1,1): I.add('Watchtower',(6,5.5,6),(x+e*13.9,66.6,z+g*13.9),None,0,'RockDark')
    TOWERS.append((x,z))
# --- dermaga: pelataran batu di depan gerbang, dermaga kayu panjang berkepala T
I.pad(0,-115,112,30,.95,0,'RockLight','Quay'); I.shore(0,-133,150,20,-.9,3); I.shore(4,-140,132,18,-1.8,-2); I.add('Dock',(20,3,84),(0,-2.2,-170),None,0,'Hull','Redtide Dock'); I.add('Dock',(78,3.1,18),(0,-2.2,-218),None,0,'Hull')
for z in (-134,-158,-182,-206):
    for x in (-11,11): I.add('Post',(2,16,2),(x,-11,z),None,0,'Trunk')
for x in (-39,-20,20,39): I.add('Post',(2,16.4,2),(x,-11,-228),None,0,'Trunk')
for x,z,y in ((-46,-118,8),(44,-112,-12),(-34,-108,30)): I.stand('Crates',x,z,7,6,8.6,y)
I.stand('Post',54,-122,3,3,26); I.add('Flag',(26,2,2),(45,24,-122),None,0,'Trunk')                                      # derek muat
# --- halaman depan
for x,z,w,d,y in ((-84,-56,18,14,0),(84,-56,18,14,0)): I.shed(x,z,y,w,d,9,4)
for x,z,y in ((-50,-80,10),(-42,-79,40),(52,-80,-15),(-87,-73,0),(87,-73,20)): I.stand('Crates',x,z,6,6,8.6,y)
I.stand('LogPile',30,-79,16,7,8.4,4)
# --- aula: meja panjang, dua baris tiang; barak, gudang mesiu, penjara, dapur
for x in (-15,15):
    for z in (-28,-2): I.stand('Post',x,z,3.4,3.4,26)
for x in (-96,-82,-68,-54): I.stand('Bunks',x,14,7,12,7,0,'Hull')
I.stand('Bunks',-104,-28,8,12,7,0,'Hull')
for x,z,y in ((58,12,0),(68,13,12),(100,6,-8),(48,-28,20),(100,-28,0)): I.stand('Crates',x,z,7,7,8.6,y)
CX,CZ=-101,37
for dx,dz,w,d in ((-7,0,1,13),(7,0,1,13),(0,7,13,1)): I.add('Cage',(w,10+abs(dx)*.03+(.7 if dx>0 else 0),d),(CX+dx,FL-.5,CZ+dz),None,0,'Metal','Prison' if dz else None)
for x,z,y in ((84,94,0),(83,34,15)): I.stand('Crates',x,z,7,7,8.6,y)
# --- teras L3: Beacon di timur, tiang bendera tinggi = landmark
BX,BZ=38,80; hi=lambda x,z,y=TOP: dict(Position=(x,y,z))
I.add('Pad',(18,.9,18),(BX,TOP,BZ),None,0,'RockLight'); I.blocks[-1]['Name']='UpperDeck'
I.add('Post',(3.6,58,3.6),(-51,TOP-.5,96),None,0,'Trunk'); I.add('Flag',(26,17,.6),(-36,TOP+38,96),None,0,'Canvas','Redtide Banner'); I.add('Flag',(34,1.6,1.6),(-42,TOP+55.4,96),None,0,'Trunk')
for x,z in ((50,48),(-50,48),(52,97)): I.add('Crates',(6,9,6),(x,TOP-.5,z),None,x%30,'Hull')
for x,z,y in ((-14,95,0),(14,95,10),(56,34,0)): I.stand('Crates',x,z,7,7,8.6,y)
I.stand('Bunks',0,73,24,8,4.4,0,'Hull')                                     # meja peta di galeri
for s in (-1,1):
    for x,z in ((100,-30),(44,12),(102,14)): I.add('Crates',(7,9.1,7),(s*x,TER-.5,z),None,s*x%20,'Hull')
# --- lentera menyala di tiap ruangan (IslandLayout memberi PointLight), menempel dinding / tiang setinggi 8 di atas lantai
LAMP=[(s*32.2,FL,z) for s in (-1,1) for z in (-24,0)]+[(s*35.9,FL,z) for s in (-1,1) for z in (-28,8)]+[(s*110.2,FL,-8) for s in (-1,1)]+[(s*72,FL,21.8) for s in (-1,1)]+[(s*110,FL,56) for s in (-1,1)]+[(s*73.2,FL,z) for s in (-1,1) for z in (32,)]+[(x,TER,z-2.1) for x in (-34,0,34) for z in (60,86)]+[(s*73.4,TER,96) for s in (-1,1)]+[(s*35.9,TER,z) for s in (-1,1) for z in (-24,10)]+[(s*110.2,TER,-8) for s in (-1,1)]
for x,y,z in LAMP: I.add('Lantern',(1,1.6,1),(x,y+8,z),None,0,'Lamp')
# --- karang & tanah asli di tepi
for a,f,w,d,h in ((62,.93,14,12,16),(82,.90,17,14,21),(101,.92,13,12,14),(166,.93,15,13,17),(184,.91,17,14,22),(203,.93,13,12,15),(263,.90,15,13,18),(290,.93,14,12,20)): x,z=pt(a,f); I.rock(x,z,w,d,h,a%50-25,('Rock','RockLight','RockDark')[a%3],'Peak')
out=lambda x,z,m=6: abs(x)>HX+m or z<FZ-m-3 or z>BZ_+m
I.meadow(lambda x,z: out(x,z,26) and z>-90,.42)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q))
PL={'Beacon':one(-6,50),'Arrival':one(0,-118),'Gate':one(0,-101),'Postern':one(-128,61)}      # Beacon sementara di galeri; letak aslinya di L3 dipasang sesudah pemeriksaan
I.groups['Places']=PL
HALL=[(-7,-18),(7,-18),(-6,6),(6,6)]
LOW=fit([(-14,-62),(14,-62),(-42,-62),(42,-62),(-66,-72),(66,-72)])+I.at(*HALL)+fit([(-60,-10),(-88,-14),(70,-8),(-98,62)])+fit([(-20,56),(20,56),(-22,86),(22,72)])   # E06-11 halaman, 12-15 aula, 16-19 sayap bawah & penjara, 20-23 galeri
HIGH=[(-12,TOP,72),(-30,TOP,60),(8,TOP,58),(-30,TOP,86),(10,TOP,90)]                                  # E01 laksamana, 02-05 pengawal di teras
WING=[(-70,TER,-8),(62,TER,-14),(92,TER,6)]                                                            # E24-26 sayap atas
I.points('Enemy','L',LOW); I.points('Guard','G',[I.at((CX,CZ))[0]])
TL=fit([(-46,-20),(82,14),(86,86),(0,30),(-88,-46),(90,-46)]); TH=[(-100,TER,4),(56,TER,-30),(-52,TOP,56)]
CL=fit([(-64,-48),(60,-47),(-20,-80),(72,-82),(-104,2),(-46,8),(46,2),(86,-30),(104,-12),(-20,2),(20,-30),(-104,79),(100,34),(82,62),(102,64),(-24,-114),(26,-120),(0,-150),(-44,86),(44,60)])
CH=[(-52,TER,-28),(-88,TER,14),(84,TER,-28),(54,TER,12),(24,TOP,48),(20,TOP,96),(-24,TOP,96)]
I.points('Tool','T',TL); I.points('Container','C',CL)
I.points('Mark','M',fit([pt(a,.93) for a in (72,92,174,193,252,278)]))
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]; RAMPS=[MAIN,BACK]+STAIR+UP
clear=lambda x,z,c: out(x,z,7) and not (z<-90 and abs(x)<66) and not any(math.dist((x,z),t)<24+c*.4 for t in TOWERS) and math.dist((x,z),(-128,61))>12+c*.4
I.forest(dict(MistGiant=(4.2,27,8),MistStilt=(3.4,12,6),MistSnag=(3,24,4)),(('MistGiant',5,(1.0,1.5)),('MistSnag',6,(.8,1.3)),('MistStilt',4,(.8,1.1))),SPOT,RAMPS,('Post','Peak','Crates','Watchtower','FortWall'),clear,(.5,.98))
I.tidy()
def under():
    I.memo=None; MIX=(('MistFern','MistMoss'),('MistMoss','MistFern','MistMushroom'))
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],7,2,MIX[i%2])
    for i in range(60): x,z=pt(R.uniform(0,360),R.uniform(.72,.97)); I.cluster(x,z,8,2,MIX[i%2])
def report():
    bad=[]; x,z=HIGH[0][0],HIGH[0][2]; solid=[b for b in I.blocks if b['Position'][1]+b['Size'][1]>TOP+1.2 and b['Position'][1]<TOP+6]
    r=next((r-1 for r in range(3,60) if any(I.inside(x+math.cos(q/24*math.pi)*r,z+math.sin(q/24*math.pi)*r,b) for q in range(48) for b in solid)),60); print('teras kosong sampai jari-jari',r)
    if r<24: bad.append(f'teras: arena hanya jari-jari {r}')
    decks=[b for b in I.blocks if b['Name']=='UpperDeck']; x,z=-12,50
    for n,(px,py,pz) in [('musuh atas',p) for p in HIGH+WING]+[('tool atas',p) for p in TH]+[('wadah atas',p) for p in CH]:
        if not any(I.inside(px,pz,b,-1) and abs(b['Position'][1]+b['Size'][1]-py)<.05 for b in decks): bad.append(f'{n} ({px},{pz}): tidak di atas lantai')
        if any(I.inside(px,pz,b,2.2) and b['Position'][1]<py+4 and b['Position'][1]+b['Size'][1]>py+.5 for b in I.blocks): bad.append(f'{n} ({px},{pz}): mepet balok')
    walk=I.walk_from(x,z); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('ke galeri (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in PL.items()))
    Big.skip=tuple(s for s in Big.skip if s!='GateHold'); I.bins=None; I.raster()
    for b in I.blocks:                                                      # puncak NoStand (tembok, ambang celah panah, peti) ditutup penghalang di game: tidak bisa dilewati
        if b['Name'] in Big.nostand and b['Name'] not in Big.skip and b['Size'][1]>=5:
            q=int(math.hypot(b['Size'][0],b['Size'][2])/4)+1; cx,cz=round(b['Position'][0]/2),round(b['Position'][2]/2)
            for i in range(cx-q,cx+q+1):
                for j in range(cz-q,cz+q+1):
                    if (i*2,j*2) in I.memo and I.inside(i*2,j*2,b): I.memo[(i*2,j*2)]=-99
    shut=I.walk_from(0,-118,2,7.4); Big.skip+=('GateHold',); I.bins=None; I.raster()
    if (0,-30) in shut or (round(x/2),round(z/2)) in shut: bad.append('benteng bisa dimasuki saat pintu tertutup')
    area=sum(1 for i in range(-92,93) for j in range(-80,81) if I.height(i*2,j*2)>-3.5); fort=(2*HX+6)*(BZ_-FZ+6)/4; print('benteng menutupi',round(100*fort/area),'% daratan'); return bad
if __name__=='__main__':
    I.far=30; I.see=0; under(); I.raster()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi','sisi belakang')) and not b.startswith('arah 0: tepi')]   # tembok di semua sisi memang bentuk bentengnya; Beacon di dalam teras, yang terlihat dari laut = menara & panji
    bad+=report(); print('TEMUAN',len(bad)); print('\n'.join(bad[:40]))
    Bq={}
    for i,a in enumerate((318,0,42)): x,z=I.pol(a,1.0); n=math.hypot(x,z); q=230 if a else 330; Bq[f'F{i+1:02d}']=dict(Position=(round(x+x/n*q,1),-4,round(z+z/n*q,1)),Yaw=round((90-a)%360))   # armada sekutu berkumpul di depan dermaga
    I.groups['Berth']=Bq; I.groups['Places']['Beacon']=hi(BX,BZ,TOP+.9)
    I.points('Enemy','E',HIGH+[v['Position'] for v in I.groups['Enemy'].values()]+WING); I.points('Tool','T',[v['Position'] for v in I.groups['Tool'].values()]+TH); I.points('Container','C',[v['Position'] for v in I.groups['Container'].values()]+CH)
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('RedtideHold')
