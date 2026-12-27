# Denah awal Redtide Hold (DS3_RedtideHold, pulau 3 cerita Distress Signal). Dari code/: python tools/island_redtide_hold.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (user 2026-12-27, vault Content_Lists/Distress_Signal 2.4): SATU benteng besar yang hampir menutupi pulaunya; tanah asli cuma karang di
# tepi. Ruang terbuka hanya halaman depan & teras. Alur: dermaga (utara) -> halaman -> aula besar -> tangga kembar -> teras laksamana & Beacon.
# Empat menara meriam di sudut. Jalan kedua: pintu belakang di barat -> penjara -> tangga sempit ke teras.
# Tidak ada lantai yang bertumpuk: teras berdiri di atas massa pejal, bukan di atas ruangan, supaya bisa diperiksa sebagai satu peta tinggi.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, seg
W,Z=370,318; FL,TER=4,18                          # lantai benteng; teras
HX,FZ,KZ,BZ_=112,-90,-40,102                      # tembok samping; tembok depan; muka bangunan; tembok belakang
Big.skip=('ShedRoof','FortRoof','GateFrame','GateHold','Flag')
Big.nostand=('FortWall','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower','Cannon','Cage','Bunks')
I=Big(W,Z,((.02,3,2.4),(.02,5,.6)),53); R=I.r; T=I.terrace; pt=I.pol
I.beach(.6); I.groups['Places']={'Arrival':dict(Position=(0,0,-116))}
for x in (-1,1):
    for z,y in ((-92,1),(100,-1)):                                         # tepi pasir melingkari menara sudut: pelat kecil bersilang, bukan satu kotak besar
        for dx,dz,w,d,top,q in ((0,0,46,50,0,20),(8,-9*y*-1,34,38,0,-16),(-14,-12*y,36,30,0,38),(11,3,40,44,-1,31),(-4,-10*y,48,34,-1,6),(13,-4*y,34,46,-2,12)): I.shore(x*(118+dx),z+dz,w,d,top,x*q*y)
F=T(0,(FZ+BZ_)/2,2*HX+6,BZ_-FZ+6,FL,0,'Redtide Hold'); F['Tone']='RockDark'
KEEP=T(0,(KZ+79+BZ_)/2,148,BZ_-KZ-79,TER,0,'Admiral Terrace'); KEEP['Tone']='Path'
LAND=T(-80.5,80,15,18,TER-.12,0); LAND['Tone']='RockDark'
MAIN=I.ramp(F,'-z',0,24,0); BACK=I.ramp(F,'-x',58,14,0)
STAIR=[I.add('Ramp',(14,TER-FL,30),(x,FL,25),'Ramp',0,'RockDark') for x in (-25,25)]+[I.add('Ramp',(14,TER-.12-FL,30),(-81,FL,58),'Ramp',0,'RockDark')]
# --- tembok: ruas lurus dengan bukaan pintu; ambang di atas pintu
TICK=[0]
def wall(axis,at,a,b,top,doors=(),base=FL,th=4,tone='Rock',lintel=12):
    TICK[0]+=1; top+=(TICK[0]%7)*.13; cuts=sorted(doors); edges=[a]+[e for c,w in cuts for e in (c-w/2,c+w/2)]+[b]
    put=lambda n,p,q,y0,y1,t: I.add(n,((q-p) if axis=='x' else t,round(y1-y0,2),t if axis=='x' else (q-p)),((p+q)/2 if axis=='x' else at,y0,at if axis=='x' else (p+q)/2),None,0,tone if n=='FortWall' else 'HullDark')
    for p,q in zip(edges[::2],edges[1::2]):
        if q-p>.5: put('FortWall',p,q,base-.5,top,th)
    for c,w in cuts:
        if top>base+lintel+1: put('GateFrame',c-w/2,c+w/2,base+lintel,top-.2,th-.6)
