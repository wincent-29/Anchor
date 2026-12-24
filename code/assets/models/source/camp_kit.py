# Kit bangunan & barang kayu bersama untuk island_extra_*.py (Raider Outpost, Lighthouse Point): atap, gubuk, tungku, meja peta, peti,
# hammock, lonceng, perahu, rak ikan, lentera. Jalankan SESUDAH wood_kit.py; butuh bahan 'Metal', 'Canvas', 'Hull' di MATS.
# exec(open(f'{AV[1]}/camp_kit.py',encoding='utf8').read())
_kuv=K.uv;K.uv=lambda s,g,u,v,band:cuv(band%4,u,min(max(v,.02),.98)) if g in('Canvas','Black') else _kuv(s,'Wood' if g=='Hull' else g,u,v,band)
LOG_END=True;BROWN,GREY=(0,1,2),(5,6);SALVAGE=(0,1,2,2,3,5,6)   # papan bekas dari kapal yang berbeda-beda
_box=K.box
def lean(s,c,a,w,L,W,T,band,g='Wood',ch=None,plank=False,taper=1.0):   # batang tipis & isi peti tanpa bevel: 12 segitiga, bukan 28
    if plank or taper!=1 or not(min(W,T)<.75 or ch==.05):return _box(s,c,a,w,L,W,T,band,g,ch,plank,taper)
    c=V(c);a=V(a).normalized();w=V(w);w=(w-a*w.dot(a)).normalized();t=a.cross(w);u0=s.r.uniform(0,16)
    for n,b,x,h,big in((w,t,W,T,T),(-w,t,W,T,T),(t,w,T,W,W),(-t,w,T,W,W)):
        q=lambda i,j:c+n*x/2+a*i*L/2+b*j*h/2;v=.96 if big>.5 else .4;s.face(g,[q(-1,-1),q(1,-1),q(1,1),q(-1,1)],[s.uv(g,u0,.04,band),s.uv(g,u0+L,.04,band),s.uv(g,u0+L,v,band),s.uv(g,u0,v,band)],n)
    for e in(-1,1):s.face(g,[c+a*e*L/2+w*i*W/2+t*j*T/2 for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],[s.uv(g,u0+i*W*.3,.5+j*.35,band) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],a*e)
K.box=lean
LAMPS=[]   # titik cahaya: dicetak saat ekspor, disalin ke LIGHTS di generators/Island.luau
def frame(b):   # sumbu balok: W(x,y,z) dari alas; X & Z = arah samping; g = lantai (alas tertanam 0,5-0,6)
    R=rot(b.get('Yaw'));return local(b),R@V((1,0,0)),R@V((0,0,1)),*b['Size']
def flat(k,pts,band,n,uvs=None):   # lembar kain dua sisi
    for e in(-1,1):k.face('Canvas',[p+n*e*.07 for p in pts],uvs or [cuv(band,0,.05),cuv(band,4,.05),cuv(band,4,.95),cuv(band,0,.95)],n*e)
def lash(k,c,ax,rad,n=3):   # lilitan tali pengikat di sekeliling sumbu ax
    for i in range(n):q=c+ax*(i-(n-1)/2)*.36;tube(k,[q-ax*.15,q+ax*.15],[rad,rad],8,'Canvas',cap=True,band=CREAM)
def iron(k,C,rad,n=8,band=IRON):   # batang besi bulat
    m=len(k.f['Metal']);tube(k,C,rad,n,'Metal',4,cap=False);k.f['Metal'][m:]=[(q,[k.uv('Metal',u,.15+.7*(v%1),band) for u,v in uv],s) for q,uv,s in k.f['Metal'][m:]]
    for c,R_,d in((C[0],rad[0],C[0]-C[1]),(C[-1],rad[-1],C[-1]-C[-2])):
        d=d.normalized();a=d.cross(UP);a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);k.face('Metal',[c+(a*math.cos(6.2832*q/n)+b*math.sin(6.2832*q/n))*R_ for q in range(n)],[k.uv('Metal',.2*math.cos(q),.5+.2*math.sin(q),band) for q in range(n)],d)
