# Bentuk khas Havenbrook (tema Tropis Cerah): desa nelayan berplester krem & beratap genting, dua lapis tembok, balai desa bermenara lonceng, kincir angin.
# Dijalankan oleh island_model.py. Kit: town_kit.py. Tanpa tekstur baru.
# Pulau dasar = yang sama di kedua wujud (dinding & isi rumah, tembok, balai tanpa atap). Atap, bekas ledakan, tambalan: havenbrook_dress.py (Ruin / Rebuilt).
# Kontrak mesh yang digerakkan script: GateOuterA-C, GateInnerA-C (disembunyikan saat jebol), WindmillSails (berputar), VillageBell.
CELL=(112,96);HOLLOW=NOPATH=True
def tex_(n,g):MATS[n]=mat(g,0);MATS[n].name=n
for n_,g_ in(('Metal','ShipTrim'),('Canvas','Cloth'),('Hull','ShipWood'),('Soil','Sand'),('Signal','Cloth'),('Stone','FortStone'),('StoneDark','FortStone'),('Paving','FortPaving'),('Plaster','Plaster'),('PlasterGold','Plaster'),('PlasterRose','Plaster'),('Roof','RoofTile'),('RoofOld','RoofTile'),('Slate','FortStone'),('Soot','Plaster'),('Char','Plaster')):tex_(n_,g_)
def tmat(n,tex):
    m=mat(tex,0);m.name=n;t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
    t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha']);return m
MATS['Foliage']=tmat('Foliage','FortFoliage')
PL_=('Plaster','PlasterGold','PlasterRose')
EXTRA_SCALE.update(Soil=12.,Stone=16.,StoneDark=16.,Paving=16.,Roof=11.,RoofOld=11.,Slate=11.4,Soot=11.,Char=11.,Hull=30.,**{n:11. for n in PL_})
TINT=dict(Rock=(1,.973,.918),RockDark=(.84,.816,.77),Grass=(1,1,1),Sand=(1,1,1),Wood=(.86,.82,.76),Hull=(.94,.91,.86),Canvas=(.97,.97,.97),Soil=(.84,.74,.60),Signal=(1.,.80,.30),Stone=(1,.985,.95),StoneDark=(.84,.82,.78),Paving=(1,.98,.93),Plaster=(1,1,1),PlasterGold=(1,.92,.72),PlasterRose=(1,.86,.79),Roof=(1,1,1),RoofOld=(.80,.90,.92),Slate=(.40,.66,.92),Soot=(.60,.54,.48),Char=(.24,.215,.20),Foliage=(1,1,1))
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))
RIM=99.;CLIFF_FROM=99.;CLIFF_BUDGET=int(os.environ.get('BUDGET','11000'));CLIFF_VOXEL=.8;CLIFF_SEED=12;VINES=()
exec(open(f'{AV[1]}/town_kit.py',encoding='utf8').read().replace("+1.2*math.sin(j*2.1),b['Size'][2]+1.5","-.5+.5*math.sin(j*2.1),b['Size'][2]+.3").replace('],.55,3.2),y-.75','],.1,3.2),y-.75'))   # jalan tanah tidak lebih lebar dari balok pijakannya
MINE=('Post','ShedRoof','HouseWall','TownHall','Watchtower','GateFrame','GateOuter','GateInner','WallOuter','WallInner','WallTower','Dock','Boat','Crates','LogPile','Flag')
HIDDEN_EXTRA|=set(MINE)
for n_ in MINE:SPECIAL[n_]=lambda k,b:None
CLEAR=('HouseWall','WallOuter','WallInner','WallTower','Ramp','Crates','LogPile','Post')
borrow('PinewatchFort','corbels')
SIDES=lambda X,Z_:((-Z_,X),(X,Z_),(Z_,X),(-X,Z_))
RUINPLAN=luau_config.load(f'{CONF}/Plans/HavenbrookRuinPlan.luau')['Blocks'];NEWPLAN=luau_config.load(f'{CONF}/Plans/HavenbrookRebuiltPlan.luau')['Blocks']
SEEDS={'9.9 -32.0':3,'45.6 2.4':8,'-45.7 6.6':3}   # angka acak undakan bukit balai, dipilih supaya batunya tidak menonjol melewati kolisi (natural_slope.py)
def _shore(k,b):SLOPE_SEED.update({f'Havenbrook {q}':n for q,n in SEEDS.items()})   # pantai digambar beach(); balok pertama Plan, jadi angka di atas terpasang sebelum undakan dibuat
SPECIAL['Shore']=_shore
FIELDS=[]
def _pad(k,b):(FIELDS if b['Tone']=='Path' and b['Size'][0]==20 and b['Size'][2]==8 else PADS).append(b)
SPECIAL['Pad']=_pad
# ---------- atap (dipakai pulau dasar & kedua wujud) ----------
COL=11/6                                         # lebar satu lajur genting di tekstur
JAG=0   # havenbrook_dress.py memakai .11: tepi genting berselang supaya sisi dua baris tidak sebidang
def rplane(k,g,o,A,dn,la,ra,lb,rb,keep=None,edge=(1,1),lift=0,under=True,rows=None):
    """Satu bidang atap berlapis genting. o = titik di bubungan, A = arah bubungan, dn = vektor bubungan -> talang, la/ra & lb/rb = batas kiri/kanan di atas & bawah;
    keep(x, t) = masih ada; edge = sisi kiri/kanan terbuka (pelana) atau bertemu bidang lain (perisai)."""
    n=rows or max(2,round(dn.length/1.9));N=A.cross(dn).normalized();N=N if N.y>0 else -N;at=lambda x,t,h:o+A*x+dn*t+N*(h+lift);sh=k.r.randrange(6)/6
    L=lambda t:la+(lb-la)*t;R=lambda t:ra+(rb-ra)*t;H=[]
    for i in range(n):   # potongan tiap baris
        a,b=i/n,(i+1)/n;lo,hi=min(L(a),L(b)),max(R(a),R(b))
        if keep is None:H.append([(lo,hi)]);continue
        q=[];x=lo;c0=math.floor(lo/COL)
        for c in range(c0,math.ceil(hi/COL)):
            x0,x1=max(lo,c*COL),min(hi,(c+1)*COL)
            if x1-x0<.02 or not keep((x0+x1)/2,(a+b)/2):continue
            if q and abs(q[-1][1]-x0)<1e-6:q[-1]=(q[-1][0],x1)
            else:q.append((x0,x1))
        H.append(q)
    for i,row in enumerate(H):
        a,b=i/n,(i+1)/n;e=0 if i==n-1 else .03/max(dn.length/10,.4)
        for x0,x1 in row:
            if JAG and i%2:x0,x1=x0+JAG*(x0>min(L(a),L(b))+.01 or edge[0]),x1-JAG*(x1<max(R(a),R(b))-.01 or edge[1])
            P=[(max(x0,L(a)),a,.42),(min(x1,R(a)),a,.42),(min(x1,R(b)),b+e,.74),(max(x0,L(b)),b+e,.74)]
            if P[1][0]-P[0][0]<.01:P=[((P[0][0]+P[1][0])/2,a,.42)]+P[2:]
            if P[-2][0]-P[-1][0]<.01:continue
            if g in('Hull','Wood'):uv=lambda x,t:((t*dn.length)/16+.3*(i%3),(x+i*.7)/17.6)
            elif g=='Slate':uv=lambda x,t:((x+i*1.3)/11.4+sh,1-((i%6)+.06+.88*min(max((t-a)*n,0),1))/6)
            else:uv=lambda x,t:(x/11+sh,(.48 if t>a+1e-6 else .02)+.5*(i%2))
            Q=[at(*p) for p in P];k.face(g,Q,[uv(p[0],p[1]) for p in P],N);B=[at(p[0],b if JAG and p[1]>b else p[1],.08) for p in P]
            quad(k,g,[Q[-1],Q[-2],B[-2],B[-1]],dn,11)
            if len(P)==4:
                if edge[0] or x0>min(L(a),L(b))+.01:quad(k,g,[Q[0],Q[3],B[3],B[0]],-A,11)
                if edge[1] or x1<max(R(a),R(b))-.01:quad(k,g,[Q[1],Q[2],B[2],B[1]],A,11)
                m=(x0+x1)/2
                if i or len(P)==4:   # ujung atas tiap baris selalu tertutup: baris yang digeser perapi tidak membuka celah
                   quad(k,g,[Q[0],Q[1],B[1],B[0]],-dn,11)
            if under:k.face('Wood',B,[k.uv('Wood',p[0]*.6,.1+.8*(p[1]-a)*n,6) for p in P],-N)
    if (keep is None or all(len(q)==1 and q[0][1]-q[0][0]>max(R(i/n),R((i+1)/n))-min(L(i/n),L((i+1)/n))-.1 for i,q in enumerate(H))) and not any(edge):   # alas menghadap atas di bawah genting: celah di rusuk limas tidak tembus
        P=[(la,0),(ra,0),(rb,1),(lb,1)] if ra-la>.02 else [(la,0),(rb,1),(lb,1)];k.face('Wood',[at(x,t,.2) for x,t in P],[k.uv('Wood',x*.6,.1+.8*t,6) for x,t in P],N)
    return H,n
