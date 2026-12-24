# Bentuk khas Verdant Gorge (dibaca island_model.py): dinding tebing pucat menerus, aliran sungai, sulur di bibir tebing.
# Tekstur GorgeCliff (512, berulang mulus) dibuat dengan: python island_extra_VerdantGorge.py, dari folder berisi tex2/ & mist_forest_tex.py.
# tex2/ juga butuh Water_* (textures_ocean) dan GorgeLeaf_* (textures_gorge).
try:import bpy
except ImportError:
    exec(open('mist_forest_tex.py',encoding='utf8').read().split('# ---------- kulit kayu')[0])
    N=512;st=noise(N,46,15);fi=noise(N,16,3.5);bl=noise(N,40);fl=noise(N,7,26);h=sm(-1.8,1.6,st*.7+fi*.3+fl*.4)
    C=np.array([.90,.775,.675])[None,None]*((.935+.08*h)*(1+.025*bl))[...,None]
    w=(sm(.4,1.9,noise(N,60,24))*.34)[...,None];C=C*(1-w)+np.array([.80,.63,.53])*w        # lajur tanah kemerahan
    w=(sm(.9,2.1,noise(N,60,20))*.34)[...,None];C=C*(1-w)+np.array([.93,.865,.79])*w       # lajur pucat
    out('GorgeCliff_Color',C);normal('GorgeCliff_Normal',soft(h,1.4),2.2);out('GorgeCliff_Roughness',np.full((N,N),.95));raise SystemExit
THEMES[ID]=dict(Rock='Rock',tint=dict(Rock=(.98,.93,.90),RockDark=(.74,.69,.66),Grass=(1,1,.86),Sand=(.93,.93,.96),Cliff=(1,1,1),CliffDark=(.86,.80,.76),Water=(.58,.70,.68)))
def tmat(n,tex_,alpha=False):
    m=mat(tex_,0);m.name=n
    if alpha:
        t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
        t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha'])
    return m
MATS.update(Cliff=tmat('Cliff','GorgeCliff'),CliffDark=tmat('CliffDark','GorgeCliff'),Water=tmat('Water','Water'),GorgeLeaf=tmat('GorgeLeaf','GorgeLeaf',True))
DECOR_LIBS['GorgeForest']=['Gorge%s_Gorge%s'%(n,g) for n in('Canopy','Spire','Vine','TreeFern','Taro','Bush') for g in('Bark','Leaf')]
HIDDEN_EXTRA.add('Stream')
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def dist(p,b):   # jarak titik (x,z) ke tepi balok, 0 di dalam
    q=rot(b.get('Yaw')).transposed()@V((p.x-b['Position'][0],0,p.y-b['Position'][2]));return math.hypot(max(abs(q.x)-b['Size'][0]/2,0),max(abs(q.z)-b['Size'][2]/2,0))
