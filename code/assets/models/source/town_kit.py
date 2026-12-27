# Kit pulau Tipe 3 berbangunan (Floodgate Valley, Pinewatch Fort): rumah, kulit batu bertekstur, menara, meriam, perahu, peti besi, roda, sulur,
# lantai & jalan, penyatuan mesh, kamera. exec SESUDAH MATS, THEMES[ID], CELL, dan CLIFF_* diisi. Butuh bahan Wood, Hull, Metal, Canvas, Stone, Paving,
# Plaster, Roof, Soil, Signal. Kontrak: pemanggil mengisi MINE (balok yang digambar di sini, = Core.Hidden) & FINISH.
import re,time
def borrow(name,*funcs):   # ambil definisi fungsi dari island_extra pulau lain, tanpa menjalankan isi pulaunya
    s=open(f'{AV[1]}/island_extra_{name}.py',encoding='utf8').read()
    exec('\n'.join(re.search(rf'^(def {f}\(|{f}=).*?(?=^\S|\Z)',s,re.S|re.M)[0] for f in funcs),globals())
for q_ in('wood_kit','camp_kit','cliff_kit'):
    s_=open(f'{AV[1]}/{q_}.py',encoding='utf8').read()
    if q_=='cliff_kit' and 'GorgeLeaf' in MATS:s_=s_.replace("'Foliage'","'GorgeLeaf'").replace("U=(.005,.497,.01,.925)","U=(.262,.488,.508,.98)")
    exec(s_)
PLANK=(0,1,2,2,7);OLD=(5,6)
borrow('TimberfallChute','bark','hoop','bundle','braces','planking','ladder','rail','timed','tidy','eye')
_kuv3=K.uv;K.uv=lambda s,g,u,v,band:cuv(CREAM,u,min(max(v,.02),.98)) if g=='Signal' else _kuv3(s,g,u,v,band)   # Signal = kain polos berwarna
LAND=('Front','Mid','Back','Forest','Trail','Lawn','Cliff','Ground','Shore','Path','Vine')
named=lambda n:[b for b in BL if b['Name']==n]
def near_pt(b,x,z,r):return math.hypot(b['Position'][0]-x,b['Position'][2]-z)<r
SPECIAL['Peak']=lambda k,b:PEAKS.append(b)   # batu tegak ikut menyatu dengan kulit tebing
_boulder=boulder;CLEAR=()   # CLEAR = nama balok yang tidak boleh tertembus tonjolan tebing
def boulder(r,x,z,y0,y1,hw,hd,n,out,lean=0,slope=.15,dark=False,rough=1.):
    t=Vector((-n.y,n.x))
    for g in('Container','Tool','Enemy','Mark','Guard'):
        for v in PLAN.get(g,{}).values():
            p=v['Position'];a=(p[0]-x)*n.x+(p[2]-z)*n.y
            if 0<a<8 and abs((p[0]-x)*t.x+(p[2]-z)*t.y)<hw+2 and y0<p[1]+7:out=min(out,a-4.2)
    W_=[b for b in BL if b['Name'] in CLEAR and abs(b['Position'][0]-x)<70 and abs(b['Position'][2]-z)<70]
    while out>-2.5 and any(within(b,x+n.x*q+t.x*hw*e,z+n.y*q+t.y*hw*e,.6) and b['Position'][1]<y1+2 and tops(b)>y0 for b in W_ for q in(out,out*.5) for e in(-1,-.5,0,.5,1)):out-=.5
    _boulder(r,x,z,y0,y1,hw,hd,n,out,lean,slope,dark,rough)
# ---------- bidang bertekstur ----------
def quad(k,g,P,out,s=None):
    s=s or SCALE[g];n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0])).normalized();u=UP.cross(n) if abs(n.y)<.9 else V((1,0,0));u=u.normalized();v=n.cross(u)
    if v.y<0:v=-v
    k.face(g,[V(p) for p in P],[(V(p).dot(u)/s,V(p).dot(v)/s) for p in P],out)
def skin4(k,W,X,Z_,w,d,y0,y1,g='Stone',flare=0,top=None,sides=(1,1,1,1)):   # selubung balok; flare = kakinya melebar
    e=flare;B=[W(a*(w/2+e),y0,c*(d/2+e)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))];T=[W(a*w/2,y1,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))]
    for i,o in enumerate((-Z_,X,Z_,-X)):
        j=(i+1)%4
        if sides[i]:quad(k,g,[B[i],B[j],T[j],T[i]],o)
    if top:quad(k,top,T,UP)
def brick(k,c,X,Z_,h,g='Stone',base=False):   # batu 9 muka (tanpa bevel), murah; h = setengah ukuran
    c=V(c);Q=lambda s,f:[c+X*a*(h[0]-f)+UP*s*h[1]+Z_*e*(h[2]-f) for a,e in((-1,-1),(1,-1),(1,1),(-1,1))];T,M,B=Q(1,.12),[p-UP*.12 for p in Q(1,0)],Q(-1,0);o=k.r.uniform(0,3)
    def f(P,n):quad(k,g,[p+UP*0 for p in P],n)
    f(T,UP)
    if base:f(B,-UP)
    for i,n in enumerate((-Z_,X,Z_,-X)):j=(i+1)%4;f([T[i],T[j],M[j],M[i]],n+UP);f([M[i],M[j],B[j],B[i]],n)
def ring_course(k,W,X,Z_,w,d,y,h=.9,out=.45,g='Rock'):   # lis batu keliling
    for s in(-1,1):brick(k,W(0,y,s*(d/2+out/2)),X,Z_,(w/2+out,h/2,out/2+.1),g,True);brick(k,W(s*(w/2+out/2),y,0),X,Z_,(out/2+.1,h/2,d/2-.1),g,True)
def quoins(k,W,X,Z_,w,d,y0,y1,step=2.6,g='Rock'):   # batu sudut berselang
    n=max(1,round((y1-y0)/step));t=(y1-y0)/n;f=min(1,w/11)
    for a in(-1,1):
        for c in(-1,1):
            for i in range(n):l,m=(1.7*f,1.05*f) if i%2 else (1.05*f,1.7*f);brick(k,W(a*(w/2+.28-l),y0+t*(i+.5),c*(d/2+.28-m)),X,Z_,(l,t/2-.05,m),g)
