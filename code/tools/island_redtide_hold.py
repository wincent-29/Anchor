# Denah awal Redtide Hold (DS3_RedtideHold, pulau 3 cerita Distress Signal). Dari code/: python tools/island_redtide_hold.py --write
# Tanpa --write hanya memeriksa. JANGAN menulis ulang setelah user menggeser pulau di Workspace.Design: editannya hilang.
# Bentuk (vault Content_Lists/Distress_Signal): markas Raiders bertingkat. Tiga menara meriam di tanjung (barat laut, timur, barat daya)
# menembaki laut = sasaran armada. Tiga gerbang pagar kayu di sela-selanya menuju halaman (Y 5), lalu puncak lapang (Y 11) tempat
# laksamana dan Beacon. Tanpa kemewahan: papan bekas kapal, kain putih kotor.
import math, sys; sys.path.insert(0,'tools')
from island_big import Big, turn, on, seg
W,Z=370,318; YARD,TOP,BAT=5,11,3.6
Big.skip=('ShedRoof','GateFrame','GateHold','Flag','TowerDeck')
Big.nostand=('Palisade','WallTower','HouseWall','Peak','Boulder','TreeTrunk','Post','Crates','LogPile','Watchtower','Cannon','Cage','Hull')
I=Big(W,Z,((.03,3,2.4),(.03,5,.6)),53); R=I.r; T=I.terrace
I.beach(.6); I.shore(0,0,250,200,0); I.groups['Places']={'Arrival':dict(Position=(I.pol(0,.86)[0],0,I.pol(0,.86)[1]))}
BATAZ=(318,82,205); GATEAZ=(18,142,262)           # arah menara meriam; arah gerbang
YE=T(0,2,164,132,YARD,3,'Raider Yard'); PK=T(-2,4,86,74,TOP,-5,'Admiral Deck')
B=[]
for a,n,y in zip(BATAZ,('Northwest Battery','East Battery','Southwest Battery'),(-38,4,32)):
    x,z=I.pol(a,(.70,.70,.76)[len(B)]); B.append(T(x,z,56,44,BAT+.15*len(B),y,n))
pt=lambda a,f: I.pol(a,f)
I.inward(YE,'-z',pt(GATEAZ[0],.5),18,0); I.inward(YE,'+z',pt(GATEAZ[1],.55),18,0); I.inward(YE,'-x',pt(GATEAZ[2],.6),18,0); GR=[b for b in I.blocks if b['Name']=='Ramp']
for s,o in (('-z',-14),('+z',12),('+x',-6)): I.ramp(PK,s,o,15,YARD)
for b,(s1,s2) in zip(B,(('+x','-x'),('+z','-z'),('+x','-x'))): I.ramp(b,s1,0,14,0); I.ramp(b,s2,0,14,0)
I.patch(); RAMPS=[b for b in I.blocks if b['Name']=='Ramp']; STUCK=[f for b in RAMPS if b not in GR for f in [I.flank(b,ledge=False)] if f]
# --- pagar kayu di bibir halaman, celah di tiga gerbang; daun gerbang tembus (kodenya belum ada)
hx,hz=YE['Size'][0]/2,YE['Size'][2]/2
def local(b,x,z): dx,dz=x-b['Position'][0],z-b['Position'][2]; a=math.radians(b.get('Yaw',0)); return dx*math.cos(a)-dz*math.sin(a),dx*math.sin(a)+dz*math.cos(a)
CUT={}
for i,g in enumerate(GR): lx,lz=local(YE,g['Position'][0],g['Position'][2]); CUT[('-z','+z','-x')[i]]=lx if i<2 else lz
def fence(side):
    L=hx if side[1]=='z' else hz; c=CUT.get(side); parts=[(-L+.6,L-.6)] if c is None else [(-L+.6,c-10),(c+10,L-.6)]; s=-1 if side[0]=='-' else 1
    for a,b in parts:
        n=max(1,round((b-a)/28))
        for i in range(n):
            u=a+(b-a)*(i+.5)/n; l=(b-a)/n; lx,lz,w,d=(u,s*(hz-1.1),l,2.4) if side[1]=='z' else (s*(hx-1.1),u,2.4,l); x,z=on(YE,lx,lz); I.add('Palisade',(w,11+.5+(0,.8,-.4)[i%3]+('-z','+z','-x','+x').index(side)*.17,d),(x,YARD-.5,z),None,3,'Trunk' if i%2 else 'HullDark')
    if c is not None:
        k=('-z','+z','-x').index(side); yaw=3+(0 if side[1]=='z' else 90); f=lambda u,v:on(YE,*((u,s*(hz-1.1)+v) if side[1]=='z' else (s*(hx-1.1)+v,u)))
        for e in (-1,1): x,z=f(c+e*12.2,0); I.add('WallTower',(6,17,6),(x,YARD-.5,z),None,3,'HullDark')
        x,z=f(c,0); I.add('GateHold',(18.4,11,2),(x,YARD-.5,z),None,yaw,'Hull','Sea Gate '+'ABC'[k]); I.add('GateFrame',(28,2.6,5),(x,YARD+12.6,z),None,yaw,'Trunk')