def lantern(k,p,lit=True):   # lentera gantung; titik cahayanya dipasang di game
    if lit:LAMPS.append(p-UP*.2)
    k.box(p+UP*.72,(1,0,0),(0,0,1),1.0,1.0,.16,IRON,'Metal',ch=.03);k.box(p-UP*.72,(1,0,0),(0,0,1),1.0,1.0,.16,IRON,'Metal',ch=.03);k.box(p,UP,(1,0,0),1.28,.72,.72,OCHRE if lit else BLUE,'Canvas',ch=.05);k.beam(p+UP*.7,p+UP*1.7,.14,.14,IRON,'Metal')
    for a in(-1,1):
        for c in(-1,1):k.beam(p+V((a*.43,-.66,c*.43)),p+V((a*.43,.66,c*.43)),.12,.12,IRON,'Metal')
def roofs(name):   # pasangan baji berurutan -> (o, X, Z, setengah lebar, lebar satu sisi, y talang, y bubungan)
    q=[b for b in BL if b['Name']==name];r=[]
    for a,b in zip(q[::2],q[1::2]):
        o=(V(a['Position'])+V(b['Position']))/2;R=rot(a['Yaw']);r.append((V((o.x,0,o.z)),R@V((1,0,0)),R@V((0,0,1)),a['Size'][0]/2,a['Size'][2],o.y,o.y+a['Size'][1]))
    return r
def slope(k,o,X,Z_,hx,hz,ye,yr,style,lift=0):
    at=lambda x,t,s,y:o+X*x+Z_*(s*hz*t)+UP*(yr-(yr-ye)*t+y+lift);r=k.r
    if style=='cloth':   # layar kapal bekas: lembar tak sama lebar, melendut, tepinya robek, ditambal
        for s in(-1,1):
            nrm=(UP*hz+Z_*s*(yr-ye)).normalized();n=max(round(2*hx/5),3);C_=[-hx]+[-hx+2*hx*(i+r.uniform(-.25,.25))/n for i in range(1,n)]+[hx];T=(0,.33,.66,1.0);dip=(0,-.34,-.38,0)
            for x0,x1 in zip(C_,C_[1:]):
                for (t0,d0),(t1,d1) in zip(zip(T,dip),list(zip(T,dip))[1:]):flat(k,[at(x0,t0,s,.5+d0),at(x1,t0,s,.5+d0),at(x1,t1,s,.5+d1),at(x0,t1,s,.5+d1)],CREAM,nrm,[cuv(CREAM,x0,.1+.27*t0),cuv(CREAM,x1,.1+.27*t0),cuv(CREAM,x1,.1+.27*t1),cuv(CREAM,x0,.1+.27*t1)])
                m=4;Y=[-r.uniform(.3,1.7) for _ in range(m+1)]   # tepi robek
                for i in range(m):
                    p,q=x0+(x1-x0)*i/m,x0+(x1-x0)*(i+1)/m;F=[at(p,1.0,s,.5),at(q,1.0,s,.5),at(q,1.02,s,.5+Y[i+1]),at(p,1.02,s,.5+Y[i])]
                    for e in(-1,1):k.face('Canvas',[v+Z_*s*e*.07 for v in F],[cuv(CREAM,p,.1),cuv(CREAM,q,.1),cuv(CREAM,q,.5),cuv(CREAM,p,.5)],Z_*s*e)
                rope(k,at(x1 if x1<hx else hx-.2,0,s,.72),at(x1 if x1<hx else hx-.2,1.0,s,.72),.22,.11)
            for _ in range(1):   # tambalan
                x,t0=r.uniform(-hx+2.5,hx-2.5),r.uniform(.12,.3);F=[at(x+u,t0+v,s,.72-.12*v*3) for u,v in((-1.3,0),(1.2,.02),(1.4,.24),(-1.1,.22))];flat(k,F,CREAM,nrm,[cuv(CREAM,1,.1),cuv(CREAM,1.6,.1),cuv(CREAM,1.6,.3),cuv(CREAM,1,.3)])
    else:   # papan bekas: tiga lapis bertindih, warna campur, beberapa ditambal melintang
        n=max(round(2*hx/2.6),4);w=2*hx/n
        for s in(-1,1):
            for j,(a,c) in enumerate(((0,.40),(.33,.73),(.66,1.06))):
                for i in range(n):
                    x=-hx+w*(i+.5)+.17*(j-1);e=r.uniform(-.05,.05);y=.72-.2*j;k.beam(at(x,a,s,y-.02*(i%2)),at(x+r.uniform(-.03,.03),c+e,s,y+.1-.02*(i%2)),w-.12,.34,r.choice(SALVAGE),'Hull',w=X,ch=.05,plank=True)
            for _ in range(1):x,q=r.uniform(-hx+3,hx-3),r.uniform(.3,.8);k.beam(at(x-2.2,q,s,1.12),at(x+2.0,q+.05,s,1.12),1.3,.3,3,'Hull',w=Z_*s*hz-UP*(yr-ye))
        k.beam(at(-hx-.4,0,1,.98),at(hx+.4,0,1,.98),1.7,.55,6,'Wood',w=Z_)