def slit(k,c,out,side,h=4.2,w=1.0,g='Rock'):   # celah panah: lubang gelap berbingkai batu
    c,out,side=V(c),V(out),V(side);k.box(c+out*.12,UP,side,h,w,.3,IRON,'Metal',ch=.02)
    for s in(-1,1):brick(k,c+side*s*(w/2+.4)+out*.1,side,out,(.38,h/2+.2,.38),g)
    brick(k,c+UP*(h/2+.6)+out*.14,side,out,(w/2+1.0,.45,.44),g,True);brick(k,c-UP*(h/2+.6)+out*.18,side,out,(w/2+1.0,.36,.5),g,True)
def window(k,c,out,side,w=3.2,h=3.6,shut=True,lit=False):   # jendela berkusen + daun jendela
    c,out,side=V(c),V(out),V(side);r=k.r;k.box(c+out*.04,side,UP,w,h,.22,BLUE if lit else IRON,'Canvas' if lit else 'Metal',ch=.02)
    for s in(-1,1):k.box(c+side*s*(w/2+.2)+out*.25,UP,side,h+.9,.5,.5,5,'Wood',ch=.05);k.box(c+UP*s*(h/2+.22)+out*(.38 if s<0 else .32),side,UP,w+1.3,.5,.76 if s<0 else .56,5,'Wood',ch=.05)
    k.box(c+out*.26,UP,side,h,.24,.24,6,'Wood',ch=.03);k.box(c+out*.16,side,UP,w,.24,.2,6,'Wood',ch=.03)
    if shut:
        for s in(-1,1):
            if r.random()<.15:continue
            t=r.uniform(-.05,.05)*(4 if r.random()<.25 else 1);u=(UP+side*t).normalized();p=c+side*s*(w/2+.5+w*.27)+out*.2;k.box(p,u,side,h+.2,w*.52,.26,r.choice((1,2,7)),'Hull',ch=.04);[k.box(p+u*y*h*.3+out*.2,side,UP,w*.44,.4,.26,5,'Wood',ch=.03) for y in(-1,1)]
def door(k,c,out,side,w=4.4,h=7.4,stoneframe=False):   # c = kaki pintu di muka dinding
    c,out,side=V(c),V(out),V(side);n=4
    for i in range(n):k.box(c+side*((i-(n-1)/2)*w/n)+UP*h/2+out*(.30+.03*(i%2)),UP,side,h,w/n-.05,.34,(5,6,5,7)[i],'Hull',ch=.05)
    for y in(.2,.78):k.box(c+UP*h*y+out*.54,side,UP,w-.3,.5,.2,IRON,'Metal',ch=.03)
    k.box(c+side*w*.33+UP*h*.48+out*.62,UP,side,.7,.3,.3,IRON,'Metal',ch=.03)
    if stoneframe:
        for s in(-1,1):
            for i in range(4):brick(k,c+side*s*(w/2+.65)+UP*(h/4*(i+.5))+out*.2,side,out,(.62+.16*(i%2),h/8-.05,.5),'Rock')
        for i in range(5):brick(k,c+side*((i-2)*(w+2.4)/5)+UP*(h+.75+.22*(2-abs(i-2)))+out*.24,side,out,((w+2.4)/10-.04,.8,.56),'Rock',True)
    else:
        for s in(-1,1):k.box(c+side*s*(w/2+.35)+UP*(h/2+.1)+out*.19,UP,side,h+.5,.7,.66,5,'Wood',ch=.08)
        k.box(c+UP*(h+.5)+out*.34,side,UP,w+2.2,.8,.8,6,'Wood',ch=.1)
    brick(k,c+UP*.35+out*.9,side,out,(w/2+.95,.42,.9),'Rock')
# ---------- atap ----------
def tiles(k,q,g='Roof',moss=0,rough=.0):   # genteng: jalur bertumpuk, bubungan, papan tepi
    o,X,Z_,hx,hz,ye,yr=q;n=max(4,round(math.hypot(hz,yr-ye)/1.9));r=k.r;at=lambda x,t,s,y:o+X*x+Z_*s*hz*t+UP*(yr-(yr-ye)*t+y)
    for s in(-1,1):
        nr=(UP*hz+Z_*s*(yr-ye)).normalized()
        for i in range(n):
            a,b=i/n,(i+1)/n;e=.0 if i<n-1 else .03;x0,x1=-hx-r.uniform(0,rough),hx+r.uniform(0,rough);P=[at(x0,a,s,.42),at(x1,a,s,.42),at(x1,b+e,s,.74),at(x0,b+e,s,.74)];u=r.randrange(6)/6
            k.face(g,P,[(x0/11+u,.02+.5*(i%2)),(x1/11+u,.02+.5*(i%2)),(x1/11+u,.48+.5*(i%2)),(x0/11+u,.48+.5*(i%2))],nr);L=[p-UP*.44 for p in P[2:]];quad(k,g,[P[3],P[2],L[0],L[1]],Z_*s,11)
            for x,p,m in((x0,(P[0],P[3]),-1),(x1,(P[1],P[2]),1)):quad(k,g,[p[0],p[1],p[1]-UP*.44,p[0]-UP*.44],X*m,11)
        P=[at(x,t,s,.1) for x,t in((-hx,0),(hx,0),(hx,1),(-hx,1))];k.face('Wood',P,[k.uv('Wood',u,v,6) for u,v in((0,.1),(6,.1),(6,.9),(0,.9))],-nr)
        for m in(-1,1):k.beam(at(m*(hx+.05),0,s,.38),at(m*(hx+.05),1.02,s,.38),.42,1.0,5,'Wood',w=X)   # papan tepi
        for _ in range(moss):x,t=r.uniform(-hx+2,hx-2),r.uniform(.25,.9);c=at(x,t,s,.45);cobble(k,c,r.uniform(1.0,1.9),.62,r,'Grass')
    m=max(3,round(hx/1.6))
    for i in range(m):e=(i==m-1)-(i==0);c=o+X*(((i+.5)/m*2-1)*hx+e*.2)+UP*(yr+.72+.05*(i%2));k.box(c,X,Z_,2*hx/m+.12,1.5,.5,0,g,ch=.18) if False else ridge(k,c,X,Z_,hx/m+abs(e)*.2,g)
