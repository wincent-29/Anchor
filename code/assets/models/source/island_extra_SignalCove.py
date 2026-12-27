# Bentuk khas Signal Cove (tema Hutan Pinus, pulau 1 cerita Distress Signal): bukit suar dua tingkat, kemah darurat dua pelaut di teluk timur, papan
# pendaratan pendek. Dijalankan oleh island_model.py. Kit: town_kit.py (tanah, jalan, perapian, penyatuan mesh). Tanpa tekstur baru, tanpa kemewahan:
# semua barang kemah = sisa kapal kedua pelaut, kain putih kotor. Monolith digambar game; di sini hanya alas batunya. Tidak ada mesh yang digerakkan script.
CELL=(0,0);HOLLOW=NOPATH=True                    # empat wilayah mesh
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand')):tex_(n_,g_)
EXTRA_SCALE.update(Soil=12.,Hull=30.)
TINT=dict(Rock=(.66,.79,1.),RockDark=(.52,.63,.82),Grass=(.86,.80,.98),Sand=(.90,.92,.94),Bark=(.86,.80,.74),Wood=(.72,.70,.67),Hull=(.70,.67,.63),Canvas=(.84,.89,1.),Soil=(.60,.56,.52))
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
DECOR_LIBS['PineForest']=[f'Pine{n}_Pine{g}' for n in('Tall','Twin','Young','Berry','Grass','Log') for g in('Bark','Leaf')]
RIM=99.;CLIFF_FROM=99.;CLIFF_BUDGET=1;CLIFF_VOXEL=1.;CLIFF_SEED=5;VINES=()
exec(open(f'{AV[1]}/town_kit.py',encoding='utf8').read())
LAND+=('Peak',)
MINE=('Post','ShedRoof','Crates','Dock','CampFire')
HIDDEN_EXTRA|=set(MINE)
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
borrow('SailorsRest','flag')
# ---------- batu tegak: puncaknya terbelah dua bidang miring, tanpa tutup rumput ----------
_mass=mass
def split(r,hw,hd,y0,y1,head,flat,keep=()):
    P=_mass(r,hw,hd,y0,y1,head,flat,keep)
    if min(hw,hd)>2.4:a=r.uniform(0,360);w=min(hw,hd);P+=[(dirv(a,r.uniform(56,66)),dirv(a,0)*w*r.uniform(-.25,.05)+V((0,y1,0))),(dirv(a+r.uniform(130,210),r.uniform(66,76)),V((0,y1-.2,0)))]
    return P
def peak(k,b):
    global mass
    mass=split;crag(ks('Peak'),b,tops(b)+.02,'RockDark' if b.get('Tone')=='RockDark' else 'Rock',False);mass=_mass
SPECIAL['Peak']=peak
# ---------- tanah ----------
SPOTS=[(v['Position'][0],v['Position'][2]) for g in('Enemy','Tool','Container','Mark','Places') for v in luau_config.load(f'{CONF}/Plans/{NAME}Plan.luau')[g].values()]
def rough(L,r,lo,hi,step=5.):   # garis tepi dipatah-patah: tiap ruas panjang dipecah lalu digeser sedikit keluar / masuk
    q=[]
    for i,p in enumerate(L):
        e=L[(i+1)%len(L)];d=e-p;l=d.length;q.append(p);m=int(l/step)
        if m<1:continue
        n=Vector((d.y,-d.x))/l;c=[(j+r.uniform(-.3,.3))/(m+1) for j in range(1,m+1)]
        q+=[p+d*t+n*r.uniform(lo,hi) for t in c]
    return q
def lawns():   # rumput setingkat = satu hamparan bertepi patah tak rata
    r=random.Random(4)
    for b in named('Terrace'):y=tops(b);sheet(ks('Lawn%d'%round(y)),'Grass',[rough(L,r,-.22,.3) for L in merged([rect(b)],.68)],y-1.4,y+.02,.24)