def gableroof(k,g,p,keep=None,lift=0,boards=True,rk='x'):
    """p = dict(o, X, Z, x0, x1, z0, z1 (jarak talang dari bubungan ke -Z / +Z), y0, y1, yr, h0, h1 (perisai di ujung -X / +X; 0 = pelana), r (geser bubungan)). keep(s, x, t); rk = keep untuk bubungan (bawaan sama)."""
    rk=keep if rk=='x' else rk;o,X,Z_=p['o'],p['X'],p['Z'];x0,x1,h0,h1,yr=p['x0'],p['x1'],p.get('h0',0),p.get('h1',0),p['yr'];c=o+UP*yr;ks_=lambda s:(None if keep is None else lambda x,t:keep(s,x,t))
    for s,z,ye in((-1,p['z0'],p['y0']),(1,p['z1'],p['y1'])):
        dn=Z_*s*z+UP*(ye-yr);H,n=rplane(k,g,c,X,dn,x0+h0,x1-h1,x0,x1,ks_(s),(not h0,not h1),lift);N=X.cross(dn).normalized();N=N if N.y>0 else -N
        if boards:
            for e,x,h in((0,x0,h0),(1,x1,h1)):   # papan tepi pelana, hanya sepanjang genting yang masih ada
                if h:continue
                run=None
                for i in range(n+1):
                    ok=i<n and any(abs((u,v)[e]-x)<.02 for u,v in H[i])
                    if ok and run is None:run=i
                    if not ok and run is not None:q=lambda t:c+X*(x+(-1,1)[e]*.05)+dn*t+N*(.38+lift);k.beam(q(run/n),q(i/n+(.02 if i==n else 0)),.42,1.0,5,'Wood',w=X);run=None
    for s,x,h in((-1,x0,h0),(1,x1,h1)):
        if h:rplane(k,g,c+X*(x-s*h),Z_,X*s*h+UP*(p['y0']-yr),0,0,-p['z0'],p['z1'],ks_(2*s),(0,0),lift)
        if h:
            for z in(-p['z0'],p['z1']):
                a,b=c+X*(x-s*h)+UP*(.62+lift),c+X*x+Z_*z+UP*(p['y0']-yr+.62+lift)
                if rk is None or rk(2*s,z*.5,.5) and rk(1 if z>0 else -1,x-s*h*.5,.5):k.beam(a,b,1.05,.5,None if g=='x' else 5,'Wood',w=UP,ch=.12)
    L=x1-h1-x0-h0;m=max(1,round(L/3))
    if L>.5:
        for i in range(m):
            x=x0+h0+L*(i+.5)/m
            if rk is None or rk(1,x,.06) or rk(-1,x,.06):ridge(k,c+X*x+UP*(.74+.05*(i%2)+lift),X,Z_,L/m/2,g)
def pyramid(k,g,c,X,Z_,hw,hd,rise,keep=None,rows=None,fin=True):
    for j,(N,A) in enumerate(SIDES(X,Z_)):
        a,b=(hw,hd) if A is X or j%2==0 else (hd,hw);rplane(k,g,c+UP*rise,A,N*b-UP*rise,0,0,-a,a,None if keep is None else lambda x,t,j=j:keep(j,x,t),(0,0),rows=rows)
    for a in(-1,1):
        for e in(-1,1):
            if keep is None or keep(0 if e<0 else 2,a*hw*.5,.5) and keep(1 if a>0 else 3,e*hd*.5,.5):k.beam(c+UP*(rise+.5),c+X*a*hw+Z_*e*hd+UP*.55,.9,.5,5,'Wood',w=UP,ch=.1)
    if fin:k.lathe(tuple(c+UP*(rise+.5)),[(0,-.6),(.75,-.3),(.75,.3),(.3,.7),(.42,1.2),(0,1.8)],8,BRASS)
# ---------- rumah: denah & bentuknya ----------
def spec():
    """Bentuk tiap rumah; dipakai pulau dasar (dinding) dan havenbrook_dress.py (atap) supaya keduanya pas."""
    T_=[('cross','','Roof'),('tallL','Gold','RoofOld'),('gable','','Roof'),('hip','Rose','RoofOld'),('tallR','','Roof'),('cross','Gold','Roof'),('hip','','RoofOld'),('barn','','Hull'),('gable','Rose','Roof'),
        ('tallL','','RoofOld'),('cross','Rose','Roof'),('salt','Gold','RoofOld'),('gable','','Roof'),('tallR','Rose','Roof'),('hip','Gold','RoofOld'),('cross','','Roof'),('salt','','RoofOld'),('tallL','Gold','Roof'),
        ('gable','Rose','RoofOld'),('hip','','Roof'),('tallL','Gold','Roof'),('cross','','RoofOld'),('salt','Rose','Roof'),('tallR','','RoofOld'),('farm','','Hull'),('farm','Gold','Hull')];S=[]
    for i,(b,(kind,tone,g)) in enumerate(zip(named('HouseWall'),T_)):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);f=1 if (V((-o.x,0,-o.z))).dot(Z_)>0 else -1;Zf=Z_*f;Xf=X   # +z = muka depan (jalan lingkar / balai)
        w0=w/2;d0=d/2;ov=2.0;small=w<20.5 and d<13;P=[];y0=b['Position'][1];loc=lambda x,y,z,o=o,X=X,Zf=Zf:o+X*x+UP*y+Zf*z
        q=dict(o=V((o.x,y0,o.z)),X=X,Z=Zf,x0=-w0-1.6,x1=w0+1.6,z0=d0+ov,z1=d0+ov,y0=h,y1=h,yr=h+(5.4 if small else 6.6))
        walls=[(-w0,w0,-d0,d0,0,None)]   # (x0, x1, z0, z1, nomor atap, sisi yang dilewati)
        if kind in('gable','barn','farm'):
            if kind=='barn':q.update(yr=h+8.4,y0=h-.6,y1=h-.6)
            P=[q]
        elif kind=='hip':q.update(h0=6.2 if small else 7.4,h1=6.2 if small else 7.4,yr=h+(5.6 if small else 6.6));P=[q]
        elif kind=='salt':q.update(y1=h+3.4,yr=h+7.4,z1=d0*.55+ov,z0=d0*1.45+ov,y0=h-.6);q['o']=q['o']+Zf*d0*.45;P=[q]
        elif kind=='cross':
            c=w*.21;P=[q,dict(o=q['o']+X*(-w*.16 if i%2 else w*.14),X=Zf,Z=X,x0=.5,x1=d0+1.3,z0=c+1.3,z1=c+1.3,y0=h+2.4,y1=h+2.4,yr=h+2.4+c+.6)]
        elif kind[:4]=='tall':
            s=-1 if kind[4]=='L' else 1;xs=s*(w0-w*.40);t=h+(5.6 if small else 7.0);cx=(xs+s*w0)/2;hw=abs(s*w0-xs)/2
            P=[dict(q,x0=min(xs,-s*(w0+1.6)),x1=max(xs,-s*(w0+1.6)),yr=h+(4.6 if small else 5.4))]
            if i%2:P.append(dict(o=q['o']+X*cx,X=Zf,Z=X,x0=-d0-1.5,x1=d0+1.5,z0=hw+1.5,z1=hw+1.5,y0=t,y1=t,yr=t+hw*.9))
            else:P.append(dict(o=q['o']+X*cx,X=X,Z=Zf,x0=-hw-1.6,x1=hw+1.6,z0=d0+1.6,z1=d0+1.6,y0=t,y1=t,yr=t+5.2,h0=hw+1.6-.01,h1=hw+1.6-.01))
            walls=[(min(xs,-s*w0),max(xs,-s*w0),-d0,d0,0,s),(min(xs,s*w0),max(xs,s*w0),-d0,d0,1,None)]
        S.append(dict(i=i,b=b,kind=kind,wall='Hull' if kind in('barn',) else 'Plaster'+tone,roof=g,roofs=P,walls=walls,loc=loc,X=X,Z=Zf,w=w,h=h,d=d,f=f,small=small))
    return S
def rh(p,q):   # tinggi bidang atap p di titik q (dunia)
    v=q-p['o'];x,z=v.dot(p['X']),v.dot(p['Z']);y=p['yr']-((p['yr']-p['y1'])*z/p['z1'] if z>0 else (p['yr']-p['y0'])*-z/p['z0'])
    for h,u in((p.get('h0',0),x-p['x0']),(p.get('h1',0),p['x1']-x)):
        if h:y=min(y,p['y0']+(p['yr']-p['y0'])*u/h)
    return y
SCARS=[]
def scars():   # bekas ledakan di denah wujud Ruin: (titik di muka dinding, normal, arah samping, lebar, tinggi, milik)
    if SCARS:return SCARS
    host=[b for b in BL if b['Name'] in('HouseWall','TownHall','WallOuter','WallInner')]
    for i,b in enumerate(RUINPLAN):
        if b['Name']!='Scar' or b['Size'][2]!=.5:continue
        c=V(b['Position'])+UP*b['Size'][1]/2;R=rot(b.get('Yaw'));best=None
        for q in host:
            W,X,Z_,w,h,d=frame(q);v=c-V(q['Position'])
            for s in(-1,1):
                e=abs(v.dot(Z_)*s-d/2);u=abs(v.dot(X))
                if u<w/2 and e<.7 and -1<v.y<h+2 and (best is None or e<best[0]):best=(e,q,Z_*s,X)
        if best:SCARS.append((c,best[2],best[3],b['Size'][0],b['Size'][1],best[1]))
    return SCARS
