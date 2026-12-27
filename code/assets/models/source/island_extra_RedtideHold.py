# Bentuk khas Redtide Hold (tema Hutan Berkabut): markas Raiders, SATU kastel besar "Dua Menara & Jembatan". Dijalankan island_model.py. Kit: town_kit.py.
# Cara: semua balok dinding/lantai yang tegak lurus digabung jadi SATU kulit (shell) tepat di permukaan kolisinya, lalu tiap bagian diberi ciri sendiri:
#   menara barat = kaki batu, dua lantai atas rangka kayu berplester, atap genteng marun; menara timur = batu, buritan kapal di ruang peta, galeri papan di loteng meriam,
#   atap sirap hitam; tiga jembatan (batu ditambal, beratap, langit); empat menara meriam berbeda. Tanpa tekstur baru.
# Kontrak mesh yang digerakkan script: MainGate, PosternGate (tertutup), CannonTowerA-D (badan atas; kakinya diam), TowerGunA1..D2.
CELL=(62,50);HOLLOW=NOPATH=True
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand'),('Signal','Cloth'),('Stone','FortMossStone'),('StoneDark','FortMossStone'),('StonePale','FortMossStone'),('Inner','FortStone'),('Paving','FortMossPaving'),('Plaster','Plaster'),('Roof','RoofTile'),('Shake','RoofTile')):tex_(n_,g_)
EXTRA_SCALE.update(Soil=12.,Stone=17.,StoneDark=21.,StonePale=14.,Inner=17.,Paving=17.,Plaster=13.,Roof=11.,Shake=11.,Hull=30.)
TINT=dict(THEMES['T1_MossyHollow']['tint'],Stone=(.90,.94,.96),StoneDark=(.70,.74,.77),StonePale=(1.,1.,1.),Inner=(.55,.60,.66),Paving=(.88,.90,.90),Plaster=(.66,.64,.56),Roof=(.50,.47,.50),Shake=(.42,.62,.66),Wood=(.50,.49,.50),Hull=(.62,.59,.56),Canvas=(.70,.70,.68),Soil=(.46,.40,.33),Metal=(.52,.54,.58))
THEMES[ID]=dict(THEMES['T1_MossyHollow'],tint=TINT)
RIM=99.;CLIFF_FROM=99.;CLIFF_BUDGET=9000;CLIFF_VOXEL=1.;CLIFF_SEED=23;VINES=()
exec(open(f'{AV[1]}/town_kit.py',encoding='utf8').read())
SPECIAL['Peak']=lambda k,b:_peak(k,dict(b,Name='Peak2') if abs(b['Position'][0]-154.2)<.1 or abs(b['Position'][0]+151.2)<.1 else b)   # nama lain = pahatan lain (yang pertama tepat di batas / kakinya menonjol)
MINE=('FortWall','FortBase','FortUpper','FortRoof','UpperDeck','UpperRamp','UpperPost','UpperProp','GateFrame','GateHold','Watchtower','Cannon','Cage','Bunks','Crates','LogPile','Post','ShedRoof','Flag','Lantern','Dock')
HIDDEN_EXTRA|=set(MINE)
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
_terr=SPECIAL['Terrace'];SPECIAL['Terrace']=lambda k,b:_terr(k,b) if tops(b)<9 else None
XA,ZA=V((1,0,0)),V((0,0,1));WK,EK=(-93,-27,-28,62),(30,94,-20,62);LV=(4,24,44,64,84,104,124,144)
lo_=lambda b:tuple(b['Position'][i]-(b['Size'][i]/2 if i!=1 else 0) for i in range(3))
hi_=lambda b:tuple(b['Position'][i]+(b['Size'][i]/2 if i!=1 else b['Size'][1]) for i in range(3))
at_=lambda x,y,z:V((x,y,z))
W0=lambda x,y,z:V((x,y,z))
def wat(c,X,Z_):c=V(c);return lambda x,y,z:c+X*x+UP*y+Z_*z
SIDES=((-ZA,XA),(XA,ZA),(ZA,XA),(-XA,ZA))   # (luar, sepanjang)
ROOMS=[((-93,4,-28),(-27,143,62)),((30,4,-20),(94,102,62)),((-80,4,62),(80,45.2,102)),((-112,4,-18),(-95,20.4,44)),((96,4,-18),(112,18,30))]
inroom=lambda p:any(all(a[i]<p[i]<b[i] for i in range(3)) for a,b in ROOMS)
is_bridge=lambda b:b['Name'] in('UpperDeck','FortUpper') and lo_(b)[0]>-27.3 and hi_(b)[0]<30.3 and b['Position'][2]<57 and b['Position'][1]>20
is_pane=lambda b:b['Name']=='FortUpper' and b.get('Tone')=='HullDark'
is_turret=lambda b:b['Name']=='FortWall' and b['Size'][0]==13 and b['Size'][2]==13
# ---------- kulit utuh ----------
def planks_flat(k,x0,x1,z0,z1,y,up,alongx,bands,step=2.6,run=15.,shift=0):   # papan datar: garisnya mengikuti kisi dunia supaya menyambung antar-petak
    a0,a1,b0,b1=(x0,x1,z0,z1) if alongx else (z0,z1,x0,x1);i=math.floor(b0/step)
    while i*step<b1-1e-4:
        v0,v1=max(b0,i*step),min(b1,(i+1)*step);off=((i*7)%5)*3.1+shift;j=math.floor((a0-off)/run)
        while j*run+off<a1-1e-4:
            u0,u1=max(a0,j*run+off),min(a1,(j+1)*run+off);band=bands[(i*3+j*5)%len(bands)]
            if u1-u0>1e-3 and v1-v0>1e-3:
                P=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)];f=lambda v:.04+.92*(v/step-i)
                k.face('Hull',[V((u,y,v)) if alongx else V((v,y,u)) for u,v in P],[k.uv('Hull',u+i*3.7,f(v),band) for u,v in P],UP*(1 if up else -1))
            j+=1
        i+=1
def cutrect(L,r):   # daftar persegi dikurangi satu persegi
    out=[]
    for a in L:
        u0,u1,v0,v1=max(a[0],r[0]),min(a[1],r[1]),max(a[2],r[2]),min(a[3],r[3])
        if u1-u0<1e-5 or v1-v0<1e-5:out.append(a);continue
        if v0>a[2]+1e-5:out.append((a[0],a[1],a[2],v0))
        if v1<a[3]-1e-5:out.append((a[0],a[1],v1,a[3]))
        if u0>a[0]+1e-5:out.append((a[0],u0,v0,v1))
        if u1<a[1]-1e-5:out.append((u1,a[1],v0,v1))
    return out
def shell():
    import numpy as np
    S=[b for b in BL if (b['Name'] in('FortBase','FortWall','FortUpper','GateFrame','UpperDeck') or b['Name']=='FortRoof' and not b.get('Shape') or b['Name']=='Terrace' and tops(b)>9) and not is_bridge(b) and not is_pane(b)]
    lo,hi=[lo_(b) for b in S],[hi_(b) for b in S];wall=lambda b:b['Name'] in('FortWall','FortBase','FortUpper','GateFrame');G=[]
    for i,p in enumerate(S):   # denah menyisakan celah tipis (0,2-0,85 stud) antar-dinding: diisi di mesh, tampak hitam bila dibiarkan
        for j,q in enumerate(S):
            if not(wall(p) and wall(q)):continue
            for a in range(3):   # juga celah tegak di samping menara kecil
                if .001<lo[j][a]-hi[i][a]<1:
                    A0=[max(lo[i][e],lo[j][e]) for e in range(3)];A1=[min(hi[i][e],hi[j][e]) for e in range(3)];A0[a],A1[a]=hi[i][a],lo[j][a]
                    if all(A1[e]-A0[e]>.3 for e in range(3) if e!=a):G.append((q,tuple(A0),tuple(A1)))
    S+=[g[0] for g in G];lo,hi=np.array(lo+[g[1] for g in G]),np.array(hi+[g[2] for g in G]);n=0;print('CELAH diisi',len(G))
    for q,b in enumerate(S):
        for a in range(3):
            u,v=[(2,1),(0,2),(0,1)][a]
            for s in(-1,1):
                p=(hi if s>0 else lo)[q,a];L=[(lo[q,u],hi[q,u],lo[q,v],hi[q,v])]
                if a!=1:L=[(r[0],r[1],max(r[2],3.9),r[3]) for r in L if r[3]>3.9]
                elif p<4:continue
                hit=(lo[:,u]<hi[q,u]-1e-5)&(hi[:,u]>lo[q,u]+1e-5)&(lo[:,v]<hi[q,v]-1e-5)&(hi[:,v]>lo[q,v]+1e-5);t=p+s*1e-3
                cov=hit&(lo[:,a]<t)&(hi[:,a]>t);same=hit&(np.abs((hi if s>0 else lo)[:,a]-p)<1e-4)&(np.arange(len(S))<q)
                for j in np.nonzero(cov|same)[0]:
                    if j!=q:L=cutrect(L,(lo[j,u],hi[j,u],lo[j,v],hi[j,v]))
                    if not L:break
                for r in L:n+=1;emit(b,a,s,p,u,v,r)
    print('KULIT',len(S),'balok',n,'petak')
FLOORB=(7,6,7,7,6,7);CEILB=(5,6,5,7)
def emit(b,a,s,p,u,v,r):
    c=[0,0,0];c[a]=p;c[u]=(r[0]+r[1])/2;c[v]=(r[2]+r[3])/2;out=[0,0,0];out[a]=s;out=V(out);C=V(c);n,t=b['Name'],b.get('Tone');q=C+out*.6;ins=inroom(q);k=ks('TrailFort'+area(C))
    if n=='UpperDeck' and t=='Hull' and a==1:
        east=C.x>28 and C.z<63;hall=C.z>62;planks_flat(k,r[0],r[1],r[2],r[3],p,s>0,(not east) if s>0 else (east or hall),FLOORB if s>0 else CEILB,2.6 if s>0 else 3.1);return
    wood=t=='HullDark' or t=='Hull'
    if wood:
        if a==1:planks_flat(k,r[0],r[1],r[2],r[3],p,s>0,True,CEILB);return
        P=[(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])];Q=[]
        for i,j in P:w=[0,0,0];w[a]=p;w[u]=i;w[v]=j;Q.append(V(w))
        hz=u if v==1 else v;h0=min(x.y for x in Q);H=max(max(x.y for x in Q)-h0,.1);k.face('Hull',Q,[k.uv('Hull',x[hz],.05+.9*(x.y-h0)/H,5) for x in Q],out);return
    if n=='UpperDeck' and a==1 and s<0:planks_flat(k,r[0],r[1],r[2],r[3],p,False,True,CEILB,3.1);return
    if n=='UpperDeck':g='Paving'
    elif n=='Terrace':g='Paving' if a==1 else 'StoneDark'
    elif ins and not(a==1 and s>0 and p>40):g='Inner'
    elif is_turret(b):g='StonePale' if C.x<0 else 'Stone'
    elif t=='RockDark':g='StoneDark'
    elif b['Name']=='FortWall' and b['Position'][0]<0 and abs(C.x)>100:g='Stone'
    elif C.x<-24 and p<=143 and 104.5<C.y<143.2 and WK[2]-3<C.z<WK[3]+3:g='Plaster'
    elif C.y<24 and (WK[0]-3<C.x<WK[1]+3 or EK[0]-3<C.x<EK[1]+3) and -31<C.z<65:g='StoneDark'
    else:g='Stone'
    P=[(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])];Q=[]
    for i,j in P:w=[0,0,0];w[a]=p;w[u]=i;w[v]=j;Q.append(V(w))
    quad(k,g,Q,out)
def floor4():   # halaman, jurang, dan lantai 1 = satu hamparan batu
    b=next(b for b in named('Terrace') if tops(b)<9);sheet(ks('Lawn4'),'Paving',merged([rect(b)],.12),2.6,4.02,.24)
def stairs(k,b):   # tangga batu di atas baji kolisi: tiap anak tangga memotong lereng di tengahnya
    W,X,Z_,w,h,d=frame(b);n=round(h);H=h/n;D=d/n;P=[(-d/2,0)];g='Inner' if inroom(W(0,h/2,0)) else 'StonePale'
    for i in range(n):
        z0,z1,y=-d/2+D*i,-d/2+D*(i+1),H*(i+.5);P+=[(z0,y),(z1,y)]
        quad(k,'Paving',[W(-w/2,y,z0),W(w/2,y,z0),W(w/2,y,z1),W(-w/2,y,z1)],UP);y0=y-(H if i else H/2);quad(k,g,[W(-w/2,y0,z0),W(w/2,y0,z0),W(w/2,y,z0),W(-w/2,y,z0)],-Z_)
    P+=[(d/2,0)];s=SCALE[g]
    for e in(-1,1):k.face(g,[W(e*w/2,y,z) for z,y in P],[(z/s,y/s) for z,y in P],X*e)
    if inroom(W(0,h/2,0)):
        quad(k,g,[W(-w/2,0,d/2+.12),W(w/2,0,d/2+.12),W(w/2,h-H/2,d/2+.12),W(-w/2,h-H/2,d/2+.12)],Z_);quad(k,'Paving',[W(-w/2,h-H/2,d/2),W(w/2,h-H/2,d/2),W(w/2,h-H/2,d/2+.12),W(-w/2,h-H/2,d/2+.12)],UP)
        for e in(-1,1):quad(k,g,[W(e*w/2,0,d/2),W(e*w/2,0,d/2+.12),W(e*w/2,h-H/2,d/2+.12),W(e*w/2,h-H/2,d/2)],X*e)
SPECIAL['Ramp']=lambda k,b:stairs(ks('Stairs'),b) if b.get('Tone')=='RockDark' else incline(k,b)
SPECIAL['UpperRamp']=lambda k,b:stairs(ks('Stairs'),b)
# ---------- alat ----------
def bx(k,c,a,w,L,W,T,band,g='Wood'):k.box(c,a,w,L,W,T,band,g,ch=.05)   # 12 segitiga
def poly(k,g,P,out,s=None):
    s=s or SCALE[g];n=V((0,0,0));P=[V(p) for p in P]
    for i in range(1,len(P)-1):n+=(P[i]-P[0]).cross(P[i+1]-P[0])
    n=n.normalized();u=UP.cross(n) if abs(n.y)<.9 else V((1,0,0));u=u.normalized();v=n.cross(u);v=-v if v.y<0 else v;k.face(g,P,[(p.dot(u)/s,p.dot(v)/s) for p in P],out)
def crack(k,c,A,N,pts,w0=1.1):   # retakan: jalur gelap yang meruncing di kedua ujungnya
    J=[pts[0]]
    for a,b in zip(pts,pts[1:]):J+=[((a[0]+b[0])/2+k.r.uniform(-.55,.55),(a[1]+b[1])/2+k.r.uniform(-.3,.3)),b]
    pts=J;w0*=.62;n=len(pts);P=[V(c)+A*x+UP*y+N*.13 for x,y in pts]
    L,R=[],[]
    for i,p in enumerate(P):
        d=(P[min(i+1,n-1)]-P[max(i-1,0)]).normalized();s=d.cross(N);w=w0*math.sin(math.pi*(i+.0)/(n-1))**.7*k.r.uniform(.75,1.15)/2;L.append(p-s*w);R.append(p+s*w)
    for i in range(n-1):
        F=[L[i],R[i],R[i+1],L[i+1]];F=[p for j,p in enumerate(F) if (p-F[j-1]).length>.02];k.face('Metal',F,[k.uv('Metal',.2*j,.3+.1*j,IRON) for j in range(len(F))],N)
def patch(k,c,A,N,w,h,n=4,tilt=.05,upright=False):   # tambalan papan lambung bekas
    r=k.r;c=V(c)
    for i in range(n):
        t=(i-(n-1)/2)*h/n;a=(A+UP*r.uniform(-tilt,tilt)).normalized();L=w*r.uniform(.82,1.08);p=c+UP*t+A*r.uniform(-.4,.4)+N*(.16+.12*(i%2))
        if upright:p=c+A*((i-(n-1)/2)*w/n)+UP*r.uniform(-.4,.4)+N*(.16+.12*(i%2));bx(k,p,UP+A*r.uniform(-tilt,tilt)*.5,A,h*r.uniform(.84,1.06),w/n-.12,.36,r.choice((5,6,7,0)),'Hull');continue
        bx(k,p,a,UP,L,h/n-.14,.36,r.choice((5,6,7,0,1)),'Hull')
    for s in(-1,1):bx(k,c+A*s*w*.33+N*.52,UP if not upright else UP,A,h*.92,.5,.24,5,'Wood') if not upright else bx(k,c+UP*s*h*.3+N*.52,A,UP,w*.95,.5,.24,5,'Wood')
