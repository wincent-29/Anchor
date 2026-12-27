# Bentuk khas Smuggler's Den (tema Ngarai Hijau): bangkai kapal yang terjepit melintang di ngarai = jembatan, Gem Warehouse, tiga gudang, balkon kayu, sungai.
# Tanpa kemewahan (Tipe 2, user 2026-12-24): semua bangunan dari papan kapal bekas, kain = layar putih kotor. Dijalankan oleh island_model.py. Tanpa tekstur baru.
# Tebing = cliff_kit.py dengan bahan GorgeCliff & sulur GorgeLeaf; beberapa fungsi dipinjam langsung dari island_extra Raider Outpost & Verdant Gorge (borrow).
import re
CELL=(62,53)
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Black','Cloth'),('Hull','ShipWood'),('Cliff','GorgeCliff'),('CliffDark','GorgeCliff'),('Water','Water')):MATS[n_]=mat(g_,0);MATS[n_].name=n_
def borrow(name,*funcs,sub=()):   # ambil definisi fungsi dari island_extra pulau lain, tanpa menjalankan isi pulaunya
    s=open(f'{AV[1]}/island_extra_{name}.py',encoding='utf8').read();r=[]
    for f in funcs:r.append(re.search(rf'^(def {f}\(|{f}=).*?(?=^\S|\Z)',s,re.S|re.M)[0])
    s='\n'.join(r)
    for a,b in sub:s,n=re.subn(a,b,s,count=1,flags=re.S);assert n,a
    exec(s,globals())
borrow('VerdantGorge','tmat','sst','dist')
MATS['GorgeLeaf']=tmat('GorgeLeaf','GorgeLeaf',True)
THEMES[ID]=dict(Rock='Rock',tint=dict(Rock=(.98,.93,.90),RockDark=(.74,.69,.66),Grass=(1,1,.86),Sand=(.93,.93,.96),Cliff=(1,1,1),CliffDark=(.84,.78,.73),Water=(.58,.70,.68),Wood=(.76,.72,.68),Hull=(.76,.72,.67),Canvas=(.88,.93,1.),Black=(.20,.20,.23)))
DECOR_LIBS['GorgeForest']=['Gorge%s_Gorge%s'%(n,g) for n in('Canopy','Spire','Vine','TreeFern','Taro','Bush') for g in('Bark','Leaf')]
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
s_=open(f'{AV[1]}/camp_kit.py',encoding='utf8').read();a_="'Hull',w=X,ch=.05,plank=True)";assert a_ in s_;exec(s_.replace(a_,"'Hull',w=X,ch=.05)"))   # sirap tanpa bevel: separuh segitiga
_slope=slope
def slope(k,*q,**kw):_slope(k,*q,**(dict(lift=.25) if q[-1]=='cloth' else {}))   # kain di atas ujung tiang & papan bubungan
borrow('RaiderOutpost','anchor','shipwheel','shrine','tools_on','weaponrack','sawrack')
EXTRA_SCALE.update(Cliff=20.,CliffDark=20.)
MOUND_DEEP=3.6   # lereng samping di sini lebar: undakannya lebih dalam supaya tidak ada lubang di antaranya (natural_slope.py)
RIM=99.;CLIFF_FROM=6.;CLIFF_BUDGET=int(os.environ.get('BUDGET','26000'));CLIFF_VOXEL=.8;CLIFF_SEED=17;LIFT=7;VINES=((16+LIFT,.4),(15.5+LIFT,.4),(13.9+LIFT,.35),(13.3+LIFT,.35),(13+LIFT,.35),(13.1,.25))   # LIFT = kenaikan tebing atas & kapal, sama dengan UP di denahnya
s_=open(f'{AV[1]}/cliff_kit.py',encoding='utf8').read()
for a_,b_ in(("g='RockDark' if f.material_index else 'Rock';s=SCALE['Rock']","g='CliffDark' if f.material_index else 'Cliff';s=SCALE['Cliff']"),("'Foliage'","'GorgeLeaf'"),("U=(.005,.497,.01,.925)","U=(.262,.488,.508,.98)"),
    # celah tegak: kolom batu selebar 9-17 stud yang maju-mundur, alur gelap di antaranya; tonjolan atas lebih kecil & tidak menutupi kapal
    ('r.uniform(8,14.5) if T>30 else r.uniform(6,10)','r.uniform(4.6,8.4)'),('step=hw*r.uniform(1.05,1.35)','step=hw*r.uniform(1.22,1.5)'),
    ('n,.5-(max(fl,-4)-base)*math.tan(math.radians(lean)),lean,r.uniform(.15,.4),dark)','n,r.uniform(.1,1.0)-(max(fl,-4)-base)*math.tan(math.radians(lean)),lean,r.uniform(.15,.4),dark);e_=p+d*min(step*.5,L[i]-u-1);boulder(r,e_.x,e_.y,base,T-r.uniform(1.6,2.6),r.uniform(1.5,2.4),5,n,r.uniform(-.1,.35),0,.2,True,.6)'),
    ('if H>15:','if H>12 and r.random()<.45 and not by_ship(p):'),('y1=T-r.uniform(1.6,7);','y1=T-r.uniform(1.6,3.4);'),('max(y1-h,fl+9)','min(max(y1-h,fl+7),y1-2.2)'),('p.x+d.x*r.uniform(-4,4),p.y+d.y*r.uniform(-4,4)','p.x,p.y'),('r.uniform(8,15),8,n,r.uniform(2,5.5)+H*.055','r.uniform(3.5,7),7,n,r.uniform(1.6,3.2)'),
    ('    hh=(y1-y0)/2;bm=chunk_bm','    out=clear_of(x,z,n,min(out,.7) if y1-y0<10 else out,hw);hh=(y1-y0)/2;bm=chunk_bm')):assert a_ in s_;s_=s_.replace(a_,b_)
exec(s_)
def by_ship(p):q=SR.transposed()@(V((p.x,0,p.y))-SO);return abs(q.x)<30 and abs(q.z)<36
def clear_of(x,z,n,out,hw):   # tonjolan terbesar yang tidak masuk ke dinding bangunan di depannya
    W_=[b for b in BL if b['Name'] in('HallWall','HullWall','Ramp','Platform')];t=Vector((-n.y,n.x))
    while out>-2.5 and any(within(b,x+n.x*q+t.x*hw*e,z+n.y*q+t.y*hw*e,.9) for b in W_ for q in(out,out*.5) for e in(-.9,-.45,0,.45,.9)):out-=.5
    return out