wall('x',FZ,-HX,HX,19,[(0,18)],th=5,lintel=13)                              # tembok halaman
for s in (-1,1): wall('z',s*HX,FZ+2,KZ-1,18)
wall('x',KZ,-HX-2,-32,24,[(-72,10)]); wall('x',KZ,32,HX+2,24,[(72,10)]); wall('x',KZ,-32,32,31,[(0,16)],lintel=14)   # muka bangunan: pintu aula & dua pintu samping
wall('z',-HX,KZ+1,23,24); wall('z',HX,KZ+1,23,24)
wall('z',-HX,22,BZ_-1,32,[(70,10)]); wall('z',HX,22,BZ_-1,32); wall('x',BZ_,-HX-2,-74,32); wall('x',BZ_,74,HX+2,32); wall('x',BZ_,-75,75,23)
for s in (-1,1):
    wall('z',s*34,KZ+1,40.5,31,[(-14,11)],tone='RockLight'); wall('x',24,*sorted((s*35,s*(HX-1))),32,[(s*92,10)],tone='RockLight')
    wall('z',s*75.2,40,BZ_-2,32,[(81,11)] if s<0 else (),base=TER,th=2.4,tone='RockLight',lintel=11)
    wall('x',41.2,*sorted((s*36,s*74)),32,base=TER,th=2.4,tone='RockLight')
wall('x',41.2,-34,34,31,[(-25,14),(25,14)],base=TER,th=2.4,tone='RockLight',lintel=11)
# --- daun pintu: gerbang utama & pintu belakang (kodenya belum ada, jadi tembus)
I.add('GateHold',(18,13,2),(0,FL-.5,FZ),None,0,'Hull','Main Gate'); I.add('GateHold',(2,11.8,10),(-HX,FL-.5,70),None,0,'Hull','Postern')
for x in (-13,13): I.add('FortWall',(8,25,9),(x,FL-.5,FZ),None,0,'RockDark')
for i in range(-6,7):                                                      # gigi tembok depan & belakang
    if abs(i)>1: I.add('FortWall',(6,2.6,5.4),(i*15,18.6,FZ),None,0,'RockDark')
    if abs(i)<5: I.add('FortWall',(6,2.6,4.4),(i*15.5,22.6,BZ_),None,0,'RockDark')
# --- atap: aula berpelana tinggi di atas tiang (celah cahaya), sayap beratap papan dengan celah
for z in (-36,-10,14,36):
    for x in (-34,34): I.add('Post',(2.4,6.5,2.4),(x,30.5,z),None,0,'Trunk')
I.roof(0,1,90,86,76,36.8,15,'CanvasDark')
def lid(x1,x2,z1,z2,y,gap):
    m=(z1+z2)/2
    for a,b in ((z1,m-gap/2),(m+gap/2,z2)): I.add('FortRoof',(x2-x1,2,b-a),((x1+x2)/2,y,(a+b)/2),None,0,'HullDark')
for s in (-1,1):
    lid(*sorted((s*36.2,s*(HX+3))),KZ-3,21.8,25,9); lid(*sorted((s*76.6,s*(HX+3))),22.4,BZ_+3,33,12); a,b=sorted((s*36.2,s*76.4)); I.add('FortRoof',(b-a,2,20),((a+b)/2,33.2,32.4),None,0,'HullDark')