def cliff(k,B,seed,amp=1,cap=True,vines=True):   # satu tebing utuh dari balok-balok Peak yang bersentuhan
    r=random.Random(seed);ph=[r.uniform(0,6.3) for _ in range(9)];top=lambda b:b['Position'][1]+b['Size'][1]
    crack=[b for b in B if b['Size'][0]<=6];span=sum(b['Size'][0] for b in B)>40
    def H(p):return max(top(b)-1.15*max(dist(p,b)-.6,0) for b in B)+.35
    for loop in merged([(b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0) for b in B],.5,.85):
        P=[];S=0
        for a,b in zip(loop,loop[1:]+loop[:1]):
            n=max(1,round((b-a).length/1.45));P+=[a.lerp(b,i/n) for i in range(n)]
        N=len(P);out=[]
        for i in range(N):
            d=P[(i+2)%N]-P[i-2];out.append(Vector((d.y,-d.x)).normalized())
        s=[0]
        for i in range(1,N+1):s.append(s[-1]+(P[i%N]-P[i-1]).length)
        f=2*math.pi/s[-1];cy=lambda per:f*round(s[-1]/per)   # gelombang yang menyambung di ujung lingkaran
        c1,c2,c3=cy(17),cy(7.3),cy(3.7)
        b0=0 if len(B)>1 else max(top(B[0])-11,0)
        near=[min([abs((rot(c.get('Yaw')).transposed()@V((p.x-c['Position'][0],0,p.y-c['Position'][2]))).x) for c in crack] or [99]) for p in P]   # jarak mendatar ke garis retakan, menurut arah tebingnya
        def floor_at(p):   # lantai yang bisa dipijak tepat di depan dinding
            return max([0]+[b['Position'][1]+b['Size'][1] for b in BL if b['Name']=='Terrace' and dist(p,b)==0])
        foot=[floor_at(P[i]+out[i]*2.2) for i in range(N)]
        def off(i,y):   # setinggi pemain mesh hampir rata dengan kolisinya; tonjolan besar baru mulai di atas kepala
            e=bulge(i,y);return e*(.16+.84*sst(foot[i]+7,foot[i]+14,y)) if len(B)>1 else e*.3
        def bulge(i,y):   # batu tunggal: kakinya lebih lebar daripada puncaknya, supaya tidak seperti jamur
            a=s[i];t=sst(b0+2,b0+12,y) if len(B)>1 else .75-.45*sst(b0+3,b0+11,y);g=abs(math.sin(a*c1/2+ph[0]));m=abs(math.sin(a*c2/2+ph[1]+.05*math.sin(y*.2+ph[2])));q=abs(math.sin(a*c3/2+ph[3]))
            e=a/s[-1]*LN;lh,lw=ledge[int(e)%LN];hh=H(P[i]);step=(lw if y<hh*lh else 0)*sst(0,.12,e%1)*(1-sst(.88,1,e%1))*sst(2,6,y)
            return amp*(((.25+.75*t)*(1.05*g+.9*m+.45*q)+step)*sst(.5,3.4,near[i])+.22*abs(math.sin(y*.45+a*.7+ph[4]))*t)
        ledge=[(r.uniform(.30,.62),r.uniform(.5,1.5)) for _ in range(max(1,round(s[-1]/11)))];LN=len(ledge)
        T=(0,.10,.22,.36,.52,.68,.84,1);tl=[[0]+[v+r.uniform(-.045,.045) for v in T[1:-1]]+[1]]*N
        rows=[]
        for m in range(len(T)):
            row=[]
            for i in range(N):
                h=H(P[i]);y=-3.6+(h+3.6)*tl[i][m];o=off(i,y);q=P[i]+out[i]*max(o,-.02);row.append(V((q.x,y,q.y)))
            rows.append(row)
        dark=[(9,9)]*N;big=len(B)>3;Tn=len(T)-1   # retakan = lajur tegak utuh, menyempit ke bawah atau ke atas
        for i in range(N):
            d=min(near[i],near[(i+1)%N])
            if d<.75:dark[i]=(0,Tn)
            elif d<1.9:dark[i]=(r.randrange(3,6),Tn) if i%2 else (0,r.randrange(2,5))
        i=r.randrange(5)
        while i<N and cap and (big or b0==0) and len(B)>1:   # celah tipis tambahan di antaranya
            if near[i]>4:dark[i]=(r.randrange(2,4),Tn) if r.random()<.6 else (0,r.randrange(3,6))
            i+=r.randrange(14,24) if big else r.randrange(16,26)
        for m_i,(A,C) in enumerate(zip(rows,rows[1:])):
            for i in range(N):
                j=(i+1)%N;lo,hi=dark[i];g='CliffDark' if lo<=m_i<hi else 'Cliff';L=lambda n_,p:(s[n_]/17,p.y/24);nn=V((out[i].x,0,out[i].y))
                a_,b_,c_,d_=[(A[i],L(i,A[i])),(A[j],L(i+1,A[j])),(C[j],L(i+1,C[j])),(C[i],L(i,C[i]))]
                def tri(g_,*q):k.face(g_,[x[0] for x in q],[x[1] for x in q],nn)
                half=lambda x,y:((x[0]+y[0])/2,((x[1][0]+y[1][0])/2,(x[1][1]+y[1][1])/2))
                if lo<9 and m_i==lo-1:   # ujung retakan meruncing, bukan terpotong kotak
                    e=half(a_,b_);tri('CliffDark',d_,e,c_);tri('Cliff',a_,e,d_);tri('Cliff',e,b_,c_)
                elif lo<9 and m_i==hi:
                    e=half(d_,c_);tri('CliffDark',a_,b_,e);tri('Cliff',a_,e,d_);tri('Cliff',b_,c_,e)
                else:tri(g,a_,b_,c_,d_)
        if not cap:
            c=sum(rows[-1],V())/N;up=[c+(p-c)*.72+V((0,.9+.25*math.sin(q*1.3+ph[5]),0)) for q,p in enumerate(rows[-1])];m_=c+V((0,1.25,0))   # punggung batu membulat
            for i in range(N):
                j=(i+1)%N
                for q in([rows[-1][i],rows[-1][j],up[j],up[i]],[up[i],up[j],m_]):k.face('Cliff',q,[(p.x/17,p.z/17) for p in q],V((0,1,0))+(sum(q,V())/len(q)-c)*.1)
            continue
        # tudung rumput: mengikuti lereng puncak, bibirnya menjuntai tidak rata
        rim=[V((p.x+o.x*.75,p.y+.62,p.z+o.y*.75)) for p,o in zip(rows[-1],out)];low=[V((p.x+o.x*.05,p.y-(1.25+.35*math.sin(s[i]*c1+ph[5])+.25*math.sin(s[i]*c2+ph[6])),p.z+o.y*.05)) for i,(p,o) in enumerate(zip(rim,out))]
        for i in range(N):
            j=(i+1)%N;k.face('Grass',[low[i],low[j],rim[j],rim[i]],[(s[i]/14,low[i].y/14),(s[i+1]/14,low[j].y/14),(s[i+1]/14,rim[j].y/14),(s[i]/14,rim[i].y/14)],V((out[i].x,.2,out[i].y)))
            k.face('Grass',[low[i],low[j],V((P[j].x,low[j].y+.25,P[j].y)),V((P[i].x,low[i].y+.25,P[i].y))],[(s[i]/14,0),(s[i+1]/14,0),(s[i+1]/14,.1),(s[i]/14,.1)],V((0,-1,0)))
        R2=[Vector((p.x,p.z)) for p in rim];x0,x1=min(p.x for p in R2),max(p.x for p in R2);z0,z1=min(p.y for p in R2),max(p.y for p in R2);G=[]
        def inside(p):return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(R2,R2[1:]+R2[:1]))%2
        x=x0+1
        while x<x1:
            z=z0+1
            while z<z1:
                p=Vector((x+r.uniform(-.5,.5),z+r.uniform(-.5,.5)))
                if inside(p) and min((p-q).length for q in R2)>1.9:G.append(p)
                z+=3.4
            x+=3.4
        co=R2+G;Q,_,F,*_=delaunay_2d_cdt(co,[(i,(i+1)%N) for i in range(N)],[],0,1e-4);hy=lambda p:rim[min(range(N),key=lambda i:(R2[i]-p).length)].y
        yy=[rim[i].y if i<N else 0 for i in range(len(Q))]
        for i in range(len(Q)):
            if i>=N:d=min((Q[i]-q).length for q in R2);yy[i]=H(Q[i])+.62+.55*sst(0,5,d)+.18*math.sin(Q[i].x*.9+Q[i].y*.7)
        for t in F:
            if inside(sum((Q[i] for i in t),Vector((0,0)))/3):k.face('Grass',[V((Q[i].x,yy[i],Q[i].y)) for i in t],[(Q[i].x/14,Q[i].y/14) for i in t],V((0,1,0)),True)
        # sulur menjuntai dari bibir: lembar mengikuti lekuk dinding
        kv=ks('Hang');i=r.randrange(6);U=(.262,.488,.508,.98)
        while i<N-3 and vines:
            hh=rim[i].y-max(0,rows[0][i].y);w=2
            if near[i]>1.6 and hh>9:
                ln=min(r.uniform(5,14)*(1 if span else .7),hh*.55);M=5;fl=r.random()<.5
                for a in range(M):
                    for b in range(w):
                        def pt(q,v):
                            n_=(i+q)%N;y=rim[n_].y-.5-ln*v/M;e=max(off(n_,y),off(n_,H(P[n_])))+1.12 if rim[n_].y-y<2.9 else max(off(n_,y),-.02)+.55;e+=.10*(i%2);z=P[n_]+out[n_]*e;return V((z.x,y,z.y))
                        def uv(q,v):t=q/w;t=1-t if fl else t;return (U[0]+(U[1]-U[0])*t,1-(U[2]+(U[3]-U[2])*v/M))
                        kv.face('GorgeLeaf',[pt(b,a),pt(b+1,a),pt(b+1,a+1),pt(b,a+1)],[uv(b,a),uv(b+1,a),uv(b+1,a+1),uv(b,a+1)],V((out[i].x,.15,out[i].y)),True)
            i+=r.choice((2,3,3,4,6,8))