HIDDEN_EXTRA|={'Stream','Keel','Sail','Yard','Bridge','HullRib','HullWall','Mast','Post','ShedRoof','Platform','Crates','LogPile','CampLog','GemShrine','WeaponRack','SawRack','BoatRack','FishRack'}   # sama dengan Core.Hidden; HallWall & HallRoof punya inti terlihat
# ---------- bangkai kapal: sumbu +lz = utara (buritan) -> selatan (haluan), sama dengan ship() di tools/island_smugglers_den.py ----------
SR=Matrix.Rotation(math.radians(16.5),3,'Y');SO=V((-24,LIFT,15.6));SX_,SZ_=SR@V((1,0,0)),SR@V((0,0,1));DK=16.4
def Q(x,y,z):return SO+SX_*x+SZ_*z+UP*y
def lerp(T,x):
    if x<=T[0][0]:return T[0][1]
    for (a,p),(b,q) in zip(T,T[1:]):
        if x<=b:return p+(q-p)*(x-a)/(b-a)
    return T[-1][1]
EDGE={-1:[(-42,-10.3),(-31,-10.6),(-22,-10.25),(0,-10.15),(16,-10.15),(22,-10.0),(27,-8.4),(31,-7.05),(36,-5.4),(40,-4.0),(42.4,-2.9)],1:[(-42,10.3),(-31,10.6),(-22,10.25),(0,10.1),(16,10.1),(22,9.9),(28,9.0),(34,6.75),(38,4.95),(41,3.3),(42.4,-.3)]}
KB=8.0
def shell(s,z,y,out=0):   # titik kulit lambung; di bawah geladak membulat ke lunas
    u=max(min((15-y)/(15-KB),1),0);f=max(1-u**2.2,0)**.5;x=lerp(EDGE[s],z);return Q((x+s*out)*f,y-out*(1-f)*.9,z)
def rail(s,z):
    if z<-22.4:return 29.3+max(-31-z,0)*.38
    if z>21.9:return 25.4+(z-22)*.2+max(z-34,0)*.12
    return 25.7+.0*z