def ledge(k,b):   # dinding teras: inti rata + deretan bongkah pahat yang lebar, tinggi, dan tonjolannya berbeda-beda
    T=tops(b);strata(k,b,T-1.36,'Rock');W,X,Z_,w,h,d=frame(b);rr=random.Random(round(T*100+w));P=lambda x,y,z:V((x,y,z));RP=[q for q in BL if q.get('Shape')];yaw=b['Yaw'];n=0
    for N,A,L,D,ya in((-Z_,X,w,d/2,0),(X,Z_,d,w/2,90),(Z_,X,w,d/2,0),(-X,Z_,d,w/2,90)):
        u=-L/2-.2
        while u<L/2-1:
            l=min(rr.uniform(4.2,8.5),L/2+.2-u);n+=1;c=W(0,0,0)+A*(u+l/2)+N*D;c.y=0;u+=l;o=c+N*1.2
            if any(within(q,o.x+A.x*e,o.z+A.z*e,.2) for q in RP for e in(-l*.3,0,l*.3)):continue
            f=floor(o.x,o.z)
            if f>=T-1.5:continue
            out=(.17,.40,.28)[n%3]+rr.uniform(-.02,.02);dp=2.6;m=c+N*(out-dp/2);chunk(k,P,(m.x,m.z),l+.9,dp,T-1.40-(.0,.34,.14,.5)[n%4],max(f,-1)-.75,yaw+ya+rr.uniform(-.9,.9),(rr.uniform(-.02,.02),0),'RockDark' if rr.random()<.28 else 'Rock','RockDark' if False else 'Rock',rr,False)
            if rr.random()<.62:   # batu lepas setengah tertanam di kaki dinding
                for _ in range(rr.choice((1,2,3))):
                    p=c+A*rr.uniform(-l*.45,l*.45)+N*rr.uniform(.8,2.1);f=floor(p.x,p.z);R_=rr.uniform(.5,1.15)
                    if f<-1.5 or f>T-1.5 or any(math.dist((p.x,p.z),q)<3 for q in SPOTS) or any(within(q,p.x,p.z,R_+.4) for q in RP):continue
                    f=.82 if any(within(q,p.x,p.z,-.3) for q in LOWG) else f
                    cobble(k,V((p.x,f-.15,p.z)),R_,R_*rr.uniform(.55,.78),rr,rr.choice(('Rock','Rock','RockDark')))
LOWG=[];FIRST=[]
SEEDS={(19.1,-.4):4,(-7.6,-23.2):4}   # undian ulang tanjakan yang bongkahnya terlalu tinggi dari kolisinya (body_check)
def terrace(k,b):
    LOWG[:]=[q for q in BL if q['Name']=='Pad' and q['Tone']=='Grass'];ledge(k,b)
SPECIAL['Terrace']=terrace
def ramp(k,b):   # kaki tanjakan di atas petak rumput memakai rumput, bukan pasir
    global _foot_tone,chunk
    if not FIRST:
        FIRST.extend((_foot_tone,chunk))
        def chunk(k,P,c,w,d,y,foot,yaw,tilt,cap,rock,rr,under=True,old=FIRST[1]):
            q=P(c[0],y,c[1]);return old(k,P,c,w,d,y,foot,yaw,tilt,'Grass' if cap=='Sand' and any(within(g,q.x,q.z,1.5) for g in LOWG) else cap,rock,rr,under)
        def _foot_tone(b,old=FIRST[0]):
            q=V(b['Position'])+rot(b.get('Yaw'))@V((0,0,-b['Size'][2]/2-1.5));return 'Grass' if any(within(g,q.x,q.z,.5) for g in BL if g['Name']=='Pad' and g['Tone']=='Grass') else old(b)
    SLOPE_SEED[f"{NAME} {b['Position'][0]:.1f} {b['Position'][2]:.1f}"]=SEEDS.get((b['Position'][0],b['Position'][2]),0);incline(k,b)
SPECIAL['Ramp']=ramp
TRAILS=((7.5,[(14.2,-.9),(2,0)],[(-8.6,-17.8),(-7.4,-8)],[(-4.9,17.9),(-6.6,8)]),(2.8,[(-63.6,11),(-54,11.5),(-49.5,3),(-48.4,-4)],[(-54,11.5),(-52.8,27.6)]),
    (2.9,[(6.9,-58.7),(5.4,-47)],[(-12.8,-45.6),(5.4,-47),(24.8,-50.2)]),(3.0,[(-9.2,59.8),(-9.4,49)],[(-26.8,48),(-9.4,49),(10.7,51.8)]))
def shoreline():   # pantai digambar ulang bertepi patah: denahnya punya ruas lurus sampai 46 stud. Tinggi & tebalnya sama dengan beach()
    r=random.Random(22);lv={}
    for n in('Ground','Shore'):
        for g in KS[n].f:KS[n].f[g]=[]
    for b in named('Shore'):lv.setdefault(round(tops(b),2),[]).append(rect(b))
    for y,q in lv.items():k=ks('Ground' if y==0 else 'Shore');sheet(k,'Sand',[rough(L,r,-.12,.38,6.5) for L in merged(q,.55)],y-1.2,y+.02,.24);sheet(k,'Rock',[rough(L,r,-.03,.13,8) for L in merged(q,.06-.07*y)],-14,y-1.1,.1)
    P=[p for f in KS['Ground'].f['Sand'] for p in f[0]];print('ANCHOR_CENTER (pakai ini)',[round((min(p[i] for p in P)+max(p[i] for p in P))/2,3) for i in range(3)])
