# Fortress (GM-25) + gerbangnya (GM-26). Tempat & ukuran balok dibaca dari FortressLayoutConfig + FortGatesConfig.
# Koordinat = relatif pusat permukaan tanah Fort (y 0), dermaga di -z. 1 unit = 1 stud.
# Jalankan: blender --background --python fortress.py -- <folder keluar> <folder kerja: *.py + tex2/> <folder Config> [shot [nomor,..]]
# Di game, balok layout tetap menjadi kolisi & inti yang terlihat; mesh membungkusnya setebal SKIN.
import sys; AV=sys.argv[sys.argv.index('--')+1:]; sys.path.insert(0,AV[1])
for part in('common','parts'):exec(open(f'{AV[1]}/{part}.py',encoding='utf8').read())
MATS.update(Rock=mat('FortMossRock',0),Grass=mat('FortSoil',0),FortStone=mat('FortMossStone',0),FortPaving=mat('FortMossPaving',0),Foliage=mat('FortFoliage',0))   # suasana hutan: fortress_jungle_tex.py
nt=MATS['Foliage'].node_tree;b=nt.nodes['Principled BSDF'];nt.links.new(next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.name.startswith('FortFoliage_Color')).outputs['Alpha'],b.inputs['Alpha'])
import luau_config
GATES=luau_config.load(AV[2]+'/FortGatesConfig.luau')['Gates']; BL={}
for b in luau_config.load(AV[2]+'/FortressLayoutConfig.luau')['Blocks']:BL.setdefault(b['Name'],[]).append(b)
for part in('fortress_kit','fortress_houses','fortress_jungle','fortress_yards','fortress_ruin'):exec(open(f'{AV[1]}/{part}.py',encoding='utf8').read())
I3=Matrix.Identity(3)
# ---------- tembok luar ----------
def side_of(p):
    if abs(p.z)>57 and abs(p.z)>=abs(p.x)-6:return 'WallFront' if p.z<0 else 'WallBack'
    return 'WallEast' if p.x>0 else 'WallWest'
for n in('FrontWall','FrontGateTop','BackWall','EastWall','EastGateTop','WestWall','WestGateTop','Bastion','BackBastion'):
    for b in BL[n]:skin(ks(side_of(V(b['Position']))),b,bottom='GateTop' in n,lift=.11 if 'Bastion' in n else 0,cut='' if 'GateTop' not in n else 'x' if n=='FrontGateTop' else 'z')   # lift: lantai yang bertumpuk berjarak >= GAP
for c in('WallFront','WallBack','WallEast','WallWest'):parapet(ks(c),('Lip','Merlon'),lambda p:15<p.y<19 and side_of(p)==c)
b=BL['BackWall'][0];wallx,wallz=b['Size'][0]/2,b['Position'][2]+b['Size'][2]/2
def free(ax,s,a):   # bukan di lubang gerbang atau menara belakang
    for g in GATES:
        p=g['Position'];on=g['Id']!='Inner' and ((ax=='x' and g['Yaw']%180==0 and p[2]*s>0) or (ax=='z' and g['Yaw']%180!=0 and p[0]*s>0))
        if on and abs(a-(p[0] if ax=='x' else p[2]))<g['Size'][0]/2+3.7:return False
    return not(ax=='x' and s>0 and abs(a)<13)
for c,ax,s,at in(('WallFront','x',-1,wallz),('WallBack','x',1,wallz),('WallEast','z',1,wallx),('WallWest','z',-1,wallx)):
    k=ks(c)
    for a in(-41,-28,28,41) if c=='WallFront' else(-40,-24,-8,8,24,40):
        if free(ax,s,a):pilaster(k,ax,s*at,s,a,-.5,14.1)
    course(k,ax,-46,46,s*(at+.25),14.2,.9,.5,6);course(k,ax,-56,56,s*(at-8-.15),15.1,.7,.3,7)
for b in BL['Bastion']:   # sudut menara: pilar batu + lis
    p=V(b['Position']);k=ks(side_of(p));R=rot(45);h=b['Size'][0]/2;o=V((p.x,0,p.z))
    for i,j in((-1,-1),(1,-1),(1,1),(-1,1)):
        q=R@V((i*h,0,j*h))
        if q.x*p.x+q.z*p.z<-1:continue
        stone(k,q+o+V((0,7,0)),R,(1.25,7.6,1.25),.25,base=False);stone(k,q+o+V((0,.5,0)),R,(1.8,1.4,1.8),.25,base=False)
    for n in(V((1,0,0)),V((-1,0,0)),V((0,0,1)),V((0,0,-1))):
        q=R@n
        if q.x*p.x<0 and q.z*p.z<0:continue
        stone(k,q*(h+.2)+o+V((0,14.65,0)),R,(.45,.45,h-.25) if abs(n.x)>.5 else (h+.65,.45,.45),.14)