# --- empat menara meriam: tubuh batu pejal, dek papan, dua meriam menghadap laut. Hanya bisa dihancurkan meriam kapal
TOWERS=[]
for i,(x,z) in enumerate(((-110,-88),(110,-88),(110,100),(-110,100))):
    n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=round(math.degrees(math.atan2(-ux,-uz)))
    I.add('Watchtower',(32,11+i*.2,32),(x,-4,z),None,0,'RockDark'); I.add('Watchtower',(27,46,27),(x,-4,z),None,0,'Rock','Cannon Tower '+'ABCD'[i]); I.add('Watchtower',(33,2.6,33),(x,42,z),None,0,'HullDark')
    px,pz=uz,-ux
    for e in (-7,7): I.add('Cannon',(4,4.2,13),(x+px*e+ux*7,44.6,z+pz*e+uz*7),None,yaw,'Metal')
    for e in (-1,1):
        for g in (-1,1): I.add('Watchtower',(6,5.5,6),(x+e*13.4,44.6,z+g*13.4),None,0,'RockDark')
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
for x,z,y in ((-50,-80,10),(-42,-79,40),(52,-80,-15),(-97,-72,0),(98,-70,20)): I.stand('Crates',x,z,6,6,8.6,y)
I.stand('LogPile',30,-79,16,7,8.4,4)
# --- aula: meja panjang, dua baris tiang; barak, gudang mesiu, penjara, dapur
for x in (-15,15):
    for z in (-28,-2): I.stand('Post',x,z,3.4,3.4,26)
for x in (-96,-82,-68,-54): I.stand('Bunks',x,14,7,12,7,0,'Hull')
I.stand('Bunks',-104,-28,8,12,7,0,'Hull')
for x,z,y in ((58,12,0),(68,13,12),(100,6,-8),(48,-28,20),(100,-28,0)): I.stand('Crates',x,z,7,7,8.6,y)
CX,CZ=-101,37
for dx,dz,w,d in ((-7,0,1,13),(7,0,1,13),(0,7,13,1)): I.add('Cage',(w,10+abs(dx)*.03+(.7 if dx>0 else 0),d),(CX+dx,FL-.5,CZ+dz),None,0,'Metal','Prison' if dz else None)
for x,z,y in ((84,94,0),(83,34,15),(56,32,0)): I.stand('Crates',x,z,7,7,8.6,y)
# --- teras: Beacon di timur, tiang bendera tinggi = landmark
BX,BZ=46,76; I.pad(BX,BZ,18,18,TER+.9,0,'RockLight')
I.stand('Post',-62,93,3.6,3.6,56); I.add('Flag',(26,17,.6),(-47,TER+34,93),None,0,'Canvas','Redtide Banner'); I.add('Flag',(34,1.6,1.6),(-53,TER+51.4,93),None,0,'Trunk')
for x,z in ((66,48),(-66,48),(66,95)): I.stand('Crates',x,z,6,6,8.6,x%30)
# --- karang & tanah asli di tepi
for a,f,w,d,h in ((62,.93,14,12,16),(82,.90,17,14,21),(101,.92,13,12,14),(166,.93,15,13,17),(184,.91,17,14,22),(203,.93,13,12,15),(263,.90,15,13,18),(290,.93,14,12,20)): x,z=pt(a,f); I.rock(x,z,w,d,h,a%50-25,('Rock','RockLight','RockDark')[a%3],'Peak')
out=lambda x,z,m=6: abs(x)>HX+m or z<FZ-m-3 or z>BZ_+m
I.meadow(lambda x,z: out(x,z,26) and z>-90,.42)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q))
PL={'Beacon':one(BX,BZ),'Arrival':one(0,-118),'Gate':one(0,-101),'Postern':one(-128,58+3)}
I.groups['Places']=PL
E=[(-12,74),(-30,60),(8,58),(-34,88),(10,90)]                                                           # E01 laksamana, 02-05 pengawal di teras
E+=[(-14,-62),(14,-62),(-40,-60),(40,-60),(-66,-70),(66,-70),(-28,-74),(20,-54)]                        # E06-13 halaman
HALL=[(-7,-18),(7,-18),(-6,6),(6,6)]; ROOM=len(E); E+=HALL                                                                      # E14-17 aula
E+=[(-60,-14),(-80,-20),(-92,-6),(60,-12),(82,-8)]                                                      # E18-22 barak & gudang
E+=[(-98,62),(-97,84),(94,52),(94,76)]                                                                  # E23-26 penjara & dapur
EP=fit(E[:ROOM])+I.at(*HALL)+fit(E[ROOM+4:]); I.points('Enemy','E',EP); I.points('Guard','G',[I.at((CX,CZ))[0]])
I.points('Tool','T',fit([(-46,-20),(82,14),(86,86),(-60,33),(0,30),(-52,58),(60,62),(-88,-46),(90,-46)]))
I.points('Container','C',fit([(-64,-48),(60,-47),(-20,-80),(72,-82),(-104,2),(-46,8),(46,2),(86,-30),(104,-12),(-20,2),(20,-30),(-94,96),(-58,30),(100,34),(82,62),(102,64),(-60,72),(28,48),(20,94),(-24,-114),(26,-120),(0,-150)]))
I.points('Mark','M',fit([pt(a,.93) for a in (72,92,174,193,252,278)]))
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]; RAMPS=[MAIN,BACK]+STAIR
clear=lambda x,z,c: out(x,z,7) and not (z<-90 and abs(x)<66) and not any(math.dist((x,z),t)<24+c*.4 for t in TOWERS) and math.dist((x,z),(-128,61))>12+c*.4
I.forest(dict(MistGiant=(4.2,27,8),MistStilt=(3.4,12,6),MistSnag=(3,24,4)),(('MistGiant',5,(1.0,1.5)),('MistSnag',6,(.8,1.3)),('MistStilt',4,(.8,1.1))),SPOT,RAMPS,('Post','Peak','Crates','Watchtower','FortWall'),clear,(.5,.98))
I.tidy()
def under():
    I.memo=None; MIX=(('MistFern','MistMoss'),('MistMoss','MistFern','MistMushroom'))
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],7,2,MIX[i%2])
    for i in range(60): x,z=pt(R.uniform(0,360),R.uniform(.72,.97)); I.cluster(x,z,8,2,MIX[i%2])