def ground():   # rumput rendah menyatu (jalan di atasnya ikut rumput); jalan setapak tanah di teras; tanah terinjak di kemah
    r=random.Random(9);G=[b for b in PADS if b['Tone']=='Grass'];S=[];lv={}
    for b in PADS:
        if b['Tone']!='Path' or floor(b['Position'][0],b['Position'][2])>1:continue
        (G if any(within(g,b['Position'][0],b['Position'][2],2) for g in G) else S).append(b)
    sheet(ks('Forest0'),'Grass',[rough(L,r,-.5,.9,4.2) for L in merged([rect(b) for b in G],.5)],-.7,.82,.24)
    q=[rect(S[0]),(57,6.6,10.5,10.5,20),(57,6.6,10.5,10.5,65),(48,4.6,5,6.4,200)];sheet(ks('Trail'),'Soil',[rough(L,r,-.5,.6,2.6) for L in merged(q,.3,2.4)],-.4,.42,.36)
    for y,*P in TRAILS:
        q=[]
        for L in P:
            for a,c in zip(L,L[1:]):
                l=math.dist(a,c);m=max(1,round(l/4.5));yaw=math.degrees(math.atan2(c[0]-a[0],c[1]-a[1]))
                for i in range(m):t=(i+.5)/m;q.append((a[0]+(c[0]-a[0])*t+r.uniform(-.35,.35),a[1]+(c[1]-a[1])*t+r.uniform(-.35,.35),r.uniform(2.6,4.1),l/m+1.6,yaw+r.uniform(-9,9)))
        q+=[(*rect(b)[:2],b['Size'][0]*.72,b['Size'][2]*.8,b['Yaw']) for b in PADS if b['Tone']=='Path' and abs(floor(b['Position'][0],b['Position'][2])-y)<.05];top=max([y+.15]+[tops(b)+.03 for b in PADS if b['Tone']=='Path' and abs(floor(b['Position'][0],b['Position'][2])-y)<.05])
        sheet(ks('Trail'),'Soil',[rough(L,r,-.2,.45,2.8) for L in merged(q,.0,1.2) if len(L)>3],top-.6,top,.1)
def cairn():   # alas Beacon: lempeng batu tak seragam di atas tapak batu kasar
    b=next(b for b in PADS if b['Tone']=='RockLight');W,X,Z_,w,h,d=frame(b);k=ks('Base');r=k.r;n=4;y0=7.5
    c=[[-w/2]+[-w/2+w*(i+r.uniform(-.17,.17))/3 for i in(1,2)]+[w/2] for _ in range(n)];z=-d/2
    for j in range(n):
        D=d/n
        for a,q in zip(c[j],c[j][1:]):
            e=r.uniform(-.03,.05);flag(ks('BackLeft'),V((W(0,0,0).x+(a+q)/2,8.0+e/2,W(0,0,0).z+z+D/2)),r.uniform(-1.2,1.2),((q-a)/2-.09,.46+e/2,D/2-.09),r.choice(('Rock','Rock','RockDark')),.17)
        z+=D
    for i in range(11):   # batu ganjal di tepi alas
        a=i*.571+r.uniform(-.15,.15);m=1/max(abs(math.cos(a)),abs(math.sin(a)));p=V((-7+math.cos(a)*m*8.5,7.3,math.sin(a)*m*8.5));cobble(ks('BackLeft'),p,r.uniform(.7,1.3),r.uniform(.55,.85),r,r.choice(('Rock','RockDark')))
# ---------- barang kecil (<= 0,95 stud: dilangkahi, tanpa kolisi) ----------
def rolled(k,c,A,L,R_=.42):   # kasur gulung / kain tergulung bertali
    c=V(c);A=V(A).normalized();tube(k,[c-A*L/2+UP*R_,c+UP*R_*1.02,c+A*L/2+UP*R_],[R_*.94,R_,R_*.92],8,'Canvas',5,CREAM)
    for e in(-.28,.28):tube(k,[c+A*L*e-A*.09+UP*R_,c+A*L*e+A*.09+UP*R_],[R_*1.0+.1]*2,8,'Bark',5)
def coil(k,c,R_=.85,n=3):   # gulungan tali
    for i in range(n):
        q=R_-(.16 if i%2 else 0);tube(k,[V(c)+V((math.cos(a*.6283)*q,.14+.24*i,math.sin(a*.6283)*q)) for a in range(11)],[.15]*11,5,'Canvas',cap=False,band=CREAM)
