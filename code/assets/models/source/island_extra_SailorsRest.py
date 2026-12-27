# Bentuk khas Sailor's Rest (tema Hutan Berkabut): bukit makam pelaut, tugu haluan kapal, rumah api, rumah penjaga makam,
# nisan dari jangkar, kemudi, dan patung haluan. Dijalankan oleh island_model.py. Tanpa tekstur baru, tanpa simbol agama, tanpa kemewahan.
# Tugu memakai bentuk yang sama dengan denahnya (sailors_bow.py), jadi mesh rata dengan kolisi.
# Kontrak nama mesh yang digerakkan script: FlameLantern_*. Bahan Ember = bagian yang menyala (Neon sewarna BeaconConfig, World/BeaconTint).
import sailors_bow as SB
CELL=(62,53)                                    # wilayah mesh 3 x 3 (pulau besar)
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Stone','FortMossStone'),('Soil','Sand'),('Ember','Cloth')):tex_(n_,g_)
EXTRA_SCALE.update(Stone=13.,Soil=12.)
THEMES[ID]=dict(THEMES['T1_MossyHollow'],tint=dict(THEMES['T1_MossyHollow']['tint'],Canvas=(.78,.80,.82),Hull=(.80,.76,.70),Wood=(.70,.69,.65),Stone=(.80,.83,.82),Soil=(.46,.40,.33),Ember=(.24,.88,.92)))
HIDDEN_EXTRA|={'Hull','Mast','ShedRoof','Dais','LampPost','Hearth','GraveMarker','GraveArm','GraveMound'}   # sama dengan Core.Hidden; HallWall, HallCore, HallRoof punya inti terlihat
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
exec(open(f'{AV[1]}/camp_kit.py',encoding='utf8').read())
RIM=99.;CLIFF_FROM=7.4;CLIFF_BUDGET=int(os.environ.get('BUDGET','11500'));CLIFF_VOXEL=.8;CLIFF_SEED=23;VINES=()
exec(open(f'{AV[1]}/cliff_kit.py',encoding='utf8').read())
exec(open(f'{AV[1]}/mason_kit.py',encoding='utf8').read())
_boulder=boulder
def boulder(r,x,z,y0,y1,hw,hd,n,out,lean=0,slope=.15,dark=False,rough=1.):   # kaki tebing tidak menonjol ke titik isi (peti, tool, musuh)
    for g in('Container','Tool','Enemy','Mark','FogSpawn'):
        for v in PLAN[g].values():
            p=v['Position'];a=(p[0]-x)*n.x+(p[2]-z)*n.y;t=abs((p[0]-x)*n.y-(p[2]-z)*n.x)
            if 0<a<8 and t<hw+2 and y0<p[1]+7:out=min(out,a-4.2)
    _boulder(r,x,z,y0,y1,hw,hd,n,out,lean,slope,dark,rough)
SEALED=[];FIRES=[];OLD,PLANK=(5,6),(0,1,2)
first=lambda n:next(b for b in BL if b['Name']==n)
# ---------- alat bentuk ----------
def loft(k,g,R_,band,smooth=False,cap=True,per=None):   # R_ = cincin titik sejajar; tiap bidang = satu papan; band boleh fungsi(i, s)
    n=len(R_[0]);v=k.r.uniform(0,9)
    C=[sum(r,V())/n for r in R_]
    for i,(A,B) in enumerate(zip(R_,R_[1:])):
        L=(C[i+1]-C[i]).length
        for s in range(n):
            j=(s+1)%n;q=[A[s],A[j],B[j],B[s]];b=band(i,s) if callable(band) else band
            uv=[(v,.1),(v,.9),(v+L,.9),(v+L,.1)] if s%2 else [(v,.9),(v,.1),(v+L,.1),(v+L,.9)]
            if min((q[e]-q[e-1]).length for e in range(4))<.01:
                z=[(p,u) for e,(p,u) in enumerate(zip(q,uv)) if (p-q[e-1]).length>=.01]
                if len(z)<3:continue
                q,uv=zip(*z);q,uv=list(q),list(uv)
            k.face(g,q,[k.uv(g,a,c,b) for a,c in uv],sum(q,V())/len(q)-(C[i]+C[i+1])/2,smooth)
        v+=L
    if cap:
        for r,d in((R_[0],C[0]-C[1]),(R_[-1],C[-1]-C[-2])):
            b=band(0,0) if callable(band) else band;c=sum(r,V())/n;a=(r[0]-c).normalized();w=a.cross(d.normalized());k.face(g,r,[k.uv(g,(p-c).dot(a)*.7,.5+.35*max(min((p-c).dot(w)/2,1),-1),b) for p in r],d)
def carved(k,C,rad,n=8,band=2,flat_=1.,g='Hull',side=None,smooth=True):   # batang ukiran menyusuri C; flat_ = tebal arah samping
    R_=[]
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();a=side if side is not None else d.cross(UP);a=(a-d*a.dot(d)).normalized();b=a.cross(d)
        R_.append([c+(a*math.cos(6.28318*q/n)*flat_+b*math.sin(6.28318*q/n))*rad[i] for q in range(n)])
    loft(k,g,R_,band,smooth)
def chip(k,c,yaw,h,g='Rock'):   # batu kecil murah: balok 9 muka
    flag(k,c,yaw,h,g)
def flag(k,c,yaw,h,g='Stone',ch=.14):
    R=rot(yaw);c=V(c);o=k.r.uniform(0,9);s=SCALE[g];Q=[(-1,-1),(1,-1),(1,1),(-1,1)];ring=lambda f,y:[c+R@V((x*(h[0]-f),y,z*(h[2]-f))) for x,z in Q]
    T,M,B=ring(ch,h[1]),ring(0,h[1]-ch*.8),ring(0,-h[1]);k.face(g,T,[(p.x/s+o,p.z/s) for p in T],UP)
    for A,C,u in((T,M,1),(M,B,0)):
        for i in range(4):j=(i+1)%4;f=[A[i],A[j],C[j],C[i]];m=sum(f,V())/4-c;k.face(g,f,[(p.x/s+o,p.z/s+p.y/s) for p in f],V((m.x,0,m.z)).normalized()+V((0,u,0)))