def ridge(k,c,X,Z_,l,g):   # genteng bubungan: prisma segi lima
    S=[(-.95,-.42),(-.62,.22),(0,.46),(.62,.22),(.95,-.42)];E=[[c+X*e*l+Z_*z+UP*y for z,y in S] for e in(-1,1)]
    for i in range(4):quad(k,g,[E[0][i],E[0][i+1],E[1][i+1],E[1][i]],Z_*(S[i][0]+S[i+1][0])+UP*.8,11)
    for e,s in zip(E,(-1,1)):quad(k,g,e,X*s,11)
    quad(k,g,[E[0][0],E[0][4],E[1][4],E[1][0]],-UP,11)
# ---------- rumah ----------
def house(b,q,wall='Plaster',roof='tile',front=None,name=None,plinth=True,chimney=False,moss=0,ivy_=0,lit=None,stoneframe=False,shut=True,frame_=True):
    """b = balok HouseWall / GateFrame, q = atap dari roofs(), front = titik (x, z) yang dihadapi pintu; lit = lentera di pintu (True hangat, False biru)."""
    W,X,Z_,w,h,d=frame(b);k=ks(name or 'House'+area(V(b['Position'])));r=k.r;y0=.4 if plinth else 0;R_=q[1];alongx=abs(R_.dot(X))>.7;rise=q[6]-q[5]
    if plinth:quad(k,'Stone',[W(a*w/2,-.38,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);skin4(k,W,X,Z_,w+.7,d+.7,-.4,2.5,'Stone',.25);[brick(k,W(*p),X,Z_,s_,'Rock') for p,s_ in(((0,2.6,-d/2-.12),(w/2+.2,.24,.42)),((0,2.6,d/2+.12),(w/2+.2,.24,.42)),((-w/2-.12,2.45,0),(.42,.24,d/2+.1)),((w/2+.12,2.45,0),(.42,.24,d/2+.1)))]
    sides=[(-Z_,X,w,d/2),(X,Z_,d,w/2),(Z_,X,w,d/2),(-X,Z_,d,w/2)];o=W(0,0,0);f=None
    if front:v=V((front[0]-o.x,0,front[1]-o.z));f=max(range(4),key=lambda i:v.normalized().dot(sides[i][0])+(.12 if sides[i][2]>=max(w,d)-.1 else 0))
    lo=2.7 if plinth else 0;hi=h+.45
    for i,(N,A,L,D) in enumerate(sides):
        c=o+N*(D+.05);gable=abs(N.dot(R_))>.7
        if wall=='Hull':
            n=round(L/2.3)
            for j in range(n):u=(j-(n-1)/2)*L/n;top=hi+(rise*(1-abs(u)/(L/2+1))-.4 if gable else 0);k.box(c+A*u+N*(.02+.06*(j%2))+UP*((lo+top)/2-.1),UP,A,top-lo+.2,L/n-.07,.4,r.choice(PLANK),'Hull',ch=.06)
            if gable:quad(k,'Hull',[c-N*.3-A*L/2+UP*lo,c-N*.3+A*L/2+UP*lo,c-N*.3+A*L/2+UP*hi,c-N*.3+UP*(hi+rise-.4),c-N*.3-A*L/2+UP*hi],N,30)
            else:quad(k,'Hull',[c-N*.3-A*L/2+UP*lo,c-N*.3+A*L/2+UP*lo,c-N*.3+A*L/2+UP*hi,c-N*.3-A*L/2+UP*hi],N,30)
        else:
            P=[c-A*L/2+UP*(lo-.3),c+A*L/2+UP*(lo-.3),c+A*L/2+UP*hi]+([c+UP*(hi+rise-.35)] if gable else [])+[c-A*L/2+UP*hi];quad(k,wall,P,N)
        e_=.2 if wall=='Hull' else 0;c=c+N*e_   # rangka selalu di depan papan dinding
        if gable:   # balok dasar & tiang gable
            k.beam(c-A*(L/2+.2)+N*.36+UP*(h-.1),c+A*(L/2+.2)+N*.36+UP*(h-.1),.85,.7,5,'Wood')
            if frame_:k.beam(c+N*.2+UP*(h+.3),c+N*.2+UP*(h+rise-.6),.7,.5,6,'Wood',w=A);[k.beam(c+N*.13+A*s*L*.24+UP*(h+.3),c+N*.13+UP*(h+rise*.62),.55,.38,6,'Wood',w=A) for s in(-1,1)]
        else:k.beam(c-A*(L/2+.2)+N*.36+UP*(h-.35),c+A*(L/2+.2)+N*.36+UP*(h-.35),.8,.7,5,'Wood')
        if frame_ and h>7:
            k.beam(c-A*L/2+N*-.04+UP*(lo+.35),c+A*L/2+N*-.04+UP*(lo+.35),.7,.5,6,'Wood')   # di belakang papan pintu
        # bukaan: pintu di muka depan, jendela di sisanya
        m=max(1,round(L/8.5));sp=L/m;dy=lo+(h-lo)*.52;hh=min(3.6,(h-lo)*.46);used=[]
        for j in range(m):
            u=(j-(m-1)/2)*sp
            if i==f and j==m//2 and h>7:
                dh=min(7.4,h-1.6);door(k,c+A*u+UP*.4,N,A,4.4,dh-.4,stoneframe)
                if lit is not None:p=c+A*(u+3.9)+N*1.3+UP*min(dh,7.6);k.beam(p-N*1.4+UP*1.6,p+N*.3+UP*1.6,.42,.42,IRON,'Metal');lantern(k,p) if lit else bluelamp(k,p)
            elif h<=7 or hh<1.6:window(k,c+A*u+UP*(lo+(h-lo)*.5),N,A,2.8,max(1.5,min(2.4,h-lo-2.0)),False)
            else:window(k,c+A*u+UP*dy,N,A,3.0,hh,shut and sp>7.2,lit is False and r.random()<.5)
            if frame_ and j and wall!='Hull':k.beam(c+A*(u-sp/2)+UP*lo,c+A*(u-sp/2)+UP*(h-.5),.6,.5,6,'Wood',w=A)
        if gable and rise>4.2:k.box(c+N*.3+UP*(h+rise*.36),UP,A,1.7,1.5,.3,IRON,'Metal',ch=.04) if not frame_ else None
        for _ in range(ivy_):
            if r.random()<.7:ivy(k,c+A*r.uniform(-L*.4,L*.4)+UP*(h+.2),N,A,r.uniform(3.5,6),r.uniform(3,h*.75))
    for a in(-1,1):
        for c in(-1,1):e_=.32+(.2 if wall=='Hull' else 0);k.beam(W(a*(w/2+e_),lo-.2,c*(d/2+e_)),W(a*(w/2+e_),h+.2,c*(d/2+e_)),1.1,1.1,5,'Wood',ch=.1)
    if roof=='tile':tiles(k,q,moss=moss,rough=.0)
    else:
        slope(k,*q,roof)
        for s in(-1,1):
            for m in(-1,1):k.beam(q[0]+R_*m*(q[3]-.3)+UP*(q[6]+.2),q[0]+R_*m*(q[3]-.3)+q[2]*s*(q[4]+.2)+UP*(q[5]+.2),.5,.9,5,'Wood',w=R_)
            P=[q[0]+R_*a*(q[3]-.2)+q[2]*s*q[4]*t+UP*(q[6]-rise*t-.12) for a,t in((-1,0),(1,0),(1,1),(-1,1))];k.face('Wood',P,[k.uv('Wood',u,v,6) for u,v in((0,.1),(6,.1),(6,.9),(0,.9))],-UP)
    if not plinth:quad(k,'Hull',[W(a*w/2,.02,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP,30)
    if chimney:
        c=q[0]+R_*q[3]*.5+q[2]*q[4]*.34+UP*(q[6]-rise*.34);loc=lambda x,y,z:c+R_*x+q[2]*z+UP*y;skin4(k,loc,R_,q[2],2.6,2.6,-1.4,4.6,'Stone');brick(k,loc(0,4.9,0),R_,q[2],(1.65,.36,1.65),'Rock',True);[k.box(loc(0,5.6,0),UP,R_,.9,1.3,1.3,IRON,'Metal',ch=.08)]
    return k
BLUES=[]   # lentera musuh: kaca biru, dicetak terpisah
def bluelamp(k,p):lantern(k,p,False);BLUES.append(p-UP*.2)
# ---------- sulur ----------
def ivy(k,p,N,A,w,l):   # tirai sulur menempel dinding; p = tengah tepi atas
    if 'GorgeLeaf' not in MATS:return
    U=(.262,.488,.508,.98);M=3;r=k.r;G=[[p+A*w*(j/2-.5)*(1-.12*i)+N*(.72-.12*(i==0)+.16*math.sin(i*2+j))-UP*l*i/M for j in range(3)] for i in range(M+1)];fl=r.random()<.5
    for i in range(M):
        for j in range(2):uv=lambda a,b:(U[0]+(U[1]-U[0])*((1-b/2) if fl else b/2),1-(U[2]+(U[3]-U[2])*a/M));k.face('GorgeLeaf',[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)],N,True)
def kelp(k,p,h):   # rumpun rumput laut: 4 helai lembut dua sisi
    r=k.r
    for i in range(4):
        a=r.uniform(0,6.28);d=V((math.cos(a),0,math.sin(a)));s=d.cross(UP);b=p+d*r.uniform(.1,.7);l=h*r.uniform(.6,1.1);w=r.uniform(.22,.4);C=[(0,0,w*.8),(.12,.38,w),(.42,.74,w*.8),(.95,1,.04)];Q=[[b+d*l*x*.5+UP*(l*y-.1)+s*e*q for e in(-1,1)] for x,y,q in C]
        for A,B in zip(Q,Q[1:]):
            for e in(-1,1):n=(B[0]-A[0]).cross(s)*e;quad(k,'Kelp',[A[0]-n.normalized()*0,A[1],B[1],B[0]],n) if n.length>0 else None
# ---------- tembok batu ----------
def merlons(k,W,ax,L,y,v,t=2.0,h=2.8,step=5.6,keep=.85,g='Stone',X=None,Z_=None):   # gerigi sepanjang sumbu ax ('x'/'z') di sisi v
    n=max(2,round(L/step));s=L/n;A,B=(X,Z_) if ax=='x' else (Z_,X)
    for i in range(n):
        if k.r.random()>keep:continue
        u=(i-(n-1)/2)*s;hh=h*(1 if k.r.random()<.75 else k.r.uniform(.35,.7));p=W(u,y+hh/2,v) if ax=='x' else W(v,y+hh/2,u);brick(k,p,A,B,(s*.3,hh/2,t/2),g)
        if hh==h:brick(k,p+UP*(hh/2+.22),A,B,(s*.3+.25,.24,t/2+.25),'Rock',True)
PLANES=[]
def box_faces(c,X,Z_,hx,hz):return [(n,n.dot(c)+h,c+n*h,t,w) for n,h,t,w in((X,hx,Z_,hz),(-X,hx,Z_,hz),(Z_,hz,X,hx),(-Z_,hz,X,hx))]
def free(boxes):   # True bila tidak ada sisi yang hampir sebidang dengan sisi tembok / menara yang sudah terdaftar
    for q in boxes:
        for n,d,p,t,w in box_faces(*q):
            for n2,d2,p2,t2,w2 in PLANES:
                if n.dot(n2)>.985 and abs(d-p.dot(n)+n.dot(p-p2))<.125 and abs((p-p2).dot(t))<w+w2-.03:return False
    return True
def claim(boxes):
    for q in boxes:PLANES.extend(box_faces(*q))
def settle_box(options):   # options = daftar (nilai, kotak-kotaknya); pakai yang pertama bebas
    for v,B in options:
        if free(B):claim(B);return v
    claim(options[0][1]);print('TEMBOK tidak ada pilihan bebas');return options[0][0]
def rampart(b,crown=True,slits=True,name=None):   # ruas tembok benteng: kulit batu bata, kaki melebar, lis, gerigi yang sebagian runtuh
    W,X,Z_,w,h,d=frame(b);k=ks(name or 'Wall'+area(V(b['Position'])));r=k.r;ax='x' if w>=d else 'z';L,D=max(w,d),min(w,d);g='Stone' if b.get('Tone')!='RockLight' else 'Stone'
    wx=ax=='x';o=W(0,0,0);hx=lambda J,e:(w/2-e if wx else w/2+J) ;hz=lambda J,e:(d/2+J if wx else d/2-e)
    J,cut=settle_box([((J,t),[(o,X,Z_,hx(.1+J/2,t),hz(.1+J/2,t)),(o,X,Z_,hx(.25+J/2,.75+t),hz(.25+J/2,.75+t))]) for t in(0,-.14,.14,-.28) for J in(0,.26,.52,.78,1.04)]);cut*=2   # ruas yang bersebelahan sedikit beda tebal supaya kulitnya tidak sebidang
    skin4(k,W,X,Z_,w+(-cut if wx else .2+J),d+(.2+J if wx else -cut),1.9,h+.02,g,0,'Paving');skin4(k,W,X,Z_,w+(-1.5-cut if wx else .5+J),d+(.5+J if wx else -1.5-cut),-.6,2.0,'StoneDark',.3);N=Z_ if ax=='x' else X;A=X if ax=='x' else Z_;o=W(0,0,0);s=1 if N.dot(V((o.x,0,o.z)))>0 else -1;at=lambda u,y,v:W(u,y,v) if ax=='x' else W(v,y,u)
    for e in(-1,1):brick(k,at(0,2.05+J*.5,e*(D/2+.18+J/2)),A,N,(L/2-.32,.26,.3),'Rock')
    if h>11:
        for e in(-1,1):brick(k,at(0,h-1.0-J*.5,e*(D/2+.26+J/2)),A,N,(L/2-.32,.42,.38),'Rock',True)
    if crown:
        merlons(k,W,ax,L,h,s*(D/2-1.0),X=X,Z_=Z_)
        if h>14:   # tiang penguat & celah panah
            m=max(1,round(L/15))
            for i in range(m+1):
                u=(i/m-.5)*(L-3.65)
                for e in(-1,1):
                    f=lambda du,dv:at(u+du,h*.36,e*(D/2+.35+J+dv))
                    c=settle_box([(f(du,dv),[(f(du,dv),A,N,1.15,.55)]) for dv in(0,.13,.26) for du in(0,.2,-.2,.4,-.4)]);brick(k,c,A,N,(1.15,h*.36+.3,.55),'StoneDark')
            if slits:
                for i in range(m):u=((i+.5)/m-.5)*(L-3.2);slit(k,at(u,h*.52,s*(D/2+.12)),N*s,A);slit(k,at(u,h*.52,-s*(D/2+.12)),-N*s,A)
    for _ in range(3 if h>11 else 1):   # batu rontok di kaki tembok
        u=r.uniform(-L*.45,L*.45);e=r.choice((-1,1));cobble(k,at(u,.25,e*(D/2+r.uniform(1.3,2.6))),r.uniform(.6,1.1),r.uniform(.5,.8),r,r.choice(('Rock','RockDark')))
    return k,at,A,N,s
def gun(name,b,small=False):   # meriam benteng menghadap -Z lokal
    W,X,Z_,w,h,d=frame(b);k=ks(name);H=h*.66;f=.8 if small else 1.
    for s in(-1,1):   # pipi gerobak bertingkat
        for z0,z1,y1 in((-3.2,-.6,.92),(-.6,1.6,.74),(1.6,4.0,.5)):k.box(W(s*1.05*f,H*(y1+.24)/2,(z0+z1)/2*f),Z_,UP,(z1-z0)*f,H*(y1-.22),.62,5,'Wood',ch=.06)
        for z in(-2.3,2.7):
            c=W(s*1.55*f,H*.24,z*f);iron(k,[c-X*s*.05,c+X*s*.5],[H*.24,H*.24],10) if False else wheel_disc(k,c,X*s,H*.24)
    for z in(-2.3,2.7):k.beam(W(-1.6*f,H*.24,z*f),W(1.6*f,H*.24,z*f),.5,.5,6,'Wood')
    a=.05;A=lambda z,y=0:W(0,H*.98+y-z*a,z);iron(k,[A(4.9*f),A(4.5*f),A(4.2*f)],[.2,.5*f,.3*f],8);iron(k,[A(4.2*f),A(3.9*f),A(1.4*f),A(1.35*f),A(-1.6*f),A(-1.65*f),A(-5.8*f),A(-6.2*f),A(-6.9*f),A(-7.1*f)],[.7*f,1.28*f,1.18*f,1.05*f,.98*f,.9*f,.74*f,.98*f,.98*f,.72*f],10)
    for z,r_ in((3.6,1.36),(1.35,1.27),(-1.7,1.1)):hoop(k,A(z*f),Z_,r_*f,.4)
    k.box(A(-7.12*f),Z_,X,.14,.82*f,.82*f,6,'Wood',ch=.16);k.beam(W(-1.7*f,H*.98,-.9*f),W(1.7*f,H*.98,-.9*f),.62,.62,IRON,'Metal')
def wheel_disc(k,c,ax,R_,t=.55,g='Hull'):
    n=9;a=ax.cross(UP).normalized();E=[[c+ax*e*t+(a*math.cos(6.2832*i/n)+UP*math.sin(6.2832*i/n))*R_ for i in range(n)] for e in(0,1)]
    for i in range(n):j=(i+1)%n;F=[E[0][i],E[0][j],E[1][j],E[1][i]];k.face(g,F,[k.uv(g,i*.5,.1,5),k.uv(g,i*.5+.5,.1,5),k.uv(g,i*.5+.5,.9,5),k.uv(g,i*.5,.9,5)],sum(F,V())/4-c-ax*t/2)
    for e,s in((E[0],-1),(E[1],1)):k.face(g,e,[k.uv(g,math.cos(i)*.4,.5+.35*math.sin(i),5) for i in range(n)],ax*s)
def shot_pile(k,c,X,Z_,r_=.42):   # tumpukan peluru rendah (< 1 stud)
    for x,y,z in((-1,0,-.5),(0,0,-.5),(1,0,-.5),(-.5,0,.4),(.5,0,.4),(-.5,.7,0),(.5,.7,0)):k.lathe(tuple(V(c)+X*x*.84+Z_*z*.9+UP*(y+r_)),[(0,-r_),(r_*.8,-r_*.6),(r_,0),(r_*.8,r_*.6),(0,r_)],7,IRON)
# ---------- roda pemutar, peti besi, perahu ----------
def handwheel(k,c,ax,R_,g='Signal'):   # hanya rodanya, simetris: script memutarnya di pusat mesh
    a=ax.cross(UP).normalized();n=12;P=[(a*math.cos(6.2832*i/n)+UP*math.sin(6.2832*i/n)) for i in range(n)]
    for i in range(n):k.beam(c+P[i]*R_,c+P[(i+1)%n]*R_,.62,.66+.22*(i%2),3,g,w=ax,ch=.1)
    for i in range(0,n//2,3):k.beam(c-P[i]*(R_+.95),c+P[i]*(R_+.95),.42,.22+.07*i,3,g,w=ax,ch=.06)
    k.box(c,ax,UP,1.3,1.3,1.3,3,g,ch=.3)
def strongbox(name,b,face):   # peti besi besar bertutup lengkung
    W,X,Z_,w,h,d=frame(b);k=ks(name);k.box(W(0,h*.36,0),X,Z_,w-.4,d-.4,h*.62,2,'Hull',ch=.12);n=7;hh=h*.67;R_=[]
    for x in(-w/2+.15,w/2-.15):R_.append([W(x,hh+(h-hh)*math.sin(math.pi*i/n)*1.05,-math.cos(math.pi*i/n)*(d/2-.12)) for i in range(n+1)])
    for i in range(n):F=[R_[0][i],R_[0][i+1],R_[1][i+1],R_[1][i]];q=(1,7)[i%2];k.face('Hull',F,[k.uv('Hull',0,.1,q),k.uv('Hull',0,.9,q),k.uv('Hull',w/2,.9,q),k.uv('Hull',w/2,.1,q)],sum(F,V())/4-W(0,hh-.5,0))
    for m,s in((0,-1),(1,1)):k.face('Hull',R_[m],[k.uv('Hull',i*.3,.5+.3*math.sin(i),1) for i in range(n+1)],X*s)
    k.face('Hull',[R_[0][0],R_[0][n],R_[1][n],R_[1][0]],[k.uv('Hull',0,.1,2)]*2+[k.uv('Hull',3,.9,2)]*2,-UP)
    for x in(-w*.33,0,w*.33):
        for i in range(n):a,c=[W(x,hh+(h-hh)*math.sin(math.pi*e/n)*1.05+.12,-math.cos(math.pi*e/n)*(d/2)) for e in(i,i+1)];k.beam(a,c,.8,.24,IRON,'Metal',w=X)
        for s in(-1,1):k.box(W(x,h*.35,s*(d/2-.08)),UP,X,h*.62,.8,.26,IRON,'Metal',ch=.04)
    f=1 if (V((face[0],0,face[1]))-W(0,0,0)).dot(Z_)>0 else -1;k.box(W(0,hh-.1,f*(d/2+.14)),X,UP,1.7,1.9,.46,3,'Signal',ch=.1)
def skiff(name,b,tilt=0,roll=0,oars=True):   # sekoci terbuka, haluan ke -Z lokal; b = kotak batasnya
    W0,X,Z_,w,h,d=frame(b);k=ks(name);M=rot(b.get('Yaw'))@Matrix.Rotation(math.radians(tilt),3,'X')@Matrix.Rotation(math.radians(roll),3,'Z');o=W0(0,h/2,0);W=lambda x,y,z:o+M@V((x,y-h/2,z));N,S_=10,9;rows=[[],[]]
    for m in range(N+1):
        t=2*m/N-1;hb=(w/2)*(max(1-abs(t)**2.4,0)**.75*.96+.04)*(1 if t<0 else 1);sh=h*(.80+.20*abs(t)**2.2);bot=h*.42*max(abs(t)-.55,0)**1.6*(1.6 if t<0 else 1)
        for q,e in enumerate((0,.24)):rows[q].append([W(math.sin(a)*max(hb-e,.03),bot+e+(sh-bot-e)*(1-math.cos(a))**.8,t*(d/2-e)) for a in[math.pi/2*(2*i/(S_-1)-1) for i in range(S_)]])
    for q,s in((0,1),(1,-1)):
        for A,B in zip(rows[q],rows[q][1:]):
            for i in range(S_-1):
                F=[A[i],A[i+1],B[i+1],B[i]];c=sum(F,V())/4;F=[p for j,p in enumerate(F) if (p-F[j-1]).length>.03]
                if len(F)>2:band=(5,1,2,1,1,2,1,5)[i];k.face('Hull',F,[k.uv('Hull',(p-o).dot(Z_),(.08,.92)[j in(1,2)],band) for j,p in enumerate(F)],((c-W(0,h*.75,0))-Z_*(c-W(0,h*.75,0)).dot(Z_)*.6)*s)
    for i in(0,S_-1):   # bibir
        for m in range(N):
            a,c=(rows[0][m][i]+rows[1][m][i])/2,(rows[0][m+1][i]+rows[1][m+1][i])/2;k.beam(a+UP*.08,c+UP*.08,.62,.36,5,'Wood')
    for z in(-.45,.05,.5):hb=(w/2)*max(1-abs(z)**2.4,0)**.75;k.box(W(0,h*.57,z*d/2),X,Z_,2*hb-.7,1.3,.24,3,'Hull',ch=.05)
    if oars:
        for s in(-1,1):k.beam(W(s*.8,h*.72,-d*.30),W(s*1.3,h*.76,d*.34),.26,.26,3,'Wood');k.box(W(s*1.36,h*.77,d*.38),M@V((s*.07,0,1)),X,2.4,.8,.05,3,'Hull',ch=.01)
def table_awning(k,b,crate=None):   # kanopi lapak di atas peti: empat tiang, kain melendut
    W,X,Z_,w,h,d=frame(b);fy=floor(b['Position'][0],b['Position'][2])-b['Position'][1];r=k.r
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.4),fy-.3,c*(d/2-.4)),W(a*(w/2-.4),h+(.9 if c<0 else -.1),c*(d/2-.4)),.55,.55,5,'Wood')
    M=4
    for i in range(M):
        x0,x1=-w/2-.6+(w+1.2)*i/M,-w/2-.6+(w+1.2)*(i+1)/M
        for j in range(3):z0,z1=-d/2-.7+(d+1.4)*j/3,-d/2-.7+(d+1.4)*(j+1)/3;y=lambda z,q:h+.75-(z/d+.5)*1.1-.55*math.sin(math.pi*min(max(z/d+.5,0),1));P=[W(x0,y(z0,0),z0),W(x1,y(z0,0),z0),W(x1,y(z1,0),z1),W(x0,y(z1,0),z1)];flat(k,P,CREAM,UP)
        F=[W(x0,h-.35,d/2+.7),W(x1,h-.35,d/2+.7),W(x1,h-1.5-r.uniform(0,.6),d/2+.76),W(x0,h-1.5-r.uniform(0,.6),d/2+.76)];flat(k,F,CREAM,Z_)
def cloth(k,c,side,N,w,l,ragged=1.2,band=CREAM):   # kain gantung kumuh di dinding; c = tengah tepi atas
    r=k.r;n=4;k.beam(c-side*(w/2+.5)+UP*.1,c+side*(w/2+.5)+UP*.1,.34,.34,5,'Wood')
    B=[r.uniform(0,ragged)*(1 if i%2 else .3) for i in range(n+1)]
    for i in range(n):
        x0,x1=-w/2+w*i/n,-w/2+w*(i+1)/n;g=lambda x,y,j:c+side*x-UP*y+N*(.1+.16*math.sin(x*1.1+y*.5));P=[(g(x0,0,0),g(x1,0,0),g(x1,l*.5,0),g(x0,l*.5,0)),(g(x0,l*.5,0),g(x1,l*.5,0),g(x1,l-B[i+1],0),g(x0,l-B[i],0))]
        for F in P:flat(k,list(F),band,N)
# ---------- lantai ----------
PADS=[];PAVED=lambda b:b['Tone'] in('Rock','RockLight')   # pulau boleh menggantinya
SPECIAL['Pad']=lambda k,b:PADS.append(b)
DEEP_FLOOR=lambda b:False   # teras yang lantainya lumpur, bukan rumput
def ground():   # rumput bertingkat menyatu; jalan tanah; lantai batu tiap petak
    lv={}
    for b in PADS:
        if b['Tone']=='Grass':t=tops(b);lv.setdefault(0 if t<1.12 else 1 if t<1.95 else 2,[]).append(b)
    vis={0:.82,1:1.62,2:2.59}
    for i,L in lv.items():sheet(ks('Forest%d'%i),'Grass',merged([rect(b) for b in L],.5),vis[i]-1.6,vis[i],.24)
    TT=[]
    for t in sorted((tops(b) for b in BL if b['Name']=='Terrace'),reverse=True):
        if not TT or TT[-1]-t>=.13:TT.append(t)
    def seen(x,z):
        y=floor(x,z);y=min((t for t in TT if -.001<=t-y<.13),default=y)   # tinggi rumput yang tampak (lawns menyatukan beda tipis)
        for i,L in lv.items():
            if any(within(b,x,z,.5) for b in L):y=max(y,vis[i])
        return y
    G={}
    for b in PADS:
        if b['Tone']=='Path' and not PAVED(b):
            a=rot(b.get('Yaw'));o=V(b['Position']);y=max(seen(q.x,q.z) for u in(-.42,0,.42) for v in(-.45,-.2,0,.2,.45) for q in[o+a@V((u*b['Size'][0],0,v*b['Size'][2]))]);G.setdefault(round(y+.2,2),[]).append(b)
        elif PAVED(b):sheet(ks('Trail'+area(V(b['Position']))),'Paving',merged([rect(b)],.0,.5),tops(b)-.9,tops(b)+.02,.14)
    for y,L in G.items():sheet(ks('Trail'),'Soil',merged([(b['Position'][0],b['Position'][2],b['Size'][0]+1.2*math.sin(j*2.1),b['Size'][2]+1.5,b.get('Yaw') or 0) for j,b in enumerate(L)],.55,3.2),y-.75,y,.16)
def lawns():   # rumput setingkat = satu hamparan; lantai batu & lumpur untuk teras tertentu
    lv={}
    for b in sorted(BL,key=lambda b:-tops(b)):   # beda tinggi < 0,13 = satu lembar, tidak bertumpuk tipis
        if b['Name']=='Terrace':g='Grass' if b.get('Tone')=='Grass' and not DEEP_FLOOR(b) else 'Mud' if DEEP_FLOOR(b) else 'Paving';y=tops(b);q=next((q for q in lv if q[0]==g and abs(q[1]-y)<.13),None) or (g,round(y,2));lv.setdefault(q,[]).append(rect(b))
    for i,((g,y),q) in enumerate(lv.items()):sheet(ks('Lawn%d'%round(y)),g,merged(q,.62-.12*(i%4)),y-1.4,y+.02,.24)   # tepi lembar berbeda sedikit supaya sisinya tidak sebidang
def sheds(style,skip=()):   # atap di atas tiang (bukan rumah): style(q, i) -> 'cloth' / 'shingle'
    P=named('Post');n=0
    for q in OPEN:
        own=[b for b in P if abs((V(b['Position'])-q[0]).dot(q[1]))<q[3]+1 and abs((V(b['Position'])-q[0]).dot(q[2]))<q[4]+1 and b['Position'][1]<q[5]];s=style(q,n);n+=1;shed(ks('Shed'+area(q[0])),q,s,own);[USED.add(id(b)) for b in own]
USED=set();OPEN=[];ATTIC=[]
def pair_roofs():   # atap -> pemiliknya: (daftar (balok dinding, atap), atap lepas)
    for b in BL:b.setdefault('Yaw',0)
    R=[];W_=[b for b in BL if b['Name'] in('HouseWall','GateFrame','ClockTower','Watchtower')]
    for q in roofs('ShedRoof'):
        own=[b for b in W_ if near_pt(b,q[0].x,q[0].z,1.2) and abs(tops(b)-q[5])<1.2]
        if own:R.append((own[-1],q));ATTIC.append(((q[0].x,(q[5]+q[6])/2-.4,q[0].z),(q[3]*2-.8,q[6]-q[5]+.6,q[4]*1.1),own[-1]['Yaw'] if abs(q[1].dot(rot(own[-1]['Yaw'])@V((1,0,0))))>.7 else own[-1]['Yaw']+90))   # loteng tertutup
        else:OPEN.append(q)
    return R
def lampout():
    for n,L in(('lampu',LAMPS),('biru',BLUES)):print('ANCHOR',n,'; '.join(f'{{ {p.x:.1f}, {p.y:.1f}, {p.z:.1f} }}' for p in L))
SOLO=()   # awalan mesh yang nanti digerakkan script
def gather(cell=None):   # benda diam disatukan per bahan & wilayah
    G={}
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        if o.name.startswith(SOLO):continue
        v=o.data.vertices;c=sum((q.co for q in v),Vector())/len(v);land=o.name.startswith(LAND);g=o.name.rsplit('_',1)[1].split('.')[0]
        if land and not o.name.startswith(('Vine','Cliff','Trail')) or g=='Sand':continue
        G.setdefault(('Town' if not land else o.name[:4],area(V((c.x,c.z,-c.y))),g),[]).append(o)
    for (n,a,g),L in G.items():
        while L:   # paling banyak 19 ribu segitiga per mesh (batas Roblox 20 ribu)
            T_=[];s=0
            while L and (not T_ or s+tri(L[0])<19000):s+=tri(L[0]);T_.append(L.pop(0))
            bpy.ops.object.select_all(action='DESELECT')
            for o in T_:o.select_set(True)
            bpy.context.view_layer.objects.active=T_[0]
            if len(T_)>1:bpy.ops.object.join()
            T_[0].name=T_[0].data.name=f'{n}{a}{len(L) or ""}_{g}'
    print('MESH',sum(o.type=='MESH' for o in bpy.context.scene.objects),'terbesar',max(tri(o) for o in bpy.context.scene.objects if o.type=='MESH'))
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def prune():   # tirai sulur yang bertumpuk dengan tirai lain dibuang utuh
    global SEALED;SEALED=solid('HouseWall','Pillar','GateFrame','ClockTower','Canal','RuinWall','Watchtower','Terrace')+ATTIC
    g=dict(globals());exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),g);n=0
    for _ in range(4):
        A=[o for o in bpy.context.scene.objects if o.name.startswith(('Vine','Kelp'))];bad={}
        for a,b,d,s,p,m in g['zfind'](A):bad.setdefault(a,[]).append(p)
        if not bad:break
        for o in A:
            if o.name not in bad:continue
            bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4) if False else None;bm.faces.ensure_lookup_table();P=[(sum((v.co for v in f.verts),Vector())/len(f.verts),f) for f in bm.faces]
            hit={min(P,key=lambda q:(q[0]-p).length)[1] for p in bad[o.name]};at={}
            for f in bm.faces:
                for v in f.verts:at.setdefault(tuple(round(c,2) for c in v.co),set()).add(f)
            kill=set();todo=list(hit)
            while todo:
                f=todo.pop()
                if f in kill:continue
                kill.add(f);todo+=[q for v in f.verts for q in at[tuple(round(c,2) for c in v.co)] if q not in kill]
            n+=len(kill);bmesh.ops.delete(bm,geom=list(kill),context='FACES');bm.to_mesh(o.data);bm.free();o.data.update()
    print('SULUR dibuang',n,'muka')