def sack(k,c,s,yaw):   # karung kain duduk
    c=V(c);R=rot(yaw);n=8;P=[]
    for f,y in((.72,0),(1.0,.22),(.92,.52),(.5,.78),(.2,.86),(.34,1.02)):P.append([c+R@V((math.cos(a*.7854)*s*f*.62,y*s*.86,math.sin(a*.7854)*s*f*.5)) for a in range(n)])
    for A,B in zip(P,P[1:]):
        for i in range(n):j=(i+1)%n;F=[A[i],A[j],B[j],B[i]];k.face('Canvas',F,[cuv(CREAM,i*.4,.2+.5*(p.y-c.y)/s) for p in F],sum(F,V())/4-c-UP*s*.4,True)
    k.face('Canvas',P[-1],[cuv(CREAM,i*.2,.4) for i in range(n)],UP);k.face('Canvas',P[0],[cuv(CREAM,i*.2,.4) for i in range(n)],-UP)
def smallbox(k,c,yaw,w,h,d,lid=True):   # peti pelaut kecil
    R=rot(yaw);X,Z_=R@V((1,0,0)),R@V((0,0,1));c=V(c);k.box(c+UP*h*.42,X,Z_,w,d,h*.84,2,'Hull',ch=.06);k.box(c+UP*h*.93,X,Z_,w+.2,d+.2,h*.17,5,'Hull',ch=.05)
    for e in(-.3,.3):k.box(c+X*w*e+UP*h*.52,UP,X,h*1.06,.26,d+.42,IRON,'Metal')
def split_log(k,c,A,L,R_,turn):   # kayu belah: penampang seperempat lingkaran
    A=V(A).normalized();S=A.cross(UP).normalized();u=S*math.cos(turn)+UP*math.sin(turn);v=A.cross(u);C=[V((0,0,0))]+[u*math.cos(q)*R_+v*math.sin(q)*R_ for q in(0,.8,1.57)];m=sum(C,V())/4;E=[[V(c)+A*e*L/2+p-m for p in C] for e in(-1,1)]
    for i in range(4):
        j=(i+1)%4;g='Bark' if i in(1,2) else 'Wood';F=[E[0][i],E[0][j],E[1][j],E[1][i]];o=(C[i]+C[j])/2-m;k.face(g,F,[(0,0),(.12,0),(.12,L/5),(0,L/5)] if g=='Bark' else [k.uv('Wood',0,.1,3),k.uv('Wood',0,.8,3),k.uv('Wood',L,.8,3),k.uv('Wood',L,.1,3)],o)
    for e,s in((0,-1),(1,1)):k.face('Wood',E[e],[k.uv('Wood',p.x*.3,.4+.2*i,3) for i,p in enumerate(E[e])],A*s)
def woodpile(k,c,yaw,n,L=2.0):   # tumpukan kayu bakar rendah
    R=rot(yaw);X,Z_=R@V((1,0,0)),R@V((0,0,1));c=V(c);r=k.r
    for e in(-.62,.62):k.beam(c+Z_*e-X*n*.4+UP*.1,c+Z_*e+X*n*.4+UP*.1,.26,.22,6,'Wood')
    for j in range(2):
        for i in range(n-j):split_log(k,c+X*((i-(n-j-1)/2)*.74)+UP*(.42+.42*j)+Z_*r.uniform(-.14,.14),Z_+X*r.uniform(-.05,.05),L*r.uniform(.9,1.08),.52,r.uniform(0,6.28))
def hatchet(k,p,d,A):   # kapak tangan tertancap: p = mata kapak, d = arah gagang
    d=V(d).normalized();A=V(A).normalized();k.beam(p,p+d*1.9,.13,.17,2,'Wood');k.box(p+d*.12-UP*.12,A,d,.75,.62,.2,IRON,'Metal',taper=.6)