def shed(k,q,style,posts):   # rangka atap di atas tiang
    o,X,Z_,hx,hz,ye,yr=q;slope(k,o,X,Z_,hx,hz,ye,yr,style)
    for s in(-1,1):k.beam(o+X*(-hx+.6)+Z_*s*(hz-1.6)+UP*(ye+.55),o+X*(hx-.6)+Z_*s*(hz-1.6)+UP*(ye+.55),1.0,1.1,5,'Wood')
    k.beam(o-X*(hx-.4)+UP*(yr-.55),o+X*(hx-.4)+UP*(yr-.55),.8,.9,6,'Wood')
    for x in(-hx+1.6,hx-1.6):
        k.beam(o+X*x-Z_*(hz-.9)+UP*(ye+1.5),o+X*x+Z_*(hz-.9)+UP*(ye+1.5),.9,.8,6,'Wood');k.beam(o+X*x+UP*(ye+1.5),o+X*x+UP*(yr-.6),.7,.7,5,'Wood')
    for b in posts:
        W,PX,PZ,w,h,d=frame(b);p=W(0,0,0);k.beam(p,V((p.x,ye+.9,p.z)),1.75,1.75,5,'Wood',ch=.2);k.box(p+UP*.95,UP,PX,1.0,2.4,2.4,6,'Wood',ch=.2)
        for d_ in(X if (o-p).dot(X)>0 else -X,Z_ if (o-p).dot(Z_)>0 else -Z_):k.beam(V((p.x,ye-3.4,p.z))+d_*.5,V((p.x,ye+.2,p.z))+d_*3.7,.6,.6,6,'Wood')