b=BL['BackBastion'][0];k=ks('WallBack');x=b['Size'][0]/2;z1=b['Position'][2]+b['Size'][2]/2
for s in(-1,1):rb(k,s*x-1.1,s*x+1.1,-.6,14.6,z1-1.1,z1+1.1,.25);rb(k,s*x-1.6,s*x+1.6,-.6,1.8,z1-1.6,z1+1.6,.25);course(k,'z',wallz,z1,s*(x+.2),14.33,.92,.5,1)
course(k,'x',-x,x,z1+.2,14.33,.92,.5,2)
for n,f in(('WallRamp',stairs),('WallLanding',skin)):
    for b in BL[n]:f(ks('WallEast' if b['Position'][0]>0 else 'WallWest'),b)
for g in GATES:   # bingkai gerbang
    i=g['Id'];k=ks({'Front':'WallFront','East':'WallEast','West':'WallWest','Inner':'Terrace'}[i])
    local([k]+([ks('TidyFlag')] if i=='Front' else []),g['Position'],{'East':-90,'West':90}.get(i,0),lambda:portal(k,g['Size'][0],g['Size'][1],2 if i=='Inner' else 4,i=='Front',i!='Inner'))
# ---------- halaman & teras tengah ----------
k=ks('Courtyard');b=BL['Courtyard'][0];hx,hz=b['Size'][0]/2,b['Size'][2]/2;y=b['Position'][1]+b['Size'][1]+TOP
T=BL['MiddleTerrace'][0];tx,tz0,tz1=T['Size'][0]/2,T['Position'][2]-T['Size'][2]/2,T['Position'][2]+T['Size'][2]/2
for x0,x1,z0,z1 in((-hx,hx,-hz,tz0),(-hx,-tx,tz0,hz),(tx,hx,tz0,hz),(-tx,tx,tz1,hz)):
    q=[V((a,y,c)) for a,c in((x0,z0),(x1,z0),(x1,z1),(x0,z1))];k.face('FortPaving',q,[(p.x/SC,p.z/SC) for p in q],V((0,1,0)))
for g in GATES:   # ambang gerbang
    if g['Id']!='Inner':local([k],g['Position'],g['Yaw'],lambda:rb(k,-g['Size'][0]/2,g['Size'][0]/2,-.5,.34,-3.9,3.9,.06))
gs=BL['GrandStair'][0];z0=gs['Position'][2]-gs['Size'][2]/2
for i in range(4):   # jalan batu dari gerbang ke tangga besar
    for j in(-1,0,1):rb(k,j*4.6-2.26,j*4.6+2.26,0,y+.11,-57.8+(z0+57.4)*i/4+.05,-57.8+(z0+57.4)*(i+1)/4-.05,.05,False)
for s in(-1,1):   # petak tanaman di kaki teras
    stone(k,(s*33,.35,tz0-1.6),I3,(6.2,.45,1.4),.12);stone(k,(s*33,.62,tz0-1.5),I3,(5.8,.3,1.0),.1,'Grass',14.)
k=ks('Terrace');skin(k,T);stairs(k,gs,1.0);parapet(k,('Lip','Merlon'),lambda p:11<p.y<14.9)
turret=lambda b:(b['Position'][0]-b['Size'][0]/2,b['Position'][0]+b['Size'][0]/2,b['Position'][2]-b['Size'][2]/2,b['Position'][2]+b['Size'][2]/2)
for b in BL['StairTurret']:
    skin(k,b);c=turret(b);t=b['Position'][1]+b['Size'][1];band(k,*c,t-1.2,.9,.45);band(k,*c,b['Position'][1]-.2,1.3,.35);cap(k,*c,t,5.2)