def beacon_story():   # bukti dua pelaut menyalakan suar: kayu bakar, tunggul landasan, kapak, ranting, kain tanda SOS di batu puncak
    k=ks('Signal');r=k.r;y=7.52
    woodpile(k,(-17.6,y,5.2),82,6);woodpile(k,(2.6,y,-9.8),12,4)
    s=V((-15.2,y,10.3));tube(k,[s-UP*.2,s+UP*.3,s+UP*.82],[.98,.86,.8],9,'Bark',5,wob=.05);hatchet(k,s+UP*.84+V((.1,0,.1)),(.5,.75,.2),(1,0,.1))
    for x,z,a in((-12.6,11.4,.4),(-17.0,12.6,1.9),(-13.4,8.7,2.6),(.2,-11.9,.9),(5.4,-8.2,2.2),(-17.7,1.0,.1)):split_log(k,(x,y+.2,z),(math.cos(a),0,math.sin(a)),1.8,.5,r.uniform(0,6))
    for i in range(7):   # serutan & ranting penyala
        x,z=-15.2+r.uniform(-2.4,2.4),10.2+r.uniform(-2,2);a=r.uniform(0,3);k.box((x,y+.03,z),(math.cos(a),0,math.sin(a)),UP,r.uniform(.5,.9),.14,.2,3,'Wood')
    b=min(named('Peak'),key=lambda b:math.dist((b['Position'][0],b['Position'][2]),(-20,-12)));o=V(b['Position']);o.y=0;R=rot(b['Yaw']);f=R@V((1,0,0))*3.3+R@V((0,0,1))*3.3
    p=o+f;t=(R@V((-1,0,.2))).normalized();T_=p+V((-.5,24.6,-.4));tube(k,[p+UP*7,p.lerp(T_,.62)+UP*2,T_],[.36,.3,.2],7,'Bark',5)   # tiang pinus disandarkan ke batu
    S=(R@V((1,0,1))).normalized();c=p.lerp(T_,.93);k.beam(c-S*2.9,c+S*2.9,.3,.3,3,'Wood');lash(k,c,UP,.42,2);n=5;N=S.cross(UP).normalized();B=[r.uniform(.2,1.4) if i%2 else r.uniform(0,.5) for i in range(n+1)]
    for i in range(n):
        u0,u1=-2.6+5.2*i/n,-2.6+5.2*(i+1)/n;g=lambda u,y_:c+S*u*(1-.05*y_/5)-UP*(y_+.12)+N*(.26*math.sin(u*1.5+.8)*(.3+y_/6))
        for a,q,e0,e1 in((0,2.7,0,0),(2.7,5.6,B[i],B[i+1])):F=[g(u0,a),g(u1,a),g(u1,q-e1),g(u0,q-e0)];flat(k,F,CREAM,N,[cuv(CREAM,u0+3,.08+.13*a),cuv(CREAM,u1+3,.08+.13*a),cuv(CREAM,u1+3,.08+.13*q),cuv(CREAM,u0+3,.08+.13*q)])
# ---------- kemah ----------
def tent():   # tenda darurat: tiang pinus & galah kapal diikat tali, atap layar bekas
    q=roofs('ShedRoof')[0];o,X,Z_,hx,hz,ye,yr=q;P=[b for b in named('Post') if b['Size'][0]>1.5];k=ks('Tent');r=k.r;at=lambda x,y,z:o+X*x+Z_*z+UP*y;slope(k,o,X,Z_,hx,hz,ye,yr,'cloth')
    for b in P:
        p=V((b['Position'][0],0,b['Position'][2]));sx=1 if (p-o).dot(X)>0 else -1;tube(k,[p-UP*.6,p+UP*.5,p+UP*4.5,p+UP*(ye+1.1)],[1.12,.98,.9,.8],9,'Bark',8,wob=.04)
        for i in range(4):a=i*1.57+r.uniform(-.4,.4);cobble(ks(area(p)),p+V((math.cos(a)*1.25,-.1,math.sin(a)*1.25)),r.uniform(.4,.6),r.uniform(.45,.7),r,r.choice(('Rock','RockDark')))
        lash(k,p+UP*(ye-.35),UP,.98,3)
    for s in(-1,1):tube(k,[at(-hx-.5,ye+.45,s*(hz-1.6)),at(0,ye+.35,s*(hz-1.6)),at(hx+.4,ye+.5,s*(hz-1.6))],[.42,.5,.4],8,'Bark',5)
    tube(k,[at(-hx-1.3,yr-.35,0),at(0,yr-.45,0),at(hx+1.1,yr-.3,0)],[.4,.5,.36],8,'Bark',5)
    for x in(-hx+2.35,hx-2.35):
        tube(k,[at(x,ye+1.15,-hz+.9),at(x,ye+1.15,hz-.9)],[.4,.36],8,'Bark',5);tube(k,[at(x,ye+1.1,0),at(x,yr-.4,0)],[.36,.32],7,'Bark',5);lash(k,at(x,yr-.85,0),UP,.46,2)
    lantern(k,at(-2.6,yr-3.6,0));rope(k,at(-2.6,yr-.8,0),at(-2.6,yr-1.95,0),0,.09)
    tube(k,[at(-hx+1.2,ye-.35,-hz+1.45)]+[at(-hx+2+13*i/5,ye-.42-.12*(i%2),-hz+1.45) for i in range(6)]+[at(hx-1.2,ye-.35,-hz+1.45)],[.2]+[.46,.4,.48,.42,.47,.4]+[.2],7,'Canvas',5,CREAM)   # tirai tergulung di talang utara
    for x in(-5,0,5):lash(k,at(x,ye-.42,-hz+1.45),X,.56,1)
    for x,z in((3.6,-3.3),(3.4,2.9)):   # dua alas tidur
        k.box(at(x,.1,z),X,Z_,6.6,2.7,.3,CREAM,'Canvas',ch=.08);k.box(at(x+2.5,.36,z),Z_,X,2.0,1.1,.42,CREAM,'Canvas',ch=.14);k.box(at(x-1.3,.32,z),(X+Z_*.04),Z_,3.4,2.95,.26,BLUE,'Canvas',ch=.09)
    smallbox(k,at(-.9,.02,-3.9),b0('Post')+4,1.8,.88,1.2);rolled(k,at(-4.6,.02,3.7),X*.95+Z_*.2,2.6);sack(k,at(-5.4,.0,-2.2),1.0,20);coil(k,at(-1.0,.02,4.0),.7,2)
    for sx in(-1,1):   # tali pancang
        for sz in(-1,1):p=at(sx*6.65,0,sz*4.4);e=p+X*sx*1.5+Z_*sz*1.0;rope(k,at(sx*(hx-1.1),ye+.7,sz*(hz-1.6)),e+UP*.2,.1,.09);k.beam(e-UP*.4,e+UP*.55+X*sx*.2,.22,.22,5,'Wood')