def corbel(k,o,N,A,half,y,n,out=1.2,h=1.7,g='Rock',w=.62):   # batu penyangga berjajar
    for i in range(n):
        c=o+N*(half+out*.5)+A*((i-(n-1)/2)*(half*2-1.4)/max(n-1,1))+UP*y;c=V(c);Q=[c-N*out*.5+UP*h/2,c+N*out*.5+UP*h/2,c+N*out*.5+UP*h*.1,c-N*out*.5-UP*h/2]
        for s in(-1,1):poly(k,g,[p+A*s*w for p in Q],A*s)
        for a,b,d in((1,2,N),(2,3,N-UP)):quad(k,g,[Q[a]-A*w,Q[a]+A*w,Q[b]+A*w,Q[b]-A*w],d)
def shingle_spire(k,x,z,w,y,rise,g='Roof',n=7,bare=(),flare=.0,seed=0):   # limas: inti papan + baris sirap; bare = {(sisi, baris)} yang hilang
    o=V((x,y,z));r=k.r;core=[o+V((a*(w/2-.7),.1,c*(w/2-.7))) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];top=o+UP*(rise-.9)
    for i,(N,A) in enumerate((( -ZA,XA),(XA,ZA),(ZA,XA),(-XA,ZA))):F=[core[i],core[(i+1)%4],top];k.face('Hull',F,[k.uv('Hull',0,.1,5),k.uv('Hull',w,.1,5),k.uv('Hull',w/2,.9,5)],N+UP*.3)
    under=[o+V((a*w/2,-.12,c*w/2)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];k.face('Hull',under,[k.uv('Hull',p.x-x,.1+.8*((p.z-z)/w+.5),5) for p in under],-UP)
    R_=lambda t:w/2*(1-t);sg=((-1,-1),(1,-1),(1,1),(-1,1))
    for i in range(n):
        t0,t1=i/n,(i+1)/n;lift=.26;a,b=R_(t0)+lift,max(R_(t1)+.02,.06);y0,y1=y+rise*t0+(.02 if i else -.12),y+rise*t1+.05;u=((i*5+seed)%6)/6
        for j,(N,A) in enumerate(((-ZA,XA),(XA,ZA),(ZA,XA),(-XA,ZA))):
            if (j,i) in bare:continue
            p,q=sg[j],sg[(j+1)%4];F=[V((x+p[0]*a,y0,z+p[1]*a)),V((x+q[0]*a,y0,z+q[1]*a)),V((x+q[0]*b,y1,z+q[1]*b)),V((x+p[0]*b,y1,z+p[1]*b))];v0=.5*(i%2)
            k.face(g,F,[(u-a/11,v0+.02),(u+a/11,v0+.02),(u+b/11,v0+.48),(u-b/11,v0+.48)],N+UP*.4)
            c=a-lift-.05;G=[F[0],F[1],V((x+q[0]*c,y0+.02,z+q[1]*c)),V((x+p[0]*c,y0+.02,z+p[1]*c))];quad(k,g,G,-UP,11)
    return o+UP*rise
def finial(k,p,h=5.,ball=.55):
    k.beam(p-UP*1.4,p+UP*h,.42,.42,IRON,'Metal');k.lathe(tuple(p+UP*(h*.55)),[(0,-ball),(ball,0),(0,ball)],6,IRON,smooth=False)
def vane(k,p,h=6.5):   # penunjuk angin sederhana dari besi (diam)
    finial(k,p,h);q=p+UP*(h-.4);k.beam(q-XA*1.9,q+XA*1.7,.19,.19,IRON,'Metal');poly(k,'Metal',[q-XA*1.9+UP*.75,q-XA*1.9-UP*.75,q-XA*.7],ZA,4);poly(k,'Metal',[q-XA*1.9+UP*.75,q-XA*1.9-UP*.75,q-XA*.7],-ZA,4)
def crownest(k,p,h=9.,r=2.7):   # tiang kapal bekas + sarang pengintai
    k.beam(p-UP*4,p+UP*(h+6.5),.95,.95,6,'Wood');k.beam(p+UP*(h+5.2)-XA*4.6,p+UP*(h+5.2)+XA*4.6,.46,.46,5,'Wood')
    c=p+UP*h;n=8;Q=[V((math.cos(6.2832*i/n),0,math.sin(6.2832*i/n))) for i in range(n)]
    for q,s in((-.18,-1),(.18,1)):P=[c+v*r+UP*q for v in Q];k.face('Hull',P,[k.uv('Hull',v.x*r,.5+.4*v.z,5) for v in Q],UP*s)
    for i in range(n):
        a,b=Q[i],Q[(i+1)%n];m=((a+b)/2);t=(b-a).normalized();bx(k,c+m*r+UP*1.25,UP,t,3.3,(b-a).length*r-.1,.3,(5,6,7,6)[i%4],'Hull')
    for i in range(n):bx(k,c+(Q[i]+Q[(i+1)%n])/2*(r+.12)+UP*(2.85+.13*(i%2)),(Q[(i+1)%n]-Q[i]),UP,(Q[1]-Q[0]).length*(r+.3),.4,.8,5,'Wood')
    for i in(0,2,4,6):k.beam(c-UP*2.6+Q[i]*.4,c-UP*.2+Q[i]*(r-.4),.4,.4,5,'Wood')
    for i in(1,3,5,7):rope(k,c+UP*4.8+Q[i]*.3,c+UP*2.8+Q[i]*(r+.1),.05,.09)
def rags(k,p,q,n=7,sag=3.2,l=3.4):   # tali jemuran layar kumal antar menara
    p,q=V(p),V(q);rope(k,p,q,sag,.14);d=(q-p).normalized();N=d.cross(UP).normalized();r=k.r
    for i in range(n):
        t=(i+.7)/(n+.4);c=p.lerp(q,t)-UP*(sag*4*t*(1-t)+.1);w=r.uniform(2.2,3.6);h=l*r.uniform(.6,1.15);m=r.uniform(-.25,.25);F=[c-d*w/2+UP*.0,c+d*w/2,c+d*(w/2-.2)-UP*h+N*m,c-d*(w/2-.1)-UP*h*r.uniform(.7,1)+N*m];flat(k,F,CREAM,N)
# ---------- bukaan ----------
def spans(R,a,b,least=.6):   # sisa a..b setelah dikurangi rentang R (yang boleh saling menindih)
    out=[];u=a
    for p,q in sorted(R)+[(b,b)]:
        if min(p,b)-u>least:out.append((u,min(p,b)))
        u=max(u,q)
    return out
def openings():   # jendela & pintu dari ambang GateFrame: (balok, pusat ambang bawah, arah luar, sepanjang, lebar, tinggi, setengah tebal)
    WIN,DOOR=[],[];S=[b for b in BL if b['Name'] in('FortWall','FortUpper')]
    for b in named('GateFrame'):
        w,h,d=b['Size'];x,y,z=b['Position'];ax=w>=d if abs(w-d)>.01 else True;A=XA if ax else ZA;L,T=(w,d) if ax else (d,w)
        mid=next((r for r in ROOMS if r[0][0]-3<x<r[1][0]+3 and r[0][2]-3<z<r[1][2]+3 and r[0][1]-1<y<r[1][1] and (abs(x-r[0][0])<3 or abs(x-r[1][0])<3 if not ax else abs(z-r[0][2])<3 or abs(z-r[1][2])<3)),None)
        cx,cz=((mid[0][0]+mid[1][0])/2,(mid[0][2]+mid[1][2])/2) if mid else (0,6);N=(ZA if z>cz else -ZA) if ax else (XA if x>cx else -XA)
        if mid is ROOMS[2] and ax and z<70:N=-ZA
        if abs(abs(x)-112)<.1:N=XA if x>0 else -XA
        if b['Tone']=='HullDark':DOOR.append((b,V((x,0,z)),N,A,L,y,T));continue
        s=max((q for q in S if abs(q['Position'][0]-x)<.01 and abs(q['Position'][2]-z)<.01 and tops(q)<y),key=tops,default=None)
        if s:WIN.append((b,V((x,tops(s),z)),N,A,L,y-tops(s),T/2))
    return WIN,DOOR
def surround(k,c,N,A,w,h,T,g='Rock',sill=True,arch=0):
    if sill:brick(k,c+N*(T+.05)-UP*.43,A,N,(w/2+.8,.3,.42),g,True)
    if arch:
        n=5
        for i in range(n):a=math.pi*(.12+.76*(i+.5)/n);r0=w/2+.45;p=c+UP*(h-arch)+A*math.cos(a)*r0+UP*math.sin(a)*(arch+.66)+N*(T+.02+.12*(i%2));X_=(A*-math.sin(a)+UP*math.cos(a)).normalized();bx(k,p,X_,X_.cross(N),r0*3.14*.76/n*1.0,.95,.42,0,'Metal') if False else brick2(k,p,X_,N,(w*.5*2.6/n/2,.5,.24),g)
    else:brick(k,c+N*(T+.04)+UP*(h+.79),A,N,(w/2+1.0,.48,.4),g,True)
def brick2(k,c,X,Z_,h,g):   # batu miring sederhana (6 muka)
    Y=Z_.cross(X).normalized()
    for n,a,b,q,e,f in((X,Y,Z_,*[h[i] for i in(0,1,2)]),(-X,Y,Z_,*[h[i] for i in(0,1,2)]),(Y,X,Z_,h[1],h[0],h[2]),(-Y,X,Z_,h[1],h[0],h[2]),(Z_,X,Y,h[2],h[0],h[1])):quad(k,g,[c+n*q+a*i*e+b*j*f for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],n)
def archfill(k,c,N,A,w,h,T,rise,g):   # sudut atas bukaan dibulatkan (pengisi batu setebal dinding)
    n=5;T-=.12
    for s in(-1,1):
        C=[(s*w/2*math.cos(math.pi/2*i/n),h-rise+rise*math.sin(math.pi/2*i/n)) for i in range(n+1)];f=lambda q,e:c+A*q[0]+UP*q[1]+N*T*e;K_=(s*w/2,h+.05)
        for a,b in zip(C,C[1:]):
            m=A*(-(a[0]+b[0])/2)+UP*(h-rise-(a[1]+b[1])/2);quad(k,g,[f(a,-1),f(b,-1),f(b,1),f(a,1)],m)
            for e in(-1,1):poly(k,g,[f(a,e),f(b,e),f(K_,e)],N*e)
def bars(k,c,N,A,w,h,n=None):
    n=n or max(2,round(w/1.3))
    for i in range(n):k.beam(c+A*((i+.5)/n-.5)*w,c+A*((i+.5)/n-.5)*w+UP*h,.26,.26,IRON,'Metal')
    k.box(c+UP*h*.5,A,UP,w,.32,.52,IRON,'Metal')
def mull(k,c,N,A,w,h,n=2,t=1,band=5,q=0,frame_=True):   # kusen kayu berpalang; q = letak di tebal dinding
    c=c+N*q;bw=.42
    if frame_:
        for s in(-1,1):bx(k,c+A*s*(w/2-.2)+UP*h/2,UP,A,h,.44,.9,band);bx(k,c+UP*(h/2+s*(h/2-.2)),A,UP,w-.8,.44,.8,band)
    for i in range(1,n):bx(k,c+A*(i/n-.5)*w+UP*h/2,UP,A,h-.8,bw,.5,band)
    for i in range(1,t+1):bx(k,c+UP*h*i/(t+1),A,UP,w-.8,.34,.24,6)
def shutters(k,c,N,A,w,h,T,skew=True):
    r=k.r;W_=min(w*.5,3.4)
    for s in(-1,1):
        if r.random()<.18:continue
        t=r.choice((0,0,.05,-.09)) if skew else 0;u=(UP+A*t).normalized();p=c+A*s*(w/2+.5+W_/2)+N*(T+.22)+UP*h/2
        for j in(-1,1):bx(k,p+A*j*W_*.25+N*.03*j,u,A,h+.1,W_/2-.08,.28,r.choice((5,6,7)),'Hull')
        for j in(-1,1):bx(k,p+u*j*h*.3+N*.24,A,UP,W_-.2,.42,.2,5,'Wood')
def boarded(k,c,N,A,w,h,T):   # jendela dipaku papan miring
    r=k.r
    for i in range(3):y=h*(.2+.3*i);bx(k,c+UP*y+N*(T+.2+.03*i),(A+UP*r.uniform(-.16,.16)),UP,w+1.6,1.05,.3,r.choice((5,6,7,0)),'Hull')
def lattice(k,c,N,A,w,h):
    mull(k,c,N,A,w,h,max(2,round(w/3.6)),2)
def windows():
    WIN,DOOR=openings();print('BUKAAN',len(WIN),'jendela',len(DOOR),'pintu')
    for i,(b,c,N,A,w,h,T) in enumerate(WIN):
        x,y,z=c;out=c+N*(T+1);k=ks('Win'+area(c));fl=max([j for j in range(7) if LV[j]<y-3],default=0);west=x<-24 and -31<z<63.9 and x>-96;east=x>27 and x<97 and -23<z<63.9;tower=(west and y<144) or east;hall=z>60 and not tower
        if hall:
            if fl==0:surround(k,c,N,A,w,h,T);bars(k,c,N,A,w,h)
            else:
                r_=min(w*.32,4.2);archfill(k,c,N,A,w,h,T,r_,'Inner' if False else 'Stone');mull(k,c,N,A,w,h,max(2,round(w/3.4)),2);surround(k,c,N,A,w,h,T,arch=r_ if w<17 else 0)
        elif not tower:   # tembok keliling, barak, dapur
            surround(k,c,N,A,w,h,T);bars(k,c,N,A,w,h)
        elif fl==0:surround(k,c,N,A,w,h,T,'RockDark');bars(k,c,N,A,w,h)
        elif west:
            if fl==1:r_=1.8;archfill(k,c,N,A,w,h,T,r_,'Stone');surround(k,c,N,A,w,h,T,arch=r_);bars(k,c,N,A,w,h)
            elif fl==2:surround(k,c,N,A,w,h,T);mull(k,c,N,A,w,h,3 if w>9 else 2,1);shutters(k,c,N,A,w,h,T) if w<9 else None
            elif fl==3:
                surround(k,c,N,A,w,h,T);mull(k,c,N,A,w,h,2,1)
                if i%3==2:boarded(k,c,N,A,w,h,T)
                else:shutters(k,c,N,A,w,h,T)
            elif fl==4:lattice(k,c,N,A,w,h);surround(k,c,N,A,w,h,T)
            elif fl==5:mull(k,c,N,A,w,h,3,2);bx(k,c-UP*.43+N*(T+.4),A,UP,w+1.9,.6,.9,5);bx(k,c+UP*(h+.35)+N*(T+.5),A,UP,w+1.9,.7,.7,5)
            else:   # loteng: jalusi papan
                mull(k,c,N,A,w,h,2,0);bx(k,c-UP*.43+N*(T+.4),A,UP,w+1.4,.6,.9,5);m=round(h/1.15)
                for j in range(m):bx(k,c+UP*(h*(j+.5)/m),A,(UP+N*.8).normalized(),w-.6,1.0,.16,(5,6,7)[j%3],'Hull')
        else:
            if fl==1:surround(k,c,N,A,w,h,T);mull(k,c,N,A,w,h,max(2,round(w/3.4)),1);shutters(k,c,N,A,w,h,T) if w<9 else None
            elif fl==2:
                if w>12:stern(c,N,A,w,h,T);mull(k,c,N,A,w,h,4,0)
                else:r_=min(2.6,w*.36);archfill(k,c,N,A,w,h,T,r_,'Stone');surround(k,c,N,A,w,h,T,arch=r_);mull(k,c,N,A,w,h,2,1)
            elif fl==3:
                surround(k,c,N,A,w,h,T);mull(k,c,N,A,w,h,max(2,round(w/4.4)),2)
                if w<9 and i%2:boarded(k,c,N,A,w,h*.7,T)
            else:mull(k,c,N,A,w,h,max(2,round(w/3.2)),1)
    for b,c,N,A,L,y,T in DOOR:
        if abs(c.x)<1 and c.z<-80 or abs(c.x)>111:continue
        k=ks('Win'+area(c));y0=y-(15 if y in(79,119) else 12);T_=2.0 if y<20 else 1.7;h=y-y0
        for s in(-1,1):
            bx(k,V((c.x,y0+h/2,c.z))+A*s*(L/2-.16),UP,A,h,.42,2*T_+.36,5)
            k.beam(V((c.x,y-2.2,c.z))+A*s*(L/2-.3),V((c.x,y-.2,c.z))+A*s*(L/2-2.4),.5,1.3,6,'Wood',w=A)
        for e in(-1,1):brick(k,V((c.x,y+.92,c.z))+N*e*(T_+.02),A,N,(L/2+1.1,.6,.34),'Rock',True)
def stern(c,N,A,w,h,T):   # buritan kapal rampasan yang ditanam di dinding ruang peta: jendela miring, papan, lis
    k=ks('Stern');W=lambda x,y,z:c+A*x+UP*y+N*(T+z);D=3.2;H=h+3.2;r=k.r;w2=w/2+2.6
    P=lambda x,y,q:W(x*(w2-(.9 if q else 0)*0),y,(D*(.72+.28*(y+2.4)/(H+2)) if q else 0))
    for s in(-1,1):   # pipi samping
        F=[W(s*w2,-2.4,-.1),W(s*w2,-2.4,D*.62),W(s*w2,H,D),W(s*w2,H,-.1)];k.face('Hull',F,[k.uv('Hull',p.y,.1+.8*(j in(1,2)),6) for j,p in enumerate(F)],A*s)
        for y in(.0,h):bx(k,W(s*(w2+.1),y,D*.45),N,UP,D*.95,.24,.4,5)
    zf=lambda y:D*(.62+.38*(y+2.4)/(H+2.4))
    for y0,y1,band in((-2.4,-1.2,5),(-1.2,0,1),(h,h+1.6,1),(h+1.6,H,5)):F=[W(-w2,y0,zf(y0)),W(w2,y0,zf(y0)),W(w2,y1,zf(y1)),W(-w2,y1,zf(y1))];k.face('Hull',F,[k.uv('Hull',0,.05,band),k.uv('Hull',2*w2,.05,band),k.uv('Hull',2*w2,.95,band),k.uv('Hull',0,.95,band)],N)
    m=6
    for i in range(m+1):
        x=-w2+2*w2*i/m;k.beam(W(x,-.1,zf(0)+.05),W(x,h+.1,zf(h)+.05),.62,.74,5,'Wood',w=A)
    for i in range(m):   # kaca susu gelap, sebagian bercahaya hangat
        x0,x1=-w2+2*w2*i/m+.3,-w2+2*w2*(i+1)/m-.3;F=[W(x0,0,zf(0)-.12),W(x1,0,zf(0)-.12),W(x1,h,zf(h)-.12),W(x0,h,zf(h)-.12)]
        for e in(1,-1):k.face('Canvas',[p-N*.05*(e<0) for p in F],[k.uv('Canvas',u,v,OCHRE if i%3 else BLUE) for u,v in((0,.1),(1,.1),(1,.9),(0,.9))],N*e)
        bx(k,W((x0+x1)/2,h*.5,zf(h*.5)+.02),A,UP,x1-x0+.1,.24,.24,6)
    for y,d,t in((-2.4,.35,.6),(-.05,.5,.55),(h+.05,.55,.6),(H,.7,.8)):bx(k,W(0,y,zf(y)+.05),A,UP,2*w2+1.0,t,d+.4,5)
    F=[W(-w2,H,0),W(w2,H,0),W(w2,H,D),W(-w2,H,D)];k.face('Hull',F,[k.uv('Hull',0,.1,5),k.uv('Hull',9,.1,5),k.uv('Hull',9,.9,5),k.uv('Hull',0,.9,5)],UP);F=[W(-w2,-2.4,0),W(w2,-2.4,0),W(w2,-2.4,D*.62),W(-w2,-2.4,D*.62)];k.face('Hull',F,[k.uv('Hull',0,.1,5),k.uv('Hull',9,.1,5),k.uv('Hull',9,.9,5),k.uv('Hull',0,.9,5)],-UP)
    for s in(-1,-.33,.33,1):k.beam(W(s*(w2-.6),-7.2,.2),W(s*(w2-.6),-2.6,D*.55),.8,.8,5,'Wood',w=A)
    tiles1(k,W(0,H+.1,0),A,N,w2+.6,D+.7,2.2,'Shake')
def tiles1(k,o,X,N,hx,run,rise,g='Shake',under=True,n=None,x0=None,x1=None):   # atap satu sisi (sandar): o = tengah garis atas di dinding tanpa tinggi; menurun ke N
    o=V(o);x0,x1=(-hx if x0 is None else x0),(hx if x1 is None else x1);L=math.hypot(run,rise);n=n or max(2,round(L/1.9));at=lambda x,t,y:o+X*x+N*run*t+UP*(rise*(1-t)+y);nr=(UP*run+N*rise).normalized();r=k.r
    for i in range(n):
        a,b=i/n,(i+1)/n;P=[at(x0,a,.42),at(x1,a,.42),at(x1,b+(.02 if i==n-1 else 0),.72),at(x0,b+(.02 if i==n-1 else 0),.72)];u=r.randrange(6)/6;v=.5*(i%2);k.face(g,P,[(x0/11+u,.02+v),(x1/11+u,.02+v),(x1/11+u,.48+v),(x0/11+u,.48+v)],nr);D_=[p-UP*.44 for p in P[2:]];quad(k,g,[P[3],P[2],D_[0],D_[1]],N,11)
        for p,m in(((P[0],P[3]),-1),((P[1],P[2]),1)):quad(k,g,[p[0],p[1],p[1]-UP*.44,p[0]-UP*.44],X*m,11)
    if under:P=[at(x0,0,.08),at(x1,0,.08),at(x1,1,.08),at(x0,1,.08)];k.face('Hull',P,[k.uv('Hull',u,v,5) for u,v in((0,.1),(x1-x0,.1),(x1-x0,.9),(0,.9))],-nr)
    return at
def under_boards(k,at,x0,x1,t0,t1,y,nr,step=3.2,bands=CEILB):   # papan atap dari dalam
    n=max(1,round((x1-x0)/step))
    for i in range(n):a,b=x0+(x1-x0)*i/n,x0+(x1-x0)*(i+1)/n;P=[at(a,t0,y),at(b,t0,y),at(b,t1,y),at(a,t1,y)];k.face('Hull',P,[k.uv('Hull',0,.04,bands[i%len(bands)]),k.uv('Hull',0,.96,bands[i%len(bands)]),k.uv('Hull',16,.96,bands[i%len(bands)]),k.uv('Hull',16,.04,bands[i%len(bands)])],nr)
# ---------- muka menara ----------
def side(K,j):   # (pusat dasar, luar, sepanjang, panjang, setengah tebal ke sumbu dinding)
    x1,x2,z1,z2=K;N,A=SIDES[j];c=V(((x1+x2)/2,0,(z1+z2)/2));H=(z2-z1)/2 if j%2==0 else (x2-x1)/2;L=(x2-x1) if j%2==0 else (z2-z1);return c+N*H,N,A,L
def holes_on(WIN,DOOR,c,N,A,y0,y1):   # bukaan di muka itu: (u0,u1,v0,v1)
    R=[]
    for b,p,n,a,w,h,T in WIN:
        if n.dot(N)>.9 and abs((p-c).dot(N))<3 and p.y<y1 and p.y+h>y0:u=(p-c).dot(A);R.append((u-w/2-.4,u+w/2+.4,p.y-.4,p.y+h+.4))
    for b,p,n,a,w,y,T in DOOR:
        if n.dot(N)>.9 and abs((p-c).dot(N))<3 and y-15<y1 and y+2>y0:u=(p-c).dot(A);R.append((u-w/2-.8,u+w/2+.8,y-16,y+1.5))
    return R
def timberframe():   # dua lantai teratas menara barat: rangka kayu hampir hitam di atas plester kotor
    WIN,DOOR=openings()
    for j in range(4):
        c,N,A,L=side(WK,j);c=c+N*1.7;H=holes_on(WIN,DOOR,c,N,A,103,144);k=ks('Frame'+area(c+N*2+V((0,120,0))))
        half=L/2-6.7
        def hbar(y,t=.8,d=.5):
            for a,b in spans([h[:2] for h in H if h[2]<y<h[3]],-half,half):
                bx(k,c+A*(a+b)/2+UP*y+N*d/2,A,UP,b-a,t,d+.1,5)
        for y,t in((104.9,1.3),(113.2,.7),(121.9,.8),(124.4,1.3),(133.2,.7),(141.7,1.1)):hbar(y,t,.52 if t>1 else .4)
        n=round(2*half/7.2)
        for i in range(n+1):
            u=-half+2*half*i/n
            for y0,y1 in((105.3,122),(124.9,141.5)):
                S=[(y0,y1)]
                for h in H:
                    if h[0]<u<h[1]:S=[q for a,b in S for q in((a,min(b,h[2])),(max(a,h[3]),b)) if q[1]-q[0]>.8]
                for a,b in S:bx(k,c+A*u+UP*(a+b)/2+N*.38,UP,A,b-a,.8,.62,5)
            if i<n and (i+j)%2==0:
                for y0,y1 in((105.6,112.8),(125,132.8)):
                    u2=u+2*half/n
                    if any(h[0]<u2 and h[1]>u and h[2]<y1 and h[3]>y0 for h in H):continue
                    s=1 if i<n/2 else -1;a,b=(u+.4,u2-.4) if s>0 else (u2-.4,u+.4);k.beam(c+A*a+UP*y0+N*.12,c+A*b+UP*y1+N*.12,.6,.42,6,'Wood',w=A)
        for i,(y,w,h) in enumerate(((117.5,9,6.5),(137,7,5))):   # tambalan
            u=k.r.uniform(-half*.7,half*.7)
            if not any(h_[0]<u+w/2+1 and h_[1]>u-w/2-1 and h_[2]<y+h and h_[3]>y-h for h_ in H):patch(k,c+A*u+UP*y+N*.5,A,N,w,h,4)
def clear_u(c,N,A,u,w,y0,y1,L):   # letak terdekat yang tidak menindih bukaan (termasuk daun jendelanya)
    H=holes_on(*OPN,c,N,A,y0,y1)
    for d in sorted((q*.5*s for q in range(80) for s in(1,-1)),key=abs):
        v=u+d
        if abs(v)+w/2<L/2-7.4 and not any(v-w/2<h[1]+(3.4 if h[1]-h[0]<9.9 else .8) and v+w/2>h[0]-(3.4 if h[1]-h[0]<9.9 else .8) for h in H):return v
    return None
OPN=[]
def facade():   # ciri tiap sisi menara di bawahnya
    WIN,DOOR=openings();OPN[:]=[WIN,DOOR]
    def Cl(k,c,A,N,w,l,g=1.2):
        u=(c-C0[0]).dot(A);v=clear_u(C0[0],N,A,u,w+1,c.y-l,c.y,C0[1]);cloth(k,c+A*(v-u),A,N,w,l,g) if v is not None else None
    def Pt(k,c,A,N,w,h,*q):
        u=(c-C0[0]).dot(A);v=clear_u(C0[0],N,A,u,w+1,c.y-h/2,c.y+h/2,C0[1]);patch(k,c+A*(v-u),A,N,w,h,*q) if v is not None else None
    def Cr(k,c,A,N,pts,w=1.1):
        u=(c-C0[0]).dot(A);v=clear_u(C0[0],N,A,u,5,c.y,c.y+pts[-1][1],C0[1]);crack(k,c+A*(v-u),A,N,pts,w) if v is not None else None
    C0=[None,0]
    for K,ys in((WK,((23.5,.5,.4),(63.4,1.0,.5),(83.6,.8,.4))),(EK,((23.5,.5,.4),(43.3,.9,.4),(63.4,.9,.45)))):   # lis lantai
        for j in range(4):
            c,N,A,L=side(K,j);k=ks('Frame'+area(c+N*2))
            for y,t,o in ys:
                if j==2 and y<49:continue
                D=[h[:2] for h in holes_on(WIN,DOOR,c+N*1.7,N,A,y-1,y+1)]
                for a,b in spans(D,-L/2+6.6,L/2-6.6,.8):
                    brick(k,c+N*(1.7+(.3 if y<24 else 0)+o/2)+A*(a+b)/2+UP*y,A,N,((b-a)/2,t/2,o/2+.1),'Rock',True)
    for j,(K,y,n,o_) in enumerate(((WK,38.3,15,1.9),(WK,98.1,15,2.3),(EK,78.3,14,1.9))):   # batu penyangga di bawah pelipit
        for s in range(4):
            if K is EK and s==3 and 0:continue
            c,N,A,L=side(K,s);k=ks('Frame'+area(c+N*2));m=max(4,round((L-15)/5.2))
            if K is WK and s==2 and y<49:continue
            for i in range(m):
                u=(i-(m-1)/2)*(L-16)/(m-1)
                if any(h[0]<u+.6 and h[1]>u-.6 and h[2]<y+.6 and h[3]>y-.6 for h in holes_on(WIN,DOOR,c+N*1.7,N,A,y-1,y+1)):continue
                corbel(k,c+A*u,N,A,1.7,y,1,o_-1.75+1.3,1.9)
    k=ks('FrameWest')   # perancah kayu bajak laut di sisi barat menara barat (jauh di atas barak, tak terjangkau)
    c,N,A,L=side(WK,3);c=c+N*1.7;C0[:]=[c,L];Y=(43.5,62.5,79);U=(4,13.2,22,31);D=3.4
    for i,u in enumerate(U):
        for d in(.56,D):bx(k,c+A*u+N*d+UP*((36.0 if d>1 else 41.8)+88+i%2*3)/2,UP,A,(88+i%2*3)-(36.0 if d>1 else 41.8),.62,.62,(5,6)[i%2])
        k.beam(c+A*u+UP*32+N*.2,c+A*u+UP*37.4+N*(D+.2),.9,.7,5,'Wood',w=A)
    for y in Y:
        for m_,(u0,u1) in enumerate(zip(U,U[1:])):
            for q in range(3):
                if (u0,y,q)==(22,79,2):continue   # satu papan hilang
                bx(k,c+A*((u0+u1)/2)+N*(.85+1.05*q+.11*(m_%2))+UP*(y+.03*q+.13*(m_%2)),A,N,u1-u0+.9+.3*q,.98,.3,(5,6,7,0)[(q+int(y))%4],'Hull')
        for u in U:bx(k,c+A*u+N*(D/2+.1)+UP*(y-.55),N,UP,D+.8,.5,.36,5)
        bx(k,c+N*(D+.02)+A*17.5+UP*(y+3.1),A,UP,28.5,.4,.36,6)
    for a,b,y0,y1 in((4,13,44,62),(31,22,44,62),(13,22,63,79),(22,31,63.5,79)):k.beam(c+A*a+UP*y0+N*(D+.42),c+A*b+UP*y1+N*(D+.42),.5,.36,6,'Wood',w=A)
    ladder(k,c+A*8+N*1.4+UP*43.8,c+A*10+N*2.4+UP*62.6,A);ladder(k,c+A*27+N*1.4+UP*62.8,c+A*25+N*2.4+UP*79.2,A)
    Pt(k,c+A*1+UP*70+N*.1,A,N,9,7,4);Cr(k,c+A*-26+UP*50,A,N,((0,0),(1.4,3.4),(.4,6.6),(2.6,10.4),(2.0,14),(3.8,18.5)),1.6);None
    k=ks('FrameFront');c,N,A,L=side(WK,0);c=c+N*1.7   # muka depan barat: balok pengerek jarahan + jaring
    for u in(-6,6):bx(k,c+A*(u+0)+UP*98.4+N*1.6,N,UP,7.2,1.0,1.1,5) if False else None
    p=c+UP*97.6;bx(k,p+N*4.2,N,UP,10.5,1.2,1.2,5);k.beam(p+N*.2-UP*5.2,p+N*5.4-UP*.6,.7,.7,6,'Wood');q=p+N*8.2;k.box(q-UP*1.2,UP,XA,1.7,1.4,.9,5,'Wood',ch=.05);rope(k,q-UP*2,q-UP*15,0,.12);cargo(k,q-UP*18.2)
    Cr(k,c+A*20+UP*46,A,N,((0,0),(-1.2,3.2),(.6,6.6),(-.8,10.6),(1,15)),1.4);Pt(k,c+A*-20+UP*88,A,N,8,6,4);Cl(k,c+A*24+UP*98-UP*16+N*.1,A,N,4.4,10,2.2) if False else None
    k=ks('FrameChasm');c,N,A,L=side(WK,1);c=c+N*1.7;C0[:]=[c,L];Pt(k,c+A*-24+UP*72,A,N,8,9,5,.04,True);Cr(k,c+A*30+UP*106-UP*30,A,N,((0,0),(1.6,2.8),(1.1,5.6),(3.0,8.0),(2.6,12.4)),1.3);Cl(k,c+A*-32+UP*58+N*.1,A,N,5,11,2.4)
    k=ks('FrameEast');c,N,A,L=side(EK,1);c=c+N*1.7;C0[:]=[c,L];Cr(k,c+A*-27+UP*30,A,N,((0,0),(1.4,3.6),(.2,7),(2.4,11.6),(1.7,15.5),(3.6,20)),1.6);Pt(k,c+A*26+UP*52,A,N,10,8,5);Cl(k,c+A*-14+UP*76+N*.1,A,N,5.5,10,2.4)
    c,N,A,L=side(EK,0);c=c+N*1.7;C0[:]=[c,L];k=ks('FrameEastN');Pt(k,c+A*-14+UP*57,A,N,7,9,4,.05,True);Cr(k,c+A*22+UP*44.5,A,N,((0,0),(-1.6,3),(-.8,6),(-2.6,9.8),(-1.8,13.4),(-3.2,17.6)),1.5);Cl(k,c+A*12+UP*41.5+N*.1,A,N,6,12,2.4)
    c,N,A,L=side(EK,3);c=c+N*1.7;C0[:]=[c,L];k=ks('FrameEastW');Cr(k,c+A*20+UP*46,A,N,((0,0),(1.4,3),(.4,7),(1.8,11)),1.2);Cl(k,c+A*-24+UP*98+N*.1,A,N,5,12,2.4);Pt(k,c+A*-6+UP*72,A,N,8,7,4)
def cargo(k,c):   # jaring berisi peti
    c=V(c);bx(k,c,XA,ZA,3.6,3.2,3.2,1,'Hull');[k.beam(c+V((a*1.75,-1.7,e*1.55)),c+V((a*1.75,1.7,e*1.55)),.4,.4,5,'Wood') for a in(-1,1) for e in(-1,1)];[rope(k,c+UP*3.4,c+V((a*1.8,1.6,e*1.6)),0,.1) for a in(-1,1) for e in(-1,1)]
def hoarding():   # galeri papan yang menggantung di loteng meriam menara timur, di antara dua pelipit
    WIN,DOOR=openings()
    for j in(0,1,2):
        c,N,A,L=side(EK,j);k=ks('Hoard'+area(c+N*3));half=L/2-6.4;d=1.7+2.1;y0,y1=81.3,98.7;H=holes_on(WIN,DOOR,c+N*1.7,N,A,y0,y1);n=round(2*half/2.5);r=k.r
        for i in range(n):
            u=-half+2*half*(i+.5)/n;w=2*half/n;S=[(y0,y1)]
            for h in H:
                if h[0]-.3<u<h[1]+.3:S=[(y0,h[2]+.2),(h[3]-.2,y1)]
            for a,b in S:
                if b-a>.3:bx(k,c+A*u+N*(d+.05*(i%2))+UP*(a+b)/2,UP,A,b-a+(r.uniform(-.0,.0)),w-.08,.4,(5,6,7,5,0,6)[(i*5+j)%6],'Hull')
        for y in(82.4,88.6,97.6):
            for a,b in spans([h[:2] for h in H if h[2]<y<h[3]],-half,half):bx(k,c+A*(a+b)/2+N*(d+.38)+UP*y,A,UP,b-a,.7,.34,5)
        for h in H:
            for u in h[:2]:bx(k,c+A*u+N*(d+.37)+UP*(h[2]+h[3])/2,UP,A,h[3]-h[2]+1.2,.6,.7,5)
            u=(h[0]+h[1])/2;w=h[1]-h[0];p=c+A*u+N*(d+.5)+UP*(h[3]+.1);q=(N*1.0+UP*.75).normalized();[bx(k,p+q*1.7+A*(e-.5)*w*.5,q,A,3.6,w/2-.1,.26,(5,6)[e],'Hull') for e in(0,1)]   # daun tingkap terangkat
# ---------- menara kecil ----------
SP=lambda x,z:next(b for b in BL if b['Name']=='FortRoof' and b.get('Shape')=='Corner' and abs(b['Position'][0]-x)<6 and abs(b['Position'][2]-z)<6)
def turrets():
    T=[b for b in BL if is_turret(b)]
    for i,b in enumerate(sorted(T,key=lambda b:(b['Position'][0],b['Position'][2]))):   # W: NW, SW, NE, SE; E: NW, SW, NE, SE
        x,_,z=b['Position'];top=tops(b);west=x<0;k=ks('Spire'+area(V((x,0,z))));o=V((x,0,z));base=top+.5+1.0;s=SP(x,z);y=s['Position'][1];rise=s['Size'][1];g='Roof' if west else 'Shake';N_=(XA if x>(-60 if west else 62) else -XA,ZA if z>17 else -ZA)
        for N,A in SIDES:corbel(k,o,N,A,6.5,top-2.1,4,.95,1.9,'Rock')
        if i==0:q=shingle_spire(k,x,z,18,y,rise,g,8);vane(k,q)
        elif i==1:q=shingle_spire(k,x,z,18,y,rise*.72,g,6);crownest(k,q-UP*1.0,7.5)
        elif i==2:q=shingle_spire(k,x,z,18,y,rise,g,8,{(0,2),(0,3),(0,4),(1,3),(1,4),(1,5),(0,5)});finial(k,q,2.6);patch(k,o+V((0,y+3.2,-7.4)),XA,(-ZA+UP*.45).normalized(),6,2.4,2)
        elif i==3:
            q=shingle_spire(k,x,z,18,y,rise,g,8);finial(k,q,5.5,.8)
            for N,A in SIDES:dormer(k,o+N*5.2+UP*(y+4.2),N,A,2.6,2.6,g)
        elif i==4:q=shingle_spire(k,x,z,18,y,rise,g,8);finial(k,q,4)
        elif i==5:   # atap ditambal layar
            q=shingle_spire(k,x,z,18,y,rise,g,8,{(3,1),(3,2),(2,1),(2,2)});finial(k,q,3)
            for N,A in((-XA,ZA),(ZA,XA)):F=[o+N*(9.2*(1-t)+.5)+A*u*9.0*(1-t)*.86+UP*(y+rise*t+.45) for u,t in((-1,.06),(1,.1),(.95,.42),(-.8,.44))];flat(k,F,CREAM,(N+UP*.5).normalized())
        elif i==6:q=shingle_spire(k,x,z,18,y,rise*.8,g,6);crownest(k,q-UP*1.0,6.5,2.5)
        else:q=shingle_spire(k,x,z,18,y,rise,g,8);vane(k,q,5.5)
        for m,(N,A) in enumerate(SIDES):   # celah & lis tiap menara kecil beda tinggi; hanya sisi luar
            if N not in N_ and not(top>(143 if west else 104)+4):continue
            outer=N in N_;c=o+N*6.52
            lv=[(52,4.6),(92,4.6),(130,4.2)] if west else [(38,4.4),(72,4.4)];sh=(i*7)%11-5
            if outer:
                for yy,hh in lv:slit(k,c+UP*(yy+sh),N,A,hh,1.1)
            slit(k,c+UP*(top-7.2),N,A,4.2,1.5)
        for yy in([34+i*3,74-i*4,118+i*2] if west else [30+i*2,66-i*2+20]):
            for N,A in SIDES:
                if N in N_:brick(k,o+N*(6.5+.095)+UP*yy,A,N,(6.5+.5 if N.x else 6.38,.45,.3),'Rock',True)
        if i in(0,3,4,7):cloth(k,o+N_[1]*6.6+UP*(top-11-i),XA,N_[1],4.6,11+i,2.4)
def dormer(k,c,N,A,w,h,g):   # jendela atap kecil
    W=lambda x,y,z:c+A*x+UP*y+N*z
    for s in(-1,1):F=[W(s*w/2,0,0),W(s*w/2,h,0),W(s*w/2,h,-3.2),W(s*w/2,0,-3.2)];k.face('Hull',F,[k.uv('Hull',p.y,.1+.8*(j>1),6) for j,p in enumerate(F)],A*s)
    F=[W(-w/2,0,0),W(w/2,0,0),W(w/2,h,0),W(0,h+w*.55,0),W(-w/2,h,0)];k.face('Hull',F,[k.uv('Hull',p.y,.1+.8*(j in(1,2)),6) for j,p in enumerate(F)],N);bx(k,W(0,h*.5,.05),UP,A,h*.72,w*.55,.3,IRON,'Metal')
    for s in(-1,1):
        F=[W(0,h+w*.62+.2,.5),W(s*(w/2+.5),h-.12,.5),W(s*(w/2+.5),h-.12,-4.2),W(0,h+w*.62+.2,-4.2)];u=0;k.face(g,F,[(0,.02),(.3,.02),(.3,.48),(0,.48)],UP+A*s);G=[p-UP*.34 for p in F];k.face('Hull',G,[k.uv('Hull',0,.1,5)]*4,-UP-A*s);quad(k,g,[F[0],F[1],G[1],G[0]],N,11);quad(k,g,[F[1],F[2],G[2],G[1]],A*s,11)
# ---------- puncak menara barat ----------
def keephouse():
    k=ks('Crown');wx,wz=-60,17;W=W0
    R_=[b for b in named('FortRoof') if b.get('Shape')=='Ramp' and b['Tone']=='CanvasDark' and b['Position'][1]>150];a,b=R_;ye=a['Position'][1];yr=ye+a['Size'][1];q=(V((wx,0,wz)),ZA,XA,a['Size'][0]/2,a['Size'][2],ye,yr);tiles(k,q,'Roof',0)
    for s in(-1,1):   # gavel papan + rangka
        c=V((wx,ye,wz+s*26.6));N=ZA*s;n=18
        for i in range(n):u=(i+.5)/n*2-1;h=(yr-ye)*(1-abs(u))-1.0;bx(k,c+XA*u*23.5+N*.05*(i%2)+UP*(h/2-.2),UP,XA,max(h,.5)+.8,47/n-.08,.5,(5,6,7,6,0)[i%5],'Hull')
        for y,hw in((.4,24.4),(9,14.6)):bx(k,c+N*.5+UP*y,XA,UP,2*hw,.9,.6,5)
        bx(k,c+N*.55+UP*8.2,UP,XA,15.4,.8,.7,5)
        bx(k,c+N*.5+UP*13.4,UP,XA,4.0,4,1.0,IRON,'Metal');mull(k,c+N*1.0+UP*11.2,N,XA,4.6,4.6,2,1)
        F=[c-N*.35+V((-23.8,-.2,0)),c-N*.35+V((23.8,-.2,0)),c-N*.35+V((0,yr-ye-.8,0))];poly(k,'Hull',F,-N,30)
    for b in [b for b in BL if is_pane(b)]:   # jendela rumah atap: bercahaya
        w,h,d=b['Size'];ax=w>d;c=V((b['Position'][0],b['Position'][1],b['Position'][2]));N=(ZA if c.z>wz else -ZA) if ax else (XA if c.x>wx else -XA);A=XA if ax else ZA;L=max(w,d);bx(k,c+UP*h/2+N*.12,UP,A,h-1,L-1,1.0,OCHRE,'Canvas');mull(k,c+UP*.2+N*.75,N,A,L,h-.4,3 if L>8 else 2,2)
    for s in(-1,1):   # dormer besar
        for z in(-14,12):dormer(k,V((wx+s*18.5,ye+7.4,wz+z)),XA*s,ZA,5,4.4,'Roof')
    for x,z,h in((-76,2,9),(-46,33,7)):   # cerobong
        c=V((x,ye+8,z));skin4(k,wat(c,XA,ZA),XA,ZA,4.2,4.2,-3,h+6,'StoneDark');brick(k,c+UP*(h+6.3),XA,ZA,(2.6,.5,2.6),'Rock',True);bx(k,c+UP*(h+7.4),UP,XA,1.4,1.8,1.8,IRON,'Metal')
    for b in BL:   # tiang & panji utama
        if b['Name']=='UpperPost' and b['Position'][1]>180:p=V(b['Position']);k.beam(p,p+UP*b['Size'][1],1.5,1.5,6,'Wood');k.lathe(tuple(p+UP*(b['Size'][1]+.5)),[(0,-.9),(.95,0),(0,.9)],8,IRON);bx(k,p+UP*1.2,UP,XA,2.4,2.6,2.6,5);[rope(k,p+UP*20,p+V((a*9,-1.5,c*9)),.5,.12) for a in(-1,1) for c in(-1,1)]
def banners():
    for b in named('Flag'):
        w,h,d=b['Size'];x,y,z=b['Position'];k=ks('Banner'+area(V(b['Position'])))
        if b['Tone']=='Trunk':continue   # lengan derek
        if h<15.5:   # panji puncak: layar polos kumal, ujungnya robek
            n=8;r=k.r;T_=[0,.03,.0,.08,.02,.13,.05,.2,.3];S=[1,1,.98,.98,.94,.97,.9,.86,.72];f=lambda i,v:V((x-w/2+w*i/n,y+h*v-h*.06*i/n*2,z+.7*math.sin(i*.95)*(.2+i/n)))
            for i in range(n):
                for v0,v1 in((0,.5),(.5,1)):
                    g=lambda i,v:f(i,T_[i]+(S[i]-T_[i])*v);flat(k,[g(i,v0),g(i+1,v0),g(i+1,v1),g(i,v1)],CREAM,ZA)
            for q in((5.2,.34,3.2),(12,.7,2.6)):F=[f(q[0]*n/w+u,q[1]+v)+ZA*.16 for u,v in((-.35,-.1),(.4,-.08),(.36,.12),(-.3,.1))];flat(k,F,BLUE if False else CREAM,ZA)
        else:cloth(k,V((x,y+h-.4,z)),XA,-ZA,w-1.5,h-4.5,3.6)
# ---------- jembatan ----------
def bridges():
    a,b=-27.2,30.2;m=(a+b)/2;L=b-a
    for n_,(y,z,w,arch) in enumerate(((44,-8,14,15),(64,46,14,18),(104,8,14,26))):
        k=ks('Bridge%d'%n_);W=wat((m,y,z),XA,ZA);hw=(w-3)/2;N=16;g='Stone' if n_!=2 else 'StonePale'
        P=[(-L/2+L*i/N) for i in range(N+1)];ar=lambda x:-2.75-2.4-arch*(1-math.sqrt(max(0,1-(min(abs(x)/(L/15),7.35)/7.4)**2)))
        quad(k,'Paving',[W(-L/2,0,-w/2),W(L/2,0,-w/2),W(L/2,0,w/2),W(-L/2,0,w/2)],UP);quad(k,'StoneDark',[W(-L/2,-3,-w/2),W(L/2,-3,-w/2),W(L/2,-3,w/2),W(-L/2,-3,w/2)],-UP)
        for s in(-1,1):
            quad(k,g,[W(-L/2,-3,s*w/2),W(L/2,-3,s*w/2),W(L/2,4.6,s*w/2),W(-L/2,4.6,s*w/2)],ZA*s);quad(k,g,[W(-L/2+1.8,-.4,s*(w/2-2)),W(L/2-1.8,-.4,s*(w/2-2)),W(L/2-1.8,4.6,s*(w/2-2)),W(-L/2+1.8,4.6,s*(w/2-2))],-ZA*s)
            for e in(-1,1):quad(k,g,[W(e*(L/2-1.8),0,s*(w/2-2)),W(e*(L/2-1.8),0,s*w/2),W(e*(L/2-1.8),4.6,s*w/2),W(e*(L/2-1.8),4.6,s*(w/2-2))],XA*e)
            brick(k,W(0,4.75,s*(w/2-1)),XA,ZA,(L/2-1.9,.3,1.25),'Rock',True)
            for x0,x1 in zip(P,P[1:]):
                quad(k,g,[W(x0,-3,s*hw),W(x1,-3,s*hw),W(x1,ar(x1),s*hw),W(x0,ar(x0),s*hw)],ZA*s)
                t=V((x1-x0,ar(x1)-ar(x0),0)).normalized();c=W((x0+x1)/2,(ar(x0)+ar(x1))/2+.46,s*(hw+.12));brick2(k,c,XA*t.x+UP*t.y,ZA*s,(math.dist((x0,ar(x0)),(x1,ar(x1)))/2-.06,.62,.22),'Rock')
        for x0,x1 in zip(P,P[1:]):quad(k,'StoneDark',[W(x0,ar(x0),-hw),W(x1,ar(x1),-hw),W(x1,ar(x1),hw),W(x0,ar(x0),hw)],V((-(x0+x1)*.02,-1,0)))
        for i in range(9):   # batu penyangga pinggir lantai
            x=(i-4)*6
            for s in(-1,1):brick(k,W(x,-3.7,s*(hw+.65)),XA,ZA,(.6,.7,.7),'Rock',True)
        if n_==0:   # retak & ditambal papan, disangga balok
            for s in(-1,1):
                patch(k,W(6,.9,s*(w/2+.05)),XA,ZA*s,11,5.6,4,.03);crack(k,W(-9,-2,s*(hw+.02)),XA,ZA*s,((0,-2.4),(1.2,-1.6),(.6,-.9)),.7)
                for x in(-16,16):k.beam(W(x*1.55,-20,s*3.4),W(x*.5,-6.2,s*3.4),1.0,1.0,5,'Wood')
            for i in range(6):bx(k,W(1.6+1.75*i,.06,0),ZA,XA,9.6,1.6,.18,(5,6,7,0)[i%4],'Hull')
            for x in(-8,8):bx(k,W(x,-6.0,0),ZA,UP,9.4,1.1,1.1,5)
        if n_==1:   # jembatan beratap sirap
            ye,yr=11.6,17.5;tiles(k,(V((m,y,z)),XA,ZA,L/2-2.3,w/2+1.6,ye,yr),'Shake',0)
            for s in(-1,1):
                bx(k,W(0,ye-.1,s*(w/2-1)),XA,UP,L-3.8,1.0,1.0,5)
                for x in(-26,-6,7.5,26.5):bx(k,W(x-m*0,(4.9+ye-.6)/2,s*(w/2-1)),UP,XA,ye-.6-4.9,1.2,1.2,6)
                for x in(-15.5,15.5):
                    for e in(-1,1):k.beam(W(x+e*.6,8.6,s*(w/2-1)),W(x+e*3.6,ye-.5,s*(w/2-1)),.55,.55,6,'Wood')
            for x in(-24,-12,0,12,24):bx(k,W(x,ye+.2,0),ZA,UP,w-1.3,.8,.8,5);k.beam(W(x,ye+.4,0),W(x,yr-.4,0),.5,.5,5,'Wood')
            for s in(-1,1):
                F=[W(s*(L/2-2.6),ye-.4,-w/2),W(s*(L/2-2.6),ye-.4,w/2),W(s*(L/2-2.6),yr-.2,0)];[k.face('Hull',[p+XA*e*.12 for p in F],[k.uv('Hull',p.z,.1+.8*(p.y>y+13),6) for p in F],XA*e) for e in(-1,1)]
        if n_==2:   # jembatan langit: gerigi, kain, tiang layar
            for s in(-1,1):
                for i in range(8):
                    x=-24.5+7*i
                    if abs(x+m+14)>2.6 and abs(x+m-17)>2.6:brick(k,W(x,5.9,s*(w/2-1)),XA,ZA,(1.6,.95,.9),'StonePale')
                for x in(-10,9):cloth(k,W(x,2.8,s*(w/2+.1)),XA,ZA*s,4.4,11,2.8)
    for b in named('UpperPost'):   # tiang lentera jembatan
        if is_post(b):p=V(b['Position']);k=ks('Bridge3');k.beam(p-UP*0,p+UP*13,1.26,1.26,5,'Wood',w=XA);bx(k,p+UP*13.1,UP,XA,.4,2.2,2.2,6)
is_post=lambda b:b['Name']=='UpperPost' and b['Size'][0]<2
# ---------- aula panjang ----------
def hallroof():
    k=ks('HallRoof');X,o=XA,V((0,0,83));ye,yr=45.2,69.2;hz=22.5;P=ks('HallIn');rise=yr-ye
    T=lambda z:1-(z-60.5)/hz   # t pada lereng depan untuk letak z
    for s,x0,x1,t1 in((1,-85,85,1.),(-1,-85,-26.2,T(63.9)*1.),(-1,-26.2,29.2,1.),(-1,29.2,85,T(63.9))):
        N=ZA*s;n=max(3,round(math.hypot(hz,rise)*t1/1.95));at=lambda x,t,y:V((x,ye+rise*(1-t)+y,83))+N*hz*t;nr=(UP*hz+N*rise).normalized();r=k.r
        for i in range(n):
            a,b=t1*i/n,t1*(i+1)/n
            miss=(s>0 and i in(5,6)) or (s<0 and x0>-27 and x0<0 and i==6)
            seg=[(x0,x1)] if not miss else [(x0,-46 if s>0 else -10),((-34 if i==5 else -36.5) if s>0 else (-3),x1)]
            for u0,u1 in seg:
                F=[at(u0,a,.42),at(u1,a,.42),at(u1,b+.004,.74),at(u0,b+.004,.74)];u=r.randrange(6)/6;v=.5*(i%2);k.face('Roof',F,[(u0/11+u,.02+v),(u1/11+u,.02+v),(u1/11+u,.48+v),(u0/11+u,.48+v)],nr);G=[p-UP*.44 for p in F];quad(k,'Roof',[F[3],F[2],G[2],G[3]],N,11)
                for e,p,q in((-1,0,3),(1,1,2)):quad(k,'Roof',[F[p],F[q],G[q],G[p]],XA*e,11)
        F=[at(x0,0,.12),at(x1,0,.12),at(x1,t1,.12),at(x0,t1,.12)];k.face('Hull',F,[k.uv('Hull',0,.1,6),k.uv('Hull',x1-x0,.1,6),k.uv('Hull',x1-x0,.9,6),k.uv('Hull',0,.9,6)],nr)   # papan dasar di bawah genteng yang hilang
        u0,u1=max(x0,-84.6),min(x1,84.6);under_boards(P,at,u0,u1,0,t1,-.5,-nr)
        if t1==1.:bx(k,at((x0+x1)/2,1.0,.1),XA,UP,x1-x0-.2,1.0,.8,5)
    patch(k,V((-40.3,ye+rise*.53+.9,83+hz*.47)),XA,(UP*hz+ZA*rise).normalized(),12,5,3) if False else None
    m=26
    for i in range(m):e=170/m;ridge(k,V((-85+e*(i+.5),yr+.74+.05*(i%2),83)),XA,ZA,e/2-.02,'Roof')
    for s in(-1,1):   # gavel ujung: papan di atas balok
        x=s*82.2;N=XA*s;n=16;c=V((x,0,83))
        for i in range(n):u=((i+.5)/n*2-1);h=rise*(1-abs(u))-.6;bx(k,c+ZA*u*21.6+UP*(ye-1.3+(h+1.2)/2)+N*.05*(i%2),UP,ZA,h+1.2,43.2/n-.08,.5,(6,5,7,0,6)[i%5],'Hull')
        F=[c-N*.42+V((0,ye-1.2,-21.8)),c-N*.42+V((0,ye-1.2,21.8)),c-N*.42+V((0,yr-1.0,0))];poly(P,'Hull',F,-N,30)
        for y,hw in((ye-.8,21.4),(ye+8.5,13.2)):bx(k,c+N*.5+UP*y,ZA,UP,2*hw,1.0,.6,5)
        bx(k,c+N*.5+UP*(ye+6),UP,ZA,14,.9,.9,5);p=c+N*.5+UP*(ye+11.4)
        for q in range(8):a=6.2832*q/8;bx(k,p+ZA*math.cos(a)*2.3+UP*math.sin(a)*2.3+N*.2,ZA*-math.sin(a)+UP*math.cos(a),N,1.95,.6,.6,5)
        F=[p+ZA*math.cos(6.2832*(q+.5)/8)*2.2+UP*math.sin(6.2832*(q+.5)/8)*2.2+N*.08 for q in range(8)];k.face('Canvas',F,[k.uv('Canvas',math.cos(q),.5+.3*math.sin(q),OCHRE) for q in range(8)],N)
        for e in(-1,1):k.beam(V((s*(84.97+.06*e),yr+.35,83)),V((s*(84.97+.06*e),ye+.3,83+e*hz)),.5,1.2,5,'Wood',w=XA);k.beam(c+V((0,ye-6,e*14)),c+V((s*2.6,ye-.8,e*14)),.7,.7,5,'Wood')
    for x in(-66,-45,-24,-8,8,24,40,58):   # kuda-kuda terbuka di atas galeri
        for e in(-1,1):
            lim=1. if -25<x<29 or e>0 else .86;P_=lambda t,y:V((x,ye+rise*(1-t)+y,83+e*hz*t));P.beam(P_(.02,-1.15),P_(lim*.95,-1.15),1.0,1.1,5,'Wood',w=XA);P.beam(V((x,ye+1.0,83+e*6)),P_(.52,-1.6),.7,.7,6,'Wood',w=XA)
        bx(P,V((x,ye+.6,82.6)),ZA,UP,38.5,1.1,1.1,5);bx(P,V((x,(ye+yr)/2-.2,83)),UP,XA,rise-2,.9,.9,6)
        for e,z in((-1,64.6),(1,99.4)):P.beam(V((x,ye-5.2,z+e*.4)),V((x,ye+.4,z-e*4.2)),.7,.7,6,'Wood',w=XA)
    for z in(76.5,89.5):bx(P,V((0,ye+rise*(1-6.5/hz)-1.9,z)),XA,UP,164,.8,.8,6)
    for x in(-52,-16,16,52):wheel_lamp(P,V((x,37.2,83)),46)
    for x,z in((-22,71),(34,95)):   # cerobong
        y=ye+rise*(1-abs(z-83)/hz);c=V((x,y,z));skin4(k,wat(c,XA,ZA),XA,ZA,4.4,4.4,-2,9.5,'StoneDark');brick(k,c+UP*9.8,XA,ZA,(2.7,.5,2.7),'Rock',True);bx(k,c+UP*10.9,UP,XA,1.4,1.9,1.9,IRON,'Metal')
    for x in(-62,-8,16,62):dormer(k,V((x,ye+7.0,83+hz*.80)),ZA,XA,4.4,4.0,'Roof')
    for x in(-10,14):dormer(k,V((x,ye+7.0,83-hz*.80)),-ZA,XA,4.4,4.0,'Roof')
def wheel_lamp(k,c,yt):   # roda gerobak bergantung berisi empat lentera kecil
    n=10;Q=[V((math.cos(6.2832*i/n),0,math.sin(6.2832*i/n))) for i in range(n)];R_=3.1
    for i in range(n):bx(k,c+(Q[i]+Q[(i+1)%n])/2*R_,Q[(i+1)%n]-Q[i],UP,(Q[1]-Q[0]).length*(R_+.2),.6,.5,5)
    for i in(0,1):d=V((1,0,0)) if i else V((0,0,1));bx(k,c+UP*.02*i,d,UP,2*R_,.4,.4+.05*i,6)
    for a in(0,1,2,3):d=V((math.cos(a*1.5708),0,math.sin(a*1.5708)));rope(k,c+d*R_,c+UP*4.2,0,.08);bx(k,c+d*(R_-.0)+UP*.95,UP,XA,1.0,.42,.42,OCHRE,'Canvas')
    k.beam(c+UP*4.1,V((c.x,yt,c.z)),.2,.2,IRON,'Metal');CHAND.append(c+UP*1)
CHAND=[]
# ---------- bangunan sandar, penopang, tembok ----------
def lean_tos():
    k=ks('Lean');a,b=[b for b in named('FortRoof') if b.get('Shape')=='Ramp' and b['Tone']=='CanvasDark' and b['Position'][0]<-90 and b['Position'][1]<30];ye,yr=a['Position'][1],tops(a);tiles(k,(V((-103.6,0,13)),ZA,XA,a['Size'][0]/2,a['Size'][2],ye,yr),'Shake',0)
    for s in(-1,1):
        c=V((-103.6,ye,13+s*31.49));F=[c+V((-10.6,-2.4,0)),c+V((8.5,-2.4,0)),c+V((8.5,yr-ye-8.6,0)),c+V((0,yr-ye-.4,0)),c+V((-10.6,.6,0))]
        for e in(-1,1):poly(k,'Hull',[p+ZA*e*.24 for p in F],ZA*e,30)
        for y,h0,h1 in((.4,-10.2,8.2),(5,-5.5,5.5)):bx(k,c+V(((h0+h1)/2,y,s*.5)),XA,UP,h1-h0,.7,.5,5)
    for z in(-12,1,14,27,38):bx(k,V((-103.4,ye+.2,z)),XA,UP,16.2,.9,.9,5);k.beam(V((-103.6,ye+.4,z)),V((-103.6,yr-.5,z)),.7,.7,5,'Wood')
    b=next(b for b in named('FortRoof') if b.get('Shape')=='Ramp' and b['Tone']=='CanvasDark' and b['Position'][0]>90);y=b['Position'][1];tiles1(k,V((93.6,y,6)),ZA,XA,(b['Size'][2] if b['Size'][2]>30 else b['Size'][0])/2-.13,20.8,b['Size'][1],'Roof')
    for s in(-1,1):
        c=V((0,0,6+s*24.72));F=[V((96,y-2.6,c.z)),V((112,y-2.6,c.z)),V((112,y+1.1,c.z)),V((96,y+8.7,c.z))];[poly(k,'Hull',[p+ZA*e*.25 for p in F],ZA*e,30) for e in(-1,1)]
    for z in(-12,0,12,24):k.beam(V((95.6,y+8.0,z)),V((112.4,y+.1,z)),.8,.8,5,'Wood',w=ZA)
    c=V((101,y+6,22));skin4(k,wat(c,XA,ZA),XA,ZA,4.6,4.6,-1.6,14,'StoneDark');brick(k,c+UP*14.3,XA,ZA,(2.8,.5,2.8),'Rock',True);bx(k,c+UP*15.4,UP,XA,1.4,1.9,1.9,IRON,'Metal')
def buttresses():
    for b in named('FortRoof'):
        if b.get('Shape')!='Ramp' or b['Tone']!='RockDark':continue
        W,X,Z_,w,h,d=frame(b);k=ks('Buttress'+area(V(b['Position'])));P=[(-d/2,0),(d/2,0),(d/2,h)]
        for s in(-1,1):poly(k,'StoneDark',[W(s*w/2,y,z) for z,y in P],X*s)
        n=4
        for i in range(n):   # bahu batu berundak halus
            t0,t1=i/n,(i+1)/n;F=[W(-w/2-.12,h*t0+.1,-d/2+d*t0-.1),W(w/2+.12,h*t0+.1,-d/2+d*t0-.1),W(w/2+.12,h*t1-.12,-d/2+d*t1),W(-w/2-.12,h*t1-.12,-d/2+d*t1)];quad(k,'Rock',F,UP*d-Z_*h);G=[F[0],F[1],F[1]-UP*.4,F[0]-UP*.4];quad(k,'Rock',G,-Z_)
            for s,(p,q) in((-1,(0,3)),(1,(1,2))):quad(k,'Rock',[F[p],F[q],F[q]-UP*.4,F[p]-UP*.4],X*s)
def curtain():   # tembok keliling: batu penutup, pancang bekas, tiang penguat, retakan
    for b in named('FortWall'):
        w,h,d=b['Size'];x,_,z=b['Position'];L,D=max(w,d),min(w,d)
        if L<8 or D>5.2 or D<3.8 or tops(b)<15 or not(abs(abs(x)-112)<.2 or abs(z+90)<.2 or abs(z-102)<.2):continue
        ax=w>=d;A=XA if ax else ZA;N=(ZA if z>0 else -ZA) if ax else (XA if x>0 else -XA);k=ks('Curtain'+area(V((x,0,z))));o=V((x,0,z));t=tops(b);r=k.r
        brick(k,o+UP*(t+.02),A,N,(L/2-.15,.42,D/2+.42),'Rock',True)
        for e in(-1,1):brick(k,o+N*e*(D/2+.16)+UP*(t-5.4),A,N,(L/2-.15,.34,.24),'Rock',True)
        m=max(1,round(L/17))
        for i in range(m):
            u=((i+.5)/m-.5)*L;p=o+A*u+N*(D/2+.3);brick(k,p+UP*(4+(t-10)/2),A,N,(1.7,(t-10)/2,.36),'StoneDark');quad(k,'Rock',[p+A*s*1.7+N*q+UP*y for s,q,y in((-1,.36,t-6),(1,.36,t-6),(1,-.3,t-4.6),(-1,-.3,t-4.6))],N+UP)
            if m>1 and i<m-1 and r.random()<.7:slit(k,o+A*(u+L/m/2)+N*(D/2+.02)+UP*(t-10),N,A,4.4,1.0)
        if not(abs(z+90)<.2):
            n=int(L/2.7)
            for i in range(n):
                if r.random()<.36:continue
                u=((i+.5)/n-.5)*(L-1);H=r.uniform(2.6,4.6);l=r.uniform(-.12,.12);p=o+A*u+UP*(t+.3)+N*.4;q=p+UP*H+A*l*H*.3;c5=[(math.cos(1.2566*j),math.sin(1.2566*j)) for j in range(5)];R0=[p+(A*a+N*e)*.55 for a,e in c5];R1=[p+(q-p)*.72+(A*a+N*e)*.5 for a,e in c5]
                for j in range(5):
                    jj=(j+1)%5;nn=(A*(c5[j][0]+c5[jj][0])+N*(c5[j][1]+c5[jj][1]));k.face('Bark',[R0[j],R0[jj],R1[jj],R1[j]],[(j*.15,0),(j*.15+.15,0),(j*.15+.15,H*.15),(j*.15,H*.15)],nn);k.face('Wood',[R1[j],R1[jj],q],[k.uv('Wood',0,.2,3),k.uv('Wood',1,.2,3),k.uv('Wood',.5,.8,3)],nn+UP*.3)
            bx(k,o+N*.95+UP*(t+1.7),A,UP,L-1.2,.5,.4,5)
        if r.random()<.6:u=r.uniform(-L*.3,L*.3);crack(k,o+A*u+N*(D/2+.02)+UP*5,A,N,((0,0),(1.2,2.6),(.3,5.2),(1.9,8.6),(1.2,11)),1.2)
    k=ks('CurtainPorch')   # pelataran tangga besar
    x0,x1,z0,z1=-58,-28,-49.1,-28
    for c,A,N,L in((V((-43,0,z0)),XA,-ZA,30),(V((x0,0,-38.5)),ZA,-XA,21)):
        brick(k,c+UP*23.6+N*.12,A,N,(L/2+.2,.5,.42),'Rock',True);m=round(L/7);[corbel(k,c+A*((i-(m-1)/2)*L/m),N,A,0,22.2,1,.8,1.7) for i in range(m)]
        for i in(-1,1):brick(k,c+A*i*(L/2-1.5)+N*.32+UP*11,A,N,(1.4,7.2,.4),'StonePale')
    brick(k,V((x1+.1,23.6,z0+4.0)),ZA,XA,(3.6,.5,.4),'Rock',True) if False else None
def gate():
    b=next(b for b in named('GateHold') if b.get('Label')=='Main Gate');k=ks('MainGate');c=V(b['Position']);w,h,d=b['Size'];n=10
    for i in range(n):bx(k,c+XA*((i+.5)/n-.5)*(w-.3)+UP*(h/2+.3)+ZA*.0,UP,XA,h-.5,(w-.3)/n-(.06 if i!=4 else .16),1.5+.12*(i%2),(5,6,7,5,6)[i%5],'Hull')
    for y in(2.2,6.6,11):
        for s in(-1,1):
            for e in(-1,1):bx(k,c+XA*s*4.5+UP*y+ZA*e*.95,XA,UP,7.9,.85,.24,IRON,'Metal')
    for s in(-1,1):
        for e in(-1,1):bx(k,c+XA*s*1.2+UP*5+ZA*e*1.1,UP,XA,1.5,.4,.4,IRON,'Metal')
    b=next(b for b in named('GateHold') if b.get('Label')=='Postern');k=ks('PosternGate');c=V(b['Position']);w,h,d=b['Size'];n=5
    for i in range(n):bx(k,c+ZA*((i+.5)/n-.5)*(d-.3)+UP*(h/2+.3),UP,ZA,h-.5,(d-.3)/n-.06,1.5+.12*(i%2),(6,5,7,5,6)[i%5],'Hull')
    for y in(2.4,9.4):
        for e in(-1,1):bx(k,c+UP*y+XA*e*.95,ZA,UP,d-.9,.8,.24,IRON,'Metal')
    for e in(-1,1):bx(k,c+UP*5.6+ZA*3.2+XA*e*1.0,UP,ZA,1.3,.4,.4,IRON,'Metal')
    k=ks('GateHouse')
    for x,h in((-16,38),(16,42)):   # dua menara gerbang beda atap
        o=V((x,0,-90));T=4+h-.5
        for N,A in SIDES:
            hf=7 if N.x else 7.5;corbel(k,o,N,A,hf,T-2.4,4,1.0,1.8);c=o+N*(hf+.02)
            if abs(N.x)>.5:slit(k,c+UP*16,N,A,5,1.2)
            if N.z<.5:slit(k,c+UP*30,N,A,4.6,1.2)
            brick(k,c+UP*23+N*.16,A,N,(hf if N.x else 7.3,.45,.3),'Rock',True)
        s=SP(x,-90);y=s['Position'][1]
        if x<0:q=shingle_spire(k,x,-90,19,y,15,'Roof',7);finial(k,q,4)
        else:q=shingle_spire(k,x,-90,19,y,15,'Roof',7,{(0,1),(0,2),(3,2)});crownest(k,q-UP*1.2,6,2.4)
        for s_ in(-1,1):brick(k,o+V((s_*6.7,7.4,-7.7)),XA,ZA,(.9,3.4,.4),'StoneDark')
        p=o+V((0,12.6,-8.9));k.beam(p+UP*1.6+ZA*1.4,p+UP*1.6-ZA*.3,.42,.42,IRON,'Metal');lantern(k,p)
    c=V((0,4,-92.5));archfill(k,c+ZA*.75,-ZA,XA,18,13,.82,4.2,'StoneDark')
    n=9
    for i in range(n):a=math.pi*(i+.5)/n;p=c+XA*math.cos(a)*9.75+UP*(8.8+math.sin(a)*5.05)-ZA*.05;X_=(XA*-math.sin(a)*9.6+UP*math.cos(a)*4.9).normalized();brick2(k,p,X_,-ZA,(1.35,.75,.42+.13*(i%2)),'Rock')
    o=V((0,0,-90));[corbel(k,o+XA*u,-ZA,XA,2.55,22.7,1,1.1,1.8) for u in(-6,-2,2,6)];[slit(k,V((u,27.6,-93.52)),-ZA,XA,3.2,.9) for u in(-6,6)]
    for u in(-7,-2.4,2.4,7):brick(k,V((u,32.1,-90)),XA,ZA,(1.4,1.2,3.0),'StoneDark')
    c=V((-114,4,70));archfill(k,c+XA*.0,-XA,ZA,10,12,.1,.1,'StoneDark') if False else None;brick(k,V((-114.2,16.7,70)),ZA,XA,(6.2,.7,.5),'Rock',True);[brick(k,V((-114.2,10,70+s*5.8)),ZA,XA,(.7,6,.45),'Rock') for s in(-1,1)]
# ---------- menara meriam ----------
def cannontowers():
    B=named('Watchtower');G=named('Cannon');n=0
    for q in range(4):
        L=B[q*9:q*9+9];foot,body,r1,r2,deck,*cor=L;nm='ABCD'[q];x,_,z=body['Position'];o=V((x,0,z));top=deck['Position'][1];W=W0;w=body['Size'][0];cut=tops(r1);k=ks('Drum'+area(o));W=wat(o,XA,ZA);h0=tops(foot);IN=lambda N:o.x*N.x+o.z*N.z<0
        skin4(k,W,XA,ZA,31.4,31.4,-4,h0-1.6,'StoneDark',.3);[quad(k,'Rock',[W(*p) for p in P],N+UP) for N,P in ((-ZA,((-16,h0-1.6,-16),(16,h0-1.6,-16),(13.4,h0+1.2,-13.4),(-13.4,h0+1.2,-13.4))),(ZA,((-16,h0-1.6,16),(16,h0-1.6,16),(13.4,h0+1.2,13.4),(-13.4,h0+1.2,13.4))),(XA,((16,h0-1.6,-16),(16,h0-1.6,16),(13.4,h0+1.2,13.4),(13.4,h0+1.2,-13.4))),(-XA,((-16,h0-1.6,-16),(-16,h0-1.6,16),(-13.4,h0+1.2,13.4),(-13.4,h0+1.2,-13.4))))];ring_course(k,W,XA,ZA,31.4,31.4,h0-1.8,.7,.3)
        skin4(k,W,XA,ZA,w,w,h0-1,cut,'Stone',0,'Paving');ring_course(k,W,XA,ZA,w,w,cut-1.1,2.2,1.1,'RockDark')   # kaki yang tersisa setelah runtuh
        for i in range(7):a=i*.9;cobble(k,W(math.cos(a)*(3+i),cut,math.sin(a)*(3+i)),1.6,.7,k.r,'RockDark')
        u=ks('CannonTower'+nm);y0=cut+.05;skin4(u,W,XA,ZA,w-.3,w-.3,y0,top+.1,'Stone');quad(u,'Hull',[W(a*13,y0,c*13) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP,30)
        ring_course(u,W,XA,ZA,w-.3,w-.3,r2['Position'][1]+1.1,2.0,1.1,'RockDark')
        planks_flat(u,x-17,x+17,z-17,z+17,top+2.6,True,q%2==0,FLOORB,2.8);planks_flat(u,x-17,x+17,z-17,z+17,top+.2,False,q%2==0,CEILB,3.4)
        for N,A in SIDES:
            F=[W(0,0,0)+N*17+A*s*17+UP*y for s,y in((-1,top+.2),(1,top+.2),(1,top+2.6),(-1,top+2.6))];u.face('Hull',F,[u.uv('Hull',i*34,.05+.9*j,5) for i,j in((0,0),(1,0),(1,1),(0,1))],N)
            m=5
            for i in range(m):corbel(u,o+A*(i-2)*6,N,A,13.35,top-1.6,1,3.0,3.4,'RockDark',.8)
        for b in cor:
            c=V(b['Position']);brick(u,c+UP*2.6,XA,ZA,(3,2.7,3),'Stone');brick(u,c+UP*5.55,XA,ZA,(3.4,.35,3.4),'Rock',True)
        N,A=max(SIDES,key=lambda s:s[0].dot(-o));door(k,W(0,0,0)+N*15.95+UP*4.3,N,A,4.6,7,True) if False else None
        for j,(N,A) in enumerate(SIDES):
            c=o+N*(w/2);mid=(cut+r2['Position'][1])/2
            if q==0:   # A: pilar penguat & kain
                for s in(-1,1):brick(u,c+A*s*9.5+N*.25+UP*(cut+(top-cut)*.5-1),A,N,(1.7,(top-cut)/2-3,.6),'StoneDark')
                slit(u,c+UP*mid-N*.14,N,A,6,1.4);[slit(u,c+A*s*5+UP*(r2['Position'][1]+7)-N*.14,N,A,4.4,1.2) for s in(-1,1)]
                if j in(0,3):cloth(u,c+UP*(r2['Position'][1]-.6)+N*.2,A,N,6,14,3)
            elif q==1:   # B: rangka kayu & jendela tingkap
                for s in(-1,1):bx(u,c+A*s*11.6+N*.1+UP*(cut+top)/2,UP,A,top-cut-.4,1.2,1.0,5);k_=u;u.beam(c+A*s*11+UP*(cut+.6)+N*.15,c+A*s*1.2+UP*(r2['Position'][1]-.3)+N*.15,.9,.6,6,'Wood',w=A)
                window(u,c-N*.12+UP*(r2['Position'][1]+7),N,A,4,4.6)
            elif q==2:   # C: menara tertinggi, celah berpasangan & lis ganda
                [slit(u,c+A*s*4.5+UP*(mid+4*s*(1 if j%2 else -1))-N*.14,N,A,5,1.2) for s in(-1,1)];slit(u,c+UP*(r2['Position'][1]+8)-N*.14,N,A,6,1.6);brick(u,c+N*.1+UP*(cut+9),A,N,(13.6 if N.x else 13.3,.6,.4),'Rock',True);brick(u,c+N*.1+UP*(top-6),A,N,(13.6 if N.x else 13.3,.6,.4),'Rock',True)
            else:   # D: setengah jadi, ditambal papan kapal
                patch(u,c+A*(3-j*2)+UP*(cut+7)-N*.1,A,N,13,9,5);slit(u,c+A*(-7+j)+UP*(r2['Position'][1]+5)-N*.14,N,A,4,1.2)
        for j,(N,A) in enumerate(SIDES):
            c=o+N*(w/2);slit(k,c+UP*(h0+7+j*1.5),N,A,4.6,1.2) if not IN(N) or h0+12>28 else None
            if j%2==q%2 and not IN(N):crack(k,c+A*(5-q*3)+UP*(h0+2),A,N,((0,0),(1.5,3),(.5,6.4),(2.2,10)),1.2)
        if q==1:   # atap sirap di atas tiang
            for a in(-1,1):
                for c in(-1,1):bx(u,W(a*13.9,top+11.6,c*13.9),UP,XA,8,1.3,1.3,5);[u.beam(W(a*13.9-(a*e*3.4 if e else 0),top+15.2,c*13.9-(0 if e else c*3.4)),W(a*13.9,top+11.8,c*13.9),.6,.6,6,'Wood') for e in(0,1)]
            for s in(-1,1):bx(u,W(0,top+15.8,s*13.9),XA,UP,30,1.0,1.0,5);bx(u,W(s*13.9,top+15.7,0),ZA,UP,28.6,1.0,1.0,5)
            q_=shingle_spire(u,x,z,35,top+16.4,15,'Shake',9,{(0,3),(0,4),(1,2)});finial(u,q_,4)
        elif q==2:crownest(u,W(0,top+6.5,0),17,3.2);[rope(u,W(0,top+21,0),W(a*13,top+8,c*13),1,.13) for a in(-1,1) for c in(-1,1)]
        elif q==3:   # derek tukang
            bx(u,W(0,top+11,0),UP,XA,17,1.4,1.4,5);u.beam(W(0,top+17.5,0),W(-10.5,top+21,9.6),1.0,1.0,6,'Wood');u.beam(W(0,top+12,0),W(-6,top+19.2,5.5),.7,.7,5,'Wood');rope(u,W(-10.3,top+20.7,9.4),W(-10.3,top+7,9.4),0,.13);brick(u,W(-10.3,top+5.6,9.4),XA,ZA,(1.5,1.3,1.1),'Rock',True);[u.beam(W(a*3.4,top+2.6,c*3.4),W(a*.4,top+9,c*.4),.6,.6,6,'Wood') for a in(-1,1) for c in(-1,1)]
        else:   # A: tiang bendera layar kumal
            bx(u,W(0,top+12,0),UP,XA,19.5,1.1,1.1,6);p=W(0,top+20.6,0);S_=7;f=lambda i,v:p+XA*(i*1.75+.6)*(-1)-UP*(v*7.4*(1-.05*i)+.35*math.sin(i*1.2)+.12*i)+ZA*.5*math.sin(i*1.1)
            for i in range(S_):flat(u,[f(i,0),f(i+1,0),f(i+1,1-.13*(i%2)),f(i,1-.13*((i+1)%2))],CREAM,ZA)
        shot_pile(u,W(0,top+2.62,0) if q in(1,) else W(4,top+2.62,3),XA,ZA)
        for b in G[q*2:q*2+2]:n+=1;gun(f'TowerGun{nm}{(n-1)%2+1}',b,True)
# ---------- lantai & perabot ----------
def joists():   # balok langit-langit + gelagar di atas tiang
    D=[(lo_(b),hi_(b)) for b in named('UpperDeck') if b['Tone']=='Hull'];solid_=lambda x,z,y,p=.75:any(a[1]<y+.6<c[1] and a[0]+.0<x<c[0] and a[2]<z-p+1.5*0 and z+p<c[2] or a[1]<y+.6<c[1] and a[0]<x<c[0] and a[2]<z<c[2] for a,c in D)
    def run(k,p0,A,L,y,W,T,band):
        s=None;n=int(L/1);pts=[]
        for i in range(n+2):
            p=p0+A*min(i,L);S_=A.cross(UP)*.7;ok=i<=n and all(any(a[0]<q.x<c[0] and a[2]<q.z<c[2] and abs(a[1]-y)<.1 for a,c in D) for q in(p+S_,p-S_))
            if ok and s is None:s=min(i,L)
            if not ok and s is not None:
                e=i-1
                if e-s>2:bx(k,p0+A*(s+e)/2+UP*(y-T/2),A,UP,e-s,T,W,band)
                s=None
    for K,n in((WK,7),(EK,5)):
        x1,x2,z1,z2=K
        for i in range(1,n):
            y=LV[i]-2;k=ks('Joist%d%s'%(i,'W' if K is WK else 'E'));m=10
            for j in range(m):z=z1+2+(z2-z1-4)*(j+.5)/m;run(k,V((x1+1.8,0,z)),XA,x2-x1-3.6,y,.9,1.2,(5,6)[j%2])
            for b in[b for b in BL if b['Name'] in('UpperPost','Post') and 3<b['Size'][0]<3.5 and x1<b['Position'][0]<x2 and z1<b['Position'][2]<z2 and abs(b['Position'][1]-LV[i-1])<1]:run(ks('Joist%d%s'%(i,'W' if K is WK else 'E')),V((b['Position'][0],0,z1+1.8)),ZA,z2-z1-3.6,y-1.2,1.5,1.4,5);break
    for i,x in enumerate(range(-74,80,11)):run(ks('JoistHall'),V((x,0,64)),ZA,36.2,22,1.0,1.3,5)
    y=LV[5]-2;x1,x2,z1,z2=EK;k=ks('Joist5E')   # langit-langit loteng meriam (di bawah teras)
    for j in range(8):z=z1+3+(z2-z1-6)*(j+.5)/8;bx(k,V((62,y-.7,z)),XA,UP,60.2,1.4,1.1,5)
    k=ks('Joist7W')
    for j in range(9):z=WK[2]+3+(WK[3]-WK[2]-6)*(j+.5)/9;bx(k,V((-60,142.4,z)),XA,UP,62.4,1.5,1.1,5)
def walldress():   # tiang & palang kayu tipis di dinding dalam tiap ruangan menara, plus kain dan tombak silang di atas kepala
    WIN,DOOR=openings()
    for K,n in((WK,7),(EK,5)):
        x1,x2,z1,z2=K
        for i in range(n):
            y0,y1=LV[i]+.0,LV[i]+17.9;k=ks('Dress%d%s'%(i,'W' if K is WK else 'E'));t=2. if i==0 else 1.7
            for j in range(4):
                c,N,A,L=side(K,j);I=-N;c=c+I*t;H=[h for h in holes_on(WIN,DOOR,c-I*t+N*1.7,N,A,y0,y1)];half=L/2-5.4;m=max(3,round(2*half/13))
                def ok(a,b,v0,v1):return not any(h[0]<b and h[1]>a and h[2]<v1 and h[3]>v0 for h in H)
                for q in range(m+1):
                    u=-half+2*half*q/m
                    if ok(u-.8,u+.8,y0,y1) and not any(st(c+A*u+I*1.2,y0+6)):bx(k,c+A*u+I*.2+UP*(y0+y1)/2,UP,A,y1-y0,1.1,.44,5)
                for v in(13.6,):
                    for a,b in spans([h[:2] for h in H if h[2]<y0+v+.4<h[3]+.4],-half,half,1):bx(k,c+A*(a+b)/2+I*.01+UP*(y0+v),A,UP,b-a,.8,.30,6)
                u=half*(-.55,.35,.6,-.2)[(i+j)%4];w=5.
                if ok(u-w/2-.8,u+w/2+.8,y0+5,y0+14) and not any(st(c+A*u+I*1.2,y0+8)):
                    if (i+j)%3==0:cloth(k,c+A*u+I*.42+UP*(y0+13),A,I,w,7,2)
                    elif (i+j)%3==1:
                        for s in(-1,1):p=c+A*u+I*(.48+.18*(s>0))+UP*(y0+10);d=(A*s+UP*.9).normalized();k.beam(p-d*4,p+d*3.6,.26,.2,3,'Wood',w=A);k.beam(p+d*3.6,p+d*4.7,.5,.12,IRON,'Metal',w=A)
                        k.lathe(tuple(c+A*u+I*.5+UP*(y0+10)),[(0,0)]*0,8,1) if False else bx(k,c+A*u+I*.80+UP*(y0+9.9),(A+UP).normalized(),(A-UP).normalized(),2.3,2.3,.24,5,'Hull')
def st(p,y):   # tangga / pagar tangga menempel di situ
    for b in BL:
        if b['Name'] in('UpperRamp','Ramp') and b.get('Tone')=='RockDark':
            a,c=b['Position'],b['Size'];sx,sz=(c[0],c[2]) if (b.get('Yaw') or 0)%180==0 else (c[2],c[0]);yield abs(p.x-a[0])<sx/2 and abs(p.z-a[2])<sz/2 and a[1]-3<y<a[1]+c[1]+6
def posts():
    for b in BL:
        if b['Name'] in('UpperPost','Post') and 3<b['Size'][0]<3.5 and b['Size'][1]<25 and b['Position'][2]>-100:
            w,h,d=b['Size'];p=V(b['Position']);k=ks('PostIn'+area(p));bx(k,p+UP*h/2,UP,XA,h,w-.2,d-.2,5);bx(k,p+UP*1.2,UP,XA,2.0,w+.3,d+.3,6);T=h-(.2 if h<20 else .1)
            if h<20:bx(k,p+UP*(T-3.4),UP,XA,1.0,w+.5,d+.5,6);[k.beam(p+UP*(T-6.6)+A*s*1.5,p+UP*(T-2.6)+A*s*4.6,.8,.9,6,'Wood') for A in(ZA,) for s in(-1,1)]
def crate1(k,W,X,Z_,x,y,z,w,h,d,band=1):
    bx(k,W(x,y+h/2,z),X,Z_,w-.5,d-.5,h-.26,band,'Hull')
    for a in(-1,1):
        for c in(-1,1):bx(k,W(x+a*(w/2-.25),y+h/2,z+c*(d/2-.25)),UP,X,h,.5,.5,5)
    for c in(-1,1):k.beam(W(x-w/2+.5,y+.4,z+c*(d/2-.23)),W(x+w/2-.5,y+h-.4,z+c*(d/2-.23)),.5,.2,6,'Wood',w=UP)
def barrel1(k,p,h=4.,r=1.5,band=1):
    k.lathe(tuple(p),[(0,0),(r*.82,0),(r,h*.5),(r*.82,h),(0,h)],9,band,'Hull',True,True)
    for y in(.2,.74):q=r*(.82+.18*(1-abs(y-.5+.0)*2))+.15;k.lathe(tuple(V(p)+UP*h*y),[(q-.2,0),(q,0),(q,h*.07),(q-.2,h*.07)],9,IRON)
def sack(k,p,r=1.3,h=1.5):k.lathe(tuple(p),[(0,0),(r*.8,0),(r*1.02,h*.3),(r*.86,h*.72),(r*.3,h*.9),(r*.42,h*1.08),(0,h*.98)],7,CREAM,'Canvas')
def chest(k,W,X,Z_,x,y,z,w,h,d,gold=False):
    bx(k,W(x,y+h*.3,z),X,Z_,w,d,h*.6,2,'Hull');n=5;P=[W(0,0,0)*0+UP*0 for _ in range(1)]
    S=[(-math.cos(math.pi*i/n)*d/2,h*.6+math.sin(math.pi*i/n)*h*.4) for i in range(n+1)]
    for (z0,y0),(z1,y1) in zip(S,S[1:]):F=[W(x-w/2,y+y0,z+z0),W(x+w/2,y+y0,z+z0),W(x+w/2,y+y1,z+z1),W(x-w/2,y+y1,z+z1)];k.face('Hull',F,[k.uv('Hull',0,.1,6),k.uv('Hull',w,.1,6),k.uv('Hull',w,.9,6),k.uv('Hull',0,.9,6)],UP*(y0+y1-h*1.1)+Z_*(z0+z1))
    for s in(-1,1):k.face('Hull',[W(x+s*w/2,y+b,z+a) for a,b in S],[k.uv('Hull',a,.5,6) for a,b in S],X*s)
    for s in(-.33,.33):
        for (z0,y0),(z1,y1) in zip(S,S[1:]):k.beam(W(x+s*w,y+y0+.1,z+z0*1.02),W(x+s*w,y+y1+.1,z+z1*1.02),.5,.26,IRON,'Metal',w=X)
    bx(k,W(x,y+h*.58,z-d/2-.1),X,UP,.8,.9,.3,OCHRE if gold else IRON,'Canvas' if gold else 'Metal')
def goods(k,b,v=None):   # peti / tong / karung bertumpuk mengisi kotak kolisinya
    W,X,Z_,w,h,d=frame(b);g=.5;H=h-g;r=k.r;v=r.randrange(4) if v is None else v
    if v==0:
        a=H*.56;crate1(k,W,X,Z_,0,g,0,w-.2,a,d-.2,r.choice((0,1,2)));crate1(k,W,X,Z_,-w*.16,g+a+.02,-d*.1,w*.62,H-a,d*.66,r.choice((0,3,7)));barrel1(k,W(w*.32,g+a,d*.28),H*.38,min(w,d)*.15)
    elif v==1:
        n=(max(1,round(w/3.2)),max(1,round(d/3.2)));R_=min(w/n[0],d/n[1])/2-.08;hh=H/2 if H>5 else H
        for j in range(round(H/hh)):
            for i in range(n[0]):
                for m in range(n[1]):
                    if j and (i+m)%3==2:continue
                    barrel1(k,W((i+.5)/n[0]*w-w/2,g+hh*j,(m+.5)/n[1]*d-d/2),hh-.04,R_,r.choice((1,2,0)))
    elif v==2:
        a=H/2
        for j in range(2):
            for s in(-1,1):
                if j==0:crate1(k,W,X,Z_,s*w/4,g,0,w/2-.12,a-.05,d-.2,r.choice((0,1,2,7)))
                else:crate1(k,W,X,Z_,0,g+a,s*d/4,w-.3,a-.05,d/2-.12,r.choice((0,1,2,7)))
        F=[W(-w/2-.12,h+.12,-d/2-.12),W(w/2+.12,h+.12,-d/2-.12),W(w/2+.12,h+.12,d/2+.12),W(-w/2-.12,h+.12,d/2+.12)];flat(k,F,CREAM,UP)
        for e in(-1,1):flat(k,[W(-w/2-.1,h+.12,e*(d/2+.2)),W(w/2+.1,h+.12,e*(d/2+.2)),W(w/2,h-1.9,e*(d/2+.26)),W(-w/2,h-1.3,e*(d/2+.26))],CREAM,Z_*e)
    else:
        a=H*.5;crate1(k,W,X,Z_,-w/4,g,0,w/2-.1,H*.94,d-.3,r.choice((0,1,2)));n=max(2,round(d/2.4))
        for j in range(3):
            for i in range(n-(j>1)):sack(k,W(w*.25+r.uniform(-.2,.2),g+j*1.5,(i+.5)/n*d-d/2),min(w*.24,1.6),1.75)
def rack(k,b):   # rak senjata: tombak, pedang, senapan
    W,X,Z_,w,h,d=frame(b);g=.5;ax=w>=d;L,D=max(w,d),min(w,d);A,N=(X,Z_) if ax else (Z_,X);P=lambda u,y,v:W(u,y,v) if ax else W(v,y,u);r=k.r
    bx(k,P(0,g+.5,0),A,N,L-.3,D-.1,1.0,6,'Hull');bx(k,P(0,h*.56,0),A,UP,L-.4,h*.82,.35,5,'Hull')
    for s in(-1,1):bx(k,P(s*(L/2-.3),h/2+.2,0),UP,A,h-.4,.6,D-.3,5)
    for y in(.42,.8):bx(k,P(0,h*y,0),A,N,L-.8,D*.54-.4,.4,6)
    for e in(-1,1):
        n=int(L/1.5)
        for i in range(n):
            u=((i+.5)/n-.5)*(L-1.6);v=e*D*.27;t=(i+(e>0))%3
            if t==0:k.beam(P(u,g+1,v),P(u,h-.9,v),.22,.22,3,'Wood');k.lathe(tuple(P(u,h-1.0,v)),[(.24,0),(0,1.0)],4,IRON,smooth=False)
            elif t==1:bx(k,P(u,g+3.4,v),UP,A,3.8,.42,.12,IRON,'Metal');bx(k,P(u,g+1.9,v),A,N,1.3,.4,.4,5)
            else:k.beam(P(u,g+1.1,v),P(u,h-2.2,v),.5,.5,5,'Wood');k.beam(P(u,h-3.4,v),P(u,h-.8,v),.22,.22,IRON,'Metal')
def shelf(k,b,kind='book'):
    W,X,Z_,w,h,d=frame(b);g=.5;ax=w>=d;L,D=max(w,d),min(w,d);A,N=(X,Z_) if ax else (Z_,X);P=lambda u,y,v:W(u,y,v) if ax else W(v,y,u);r=k.r;n=3 if h>6.5 else 2;H=h-g
    bx(k,P(0,g+H/2,0),A,UP,L-.6,H-.8,.35,5,'Hull')
    for s in(-1,1):bx(k,P(s*(L/2-.38),g+H/2,0),UP,A,H,.5,D-.1,6,'Hull')
    if L>9:bx(k,P(0,g+H/2,0),UP,A,H-.9,.4,D-.6,6,'Hull')
    for i in range(n+1):bx(k,P(0,g+.33+(H-.7)*i/n,0),A,N,L-1.0,D-.34,.4,5,'Hull')
    for i in range(n):
        y=g+.54+(H-.7)*i/n
        for e in(-1,1):
            u=-L/2+1.0
            while u<L/2-1.2:
                if abs(u)<.7 and L>9:u=.7
                q=r.random();c=r.choice((CREAM,OCHRE,BLUE,CREAM))
                if kind=='map' or q<.35:tube(k,[P(u+.4,y+.4,e*.4),P(u+.4,y+.4,e*(D/2-.3))],[.36,.36],6,'Canvas',band=CREAM);u+=.95
                elif q<.75:hh=r.uniform(1.0,1.5);bx(k,P(u+.5,y+hh/2,e*D*.26),A,UP,.95,hh,D*.34,r.choice((1,5,6,0)),'Hull');u+=1.1
                else:barrel1(k,P(u+.6,y,e*D*.26),1.3,.55,2);u+=1.5
def table(k,b,kind):
    W,X,Z_,w,h,d=frame(b);g=.5;H=h-g;ax=w>=d;L,D=max(w,d),min(w,d);A,N=(X,Z_) if ax else (Z_,X);P=lambda u,y,v:W(u,y,v) if ax else W(v,y,u);r=k.r;tt=h-.55;tw=D-.2
    n=max(2,round(tw/1.7))
    for i in range(n):bx(k,P(0,tt-.2,((i+.5)/n-.5)*tw),A,N,L-.2-.3*(i%2),tw/n-.06,.42,(1,2,0,7)[i%4],'Hull')
    for s in(-1,1):
        bx(k,P(s*(L/2-1.4),(g+tt-.4)/2,0),UP,A,tt-.4-g,1.0,tw*(.62 if kind!='dine' else .4),5);bx(k,P(s*(L/2-1.4),g+.3,0),N,A,tw*(.86 if kind!='dine' else .5),1.2,.6,6)
    bx(k,P(0,g+1.1,0),A,UP,L-3,.6,.5,6)
    if kind=='dine':
        for s in(-1,1):   # bangku
            v=s*(D/2-1.0);bx(k,P(0,g+1.75,v),A,N,L-.4,1.4,.35,(0,7)[s>0],'Hull');[bx(k,P(q*(L/2-1.6),g+.8,v),UP,A,1.6,.8,1.1,5) for q in(-1,1)]
        m=int(L/3.2)
        for i in range(m):
            u=((i+.5)/m-.5)*(L-1.5)
            for s in(-1,1):k.lathe(tuple(P(u+.3*s,tt+.02,s*tw*.28)),[(0,.02),(.62,.05),(.8,.2),(.0,.2)],8,IRON,smooth=False);k.lathe(tuple(P(u+.3*s,tt+.2,s*tw*.28)),[(.0,0),(.42,.02),(.36,.3),(0,.42)],6,1,'Hull') if (i+s)%2 else None   # piring + roti
            if i%2==0:k.lathe(tuple(P(u,tt,0)),[(0,0),(.55,0),(.75,.45),(.6,.55),(0,.4)],8,IRON)
    elif kind=='map':
        bx(k,P(0,tt+.06,0),A,N,L*.72,D*.72,.1,CREAM,'Canvas')
        for i in range(6):bx(k,P(((i%3-1)*.24+r.uniform(-.02,.02))*L,tt+.2,(i//3-.5)*.36*D),A+N*r.uniform(-.3,.3),N,r.uniform(1,2.2),r.uniform(.8,1.3),.1,(OCHRE,BLUE)[i%2],'Canvas')
        for i in range(5):p=P(r.uniform(-.3,.3)*L,tt+.1,r.uniform(-.3,.3)*D);k.beam(p,p+UP*.75,.16,.16,IRON,'Metal')
        tube(k,[P(-L*.4,tt+.36,-D*.36),P(-L*.4,tt+.36,D*.3)],[.34,.34],6,'Canvas',band=CREAM)
    elif kind=='desk':
        for s in(-1,1):bx(k,P(s*(L/2-1.2),(g+tt)/2-.3,0),UP,A,tt-g-.6,2.0,D-.5,6,'Hull')
        bx(k,P(-.4,tt+.06,0),A,N,2.8,2.2,.1,CREAM,'Canvas');bx(k,P(1.8,tt+.3,.8),A,N,1.2,1.6,.55,0,'Hull');bx(k,P(1.8,tt+.75,.8),A,N,1.0,1.4,.3,6,'Hull')
    else:   # meja kerja senjata
        for i in range(5):bx(k,P(-L*.36+i*L*.18,tt+.1,r.uniform(-.2,.2)*D),A+N*r.uniform(-.8,.8),N,3.2,.36,.12,IRON,'Metal')
        k.lathe(tuple(P(L*.36,tt,D*.2)),[(0,0),(.7,0),(.7,.5),(0,.5)],8,0,'Metal')
def bed(k,W,X,Z_,x,z,w,d,y0,h):   # tempat tidur susun; panjang ke z
    r=k.r
    for a in(-1,1):
        for c in(-1,1):bx(k,W(x+a*(w/2-.3),y0+h/2,z+c*(d/2-.3)),UP,X,h,.55,.55,5)
    for y in((1.0,h-1.5) if h>4.5 else (1.1,)):
        bx(k,W(x,y0+y,z),Z_,X,d-.3,w-.5,.4,6,'Hull')
        for a in(-1,1):bx(k,W(x+a*(w/2-.3),y0+y+.07,z),Z_,UP,d-1.1,.8,.32,5)
        bx(k,W(x,y0+y+.5,z),Z_,X,d-1.1,w-1.1,.55,CREAM,'Canvas');bx(k,W(x,y0+y+.86,z-d*.36+.22),X,Z_,w-1.8,1.6,.4,CREAM,'Canvas');bx(k,W(x,y0+y+.76,z+d*.14),Z_,X,d*.5,w-.9,.3,(BLUE,OCHRE)[r.random()<.3],'Canvas')
def sails(k,b):   # gulungan layar bertumpuk
    W,X,Z_,w,h,d=frame(b);g=.5;ax=w>=d;L,D=max(w,d),min(w,d);P=lambda u,y,v:W(u,y,v) if ax else W(v,y,u);R_=D/4-.05;r=k.r
    for j,(vs,y) in enumerate((((-1,1),g+R_),((0,),g+R_*2.62))):
        for v in vs:
            e=r.uniform(-.3,.3);tube(k,[P(-L/2+.3+e,y,v*R_),P(0,y+.05,v*R_),P(L/2-.3+e,y,v*R_)],[R_*.94,R_,R_*.92],8,'Canvas',band=CREAM)
            for u in(-.3,.05,.34):tube(k,[P((u+.035*(v+1+j*3))*L-.2,y,v*R_),P((u+.035*(v+1+j*3))*L+.2,y,v*R_)],[R_+.18]*2,8,'Canvas',band=OCHRE)
KIND={(-52,-14,1):'rack',(-88,-14,1):'rack',(-60,44,1):'work',(-66,20,2):'map',(-88,16,2):'maps',(-50,-20,2):'shelf',(-88,-14,3):'bed',(-70,-14,3):'bed',(-52,-14,3):'bed',(-40,24,3):'desk',(-68,54,4):0,(-36,-6,4):2,(-40,30,4):1,(-86,54,4):'loot',(-74,-16,4):3,(-76,-14,5):'desk',(-58,-16,5):'shelf',(-38,54,5):'loot',(-88,20,5):'shelf',(-60,50,6):'loot',(-40,-16,6):0,(-64,-16,6):'loot',
    (62,4,1):'dine',(62,38,1):'dine',(88,-13,1):'shelf',(-10,78,1):'dine',(24,78,1):'dine',(-62,82,1):'dine',(62,84,1):'dine',(64,34,2):'map',(72,-15,2):'maps',(88,52,2):0,(44,24,3):'sails',(64,54,3):'sails',(74,-14,3):3,(86,10,4):'shot',(38,2,4):1,(60,54,4):'rack',(86,54,4):2}
def props():
    for b in named('UpperProp'):
        x,y,z=b['Position'];i=round((y+.5-4)/20);k=ks('Prop'+area(V((x,y,z))));v=KIND.get((round(x),round(z),i),2)
        if isinstance(v,int):goods(k,b,v)
        elif v=='rack':rack(k,b)
        elif v in('shelf','maps'):shelf(k,b,'map' if v=='maps' else 'book')
        elif v in('map','work','desk','dine'):table(k,b,v)
        elif v=='sails':sails(k,b)
        elif v=='bed':W,X,Z_,w,h,d=frame(b);bed(k,W,X,Z_,0,0,w,d,.5,h-.5) if w<6 else [bed(k,W,X,Z_,s*w/4,0,w/2-.2,d,.5,h-.5) for s in(-1,1)]
        elif v=='shot':
            W,X,Z_,w,h,d=frame(b);crate1(k,W,X,Z_,0,.5,0,w-.1,h-2.6,d-.1,5)
            for j,(m,y_) in enumerate(((3,h-1.45),(2,h-.55))):
                for p in range(m):
                    for q in range(m):k.lathe(tuple(W((p-(m-1)/2)*1.9,y_-.55,(q-(m-1)/2)*1.9)),[(0,-.95),(.82,-.45),(.95,0),(.82,.45),(0,.95)],7,IRON)
        else:   # jarahan: peti kayu, karung, sedikit logam
            W,X,Z_,w,h,d=frame(b);g=.5;H=h-g;chest(k,W,X,Z_,-w*.2,g,0,w*.56,H*.62,d*.62,True);crate1(k,W,X,Z_,w*.3,g,-d*.18,w*.36,H*.8,d*.55,0);barrel1(k,W(w*.3,g,d*.31),H*.62,min(w,d)*.17,2);sack(k,W(-w*.3,g,d*.38),1.5,1.8);sack(k,W(-w*.02,g,d*.38),1.3,1.6);chest(k,W,X,Z_,-w*.24,g+H*.62,0,w*.36,H*.36,d*.42)
            bx(k,W(0,g+.35,-d*.4),X,Z_,w*.8,d*.16,.7,6,'Hull')
    for b in named('Bunks'):
        W,X,Z_,w,h,d=frame(b);k=ks('Prop'+area(V(b['Position'])));g=.5
        if h>6:e=.35*(1 if X.x>0 else -1) if b['Position'][0]<-100 else 0;bed(k,W,X,Z_,e,0,w-2*abs(e),d,g,h-g);continue   # ranjang barak: denahnya menempel ke dalam dinding
        n=max(2,round(w/4));crate1(k,W,X,Z_,0,g,d*.36,w-.1,h-g,d*.24,6)
        for y0,y1,e,q in((g,g+.5,0,5),(g+.5,h-1.2,.25,6),(h-1.2,h-.8,0,5)):bx(k,W(0,(y0+y1)/2,-d*.13),X,Z_,w-.1-2*e,d*.72-2*e,y1-y0,q,'Hull')   # dipan tinggi berlaci
        for i in range(n):x=((i+.5)/n-.5)*w;bx(k,W(x,h-.55,-d*.14),Z_,X,d*.66,w/n-.5,.5,CREAM,'Canvas');bx(k,W(x,h-.2,d*.08),X,Z_,w/n-1,1.2,.4,CREAM,'Canvas');bx(k,W(x,h-.26,-d*.28),Z_,X,d*.34,w/n-.22,.3,(BLUE,OCHRE,BLUE)[i%3],'Canvas')
    for j,b in enumerate(named('Crates')):goods(ks('Stores'+area(V(b['Position']))),b,(0,1,2,3,0,2,1,3)[j%8] if not(b['Position'][0]>34 and abs(b['Position'][2]-20)<38 and b['Position'][0]<76) else 1)
    for b in named('LogPile'):logpile(ks('Stores'),b)
    k=ks('Cage')   # kurungan: tiga sisi jeruji, sisi depan terbuka
    for b in named('Cage'):
        w,h,d=b['Size'];ax=w>d;A=XA if ax else ZA;L=max(w,d);o=V(b['Position']);n=9
        for i in range(n):bx(k,o+A*((i/(n-1)-.5)*(L-.6))+UP*(h/2),UP,A,h-.8,.36,.36,IRON,'Metal')
        for y in(1.1,h*.52,h-.3):bx(k,o+UP*y,A,UP,L,.6,.62,IRON,'Metal')
def lamps():
    F=[(lo_(b),hi_(b)) for b in BL if b['Name'] in('FortBase','FortWall','FortUpper','GateFrame','UpperPost','Post') and not b.get('Shape')]
    for b in named('Lantern'):
        p=V(b['Position'])+UP*.8;k=ks('Lamp'+area(p));best=None;post=False
        for a,c in F:   # denah menaruh beberapa lentera di dalam dinding: digeser ke mukanya
            if a[1]<p.y<c[1] and a[0]<p.x<c[0] and a[2]<p.z<c[2]:
                d,q=min(((c[0]-p.x,XA),(p.x-a[0],-XA),(c[2]-p.z,ZA),(p.z-a[2],-ZA)),key=lambda q:q[0]);p=p+q*(d+.8);break
        for m in named('UpperPost'):
            if is_post(m) and abs(m['Position'][0]-p.x)<.2 and abs(m['Position'][2]-p.z)<2 and abs(m['Position'][1]+10-p.y)<2:post=True;best=(1.1,ZA if m['Position'][2]>p.z else -ZA)
        if not post:
            for d in(XA,-XA,ZA,-ZA):
                for a,c in F:
                    if not a[1]<p.y+1.6<c[1]:continue
                    i=0 if d.x else 2;j=2-i
                    if not a[j]-.8<p[j]<c[j]+.8:continue
                    g=(a[i]-p[i]) if d[i]>0 else (p[i]-c[i])
                    if -.2<g<6.5 and (best is None or g<best[0]):best=(g,d)
        if best and best[0]<.75:p=p-best[1]*(.75-best[0]);best=(.75,best[1])   # badannya jangan masuk dinding
        lantern(k,p);LAMPAT.append(p.copy())
        if best:
            k.beam(p+UP*1.62-best[1]*.3,p+UP*1.62+best[1]*(best[0]+.2),.44,.44,IRON,'Metal')
            if best[0]>2.6:k.beam(p+UP*1.5+best[1]*(best[0]*.35),p-UP*.8+best[1]*(best[0]+.1),.2,.2,IRON,'Metal')
        else:
            u=min((a[1] for a,c in F if a[0]<p.x<c[0] and a[2]-2.5<p.z<c[2]+2.5 and 0<a[1]-p.y<9),default=None)
            if u is None:LOOSE.append(tuple(round(q,1) for q in p))
            else:k.beam(p+UP*1.5,V((p.x,u+.1,p.z)),.2,.2,IRON,'Metal')
    print('LENTERA lepas',LOOSE)
LAMPAT=[]
LOOSE=[]
def terrace_():   # teras laksamana: gerigi berpenutup, kemudi rampasan tidak ada: hanya tali & kain kumal (< 1 stud)
    k=ks('Terrace')
    for b in named('FortUpper'):
        w,h,d=b['Size'];x,y,z=b['Position']
        if h<3.3 and max(w,d)==6 and min(w,d)==2.8:g=ks('Merlon'+area(V((x,0,z))));brick(g,V((x,y+h+.12,z)),XA,ZA,(w/2+.3,.3,d/2+.3),'Rock',True)
    b=next(b for b in named('UpperDeck') if b['Size'][1]<1);c=V(b['Position']);w=b['Size'][0]
    for N,A in SIDES:brick(k,c+N*(w/2-.0)+UP*.35,A,N,(w/2+.35 if N.x else w/2-.4,.3,.42),'Rock')
    for x,z in((40,8),(84,-10),(50,56)):
        for i in range(3):R_=1.7-.4*i;n=9;Q=[V((x+math.cos(6.2832*j/n)*R_,104.22+.2*(i%2),z+math.sin(6.2832*j/n)*R_)) for j in range(n+1)];tube(k,Q,[.2]*(n+1),4,'Canvas',cap=False,band=CREAM)
def dockyard():
    k=ks('Dock');D=named('Dock')
    for b in D:W,X,Z_,w,h,d=frame(b);planking(k,W,X,Z_,w,d,h,.6,2.2,w>d if w>40 else True,(5,6,7,0,6));[bx(k,W(s*(w/2-.5),h-1.3,0) if w<40 else W(0,h-1.3,s*(d/2-.6)),Z_ if w<40 else X,UP,(d if w<40 else w)-.4,1.4,1.0,5) for s in(-1,0,1)]
    P=[b for b in named('Post') if b['Size'][0]==2 and b['Position'][2]<-110]   # tiang gubuk digambar sheds()
    for b in P:p=V(b['Position']);h=b['Size'][1];bx(k,p+UP*h/2,UP,XA,h,1.9,1.9,5);bx(k,p+UP*(h+.1),UP,XA,.4,2.3,2.3,6)
    for z in(-134,-158,-182,-206):bx(k,V((0,-2.85,z)),XA,UP,22,1.3,1.2,6)
    for x,z in((-11,-158),(11,-182),(-39,-228),(39,-228)):tube(k,[V((x,2.4,z))-UP*.3,V((x,2.4,z))+UP*.3],[1.45,1.45],8,'Canvas',band=CREAM)
    k=ks('Derrick');b=next(b for b in named('Post') if b['Size'][0]==3);p=V(b['Position']);h=b['Size'][1];bx(k,p+UP*h/2,UP,XA,h,2.7,2.7,5);bx(k,p+UP*1.3,UP,XA,1.8,3.3,3.3,6);j=next(b for b in named('Flag') if b['Tone']=='Trunk');q=V(j['Position'])+UP;bx(k,q,XA,UP,26,1.5,1.5,5);k.beam(V((p.x,16,p.z)),V((p.x-9,q.y-.6,p.z)),.9,.9,6,'Wood');rope(k,V((p.x,h,p.z)),q-XA*12+UP*.6,0,.13);bx(k,q-XA*11.5-UP*1.4,UP,XA,1.8,1.4,.9,5);rope(k,q-XA*11.5-UP*2,q-XA*11.5-UP*8,0,.12);cargo(k,q-XA*11.5-UP*11.4)
def yard():
    for q in OPEN:pass
    sheds(lambda q,i:'cloth' if i else 'shingle')
    k=ks('Yard')
    for x,z in((-30,-60),(24,-62),(66,-54)):shot_pile(k,V((x,4.05,z)),XA,ZA)
    k=ks('Ropes');rags(k,(-25.2,92,-10),(28.2,88,2),7);rags(k,(-25.2,78,24),(28.2,83,28),6,3.4);rags(k,(-25.2,40,30),(28.2,38,34),6,2.6,2.8)
FINISH+=[timed(f) for f in(pair_roofs,ground,floor4,shell,windows,timberframe,facade,hoarding,turrets,keephouse,banners,bridges,hallroof,lean_tos,buttresses,curtain,gate,cannontowers,joists,walldress,posts,props,lamps,terrace_,dockyard,yard,lampout)]
def picklights():   # lampu sungguhan yang hemat: dari 105 lentera dipilih yang paling merata per ruangan; {x, y, z, jangkauan}
    import itertools
    P=[p-UP*.2 for p in LAMPAT];R=[]
    def pick(n,x0,x1,y,z0,z1,rng,extra=()):
        Q=[p for p in P if x0-1<p.x<x1+1 and z0<p.z<z1 and y<p.y<y+19]+[V(e) for e in extra];G=[(x0+(x1-x0)*(i+.5)/7,z0+(z1-z0)*(j+.5)/7) for i in range(7) for j in range(7)]
        best=min(itertools.combinations(Q,min(n,len(Q))),key=lambda C:sum(min(math.hypot(p.x-x,p.z-z) for p in C)**2 for x,z in G),default=());R.extend((round(p.x,1),round(p.y,1),round(p.z,1),rng) for p in best)
    for i in range(7):pick(2,-93,-27,LV[i],-28,62,42)
    for i in range(5):pick(2,30,94,LV[i],-20,62,42)
    pick(2,-44,80,4,62,102,40);pick(1,-80,-44,4,62,102,26);R.extend((x,38,83,46) for x in(-52,0+16,52));pick(1,-112,-95,4,-18,44,34);pick(1,95,112,4,-18,30,30);pick(1,-25,28,4,-2,50,34)
    for y,z in((44,-8),(64,46),(104,8)):pick(1,-24,28,y,z-7,z+7,30)
    pick(2,30,94,102,-20,62,38);R.append((-16,16.4,-99,26))
    print('LAMPU',len(R));print('LIGHTS '+' '.join('{ %g, %g, %g, %g },'%q for q in R));return R
CHOSEN=[];FINISH.append(lambda:CHOSEN.extend(picklights()))
if MODE=='shot':
    _shots2=shots
    def shots(name,cams,**k):
        for x,y,z,g in CHOSEN:
            l=bpy.data.lights.new('L','POINT');l.energy=float(os.environ.get('LAMP','4200'))*(g/40)**2;l.color=(1,.72,.42);l.shadow_soft_size=.8;o=bpy.data.objects.new('L',l);o.location=(x,-z,y-1.6);bpy.context.scene.collection.objects.link(o)
        _shots2(name,cams,**k)
SOLO=('MainGate','PosternGate','CannonTower','TowerGun')

_g=re.search(r'^def gun\(.*?(?=^def )',open(f'{AV[1]}/town_kit.py',encoding='utf8').read(),re.S|re.M)[0];exec(_g.replace('r_*f,.4)','(r_+.08)*f,.4)').replace('(1.35,1.27)','(1.2,1.27)').replace('-.9*f)','-1.15*f)'))   # gelang laras harus menonjol >= 0,1 stud
_g=re.search(r'^def window\(.*?(?=^def )',open(f'{AV[1]}/town_kit.py',encoding='utf8').read(),re.S|re.M)[0];exec(_g.replace('h+.9,.5,.5','h+.5,.5,.5'))   # ujung kusen tidak rata dengan ambang
def ruangpadat():   # bagian dalam tembok, menara kecil, dan menara meriam memang balok padat (kamera tidak bisa masuk)
    global SEALED;prune();SEALED=solid('FortBase','FortWall','FortUpper','GateFrame','GateHold','Watchtower','Terrace','UpperDeck')+[q for b in named('FortRoof') if not b.get('Shape') for q in [((b['Position'][0],b['Position'][1]+b['Size'][1]/2,b['Position'][2]),(b['Size'][0]-.1,b['Size'][1]+.1,b['Size'][2]-.1),0)]]
def rapat():   # mesh kecil sebahan digabung ke tetangganya, supaya jumlah mesh (benda gambar) tetap hemat
    A=lambda:[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('Town','Trai'))]
    mid=lambda o:sum((v.co for v in o.data.vertices),Vector())/len(o.data.vertices)
    while sum(o.type=='MESH' for o in bpy.context.scene.objects)>MESHMAX:
        L=sorted(A(),key=tri);best=None
        for o in L:
            g=o.name.rsplit('_',1)[1].split('.')[0];N=[q for q in L if q is not o and q.name.rsplit('_',1)[1].split('.')[0]==g and tri(o)+tri(q)<19000]
            if N:best=(o,min(N,key=lambda q:(mid(q)-mid(o)).length));break
        if not best:break
        o,q=best;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);q.select_set(True);bpy.context.view_layer.objects.active=q;bpy.ops.object.join();q.data.name=q.name
    print('RAPAT',sum(o.type=='MESH' for o in bpy.context.scene.objects),'mesh')
MESHMAX=184
if BUILT:BUILT[0]=ruangpadat;BUILT.append(rapat)
