# Bentuk khas Corsair's Hollow (dibaca island_model.py): tebing laguna yang condong ke dalam, lengkungan batu, atap batu di atas pantai,
# kapal setengah jadi, derek berpanggung gantung, air terjun, sulur. Acuan rasa: vault Ref_World_Hidden_Lagoon. Tema Tropis Cerah.
# MASSA (cliff_kit.py): semua balok setinggi >= MID + bongkah pahat besar di sepanjang tepinya DISATUKAN (boolean), jadi satu kulit batu tanpa
# sambungan, tanpa muka tersembunyi, dan tanpa permukaan bertumpuk. Kolisinya tetap balok Plan.
CELL=(75,70);HOLLOW=True;HIDDEN_EXTRA|={'Hull','Platform','Crane'}
def tmat(n,tex_,alpha=False):
    m=mat(tex_,0);m.name=n
    if alpha:
        t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
        t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha'])
    return m
MATS.update(Metal=tmat('Metal','ShipTrim'),Canvas=tmat('Canvas','Cloth'),Hull=tmat('Hull','ShipWood'),Water=tmat('Water','Water'),Foliage=tmat('Foliage','FortFoliage',True))
EXTRA_SCALE.update(Hull=16.,Water=9.)
exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read())
CLIFF_BUDGET=int(os.environ.get("BUDGET","30000"));CLIFF_VOXEL=.8;CLIFF_SEED=41
RIM,UPPER,MIDH,TOPH=42.,29.5,17.,58.;CLIFF_FROM=MIDH;VINES=((RIM,.62),(UPPER,.4),(TOPH,.5))
exec(open(f'{AV[1]}/cliff_kit.py',encoding='utf8').read())
# ---------- kapal setengah jadi di atas penyangga ----------
def shipyard():
    H=[b for b in BL if b['Name']=='Hull'];o=sum((V((b['Position'][0],0,b['Position'][2])) for b in H),V())/len(H);R=rot(H[0].get('Yaw'));k=ks('Ship');r=k.r
    W=lambda t,y,s:R@V((t,y,s))+o;HL=26.;KEEL=2.6
    def half(t):a=(t+HL)/(2*HL);return 7.*(max(math.sin(math.pi*min(max(a*.93+.06,0),1)),0)**.62)   # haluan runcing di -t, buritan lebih lebar
    def rail(t):return 11.6+3.2*(t/HL)**2+(1.4 if t>16 else 0)
    def sect(t,f,s,out=0):   # f = 0 lunas .. 1 pagar
        w=half(t)+out;x=w*(f**.42)*(1-.10*max(f-.75,0)*4);y=KEEL+2.1*max(0,(-t-14)/12)**2*(1-f)+(rail(t)-KEEL)*f**1.25;return W(t,y,s*x)
    T=[-25,-22,-18.5,-15,-11,-7,-3,1,5,9,13,17,21,24.5]
    for t in T[1:-1]:   # gading
        for s in(-1,1):
            P=[sect(t,f,s,-.78) for f in(.02,.12,.28,.48,.7,.88,1.06)]
            for a,b in zip(P,P[1:]):k.beam(a,b,.62,.7,r.choice((3,5)),'Wood',w=R@V((1,0,0)))
        k.beam(sect(t,.55,-1,-.5),sect(t,.55,1,-.5),.34,.34,5,'Wood')
    N=11;gone=lambda i,j,s:(i>=8 and r.random()<.62) or (i==7 and r.random()<.35) or (s>0 and 5<=i and 7<=j<=9)   # papan atas belum selesai
    for s in(-1,1):
        for i in range(N):
            f0,f1=i/N+.004,(i+1)/N-.004;start=None;miss=[gone(i,j,s) for j in range(len(T)-1)]
            for j in range(len(T)-1):
                if miss[j]:continue
                A,B,C,D=sect(T[j],f0,s),sect(T[j+1],f0,s),sect(T[j+1],f1,s),sect(T[j],f1,s);n=R@V((0,-.2+.2*i/N*2,s));th=n*.32;b_=(i*3+j//3)%5
                O=[p+th*.5 for p in(A,B,C,D)];I_=[p-th*.5 for p in(A,B,C,D)];uv=[k.uv('Hull',T[j]/2,.06,b_),k.uv('Hull',T[j+1]/2,.06,b_),k.uv('Hull',T[j+1]/2,.94,b_),k.uv('Hull',T[j]/2,.94,b_)]
                k.face('Hull',O,uv,n);k.face('Hull',I_,uv,-n)
                for a,b in((0,1),(1,2),(2,3),(3,0)):m=(O[a]+O[b])/2-sum(O,V())/4;k.face('Hull',[O[a],O[b],I_[b],I_[a]],[uv[a],uv[b],uv[b],uv[a]],m)
    P=[W(-29,rail(-25)+3.5,0),W(-26.4,9,0),W(-24.5,5,0),W(-21,KEEL-.1,0),W(24.6,KEEL-.4,0),W(25.4,rail(25)-1,0)]   # linggi & lunas
    for i,(a,b) in enumerate(zip(P,P[1:])):k.beam(a,b,1.0+.24*(i%2),1.2+.24*(i%2),5,'Wood',w=R@V((0,0,1)))
    k.beam(W(-25,rail(-25)+.4,0),W(-39,rail(-25)+6.5,0),.8,.8,3,'Wood')   # cucur
    for t in(-9,7,19):   # balok geladak & papan geladak sebagian
        k.beam(W(t,8.2,-half(t)+.4),W(t,8.2,half(t)-.4),.7,.7,5,'Wood')
    for i in range(9):
        if i in(2,6):continue
        s=-5.2+i*1.3;k.box(W(3.4+.27*i,8.75,s),R@V((1,0,0)),R@V((0,0,1)),r.uniform(20.5,25),1.2,.36,r.randrange(5),'Wood',ch=.07,plank=True)
    for t in(-18,-9,0,9,18):   # penyangga: balok melintang + tiang miring
        k.box(W(t,1.15,0),R@V((0,0,1)),V((0,1,0)),9.5,1.5,1.5,5,'Wood')
        for s in(-1,1):g=sect(t,.62,s,.2);k.beam(W(t+r.uniform(-1,1),-.5,s*(half(t)+4.4)),g,.75,.75,r.choice((3,5)),'Wood')
    q=8.6   # perancah di sisi laut
    for t in(-20,-10,0,10,20):
        for e in(q,q+3.4):k.beam(W(t,-.8,-e),W(t+r.uniform(-.2,.2),9.6 if e==q else 8.2+r.uniform(-.4,2),-e),.55,.55,3,'Wood')
        k.beam(W(t,6.7,-q+.3),W(t,6.7,-q-3.8),.3,.5,5,'Wood')
    for i in range(3):k.box(W(r.uniform(-1,1),7.27,-q-.5-1.15*i),R@V((1,0,0)),R@V((0,0,1)),43+r.uniform(-2,2),1.08,.3,r.randrange(5),'Wood',ch=.06,plank=True)
    for a,b in((-20,-10),(0,10),(10,20)):k.beam(W(a,.2,-q-3.4),W(b,6.6,-q-3.4),.35,.45,3,'Wood')
    k=ks('Yard')   # barang galangan
    for t,s,n in((-14,11.5,1),(12,11.8,0),(27.5,5,1)):
        c=W(t,0,s)
        if floor(c.x,c.z)<-.2:continue
        if n:crate(k,c.x,0,c.z,2.6)
        else:barrel(k,(c.x,1.8,c.z),0)
    for i in range(5):
        c=W(29.5+1.4*(i%3)+.3*(i//3),.36+.55*(i//3),-6)
        if floor(c.x,c.z)>-.2:k.box(c,R@V((.05,0,1)),R@V((1,0,-.05)),9+.4*(i%3),1.1,.4,r.randrange(5),'Wood',ch=.07,plank=True)
# ---------- dermaga kecil, derek, panggung gantung ----------
def timber():
    b=next(b for b in BL if b['Name']=='Platform');R=rot(b.get('Yaw'));o=V(b['Position']);y=tops(b);W,_,D=b['Size'];k=ks('Pier');n=round(D/1.5)
    for i in range(n):k.box(R@V((k.r.uniform(-.1,.1),y-o.y-.23,-D/2+(i+.5)*D/n))+o,R@V((1,0,0)),R@V((0,0,1)),W+.5,D/n-.06,.46,k.r.randrange(5),ch=.08,plank=True)
    for z in(-D/2+1.5,0,D/2-1.5):
        for s in(-1,1):p=R@V((s*(W/2+.2),0,z))+o;bpost(k,p.x,p.z,y+1.9,1.5,-13)
    for s in(-1,1):k.box(R@V((s*(W/2-.3),y-o.y-1.25,0))+o,R@V((0,0,1)),V((0,1,0)),D,.8,.6,5)
    b=next(b for b in BL if b['Name']=='Crane');R=rot(b.get('Yaw'));o=V(b['Position']);k=ks('Winch');P=lambda x,y,z:R@V((x,y,z))+V((o.x,RIM,o.z))   # -z = ke luar pulau, +z = ke laguna
    c0=RIM;k.beam(P(0,-1.5,0),P(0,10.6,0),1.8,1.8,5);k.beam(P(0,9.4,-7),P(0,11.6,17),1.3,1.4,3);k.beam(P(0,2.5,.2),P(0,10.2,9),.9,.9,5);k.beam(P(0,-.8,-7),P(0,9.3,-6.6),1.0,1.0,5)
    for s in(-1,1):k.beam(P(s*3.4,-.8,0),P(0,6.5,0),.8,.8,3)
    k.lathe(P(0,1.2,-6.6)-V((0,0,0)),[(0,0),(1.1,0),(1.1,.3),(.75,.4),(.75,1.9),(1.1,2.),(1.1,2.3),(0,2.3)],10,3,'Wood',True,True)
    deck=-19.5;q=16.4;tie=P(0,-10.,q);rope(k,P(0,11.4,q),tie,0,.16);rope(k,P(0,10.4,-6),P(0,3,-6.6),0,.14)
    for x in(-4.6,4.6):
        for z in(-3.6,3.6):rope(k,tie,P(x,deck+.5,q+z),0,.12)
    for i in range(7):k.box(P(k.r.uniform(-.3,.3),deck,q-4.1+i*1.37),R@V((1,0,0)),R@V((0,.02*(i%2),1)),10.6+k.r.uniform(-.8,.8),1.2,.34,k.r.randrange(5),ch=.07,plank=True)
    for x in(-3.6,3.6):k.box(P(x,deck-.5,q),R@V((0,0,1)),V((0,1,0)),9.6,.6,.6,5)
    p=P(1.6,deck+.2,q-.6);crate(k,p.x,p.y,p.z,2.4)
# ---------- air terjun dari bibir utara ke laguna ----------
def waterfall():
    b=min((b for b in BL if b['Name']=='Terrace' and abs(tops(b)-RIM)<.1 and b['Position'][2]<0),key=lambda b:abs(b['Position'][0]+8));R=rot(b.get('Yaw'));o=V(b['Position']);n3=R@V((0,0,1));n=Vector((n3.x,n3.z));s3=R@V((1,0,0));e=o+n3*(b['Size'][2]/2);k=ks('Falls')
    x0=9.;w=8.;N=6;rows=[]
    for t in(9,6,3,0):rows.append([V((0,RIM+.16,0))+V((e.x,0,e.z))-n3*t+s3*(x0+(j/N-.5)*w*(1-.03*t)) for j in range(N+1)])
    m=[1.2]*(N+1)
    for i in range(15):
        y=RIM-.5-i*(RIM+4.6)/14;row=[]
        for j in range(N+1):
            c=e+s3*(x0+(j/N-.5)*w*(1+.018*i));f=[face_at(c.x,c.z,n,y+q) for q in(0,1.2,-1.2)];f=max([q for q in f if q is not None] or [0]);m[j]=max(f+.45,m[j]+.12);row.append((c,y,m[j]))
        rows.append([V((c.x,y,c.z))+n3*(max(q[2] for q in row[max(j-1,0):j+2])+.22*math.sin(j*2.3+i*.5)) for j,(c,y,_) in enumerate(row)])
    v=0
    for A,B in zip(rows,rows[1:]):
        l=(A[3]-B[3]).length
        for j in range(N):k.face('Water',[A[j],A[j+1],B[j+1],B[j]],[(j*w/N/7,v/22),((j+1)*w/N/7,v/22),((j+1)*w/N/7,(v+l)/22),(j*w/N/7,(v+l)/22)],V((n3.x,.5,n3.z)),True)
        v+=l
    c=rows[-1][3];print('ANCHOR air terjun',[round(q,1) for q in c]);r=k.r
FINISH+=[cliffs,lawns,vines,shipyard,timber,waterfall]
# ---------- sudut pandang ----------
_shots=shots
def shots(pre,v,**kw):
    W=[((40,120,330),(0,10,0),24),((-22,14,6),(70,14,14),16),((5,8,205),(0,24,0),20),((-250,40,-190),(-20,22,-10),22),((8,14,40),(-6,34,-90),17),((40,16,-30),(-70,18,50),17),((0,520,1),(0,0,0),26),((30,50,40),(84,30,24),16),((250,30,-200),(30,24,-20),22),((-190,8,150),(-60,24,30),20),((210,8,60),(110,16,20),20),((60,8,-46),(76,14,40),16)]
    pick=[int(c,16) for c in AV[6]] if len(AV)>6 and not pre.endswith('_arah') else None
    _shots(pre+(AV[6]+'_' if pick else ''),v if pre.endswith('_arah') else [W[i] for i in pick] if pick else W,**kw)