def b0(n):return next(b for b in BL if b['Name']==n)['Yaw']
def fire():
    b=named('CampFire')[0];o=V(b['Position']);k=ks('Fire');r=k.r
    for i in range(10):a=i*.6283+r.uniform(-.08,.08);cobble(ks(area(o)),o+V((math.cos(a)*2.25,.1,math.sin(a)*2.25)),r.uniform(.55,.8),r.uniform(.6,.85),r,r.choice(('Rock','RockDark')))
    k.lathe(tuple(o),[(1.9,.42),(1.2,.62),(0,.74)],9,IRON,'Metal',False)   # abu gelap
    for i in range(5):a=i*1.257+.3;d=V((math.cos(a),0,math.sin(a)));tube(k,[o+d*1.55+UP*.62,o-d*.15+UP*1.5],[.25,.17],6,'Bark',4)
    LAMPS.append(o+UP*2.4)
    p=o+V((2.0,.72,1.7));k.lathe(tuple(p),[(0,0),(.52,.05),(.62,.4),(.5,.72),(.56,.76),(.3,.78),(0,.86)],9,IRON,'Metal',True)   # cerek di batu tepi
    for x,z,yaw,L in((62.6,3.6,62,4.2),(55.6,12.6,172,4.0)):   # batang duduk
        c=V((x,.0,z));A=rot(yaw)@V((1,0,0));tube(k,[c+A*(-L/2+L*i/4)+UP*(.36+.03*math.sin(i*2)) for i in range(5)],[.58,.53,.5,.53,.56],8,'Bark',6,wob=.05)
    woodpile(k,(52.4,.0,1.4),20,4,1.8)