b=BL['InnerGateTop'][0];skin(k,b,bottom=True,cut='x');c=turret(b)
for z,s in((c[2],-1),(c[3],1)):course(k,'x',c[0],c[1],z+s*.2,b['Position'][1]+b['Size'][1]-.7,.85,.4,1)
band(k,-tx,tx,tz0,tz1,10.9,.9,.35)
for a in(-40,-15.5,15.5,40):pilaster(k,'x',tz0,-1,a,-.2,10.8)
for a in(-40,-20,0,20,40):pilaster(k,'x',tz1,1,a,-.2,10.8)
for s in(-1,1):
    for a in(-4,12,28,44):pilaster(k,'z',s*tx,s,a,-.2,10.8)
# ---------- teras atas & benteng utama ----------
k=ks('Keep');U=BL['UpperTerrace'][0];ux,uz0,uz1=turret(U)[1:];skin(k,U);stairs(k,BL['UpperStair'][0],.9);skin(k,BL['UpperLanding'][0]);parapet(k,('Lip','Merlon'),lambda p:21<p.y<25)
band(k,-ux,ux,uz0,uz1,20.9,.9,.35)
for a in(-24,-9):pilaster(k,'x',uz0,-1,a,12,20.8)
for s in(-1,1):
    for a in(8,24,40):pilaster(k,'z',s*ux,s,a,12,20.8)
k=ks('KeepTop')
for n in('KeepBack','KeepSide','KeepFront','KeepDoorTop','KeepLanding','KeepRoof'):
    for b in BL[n]:skin(k,b,bottom=n in('KeepDoorTop','KeepRoof'))
stairs(k,BL['KeepStair'][0],.7);parapet(k,('Lip','Merlon'),lambda p:35<p.y<39)
kx=turret(BL['KeepBack'][0])[1];kz0,kz1=turret(BL['KeepFront'][0])[2],turret(BL['KeepBack'][0])[3]
band(k,-kx,kx,kz0,kz1,34.2,.95,.45);band(k,-kx,kx,kz0,kz1,21.9,1.5,.35,skip='n')
for n in('KeepTurret','FlagTurret'):
    for b in BL[n]:
        skin(k,b);c=turret(b);t=b['Position'][1]+b['Size'][1];band(k,*c,t-1.3,1.0,.5);band(k,*c,b['Position'][1]-.1,1.7,.4);cap(k,*c,t,5.6)
        if n=='FlagTurret':band(k,*c,44,.7,.35)
local([k],(0,22,15.5),0,lambda:portal(k,12,11,1.5,both=False))
for s in(-1,1):local([ks('TidyFlag')],(s*14.6,33.4,kz0),0,lambda:banner(ks('TidyFlag'),2.7,5.4))
for a in(-10,0,10):local([k],(a,26.5,kz1),180,lambda:window(k))
for s in(-1,1):
    for a in(23,31):local([k],(s*kx,26.5,a),-90*s,lambda:window(k))
for x in(-13,-6.5,0,6.5,13):bx(k,x-.5,x+.5,32.7,34,17,29 if x<8 else 37,5)   # balok langit-langit
for s in(-1,1):wlamp(k,(s*17,31.5,24),(-s,0,0));crate(k,s*15.4,22.05,18.6,2.4);tong(k,s*15.5,22.05,21.6,3.2,1.2)
(x,y,z),(_,fh,_)=BL['FlagPole'][0]['Position'],BL['FlagPole'][0]['Size'];k=ks('TidyFlag');k.lathe((x,y,z),[(.5,0),(.42,fh),(0,fh)],8,6,'Wood',True,True)
k.lathe((x,y+fh,z),[(0,-.2),(.7,.25),(.8,.6),(.55,1.05),(0,1.25)],8,BRASS)
(fx,fy,fz),(fw,fh,_)=BL['Flag'][0]['Position'],BL['Flag'][0]['Size'];N=9
for s in(-1,1):
    P=[(fx-fw/2+fw*i/N,.5*math.sin(i/N*5.2)*min(1,i/2.5)) for i in range(N+1)]
    for (a,u),(b,v) in zip(P,P[1:]):
        q=[V((a,fy,fz+u+s*.04)),V((b,fy,fz+v+s*.04)),V((b,fy+fh,fz+v+s*.04)),V((a,fy+fh,fz+u+s*.04))];k.face('Cloth',q,[k.uv('Cloth',p.x,.06+.88*(p.y-fy)/fh,RED) for p in q],V((0,0,s)),True)
    local([k],(fx-.4,fy+fh/2,fz+s*.65),0,lambda:anchor(k,0,0,0,4.0))