TALL=('Peak','BendRock','Corner','Boulder');SPECIAL.update({n:(lambda k,b:None) for n in TALL});SPECIAL['Stream']=lambda k,b:None
def cliffs():
    left=[b for b in BL if b['Name']=='Peak'];n=0
    def touch(a,b):
        for u,v in((a,b),(b,a)):
            R=rot(u.get('Yaw'));W,_,D=u['Size']
            for i in range(-4,5):
                for j in range(-4,5):
                    q=R@V((i/8*(W+1),0,j/8*(D+1)))
                    if dist(Vector((q.x+u['Position'][0],q.z+u['Position'][2])),v)==0:return True
    while left:
        g=[left.pop(0)];grow=True
        while grow:
            m=[b for b in left if any(touch(b,q) for q in g)];grow=bool(m);g+=m;left=[b for b in left if b not in m]
        n+=1;cliff(ks('CliffWall' if len(g)>3 else 'CliffWing'),g,50+n)
    SCALE['Cliff']=20.
    for b in BL:   # batu pelindung & sudut: bahan yang sama dengan tebingnya
        if b['Name'] in TALL[1:]:crag(ks(area(V(b['Position']))),b,b['Position'][1]+b['Size'][1]+.02,'Cliff',b['Name']!='Boulder')
def river():   # dua aliran dangkal di atas hamparan pasir; hanya tampilan
    k=ks('Stream');r=k.r;sand=[(0,0,GR[0],GR[2],0,0.)]+[(b['Position'][0],b['Position'][2],b['Size'][0],b['Size'][2],b.get('Yaw') or 0,b['Position'][1]+b['Size'][1]) for b in BL if b.get('Tone')=='Sand']
    def floor(x,z):
        y=-9
        for cx,cz,w,d,a,t in sand:
            q=rot(a).transposed()@V((x-cx,0,z-cz))
            if abs(q.x)<w/2+.95 and abs(q.z)<d/2+.95:y=max(y,t)
        return y
    for c,(PT,W) in enumerate((   # sama dengan RIVER di tools/island_verdant_gorge.py
        ([(-24,-97),(-17,-82),(-19,-67),(-9,-55),(-7,-42),(-18,-33),(-26,-23),(-38,-14),(-35,0),(-40,10),(-30,21),(-19,29),(-5,29),(3,39),(15,49),(13,64),(5,75),(9,87),(7,97)],2.3),
        ([(-7,-43),(6,-39),(20,-34),(34.5,-22.5),(44,-9),(43,3),(54,12),(67,8),(79,14),(98,15)],1.75))):
        C=[];n=len(PT)
        for i in range(n-1):
            p=[Vector(PT[max(min(j,n-1),0)]) for j in(i-1,i,i+1,i+2)];m=max(2,round((p[2]-p[1]).length/1.5))
            for q in range(m):t=q/m;C.append(.5*((2*p[1])+(p[2]-p[0])*t+(2*p[0]-5*p[1]+4*p[2]-p[3])*t*t+(3*p[1]-p[0]-3*p[2]+p[3])*t**3))
        C.append(Vector(PT[-1]));rows=[];u=0;ph=[r.uniform(0,6) for _ in range(4)]
        for i,p in enumerate(C):
            d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();n_=Vector((-d.y,d.x));u+=(p-C[i-1]).length if i else 0
            end=sst(0,9,sum(1 for _ in C[i:])*1.5);wide=1+.3*math.sin(u*.075+ph[0]+c);l=W*wide*(1+.24*math.sin(u*.21+ph[0])+.12*math.sin(u*.53+ph[1]))*(.35+.65*end);q=W*wide*(1+.24*math.sin(u*.19+ph[2])+.12*math.sin(u*.47+ph[3]))*(.35+.65*end)
            row=[];cap=c>0 and i==0   # pangkal cabang tenggelam di aliran utama
            for e,h in((-l-.35,-.16),(-l,.17),(0,.20),(q,.17),(q+.35,-.16)):z=p+n_*e;row.append((z,-.16 if cap else h,e))
            rows.append((row,u))
        def lay(row,y):return [V((z.x,y+h+(.14*c if h>0 else 0),z.y)) for z,h,_ in row]   # tiap aliran berbeda tinggi supaya pertemuannya tidak sebidang
        fl=[floor(C[i].x,C[i].y) for i in range(len(C))]
        for i in range(len(C)-1):
            (A,a),(B,b)=rows[i],rows[i+1]
            if max(fl[i],fl[i+1])<-5:continue
            hi=max(fl[i],fl[i+1]) if min(fl[i],fl[i+1])>-5 else max(fl[i],fl[i+1])
            X=lay(A,fl[i] if fl[i]>-5 else -4.6);Y=lay(B,fl[i+1] if fl[i+1]>-5 else -4.6)
            for j in range(4):k.face('Water',[X[j],X[j+1],Y[j+1],Y[j]],[(A[j][2]/9,a/9),(A[j+1][2]/9,a/9),(B[j+1][2]/9,b/9),(B[j][2]/9,b/9)],V((0,1,0)) if abs(X[2].y-Y[2].y)<.6 else V((0,.3,0))+(Vector((C[i].x,0,C[i].y))-Vector((C[i+1].x,0,C[i+1].y))),True)
        kb=ks('Pebble')   # batu kali kecil di tepi aliran
        for i in range(5,len(C)-4,3):
            if fl[i]<-.5 or r.random()<.45 or math.hypot(C[i].x+7,C[i].y+43)<10:continue   # tidak di percabangan
            row=rows[i][0];e=r.choice((0,4));o=(row[e][0]-row[2][0]).normalized();z=row[e][0]
            if any(b['Name']=='Pad' and dist(z,b)<1.4 for b in BL) or any(b.get('Shape')=='Ramp' and dist(z,b)<1.5 for b in BL):continue
            s=r.uniform(.4,1.0);z=z+o*(s*1.2+.15)   # di luar garis air, supaya tidak sebidang dengannya
            if any(b['Name']in('Pad','Terrace') and dist(z,b)<1.4 for b in BL):continue
            stone(kb,(z.x+r.uniform(-.3,.3),.05+s*.18,z.y+r.uniform(-.3,.3)),r.uniform(0,90),(s*1.2,s*.42,s*.85),.16,r.choice(('Rock','RockDark')))
FINISH+=[cliffs,river]
_shots=shots
def shots(pre,v,**kw):   # sudut pandang khusus pulau ini (bawaannya masuk ke batang pohon); mode 8 arah tetap bawaan
    W=[((-95,58,-165),(0,8,0),24),((3,5.5,-66),(5,14,-3),20),((14,4,-34),(40,17,-26),18),((105,62,150),(0,8,0),24),((-16,9,-6),(38,16,-28),20),((-34,8,-14),(8,10,16),20),((66,13,-62),(20,8,0),20),((0,215,-60),(0,0,0),26)]
    _shots(pre,v if pre.endswith('_arah') else W,**kw)