def stores():
    A,B=sorted(named('Crates'),key=lambda b:b['Position'][2])
    for b,open_ in((A,False),(B,True)):
        W,X,Z_,w,h,d=frame(b);k=ks('Stores');r=k.r;g=.5
        def crate_(c,X,Z_,a,t,e,open_=False,band=1):
            n=3;k.box(c,X,Z_,a-.5,e-.5,t-.5,band,'Hull',ch=.04) if not open_ else k.box(c-UP*.55,X,Z_,a-.5,e-.5,t-1.6,band,'Hull',ch=.04)
            for s in(-1,1):
                for i in range(n):y=(i-(n-1)/2)*t/n;k.box(c+UP*y+Z_*s*(e/2-.16),X,UP,a-.04,t/n-.07,.3+.05*(i%2),r.choice((0,1,2,2)),'Hull',ch=.05);k.box(c+UP*y+X*s*(a/2-.16),Z_,UP,e-.68,t/n-.07,.3+.05*(i%2),r.choice((0,1,2,2)),'Hull',ch=.05)
                for m in(-1,1):k.box(c+Z_*s*(e/2+.08)+X*m*(a/2-.42),UP,X,t,.62,.26,5,'Wood',ch=.05);k.box(c+X*s*(a/2+.08)+Z_*m*(e/2-.42),UP,Z_,t,.62,.26,5,'Wood',ch=.05)
            if not open_:
                for i in range(3):k.box(c+UP*(t/2+.1)+Z_*(i-1)*e/3,X,Z_,a+.1,e/3-.06,.26,r.choice((0,1,2)),'Hull',ch=.05)
        if not open_:   # peti siap angkut: bertumpuk, diikat tali, tertutup terpal
            t=4.2;crate_(W(0,g+t/2,0),X,Z_,w,t,d,band=2);Q=rot(b['Yaw']-7);crate_(W(0,g+t+.24+1.95,0),Q@V((1,0,0)),Q@V((0,0,1)),w-.9,3.9,d-.9)
            for s in(-1,1):   # tali pengikat melilit peti atas
                X2,Z2=Q@V((1,0,0)),Q@V((0,0,1));c=W(0,g+t+.24+1.95,0);H=2.2;Y=[c+X2*s*1.0+Z2*z+UP*y for z,y in((-2.4,-1.95),(-2.4,H),(2.4,H),(2.4,-1.95))]
                for p,q in zip(Y,Y[1:]):k.beam(p,q,.14,.13,CREAM,'Canvas',w=X2)
        else:   # peti yang sedang dikemas: atasnya terbuka, layar terlipat & tali menyembul; tutupnya bersandar
            t=4.0;crate_(W(0,g+t/2,0),X,Z_,w,t,d,band=1);c=W(-w*.14,g+t+.24+1.7,0);crate_(c,X,Z_,w-1.6,3.4,d-.5,True,2)
            for i,(x,z,yy) in enumerate(((-1.0,.5,.35),(.5,-.7,.5),(.9,.8,.2))):k.box(c+X*x+Z_*z+UP*(1.35+yy),(X+Z_*.15*(i-1)),Z_,1.9,1.5,.8,CREAM,'Canvas',ch=.16)
            tube(k,[c+X*-.3+UP*1.2-Z_*1.0,c+X*-.5+UP*2.9-Z_*1.3],[.2,.2],6,'Bark',5)
            f=1 if (V((57,0,7))-W(0,0,0)).dot(-Z_)>0 else -1;e_=(d-.5)/2;Q=[(0,1.3),(e_*.6,2.15),(e_+.1,1.92),(e_+.34,.9),(e_+.3,-.35),(e_+.42,-1.3)];wd=[1.0,1.05,1.1,1.15,1.1,.9]   # layar menjuntai keluar dari peti, menghadap api
            for i in range(5):F=[c-X*wd[i]-Z_*f*Q[i][0]+UP*Q[i][1],c+X*wd[i]-Z_*f*Q[i][0]+UP*Q[i][1],c+X*wd[i+1]-Z_*f*Q[i+1][0]+UP*Q[i+1][1],c-X*wd[i+1]*(.8 if i==4 else 1)-Z_*f*Q[i+1][0]+UP*(Q[i+1][1]-(.5 if i==4 else 0))];N=(F[1]-F[0]).cross(F[3]-F[0]).normalized();flat(k,F,CREAM,N,[cuv(CREAM,0,.1+.13*i),cuv(CREAM,2,.1+.13*i),cuv(CREAM,2,.23+.13*i),cuv(CREAM,0,.23+.13*i)])
            L_=W(w/2-.75,g+t+.24+1.55,0);k.box(L_,(UP+X*-.12),Z_,3.2,d-1.2,.3,2,'Hull',ch=.05);[k.box(L_+Z_*z+X*.24,(UP+X*-.12),Z_,2.9,.5,.24,5,'Wood') for z in(-1.1,1.1)]
    k=ks('Stores')
    c=V((B['Position'][0],0,B['Position'][2]))   # barang yang belum masuk peti, di sisi dalam
    sack(k,c+V((4.7,0,-1.2)),1.05,10);sack(k,c+V((5.6,0,.4)),.95,70);smallbox(k,c+V((-4.6,0,-1.0)),28,2.0,.9,1.3);rolled(k,c+V((-4.2,0,1.6)),(1,0,.4),2.4)
    c=V((A['Position'][0],0,A['Position'][2]));coil(k,c+V((-.4,0,4.0)),.85,3);k.box(c+V((-3.9,.32,-.6)),(.2,0,1),UP,2.6,.6,1.4,CREAM,'Canvas',ch=.14)