def sheer(z):return .0026*max(-15-z,0)**2+.0036*max(z-15,0)**2
ROWS=[8.0,8.06,8.25,8.65,9.5,11.0,12.8,14.3,16.3,18.1,19.9,21.7,23.5,25.3,27.1,28.9,30.7,32.5,34.3]
def hull():
    k=ks('WreckHull');r=k.r;T=[-41.6,-37,-32,-27,-22.5,-18,-14,-10,-6.5,-3,1,5.5,10,14.5,18,22,25,28,31,34,36.5,39,41,42.4];col={}
    def plank(s,a,b,y0,y1,band,e=0,inner=True,cut=(0,0),thin=0,skew=(0,0),tops=None):   # satu papan lambung: muka luar bertindih, bibir bawah, sisi dalam, ujung patah
        sa,sb=(sheer(a),sheer(b)) if y0>=16.2 else (0,0);sa2,sb2=(sheer(a),sheer(b)) if y1>=16.2 else (0,0);sa2,sb2=(sa2+tops[0]-y1,sb2+tops[1]-y1) if tops else (sa2,sb2);k_=ks('WreckHull' if y0<16 else 'WreckSides');u=a+s*3.3+y0*5;lo,hi=.30+e,.12+e;n=SX_*s
        A=[shell(s,a,y0+sa,lo),shell(s,b,y0+sb,lo),shell(s,b+skew[1],y1+sb2,hi),shell(s,a+skew[0],y1+sa2,hi)];mid=sum(A,V())/4;o=mid-Q(0,max(y0,15.5) if y0>15 else 13.,(a+b)/2);U=[k_.uv('Hull',u,.05,band),k_.uv('Hull',u+b-a,.05,band),k_.uv('Hull',u+b-a,.95,band),k_.uv('Hull',u,.95,band)]
        F=lambda P,o_,w=(0,.1),bd=5:k_.face('Hull',P,[k_.uv('Hull',a,w[0],bd),k_.uv('Hull',b,w[0],bd),k_.uv('Hull',b,w[1],bd),k_.uv('Hull',a,w[1],bd)],o_)
        if y0==KB:A=[A[0],A[1],A[2],A[3]]
        k_.face('Hull',A,U,o)
        th=-.36 if thin else -1.0 if inner else -.2;I=[shell(s,a,y0+sa,th),shell(s,b,y0+sb,th),shell(s,b+skew[1],y1+sb2,th),shell(s,a+skew[0],y1+sa2,th)]
        F([A[0],A[1],I[1],I[0]],(-UP if y0>9 else -n))
        if inner:
            F(I,-n,(.05,.95),6 if y0<16 else band);F([A[3],A[2],I[2],I[3]],UP,(.1,.4))
        for c,i in((cut[0],0),(cut[1],1)):
            if c:P=[A[i],I[i],I[3-i],A[3-i]];k_.face('Hull',P,[k_.uv('Hull',q*.5,.1+.4*(q%2),3) for q in range(4)],SZ_*(1 if i else -1))
    for s in(-1,1):
        for j,(y0,y1) in enumerate(zip(ROWS,ROWS[1:])):
            band=r.choice(SALVAGE);seam=r.randrange(4)
            for i,(a,b) in enumerate(zip(T,T[1:])):
                if (i+seam)%5==0:band=r.choice(SALVAGE)
                if s>0 and j==7 and 21.9<a<33.9:continue             # di bawah jalan keluar haluan
                bd=5 if j in(7,12) else band;e=.28 if j in(7,12) and abs(a)<40 and b<41 else 0
                if y0<14.2 and not(-22.6<a and b<22.1):continue            # di dalam tanah
                if y0<16:
                    if s<0 and 4 <=j<=6 and (1<=a<14 if j==5 else 5<=a<14 if j==4 else 1<=a<10):continue   # lubang karam, ditutup alas gelap di belakangnya
                    if s>0 and j==5 and -14<=a<-6:continue
                    rim=s<0 and 3<=j<=7 and -.1<a<19 or s>0 and 4<=j<=6 and -19<a<-5;plank(s,a,b,y0,y1,bd,e,rim or j==7 or not -22.6<a<22,(1,1));continue
                top=rail(s,(a+b)/2)
                if s<0 and -6.6<a<-3.4:continue                        # celah mengintip
                if s>0 and -22.6<a<21.9:continue                        # sisi timur jebol: lihat stubs
                if s>0 and 21.9<a<33.9:continue                          # jalan keluar
                ta,tb=rail(s,a+.2)+.1,rail(s,b-.2)+.1   # papan teratas mengikuti miringnya pagar
                if y0>max(ta,tb)-.2:continue
                plank(s,a,b,y0,y1,bd,e if y1<min(ta,tb) else 0,True,(1,1),tops=(max(min(y1,ta),y0+.04),max(min(y1,tb),y0+.04)))
        for a,b,ya,yb in(((1,14.5,9.5,14.3),) if s<0 else ((-14,-6.5,11.0,12.8),)):   # alas gelap di balik lubang + gading
            Z_=[z for z in T if a<=z<=b]
            for p,q in zip(Z_,Z_[1:]):
                Y=[y for y in ROWS if ya-.01<=y<=yb+.01]
                for c,d in zip(Y,Y[1:]):P=[shell(s,p,c,-1.3),shell(s,q,c,-1.3),shell(s,q,d,-1.3),shell(s,p,d,-1.3)];ks('WreckHull').face('Hull',P,[k.uv('Hull',p,.1,6),k.uv('Hull',q,.1,6),k.uv('Hull',q,.9,6),k.uv('Hull',p,.9,6)],SX_*s)
            for z in Z_[1:-1]:
                L=[shell(s,z+1.4,y,-.75) for y in(ya-.4,(ya+yb)/2,yb+.4)]
                for c,d in zip(L,L[1:]):k.beam(c,d,1.0,1.1,5,'Hull',w=SZ_)
    for z,o in((-22.25,-1),(21.75,1)):   # sekat penutup di dalam tebing
        P=[shell(-1,z,y) for y in ROWS[1:9]]+[shell(1,z,y) for y in ROWS[8:0:-1]];k.face('Hull',P,[k.uv('Hull',q.x*.5,.1+.8*(q.y-8)/9,6) for q in P],SZ_*o)
    k=ks('WreckSides')
    for z in(-13,-4,5,14):   # gading telanjang di sisi timur + sisa papan yang patah
        h=9.4+(z*7%3)
        L=[Q(9.35,14.0,z),Q(9.45,19,z),Q(9.25,DK+h-3.6,z),Q(8.6,DK+h-.3,z)]
        for i,(a,b) in enumerate(zip(L,L[1:])):k.beam(a,b+(b-a).normalized()*.2,1.9-.24*i,1.95-.24*i,r.choice((5,6)),'Hull',w=SX_,ch=.18)
        for j in range(5):
            if r.random()<.95-.27*j:   # sisa papan patah: tipis, panjang & arah patahnya acak
                l=r.uniform(2.2,4.2)-.5*j;a,b=(z-.45,z+l) if (j+z)%2 else (z-l,z+.45);plank(1,a,b,16.3+1.8*j,18.02+1.8*j,r.choice(SALVAGE),0,True,(1,1),1,(r.uniform(-1.1,1.1)*(a<z-1),r.uniform(-1.1,1.1)*(b>z+1)))
    for j,l in enumerate((3.4,2.2,2.8,1.4,1.7,.9)):plank(1,-22.5,-22.5+l,16.3+1.8*j,18.02+1.8*j,r.choice(SALVAGE),0,True,(0,1),1,(0,r.uniform(-.6,.5)))   # tepi robek di kedua ujung
    for j,l in enumerate((1.9,1.2,.8)):plank(1,22-l,22,16.3+1.8*j,18.02+1.8*j,r.choice(SALVAGE),0,True,(1,1),1,(r.uniform(0,.5),0))
    for z in(-20.2,-15.6,-11,.2,4.8,9.4,14,18.6):k.beam(Q(-9.0,DK-.2,z),Q(-9.0,25.5,z),.7,.7,6,'Hull',w=SZ_,ch=.08)   # rusuk dalam pagar barat
    def cap(s,Z_,lift=0):
        P=[shell(s,z,15.5,-.45) for z in Z_]
        for z,p in zip(Z_,P):p.y=rail(s,z)+sheer(z)+.22+lift
        for i,(a,b) in enumerate(zip(P,P[1:])):k.beam(a-(b-a).normalized()*.1,b+(b-a).normalized()*.1,1.95+.24*(i%2),.55+.24*(i%2),6,'Hull',w=SX_,ch=.12)
    cap(-1,(-22.2,-14,-6.7));cap(-1,(-2.8,6,14,21.8));cap(-1,(22.3,28,34,39,41.6),.35);cap(1,(34.3,38,41.2),.35)
    for s in(-1,1):cap(s,(-40.6,-36,-31,-22.8),.3)
    # lunas, linggi haluan, cucur
    for i,(a,b) in enumerate(((-23,-9),(-9,9),(9,23))):k.beam(Q(0,7.75,a),Q(0,7.75,b),1.5+.24*(i%2),1.1+.24*(i%2),6,'Hull',w=SX_,ch=.15)
    L=[(41.0,13.6),(41.5,20),(42.2,26),(43.2,31),(44.4,34.4)]
    for i,((a,ya),(b,yb)) in enumerate(zip(L,L[1:])):k.beam(Q(-1.6,ya,a),Q(-1.6,yb+.25,b),2.6-.2*i,2.7-.24*i,6,'Hull',w=SX_,ch=.3)
    globals()['spar'](k,[Q(-1.6,26.6,34.5),Q(-1.6,29.2,48),Q(-1.6,31.4,61)],[.95,.82,.5],9);lash(k,Q(-1.6,28.4,44.0),(Q(0,29.2,48)-Q(0,26.6,34.5)).normalized(),1.02,3)
    # geladak jembatan + geladak buritan yang rebah di atas tanah
    k=ks('WreckDeck');n=26
    for i in range(n):
        z=-22.5+45*(i+.5)/n;e=r.uniform(-.5,.35);k.box(Q((e-9.3+9.3)/2-.05,DK+.02-.26-.12*(i%2),z),SX_,SZ_,18.9+e,45/n-.07,.52+.24*(i%2),r.choice((0,1,2,2,5)),'Hull',ch=.07,plank=True)
    for z in(-22.6,22.6):k.box(Q(0,DK-.75,z),SX_,UP,18.4,1.1,.7,6,'Hull',ch=.1)
    # buritan: dinding belakang berpintu lebar, satu jendela besar di atasnya
    k=ks('WreckStern');zs=-40.0
    for s in(-1,1):
        for i in range(3):
            x=s*(5.85+1.85*i);k.box(Q(x,(14.8+33.6+.3*i)/2,zs),UP,SX_,18.8+.3*i,1.78,1.9+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.1)
        k.beam(Q(s*5.05,15.2,zs),Q(s*5.05,33.7,zs),1.1,2.9,6,'Hull',w=SX_,ch=.15);k.beam(Q(s*10.5,15,zs+.1),Q(s*10.6,34.9,zs+.1),1.5,2.8,5,'Hull',w=SX_,ch=.2)
        p=Q(s*9.4,37.4,zs-.4);k.beam(Q(s*9.4,34.4,zs),p-UP*1.2,.4,.4,IRON,'Metal');lantern(k,p,s<0)
    for i in range(4):y=26.55+1.9*(i+.5);k.box(Q(0,y,zs),SX_,UP,9.0,1.82,1.7+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.08)
    k.beam(Q(-5.4,26.3,zs),Q(5.4,26.3,zs),1.2,3.3,6,'Hull',w=UP,ch=.15)
    for q,o in((zs-1.0,-1),(zs+1.0,1)):
        k.box(Q(0,30.4,q),SX_,UP,6.8,4.7,.5,6,'Hull',ch=.08);k.box(Q(0,30.4,q+o*.3),SX_,UP,5.8,3.7,.2,BLUE,'Black',ch=.02)
        for x in(-1.45,1.45):k.box(Q(x,30.4,q+o*.44),UP,SX_,3.8,.3,.3,5,'Hull',ch=.04)
        k.box(Q(0,30.4,q+o*.56),SX_,UP,5.9,.3,.3,5,'Hull',ch=.04)
    P=[Q(x,34.7+1.5*(1-(x/11.2)**2),zs) for x in(-11.2,-6,0,6,11.2)]
    for i,(a,b) in enumerate(zip(P,P[1:])):k.beam(a,b+(b-a).normalized()*.2,1.5+.24*(i%2),3.4+.24*(i%2),6,'Hull',w=UP,ch=.2)
    print('KAPAL',{n:sum(map(len,KS[n].f.values())) for n in KS if n.startswith('Wreck')})