# ---------- bangunan ----------
house('Blacksmith',-90,smith,awning=True);house('Shipwright',90,wright,awning=True)
b=BL['Blacksmith'][0]['Position'];k=ks('Blacksmith');rb(k,b[0]-5.2,b[0]-2.4,7,13.4,b[2]-1.4,b[2]+1.4,.2);rb(k,b[0]-5.6,b[0]-2,13.4,14.2,b[2]-1.8,b[2]+1.8,.15)   # cerobong tungku
# ---------- pantai ----------
# sama dengan pulau lain: tiap tingkat pasir menyatu jadi satu hamparan bertepi patah, di atas kaki batu (tools/fortress_beach.py)
SCALE=dict(Rock=26.,Grass=18.,Sand=16.);exec(open(f'{AV[1]}/shore_kit.py',encoding='utf8').read())
def ground(x,z):
    top=0 if max(abs(x),abs(z))<100 else -99
    for b in BL['Shore']:
        q=rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]))
        if abs(q.x)<b['Size'][0]/2 and abs(q.z)<b['Size'][2]/2:top=max(top,b['Position'][1]+b['Size'][1])
    return top if top>-50 else -3
PW=BL['Pier'][0]['Size'][0]/2+1.4;PZ=BL['Pier'][0]['Position'][2]+BL['Pier'][0]['Size'][2]/2   # celah untuk pangkal dermaga
lv={0.:[(0,(100+PZ+.9)/2,200,100-PZ-.9,0),(-(100+PW)/2,-90,100-PW,20,0),((100+PW)/2,-90,100-PW,20,0)]}
for b in BL['Shore']:lv.setdefault(round(b['Position'][1]+b['Size'][1],2),[]).append((b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0))
k=ks('Beach')
for y,r in lv.items():sheet(k,'Sand',merged(r,.5),y-1.2,y+.02,.24);sheet(k,'Rock',merged(r,.06),-14,y-1.1,.1)
k.f['Rock']=[f for f in k.f['Rock'] if max(p.y for p in f[0])>-13.6]
SOIL=[(0,-71,182,26,0),(0,75,182,34,0),(-74.5,0,33,140,0),(74.5,0,33,140,0)]   # tanah hutan: tepi patah-patah di atas pasir; jalan dari dermaga dibiarkan pasir
for x,z,w,d,y in((-56,-86,74,18,4),(54,-85,72,19,-5),(-90,-62,16,50,-5),(-91,-8,15,52,4),(-90,54,17,58,-4),(91,-50,15,56,5),(90,8,18,50,-4),(91,62,16,48,5),(-58,91,56,17,-4),(2,92,62,14,3),(60,91,54,17,-5),(-88,86,24,20,12),(88,87,22,20,-10),(-84,-84,26,20,-12),(85,-80,24,22,10)):SOIL.append((x,z,w,d,y))
sheet(k,'Grass',merged(SOIL,0),-.6,.14,.1)
jungle()
k=ks('Rocks')
for i,b in enumerate(BL['Rock']):
    p,s,R=V(b['Position']),V(b['Size']),rot(b.get('Yaw'));r=k.r
    stone(k,p+V((0,s.y/2,0)),R,(s.x*.47,s.y/2,s.z*.45),1.0,sc=30.)
    stone(k,p+R@V((s.x*.24,s.y*.36,-s.z*.18)),R@rot(r.uniform(10,22)),(s.x*.3,s.y*.37,s.z*.36),.8,sc=30.)
    stone(k,p+R@V((-s.x*.27,s.y*.325,s.z*.14)),R@rot(-r.uniform(10,22)),(s.x*.27,s.y*.31,s.z*.4),.8,sc=30.)
    o=p+R@V((s.x*.62,0,s.z*.2));stone(k,(o.x,ground(o.x,o.z)+.66,o.z),R@rot(30),(1.9,1.3,1.6),.45,sc=30.)
for b in BL['Barricade']:
    k=ks('Barricades');w,h,l=b['Size']
    def draw():
        k.beam((0,h*.56,-l/2),(0,h*.56,l/2),.8,.8,5,ch=.12)
        for i in range(5):
            z=-l/2+1+(l-2)*i/4
            for s in(-1,1):
                a,e=V((s*1.5,-.4,z+s*.35)),V((-s*1.35,h+.5,z+s*.35));d=(e-a).normalized();k.beam(a,e,.7,.7,k.r.randrange(5),ch=.1);k.box(e+d*.45,d,(1,0,0),.9,.7,.7,6,taper=.12,ch=.1)
    local([k],b['Position'],b.get('Yaw'),draw)