# ---------- bagian bangunan ----------
def win(k,c,N,A,w=2.8,h=3.4,shut=None,box=False):   # jendela ringan: kusen, ambang, daun jendela papan bercat
    k.box(c+N*.04,A,UP,w,h,.22,IRON,'Metal',ch=.02)
    for s in(-1,1):k.box(c+A*s*(w/2+.18)+N*.24,UP,A,h+.7,.46,.5,5,'Wood',ch=.05)
    k.box(c+UP*(h/2+.2)+N*.3,A,UP,w+1.1,.5,.6,5,'Wood',ch=.05);k.box(c-UP*(h/2+.22)+N*.42,A,UP,w+1.4,.46,.95,6,'Wood',ch=.05);k.box(c+N*.2,UP,A,h,.22,.3,6,'Wood',ch=.03)
    if shut is not None:
        for s in(-1,1):g,b_=('Hull',k.r.choice((1,2,7))) if shut=='wood' else ('Canvas',shut);k.box(c+A*s*(w/2+.48+w*.26)+N*.2,UP,A,h+.1,w*.5,.3,b_,g,ch=.05)
    if box:   # kotak tanaman di ambang
        k.box(c-UP*(h/2+.55)+N*.95,A,UP,w+.8,.85,.9,2,'Hull',ch=.05)
        for i in range(3):leafcard(k,c-UP*(h/2+.25)+N*1.0+A*(i-1)*w*.36,A,N,w*.62,1.25)
FERN=(.615,.765,.50,.985);VINE_=(.005,.497,.01,.925)
def leafcard(k,p,A,N,w,h,U=FERN,tip=.35):   # lembar daun tegak sedikit condong keluar
    P=[p-A*w/2,p+A*w/2,p+A*w/2+UP*h+N*tip,p-A*w/2+UP*h+N*tip];k.face('Foliage',P,[(U[0],1-U[3]),(U[1],1-U[3]),(U[1],1-U[2]),(U[0],1-U[2])],N,True)
def ivy(k,p,N,A,w,l):   # tirai sulur menempel dinding (kit memakai GorgeLeaf; di sini FortFoliage)
    k=ks('Vine'+area(p));M=3;r=k.r;G=[[p+A*w*(j/2-.5)*(1-.12*i)+N*(.72-.12*(i==0)+.16*math.sin(i*2+j))-UP*l*i/M for j in range(3)] for i in range(M+1)];fl=r.random()<.5;U=VINE_;v0=r.uniform(0,.35);sp=min(.55,l/w*.5)
    for i in range(M):
        for j in range(2):uv=lambda a,b:(U[0]+(U[1]-U[0])*((1-b/2) if fl else b/2),1-(v0+sp*a/M));k.face('Foliage',[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)],N,True)
def awning(k,c,N,A,w,out,band):   # kanopi kain di atas pintu / lapak; c = titik di dinding
    n=4;M=lambda t:c+N*out*t-UP*(1.5*t+.35*math.sin(math.pi*t))
    for i in range(n):
        x0,x1=-w/2+w*i/n,-w/2+w*(i+1)/n;g=band if i%2 else CREAM
        for t0,t1 in((0,.5),(.5,1)):flat(k,[M(t0)+A*x0,M(t0)+A*x1,M(t1)+A*x1,M(t1)+A*x0],g,(N*.4+UP).normalized())
        flat(k,[M(1)+A*x0,M(1)+A*x1,M(1)+A*x1-UP*.8,M(1)+A*x0-UP*.8],g,N)
    for s in(-1,1):k.beam(c+A*s*(w/2-.1)-UP*2.2,M(1)+A*s*(w/2-.1)-UP*.25,.32,.32,5,'Wood')
    k.beam(M(1)-A*w/2-UP*.12,M(1)+A*w/2-UP*.12,.3,.3,5,'Wood')
def panel(k,g,c,N,A,top,lo,th,ends=(1,1)):   # dinding setebal th: muka luar, muka dalam, bibir atas. top = [(u, y)] kiri -> kanan
    O=[c+A*top[0][0]+UP*lo]+[c+A*u+UP*y for u,y in top]+[c+A*top[-1][0]+UP*lo];quad(k,g,O,N)
    def yat(u):
        for (a,ya),(b,yb) in zip(top,top[1:]):
            if a-1e-6<=u<=b+1e-6:return ya+(yb-ya)*(u-a)/max(b-a,1e-6)
    a,b=top[0][0]+(th if ends[0] else 0),top[-1][0]-(th if ends[1] else 0);T=[(a,yat(a))]+[q for q in top if a+.05<q[0]<b-.05]+[(b,yat(b))];i=lambda u,y:c-N*th+A*u+UP*y
    quad(k,g,[i(a,lo+1.2)]+[i(*q) for q in T]+[i(b,lo+1.2)],-N)
    for (u0,y0),(u1,y1) in zip(top,top[1:]):   # bibir atas mengikuti lereng atap
        f=lambda u:min(max(u,a),b);p,q=f(u0),f(u1);quad(k,g,[c+A*u0+UP*y0,c+A*u1+UP*y1,i(q,yat(q)),i(p,yat(p))],UP)