def near(q,name,r):o=q[0];return [b for b in BL if b['Name']==name and math.hypot(b['Position'][0]-o.x,b['Position'][2]-o.z)<r]
def wartable(k,b):   # meja peta + papan peta besar di belakangnya
    W,X,Z_,w,h,d=frame(b);k=ks('WarTable');r=k.r
    for a in(-1,1):
        for c in(-1,1):k.beam(W(a*(w/2-.8),.3,-d/2+.8+(c>0)*(d-2.6)),W(a*(w/2-.8),3.2,-d/2+.8+(c>0)*(d-2.6)),.7,.7,6,'Wood')
    k.box(W(0,3.45,-.5),X,Z_,w-.2,d-1.2,.5,5,'Wood',ch=.1);k.box(W(-.4,3.72,-.5),X,Z_,w-2.2,d-2.4,.22,CREAM,'Canvas',ch=.02)
    for x,z,s,q in((-2.6,-1.1,1.5,BLUE),(.6,.2,1.9,OCHRE),(2.2,-1.5,1.2,BLUE),(-1.0,-1.6,.8,OCHRE)):k.box(W(x,3.86,z),X,Z_,s,s*.7,.2,q,'Canvas',ch=.03)
    for x,z,q in((-3,-.2,RED),(1.4,-.9,RED),(3,.4,BLUE)):k.beam(W(x,3.8,z),W(x,4.8,z),.16,.16,IRON,'Metal');k.box(W(x+.32,4.55,z),X,UP,.7,.46,.12,OCHRE,'Canvas',ch=.02)
    k.box(W(0,6.4,d/2-.6),X,UP,w-.4,4.8,.5,2,'Wood',ch=.12);k.box(W(0,6.4,d/2-.95),X,UP,w-1.6,3.8,.16,CREAM,'Canvas',ch=.02)
    for i,(x,y,s) in enumerate(((-2.8,7.1,1.6),(-.4,5.8,1.2),(1.7,7.0,1.4),(3.1,5.6,1.0))):k.box(W(x,y,d/2-1.12),X,UP,s,s*.65,.12,(OCHRE,BLUE,OCHRE,BLUE)[i],'Canvas',ch=.02)
    for a in(-1,1):k.beam(W(a*(w/2-.4),.3,d/2-.55),W(a*(w/2-.4),h,d/2-.55),.8,.8,6,'Wood')
def hearth(k,b):   # tungku batu bercerobong
    W,X,Z_,w,h,d=frame(b);k=ks('Hearth'+area(V(b['Position'])));yaw=b.get('Yaw');S=lambda x,y,z,a,c,e,g='RockDark':stone(k,W(x,y,z),yaw,(a/2,c/2,e/2),.22,g)
    S(0,1.4,0,w+.3,2.4,d+.3);T=h-1.2
    for s in(-1,1):S(s*(w/2-1.0),2.5+T*.3,0,2.2,T*.62,d-.1,'Rock')
    S(0,2.4+T*.3,d/2-.8,w-3.6,T*.58,1.5);S(0,3.1+T*.62,0,w-.3,2.0,d-.4);S(0,h+1.2,.4,w*.5,5.4,d*.55,'Rock');S(0,h+4.2,.4,w*.62,1.0,d*.66)
    for i in range(5):a=i*1.25;tube(k,[W(math.cos(a)*1.1,2.8,math.sin(a)*.8-.3),W(-math.cos(a)*1.0,3.2+.12*i,-math.sin(a)*.7-.3)],[.28,.24],6,'Bark',4)
    LAMPS.append(W(0,4.2,-d/2-.6))
    for i in range(6):k.box(W(-1.1+.45*i,2.75,-.9+.35*(i%3)),X,Z_,.5,.45,.4,RED if i%2 else OCHRE,'Canvas',ch=.08)
def bell(k,b):   # rangka lonceng; loncengnya mesh terpisah
    W,X,Z_,w,h,d=frame(b);k=ks('BellFrame')
    for a in(-1,1):
        k.beam(W(a*(w/2-.6),.2,0),W(a*(w/2-.6),h,0),1.1,1.1,5,'Wood',ch=.15)
        for c in(-1,1):k.beam(W(a*(w/2-.6),.4,c*(d/2-.4)),W(a*(w/2-.6),4.4,c*.4),.7,.7,6,'Wood')
    k.beam(W(-w/2-.7,h-.2,0),W(w/2+.7,h-.2,0),1.3,1.2,6,'Wood',ch=.2)
    for s in(-1,1):
        for i in range(4):k.beam(W(-w/2-.6+(w+1.2)*(i+.5)/4,h+2.1,0),W(-w/2-.6+(w+1.2)*(i+.5)/4,h+.6,s*2.7),(w+1.2)/4-.07,.3,k.r.choice(GREY),'Wood',w=X,ch=.05)
    k=ks('AlarmBell');c=W(0,h-4.6,0);k.lathe(tuple(c),[(0,2.4),(1.1,1.0),(1.7,0),(1.95,0),(1.45,.6),(1.2,1.6),(.95,3.0),(.5,3.4),(0,3.4)],12,IRON);k.lathe(tuple(c),[(0,-.5),(.4,-.3),(.4,.1),(.12,.3),(.12,2.4)],6,IRON)