def tidy():   # tanah & rumput ikut diperiksa sebagai benda tetap
    g=dict(globals());exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),g);exec(open(f'{AV[1]}/znudge.py',encoding='utf8').read(),g)
    A=[o for o in bpy.context.scene.objects if o.type=='MESH'];land=[o for o in A if o.name.startswith(('Lawn','Trail','Forest','Clif','Front','Mid','Back'))]
    for o in A:o.data.update()
    step=[o for o in land if o.name.startswith(('Front','Mid','Back')) and '_Sand' not in o.name];fix=[o for o in land if o not in step];mine=[o for o in A if not o.name.startswith(LAND)]+step
    if os.environ.get('RESUME'):   # lanjutkan dari KEEP yang modelnya sama: hanya letak titiknya yang diambil
        old={}
        with bpy.data.libraries.load(os.environ['RESUME']) as(src,dst):names=list(src.objects);dst.objects=list(src.objects)
        for nm,o in zip(names,dst.objects):
            if o and o.type=='MESH':old[nm]=o
        bad=[o.name for o in mine if o.name not in old or len(old[o.name].data.vertices)!=len(o.data.vertices)];print('RAPI lanjut, beda:',bad)
        for o in mine:
            if o.name not in bad:
                for v,w in zip(o.data.vertices,old[o.name].data.vertices):v.co=w.co
                o.data.update()
        for o in old.values():bpy.data.objects.remove(o)
        if bad:g['settle'](mine,rounds=4,fixed=fix)
    else:g['settle'](mine,rounds=14,fixed=fix);g['settle'](mine,rounds=5,fixed=fix)   # putaran kedua: batas geser dihitung ulang untuk sisanya
    if os.environ.get('KEEP'):bpy.ops.wm.save_as_mainfile(filepath=os.environ['KEEP'],copy=True)   # keadaan sebelum penyelesaian, untuk menguji zfinish.py saja
    exec(open(f'{AV[1]}/zfinish.py',encoding='utf8').read(),g);g['finish'](mine,fix)