def sail(k,c,X,N,w,h,seed,hole):   # layar bekas: lembar melendut, bawahnya robek, satu sobekan panjang
    r=random.Random(seed);nx,ny=9,6;bot=[r.uniform(.80,1.0) for _ in range(nx+1)];bot[0]=.97;bot[nx]=.86
    P=[[c+X*((2*i/nx-1)*w/2*(1-.07*math.sin(math.pi*j/ny)))-UP*(h*bot[i]*j/ny)+N*(h*.11*math.sin(math.pi*min(j/ny*.9,1))*(1-.35*(2*i/nx-1)**2)+.25*math.sin(i*2.1+j)) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny):
            if (i,j) in hole:continue
            F=[P[i][j],P[i+1][j],P[i+1][j+1],P[i][j+1]];n=(F[1]-F[0]).cross(F[3]-F[0]).normalized();U=[cuv(CREAM,a*w/nx,.06+.88*b/ny) for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            for e in(-1,1):k.face('Canvas',[p+n*e*.07 for p in F],U,n*e,True)
    for i in range(nx):   # pinggir bawah sobek
        if (i,ny-1) in hole:continue
        a,b=P[i][ny],P[i+1][ny];m=a.lerp(b,r.uniform(.25,.75))-UP*r.uniform(.8,2.6);n=(b-a).cross(UP).normalized()
        for e in(-1,1):k.face('Canvas',[p+n*e*.07 for p in(a,b,m)],[cuv(CREAM,i,.9),cuv(CREAM,i+1.5,.9),cuv(CREAM,i+.7,.6)],n*e)
    for i,j,q in((2,1,1),(6,3,2)):   # tambalan
        if (i,j) in hole:continue
        o=(P[i][j]+P[i+1][j+1])/2+N*.0;n=(P[i+1][j]-P[i][j]).cross(P[i][j+1]-P[i][j]).normalized()
        for e in(-1,1):k.box(o+n*e*.14,X,UP,w/nx*.8,h/ny*.7,.12,OCHRE,'Canvas',ch=.02) if False else None
    return P
def spar(k,C,rad,n=8):   # kayu tiang: satu warna papan, seratnya memanjang (kulit pohon terlalu ramai)
    m=len(k.f['Hull']);tube(k,C,rad,n,'Hull',1,cap=False);k.f['Hull'][m:]=[(q,[k.uv('Hull',v,.1+.8*(u/(6.3*rad[0])%1),2) for u,v in uv],s) for q,uv,s in k.f['Hull'][m:]]
    for c,r_,d in((C[0],rad[0],C[0]-C[1]),(C[-1],rad[-1],C[-1]-C[-2])):
        d=d.normalized();a=d.cross(UP);a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);k.face('Hull',[c+(a*math.cos(6.2832*q/n)+b*math.sin(6.2832*q/n))*r_ for q in range(n)],[k.uv('Hull',.3*math.cos(q),.5+.3*math.sin(q),3) for q in range(n)],d)
def rigging():
    k=ks('WreckMast')
    def mast(z,top,rad):
        spar(k,[Q(0,DK-.5+(top-DK)*i/5,z) for i in range(6)],[rad,rad*.98,rad*.93,rad*.86,rad*.76,rad*.6],10);k.box(Q(0,DK+.45,z),SX_,SZ_,rad*2+1.3,rad*2+1.3,.9,6,'Hull',ch=.2)
        for y in(DK+9,DK+19):lash(k,Q(0,y,z),UP,rad*1.04,4)
    mast(-9,81.8,1.45);mast(10,51.8,1.15)
    a,b=Q(-17,DK+56.4,-7.4),Q(17,DK+57.6,-7.4);spar(k,[a,a.lerp(b,.25),a.lerp(b,.5),a.lerp(b,.75),b],[.4,.68,.82,.68,.4]);lash(k,Q(0,DK+57,-8.2),UP,1.3,3)
    N=Matrix.Rotation(math.radians(24.5),3,'Y');X2,Z2=N@V((1,0,0)),N@V((0,0,1));c2=Q(0,DK+29.6,11.3);a2,b2=c2-X2*12-UP*.5,c2+X2*12+UP*.5;spar(k,[a2,c2,b2],[.36,.62,.36])
    ks_=ks('WreckSail');P=sail(ks_,Q(-1.0,DK+56.0,-7.1),SX_,SZ_,28,25,3,{(6,5),(6,4),(6,3),(3,5)});P2=sail(ks_,c2+X2*.6+Z2*.35-UP*.7,X2,Z2,17,13.5,8,{(2,5),(2,4)})
    for L,y in((P,None),(P2,None)):
        for i in range(0,10,1):p=L[i][0];rope(k,p-UP*.1,p+UP*1.0-SZ_*.25,0,.12)
    for s in(-1,1):   # tali-temali
        rope(k,Q(s*16.4,DK+56.6+s*.5,-7.4),Q(0,DK+64.2,-9),.2,.11);rope(k,P[0 if s<0 else 9][6],Q(s*9.6,(25.9 if s<0 else 25),-17 if s<0 else -13),1.2,.12)
        for z in((-15.5,-12,-8) if s<0 else (-13,-4)):rope(k,Q(s*(9.7 if s<0 else 8.8),25.9 if s<0 else 25.2,z),Q(s*.9,DK+44,-9),.5,.13)
        rope(k,Q(s*(9.7 if s<0 else 8.8),25.9 if s<0 else 25.2,14),Q(s*.7,DK+26,10),.4,.12)
    for y in range(6):   # tangga tali di sisi barat
        t=.1+.09*y;p,q=[Q(-9.7,25.9,z).lerp(Q(-.9,DK+44,-9),t)-UP*(.5*4*t*(1-t)) for z in(-15.5,-8)];k.beam(p,q,.2,.2,2,'Wood')
    rope(k,Q(-1.6,31.1,60),Q(0,DK+34,10),1.0,.13);rope(k,Q(0,DK+34,10),Q(0,DK+58,-9),1.6,.13);rope(k,Q(0,DK+62,-9),Q(0,36,-40),1.8,.13)
    c=Q(0,DK+48.5,-9)   # keranjang pengintai
    c=Q(0,DK+60.2,-9);k.lathe(tuple(c),[(1.0,0),(2.6,.0),(2.6,.35),(1.0,.35)],10,2,'Hull',False)
    for i in range(10):
        t=i*.6283;d=SX_*math.cos(t)+SZ_*math.sin(t);e=SX_*-math.sin(t)+SZ_*math.cos(t);k.box(c+d*2.75+UP*1.45,UP,e,2.8,1.6,.3,k.r.choice(SALVAGE),'Hull',ch=.05)
# ruang padat yang tidak bisa dimasuki kamera (untuk see_through): isi teras, isi lambung di bawah geladak
SEALED=[((b['Position'][0],b['Position'][1]+b['Size'][1]/2,b['Position'][2]),(b['Size'][0]-.2,b['Size'][1],b['Size'][2]-.2),b.get('Yaw') or 0) for b in luau_config.load(f'{CONF}/Plans/{NAME}Plan.luau')['Blocks'] if b['Name']=='Terrace']+[((*Q(0,12.6,-.2),),(17,6.6,43.6),16.5),((*Q(0,9.4,-.2),),(13,2.4,43.6),16.5)]
# ---------- bangunan papan bekas ----------
def boards(k,W,ax,L,h,th,ends,y0=0,row=2.05,window=None):   # dinding papan lambung mendatar; W = frame balok
    r=k.r;n=max(round((h-y0)/row),1);t=(h-y0)/n;at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u)
    return n,t,at
