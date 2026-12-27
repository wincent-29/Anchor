# Bentuk khas Sailor's Rest (tema Hutan Berkabut): bukit makam pelaut, rumah api, rumah penjaga makam,
# nisan batu bergores garis (jangkar, kemudi, dan patung ditolak user 2026-12-27). Dijalankan oleh island_model.py. Tanpa tekstur baru, tanpa simbol agama, tanpa kemewahan.
# Kontrak nama mesh yang digerakkan script: FlameLantern_*. Bahan Ember = bagian yang menyala (Neon sewarna BeaconConfig, World/BeaconTint).
CELL=(62,53)                                    # wilayah mesh 3 x 3 (pulau besar)
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Stone','FortMossStone'),('Soil','Sand'),('Ember','Cloth'),('Black','Cloth')):tex_(n_,g_)
EXTRA_SCALE.update(Stone=13.,Soil=12.)
THEMES[ID]=dict(THEMES['T1_MossyHollow'],tint=dict(THEMES['T1_MossyHollow']['tint'],Canvas=(.78,.80,.82),Hull=(.80,.76,.70),Wood=(.70,.69,.65),Stone=(.80,.83,.82),Soil=(.46,.40,.33),Ember=(.24,.88,.92),Black=(.20,.21,.21)))
HIDDEN_EXTRA|={'Hull','Mast','ShedRoof','Dais','LampPost','Hearth','GraveMarker','GraveMound'}   # sama dengan Core.Hidden; HallWall, HallCore, HallRoof punya inti terlihat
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
def flag(k,c,yaw,h,g='Stone',ch=.14):
    R=rot(yaw);c=V(c);o=k.r.uniform(0,9);s=SCALE[g];Q=[(-1,-1),(1,-1),(1,1),(-1,1)];ring=lambda f,y:[c+R@V((x*(h[0]-f),y,z*(h[2]-f))) for x,z in Q]
    T,M,B=ring(ch,h[1]),ring(0,h[1]-ch*.8),ring(0,-h[1]);k.face(g,T,[(p.x/s+o,p.z/s) for p in T],UP)
    for A,C,u in((T,M,1),(M,B,0)):
        for i in range(4):j=(i+1)%4;f=[A[i],A[j],C[j],C[i]];m=sum(f,V())/4-c;k.face(g,f,[(p.x/s+o,p.z/s+p.y/s) for p in f],V((m.x,0,m.z)).normalized()+V((0,u,0)))
# ---------- nisan ----------
SLABS=([(-1,0),(-1,.70),(-.74,.91),(-.24,1),(.3,.98),(.78,.87),(1,.64),(1,0)],[(-1,0),(-.96,.97),(-.52,1),(.5,.87),(.96,.70),(1,0)],   # siluet nisan: membulat, miring, meruncing, sudut gompal
    [(-1,0),(-.92,.55),(-.64,.91),(-.1,1),(.42,.92),(.84,.62),(1,0)],[(-1,0),(-.97,.94),(-.78,1),(.48,.98),(.97,.73),(1,0)])
NG=[0]
def scribble(k,Q,x0,x1,y,amp,t,kind):   # satu baris goresan: rusuk gelap yang menonjol 0,1 dari muka batu; tidak membentuk huruf
    r=k.r;n=max(int((x1-x0)/(.36 if kind else .25)/(t/.13)),3);C=[]
    for i in range(n+1):
        u=i/n;C.append((x0+(x1-x0)*u,y+(amp*(1,-1)[i%2]*r.uniform(.55,1) if kind==0 else amp*.45*math.sin(i*1.5+y*7)+r.uniform(-.03,.03))))
    N=[]
    for i,c in enumerate(C):
        a,b=C[max(i-1,0)],C[min(i+1,n)];d=Vector((b[0]-a[0],b[1]-a[1]));d.normalize();N.append((-d.y*t/2,d.x*t/2))
    f=lambda i,e:Q(C[i][0]+N[i][0]*e,C[i][1]+N[i][1]*e,.03 if e else -.1)
    for i in range(n):
        for e in(-1,1):
            q=[f(i,e),f(i+1,e),f(i+1,0),f(i,0)];k.face('Black',q,[k.uv('Black',u,v,5) for u,v in((0,.3),(.2,.3),(.2,.6),(0,.6))],Q(0,0,-1)-Q(0,0,0)+(q[0]-q[3]))