# ---------- dermaga ----------
k=ks('Pier');b=BL['Pier'][0];w,_,l=b['Size'];zc=b['Position'][2];planks(k,-w/2,w/2,zc-l/2,zc+l/2,'x')
px=abs(BL['PierPost'][0]['Position'][0]);pz=sorted({q['Position'][2] for q in BL['PierPost']})
for i in range(5):
    z=pz[0]+(pz[1]-pz[0])*i/4;k.box((0,-1.2,z),XA,YA,w,1.2,1.1,5)
    for s in(-1,1):
        if i%4:bpost(k,s*(px+.25),z,1.0,1.9)
        else:bpost(k,s*px,z,2.05,2.5);bx(k,s*px-.35,s*px+.35,2,7.4,z-.35,z+.35,5,ch=.08);wlamp(k,(s*px,7,z),(-s,0,0))
for s in(-1,1):
    for y,h in((-1.0,1.0),(-3.1,.9)):k.box((s*(w/2-.1),y,zc),ZA,YA,l,h,.6,5 if y>-2 else 6)
merge_flat([k for k in KS.values()])
plants();yards();ruin()
# ---------- daun gerbang (LeafInner* / LeafOuter*) ----------
for g in GATES:
    c='LeafInner' if g['Id']=='Inner' else 'LeafOuter'
    if c not in KS:leaf(c,g['Size'][0]/2,g['Size'][1],False);leaf(c+'Broken',g['Size'][0]/2,g['Size'][1],True)
for k in KS.values():   # mesh setebal 0 gagal diunggah: bidang datar diberi satu segitiga kecil yang tersembunyi
    for g,f in k.f.items():
        if f and max(p.y for q in f for p in q[0])-min(p.y for q in f for p in q[0])<.05:
            c=sum((p for p in f[0][0]),V())/len(f[0][0])+V((0,.3 if g=='Wood' else -.3,0));f.append(([c,c+V((.1,0,0)),c+V((0,0,.1))],[(0,0),(.01,0),(0,.01)],False))
    k.done()
# ---------- pemeriksaan permukaan bertumpuk ----------
exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read())
LC=luau_config.load(AV[2]+'/FortressLayoutConfig.luau');CO=LC['Core'];IN=CO['Inset'];gr=luau_config.load(AV[2]+'/WorldConfig.luau')['Fortress']['Size']
BOX=[game_box('inti:Ground',(0,-gr[1]/2,0),[q-2*IN for q in gr])]   # sama dengan World/FortressLayout
for b in LC['Blocks']:
    p,q=b['Position'],b['Size'];sh=b.get('Shape')
    if sh=='Corner' or CO['Hidden'].get(b['Name']) or min(q)<CO['MinSize']:continue
    c=[p[0],p[1]+q[1]/2-(CO['RampDrop'] if sh else 0),p[2]];BOX.append(game_box('inti:'+b['Name'],c,(q[0]-2*IN,q[1],q[2]) if sh else [t-2*IN for t in q],b.get('Yaw'),bool(sh)))
def leaves(broken,open_):   # salinan daun di keempat gerbang
    R=[]
    for g in GATES:
        for o in bpy.data.objects:
            if o.type!='MESH' or not o.name.startswith('LeafInner' if g['Id']=='Inner' else 'LeafOuter') or ('Broken' in o.name)!=broken:continue
            for s in(0,180):
                q=bpy.data.objects.new('z:'+o.name,o.data);c=rot(g['Yaw']+s)@V((-g['Size'][0]/2,0,0))+V(g['Position']);m=Matrix.Rotation(math.radians(g['Yaw']+s+(open_ if s else -open_)),4,'Z');m.translation=V((c.x,-c.z,c.y));q.matrix_world=m;R.append(q)
    return R
base=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('Leaf','Plant','Yard','FortBarrel'))];bpy.context.view_layer.update()
bad=[]
for broken,open_,hide in((False,0,'Ruin'),(True,0,'Ruin'),(True,0,'Tidy'),(False,0,'Tidy')):   # versi bersih & terbengkalai
    L=leaves(broken,open_);bad+=zcheck([o for o in base if not o.name.startswith(hide)]+L,BOX,stop=False)
    for o in L:bpy.data.objects.remove(o)