def crates(k,b):   # peti bertumpuk rapat, sebagian ditutup terpal
    W,X,Z_,w,h,d=frame(b);k=ks('Stores'+area(V(b['Position'])));r=k.r;nx,nz=max(round(w/4.2),1),max(round(d/4.2),1);cx,cz=w/nx,d/nz;g=.55;cy=(h-g)/2
    for j in range(2):
        for i in range(nx):
            for m in range(nz):
                s=.16+.1*((i+m+j)%2);c=W(-w/2+cx*(i+.5),g+cy*(j+.5),-d/2+cz*(m+.5));a,e,t=cx-s*2,cz-s*2,cy-.12;k.box(c,X,Z_,a-.3,e-.3,t-.5,r.choice(SALVAGE),'Hull',ch=.05)
                for y in(-1,1):
                    for q in(-1,1):k.box(c+UP*y*(t/2-.35)+Z_*q*(e/2-.12),X,UP,a,.62,.36,5,'Wood',ch=.06);k.box(c+UP*y*(t/2-.35)+X*q*(a/2-.12),Z_,UP,e-.64,.62,.36,5,'Wood',ch=.06)
                for q in(-1,1):k.beam(c+X*(a/2-.35)*q-UP*(t/2-.7)+Z_*(e/2+.01)*(-1),c+X*(a/2-.35)*q+UP*(t/2-.7)-Z_*(e/2+.01),.6,.3,6,'Wood')
    if r.random()<.5:
        band=CREAM;k.box(W(0,h+.16,0),X,Z_,w+.2,d+.2,.34,band,'Canvas',ch=.1)
        for q in(-1,1):k.box(W(0,h-.85,q*(d/2+.14)),X,UP,w*.96,2.0,.24,band,'Canvas',ch=.05)
def bunks(k,b):   # hammock dua tingkat di antara tiang
    W,X,Z_,w,h,d=frame(b);k=ks('Barrack');n=3;L=d/n
    for i in range(n+1):
        z=-d/2+.4+(d-.8)*i/n;tube(k,[W(0,.1,z),W(0,h,z)],[.55,.48],7,'Bark',5)
        if i<n:k.beam(W(0,h-.6,z),W(0,h-.6,z+(d-.8)/n),.6,.6,5,'Wood')
    for i in range(n):
        for y,x in((3.9,-1.2),(7.2,1.2)):
            z0,z1=-d/2+.4+(d-.8)*i/n,-d/2+.4+(d-.8)*(i+1)/n;M=6;row=[]
            for m in range(M+1):q=m/M;s=1-(2*q-1)**2;row.append([W(x*s+e*1.25*s**.6,y-1.7*s+.75*abs(e)*s**.6,z0+(z1-z0)*q) for e in(-1,-.45,.45,1)])
            for A,B in zip(row,row[1:]):
                for e in range(3):
                    F=[A[e],A[e+1],B[e+1],B[e]]
                    if min((F[v]-F[v-1]).length for v in range(4))<.02:F=[p for v,p in enumerate(F) if (p-F[v-1]).length>.02]
                    if len(F)<3:continue
                    N=(F[1]-F[0]).cross(F[-1]-F[0]).normalized()
                    for g in(-1,1):k.face('Canvas',[p+N*g*.07 for p in F],[cuv(CREAM,p.z*.5+p.x*.5,.1+.25*((v in(1,2)))) for v,p in enumerate(F)],N*g,True)