def grave(k,b):   # nisan batu: lempeng alam bersudut tumpul, sedikit condong, digores garis di sisi depan (-z)
    W,X,Z_,w,h,d=frame(b);k=ks('Graves'+area(V(b['Position'])));r=k.r;NG[0]+=1;big=w>4.5;m=r.choice((-1,1));lean=r.uniform(-.012,.045);tilt=r.uniform(-.03,.03);H=h-.5
    P=[(x*m*w/2*(1 if y==0 else r.uniform(.95,1.0)),y*H+(0 if y in(0,1) else r.uniform(-.1,.1))) for x,y in SLABS[NG[0]*7%4]]
    if m<0:P.reverse()
    L=lambda x,y,z:W(x+y*tilt,y+.5,z+y*lean);g=('Rock','RockDark','Rock')[NG[0]%3];s=SCALE[g];ch=.2 if big else .15;cx,cy=0,H*.45;o=r.uniform(0,9)
    ins=[(x-math.copysign(min(ch,abs(x)),x),y-(ch if y>H*.3 else 0)) for x,y in P];R_=[(ins,-d/2),(P,-d/2+ch),(P,d/2-ch),(ins,d/2)];n=len(P)
    for q,z,e in((ins,-d/2,-1),(ins,d/2,1)):k.face(g,[L(x,y,z) for x,y in q],[(x/s+o,y/s+z) for x,y in q],Z_*e)
    for (A,za),(B,zb) in zip(R_,R_[1:]):
        for i in range(n-1):   # alasnya terkubur: tidak digambar
            q=[L(*A[i],za),L(*A[i+1],za),L(*B[i+1],zb),L(*B[i],zb)];a=(P[i][0]+P[i+1][0])/2-cx,(P[i][1]+P[i+1][1])/2-cy;t=math.dist(P[i],P[i+1]);k.face(g,q,[(o,za/s),(o+t/s,za/s),(o+t/s,zb/s),(o,zb/s)],X*a[0]+UP*a[1]+Z_*(za+zb)*.6)
    def half(y):   # setengah lebar muka depan di ketinggian y
        c=[abs(a[0]+(e[0]-a[0])*(y-a[1])/(e[1]-a[1])) for a,e in zip(ins,ins[1:]) if min(a[1],e[1])<=y<=max(a[1],e[1]) and abs(a[1]-e[1])>.01]
        return min(c) if c else 0
    Q=lambda x,y,z:L(x,y,z-d/2);u=1.5 if big else 1.;y=H*.80;row=0
    while y>H*.30:
        a=.27*u if row==0 else .15*u;c=min(half(min(y+a,H*.97)),half(y-a))-.3*u
        if c>.45:
            e=c*(1 if row==0 else r.uniform(.72,1));x=-e+r.uniform(0,c-e)
            if row and e>.9 and r.random()<.45:j=r.uniform(-.25,.35)*e;scribble(k,Q,-e,j-.12*u,y,a,.13*u,row%2);scribble(k,Q,j+.16*u,e,y,a,.13*u,1)
            else:scribble(k,Q,-e,e,y,a,(.17 if row==0 else .13)*u,row%2)
            row+=1
        y-=(.78 if row==1 else .56)*u*r.uniform(.94,1.1)
    for q in(-1,1)[:2 if big or NG[0]%2 else 1]:flag(k,W(q*w*.42,.3 if big else .28,r.uniform(-.3,.1)*d),b.get('Yaw')+r.uniform(-30,30),(r.uniform(.5,.75)*u,r.uniform(.36,.42)*u,d*.5+r.uniform(.12,.3)),'RockDark',.15)
def moundof(k,b):   # gundukan tanah rendah dengan lingkar batu kecil
    W,X,Z_,w,h,d=frame(b);k=ks('Graves'+area(V(b['Position'])));r=k.r;n=10;R_=[]
    for f,y in((1.12,-.2),(1.0,.46),(.74,h-.36),(.3,h-.5+.62)):R_.append([W(math.copysign(abs(math.cos(a))**.7,math.cos(a))*w/2*f,y+.5-.16*0,math.copysign(abs(math.sin(a))**.7,math.sin(a))*d/2*f) for a in[6.28318*i/n for i in range(n)]])
    s=SCALE['Soil'];c=W(0,-3,0)
    for A,B in zip(R_,R_[1:]):
        for i in range(n):j=(i+1)%n;q=[A[i],A[j],B[j],B[i]];k.face('Soil',q,[(p.x/s,p.z/s) for p in q],sum(q,V())/4-c,True)
    k.face('Soil',R_[-1],[(p.x/s,p.z/s) for p in R_[-1]],UP,True)
    for i in range(5):
        a=6.28318*i/5+r.uniform(-.25,.25);p=W(math.copysign(abs(math.cos(a))**.7,math.cos(a))*(w/2+.25),.62,math.copysign(abs(math.sin(a))**.7,math.sin(a))*(d/2+.25));flag(k,p,r.uniform(0,90),(r.uniform(.42,.66),r.uniform(.26,.42),r.uniform(.34,.5)),r.choice(('Rock','RockDark')),.13)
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
for n_ in('Hull','Mast','ShedRoof','HallWall','HallRoof','HallCore','Hearth','BendRock'):SPECIAL[n_]=none
SPECIAL.update(GraveMarker=grave,GraveMound=moundof,Dais=dais,LampPost=lamppost,Peak=lambda k,b:crag(ks('Peak'),b,tops(b)+.02,'RockDark' if b['Tone']=='RockDark' else 'Rock',tops(b)>5))
def steps():   # batu pijakan otomatis ke Beacon dimatikan: jalan makam sudah dibuat works()
    global stone
    def stone(*a,**k):pass
if os.environ.get('TRY'):LATE.append(lambda:bpy.ops.wm.save_as_mainfile(filepath=f"{AV[1]}/{os.environ['TRY']}.blend"))   # simpan percobaan walau pemeriksaan gagal (dipakai mencari undian tanjakan)
FINISH+=[firehouse,hut,works,buttress,cliffs,tuck,lawns,prune,steps]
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