def landing():   # papan pendaratan dari kayu bangkai: papan tak sama panjang, tiang pinus di laut
    b=named('Dock')[0];W,X,Z_,w,h,d=frame(b);k=ks('Landing');r=k.r;n=15;x=-w/2;T=h
    cut=[-w/2+w*(i+(r.uniform(-.12,.12) if 0<i<n else 0))/n for i in range(n+1)]
    for i,(a,c) in enumerate(zip(cut,cut[1:])):
        e=r.uniform(-.35,.45);k.box(W((a+c)/2,T-.2+.03*(i%2),r.uniform(-.2,.2)),(Z_+X*r.uniform(-.012,.012)),X,d+e,c-a-.1,.44,r.choice((0,1,2,2,5)),'Hull',ch=.08)
    for s in(-1,1):k.beam(W(-w/2+.3,T-.95,s*2.3),W(w/2-.3,T-.95,s*2.3),.9,1.0,6,'Wood',ch=.12)
    P=[b for b in named('Post') if b['Size'][0]<1.5]
    for q in P:
        p=V((q['Position'][0],0,q['Position'][2]));t=tops(q);k.pile(p.x,p.z,t,-15,1.12);[k.box(p+UP*(t-.95+.27*i),(1,0,0),(0,0,1),1.36+.06*(i%2),1.36+.06*(i%2),.22,CREAM,'Canvas',ch=.09) for i in range(3)]
    for x_ in sorted({q['Position'][0] for q in P}):k.beam((x_+.0,-1.95,9.7),(x_,-1.95,18.3),.8,.9,5,'Wood',ch=.1)
    L=max(P,key=lambda q:(q['Position'][0],q['Position'][2]));p=V((L['Position'][0],tops(L)+1.0,L['Position'][2]));lantern(k,p)
    coil(k,(87.6,-.28,12.3),.8,3);q=V((90,0,10.8));rope(k,q+UP*.35+X*.5,V((97.5,-4.6,8.6)),.6,.12)   # tali tambat ke arah kapal
    k.box((72.6,-.1,16.6),(1,0,.15),UP,3.4,.3,.9,2,'Hull',ch=.05)
# ---------- pantai & kaki undakan ----------
def fallen(k,x,z,y,a,L,R_):   # batang rebah rendah (<= 0,95 stud) dengan pangkal dahan
    A=V((math.cos(a),0,math.sin(a)));S=A.cross(UP);c=V((x,y+R_*.5,z));tube(k,[c-A*L/2,c-A*L*.15+UP*.05+S*.12,c+A*L*.2,c+A*L/2+UP*.04],[R_,R_*.92,R_*.82,R_*.55],8,'Bark',6,wob=.06)
    for t,s in((.1,1),(-.22,-1)):tube(k,[c+A*L*t,c+A*L*(t+.12)+S*s*R_*2.2+UP*.05],[R_*.42,R_*.24],5,'Bark',4)
def shorebits():
    k=ks('Drift');r=random.Random(12)
    for x,z,a,L,R_ in((-72,1,1.2,5.5,.46),(30,-55,.3,5,.44),(58,40,1.9,5,.46),(66,-24,2.3,4.6,.42),(-52,-30,2.4,5,.44),(-34,54,.5,4.6,.44),(16,-52.5,1.1,5.4,.48),(-1.5,54.6,2.9,4.6,.44),(-61.5,3.4,1.5,5,.46)):
        y=floor(x,z);d=min(math.dist((x,z),q) for q in SPOTS);bad=y<-1.5 or d<3.2 or any(within(q,x+math.cos(a)*e,z+math.sin(a)*e,.8) for q in BL if q.get('Shape') for e in(-L/2,0,L/2)) or min(floor(x+math.cos(a)*e,z+math.sin(a)*e) for e in(-L/2,L/2))<y-.1
        if bad:print('DRIFT salah tempat',x,z,round(y,1),round(d,1));continue
        fallen(k,x,z,y,a,L,R_)
    for x,z,n in((70,-10,3),(-20,-58,3),(-66,30,3),(24,58,2)):   # papan hanyut
        for i in range(n):
            a=r.uniform(0,3.1);px,pz=x+r.uniform(-2.5,2.5),z+r.uniform(-2.5,2.5);y=floor(px,pz)
            if y<-1.5 or min(floor(px+math.cos(a)*e,pz+math.sin(a)*e) for e in(-2,2))<y-.1 or any(within(q,px,pz,2.2) for q in BL if q.get('Shape')):continue
            A=V((math.cos(a),0,math.sin(a)));k.box(V((px,y+.1+.16*i,pz)),A,A.cross(UP),r.uniform(2.6,4.4),r.uniform(.7,1.1),.36,r.choice((0,1,5,6)),'Hull',ch=.05)
FINISH+=[timed(f) for f in(shoreline,ground,cairn,beacon_story,tent,fire,stores,landing,shorebits,lawns,lampout)]
def lampshow():
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=1500;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.2);bpy.context.scene.collection.objects.link(o)