def shell(k,s,th=.95):   # dinding rumah berongga sampai bawah atap, alas batu, lantai papan
    W=s['loc'];X,Z_=s['X'],s['Z'];w,h,d=s['w'],s['h'],s['d'];lo=2.4;g=s['wall'];hi={}
    pl=(5.4 if s['kind']=='gable' and s['i']%4==0 else 2.5)
    skin4(k,W,X,Z_,w+.6,d+.6,-.5,pl,'Stone',.22)
    for e in(-1,1):brick(k,W(0,pl+.05,e*(d/2+.12)),X,Z_,(w/2+.22,.24,.36),'Rock');brick(k,W(e*(w/2+.12),pl-.1,0),X,Z_,(.36,.24,d/2-.2),'Rock')
    quad(k,'Hull',[W(a*(w/2-.6),lo+1.0,c*(d/2-.6)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],UP,30)
    for (x0,x1,z0,z1,ri,skip) in s['walls']:
        p=s['roofs'][ri];y=lambda q:rh(p,q)-p['o'].y*0-.42;tall=ri==1
        for N,A,cx,cz,L,side in((-Z_,X,(x0+x1)/2,z0,x1-x0,0),(X,Z_,x1,(z0+z1)/2,z1-z0,1),(Z_,X,(x0+x1)/2,z1,x1-x0,0),(-X,Z_,x0,(z0+z1)/2,z1-z0,-1)):
            if skip is not None and side==skip:continue
            c=W(cx,0,cz);n=16;T=[(-L/2+L*j/n,y(c+A*(-L/2+L*j/n))) for j in range(n+1)]
            if abs(A.dot(p['Z']))>.7 and not (p.get('h0') or p.get('h1')):r_=(p['o']-c).dot(A);T=[t for t in T if t[0]<r_-.05]+[(r_,p['yr']-.42)]+[t for t in T if t[0]>r_+.05]
            T=[t for j,t in enumerate(T) if j in(0,len(T)-1) or abs((T[j+1][1]-t[1])*(t[0]-T[j-1][0])-(t[1]-T[j-1][1])*(T[j+1][0]-t[0]))>.02]
            ends=(1,1) if skip is None else ((1,skip<0),(1,1),(1,skip<0),(1,1))[0] if side==0 and skip>0 else (skip>0,1) if side==0 else (1,1)
            if side==0 and skip is not None:ends=(skip>0,skip<0) if A.dot(X)>0 else (skip<0,skip>0);ends=(0 if skip<0 else 1,0 if skip>0 else 1)
            low=2.2 if not tall or side!=(-1 if x0>-w/2+.1 else 1 if x1<w/2-.1 else 9) else 2.2
            panel(k,g,c,N,A,T,low,th,ends);hi[(ri,round(N.dot(X)),round(N.dot(Z_)))]=(c,N,A,L,T)
            if g=='Hull':   # papan tegak gudang
                m=round(L/2.3)
                for j in range(m):
                    u=(j-(m-1)/2)*L/m;yy=min(y(c+A*(u-L/m*.4)),y(c+A*(u+L/m*.4)));k.box(c+A*u+N*(.10+.05*(j%2))+UP*((pl+yy)/2),UP,A,yy-pl,L/m-.08,.3,k.r.choice(PLANK),'Hull',ch=.05)
    return hi
def cross_front(k,s):   # pedimen muka: dinding pelana kecil yang naik dari dinding depan
    p=s['roofs'][1];Z_,X=s['Z'],s['X'];W=s['loc'];cx=(p['o']-W(0,p['o'].y,0)*1).dot(X) if False else (V((p['o'].x,0,p['o'].z))-V((W(0,0,0).x,0,W(0,0,0).z))).dot(X);c=W(cx,0,s['d']/2+.16);hw=p['z0']-1.3;yb=s['h']-.4
    y=lambda u:p['yr']-(p['yr']-p['y0'])*abs(u)/p['z0']-.42;T=[(-hw,y(hw)),(0,p['yr']-.42),(hw,y(hw))];panel(k,s['wall'],c,Z_,X,T,yb,.95)
    for e in(-1,1):   # pipi dinding ke belakang, masuk ke bawah atap utama
        P=[c+X*e*hw+UP*yb,c+X*e*hw+UP*y(hw),c+X*e*hw-Z_*5.5+UP*y(hw),c+X*e*hw-Z_*5.5+UP*yb];quad(k,s['wall'],P,X*e);quad(k,s['wall'],[q-X*e*.6 for q in P],-X*e);quad(k,s['wall'],[P[1],P[2],P[2]-X*e*.6,P[1]-X*e*.6],UP);quad(k,s['wall'],[P[2],P[3],P[3]-X*e*.6,P[2]-X*e*.6],-Z_)
    win(k,c+UP*(yb+2.3+.4),Z_,X,2.6,2.8,(BLUE,RED,OCHRE)[s['i']%3] if s['i']%2 else 'wood');return c,hw
def furnish(k,s):   # isi kamar yang tampak dari lubang atap
    W=s['loc'];X,Z_=s['X'],s['Z'];w,d=s['w'],s['d'];y=3.42;r=random.Random(s['i']+5);e=r.choice((-1,1))
    k.box(W(e*(w/2-3.4),y+.8,-d/2+2.9),X,Z_,4.6,2.7,1.0,2,'Hull',ch=.06);k.box(W(e*(w/2-3.4),y+1.45,-d/2+2.9),X,Z_,4.2,2.4,.36,r.choice((BLUE,CREAM,OCHRE)),'Canvas',ch=.08);k.box(W(e*(w/2-1.8),y+1.7,-d/2+2.9),X,Z_,.9,1.9,.4,CREAM,'Canvas',ch=.1)
    k.box(W(-e*2,y+2.2,.5),X,Z_,4.2,2.5,.34,1,'Hull',ch=.05);[k.beam(W(-e*2+a*1.7,y,.5+c*.9),W(-e*2+a*1.7,y+2.05,.5+c*.9),.36,.36,5,'Wood') for a in(-1,1) for c in(-1,1)]
    k.box(W(-e*2+3.0,y+.7,.9),X,Z_,1.3,1.3,1.4,6,'Wood',ch=.05);k.box(W(-e*(w/2-2.0),y+2.4,-d/2+1.9),UP,X,4.8,2.2,1.4,6,'Hull',ch=.05)
def houses():
    SC=scars()
    for s in spec():
        i,b,kind=s['i'],s['b'],s['kind'];W=s['loc'];X,Z_=s['X'],s['Z'];w,h,d=s['w'],s['h'],s['d'];k=ks('House'+area(V(b['Position'])));r=random.Random(i*7+3);shell_=shell(k,s);furnish(k,s);g=s['wall'];paint=(BLUE,'wood',OCHRE,'wood',RED,BLUE,'wood')[i%7]
        mine=[q for q in SC if q[5] is b];frame_=kind in('salt','cross') or i in(4,);pl=5.4 if kind=='gable' and i%4==0 else 2.5
        if kind=='cross':cross_front(k,s)
        for a in(-1,1):   # tiang sudut kayu
            for c in(-1,1):
                y=min(rh(s['roofs'][0 if len(s['walls'])==1 else (1 if (s['walls'][1][0]<-w/2+.1)==(a<0) else 0)],W(a*w/2,0,c*d/2))-.8,99);k.beam(W(a*(w/2+.12),1.9,c*(d/2+.12)),W(a*(w/2+.12),y,c*(d/2+.12)),1.0,1.0,5,'Wood',ch=.1)
        for (ri,nx,nz),(c,N,A,L,T) in shell_.items():
            front=nz==1;ymax=min(T[0][1],T[-1][1]);D=.0;gab=max(t[1] for t in T)-ymax>2.5;ln=.28 if g=='Hull' else 0
            hidden=len(s['walls'])==2 and ri==1 and abs(nx) and (W(0,0,0)-c).dot(N)>0   # sisi menara yang menempel ke bagian rendah
            if not hidden:k.beam(c-A*(L/2-.1)+N*(.18+ln)+UP*(h-.55),c+A*(L/2-.1)+N*(.18+ln)+UP*(h-.55),.62,.5,5,'Wood')
            hit=[(q[0]-c).dot(A) for q in mine if q[1].dot(N)>.9 and abs((q[0]-c).dot(A))<L/2+1]
            free_=lambda u,m=2.9:all(abs(u-v)>m+q_ for v,q_ in((v,w*.12) for v in hit))
            m=max(1,round(L/7.6));yw=pl+(h-pl)*.52 if pl<4 else 7.4;hh=min(3.4,(h-pl)*.42);U=[(j-(m-1)/2)*L/m for j in range(m)];dr=None
            if front and (len(s['walls'])==1 or ri==0):   # pintu di lajur yang bebas dari bekas ledakan
                dr=min(U+[0],key=lambda u:(not free_(u,2.4),abs(u)));big=kind=='barn'
                if big:   # pintu gudang dua daun
                    for e in(-1,1):
                        q=c+A*(dr+e*2.55)+N*.5+UP*4.6;k.box(q,UP,A,8.2,4.9,.4,2,'Hull',ch=.08);[k.box(q+UP*v+N*.3,A,UP,4.5,.6,.3,5,'Wood',ch=.05) for v in(-3.2,0,3.2)];k.beam(q+N*.3+A*-2-UP*2.9,q+N*.3+A*2-UP*.3,.5,.26,5,'Wood')
                    k.box(c+A*dr+N*.75+UP*9.2,A,UP,11.4,.9,.9,5,'Wood',ch=.1)
                else:
                    door(k,c+A*dr+N*.06+UP*(.45-max(0,b['Position'][1]-.5)),N,A,3.9,6.7,pl>4)
                    if i%3==0:p=c+A*(dr+3.5)+N*1.35+UP*7.4;k.beam(p-N*1.4+UP*1.6,p+N*.3+UP*1.6,.4,.4,IRON,'Metal');lantern(k,p)
                    if i%4==1:awning(k,c+A*dr+N*.2+UP*9.0,N,A,6.4,3.2,(BLUE,RED,OCHRE)[i%3])
                    elif i%4==2:   # atap kecil bergenting di atas pintu
                        gableroof(k,s['roof'],dict(o=c+A*dr,X=N,Z=A,x0=.1,x1=2.9,z0=3.1,z1=3.1,y0=8.0,y1=8.0,yr=9.7));[k.beam(c+A*(dr+e*2.6)+N*.1+UP*6.4,c+A*(dr+e*2.6)+N*2.6+UP*8.1,.45,.45,5,'Wood') for e in(-1,1)]
            if not hidden:
                for u in U:
                    if (dr is not None and abs(u-dr)<4.6) or not free_(u) or kind=='barn' and not front:continue
                    if abs(u)>L/2-1.9:continue
                    win(k,c+A*u+N*ln+UP*yw,N,A,2.6,hh,paint if L/m>6.6 else None,front and i%2==0)
            if ri==1:   # lantai atas menara rumah
                for u in(U if m>1 else [0]):
                    if not hidden or 1:win(k,c+A*u+UP*(h+3.1 if ymax>h+4 else h+2),N,A,2.4,3.0,paint if not hidden else None,front)
                if front and kind[4]=='L':   # balkon kayu di atas pintu
                    q=c+UP*(h+.2)+N*1.5;k.box(q,A,N,L-1.4,3.0,.4,1,'Hull',ch=.06)
                    for e in(-1,1):k.beam(q+A*e*(L/2-1.2)-N*1.4-UP*2.6,q+A*e*(L/2-1.2)+N*1.0-UP*.2,.5,.5,5,'Wood');k.beam(q+A*e*(L/2-.95)+N*1.2,q+A*e*(L/2-.95)+N*1.2+UP*2.5,.4,.4,5,'Wood');k.beam(q+A*e*(L/2-.95)+N*1.2+UP*2.3,q+A*e*(L/2-.95)-N*1.3+UP*2.3,.34,.34,5,'Wood')
                    k.beam(q-A*(L/2-.9)+N*1.2+UP*2.4,q+A*(L/2-.9)+N*1.2+UP*2.4,.4,.4,5,'Wood');[k.beam(q+A*e+N*1.2+UP*.1,q+A*e+N*1.2+UP*2.3,.24,.24,5,'Wood') for e in(-2,-.7,.7,2)]
            elif gab and not hidden:   # jendela loteng & rangka pelana
                t=max(T,key=lambda q:q[1]);win(k,c+A*t[0]+N*ln+UP*(ymax+(t[1]-ymax)*.32+.4),N,A,1.7,1.9)
                if frame_:
                    for e in(-1,1):k.beam(c+A*(t[0]+e*L*.27)+N*.12+UP*(h-.2),c+A*(t[0]+e*1.6)+N*.12+UP*(t[1]-1.6),.6,.36,6,'Wood',w=A)
            if frame_ and not hidden:   # rangka tegak
                for u in[(U[j]+U[j+1])/2 for j in range(m-1)]:
                    if free_(u,.6) and (dr is None or abs(u-dr)>3.2):k.beam(c+A*u+N*.1+UP*(pl+.2),c+A*u+N*.1+UP*(h-.8),.6,.44,6,'Wood',w=A)
            if r.random()<.22 and not hit and not hidden and kind!='barn':ivy(k,c+A*r.choice((-1,1))*L*.28+UP*(h-.3),N,A,r.uniform(3.6,5),r.uniform(4,6.5))
        if kind in('gable','salt','farm') or i%5==0:   # cerobong batu di dinding samping, naik melewati atap
            e=1 if i%2 else -1;p=s['roofs'][0];x=e*(w/2+.2) if len(s['walls'])==1 else -(1 if s['walls'][1][0]>0 else -1)*(w/2+.2);z=-d*.18;top=p['yr']+2.0;L_=lambda a,y,c_:W(x+a,y,z+c_)
            skin4(k,L_,X,Z_,1.9,3.4,5.8,top,'Stone');quad(k,'Stone',[L_(a*.95,5.8,c_*1.7) for a,c_ in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);brick(k,L_(0,6.0,0),X,Z_,(1.3,.4,2.0),'Rock',True);brick(k,L_(0,top+.2,0),X,Z_,(1.35,.36,2.1),'Rock',True);brick(k,L_(0,top+.85,0),X,Z_,(.62,.42,1.2),'StoneDark')
# ---------- balai desa ----------
def hallspec():
    b,t,p=named('TownHall');W,X,Z_,w,h,d=frame(b);o=V(b['Position']);y0=o.y
    roof=dict(o=V((o.x,y0,o.z)),X=X,Z=Z_,x0=-w/2-1.8,x1=w/2+1.8,z0=d/2+2,z1=d/2+2,y0=h,y1=h,yr=h+11,h0=9.5,h1=9.5);return b,t,p,roof
def hall():
    b,t,p,R=hallspec();k=ks('Hall');W,X,Z_,w,h,d=frame(b);lo=1.0;mine=[q for q in scars() if q[5] is b]
    skin4(k,W,X,Z_,w+.8,d+.8,-.4,4.2,'Stone',.4);[brick(k,W(0,4.25,e*(d/2+.2)),X,Z_,(w/2+.4,.28,.42),'Rock') for e in(-1,1)];[brick(k,W(e*(w/2+.2),4.1,0),X,Z_,(.42,.28,d/2-.1),'Rock') for e in(-1,1)]
    quad(k,'Hull',[W(a*(w/2-.6),5.0,c*(d/2-.6)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],UP,30)
    for x in(-12,12):   # bangku & meja musyawarah yang tampak lewat atap bolong
        k.box(W(x,7.6,2),X,Z_,8,3.2,.5,1,'Hull',ch=.08);[k.beam(W(x+a*3.2,5,2+c),W(x+a*3.2,7.4,2+c),.6,.6,5,'Wood') for a in(-1,1) for c in(-1,1)];[k.box(W(x,6.4,2+e*3.2),X,Z_,8,1.4,.4,2,'Hull',ch=.05) for e in(-1,1)];[k.box(W(x+a*3,5.6,2+e*3.2),X,Z_,.5,1.2,1.2,5,'Wood',ch=.05) for e in(-1,1) for a in(-1,1)]
    for j,(N,A) in enumerate(SIDES(X,Z_)):
        L,D=(w,d) if A is X else (d,w);c=W(0,0,0)+N*(D/2);T=[(-L/2,h+.95),(L/2,h+.95)];panel(k,'Plaster',c,N,A,T,3.6,1.2);n=round(L/6.6);hit=[(q[0]-c).dot(A) for q in mine if q[1].dot(N)>.9]
        brick(k,c+N*.18+UP*11.3,A,N,(L/2-.9,.34,.34),'Rock',True);brick(k,c+N*.24+UP*(h+.1),A,N,(L/2-.9,.5,.5),'Rock',True)
        for i in range(n):
            u=(i-(n-1)/2)*L/n
            if j==0 and abs(u)<8.6:continue   # menara
            for y,hh in((7.9,3.6),(15.0,3.6)):
                if y<9 and j==2 and abs(u)<4:continue
                if any(abs(u-v)<w*.12+2.4 for v in hit) and y>9:continue
                win(k,c+A*u+UP*y,N,A,2.8,hh,BLUE,y<9 and i%2==0)
        if j==2:door(k,c+N*.2+UP*.5,N,A,6,8.4,True);[(lambda q:(k.beam(q-N*1.5+UP*1.6,q+N*.3+UP*1.6,.42,.42,IRON,'Metal'),lantern(k,q)))(c+A*e*5.6+N*1.6+UP*8) for e in(-1,1)]
    for a in(-1,1):
        for c in(-1,1):
            for i in range(5):l,m=(1.7,1.05) if i%2 else (1.05,1.7);y=4.6+(h-5)/5*(i+.5);brick(k,W(a*(w/2+.2-l),y,c*(d/2+.2-m)),X,Z_,(l,(h-5)/10-.06,m),'Stone')
    # menara lonceng
    k=ks('BellTower');W,X,Z_,w,h,d=frame(t);o=W(0,0,0);skin4(k,W,X,Z_,w,d,9.8,h,'Plaster');skin4(k,W,X,Z_,w+.5,d+.5,-.4,10,'Stone',.35);ring_course(k,W,X,Z_,w+.2,d+.2,10.1,.8,.42)
    quoins(k,W,X,Z_,w,d,10.6,h-3.4,3.1,'Stone')
    for y in(24.4,38):ring_course(k,W,X,Z_,w,d,y,.8,.45)
    for j,(N,A) in enumerate(SIDES(X,Z_)):
        q=o+N*(w/2)
        for y,hh in((17.3,6),(31,6),(44.2,6.4)):
            if j==2 and y<30:continue
            win(k,q+UP*y,N,A,3.0,hh,BLUE if y>40 else None);brick(k,q+N*.2+UP*(y+hh/2+.85),A,N,(2.3,.34,.55),'Rock',True)
        corbels(k,o,N,A,w/2,h-1.15,5,2.1,2.0)
    N,A=-Z_,X;c=o+N*(w/2+.35);door(k,c+UP*.4,N,A,5.4,8.6,True);[(lambda q:(k.beam(q-N*1.6+UP*1.6,q+N*.3+UP*1.6,.42,.42,IRON,'Metal'),lantern(k,q)))(c+A*e*5.2+N*1.4+UP*7.6) for e in(-1,1)]
    W,X,Z_,w,h,d=frame(p);skin4(k,W,X,Z_,w,d,0,h,'Stone',0,'Paving');quad(k,'StoneDark',[W(a*w/2,0,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],-UP);ring_course(k,W,X,Z_,w,d,h-.3,.9,.4)
    H=h+8.7;hw=7.1   # balok lonceng terbuka: empat pilar plester, lengkungan, gelang atas
    for a in(-1,1):
        for c in(-1,1):skin4(k,lambda x,y,z:W(a*(hw-1.35)+x,y,c*(hw-1.35)+z),X,Z_,2.7,2.7,h-.1,H,'Plaster',0,'Plaster');brick(k,W(a*(hw-1.35),h+.35,c*(hw-1.35)),X,Z_,(1.62,.42,1.62),'Rock')
    for N,A in SIDES(X,Z_):
        o=W(0,0,0)+N*(hw-1.15);m=8;R_=4.45;yc=h+4.1
        for i in range(m):   # lengkung: potongan dinding di atas lengkungan
            a0,a1=[math.pi*(i+e)/m for e in(0,1)];p0,p1=[A*R_*math.cos(q)+UP*(yc+R_*math.sin(q)) for q in(a0,a1)];t0,t1=[A*R_*math.cos(q)+UP*(H) for q in(a0,a1)]
            for e in(-1,1):quad(k,'Plaster',[o+N*e*.8+q for q in(p0,p1,t1,t0)],N*e)
            quad(k,'Stone',[o+N*.8+p0,o+N*.8+p1,o-N*.8+p1,o-N*.8+p0],-(p0+p1-UP*2*yc))
        quad(k,'Plaster',[o+N*.8*e+A*R_*f+UP*H for f,e in((-1,-1),(-1,1),(1,1),(1,-1))],UP)
        for f in(-1,1):   # pagar rendah di antara pilar
            pass
        k.beam(o-A*4.4+UP*(h+2.5),o+A*4.4+UP*(h+2.5),.55,.7,5,'Wood');[k.beam(o+A*u+UP*h,o+A*u+UP*(h+2.4),.4,.4,5,'Wood') for u in(-3,-1,1,3)]
    ring_course(k,W,X,Z_,hw*2,hw*2,H-.35,.8,.55);k.beam(W(-hw+.6,H-1.1,0),W(hw-.6,H-1.1,0),1.1,1.2,5,'Wood',ch=.12)
    for e in(-1,1):k.beam(W(-hw+.4,H-.1,e*3.4),W(hw-.4,H-.1,e*3.4),.8,.8,6,'Wood')
    c=W(0,h+2.3,0);k=ks('VillageBell');k.lathe(tuple(c),[(0,3.6),(1.1,2.2),(1.75,.7),(2.15,0),(2.55,0),(2.1,.9),(1.72,2.6),(1.35,4.0),(.7,4.6),(0,4.7)],14,BRASS);k.lathe(tuple(c),[(0,-.7),(.5,-.45),(.5,.1),(.14,.4),(.14,3.4)],6,IRON);k.beam(c+UP*4.6,c+UP*5.35,.5,.5,IRON,'Metal')
def hallroof():   # letak atap menara lonceng: (pusat talang, X, Z, setengah lebar, tinggi)
    b,t,p,R=hallspec();W,X,Z_,w,h,d=frame(p);return R,(W(0,h+8.9,0),X,Z_,9.2,9.2,10.5)
# ---------- tembok desa ----------
def rag(k,g,c,N,A,rx,ry,n=9,off=.12,r=None,jag=.28):   # bidang tak beraturan menempel dinding (plester mengelupas, jelaga)
    r=r or k.r;P=[c+N*off+A*rx*math.cos(6.2832*i/n)*r.uniform(1-jag,1+jag*.6)+UP*ry*math.sin(6.2832*i/n)*r.uniform(1-jag,1+jag*.6) for i in range(n)];quad(k,g,P,N)
    for p,q in zip(P,P[1:]+P[:1]):quad(k,g,[p,q,q-N*(off+.05),p-N*(off+.05)],(p+q)/2-c)
def coping(k,g,W,X,Z_,L,D,y,rise=1.7,ov=.95):   # tutup tembok bergenting
    gableroof(k,g,dict(o=W(0,0,0),X=X,Z=Z_,x0=-L/2,x1=L/2,z0=D/2+ov,z1=D/2+ov,y0=y-.35,y1=y-.35,yr=y+rise),boards=False)
def villagewalls():
    SC=scars();r=random.Random(31)
    for i,b in enumerate(named('WallOuter')+named('WallInner')):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);s=1 if Z_.dot(V((o.x,0,o.z)))>0 else -1;k=ks('Wall'+area(o));out=b['Name']=='WallOuter';hit=[(q[0],q[1]) for q in SC if q[5] is b]
        clear=lambda u,y,e,R_:all(N_.dot(Z_*e)<.5 or abs((c-o).dot(X)-u)>R_ or abs(c.y-o.y-y)>R_ for c,N_ in hit)
        if out:   # batu ladang yang atasnya diplester krem, tutupnya batu tak sama
            skin4(k,W,X,Z_,w,d,6.4,h,'Plaster',0,'Paving');skin4(k,W,X,Z_,w-.3,d+.4,3.2,6.6,'Stone',0,'Rock');skin4(k,W,X,Z_,w-.7,d+.8,-.6,3.6,'StoneDark',.3)
            for e in(-1,1):
                for j in range(round(w/2.7)):u=(j+.5)/round(w/2.7)*(w-.6)-(w-.6)/2;t=r.uniform(.25,.95);clear(u,6.6,e,3.4) and brick(k,W(u,6.35+t/2,e*(d/2+.02)),X,Z_,(w/round(w/2.7)/2-.06,t/2+.35,.22),'Stone');n=round(w/3.4)
            for j in range(n):t=(.42,.56,.48,.62)[(j+i)%4];brick(k,W((j-(n-1)/2)*(w-.4)/n,h+t-.12,r.uniform(-.1,.1)),X,Z_,((w-.4)/n/2-.05,t,d/2+.42),'Rock',True)
            m=max(2,round(w/12))
            for j in range(m):
                u=((j+.5)/m-.5)*w
                for e in(-1,1):
                    if clear(u,6,e,4.5):brick(k,W(u,h*.30+.4,e*(d/2+.62)),X,Z_,(1.2,h*.30+1.2,.38),'StoneDark');brick(k,W(u,h*.60+1.75,e*(d/2+.35)),X,Z_,(1.4,.3,.5),'Rock')
        else:   # tembok dalam: kaki batu, badan plester, tutup genting
            skin4(k,W,X,Z_,w,d,5.2,h-.2,'Plaster',0,'Plaster');skin4(k,W,X,Z_,w-.3,d+.6,-.6,5.4,'Stone',.25);[brick(k,W(0,5.5,e*(d/2+.14)),X,Z_,(w/2-.4,.26,.36),'Rock') for e in(-1,1)];coping(k,'Roof' if i%3 else 'RoofOld',W,X,Z_,w-1.6,d,h)
            for e in(-1,1):brick(k,W(0,h-1.35,e*(d/2+.12)),X,Z_,(w/2-.4,.3,.34),'Rock',True)
            m=max(2,round(w/9))
            for j in range(m-1):
                u=((j+1)/m-.5)*w
                for e in(-1,1):
                    if clear(u,9,e,4):brick(k,W(u,(5.8+h-1.7)/2,e*(d/2+.1)),X,Z_,(.8,(h-7.5)/2,.42),'Stone')
        if r.random()<.42:
            e=r.choice((-1,1));u=r.uniform(-w*.3,w*.3)
            if clear(u,h-4,e,6):ivy(k,W(u,h-.3 if out else h-1.7,e*(d/2+.1)),Z_*e,X,r.uniform(5,8),r.uniform(6,10))
        for _ in range(2):u=r.uniform(-w*.45,w*.45);e=r.choice((-1,1));q=W(u,0,e*(d/2+r.uniform(1.2,2.2)));cobble(k,V((q.x,max(floor(q.x,q.z),.72)+.1,q.z)),r.uniform(.6,1.1),r.uniform(.45,.7),r,'Rock')
    R_=lambda b:(b['Position'][0]/200)**2+(b['Position'][2]/154)**2>.6
    for i,b in enumerate(named('WallTower')):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);k=ks('Wall'+area(o));out=R_(b);gate=w>8.5;g='Stone' if out else 'Plaster'
        skin4(k,W,X,Z_,w,d,2.6 if out else 5.6,h,g,0,'Paving');skin4(k,W,X,Z_,w+.7,d+.7,-.6,4.2 if out else 5.8,'StoneDark' if out else 'Stone',.35)
        ring_course(k,W,X,Z_,w,d,h-.5,.9,.42)
        if gate:
            quoins(k,W,X,Z_,w,d,4.6 if out else 6.2,h-1.2,2.9,'Rock' if out else 'Stone');[win(k,o+N*w/2+UP*(h-4.3),N,A,1.7,3.0) for N,A in SIDES(X,Z_)]
            for a in(-1,1):[k.beam(W(a*(w/2-.7),h-.1,c*(w/2-.7)),W(a*(w/2-.7),h+3.4,c*(w/2-.7)),.9,.9,5,'Wood',ch=.1) for c in(-1,1)]
            for N,A in SIDES(X,Z_):k.beam(o+N*(w/2-.7)-A*(w/2-.4)+UP*(h+3.2),o+N*(w/2-.7)+A*(w/2-.4)+UP*(h+3.2),.8,.8,5,'Wood');k.beam(o+N*(w/2-.7)-A*(w/2-1)+UP*(h+1.5),o+N*(w/2-.7)+A*(w/2-1)+UP*(h+1.5),.4,.5,6,'Wood')
            pyramid(k,'Roof' if out else 'RoofOld',W(0,h+3.7,0),X,Z_,w/2+1.4,w/2+1.4,6.2)
        elif i%2:pyramid(k,('RoofOld','Roof')[(i//2)%2],W(0,h+.1,0),X,Z_,w/2+1.2,w/2+1.2,4.2,fin=False)
        else:brick(k,W(0,h+.42,0),X,Z_,(w/2+.65,.42,w/2+.65),'Rock',True);brick(k,W(0,h+1.25,0),X,Z_,(w/2-.6,.45,w/2-.6),'Rock')
def gates():
    for b in named('GateFrame'):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);k=ks('Wall'+area(o));s=1 if Z_.dot(V((o.x,0,o.z)))>0 else -1
        for e in(-1,0,1):k.box(W(0,h/2-.1*abs(e),e*(d/2-.8)),X,UP,17.2,h-.5-.2*abs(e),1.5,5,'Wood',ch=.18)
        k.box(W(0,h+.05,0),X,Z_,17.0,d+.9,.5,1,'Hull',ch=.08)
        for e in(-1,1):   # penopang siku & pagar jembatan gerbang
            for f in(-1,1):k.beam(W(f*7.7,-3.4,e*1.9),W(f*4.6,.15,e*1.9),.9,.9,5,'Wood')
            k.beam(W(-7.9,h+2.7,e*(d/2-.2)),W(7.9,h+2.7,e*(d/2-.2)),.5,.6,5,'Wood');[k.beam(W(u,h+.2,e*(d/2-.2)),W(u,h+2.6,e*(d/2-.2)),.5,.5,5,'Wood') for u in(-6,-3,0,3,6)]
        for f in(-1,1):p=W(f*5.4,-2.0,s*(d/2+.9));k.beam(p+UP*1.6,p+UP*3.4,.3,.3,IRON,'Metal');k.beam(p+UP*3.1-Z_*s*1.3,p+UP*3.1+Z_*s*.3,.42,.42,IRON,'Metal');lantern(k,p)
    for b in named('GateOuter')+named('GateInner'):   # daun gerbang tertutup: papan tegak, bingkai, pita besi, palang pintu
        W,X,Z_,w,h,d=frame(b);k=ks(b['Name']+b['Label'][-1]);o=W(0,0,0);s=1 if Z_.dot(V((o.x,0,o.z)))>0 else -1;out=b['Name']=='GateOuter'
        for f in(-1,1):
            for j in range(4):k.box(W(f*(1.05+j*1.95),h/2+.05,.05*(j%2)),UP,X,h-.3,1.88,1.5,(2,1,7,1)[j] if out else (3,4,3,2)[j],'Hull',ch=.1)
            for e in(-1,1):
                for y in(1.6,h*.52,h-1.0):k.box(W(f*3.98,y,e*1.02),X,UP,7.7,1.1,.6,5,'Wood',ch=.08)
                a,c=(1.0,7.0) if e*f>0 else (7.0,1.0);k.beam(W(f*a,2.3,e*1.0),W(f*c,h*.52-.7,e*1.0),.9,.45,6,'Wood');k.beam(W(f*c,h*.52+.7,e*1.0),W(f*a,h-1.7,e*1.0),.9,.45,6,'Wood')
            for y in(1.6,h-1.0):k.box(W(f*5.3,y,s*1.4),X,UP,4.4,.6,.24,IRON,'Metal',ch=.04)
            hoop(k,W(f*1.3,h*.52,s*1.5),Z_,.62,.24)
        k.box(W(0,h*.52,-s*1.6),X,UP,10.5,.9,.7,6,'Wood',ch=.1)
# ---------- kawasan luar ----------
def mill():
    b=named('Watchtower')[0];W,X,Z_,w,h,d=frame(b);k=ks('MillTower');o=W(0,0,0);skin4(k,W,X,Z_,w,d,-.4,8.4,'Stone',.4);ring_course(k,W,X,Z_,w-.2,d-.2,8.2,.9,.5);quoins(k,W,X,Z_,w,d,.2,7.8,2.6)
    n=8;ring=lambda R_,y:[o+UP*y+(X*math.cos(6.2832*(i+.5)/n)+Z_*math.sin(6.2832*(i+.5)/n))*R_ for i in range(n)];quad(k,'Paving',[W(a*w/2,8.4,c*d/2) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],UP)
    A_,B_=ring(8.0,8.3),ring(6.1,h+.6)
    for i in range(n):j=(i+1)%n;quad(k,'Plaster',[A_[i],A_[j],B_[j],B_[i]],(A_[i]+A_[j])/2-o-UP*8);k.beam(A_[i]+UP*.1,B_[i],.8,.6,5,'Wood',w=(A_[i]-o-UP*8.3))
    C_,D_=ring(7.3,h+.5),ring(7.3,h+1.4)
    for i in range(n):j=(i+1)%n;quad(k,'Wood',[C_[i],C_[j],D_[j],D_[i]],C_[i]+C_[j]-o*2-UP*2*h,14)
    quad(k,'Hull',C_,-UP,30);quad(k,'Hull',D_,UP,30);m=5;E=[ring(8.1*(1-(q/m)**1.25)+.02,h+1.0+8.6*(q/m)**.92) for q in range(m+1)]
    for q in range(m):   # tudung bergenting
        for i in range(n):
            j=(i+1)%n;P=[E[q+1][i],E[q+1][j],E[q][j]+UP*.0,E[q][i]];N=((P[2]+P[3])/2-o);N=V((N.x,3,N.z)).normalized();P=[p+N*(.1 if v<2 else .42) for v,p in enumerate(P)];x0,x1=(P[1]-P[0]).length/22,(P[2]-P[3]).length/22
            if x0<.02:P=[P[0]]+P[2:];U=[(0,.02+.5*(q%2)),(x1,.48+.5*(q%2)),(-x1,.48+.5*(q%2))]
            else:U=[(-x0,.02+.5*(q%2)),(x0,.02+.5*(q%2)),(x1,.48+.5*(q%2)),(-x1,.48+.5*(q%2))]
            k.face('RoofOld',P,U,N);quad(k,'RoofOld',[P[-1],P[-2],P[-2]-N*.4,P[-1]-N*.4],V((N.x,0,N.z)),11)
    k.lathe(tuple(o+UP*(h+9.8)),[(0,-.5),(.6,-.2),(.6,.3),(.2,.7),(.2,2.2),(0,2.3)],8,BRASS)
    F=named('Flag');f=F[0];hub=V((f['Position'][0],f['Position'][1]+1.5,f['Position'][2]));N=Z_ if (hub-o).dot(Z_)>0 else -Z_
    c=o+UP*(hub.y-o.y);k.beam(c+N*4.5,hub-N*.9,1.5,1.5,5,'Wood',ch=.25)
    door(k,W(0,.4,0)-N*(d/2+.05),-N,X,4.2,6.8,True)
    for q,y in((N,16),(X,14),(-X,17),(-N,15)):win(k,o+UP*y+q*(8.0*math.cos(math.pi/8)-(y-8.3)/(h-7.7)*1.75),q,X if abs(q.dot(X))<.5 else Z_,2.2,2.8,'wood')
    k=ks('WindmillSails');k.box(hub,N,UP,1.9,1.9,1.9,5,'Wood',ch=.3);R_=17
    for i in range(4):   # empat baling: tiang, kisi, layar kain
        a=math.pi/2*i+.0;u=X*math.cos(a)+UP*math.sin(a);v=u.cross(N);z=N*(.18 if i%2 else -.18);k.beam(hub+z+u*.6,hub+z+u*R_,.8,.7,5,'Wood',w=v)
        for t in(4.2,7.4,10.6,13.8,16.4):k.beam(hub+z+u*t-v*.4+N*.1,hub+z+u*t+v*4.4+N*.1,.32,.3,6,'Wood',w=u)
        k.beam(hub+z+u*3.9+v*4.2+N*.1,hub+z+u*16.8+v*4.2+N*.1,.34,.34,6,'Wood',w=v)
        for t0,t1 in((4.3,8.3),(8.3,12.4),(12.4,16.3)):flat(k,[hub+z+u*x+v*y+N*(.42 if y<4 and y>.5 else .3) for x,y in((t0,.45),(t1,.45),(t1,4.0),(t0,4.0))],CREAM,N)
def crops():
    for i,b in enumerate(FIELDS):
        W,X,Z_,w,h,d=frame(b);farm=b['Position'][0]<0;g=ks('Field'+area(V(b['Position'])));r=g.r;top=h+.02
        for e in(-1,1):g.box(W(0,h-.18,e*(d/2-.1)),X,UP,w+.3,.7,.5,(2,1)[i%2],'Hull',ch=.06)
        for e in(-1,1):g.box(W(e*(w/2-.1),h-.18,0),Z_,UP,d-.5,.7,.5,1,'Hull',ch=.06)
        rows=4 if farm else 2
        quad(g,'Soil',[W(a*(w/2-.3),h-.22,c*(d/2-.3)) for a,c in((-1,-1),(1,-1),(1,1),(-1,1))],UP)
        for j in range(rows):   # guludan
            z=((j+.5)/rows-.5)*(d-1);m=.62 if farm else 1.2;P=[(-m,-.35),(-m*.45,.12),(m*.45,.12),(m,-.35)]
            for (z0,y0),(z1,y1) in zip(P,P[1:]):quad(g,'Soil',[W(-w/2+.5,h+y0,z+z0),W(w/2-.5,h+y0,z+z0),W(w/2-.5,h+y1,z+z1),W(-w/2+.5,h+y1,z+z1)],UP+Z_*(z0+z1))
            for e in(-1,1):quad(g,'Soil',[W(e*(w/2-.5),h+y,z+q) for q,y in P],X*e)
            n=(10,13,10)[i%3] if farm else 4
            for q in range(n):
                x=((q+.5)/n-.5)*(w-1.6);p=W(x,h,z)+V((r.uniform(-.15,.15),0,r.uniform(-.15,.15)))
                if farm and i%3!=1:   # kubis: roset daun
                    a0=r.uniform(0,6)
                    for t in range(5):a=a0+t*1.257;D_=V((math.cos(a),0,math.sin(a)));leafcard(g,p+D_*.1,D_.cross(UP),D_,.85,.75,(.80,.985,.01,.46),.62)
                elif farm:   # jagung: daun panjang melengkung
                    H_=r.uniform(3.2,4.2);a0=r.uniform(0,6)
                    for t in range(4):
                        a=a0+t*1.57;D_=V((math.cos(a),0,math.sin(a)));S_=D_.cross(UP);U=(.615,.785,.01,.46);C=[(0,.0,.35),(.35,H_*(.55+.12*t),.5),(1.25,H_*(.62+.12*t),.12)]
                        for (o0,y0,w0),(o1,y1,w1),v0,v1 in((C[0],C[1],0,.6),(C[1],C[2],.6,1)):V0,V1=U[3]-(U[3]-U[2])*v0,U[3]-(U[3]-U[2])*v1;g.face('Foliage',[p+D_*o0+UP*y0-S_*w0,p+D_*o0+UP*y0+S_*w0,p+D_*o1+UP*y1+S_*w1,p+D_*o1+UP*y1-S_*w1],[(U[0],1-V0),(U[1],1-V0),(U[1],1-V1),(U[0],1-V1)],D_*-1+UP*.5,True)
                else:   # semak jeruk rendah: bola daun bersudut + buah
                    s_=r.uniform(.85,1.1);a0=r.uniform(0,3);n_=7;v0=r.uniform(0,.2);J=[r.uniform(.88,1.14) for _ in range(n_)];G_=[[p+V((math.cos(a0+6.2832*t/n_)*R_*J[(t+o)%n_],y*s_,math.sin(a0+6.2832*t/n_)*R_*J[(t+o)%n_]))*1. for t in range(n_)] for o,(R_,y) in enumerate(((1.05,-.1),(1.6,.95),(1.5,2.1),(.75,3.0)))]
                    for y in range(3):
                        for t in range(n_):u=(t+1)%n_;F=[G_[y][t],G_[y][u],G_[y+1][u],G_[y+1][t]];uv=lambda o,y:(.01+.155*(t%3+o),1-(v0+.55-.17*y));g.face('Foliage',F,[uv(0,y),uv(1,y),uv(1,y+1),uv(0,y+1)],sum(F,V())/4-p-UP*1.2,True)
                    g.face('Foliage',G_[3],[(.25+.12*math.cos(6.2832*t/n_),1-(v0+.1+.09*math.sin(6.2832*t/n_))) for t in range(n_)],UP,True)
                    for t in range(7):a=a0+t*.9+.45;y=(.55,1.05,.8)[t%3]*s_;g.lathe(tuple(p+V((math.cos(a)*1.52,y,math.sin(a)*1.52))),[(0,-.27),(.27,0),(0,.27)],6,OCHRE,'Canvas')
def docks():
    for b in named('Dock'):
        W,X,Z_,w,h,d=frame(b);o=W(0,0,0);k=ks('Pier'+('West' if o.x<0 else 'East'));planking(k,W,X,Z_,w,d,h+.02,.55,2.1,True)
        for x in(-w*.36,0,w*.36):k.box(W(x,h-1.35,0),Z_,UP,d-.6,1.3,1.0,5,'Wood',ch=.1)
        for z in range(-33,34,11):k.box(W(0,h-2.2,z),X,UP,w+1.6,1.0,.9,6,'Wood',ch=.08)
        out=1 if V((o.x,0,o.z)).dot(Z_)>0 else -1;s=0
        for q in named('Post'):
            if q['Size'][1]!=14 or (V(q['Position'])-o).length>50+11 or (q['Position'][0]<0)!=(o.x<0):continue
            P,_,_,pw,ph,_=frame(q);k.beam(P(0,0,0),P(0,ph-3.6,0),1.7,1.7,7,'Wood');k.beam(P(0,ph-3.6,0),P(0,ph,0),1.62,1.62,5,'Wood',ch=.18);c=P(0,ph,0);s+=1
            if s in(1,4,5,8):   # tiang lentera di atas tiang dermaga
                k.beam(c-UP*.3,c+UP*7.4,.7,.7,5,'Wood',ch=.08);v=(o-c);v.y=0;v=v.dot(X)*X;v.normalize();p=c+v*1.7+UP*4.9;k.beam(c+UP*6.7,p+v*.4+UP*1.8,.42,.42,5,'Wood');lantern(k,p)
            else:
                for e in range(3):hoop(k,c-UP*(1.0+.0*e)+UP*(-.42*e),UP,.0,.0) if 0 else None
                lash(k,c-UP*1.3,UP,1.2,3)
def landing():   # perahu pendarat Raiders yang kandas, barang rampasan di pasir (<= 0,9 stud)
    r=random.Random(9)
    for i,b in enumerate(named('Boat')):
        W,X,Z_,w,h,d=frame(b);q=dict(b,Size=[w,3.0,d],Position=[b['Position'][0],b['Position'][1]-1.2,b['Position'][2]]);n='Raft'+area(W(0,0,0));skiff(n,q,(-1,.7,1)[i%3],(2,-1.5,1.6)[i%3],False);k=ks(n)
        for z in(-2,-1,0,1,2):   # lantai papan di dalam perahu, setinggi kolisinya
            hb=(w/2)*max(1-abs((z*1.0)/5)**2.4,0)**.75;k.box(W(0,h-.12+.03*(z%2),z*1.55),X,Z_,2*hb-1.3,1.45,.3,(1,2,7)[z%3],'Hull',ch=.05)
        for e in(-1,1):k.beam(W(0,-1.2,e*(d/2-.1)),W(0,h+.85,e*(d/2+.05)),.62,.6,5,'Wood',ch=.1);k.box(W(0,h-.1,e*(d/2-1.3)),X,Z_,1.7,2.4,.3,5,'Hull',ch=.04)
        s=1 if r.random()<.5 else -1;k.beam(W(s*w*.55,.55,-6),W(s*w*.75,.62,5),.26,.26,3,'Wood');k.box(W(s*w*.77,.66,6.4),Z_,X,2.6,.9,.12,3,'Hull',ch=.02)
        for _ in range(3):
            p=W(r.uniform(-1,1)*(w/2+3.5),0,r.uniform(-9,9));y=floor(p.x,p.z);a=r.uniform(0,3.1);D_=V((math.cos(a),0,math.sin(a)));k.box(V((p.x,y+.22,p.z)),D_,D_.cross(UP),r.uniform(2.5,4.5),.8,.3,r.choice(PLANK),'Hull',ch=.05)
    for a in(0,122,238):   # puing pendaratan: papan patah, karung, tali, rusuk kapal yang setengah terkubur
        q0=V((math.sin(math.radians(a))*314,0,-math.cos(math.radians(a))*270));T_=V((q0.z,0,-q0.x)).normalized();k=ks('Raft'+area(q0));I_=-q0.normalized()
        for q in range(16):
            p=q0+T_*r.uniform(-56,56)+I_*r.uniform(-8,34);y=floor(p.x,p.z)
            if y<-1.2 or y>1.5 or any(within(b,p.x,p.z,4) for n in('Pad','Boat','Crates','LogPile','Dock','Peak') for b in named(n)):continue
            p.y=y;c=r.uniform(0,6.3);D_=V((math.cos(c),0,math.sin(c)));S_=D_.cross(UP)
            if q%4==0:
                for e in range(3):k.box(p+S_*(e-1)*1.3+UP*(.24+.03*e),(D_+S_*r.uniform(-.2,.2)).normalized(),UP.cross(D_),r.uniform(3,5.5),.95,.28,r.choice(PLANK),'Hull',ch=.05)
            elif q%4==1:
                for e in range(2):k.box(p+S_*(e-.5)*1.7+UP*.4,D_,S_,1.8,1.3,.8,(CREAM,OCHRE)[e],'Canvas',ch=.28)
            elif q%4==2:k.beam(p-D_*2.4-UP*.4,p+D_*1.6+UP*.55,.6,.6,5,'Wood')
            else:
                for e in range(3):hoop(k,p+UP*(.16+.2*e),UP,.9-.1*e,.2) if 0 else None
                tube(k,[p+UP*(.18+.03*t)+(D_*math.cos(t*.9)+S_*math.sin(t*.9))*(1.1-.03*t) for t in range(15)],[.17]*15,5,'Canvas',cap=True,band=CREAM)
def stuff():
    for b in named('Crates'):crates(None,b)
    for b in named('LogPile'):logpile(ks('Yard'),b)
    p=PLAN['Places']['Merchant']['Position'];campfire(p[0]-6,p[2]-4)
def gather():   # benda diam disatukan: bahan yang banyak per kisi 3 x 3, yang sedikit per separuh pulau
    G={};heavy=('Wood','Rock','Stone','Plaster','Hull')
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        if o.name.startswith(SOLO):continue
        v=o.data.vertices;c=sum((q.co for q in v),Vector())/len(v);land=o.name.startswith(LAND);g=o.name.rsplit('_',1)[1].split('.')[0]
        if land and not o.name.startswith(('Vine','Cliff','Trail')) or g=='Sand':continue
        a=area(V((c.x,c.z,-c.y)))
        if not land and g in heavy:a=a
        elif not land or o.name.startswith(('Vine','Cliff')):a=('West' if c.x<-70 else 'East' if c.x>70 else 'Core') if g in('Metal','StoneDark','RockDark','Roof','Rock') else 'West' if c.x<0 else 'East'
        G.setdefault(('Town' if not land else o.name[:4],a,g),[]).append(o)
    for (n,a,g),L in G.items():
        q=0
        while L:   # paling banyak 19 ribu segitiga per mesh (batas Roblox 20 ribu)
            T_=[];s=0
            while L and (not T_ or s+tri(L[0])<19000):s+=tri(L[0]);T_.append(L.pop(0))
            bpy.ops.object.select_all(action='DESELECT')
            for o in T_:o.select_set(True)
            bpy.context.view_layer.objects.active=T_[0]
            if len(T_)>1:bpy.ops.object.join()
            T_[0].name=T_[0].data.name=f'{n}{a}{"BCDE"[q-1] if q else ""}_{g}';q+=1
    print('MESH',sum(o.type=='MESH' for o in bpy.context.scene.objects),'terbesar',max(tri(o) for o in bpy.context.scene.objects if o.type=='MESH'))
def pair():
    for b in BL:b.setdefault('Yaw',0)
FINISH+=[timed(f) for f in(pair,ground,houses,hall,villagewalls,gates,mill,crops,docks,landing,stuff,cliffs,lawns,lampout)]
if MODE not in('shot','around'):BUILT[:]=[prune,tidy,gather]   # gather versi pulau ini
SOLO=('GateOuterA','GateOuterB','GateOuterC','GateInnerA','GateInnerB','GateInnerC','WindmillSails','VillageBell')
if MODE in('shot','around') and os.environ.get('DRESS'):   # pratinjau bersama satu wujud
    KIND=os.environ['DRESS'];exec(compile(open(f'{AV[1]}/havenbrook_dress.py',encoding='utf8').read(),'havenbrook_dress.py','exec'));FINISH.append(timed(dress))