def solid(*names):   # bagian dalam bangunan padat tidak bisa dimasuki: kamera pemeriksa lubang dilewati di sana
    return [((b['Position'][0],b['Position'][1]+b['Size'][1]/2,b['Position'][2]),(b['Size'][0]-.1,b['Size'][1]+.1,b['Size'][2]-.1),b.get('Yaw') or 0) for n in names for b in named(n)]
def last(A,BOX):   # sesudah disatukan: sisa satu-dua titik yang baru terlihat, termasuk sulur
    g=dict(globals());exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),g);exec(open(f'{AV[1]}/zfinish.py',encoding='utf8').read(),g)
    fix=[o for o in A if o.name.startswith(('Lawn','Trail','Forest','Clif','Ground','Shore'))]
    g['finish']([o for o in A if o not in fix],fix,boxes=BOX)
BUILT=[prune,tidy,gather] if MODE not in('shot','around') else []
if MODE=='shot':
    _shots=shots
    def shots(name,cams,**k):
        E=json.load(open(os.environ['EYE'],encoding='utf8'));k['res']=(1000,620);bpy.context.scene.cycles.transparent_max_bounces=32;N_=[v for v in os.environ.get('VIEWS','').split(',') if v] or list(E)
        _shots('T_',[eye(*E[v]) for v in N_],**k)
        for i,v in enumerate(N_):os.replace(f'{SCR}/T_{i}.png',f'{SCR}/T_{v}.png')