TB=[b for b in BOX if b[0]=='inti:MiddleTerrace'];floor=[o for o in base if o.name.startswith('Terrace_')]
for b in('Barracks','Workshop'):   # area terbuka lengkap di tempatnya, lalu barrel di teras
    L=props('Yard'+b,SITES[b]['Position'],SITES[b].get('Yaw'));bad+=zcheck(floor+L,TB,stop=False);[bpy.data.objects.remove(o) for o in L]
p=BARRELS['Floor2A'];L=props('FortBarrel',p['Position'],p.get('Yaw'));bad+=zcheck(floor+L,TB,stop=False);[bpy.data.objects.remove(o) for o in L]
if 'check' in AV or (bad and len(AV)<4):sys.exit('PEMERIKSAAN '+('GAGAL' if bad else 'LOLOS'))
# ---------- keluaran ----------
if len(AV)>3:
    for o in bpy.data.objects:o.hide_render=o.name.startswith(('Plant','Yard','FortBarrel'))
    RUIN='ruin' in AV   # shot 0,1 ruin = versi terbengkalai
    for o in bpy.data.objects:o.hide_render=o.hide_render or o.name.startswith('Tidy' if RUIN else 'Ruin')
    if RUIN:
        for g,n in(('FortStone','FortWildStone'),('FortPaving','FortWildPaving'),('Rock','FortWildRock')):next(q for q in MATS[g].node_tree.nodes if q.type=='TEX_IMAGE' and '_Color' in q.image.name).image=bpy.data.images.load(TX+n+'_Color.png')
    else:
        for b in('Barracks','Workshop'):props('Yard'+b,SITES[b]['Position'],SITES[b].get('Yaw'))
    for p in BARRELS.values():props('FortBarrel',p['Position'],p.get('Yaw'))
    for p in PLAN['Decor']:props(p['Name'],p['Position'],p.get('Yaw'),p.get('Scale') or 1)
    for o in list(bpy.data.objects):
        if not o.name.startswith('Leaf'):continue
        o.hide_render=True
        for g in GATES if ('Broken' in o.name)==RUIN else():
            if ('Inner' in o.name)!=(g['Id']=='Inner'):continue
            for s in(0,180):
                q=bpy.data.objects.new('t',o.data);bpy.context.scene.collection.objects.link(q);c=rot(g['Yaw']+s)@V((-g['Size'][0]/2,0,0))+V(g['Position']);m=Matrix.Rotation(math.radians(g['Yaw']+s),4,'Z');m.translation=V((c.x,-c.z,c.y));q.matrix_world=m
    C=[((95,62,-235),(0,14,-30),32),((0,11,-54),(0,20,0),20),((175,120,190),(0,8,0),36),((4,34,-34),(8,16,10),20),((0,27,-10),(0,30,30),20),((31,22,3),(33,13,26),18),((-29,22,3),(-33,13,26),18),((0,9,-96),(0,11,-60),24),((-4,28,19),(6,29,36),16),((-14,7,-52),(-38,6,-46),28),((-100,14,-90),(-60,8,-40),22),((-18,14.5,-17),(-17,14,-12),24),((0,8,-54),(6,3,-34),20),((6,6.5,-92),(0,6,-62),26),((45,22,-58),(5,4,-34),22),((-40,20,-2),(-20,12,20),20),((-150,75,-215),(0,2,-10),28),((175,14,-120),(0,6,-20),24),((-170,14,150),(0,6,20),24),((24,9,-128),(-6,3,-70),20)]
    print('TRIS',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and o.name!='t'));shots('fort',[C[int(i)] for i in AV[4].split(',')] if len(AV)>4 else C,water=-4);sys.exit()
json.dump(dict(Lamps=[[round(q,3) for q in L] for L in LAMP],Blockers=BLOCK),open(f'{SCR}/FortressExtras.json','w'))
i=info([o for o in bpy.data.objects if o.type=='MESH']);json.dump(i,open(f'{SCR}/Fortress.json','w'));print('FORT',sum(q['tris'] for q in i.values()),len(i),{a:b['tris'] for a,b in i.items()})
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/Fortress.blend')
for m in bpy.data.materials:   # tekstur dipasang di Studio dari ID yang sudah diunggah, jadi .glb cukup mesh + UV
    for n in [n for n in m.node_tree.nodes if n.type in('TEX_IMAGE','NORMAL_MAP')]:m.node_tree.nodes.remove(n)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/Fortress.glb',export_format='GLB',export_apply=True,export_tangents=False)