for s in ('-z','+z','-x','+x'): fence(s)
# --- menara meriam: tubuh batu, lantai papan, dua meriam menghadap laut; inilah yang harus dihancurkan
TOWERS=[]
for b,a in zip(B,BATAZ):
    x,z=b['Position'][0],b['Position'][2]; h=b['Position'][1]+b['Size'][1]; n=math.hypot(x,z); ux,uz=x/n,z/n; yaw=math.degrees(math.atan2(-ux,-uz)); x+=ux*(3 if a!=205 else -9); z+=uz*(3 if a!=205 else -9)
    I.add('Watchtower',(21,8,21),(x,h-.5,z),None,yaw,'RockDark'); I.add('Watchtower',(17,20,17),(x,h+.5,z),None,yaw,'Rock',('Battery '+'ABC'[len(TOWERS)])); I.add('Watchtower',(23,2,23),(x,h+20,z),None,yaw,'HullDark')
    for e in (-6,6): X,Y=turn(x,z,yaw,e,-5); I.add('Cannon',(3.4,3.6,10),(X,h+22,Y),None,yaw,'Metal')
    for u in (-9.5,9.5): X,Y=turn(x,z,yaw,u,9.5); I.add('Post',(1.6,10,1.6),(X,h+22,Y),None,yaw,'Trunk')
    X,Y=turn(x,z,yaw,0,6); I.add('ShedRoof',(25,4,13),(X,h+32,Y),'Ramp',yaw+180,'Canvas'); TOWERS.append((x,z,h))
    for u in (-19,19)[1 if a==205 else 0:]: X,Y=turn(b['Position'][0],b['Position'][2],yaw,u,8); I.stand('Crates',X,Y,5,5,8.6,yaw+u,'Trunk')