# ---------- tugu: haluan kapal ditancapkan tegak ----------
def bow():
    b=first('Mast');q=b['Position'][1];R=rot(b['Yaw']);o=V((b['Position'][0],0,b['Position'][2]))-R@V((SB.shift(q),0,SB.deck(q)+3));W=lambda x,y,z:o+R@V((x+SB.shift(y),y,z))
    X=R@V((1,0,0));Z_=R@V((0,0,1));r=random.Random(4)
    Y=[-1.,4,8,13,16,20,24,28,32,36,40,44,48,51.5,54.5,57,59.2,61,62.4,63.4];NA=9;A=[j/NA for j in range(NA+1)]
    def pt(s,y,a,out=0):x,z=SB.rim(y,a,out);return W(s*x,y,z)
    core=lambda y:W(0,y,SB.deck(y)-SB.deep(y)*.35)
    GONE={(-1,2):(6,8),(-1,3):(5,10),(-1,4):(4,9),(-1,5):(5,8),(-1,6):(6,7),(1,4):(9,11),(1,5):(8,12),(1,6):(9,11),(1,2):(2,4),(1,3):(3,4)}   # papan yang hilang: (sisi, lajur) -> selang ruas
    off=lambda s,j,i:s in(-1,1) and 0<=j<NA and (s,j) in GONE and GONE[(s,j)][0]<=i<GONE[(s,j)][1]
    WALE={1:6,4:5};TAR=(6,5,6);DEEP=-1.7   # warna seperti kapal: papan atas cokelat, jalur lubang meriam terang, wale gelap, bagian bawah air berter
    tone=[random.Random(j*7+3) for j in range(NA)];seam=[[(2,3)[t.random()<.5] if j==2 else TAR[(q+j)%3] if j>=6 else t.choice((0,1,1,2)) for q in range(9)] for j,t in enumerate(tone)]
    col=lambda j,i:WALE.get(j,seam[j][(i+j*2)//4])
    for s in(-1,1):
        k=ks('Bow'+('Left' if s<0 else 'Right'))
        for i,(y0,y1) in enumerate(zip(Y,Y[1:])):
            for j in range(NA):
                a0,a1=A[j],A[j+1];band=col(j,i);e=.45 if j in WALE else 0;m=(pt(s,y0,a0)+pt(s,y1,a1))/2;n=m-core((y0+y1)/2);fy=lambda y:min(1,(64-y)/14);lo=lambda y:(.10+e)*fy(y);hi=lambda y:(.46+e)*fy(y)
                g=lambda y,a,t:pt(s,y,a,t)
                uv=lambda c0,c1,bd:[k.uv('Hull',y0,c0,bd),k.uv('Hull',y1,c0,bd),k.uv('Hull',y1,c1,bd),k.uv('Hull',y0,c1,bd)]
                if off(s,j,i):   # lubang: alas gelap, dinding papan tetangga
                    k.face('Hull',[g(y0,a0,DEEP),g(y1,a0,DEEP),g(y1,a1,DEEP),g(y0,a1,DEEP)],uv(.05,.95,6),n)
                    for a,dj,sg in((a0,-1,1),(a1,1,-1)):   # tepi papan tetangga sudah menutup sampai -0,2
                        if not off(s,j+dj,i):t=-.2 if dj<0 or j+dj in WALE else None;k.face('Hull',[g(y0,a,t if t else .10*fy(y0)),g(y1,a,t if t else .10*fy(y1)),g(y1,a,DEEP),g(y0,a,DEEP)],uv(.2,.6,3),(g(y0,a1,0)-g(y0,a0,0))*sg)
                    for y,di,sg in((y0,-1,1),(y1,1,-1)):
                        if not off(s,j,i+di):k.face('Hull',[g(y,a0,lo(y)),g(y,a1,hi(y)),g(y,a1,DEEP),g(y,a0,DEEP)],[k.uv('Hull',0,.1,3),k.uv('Hull',2,.1,3),k.uv('Hull',2,.6,3),k.uv('Hull',0,.6,3)],UP*sg)
                    continue
                k.face('Hull',[g(y0,a0,lo(y0)),g(y1,a0,lo(y1)),g(y1,a1,hi(y1)),g(y0,a1,hi(y0))],uv(.05,.95,band),n)
                if j<NA-1:k.face('Hull',[g(y0,a1,hi(y0)),g(y1,a1,hi(y1)),g(y1,a1,-.2),g(y0,a1,-.2)],uv(.0,.12,6),g(y0,a1,0)-g(y0,a0,0))   # tepi tumpang papan
                if e:k.face('Hull',[g(y0,a0,lo(y0)),g(y1,a0,lo(y1)),g(y1,a0,-.2),g(y0,a0,-.2)],uv(.0,.12,6),g(y0,a0,0)-g(y0,a1,0))
        for i in range(4,13):   # rusuk di dalam lubang
            J=[j for j in range(NA) if off(s,j,i) or off(s,j,i-1)]
            if not J:continue
            for t in(-1.5,1.6):
                y=Y[i]+t
                if not any(off(s,j,i if t>0 else i-1) for j in J):continue
                J_=[j for j in J if off(s,j,i if t>0 else i-1)];P=[pt(s,y,min(J_)/NA+(max(J_)+1-min(J_))/NA*u/3,-.95) for u in range(4)]
                n_=[(p-core(y)).normalized() for p in P];e0,e1=(P[0]-P[1])*.15,(P[-1]-P[-2])*.15;P[0]=P[0]+e0;P[-1]=P[-1]+e1;loft(k,'Hull',[[p+m*.5-UP*.57,p+m*.5+UP*.57,p-m*.5+UP*.57,p-m*.5-UP*.57] for p,m in zip(P,n_)],5)
        for i in range(2):   # papan yang menggantung / patah di tepi lubang
            y=(30,22)[i] if s<0 else (43,33)[i];a=(.42,.62)[i] if s<0 else (.5,.66)[i];p=pt(s,y,a,.75);k.beam(p,p-UP*(5.5-i)+(p-core(y)).normalized()*.9,1.7,.34,(3,1)[i],'Hull',w=pt(s,y,a+.1)-pt(s,y,a),taper=.7)
    for x,z,w,d,y0,y1 in SB.solids():   # isi lambung tertutup rapat: pemeriksa lubang tidak menaruh kamera di dalamnya
        if w>3:c=W(0,(y0+y1)/2,z);SEALED.append(((c.x,c.y,c.z),(w,y1-y0+.6,d+.3),b['Yaw']))
    c=W(0,64,SB.deck(62)-3);SEALED.append(((c.x,c.y,c.z),(3.4,8,7),b['Yaw']))
    for t in BL:   # begitu juga isi teras (padat)
        if t['Name']=='Terrace':q,z=t['Position'],t['Size'];SEALED.append(((q[0],q[1]+z[1]/2,q[2]),(z[0]-.6,z[1]-.4,z[2]-.6),t.get('Yaw') or 0))
    # ---- pagar geladak, geladak, tutup atas
    k=ks('BowDeck');inner=lambda y:max(SB.half(y)*.95-1.1,.25);dz=lambda y:SB.deck(y)-SB.RAIL;n=11;X0=SB.half(0)*.95-1.1;q_=[-X0+2*X0*i/n for i in range(n+1)];lap=[.0,.14,.05,.18]
    bd=[r.choice((0,1,2,2,3)) for _ in range(n)]
    lost={(3,6),(3,7),(4,7),(7,10),(8,10),(8,11),(6,3)}
    for i,(y0,y1) in enumerate(zip(Y,Y[1:])):
        w0,w1=inner(y0),inner(y1)
        for j in range(n):
            e=lap[(j*3)%4]-(.9 if (j,i) in lost else 0);c=lambda x,w:min(max(x,-w),w)
            P=[(c(q_[j],w0),y0),(c(q_[j+1],w0),y0),(c(q_[j+1],w1),y1),(c(q_[j],w1),y1)];band=6 if (j,i) in lost else bd[j];U=[(y0,.05),(y0,.95),(y1,.95),(y1,.05)]
            Q=[(W(x,y,dz(y)+e),u) for (x,y),u in zip(P,U)];Q=[a for m,a in enumerate(Q) if (a[0]-Q[m-1][0]).length>.02]
            if len(Q)>2:k.face('Hull',[a[0] for a in Q],[k.uv('Hull',*a[1],band) for a in Q],Z_)
            for sg,x in((-1,q_[j]),(1,q_[j+1])):   # sisi papan
                if abs(c(x,w0))<w0-.01 or abs(c(x,w1))<w1-.01:
                    nb=lap[((j+sg)*3)%4]-(.9 if (j+sg,i) in lost else 0)
                    if e>nb:F=[W(c(x,w0),y0,dz(y0)+e),W(c(x,w1),y1,dz(y1)+e),W(c(x,w1),y1,dz(y1)+nb),W(c(x,w0),y0,dz(y0)+nb)];k.face('Hull',F,[k.uv('Hull',y0,.1,6),k.uv('Hull',y1,.1,6),k.uv('Hull',y1,.3,6),k.uv('Hull',y0,.3,6)],X*sg)
            for sg,y,di in((1,y0,-1),(-1,y1,1)):
                if (j,i) in lost and (j,i+di) not in lost:w=inner(y);k.face('Hull',[W(c(q_[j],w),y,dz(y)+lap[(j*3)%4]),W(c(q_[j+1],w),y,dz(y)+lap[(j*3)%4]),W(c(q_[j+1],w),y,dz(y)+e),W(c(q_[j],w),y,dz(y)+e)],[k.uv('Hull',0,.1,3),k.uv('Hull',2,.1,3),k.uv('Hull',2,.4,3),k.uv('Hull',0,.4,3)],UP*sg)
        for s in(-1,1):k.face('Hull',[W(s*w0,y0,dz(y0)-.9),W(s*w1,y1,dz(y1)-.9),W(s*w1,y1,SB.deck(y1)+.1),W(s*w0,y0,SB.deck(y0)+.1)],[k.uv('Hull',y0,.05,1),k.uv('Hull',y1,.05,1),k.uv('Hull',y1,.95,1),k.uv('Hull',y0,.95,1)],-X*s)
    for s in(-1,1):   # papan penutup pagar
        R_=[]
        for y in Y[:-1]+[63.75]:x=SB.half(y)*.95-.5;z=SB.deck(y);h=min(1.05,max(x,.5)*.9);R_.append([W(s*(x-h),y,z-.12),W(s*(x+h),y,z-.12),W(s*(x+h),y,z+.55),W(s*(x-h),y,z+.55)])
        loft(k,'Hull',R_,6)
        for y in(18,27,36,45,52):x=inner(y);k.box(W(s*(x-.3),y,SB.deck(y)-.95),Z_,UP,2.0,1.1,.55,5,'Hull',ch=.08)   # tiang pagar
    y=Y[-1];T=[pt(1,y,a) for a in A]+[pt(-1,y,a) for a in A[-2::-1]];k.face('Hull',T,[k.uv('Hull',(p-T[0]).dot(X),.3+.1*(p-T[0]).dot(Z_)%.6,6) for p in T],UP)
    # ---- linggi melengkung dari lunas sampai kepala haluan
    k=ks('BowStem');S=[]
    for y in Y+[65,66.6,67.6]:
        z=SB.deck(min(y,64))-SB.deep(min(y,64));z+=(0 if y<=64 else (y-64)*1.1+(y-64)**2*.25);w=1.5-.5*SB.u_(y);S.append([W(-w,y,z+.9),W(-w*.8,y,z-2.1),W(w*.8,y,z-2.1),W(w,y,z+.9)])
    loft(k,'Hull',S,lambda i,s:(3,2)[i//4%2])
    beak(k,W,X,Z_,pt)
    c=W(0,67.2,SB.deck(64)-SB.deep(64)+5.4)
    for e,rr in((0,1.9),(1,1.15)):   # ukiran gulung di kepala haluan
        carved(k,[c-X*(1.05+.28*e),c+X*(1.05+.28*e)],[rr,rr],12,(5,3)[e],1.,side=Z_,smooth=False)
    # ---- cucur patah, tiang depan patah, layar sobek, tali
    dr=(UP*.95+Z_*.30).normalized();zc=SB.deck(b['Position'][1])+3;pc=W(0,66,zc);pc=pc-X*(SB.shift(66)-SB.shift(b['Position'][1]));B_=lambda t:pc+dr*t
    carved(k,[B_(-19),B_(-10),B_(0),B_(8),B_(15.5)],[1.45,1.45,1.3,1.1,.92],9,lambda i,s:(1,2)[s%2],1.,side=X)
    for i in range(6):a=i*1.047;e=X*math.cos(a)*.5+dr.cross(X)*math.sin(a)*.5;k.beam(B_(15.1)+e,B_(16.2+1.5*abs(math.sin(i*2.1)))+e*1.15,.42,.4,3,'Hull',taper=.25)
    for t in(-7,3,6):lash(k,B_(t),dr,1.62-.022*(t+7),4)
    k.box(B_(-16.6)-Z_*.3,X,UP,6.6,1.6,1.7,5,'Hull',ch=.2)
    ym=39.;mo=W(0,ym,dz(ym)-.5);md=(Z_*.98+UP*.12).normalized();M_=lambda t:mo+md*t   # tiang depan: mendatar, menjorok di atas arena
    carved(k,[M_(0),M_(4),M_(9),M_(13)],[1.75,1.7,1.55,1.42],10,lambda i,s:(1,2)[s%2],1.,side=X)
    for i in range(7):a=i*.9;e=X*math.cos(a)*.85+md.cross(X)*math.sin(a)*.85;k.beam(M_(12.7)+e,M_(13.9+1.9*abs(math.sin(i*2.3)))+e*1.1,.5,.5,3,'Hull',taper=.25)
    for t in(5.5,10.4):lash(k,M_(t),md,1.86-.03*t,4)
    k.box(M_(1.0),X,UP,5.6,5.6,.7,6,'Hull',ch=.25)
    k=ks('BowRig')
    for s in(-1,1):   # tali tambera: cucur -> lambung
        rope(k,B_(8.5)+X*s*.9,pt(s,47,.35,.6),1.2,.17);rope(k,M_(11)+X*s*1.2,pt(s,26,.0,.5),1.6,.17)
    rope(k,B_(12),M_(11.4)+UP*1.4,1.0,.17);tp,ft=B_(11.3),M_(10.6)+UP*1.6
    N=7;col_=[]   # layar segitiga kusam, tepi bawahnya sobek
    for i in range(N+1):
        t=i/N;p=tp.lerp(ft,t);w=1.0+9.6*t**.8;row=[]
        for j in range(4):u=j/3;row.append(p-(Z_*.62-X*.78).normalized()*w*u-UP*(u*(1.2+2.0*t)+((1.6*math.sin(i*2.7+1)+1.2)*min(1,t*1.6) if j==3 else 0))+X*(1.3*math.sin(u*3.1)*math.sin(t*3.1)))
        col_.append(row)
    for i in range(N):
        for j in range(3):
            if (i,j)in((3,2),(5,1)):continue
            F=[col_[i][j],col_[i+1][j],col_[i+1][j+1],col_[i][j+1]];nn=(F[2]-F[0]).cross(F[3]-F[1]).normalized()
            for e in(-1,1):k.face('Canvas',[p+nn*e*.07 for p in F],[cuv(CREAM,i*2,.1+j*.28),cuv(CREAM,i*2+2,.1+j*.28),cuv(CREAM,i*2+2,.38+j*.28),cuv(CREAM,i*2,.38+j*.28)],nn*e,True)
    # ---- palka berkisi, lubang meriam, balok jangkar
    k=ks('BowWorks');y=27.;z=dz(y);sl=(dz(y+1)-dz(y-1))/2;T_=(UP+Z_*sl).normalized();N_=(Z_-UP*sl).normalized();c=W(0,y,z+.2)
    k.box(c+N_*.1,X,T_,8.2,7.4,.5,6,'Hull',ch=.05)
    for e in(-1,1):k.box(c+T_*e*3.7+N_*.45,X,N_,9.4,1.5,1.0,5,'Hull',ch=.15);k.box(c+X*e*4.2+N_*.45,T_,N_,6.4,1.44,1.0,5,'Hull',ch=.15)
    for i in range(5):k.box(c+X*(i-2)*1.45+N_*.5,T_,X,6.6,.42,.4,1,'Hull',ch=.05);k.box(c+T_*(i-2)*1.25+N_*.66,X,T_,7.6,.42,.4,2,'Hull',ch=.05)
    for s in(-1,1):
        for y,a,op in((18,.16,0),(29,.16,1),(40,.16,0)) if s>0 else ((18,.16,1),(40,.16,0)):
            p=pt(s,y,a,.35);t=(pt(s,y+1,a)-pt(s,y-1,a)).normalized();d=pt(s,y,a+.06)-pt(s,y,a-.06);d=(d-t*d.dot(t)).normalized();nn=(d.cross(t));nn=nn if nn.dot(p-core(y))>0 else -nn
            k.box(p+nn*.05,t,d,3.7,3.5,.9,6,'Hull',ch=.1);k.box(p+nn*.6,t,d,2.7,2.5,.16,IRON,'Metal',ch=.02)
            if op:h=(nn*.85-d*.5).normalized();k.box(p-d*1.5+h*1.5+nn*.2,t,h,2.9,2.7,.34,1,'Hull',ch=.08)
            else:k.box(p+nn*.72,t,d,2.9,2.7,.4,1,'Hull',ch=.08)
        y=50.5;p=W(s*(SB.half(y)*.5),y,SB.deck(y)-.4);e=W(s*(SB.half(y)+5.2),y+1.2,SB.deck(y)+.8);k.beam(p,e,1.7,1.7,5,'Hull',w=UP,ch=.2);k.box(e-X*s*.7,X,UP,.5,2.0,2.0,IRON,'Metal',ch=.05)
        if s>0:
            a_=e-X*s*1.4;rope(k,a_-UP*.8,a_-UP*4.2,0,.2);anchor(k,a_-UP*14.4,X*.35+Z_*.94,1.0,True)
        else:rope(k,e+X*1.4-UP*.8,e+X*1.4-UP*9.5,0,.2);rope(k,e+X*1.4-UP*9.5,pt(-1,38,.05,.7),1.4,.2)
    # ---- kaki: serpihan papan & batu yang mengganjal (rendah)
    k=ks('BowBase');G=ground();rr=random.Random(9)
    for i in range(26):
        a=i*.2417;x,z=math.sin(a)*rr.uniform(17,20),-math.cos(a)*rr.uniform(15.5,18)-1;p=W(x,0,z);y=G(p.x,p.z,1.2)
        if y is None:continue
        if i%4==1:d=(X*math.cos(a)+Z_*math.sin(a)).normalized();k.box(p+UP*(y+.12),d,d.cross(UP),rr.uniform(3,5),rr.uniform(.9,1.4),.4,rr.choice((1,2,5)),'Hull',ch=.05)
        else:h=rr.uniform(.28,.5);flag(k,p+UP*(y+h*.5),rr.uniform(0,90),(rr.uniform(.8,1.5),h,rr.uniform(.6,1.1)),rr.choice(('Rock','RockDark')),.2)
def beak(k,W,X,Z_,pt):   # patung haluan di ujung linggi, lutut kayu di belakangnya, rusuk paruh, dan rantai jangkar
    zs=lambda y:SB.deck(y)-SB.deep(y);d=(UP*.88+Z_*.475).normalized();c=W(0,54.5,zs(54.5)-2.6);F=d.cross(X);F=F if F.dot(Z_)<0 else -F
    slab(k,'Hull',[p-X*.62 for p in [W(0,y,zs(y)-1.7) for y in(50,54,58,61,63.5)]+[c+d*9.6-F*1.2,c+d*5-F*1.0,c-F*.6-d*.8]],X*1.24,8)
    n0={g:len(f) for g,f in k.f.items()};figure(k,V((0,0,0)),V((1,0,0)),1.42,0,False)   # dibuat berdiri, lalu dibaringkan mengikuti linggi
    M=lambda p:c+X*p.x+d*(p.y-2.6)+F*(-p.z)
    for g,f in k.f.items():
        for i in range(n0[g],len(f)):
            P,uv,sm=f[i];Q=[M(p) for p in P];nn=lambda P:sum(((P[a]-P[0]).cross(P[a+1]-P[0]) for a in range(1,len(P)-1)),V())
            a=nn(P);want=X*a.x+d*a.y+F*(-a.z);f[i]=(Q,uv,sm) if nn(Q).dot(want)>0 else (Q[::-1],uv[::-1],sm)
    for s in(-1,1):
        for Q,t in((((42.5,.60),(46,.68),(49.5,.78),(52,.88)),.4),(((41,.40),(47,.50),(51.5,.64),(54.5,.79)),3.0)):   # rel paruh: menyusuri lambung, menyatu di kaki patung
            C=[pt(s,y,a,.62) for y,a in Q]+[c+d*t+X*s*.85];carved(k,C,[.34,.5,.58,.56,.45],6,1,1.)
        p=pt(s,47.5,.27,.55);q=pt(s,47.5,.27,1.05);nn=(q-p).normalized();carved(k,[p-nn*.3,p+nn*.45],[1.25,1.25],10,IRON,1.,g='Metal',smooth=False);carved(k,[p+nn*.3,p+nn*.62],[.75,.75],10,6,1.,smooth=False)
        tube(k,[pt(s,47.5-i*1.7,.27+.012*i*s,.85) for i in range(8 if s>0 else 5)],[.3]*(8 if s>0 else 5),6,'Canvas',band=CREAM)   # tali jangkar menjuntai mengikuti lambung
# ---------- nisan ----------
def anchor(k,o,X,s,hang=False):   # jangkar besi: batang, lengan melengkung, dua kuku lebar, palang tegak lurus lengan, cincin. o = alas
    X=X.normalized();Z_=X.cross(UP);P=lambda x,y,z=0:o+(X*x+UP*y+Z_*z)*s;k.beam(P(0,.7),P(0,9.0),1.15*s,1.0*s,IRON,'Metal',w=X,ch=.16*s)
    C=[(-4.05,4.1),(-3.6,2.7),(-2.4,1.45),(-1.0,.75),(0,.55),(1.0,.75),(2.4,1.45),(3.6,2.7),(4.05,4.1)];wd=[.32,.5,.62,.74,.86,.74,.62,.5,.32]
    R_=[]
    for i,(x,y) in enumerate(C):
        a,b=C[max(i-1,0)],C[min(i+1,8)];d=V((b[0]-a[0],b[1]-a[1],0)).normalized();n=(X*-d.y+UP*d.x);w=wd[i]*s;R_.append([P(x,y)+n*w+Z_*w*.9,P(x,y)+n*w-Z_*w*.9,P(x,y)-n*w-Z_*w*.9,P(x,y)-n*w+Z_*w*.9])
    loft(k,'Metal',R_,IRON)
    for q in(-1,1):   # kuku: pelat segitiga tebal
        T=[P(q*4.75,5.15),P(q*3.0,3.75,1.15),P(q*3.75,2.5),P(q*3.0,3.75,-1.15)];d=(X*q*.86-UP*.45)*.2*s;A=[p+d for p in T];B=[p-d for p in T]
        for Q,e in((A,d),(B,-d)):k.face('Metal',Q,[k.uv('Metal',(p-o).dot(Z_),.5+.15*(p-T[0]).dot(X),IRON) for p in Q],e)
        for i in range(4):j=(i+1)%4;m=(T[i]+T[j])/2-sum(T,V())/4;k.face('Metal',[A[i],A[j],B[j],B[i]],[k.uv('Metal',0,.3,IRON),k.uv('Metal',1,.3,IRON),k.uv('Metal',1,.4,IRON),k.uv('Metal',0,.4,IRON)],m)
    k.beam(P(-1.9,7.5),P(1.9,7.5),.72*s,1.3*s,5,'Wood',w=UP,ch=.1)   # palang pendek SEJAJAR lengan: dari samping tidak terbaca salib
    for z in(-1.45,1.45):k.box(P(z,7.5),X,UP,.35*s,.95*s,1.5*s,IRON,'Metal',ch=.04)
    c=P(0,9.75);iron(k,[c+(X*math.cos(i*.6283)+UP*math.sin(i*.6283))*.98*s for i in range(11)],[.2*s]*11,5)
def wheel(k,o,X,s,seed):   # kemudi kapal di dua tiang: lingkar, pusat, delapan jari bergagang
    Z_=X.cross(UP);P=lambda x,y,z=0:o+(X*x+UP*y+Z_*z)*s;c=P(0,4.6,-.55);r=random.Random(seed);b1=r.choice((1,2,3));T=r.uniform(0,.4)
    for q in(-1,1):k.beam(P(q*1.15,-.5,.45),P(q*.95,9.0,.45),.85*s,.8*s,5,'Wood',w=X,ch=.12)
    for y in(2.0,8.1):k.box(P(0,y,.45),X,UP,3.3*s,.85*s,1.06*s,6,'Wood',ch=.1)
    k.box(P(0,4.6,.4),X,UP,2.3*s,1.3*s,.42*s,6,'Wood',ch=.1)
    n=16
    for r0,r1,t,b in((2.35,3.05,.34,b1),(2.55,2.85,.44,6)):   # lingkar kayu + pita
        R_=[[c+(X*math.cos(a)+UP*math.sin(a))*rr*s+Z_*z*s for rr,z in((r0,-t),(r1,-t),(r1,t),(r0,t))] for a in[6.28318*i/n for i in range(n+1)]];loft(k,'Hull',R_,b,False,False)
    for i in range(8):
        a=T+i*.7854;d=X*math.cos(a)+UP*math.sin(a)
        if (i+seed)%8==3 and seed%3==0:k.beam(c+d*.5*s,c+d*1.5*s,.4*s,.4*s,b1,'Hull',taper=.7);continue
        k.beam(c+d*.5*s,c+d*3.2*s,.4*s,.4*s,b1,'Hull',w=Z_);k.beam(c+d*3.1*s,c+d*4.05*s,.56*s,.56*s,3,'Hull',w=Z_,taper=.8)
    carved(k,[c-Z_*.62*s,c+Z_*.62*s],[.86*s,.86*s],10,5,1.,side=X,smooth=False);carved(k,[c-Z_*.8*s,c-Z_*.55*s],[.42*s,.42*s],8,IRON,1.,g='Metal',side=X,smooth=False)
def figure(k,o,X,s,kind,base=True):   # patung haluan kayu di alas batu: 0 putri laut berselubung, 1 kuda laut, 2 lumba-lumba. -Z = depan
    Z_=X.cross(UP);yaw=math.degrees(math.atan2(-X.z,X.x));F=-Z_ if (rot(yaw)@V((0,0,-1))).dot(-Z_)>0 else Z_;P=lambda x,y,z=0:o+(X*x+UP*y+F*z)*s
    if base:flag(k,P(0,.88),yaw,(2.4*s,.9*s,1.6*s),'Stone',.2);flag(k,P(0,1.95),yaw,(1.8*s,.5*s,1.25*s),'Stone',.18)
    y=2.3
    if kind==0:
        carved(k,[P(0,y,-.1),P(0,y+1.4,-.05),P(0,y+2.9,.1),P(0,y+4.0,.3),P(0,y+5.1,.45),P(0,y+5.75,.45)],[1.35*s,1.25*s,.98*s,.80*s,.98*s,.5*s],8,lambda i,q:(3,1)[i==2],1.12,side=X,smooth=False)
        for i in range(5):a=(i-2)*.42;k.beam(P(math.sin(a)*1.5,y+.05,math.cos(a)*1.31-.1),P(math.sin(a)*1.03,y+2.7,math.cos(a)*.95+.1),.3*s,.26*s,1,'Hull')   # lipatan selubung
        carved(k,[P(0,y+5.6,.5),P(0,y+5.8,.5),P(0,y+7.3,.55),P(0,y+7.5,.55)],[.6*s,.8*s,.8*s,.6*s],10,3,1.,side=X)   # kepala
        carved(k,[P(0,y+7.95,.45),P(0,y+7.75,.15),P(0,y+6.9,-.2),P(0,y+6.0,-.4)],[.5*s,.98*s,1.0*s,.8*s],8,6,1.05,side=X)   # rambut bergelombang
        for q,L in((-1,3.2),(0,2.3),(1,3.4)):carved(k,[P(q*.62,y+6.6,-.45),P(q*.78,y+5.6,-.85),P(q*.6,y+4.7,-.75),P(q*.82,y+3.9,-1.05),P(q*.7,y+L-.1,-.95)],[.5*s,.5*s,.42*s,.36*s,.14*s],6,(5,6)[q==0],1.,side=X)
        for q in(-1,1):
            k.beam(P(q*1.12,y+4.95,.35),P(q*1.2,y+3.5,.75),.52*s,.52*s,1,'Hull');k.beam(P(q*1.2,y+3.6,.75),P(q*.25,y+3.95,1.3),.46*s,.46*s,3,'Hull')
            k.box(P(q*.3,y+6.7,1.32),UP,X,.28*s,.2*s,.1*s,6,'Hull')
    elif kind==1:
        C=[P(0,y+.75,.95),P(0,y+1.25,.7),P(0,y+1.2,.15),P(0,y+.55,.05),P(0,y+.3,.75),P(0,y+.75,1.55),P(0,y+1.9,1.15),P(0,y+3.3,.2),P(0,y+4.6,-.35),P(0,y+5.7,-.35),P(0,y+6.6,.15),P(0,y+7.0,.75)]
        carved(k,C,[q*s for q in(.16,.26,.32,.38,.44,.55,.85,1.2,1.1,.75,.78,.62)],8,lambda i,q:(1,2)[i%2],.85,side=X)
        carved(k,[P(0,y+6.95,.6),P(0,y+6.6,1.5),P(0,y+6.35,2.0),P(0,y+6.3,2.2)],[.52*s,.32*s,.3*s,.4*s],7,2,1.,side=X)
        for i,(yy,z,h) in enumerate(((7.6,.2,.9),(7.3,-.45,.9),(6.4,-1.0,.8),(5.3,-1.25,.8),(4.2,-1.5,.8))):k.box(P(0,y+yy,z),UP*(1-.18*i)-F*(.25*i),F,h*1.3*s,.62*s,.4*s,3,'Hull',ch=.05,taper=.4)
        for q in(-1,1):k.box(P(q*.68,y+7.0,.75),UP,F,.3*s,.3*s,.14*s,6,'Hull');k.box(P(q*1.05,y+4.0,-.1),UP-F*.4,F,1.5*s,.9*s,.22*s,3,'Hull',ch=.06,taper=.5)
    else:
        C=[P(0,y+.2,-.9),P(0,y+1.0,-1.0),P(0,y+2.4,-.75),P(0,y+4.0,-.2),P(0,y+5.4,.25),P(0,y+6.6,.75),P(0,y+7.2,1.25),P(0,y+7.55,1.95),P(0,y+7.7,2.4)];carved(k,C,[q*s for q in(.3,.48,.85,1.12,1.12,.92,.66,.32,.2)],8,lambda i,q:3 if q in(5,6) else 2,.9,side=X)
        for q in(-1,1):k.box(P(q*1.5,y+4.2,.35),(X*q-UP*.75),F,2.0*s,1.0*s,.26*s,1,'Hull',ch=.06,taper=.45);k.box(P(q*.85,y+.35,-1.0),(X*q-UP*.12),F,1.8*s,.95*s,.26*s,1,'Hull',ch=.06,taper=.5);k.box(P(q*.78,y+6.75,1.0),UP,F,.3*s,.3*s,.14*s,6,'Hull')
        k.box(P(0,y+4.7,-1.25),(UP*.5-F*.9),F+UP*.5,1.6*s,1.1*s,.26*s,1,'Hull',ch=.06,taper=.4)
        for i in range(5):a=i*1.2566;carved(k,[P(math.cos(a)*1.3,y-.3,math.sin(a)*.8-.2),P(math.cos(a)*1.0,y+.7,math.sin(a)*.65-.2),P(math.cos(a)*1.35,y+1.15,math.sin(a)*.9-.2)],[.55*s,.36*s,.14*s],6,3,1.,side=X)   # ombak ukiran
NG=[0]
def grave(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Graves'+area(V(b['Position'])));r=w/d;kind='W' if r>1.8 else 'A' if h/w>5 else 'F';s=h/dict(A=9.4,W=9.6,F=10.6)[kind];o=W(0,.5,0);NG[0]+=1;i=NG[0];yaw=b.get('Yaw')
    if kind=='A':
        anchor(k,o-UP*.15*s,X,s)
        for j,(x,z,a,c) in enumerate(((-1.5,.2,1.25,.42),(1.4,-.3,1.3,.36),(.1,.75,1.2,.64))):flag(k,o+(X*x+Z_*z+UP*.12)*s,yaw+20*j-15,(a*s,c*s,.75*s),('RockDark','Rock','RockDark')[j],.2)
        rope(k,o+UP*9.0*s+Z_*.4,o+X*(1.9 if i%2 else -1.9)*s+Z_*.9*s+UP*.5,.3,.13)
    elif kind=='W':wheel(k,o,X,s,i);[flag(k,o+(X*q*1.7+UP*.1+Z_*.4)*s,yaw+25*q,(.95*s,.42*s,.8*s),'RockDark',.2) for q in(-1,1)]
    else:figure(k,o,X,s,i%3)
def moundof(k,b):   # gundukan tanah rendah dengan lingkar batu kecil
    W,X,Z_,w,h,d=frame(b);k=ks('Graves'+area(V(b['Position'])));r=k.r;n=12;R_=[]
    for f,y in((1.12,-.2),(1.0,.46),(.74,h-.36),(.3,h-.5+.62)):R_.append([W(math.copysign(abs(math.cos(a))**.7,math.cos(a))*w/2*f,y+.5-.16*0,math.copysign(abs(math.sin(a))**.7,math.sin(a))*d/2*f) for a in[6.28318*i/n for i in range(n)]])
    s=SCALE['Soil'];c=W(0,-3,0)
    for A,B in zip(R_,R_[1:]):
        for i in range(n):j=(i+1)%n;q=[A[i],A[j],B[j],B[i]];k.face('Soil',q,[(p.x/s,p.z/s) for p in q],sum(q,V())/4-c,True)
    k.face('Soil',R_[-1],[(p.x/s,p.z/s) for p in R_[-1]],UP,True)
    for i in range(11):
        a=6.28318*i/11+r.uniform(-.1,.1);p=W(math.copysign(abs(math.cos(a))**.7,math.cos(a))*(w/2+.25),.62,math.copysign(abs(math.sin(a))**.7,math.sin(a))*(d/2+.25));flag(k,p,r.uniform(0,90),(r.uniform(.42,.66),r.uniform(.26,.42),r.uniform(.34,.5)),r.choice(('Rock','RockDark')),.13)
def dais(k,b):   # pelataran batu tak seragam
    W,X,Z_,w,h,d=frame(b);k=ks('Paving'+area(V(b['Position'])));r=k.r;yaw=b.get('Yaw');nz=max(round(d/3.9),1);z=-d/2
    for j in range(nz):
        D=d/nz;nx=max(round(w/(4.6 if w<30 else 4.9)),1);c=[-w/2]+[-w/2+w*(i+(.22 if j%2 else -.18)+r.uniform(-.1,.1))/nx for i in range(1,nx)]+[w/2]
        for a,q in zip(c,c[1:]):
            e=r.uniform(-.02,.05);flag(k,W((a+q)/2,(h+.0)/2+.02+e/2,z+D/2),yaw,((q-a)/2-.05,h/2+e/2,D/2-.05),'Stone',.16)
        z+=D
def lamppost(k,b):   # tiang lentera jalan makam (padam)
    W,X,Z_,w,h,d=frame(b);k=ks('TrailPost');s=-1 if W(2,0,0).x**2+W(2,0,0).z**2>W(-2,0,0).x**2+W(-2,0,0).z**2 else 1
    tube(k,[W(0,0,0),W(0,h*.5,0),W(0,h-.1,0)],[.72,.6,.5],7,'Bark',5);flag(k,W(0,.7,0),b.get('Yaw'),(1.05,.5,1.0),'RockDark',.2);k.beam(W(-.7*s,h-.9,0),W(2.5*s,h-.9,0),.42,.42,5,'Wood');k.beam(W(.2*s,h-2.6,0),W(1.7*s,h-1.0,0),.32,.2,6,'Wood');lantern(k,W(2.0*s,h-3.0,0),False);lash(k,W(0,h-.9,0),UP,.72,2)
# ---------- rumah api ----------
def firehouse():
    q=roofs('ShedRoof')[0];o,X,Z_,hx,hz,ye,yr=q;k=ks('FireHouse');shed(ks('FireRoof'),q,'shingle',[]);HW=[b for b in BL if b['Name']=='HallWall'];yaw=HW[0]['Yaw']
    for b in HW:
        W=local(b);w,h,d=b['Size'];masonry(k,W,1,-d/2,d/2,.45,h-.7,-w/2,w/2,yaw,'Stone',2.3,4.6);k.box(W(0,h-.35,0),Z_,X,d+.8,w+.5,.8,5,'Wood',ch=.12)
        s=1 if (W(0,0,0)-o).dot(X)>0 else -1;c=V((W(0,0,0).x,0,W(0,0,0).z));t=lambda z:ye+.0+(yr-ye)*(1-abs(z)/hz)-.25   # segitiga papan di atas dinding
        Zs=[-11+22*i/11 for i in range(12)]
        for i,(a,e) in enumerate(zip(Zs,Zs[1:])):
            f=.06*(i%2);P=[(a+.03,ye+.0),(e-.03,ye),(e-.03,t(e))]+([(0,t(0))] if a<0<e else [])+[(a+.03,t(a))];slab(k,'Hull',[c-X*(.45+f)+Z_*z+UP*y for z,y in P],X*(.9+2*f),8)
        for z,y in((-6,8.4),(6,8.4)):   # papan nama kapal tua & tali di dinding dalam, di atas kepala
            k.box(c-X*s*1.45+Z_*z+UP*(W(0,0,0).y+y),Z_,UP,6.4,1.7,.4,(1,3)[z>0],'Hull',ch=.1)
            for u in(-1,1):k.box(c-X*s*1.68+Z_*(z+u*2.7)+UP*(W(0,0,0).y+y),UP,Z_,.4,.4,.2,IRON,'Metal')
    k=ks('FireRoof')
    for x in(-9.6,9.6):   # kuda-kuda
        k.beam(o+X*x-Z_*(hz-.9)+UP*(ye+1.5),o+X*x+Z_*(hz-.9)+UP*(ye+1.5),1.0,.9,6,'Wood');k.beam(o+X*x+UP*(ye+1.5),o+X*x+UP*(yr-.6),.8,.8,5,'Wood')
        for s in(-1,1):k.beam(o+X*x+Z_*s*6.5+UP*(ye+1.7),o+X*x+Z_*s*3.4+UP*(yr-3.4),.6,.6,5,'Wood')
    for x,z in((-9.6,-6.5),(9.6,6.5)):p=o+X*x+Z_*z+UP*(ye+1.0);rope(k,p,p-UP*1.6,0,.13);lantern(k,p-UP*3.0)
    # ---- tungku peringatan dua sisi: menembus atap
    b=first('Hearth');W,X,Z_,w,h,d=frame(b);k=ks('Hearth');S=lambda x,y,z,a,c,e,g='Stone':stone(k,W(x,y,z),yaw,(a/2,c/2,e/2),.2,g)
    S(0,1.35,0,w+.5,2.3,d+.5)
    for s in(-1,1):
        for y,t,e in((3.55,2.1,.1),(5.6,2.0,-.06)):S(s*(w/2-.85),y,0,1.8+e,t-.04,d+e)
    S(0,7.35,0,w+.3,1.5,d+.3);y=8.1
    for i,(a,e,t) in enumerate(((6.4,5.4,1.9),(5.5,4.7,1.9),(4.7,4.1,2.0))):S(0,y+t/2,0,a,t-.04,e,'Stone');y+=t
    i=0
    while y<h-1.7:t=min(2.3,h-1.4-y);S(0,y+t/2,0,4.0+.12*(i%2),t-.04,3.6+.12*(i%2));y+=t;i+=1
    S(0,y+.5,0,5.0,1.0,4.5);S(0,y+1.15,0,3.2,.5,2.8,'RockDark')
    c=W(0,2.5,0);k.lathe(tuple(c),[(0,0),(1.2,0),(1.55,.9),(1.65,.95),(1.4,.95),(0,.7)],10,IRON,smooth=False)   # bejana api
    for i in range(12):a=i*2.4;q=.4*math.sqrt(i);k.box(c+V((math.cos(a)*q,.95+.3*(1.5-q),math.sin(a)*q)),V((math.cos(i),.25,math.sin(i))),UP,.95,.6,.55,0 if i%3 else 6,'Ember' if i%3 else 'Hull',ch=.1)
    FIRES.append(c+UP*1.7)
    f=1 if (V(PLAN['Places']['LanternStand']['Position'])-W(0,0,0)).dot(Z_)>0 else -1   # lentera pembawa api tergantung menghadap LanternStand
    k.beam(W(0,8.0,f*2.9),W(0,8.0,f*4.9),.34,.34,IRON,'Metal');k.beam(W(0,6.9,f*3.15),W(0,7.9,f*4.3),.26,.12,IRON,'Metal');k=ks('FlameLantern');p=W(0,6.1,f*4.5);lantern(k,p,False);k.box(p,UP,X,.95,.94,.94,0,'Ember',ch=.05)
# ---------- rumah penjaga makam ----------
def hut():
    b=first('HallCore');W,X,Z_,w,h,d=frame(b);k=ks('KeeperHut');yaw=b['Yaw'];g=.5;r=k.r;H=h-.1
    for s in(-1,1):   # dinding papan tegak di atas umpak batu; pintu di -Z
        for u,o_,L in((X,Z_*s*d/2,w),(Z_,X*s*w/2,d)):
            n=round(L/1.7);N=o_.normalized()
            for i in range(n):
                x=-L/2+L*(i+.5)/n;door=u is X and s<0 and abs(x+1.5)<2.0
                if door:continue
                k.box(W(0,0,0)+o_+u*x+UP*((g+1.1+H)/2)+N*(.06+.07*(i%2)),UP,u,H-g-1.1,L/n-.06,.6,r.choice((0,1,2,5)),'Hull',ch=.05)
            m=round(L/3.4)
            for i in range(m):
                x=-L/2+L*(i+.5)/m
                if u is X and s<0 and abs(x+1.5)<2.6:continue
                flag(k,W(0,0,0)+o_+u*x+UP*(.75)+N*.1,yaw+(0 if u is X else 90),(L/m/2-.04,.85+.05*(i%2),.55),'Stone',.15)
            k.box(W(0,0,0)+o_+N*.3+UP*(H-.6),u,UP,L+(.9 if u is X else .5),.9,.72,6,'Wood',ch=.1)
    for x in(-1,1):
        for z in(-1,1):k.beam(W(x*(w/2+.1),-.1,z*(d/2+.1)),W(x*(w/2+.1),H+.1,z*(d/2+.1)),1.5,1.5,5,'Wood',w=X,ch=.15)
    D_=-d/2;x0=-1.5   # pintu tertutup
    k.box(W(x0,4.7,D_-.0),UP,X,8.6,4.2,.3,6,'Hull',ch=.02)
    for i in range(3):k.box(W(x0-1.3+1.3*i,4.65,D_-.3),UP,X,8.2,1.1,.4,(1,2,1)[i],'Hull',ch=.05)
    for y in(2.2,7.0):k.box(W(x0,y,D_-.54),X,UP,3.5,.5,.18,IRON,'Metal',ch=.02)
    k.box(W(x0+1.4,4.6,D_-.68),UP,X,.8,.3,.3,IRON,'Metal')
    for s in(-1,1):k.box(W(x0+s*2.45,4.75,D_-.14),UP,X,9.1,.8,.8,5,'Wood',ch=.08)
    k.box(W(x0,9.2,D_-.27),X,UP,5.9,.75,1.0,6,'Wood',ch=.08);flag(k,W(x0,.58,D_-1.2),yaw,(2.7,.3,1.2),'Stone',.15)
    for u,N,c in((X,-Z_,W(6.0,6.0,D_)),(X,Z_,W(-3.25,6.0,-D_)),(Z_,X,W(w/2,6.0,-1)),(Z_,-X,W(-w/2,6.0,1))):   # jendela berdaun; satu bercahaya
        k.box(c+N*.38,UP,u,3.7,3.4,.3,(OCHRE if N==-Z_ else BLUE),'Canvas',ch=.02)
        for t in(-1,1):k.box(c+u*t*1.75+N*.5,UP,u,3.9,.5,.5,5,'Wood',ch=.05);k.box(c+UP*t*1.95+N*.52,u,UP,4.24,.5,.9,6,'Wood',ch=.05);k.box(c+u*t*2.95+N*.56,UP,u,3.9,1.75,.26,(1,2)[t>0],'Hull',ch=.05)
        k.box(c+N*.66,UP,u,3.3,.24,.2,5,'Wood');k.box(c+N*.5,u,UP,2.9,.24,.3,5,'Wood')
    q=next(q for q in roofs('HallRoof'));o,X,Z_,hx,hz,ye,yr=q;k=ks('KeeperTop');n0=len(k.f['Hull']);slope(k,*q,'shingle');side=lambda f:(sum(f[0],V())/len(f[0])-o).dot(Z_)>0;k.f['Hull'][n0:]=[([p+X*.12 for p in f[0]],*f[1:]) if side(f) else f for f in k.f['Hull'][n0:]];at=lambda x,y,z:V((o.x,0,o.z))+X*x+Z_*z+UP*y
    n=9
    for i in range(n):k.box(at(-hx+.5+(2*hx-1)*(i+.5)/n,ye-1.32,0),Z_,X,2*hz-.1,(2*hx-1)/n-.05,.4,r.choice((0,1,2,5)),'Hull',ch=.05)   # langit-langit teras atap: menutup inti dari bawah
    for s in(-1,1):k.box(at(0,ye-.6,s*(hz-.05)),X,UP,2*hx+1.2,1.5,.6,5,'Wood',ch=.1)
    for s in(-1,1):
        e=hx-.05;m=9;wd=(2*hz-.8)/m;top=lambda z:ye+.0+(yr-ye)*(1-abs(z)/hz)-.1
        for i in range(m):
            z0=-hz+.4+wd*i+.03;z1=z0+wd-.06;t=s*(e+.05+.1*(i%2));P=[(ye-1.4,z0),(ye-1.4,z1),(top(z1),z1)]+([(top(0),0)] if z0<0<z1 else [])+[(top(z0),z0)];slab(k,'Hull',[at(t,y,z) for y,z in P],X*s*.24,8)
        slab(k,'Hull',[at(s*(e-.45),y,z) for y,z in((ye-1.2,-hz+.5),(ye-1.2,hz-.5),(ye+.1,hz-.5),(yr-.5,0),(ye+.1,-hz+.5))],X*s*.4,8)
        for z in(-1,1):e_=hx+.5;k.beam(at(s*(e_+.12),yr+.3,0),at(s*(e_+.12),ye+.1,z*(hz+.2)),.9+.2*(z>0),.5+.2*(z>0),6,'Wood',w=UP,ch=.08)
    c=at(-6.4,0,3.0)
    for i,(y0,y1,a) in enumerate(((ye+1.5,yr+.4,2.9),(yr+.45,yr+2.6,2.7),(yr+2.65,yr+3.4,3.3))):stone(k,c+UP*(y0+y1)/2,yaw,(a/2,(y1-y0)/2,a/2),.2,'Stone')
    p=W(x0+3.4,8.6,D_-1.5);k.beam(W(x0+3.4,10.2,D_-.2),W(x0+3.4,10.2,D_-1.9),.3,.3,IRON,'Metal');lantern(k,p)
def buttress():   # tebing selatan di atas rumah api: penopang batu condong tak sama tinggi, supaya bukan tembok rata; kolisinya balok BendRock di denah
    r=random.Random(3);LID[0]=23.6
    for i,b in enumerate(q for q in BL if q['Name']=='BendRock'):
        w,h,d=b['Size'];p=local(b)(0,0,d/2);n=rot(b['Yaw'])@V((0,0,1));lean=(9,7,10,8,6,10,8)[i%7];boulder(r,p.x,p.z,1.,tops(b)+1.6,w/2/.86,6.,Vector((n.x,n.z)),.5-3*math.tan(math.radians(lean)),lean,(.5,.45,.6,.5,.35,.6,.5)[i%7],i%3==1,1.1)
def tuck():   # setinggi badan, kulit tebing tidak boleh menonjol > 0,45 dari kolisinya; di atas kepala bebas menjorok
    S_=[b for b in BL if massy(b) or b['Name']=='BendRock'];RP=[b for b in BL if b.get('Shape')=='Ramp' and b['Name'] in('Ramp','Flank')];memo={};moved=0
    F_=[(rot(b.get('Yaw')),b) for b in S_]
    def fix(p):
        k=(round(p.x,3),round(p.y,3),round(p.z,3))
        if k in memo:return memo[k]
        best=None
        for M,b in F_:
            if tops(b)<p.y-.2:continue
            o=V((b['Position'][0],0,b['Position'][2]));q=M.transposed()@(V((p.x,0,p.z))-o);c=V((min(max(q.x,-b['Size'][0]/2),b['Size'][0]/2),0,min(max(q.z,-b['Size'][2]/2),b['Size'][2]/2)));d=(q-c).length
            if best is None or d<best[0]:best=(d,M@c+o)
        out=p
        if best and .45<best[0]<7:
            u=V((p.x,0,p.z))-best[1];fl=max([floor(best[1].x+u.x/best[0]*t,best[1].z+u.z/best[0]*t) for t in(1.2,2.6)]+[min(hill(m,best[1].x+u.x/best[0]*1.5,best[1].z+u.z/best[0]*1.5),tops(m)) for m in RP if within(m,best[1].x+u.x/best[0]*1.5,best[1].z+u.z/best[0]*1.5)]);a=.35+min((best[0]-.45)*.17,.4)+max(p.y-fl-6.6,0)*1.3
            if fl-2.5<p.y and best[0]>a:e=best[1]+u*(a/best[0]);out=V((e.x,p.y,e.z))
        memo[k]=out;return out
    for n,k in KS.items():
        if n.startswith('Cliff'):
            for g in('Rock','RockDark'):
                L=[]
                for P,uv,sm in k.f[g]:
                    Q=[fix(p) for p in P];moved+=any((a-b).length>.01 for a,b in zip(P,Q))
                    if len(Q)==3 and (Q[1]-Q[0]).cross(Q[2]-Q[0]).length<1e-3:continue
                    L.append((Q,uv,sm))
                k.f[g]=L
    print('MASSA dirapatkan',moved)
    f=ks('MidCenter').f['Rock'];n=0;c=V((43.9,0,-31.9))   # satu batu di bukit tanjakan timur dikecilkan: badan pemain masuk 2 stud ke dalamnya
    for i,(P,uv,sm) in enumerate(f):
        if all(math.hypot(p.x-c.x,p.z-c.z)<3 and 14.9<p.y<18.7 for p in P):f[i]=([V((c.x+(p.x-c.x)*.62,p.y-.5,c.z+(p.z-c.z)*.62)) for p in P],uv,sm);n+=1
    print('MASSA batu kecil',n)
# ---------- jalan makam & kawasan ----------
def works():
    k=ks('Trail');G=ground();r=random.Random(8);pol=lambda a,q:(math.sin(math.radians(a))*q*1.12,-math.cos(math.radians(a))*q)
    ROAD=[(-10,134),(-12,96),pol(196,64),pol(170,61),pol(143,60),pol(115,61),pol(86,62),pol(58,62),pol(34,66),pol(0,62),pol(-32,60),pol(-62,60),pol(-92,60),(-50,3),(-14,1)]
    SIDE_=[[(38,-13),(12,-4)],[(-11,-33),(-4,-12)],[(92,98),(66,70)],[(150,2),(108,-14),(84,-20)],[(118,-98),(92,-86)],[(-146,14),(-112,2)],[(-108,-104),(-86,-84)],[(-120,96),(-84,104)]];last=[];n=0
    for (x0,z0),(x1,z1) in list(zip(ROAD,ROAD[1:]))+[q for P in SIDE_ for q in zip(P,P[1:])]:
        L=math.dist((x0,z0),(x1,z1));m=max(int(L/4.4),1)
        for i in range(m):
            u=(i+.5)/m;x,z=x0+(x1-x0)*u+r.uniform(-1.5,1.5),z0+(z1-z0)*u+r.uniform(-1.5,1.5);y=G(x,z,1.9)
            if y is None or any(math.dist((x,z),q)<3.9 for q in last):continue
            last.append((x,z));flag(k,V((x,y+.02,z)),math.degrees(math.atan2(x1-x0,z1-z0))+r.uniform(-25,25),(r.uniform(1.3,2.1),.17+.04*(i%2),r.uniform(1.0,1.5)),'Rock',.12);n+=1
    k=ks('Driftwood')   # papan hanyut tipis di pantai & kawasan (<= 0,3 stud)
    for cx,cz,q,m in((104,104,24,9),(4,142,20,6),(-132,100,18,6),(126,-108,18,7),(150,6,16,5),(66,-126,16,7),(-118,-120,18,5)):
        for _ in range(m):
            a,d=r.uniform(0,6.28),q*math.sqrt(r.uniform(.05,1));x,z=cx+math.cos(a)*d,cz+math.sin(a)*d;y=G(x,z,2.6)
            if y is None or any(math.dist((x,z),e)<4.4 for e in last):continue
            last.append((x,z));a=r.uniform(0,3.14);A=V((math.cos(a),0,math.sin(a)));k.box(V((x,y+.06,z)),A,A.cross(UP),r.uniform(2.4,5),r.uniform(.8,1.3),.4,r.choice((0,1,2,5)),'Hull',ch=.05)
    print('SETAPAK',n);f=lambda Q:[tuple(round(q,1) for q in p) for p in Q];print('ANCHOR lampu',f(LAMPS));print('ANCHOR api',f(FIRES))
none=lambda k,b:None
for n_ in('Hull','Mast','ShedRoof','HallWall','HallRoof','HallCore','GraveArm','Hearth','BendRock'):SPECIAL[n_]=none
SPECIAL.update(GraveMarker=grave,GraveMound=moundof,Dais=dais,LampPost=lamppost,Peak=lambda k,b:crag(ks('Peak'),b,tops(b)+.02,'RockDark' if b['Tone']=='RockDark' else 'Rock',tops(b)>5))
def steps():   # batu pijakan otomatis ke Beacon dimatikan: jalan makam sudah dibuat works()
    global stone
    def stone(*a,**k):pass
if os.environ.get('TRY'):LATE.append(lambda:bpy.ops.wm.save_as_mainfile(filepath=f"{AV[1]}/{os.environ['TRY']}.blend"))   # simpan percobaan walau pemeriksaan gagal (dipakai mencari undian tanjakan)
FINISH+=[bow,firehouse,hut,works,buttress,cliffs,tuck,lawns,prune,steps]
_b=(69.7,-85.6);VIEWS=[((40,22,-40),(70,40,-86),17),((140,40,-170),(68,30,-84),22),((-10,40,-150),(68,32,-84),24),((150,30,-40),(68,32,-84),22),((47,20,-59),(70,40,-86),15),((-42,13,74),(-42,14,112),18),((-80,14,136),(-42,13,110),20),((-120,16,-18),(-152,9,14),20),((-20,30,190),(0,12,20),22),((-42,10,86),(4,18,30),18),((14,14,70),(43,12,58),18),((0,270,60),(0,0,0),24),((3,30,20),(0,28,-40),16),((-70,24,-90),(-50,22,-58),18),((112,16,28),(86,15,0),18),((-100,14,-90),(-118,8,-118),20)]
_shots=shots
def shots(name,cams,**kw):   # CAMS = nomor sudut (heksadesimal); EYE = "x,y,z,tx,ty,tz,lensa;..." untuk sudut bebas
    for i,p in enumerate(LAMPS):   # perkiraan PointLight di game
        l=bpy.data.lights.new(f'lamp{i}','POINT');l.energy=2600;l.color=(1,.62,.3);l.shadow_soft_size=.4;o=bpy.data.objects.new(l.name,l);o.location=(p.x,-p.z,p.y-1.4);bpy.context.scene.collection.objects.link(o)
    e=MATS['Ember'].node_tree.nodes['Principled BSDF'];e.inputs['Emission Color'].default_value=(.05,.75,.85,1);e.inputs['Emission Strength'].default_value=2.2   # di game: Neon
    bpy.context.scene.cycles.transparent_max_bounces=64;pick=os.environ.get('CAMS')
    if os.environ.get('EYE'):
        E_=[[float(q) for q in e.split(',')] for e in os.environ['EYE'].split(';')];cams=[(tuple(e[:3]),tuple(e[3:6]),e[6]) for e in E_];name+=os.environ.get('TAG','eye')+'_'
    elif name.endswith('_arah'):cams=[cams[int(i)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    elif not name.endswith(('_rock','_ramp')):cams=[VIEWS[int(i,16)] for i in pick or '01234567'];name+=(pick or 'x')+'_'
    _shots(name,cams,**kw)