def report():
    bad=[]; x,z=E[0]; y=I.height(x,z); r=next((r-1 for r in range(3,60) if any(abs(I.height(x+math.cos(q/24*math.pi)*r,z+math.sin(q/24*math.pi)*r)-y)>1 for q in range(48))),60); print('teras kosong sampai jari-jari',r)
    if r<24: bad.append(f'teras: arena hanya jari-jari {r}')
    walk=I.walk_from(x,z); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('ke laksamana (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in PL.items()))
    Big.skip=tuple(s for s in Big.skip if s!='GateHold'); I.bins=None; I.raster(); shut=I.walk_from(0,-118,2,7.4); Big.skip+=('GateHold',); I.bins=None; I.raster()
    if (0,-30) in shut or (round(x/2),round(z/2)) in shut: bad.append('benteng bisa dimasuki saat pintu tertutup')
    area=sum(1 for i in range(-92,93) for j in range(-80,81) if I.height(i*2,j*2)>-3.5); fort=(2*HX+6)*(BZ_-FZ+6)/4; print('benteng menutupi',round(100*fort/area),'% daratan'); return bad
if __name__=='__main__':
    I.far=30; I.see=3; under(); I.raster()
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi','sisi belakang')) and not b.startswith('arah 0: tepi')]   # tembok di semua sisi memang bentuk bentengnya; Beacon di dalam teras, yang terlihat dari laut = menara & panji
    bad+=report(); print('TEMUAN',len(bad)); print('\n'.join(bad[:40]))
    Bq={}
    for i,a in enumerate((318,0,42)): x,z=I.pol(a,1.0); n=math.hypot(x,z); q=230 if a else 330; Bq[f'F{i+1:02d}']=dict(Position=(round(x+x/n*q,1),-4,round(z+z/n*q,1)),Yaw=round((90-a)%360))   # armada sekutu berkumpul di depan dermaga
    I.groups['Berth']=Bq
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('RedtideHold')