# --- puncak: gubuk laksamana dari lambung kapal terbalik di pinggir selatan, tiang tinggi = landmark, Beacon di timur laut
x,z=on(PK,-26,-22); I.add('Hull',(26,13,16),(x,TOP-.5,z),None,PK['Yaw'],'Hull',"Admiral's Cabin"); I.roof(x,z,PK['Yaw'],26,18,TOP+12.5,7,'HullDark')
x,z=on(PK,-33,26); I.stand('Post',x,z,3,3,58,PK['Yaw']); I.add('Flag',(24,15,.6),(turn(x,z,PK['Yaw'],13,0)[0],TOP+38,turn(x,z,PK['Yaw'],13,0)[1]),None,PK['Yaw'],'Canvas'); I.add('Flag',(30,1.4,1.4),(x,TOP+54,z),None,PK['Yaw'],'Trunk')
BX,BZ=on(PK,29,-23); I.pad(BX,BZ,17,17,TOP+.9,PK['Yaw'],'RockLight')
# --- halaman: barak, gudang, kurungan tawanan (guard), tumpukan peti
for lx,lz,yaw,w,d,l in ((-66,40,90,28,15,'Barracks'),(66,42,90,26,15,'Powder Store'),(66,-44,90,24,15,None)): x,z=on(YE,lx,lz); I.house(x,z,3+yaw,w,d,9.5,5,'Hull',l)
cx,cz=on(YE,-64,-48)
for lx,lz,w,d in ((-6,0,1,13),(0,-6,11,1),(0,6,11,1)): X,Y=turn(cx,cz,3,lx,lz); I.add('Cage',(w,9.5+(0 if lx else .3)+(.6 if lz>0 else 0),d),(X,YARD-.5,Y),None,3,'Metal','Prison' if lx else None)
for lx,lz in ((36,56),(-30,58),(70,4)): x,z=on(YE,lx,lz); I.stand('Crates',x,z,6,6,8.6,lx)
# --- pantai: galangan kecil & kemah
for a,f,y in ((352,.74,20),(236,.84,40)): x,z=pt(a,f); I.shed(x,z,y,18,14,9,5)
for a,f in ((44,.72),(116,.78),(284,.80)): x,z=pt(a,f); I.stand('LogPile',x,z,7,17,8.4,a)
# --- batu di sela
for a,f,w,d,h in ((46,.62,11,10,18),(112,.62,11,10,17),(176,.62,9,9,16),(236,.64,10,9,18),(288,.66,11,10,19),(344,.60,9,9,15)): x,z=pt(a,f); I.rock(x,z,w,d,h,a%50-25,('Rock','RockLight','RockDark')[a%3],'Peak')
I.meadow(lambda x,z: True,.6)
I.trail([pt(a,.82) for a in range(0,361,18)],9)
for a in GATEAZ: I.trail([pt(a,.9),pt(a,.72)],11)
# --- titik isi
one=lambda x,z: dict(Position=I.at((x,z))[0]); fit=lambda q,r=3: I.at(*(I.snap(x,z,r) for x,z in q)); foot=lambda r: on(r,0,-r['Size'][2]/2-6)
PL={'Beacon':one(BX,BZ),'Arrival':one(*pt(4,.84))}
for i in range(3): PL['Gate'+'ABC'[i]]=one(*foot(GR[i])); b=B[i]; x,z=b['Position'][0],b['Position'][2]; n=math.hypot(x,z); PL['Battery'+'ABC'[i]]=dict(Position=fit([(x-x/n*16,z-z/n*16)])[0])   # tempat menonaktifkan menara dari darat
I.groups['Places']=PL
E=[on(PK,4,4),on(PK,-12,-6),on(PK,16,10),on(PK,-6,20),on(PK,22,24)]                                     # E01 laksamana, 02-05 pengawal
for b in B: x,z=b['Position'][0],b['Position'][2]; n=math.hypot(x,z); ux,uz=-x/n,-z/n; E+=[(x+ux*q-uz*e,z+uz*q+ux*e) for q,e in ((14,-14),(14,14),(24,-6),(24,8))]   # E06-17 tiga baterai
E+=[on(YE,*p) for p in ((-20,-54),(18,-54),(0,-48),(60,10),(-62,8),(-60,16),(14,54),(-8,56),(4,50))]            # E18-26 halaman
I.points('Enemy','E',fit(E)); I.points('Guard','G',[I.at((cx,cz))[0]])
I.points('Tool','T',fit([on(YE,-50,58),on(YE,52,-58),on(PK,-36,8),on(B[0],-20,-16),on(B[1],-20,16),on(B[2],20,16),pt(112,.72),pt(350,.66),pt(236,.76)]))
I.points('Container','C',fit([on(YE,*p) for p in ((-50,24),(50,30),(48,-34),(-46,-56),(40,-58),(24,58),(-74,-20),(74,20))]+[on(PK,10,-30),on(PK,36,8),on(PK,-20,30)]+[on(b,q,v) for b,v in zip(B,(-14,-14,14)) for q in (-20,20)]+[pt(a,.8) for a in (30,58,128,172,246,340)]))
I.points('Mark','M',fit([pt(a,.84) for a in (52,110,184,232,288,336)]))
# --- pohon Ngarai Hijau di pantai & di sela baterai; jalur tembak menara dan gerbang tetap terbuka
SPOT=[(v['Position'][0],v['Position'][2]) for g in I.groups.values() for v in g.values()]
LANES=[((x,z),(x*2.4,z*2.4),20) for x,z,_ in TOWERS]+[(pt(a,1.3),pt(a,.3),15) for a in GATEAZ]
clear=lambda x,z,c: I.height(x,z)<4 and not any(seg((x,z),a,b)<w+c*.4 for a,b,w in LANES)
I.forest(dict(GorgeCanopy=(2.7,12,9),GorgeSpire=(1.8,16,5.5)),(('GorgeCanopy',5,(1.5,2.1)),('GorgeSpire',6,(1.3,2.0)),('GorgeCanopy',5,(.9,1.3)),('GorgeSpire',8,(.8,1.2))),SPOT,RAMPS,('HouseWall','Post','Peak','Crates','LogPile','Watchtower','Palisade','WallTower','ShedRoof'),clear,(.3,.85))
I.tidy()
def under():
    I.memo=None; MIX=(('GorgeBush','GorgeTaro','GorgeTreeFern'),('GorgeTaro','GorgeBush'))
    for i,t in enumerate(I.trees): I.cluster(t[1],t[2],7,2,MIX[i%2])
    for _ in range(40): x,z=I.pol(R.uniform(0,360),math.sqrt(R.uniform(.25,.74))); I.cluster(x,z,8,2,MIX[_%2])
    I.shrub(('GorgeBush','GorgeTaro')); HARD=[b for b in I.blocks if b['Name'] in ('Crates','HouseWall','LogPile','Palisade','WallTower','Watchtower')]
    I.decor[:]=[d for d in I.decor if d['Name'] in ('GorgeCanopy','GorgeSpire') or not any(I.inside(d['Position'][0],d['Position'][2],b,1) for b in HARD)]
