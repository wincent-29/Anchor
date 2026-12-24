import sys; exec(open(sys.argv[sys.argv.index('--')+2]+'/common.py',encoding='utf8').read())
# Koordinat = dunia Lobby (laut di -z). Tiap balok juga menjadi satu kolider kotak.
KS={}; COL=[]; RAMP=[]
def ks(c):
    if c not in KS:KS[c]=K(c,len(KS)+50)
    return KS[c]
BL=[]   # lantai & batu dalam bentuk balok Plan, untuk natural_rock.py
def col(m,x0,x1,y0,y1,z0,z1,r):BL.append(dict(Name='Terrace',Position=((x0+x1)/2,y0,(z0+z1)/2),Size=(x1-x0,y1-y0,z1-z0),Yaw=r));COL.append([m,round((x0+x1)/2,3),round((y0+y1)/2,3),round((z0+z1)/2,3),round(x1-x0,3),round(y1-y0,3),round(z1-z0,3),r])
def B(c,x0,x1,top,z0,z1,r=0,g='Rock',bot=-10,ch=.3,solid=True):   # balok polos
    block(ks(c),g,x0,x1,bot,top,z0,z1,math.radians(r),min(ch,(top-bot)*.3)); 
    if solid:col(g,x0,x1,bot,top,z0,z1,r)
def T(c,x0,x1,top,z0,z1,r=0,bot=-10,o=.55):   # batu + pelat rumput
    R=math.radians(r); block(ks(c),'Rock',x0,x1,bot,top-1.2,z0,z1,R,.3); block(ks(c),'Grass',x0-o,x1+o,top-1.4,top,z0-o,z1+o,R,.2)
    col('Grass',x0-o,x1+o,top-1.4,top,z0-o,z1+o,r); col('Rock',x0,x1,bot,top-1.4,z0,z1,r)