def wall(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('House'+area(V(b['Position'])));r=k.r;ax=w>d;L=max(w,d);n=max(round(h/2.05),1);t=h/n;at=lambda u,y,v=0:W(u,y,v) if ax else W(v,y,u);U=X if ax else Z_;th=2.12 if ax else 2.52;e=.55 if ax else -.3
    for i in range(n):
        u=r.uniform(-.25,.25)*L if L>9 else None;S_=((-L/2-e,L/2+e),) if u is None else ((-L/2-e,u-.03),(u+.03,L/2+e))
        for lo,hi in S_:k.box(at((lo+hi)/2,t*(i+.5)),U,UP,hi-lo,t-.05,th+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.1)
SPECIAL['HallWall']=wall
def gables(k,q,w,d,rise=.45):   # segitiga di kedua ujung bubungan
    o,X,Z_,hx,hz,ye,yr=q;r=k.r;n=max(round(d/1.9),4);p=d/n
    for s in(-1,1):
        for i in range(n):
            z=-d/2+p*(i+.5);y1=yr-(yr-ye)*(abs(z)+p/2)/hz+rise;y0=ye-.3
            if y1-y0>.7:k.box(o+X*s*(w/2-1)+Z_*z+UP*(y0+y1)/2,UP,Z_,y1-y0,p-.06,.9+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.06)
def net(k,at,nx=7,ny=5):
    N_=[[at(i/(nx-1),j/(ny-1)) for i in range(nx)] for j in range(ny)]
    for row in N_:tube(k,row,[.09]*nx,4,'Canvas',cap=False,band=CREAM)
    for i in range(nx):tube(k,[row[i] for row in N_],[.09]*ny,4,'Canvas',cap=False,band=CREAM)
def frame_(k,q,P):   # gubuk beratap kain: rangkanya diturunkan supaya ujung tiang tidak menembus kain
    global slope
    keep=slope;keep(k,*q,'cloth');slope=lambda *a,**kw:None;shed(k,(*q[:5],q[5]-.55,q[6]-.55),'cloth',P);slope=keep
def houses():
    H_=roofs('HallRoof')[0];S_=roofs('ShedRoof');W_=[q for q in S_ if not near(q,'Post',12)]
    q=H_;o,X,Z_,hx,hz,ye,yr=q;w,d=2*hx-4,2*hz-3;g=ye-14.2;k=ks('Warehouse');slope(k,*q,'shingle');gables(k,q,w,d);at=lambda x,y,z:o+X*x+Z_*z+UP*(g+y)
    for s in(-1,1):   # tiang pintu, balok talang, palang
        k.beam(at(s*9.2,-.4,-hz+2.5),at(s*9.2,13.7,-hz+2.5),1.8,3.1,6,'Wood',w=X,ch=.2);k.beam(o+X*(-hx+.6)+Z_*s*(hz-.9)+UP*(ye+.35),o+X*(hx-.6)+Z_*s*(hz-.9)+UP*(ye+.35),1.1,1.0,5,'Wood')
        lantern(k,at(s*9.4,8.4,-hz+.1));k.beam(at(s*9.4,10.1,-hz+1.4),at(s*9.4,10.1,-hz-.2),.3,.3,IRON,'Metal');lantern(k,at(s*8,9.2,1))
    k.beam(at(-10,12.6,-hz+2.5),at(10,12.6,-hz+2.5),2.6,3.3,6,'Wood',w=UP,ch=.2)
    anchor(k,at(13.6,12.6,-hz+1.1),X,1.35);shipwheel(k,at(-13.7,7.4,-hz+1.05),X,-Z_,2.1)
    n=16
    for i in range(n):k.box(at(-w/2+2+(w-4)*(i+.5)/n,12.45,0),Z_,X,d-3.9,(w-4)/n-.07,.4,k.r.choice(SALVAGE),'Hull',ch=.05)   # langit-langit di bawah inti atap
    for x in(-9,0,9):k.beam(at(x,11.7,-d/2+1.9),at(x,11.7,d/2-1.9),1.1,1.2,6,'Wood',ch=.12)
    k=ks('WarehouseFloor');n=17
    for i in range(n):k.box(at(-w/2+1.9+(w-3.8)*(i+.5)/n,-.06,-.2),Z_,X,d-3.0,(w-3.8)/n-.07,.5,k.r.choice((0,1,2,5,6)),'Hull',ch=.06,plank=True)
    k=ks('Warehouse');net(k,lambda u,v:at(3.9+4.6*u,11-6*v-(.3*math.sin(u*7) if v else 0),d/2-2.95),5)
    for i in range(6):k.box(at(9.8,.35+1.95*(i+.5),d/2-2.42),X,UP,12.4,1.9,.62+.24*(i%2),k.r.choice(SALVAGE),'Hull',ch=.05)   # lapis papan: menutup sudut tebing yang masuk ke dinding belakang
    for s in(-1,1):a,b=at(-6.4-s*2.4,3.4,d/2-2.45-.2*(s>0)),at(-6.4+s*2.4,10.6,d/2-2.45-.2*(s>0));k.beam(a,b,.38,.38,3,'Wood');e=(b-a).normalized();k.box(a+e*.9,e,X,2.2,.85,.12,3,'Wood')
    for q in W_:
        o,X,Z_,hx,hz,ye,yr=q;c=V((o.x,0,o.z));kind='cloth' if o.x<0 else 'timber' if o.z<0 else 'fish';w,d=2*hx-4,2*hz-3;h=dict(cloth=12,timber=11.5,fish=11)[kind];g=ye-h-.2;k=ks('House'+area(c));r=k.r;at=lambda x,y,z:o+X*x+Z_*z+UP*(g+y);door=dict(cloth=13,timber=13,fish=16)[kind]/2
        slope(k,*q,'cloth' if kind=='cloth' else 'shingle');gables(k,q,w,d,-.05 if kind=='cloth' else .45)
        for s in(-1,1):k.beam(o+X*(-hx+.8)+Z_*s*(hz-1.9)+UP*(ye+.55),o+X*(hx-.8)+Z_*s*(hz-1.9)+UP*(ye+.55),1.2,1.2,5,'Wood');k.beam(at(s*(door+.1),-.4,-d/2+1),at(s*(door+.1),h+.45,-d/2+1),1.6,2.9,6,'Wood',w=X,ch=.15)
        k.beam(o-X*(hx-.7)+UP*(yr-.45),o+X*(hx-.7)+UP*(yr-.45),.8,.9,6,'Wood');k.beam(at(-w/2+1,h+.2,0),at(w/2-1,h+.2,0),.9,1.0,6,'Wood')
        m=round((w-4)/2.3)
        for i in range(m):k.box(at(-w/2+1.9+(w-3.8)*(i+.5)/m,-.06,-.2),Z_,X,d-3.0,(w-3.8)/m-.07,.5,r.choice((0,1,2,5,6)),'Hull',ch=.06,plank=True)   # lantai papan
        k.box(at(0,6.6,d/2-2.9),X,Z_,w-5,1.7,.35,5,'Wood',ch=.05)   # rak di dinding belakang
        for x in(-w*.3,0,w*.3):k.beam(at(x,5.3,d/2-2.1),at(x,6.4,d/2-3.4),.4,.4,6,'Wood')
        if kind=='cloth':
            for i in range(8):x=-w/2+4.4+(w-8.8)*(i//2+.5)/4;p=at(x,7.35+.95*(i%2)*.0,d/2-2.55-.95*(i%2));tube(k,[p-X*1.45,p+X*1.45],[.5,.5],8,'Canvas',band=(CREAM,OCHRE,CREAM,BLUE)[i%4])
        elif kind=='timber':
            for i in range(9):p=at(0,6.95+.36*(i//3),d/2-2.4-.5*(i%3));k.beam(p-X*(w*.28+r.uniform(-1,1)),p+X*(w*.28+r.uniform(-1,1)),.24,.4,r.choice(SALVAGE),'Hull')
        else:net(k,lambda u,v:at(-7+14*u,5.0-3.8*v-.5*math.sin(u*9)*v,d/2-2.4),9,4)
        lantern(k,at(door-.6,8.8,-d/2-1.2));k.beam(at(door-.6,10.5,-d/2+.5),at(door-.6,10.5,-d/2-1.5),.3,.3,IRON,'Metal')
    for q in S_:
        P=near(q,'Post',12)
        if not P:continue
        guard=q[0].x<-140;k=ks('GuardCamp' if guard else 'Hut'+area(V((q[0].x,0,q[0].z))));cloth=guard or P[0]['Position'][1]>5;frame_(k,q,P) if cloth else shed(k,q,'shingle',P)
        if guard:
            o,X,Z_,*_=q;g=P[0]['Position'][1]+.5
            for x in(-4.6,4.6):c=o+X*x+Z_*2.6+UP*(g+.2);k.box(c,Z_,X,5.4,2.8,.4,CREAM,'Canvas',ch=.1);k.box(c+Z_*2.0+UP*.3,X,Z_,2.2,1.1,.4,OCHRE,'Canvas',ch=.12)
            campfire(round(o.x-Z_.x*12.5),round(o.z-Z_.z*12.5))
# ---------- balkon, rak, & titian kayu ----------
def balcony(k,b):
    W,X,Z_,w,h,d=frame(b);k=ks('Balcony'+area(V(b['Position'])));r=k.r;n=round(w/2.1)
    for i in range(n):k.box(W(-w/2+w*(i+.5)/n,h-.2,0),Z_,X,d+r.uniform(0,.5),w/n-.07,.52,r.choice((0,1,2,2,5)),'Hull',ch=.07,plank=True)
    for ax in(1,0):
        L,D=(w,d) if ax else (d,w)
        for s in(-1,1):
            at=lambda u,y,v=0:W(u,y,s*(D/2-.45+v)) if ax else W(s*(D/2-.45+v),y,u);U=X if ax else Z_;m=max(round((h-2.6)/2.1),1);t=(h-2.4)/m
            for j in range(m):
                c=r.uniform(-.2,.2)*L
                for lo,hi in((-L/2+.3,c-.03),(c+.03,L/2-.3)):k.box(at((lo+hi)/2,1.6+t*(j+.5)),U,UP,hi-lo,t-.06,.62+.24*(j%2),r.choice(SALVAGE),'Hull',ch=.05)
            q=max(round(L/8),1)
            for i in range(q+1):   # tiang sudut milik sisi panjang saja
                u=-L/2+.8+(L-1.6)*i/q;end=i in(0,q)
                if ax or not end:k.beam(at(u,1.2,.25),at(u,h-.74,.25),1.9 if end else 1.15,1.5 if ax else 1.8,6,'Wood',w=U,ch=.14)
            k.beam(at(-L/2+.1,h-.95-.15*(1-ax),.1),at(L/2-.1,h-.95-.15*(1-ax),.1),.85,1.1 if ax else 1.4,5,'Wood',w=UP,ch=.1)
def light_chunk():   # undakan bukit tanpa bevel bibir: sepertiga segitiga lebih ringan, siluetnya sama
    s=open(f'{AV[1]}/natural_slope.py',encoding='utf8').read();s=re.search(r'^def chunk\(.*?(?=^def )',s,re.S|re.M)[0]
    for a,b in(('for x,z in ins(.2)];rim=','for x,z in C];rim='),('rim=[at(x,z,lvl(x,z)-.18) for x,z in C]','rim=top'),('band(top,rim,cap,1);body=rim','body=rim')):assert a in s;s=s.replace(a,b)
    exec(s,globals())
def gangway(k,b):   # titian papan (Tone HullDark); selain itu undakan alami
    if 'LIGHT' not in globals():globals()['LIGHT']=1;light_chunk()
    if b.get('Tone')!='HullDark':return incline(k,b)
    W,X,Z_,w,h,l=frame(b);k=ks('Balcony'+area(V(b['Position'])));r=k.r;n=round(math.hypot(l,h)/1.8);dr=(Z_*l+UP*h).normalized();nr=X.cross(dr);nr=nr if nr.y>0 else -nr
    for i in range(n):f=(i+.5)/n;k.box(W(0,h*f,-l/2+l*f)-nr*.2+nr*.05*(i%2),X,dr,w+r.uniform(-.2,.5),math.hypot(l,h)/n-.09,.45,r.choice(SALVAGE),'Hull',ch=.06,plank=True)
    m=max(round(l/1.8),2)
    for s in(-1,1):
        for i in range(m):
            z=-l/2+(l-.3)*(i+.5)/m;y=h*(i+.0)/m-.35
            if y>.5:k.box(W(s*(w/2-.12),(y-.4)/2,z),UP,Z_,y+.4,l/m-.07,.5+.24*(i%2),r.choice(SALVAGE),'Hull',ch=.05)
        k.beam(W(s*(w/2-.05),-.7,-l/2+.2),W(s*(w/2-.05),h-.7,l/2-.1),.9,1.4,6,'Wood',w=UP,ch=.08)
# ---------- sungai & air terjun ----------
STREAMS=(([(97,-23),(86,-21.6),(74,-21.8),(65,-15),(58,-11),(34,-13),(16,-5),(-2,8),(-24,15),(-46,25),(-66,38),(-88,43),(-112,42),(-134,50),(-156,56),(-178,55),(-202,60)],3.0),)
borrow('VerdantGorge','river',sub=((r'enumerate\(\(.*?1\.75\)\)\):','enumerate(STREAMS):'),))
def waterfall():   # tirai air mengikuti batu di belakangnya, jatuh ke kolam mata air
    k=ks('Stream');b=next(b for b in BL if b['Name']=='Stream' and b['Size'][1]>5);c=V(b['Position']);a=math.radians(b['Yaw']);n=Vector((-abs(math.sin(a)),-math.cos(a)*math.copysign(1,math.sin(a))));t=Vector((-n.y,n.x));M=8;grid=[]
    for i in range(M+1):
        y=(14.6+LIFT)*(1-i/M)-.1;row=[]
        for j in range(7):
            u=j/6-.5;w=5.2+1.8*i/M+.3*math.sin(i*1.7);p=Vector((c.x,c.z))+t*(u*w);e=[face_at(p.x,p.y,n,y+q) for q in(0,.7,-.7)];e=max([q for q in e if q is not None] or [0]);row.append((p,e+.4+.35*math.cos(u*3)))
        grid.append((y,row))
    P=[];hi=[0]*7
    for y,row in grid:
        hi=[max(e,h-.4) for (_,e),h in zip(row,hi)];P.append([V((p.x+n.x*h,y,p.y+n.y*h)) for (p,_),h in zip(row,hi)])
    top=[p+V((-n.x*4,.45,-n.y*4)) for p in P[0]];P=[top]+P
    for i,(A,B) in enumerate(zip(P,P[1:])):
        for j in range(6):k.face('Water',[A[j],A[j+1],B[j+1],B[j]],[(j/6*1.3,i*.09),((j+1)/6*1.3,i*.09),((j+1)/6*1.3,i*.09+.09),(j/6*1.3,i*.09+.09)],V((n.x,.5,n.y)),True)
    for i in range(7):
        q=i/6*math.pi;p=Vector((c.x,c.z))+n*(3.6+3.2*math.sin(q))+t*(5.4*math.cos(q));s=k.r.uniform(.7,1.3);stone(ks('Pebble'),(p.x,.05+s*.2+.13*(i%3),p.y),k.r.uniform(0,90),(s*1.2,s*.5,s),.18,k.r.choice(('Rock','RockDark')))
    print('AIR TERJUN',c,n)
def tall(k,b):crag(ks('Peak') if b['Name']=='Peak' else k,b,tops(b)+.02,'Cliff',b['Name']=='Peak')
def peak(k,b):
    if b['Position'][1]>CLIFF_FROM-5:PEAKS.append(b)
    else:tall(k,b)
none=lambda k,b:None
for n_ in('Keel','Sail','Yard','Bridge','HullRib','HullWall','Mast','Post','ShedRoof','HallRoof','Stream','TreeTrunk'):SPECIAL[n_]=none
SPECIAL.update(Peak=peak,Boulder=tall,Platform=balcony,Ramp=gangway,GemShrine=shrine,Crates=crates,WeaponRack=weaponrack,SawRack=sawrack,BoatRack=boatrack,FishRack=fishrack,CampLog=camplog,LogPile=lambda k,b:logpile(ks('Piles'+area(V(b['Position']))),b))
def cull():   # muka yang tidak mungkin terlihat (terkubur di undakan, tebing, atau di dalam lambung) dibuang
    F=[];vs=[];ps=[];skip=('Water','GorgeLeaf')
    for n,k in KS.items():
        for g,L in k.f.items():
            for f in L:ps.append(range(len(vs),len(vs)+len(f[0])));vs+=f[0];F.append((g in skip or n.startswith(('Peak','Lawn','Smoke')) or max(p.y for p in f[0])<-1.5,k,g,f))
    T=BVHTree.FromPolygons(vs,ps);D=[]
    for i in range(18):y=1-(i+.5)/18;a=i*2.39996;q=math.sqrt(1-y*y);D.append((q*math.cos(a),y,q*math.sin(a)))
    keep={};gone=0
    for ok,k,g,f in F:
        if not ok:
            P=f[0];n=V((0,0,0))
            for i in range(1,len(P)-1):n+=(P[i]-P[0]).cross(P[i+1]-P[0])
            if n.length<1e-9:gone+=1;continue
            if n.length>50:keep.setdefault((id(k),g),[]).append(f);continue   # muka besar: titik ujinya terlalu jarang untuk dipercaya
            n.normalize();c=sum(P,V())/len(P);t=n.orthogonal().normalized();b=n.cross(t);S=[c]+[c.lerp(p,.9) for p in P]+[c.lerp((p+q)/2,.92) for p,q in zip(P,P[1:]+P[:1])]
            for p in S:
                p=p+n*.03
                for x,y,z in D:
                    if T.ray_cast(p,n*y+t*x+b*z,2.)[0] is None:ok=True;break
                if ok:break
        if ok:keep.setdefault((id(k),g),[]).append(f)
        else:gone+=1
    for k in KS.values():
        for g in k.f:k.f[g]=keep.get((id(k),g),[])
    print('TERSEMBUNYI',gone,'muka dibuang dari',len(F))
def tidy():   # jadikan objek sekarang, ringankan batu tunggal, lalu geser papan yang bertumpuk (znudge.py)
    for k in KS.values():
        for g in k.f:k.f[g]=[f for f in k.f[g] if max(p.y for p in f[0])>-13.6]
        k.done();k.f={g:[] for g in k.f}
    L=[o for o in bpy.context.scene.objects if o.type=='MESH'];o=next(o for o in L if o.name=='Peak_Cliff');m=o.modifiers.new('d','DECIMATE');m.ratio=.8;m.use_collapse_triangulate=True
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me
    if MODE in('shot','around'):return
    exec(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),globals());exec(open(f'{AV[1]}/znudge.py',encoding='utf8').read(),globals())
    wood=[o for o in L if o.name.rsplit('_',1)[-1] in('Wood','Hull','Metal','Canvas','Bark','Black')];settle(wood,fixed=[o for o in L if o not in wood and not o.name.endswith(('Water','GorgeLeaf'))])
FINISH+=[cliffs,lawns,vines,river,waterfall,hull,rigging,houses,lambda:print('ANCHOR lampu',[tuple(round(q,1) for q in p) for p in LAMPS]),cull,tidy]
_q=lambda x,y,z:tuple(Q(x,y,z))
VIEWS=[((-105,70,-190),(0,8,0),24),((31,5.5,-4),(-24,17,17),18),((-72,6,40),(-24,17,14),18),(_q(0,22,-33),_q(0,20,10),17),(_q(3,24,17),_q(0,20,-40),17),((42,8,4),(88,7,5),17),((74,9,3),(98,5,6),15),((60,30,-30),(20,6,34),18),
    ((-140,14,-150),(-120,8,-104),20),((150,15,-140),(126,8,-90),20),((122,14,166),(108,7,118),20),((-176,10,84),(-154,6,116),20),((-100,7,36),(-30,16,16),18),((66,7,-2),(-24,16,12),18),((84,8,-21),(100,7,-23),14),((0,260,60),(0,0,0),24),(_q(14,20,24),_q(-4,19,36),16)]
if os.environ.get('EYE'):VIEWS=[(tuple(e[:3]),tuple(e[3:6]),e[6]) for e in([float(q) for q in e.split(',')] for e in os.environ['EYE'].split(';'))]   # sudut bebas: "x,y,z,tx,ty,tz,lensa;..."
borrow('RaiderOutpost','_shots','shots',sub=(('int\\(i,16\\)','int(i,17)'),))