def report():
    bad=[]
    x,z=on(PK,3,6); y=I.height(x,z); r=next((r-1 for r in range(3,60) if any(abs(I.height(x+math.cos(q/24*math.pi)*r,z+math.sin(q/24*math.pi)*r)-y)>.7 for q in range(48))),60); print('puncak kosong sampai jari-jari',r)
    if r<22: bad.append(f'puncak: arena hanya jari-jari {r}')
    walk=I.walk_from(x,z); c=lambda p:walk.get((round(p[0]/2),round(p[2]/2)),1e9)/16
    for g,v in I.groups.items():
        far=[k for k,q in v.items() if c(q['Position'])>200]
        if far: bad.append(f'tidak tersambung jalan: {g} {far}')
    print('ke puncak (detik jalan):',' '.join(f'{k}={c(v["Position"]):.0f}' for k,v in PL.items())); return bad
if __name__=='__main__':
    I.far=20; I.see=5; under(); I.raster()   # Beacon di puncak tertutup pagar dari sebagian arah; yang terlihat dari semua arah = tiga menara & tiang layar
    bad=[b for b in I.check() if not b.endswith((', 4 stud persegi',', 8 stud persegi'))]+report(); print('TEMUAN',len(bad)); print('\n'.join(bad[:40])); print('samping tanjakan tidak muat',len(STUCK))
    Bq={}
    for i,a in enumerate(GATEAZ): x,z=I.pol(a,1.0); n=math.hypot(x,z); Bq[f'F{i+1:02d}']=dict(Position=(round(x+x/n*230,1),-4,round(z+z/n*230,1)),Yaw=round((90-a)%360))   # tempat armada sekutu berkumpul, di luar jangkauan menara
    I.groups['Berth']=Bq
    if '--write' in sys.argv and (not bad or '--force' in sys.argv): I.write('RedtideHold')