SHORE=[];LEVELS=(3.2,2.7,2.0,1.0)   # pantai = hamparan pasir menyatu bertingkat, sama dengan pulau Main Game (user 2026-12-24; dulu batu berurat = "marmer")
def S(x0,x1,top,z0,z1,r=0,bot=-10):   # satu pelat pantai; tingginya dibulatkan ke tingkat terdekat, lalu yang setingkat digabung di beach()
    y=min(LEVELS,key=lambda q:abs(q-top));SHORE.append((y,((x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0,r)));col('Sand',x0,x1,bot,y,z0,z1,r)
NAT=[]
def N(x0,x1,top,z0,z1,r=0,bot=-10):   # batu besar = batu alam crag() seperti di pulau (user 2026-12-24; dulu balok kotak); kolisinya tetap kotak
    NAT.append(dict(Name='Boulder',Position=((x0+x1)/2,bot,(z0+z1)/2),Size=(x1-x0,top-bot,z1-z0),Yaw=r));col('Rock',x0,x1,bot,top,z0,z1,r);BL.pop()
def rocks():
    global PLAN,ID,GR;ID='Lobby';GR=(0,0,0);PLAN=dict(Decor=[dict(Position=(-78,16.4,58))])   # pohon yang tumbuh di atas batu (Nature.AO_CanopyTree_01)
    exec(open(sys.argv[sys.argv.index('--')+2]+'/natural_rock.py',encoding='utf8').read(),globals());BL.extend(NAT)
    for b in NAT:crag(ks('Rocks'+('Back' if b['Position'][2]>100 else 'East' if b['Position'][0]>0 else 'West')),b,b['Position'][1]+b['Size'][1]+.02,'Rock',True)
    rock_check()
def beach():
    global rot,SCALE;rot=lambda y:Matrix.Rotation(math.radians(y or 0),3,'Y');SCALE=dict(Rock=26.,Grass=14.,Sand=16.);exec(open(sys.argv[sys.argv.index('--')+2]+'/shore_kit.py',encoding='utf8').read(),globals())
    k=ks('Beach')
    for y in LEVELS:
        r=[q for h,q in SHORE if h==y]
        if r:sheet(k,'Sand',merged(r,.5),y-1.2,y,.24);sheet(k,'Rock',merged(r,.2),-10.3-.12*LEVELS.index(y),y-1.1,.1)
def stairs(c,x0,x1,za,ya,zb,yb,n,axis='z',bot=None):   # undakan naik dari a ke b, kolisi ramp halus
    for i in range(n):
        a=za+(zb-za)*i/n; e=zb+(1.5 if zb>za else -1.5); y=ya+(yb-ya)*(i+1)/n-.02*(i==n-1); lo,hi=min(a,e),max(a,e)
        b=(ya-2) if bot is None else bot
        if axis=='z':B(c,x0,x1,y,lo,hi,0,bot=b,ch=.1,solid=False)
        else:B(c,lo,hi,y,x0,x1,0,bot=b,ch=.1,solid=False)
    RAMP.append([axis,x0,x1,za,ya,zb,yb])
def pave(c,x0,x1,z0,z1,top,nx,nz,bot):
    for i in range(nx):
        for j in range(nz):
            B(c,x0+(x1-x0)*i/nx+.06,x0+(x1-x0)*(i+1)/nx-.06,top,z0+(z1-z0)*j/nz+.06,z0+(z1-z0)*(j+1)/nz-.06,0,bot=bot,ch=.12,solid=False)
    col('Rock',x0,x1,bot,top,z0,z1,0)
# ---------- HARBOUR (quay Y 4) ----------
H='Harbour'
for a,b in((-106,-64),(-64,-22),(-22,22),(22,64),(64,106)):
    for z0,z1 in((-76.5,-53),(-53,-26)):B(H,a+.05,b-.05,4,z0+.05,z1-.05,ch=.2)
for a in((-58,-40,.9,-84,-70,3),(-62,-50,2.5,-80,-70,-5),(38,56,1.1,-84,-70,-4),(50,62,2.6,-80,-70,6),
         (-116,-104,5.6,-50,-38,18),(104,114,6.2,-52,-41,-20)):N(*a) if a[2]>4 else S(*a)
for a in((-122,-100,3.0,-72,-42,8),(-134,-114,1.0,-64,-38,-12),(100,122,3.1,-74,-42,-7),(112,134,1.2,-66,-40,10)):S(*a)
# ---------- PLAZA (Y 9) ----------
P='Plaza'
T(P,-97,-.6,9,-34,68); T(P,.6,97,9,-34,68)
T(P,-90,-62,7.0,-44,-28,3); T(P,-60,-30,7.9,-40,-28,-3); T(P,32,58,7.9,-40,-28,3); T(P,60,92,6.8,-45,-28,-4)
N(-98,-88,10.6,-40,-30,14); N(90,99,11.2,-38,-29,-16); N(-30,-24,9.6,-39,-31,6); N(24,31,9.4,-39,-31,-7)
pave(P,-14,14,-34,44,9.12,2,6,6); pave(P,-98,-14,-5,17,9.1,6,2,6); pave(P,14,98,-5,17,9.1,6,2,6)
stairs(P,-14,14,-47,4,-34,9.12,6)
for s in(-1,1):
    a,b=sorted((s*14.1,s*17.6))
    B(P,a,b,6.6,-48,-40.5);B(P,a,b,10.6,-40.5,-32.5)
    B(P,*sorted((s*13.1,s*17.2)),12.6,42,51);B(P,*sorted((s*13.1,s*17.2)),16.2,51,59.5);B(P,*sorted((s*13.1,s*17.2)),19.8,59.5,68.5)
stairs(P,-13,13,43,9.1,67,18.1,11)
T(P,-78,-27,13.5,44,70,2); T(P,28,80,13.5,45,70,-2); N(-30,-19,11.2,37,47,10); N(19,28,10.8,38,47,-12); N(-86,-74,16.5,52,64,-14); N(76,87,11.6,42,54,16)
# tangga samping ke pantai
stairs(P,-1,13,-112,3.2,-97,9.1,7,'x'); stairs(P,-1,13,112,3.2,97,9.1,7,'x')
for s in(-1,1):
    for z0,z1 in((-4.4,-1.1),(13.1,16.4)):
        B(P,*sorted((s*97,s*104)),10.4,z0,z1); B(P,*sorted((s*104,s*111)),6.8,z0,z1)
# ---------- TAVERN (Y 18) ----------
V_='Tavern'
T(V_,-101,-.6,18,66,170); T(V_,.6,101,18,66,170)
pave(V_,-48,48,67.4,148,18.1,4,3,15)
T(V_,-134,-94,25,66,122,-5); T(V_,94,132,22,74,124,6); T(V_,-150,-122,14,74,124,8); T(V_,116,144,11.5,62,110,-8)
T(V_,-164,-136,6,64,106,-10); T(V_,122,154,5.5,92,142,12); N(-112,-98,30,96,112,16); N(-98,-90,21,68,76,20); N(92,99,20.6,70,78,-18)
S(-172,-152,1.2,72,104,-14); S(146,166,1.0,96,128,16); N(140,152,8.4,84,94,-20)
# ---------- PUNCAK (belakang) ----------
C='Peak'
T(C,-108,-38,30,148,206,4); T(C,-105,-60,42,160,204,-7); T(C,-99,-72,53,168,196,9)
N(-96,-83,64,174,188,-14,bot=30); N(-66,-55,47,160,173,20,bot=20); N(-110,-97,37,158,174,-15); N(-58,-44,35.5,146,159,12); N(-81,-74,57.5,172,181,24,bot=30)
T(C,-42,58,26.5,150,202,-2); T(C,52,108,32,148,200,-5); T(C,66,94,39,158,190,8); N(92,108,27,146,160,14); N(56,66,36.5,152,163,-18); N(80,91,44.5,168,180,-10,bot=25)
T(C,-124,-52,13,196,226,-6); T(C,-58,64,9,196,224,3); T(C,56,116,12.5,192,220,-9); T(C,100,130,8,128,192,7); T(C,-140,-100,9.5,120,192,-8)
for a in((-146,-122,1.2,176,206,20),(-90,-60,1.0,218,238,-10),(6,34,1.1,216,234,8),(92,118,1.3,206,226,-16),(124,142,1.0,136,170,12),(-152,-134,2.0,126,156,-14)):S(*a)
col('Rock',95.74,123.74,-10,8,122.38,128.38,7)   # menutup celah antara teras timur Y 22 & Y 8 (di Studio: + 3 AO_CoastalRock_Gap)
# ---------- PANTAI TIMUR & BARAT (Y ±3) ----------
E_='EastBeach'
S(92,142,3.2,-47,82,0); S(134,172,2.7,-38,24,8); T(E_,132,170,4.4,12,52,-10); T(E_,92,112,4.6,20,64,0)
for a in((166,184,.9,-24,10,15),(138,164,1.2,-54,-34,-9),(150,176,1.0,44,62,14),(112,134,1.1,58,76,-8),(150,160,6.4,-38,-29,22),(128,136,5.4,-46,-38,-12),(164,171,7.2,20,27,16)):N(*a) if a[2]>4 else S(*a)
W_='WestCove'
S(-144,-92,3.0,-44,82,0); S(-176,-136,2.5,-32,28,-8); T(W_,-172,-134,4.2,18,56,9); T(W_,-112,-92,4.4,20,66,0); T(W_,-142,-112,4.0,-44,-22,4)
for a in((-188,-170,.9,-18,12,-16),(-168,-142,1.1,-50,-28,10),(-180,-156,1.0,46,66,-12),(-134,-114,1.2,60,78,9),(-164,-154,6.2,-30,-21,-20),(-150,-142,5.2,40,48,14)):N(*a) if a[2]>4 else S(*a)
beach();rocks()
for q in KS.values():q.done()
exec(open(sys.argv[sys.argv.index('--')+2]+'/zfight.py',encoding='utf8').read());bpy.context.view_layer.update()   # yang lama belum pernah diperiksa: hanya temuan yang menyangkut pantai yang membatalkan
for r in zfind([o for o in bpy.data.objects if o.type=='MESH']):
    if 'Beach_' in r[0]+r[1] or 'Rocks' in r[0]+r[1]:print('PANTAI jarak',r[0],r[1],round(r[2],3),round(r[3],2),[round(q,1) for q in(r[4].x,r[4].z,-r[4].y)])
json.dump(dict(col=COL,ramp=RAMP),open(SCR+'/island_col.json','w')); export('LobbyIsland')
# pratinjau dengan panggung & dermaga
with bpy.data.libraries.load(OUT+'/FishboneDockKit.blend') as (a,b): b.objects=[n for n in a.objects if n.endswith(('_Wood','_Metal'))]
src={o.name:o for o in b.objects if o}
def put(n,x,y,z,r=0):
    for g in('Wood','Metal'):
        o=src.get(f'{n}_{g}')
        if o:c=o.copy();c.hide_render=False;c.location=(x,-z,y);c.rotation_euler=(0,0,math.radians(r));bpy.context.scene.collection.objects.link(c)
put('HarbourPlatform',0,4,-76)
for s in(-1,1):
    for i in range(11):put('Deck_W14_L20',s*75,4,-86.5-20*i)
    for r in range(4):
        z=-76.5-18-50*r
        for q in(-1,1):
            for d in(17,37):put('Deck_W8_L20',s*75+q*d,4,z,90)
            put('ShowcaseStand',s*75+q*10.5,4,z+10,0 if q>0 else 0)
            for x in(10,24.5,39):
                for e in(-4.35,4.35):put('Post',s*75+q*(7+x),4,z+e)
shots('i',[((0,24,86),(0,4,-120),20),((-150,60,-230),(0,8,20),26),((-40,9,-60),(20,8,60),18),((230,90,-120),(0,5,40),24),((0,330,30),(0,0,25),22),((225,50,-85),(135,3,10),24),((190,14,40),(120,5,0),20),((-215,45,70),(-130,3,20),24),((0,75,40),(-80,45,180),24),((-60,26,10),(-85,12,60),22)],0)