def boatrack(k,b):   # dua sekoci telungkup di atas kuda-kuda
    W,X,Z_,w,h,d=frame(b);k=ks('Cove');r=k.r
    for x in(-w*.3,w*.3):
        for z in(-1,1):k.beam(W(x,.2,z*(d/2-.5)),W(x,4.6,z*(d/2-1.3)),.9,.9,5,'Wood')
        k.beam(W(x,4.3,-d/2+.2),W(x,4.3,d/2-.2),1.1,1.1,6,'Wood',ch=.15);k.beam(W(x,1.7,-d/2+.6),W(x,1.7,d/2-.6),.7,.7,6,'Wood')
    M=10;S_=9;half=lambda t:(d/2-.35)*max(1-abs(t)**2.6,0)**.8+.25;top=lambda t:h-.5-1.5*abs(t)**2.4;rings=[]
    for m in range(M+1):
        t=2*m/M-1;x=t*(w/2-.2);ring=[]
        for s in range(S_):a=math.pi*s/(S_-1);ring.append(W(x,4.95+(top(t)-4.95)*math.sin(a)**.62,-math.cos(a)*half(t)))
        rings.append(ring)
    for m,(A,B) in enumerate(zip(rings,rings[1:])):
        for s in range(S_-1):
            q=[A[s],A[s+1],B[s+1],B[s]];c=sum(q,V())/4-W(0,5,0);band=(5,2,1,2,2,1,2,5)[s];k.face('Wood',q,[k.uv('Wood',m*2.,.05,band),k.uv('Wood',m*2.,.95,band),k.uv('Wood',m*2+2.,.95,band),k.uv('Wood',m*2+2.,.05,band)],c)
        k.face('Wood',[A[0],B[0],B[-1],A[-1]],[k.uv('Wood',0,.1,6),k.uv('Wood',2,.1,6),k.uv('Wood',2,.9,6),k.uv('Wood',0,.9,6)],-UP)
    for q,s in((rings[0],-1),(rings[-1],1)):k.face('Wood',q,[k.uv('Wood',p.y*.5,.5+.3*math.sin(i),6) for i,p in enumerate(q)],X*s)   # linggi tertutup
    k.beam(W(-w/2+1.6,h-.75,0),W(w/2-1.6,h-.75,0),.7,.9,6,'Wood',ch=.12)
def fishrack(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Smoke');ax=w>d;L,D=max(w,d),min(w,d);at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;N=Z_ if ax else X
    for u in(-L/2+.7,0,L/2-.7):
        for s in(-1,1):k.beam(at(u,.2,s*(D/2-.2)),at(u,h+.3,-s*.35),.6,.6,5,'Wood')
    for j,(y,v) in enumerate(((h-.6,0),(5.3,.75),(5.3,-.75))):
        k.beam(at(-L/2,y,v),at(L/2,y,v),.45,.45,6,'Wood');n=round(L/1.45)
        for i in range(n):
            if (i+j*2)%5==4:continue
            u=-L/2+1.0+(L-2)*i/(n-1);c=at(u,y-1.35,v);k.box(c,UP,U,1.7,.75,.42,(BLUE,CREAM)[(i+j)%2],'Canvas',ch=.12);k.box(c-UP*1.05,UP,U,.5,.95,.16,(BLUE,CREAM)[(i+j)%2],'Canvas',ch=.05)
def campfire(x,z):   # lingkar batu & kayu; tanpa kolisi, <= 0,9 stud
    y=max([0]+[b['Position'][1]+b['Size'][1] for b in BL if b['Name']=='Terrace' and all(abs(q)<s/2 for q,s in zip((lambda p:(p.x,p.z))(rot(b.get('Yaw')).transposed()@V((x-b['Position'][0],0,z-b['Position'][2]))),(b['Size'][0],b['Size'][2])))]);k=ks('Fire');o=V((x,y,z))
    for i in range(9):a=i*.698;stone(k,o+V((math.cos(a)*2.1,.2,math.sin(a)*2.1)),k.r.uniform(0,90),(k.r.uniform(.45,.62),.55,k.r.uniform(.38,.5)),.14,'RockDark')
    LAMPS.append(o+UP*2.2)
    for i in range(5):a=i*1.257;d=V((math.cos(a),0,math.sin(a)));tube(k,[o+d*1.5+UP*.25,o-d*.1+UP*1.1],[.27,.2],6,'Bark',4)
