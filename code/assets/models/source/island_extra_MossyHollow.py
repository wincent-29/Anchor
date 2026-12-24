# Bentuk khas Mossy Hollow (dibaca island_model.py): genangan Bog & lumut di kayu raksasa (acuan vault Ref_World_Bog_ARK).
# Tekstur WoodMoss (kulit kayu berlumut) & Moss (lumut penuh), 1024 berulang mulus: python island_extra_MossyHollow.py, dari folder berisi tex2/ & mist_forest_tex.py.
# tex2/ juga butuh Water_* (textures_ocean) dan BogLeaf_*, BogBark_* (textures_bog).
try:import bpy
except ImportError:
    exec(open('mist_forest_tex.py',encoding='utf8').read().split('# ---------- kulit kayu')[0]);R=np.random.default_rng(31);N=1024
    rib=noise(N,60,13);fib=noise(N,26,2.2);hb=sm(-1.5,-.2,rib);fuzz=noise(N,2.2);lump=noise(N,15);big=noise(N,85)
    B=np.array([.300,.248,.196])[None,None]*((.76+.26*hb)*(1+.03*fib+.03*noise(N,70)))[...,None];M=np.array([.255,.345,.125])[None,None]*(1+.10*fuzz+.10*lump+.05*big)[...,None]
    m=sm(-.35,.55,big*.9+noise(N,24)*.35+fuzz*.16+(1-hb)*.35)[...,None];out('WoodMoss_Color',B*(1-m*.93)+M*m*.93);normal('WoodMoss_Normal',soft(hb*(1-m[...,0])+(.95+.10*fuzz+.12*lump)*m[...,0],1.0),2.0)
    out('Moss_Color',M);normal('Moss_Normal',.12*fuzz+.16*lump,1.6)
    for n in('WoodMoss','Moss'):out(n+'_Roughness',np.full((N,N),.95))
    raise SystemExit
THEMES[ID]=dict(THEMES[ID],Bark='WoodMoss',WoodTop='Moss',StumpV=27,tint=dict(THEMES[ID]['tint'],Bark=(1,1,1),Water=(.30,.44,.36)))
def tmat(n,tex_,alpha=False):
    m=mat(tex_,0);m.name=n
    if alpha:
        t=m.node_tree;i=next(q for q in t.nodes if q.type=='TEX_IMAGE' and q.image.colorspace_settings.name=='sRGB');g=t.nodes.new('ShaderNodeMath');g.operation='GREATER_THAN';g.inputs[1].default_value=.5
        t.links.new(i.outputs['Alpha'],g.inputs[0]);t.links.new(g.outputs[0],t.nodes['Principled BSDF'].inputs['Alpha'])
    return m
MATS.update(Moss=tmat('Moss','Moss'),Water=tmat('Water','Water'),BogLeaf=tmat('BogLeaf','BogLeaf',True))
DECOR_LIBS['BogPlants']=['Bog%s_Bog%s'%(n,g) for n in('Umbrella','Twin','Elder','Log','Fern','Reed','Lily','Pitcher','Moss') for g in('Bark','Leaf')]
HIDDEN_EXTRA.add('Stream');HANG=(690/1024,1014/1024,4/1024,336/1024)
SPECIAL['PondPad']=SPECIAL['Stream']=lambda k,b:None
def ponds():   # petak rumput utuh berlubang tak beraturan + bibir lumut yang turun ke air + air datar gelap
    i=0;n=0
    while i<len(BL):
        if BL[i]['Name']!='PondPad':i+=1;continue
        P,s=BL[i:i+4],BL[i+4];i+=5;assert s['Name']=='Stream';yaw=s.get('Yaw') or 0;R=rot(yaw);c=V((s['Position'][0],0,s['Position'][2]));top=P[0]['Position'][1]+P[0]['Size'][1]+.02;k=ks(area(c));r=random.Random(70+n);ph=[r.uniform(0,6) for _ in range(3)]
        a,b=s['Size'][0]/2,s['Size'][2]/2;N=40
        def ring(d,y,wob=1):   # d = jarak dari tepi lubang, positif = keluar
            L=[]
            for j in range(N):
                t=2*math.pi*j/N;x,z=math.cos(t),math.sin(t);e=1+wob*(.055*math.sin(3*t+ph[0])+.04*math.sin(5*t+ph[1])+.02*math.sin(9*t+ph[2]));L.append(R@V((math.copysign(abs(x)**.72,x)*(a+.35)*e+x*d,y,math.copysign(abs(z)**.72,z)*(b+.35)*e+z*d))+c)
            return L
        Q=[]   # tepi luar petak = kotak pembungkus keempat balok, di sumbu petaknya
        for q in P:
            for u in(-1,1):
                for v in(-1,1):Q.append(R.transposed()@(V(q['Position'])+R@V((u*q['Size'][0]/2,0,v*q['Size'][2]/2))))
        x0,x1,z0,z1=min(q.x for q in Q),max(q.x for q in Q),min(q.z for q in Q),max(q.z for q in Q);m=R@V(((x0+x1)/2,0,(z0+z1)/2))
        outer=merged([(m.x,m.z,x1-x0,z1-z0,yaw)],.3);hole=[Vector((p.x,p.z)) for p in ring(.25,0)];area_=lambda L:sum(p.x*q.y-q.x*p.y for p,q in zip(L,L[1:]+L[:1]))
        if area_(hole)*area_(outer[0])>0:hole=hole[::-1]
        sheet(k,'Grass',outer+[hole],top-.9,top,.12)
        km=ks('PondBank');lay=[ring(d,y) for d,y in((.95,top-.16),(.62,top+.17),(.05,top+.15),(-.55,.42),(-1.15,.02),(-1.35,-.2))];u=0
        for j in range(N):
            q=(j+1)%N;L_=(lay[1][q]-lay[1][j]).length
            for w,(A,B) in enumerate(zip(lay,lay[1:])):
                mid=(A[j]+B[j])/2-c;o=V((mid.x,0,mid.z)).normalized();km.face('Moss',[A[j],A[q],B[q],B[j]],[(u/9,w*.09),((u+L_)/9,w*.09),((u+L_)/9,(w+1)*.09),(u/9,(w+1)*.09)],o*.6+UPV if w==0 else UPV-o*.5,True)
            u+=L_
        kw=ks('Pond');W=ring(-.72,.26)
        for j in range(N):kw.face('Water',[W[j],W[(j+1)%N],c+V((0,.26,0))],[(p.x/24,p.z/24) for p in(W[j],W[(j+1)%N],c)],UPV)
        n+=1
UPV=V((0,1,0))
HN=[0]
def hang(k,p,d,o,w,l):   # selembar tirai lumut: p = tengah tepi atas, d = arah lebar, o = arah luar
    HN[0]+=1;p=p+o*.17*(HN[0]%2);d=d.normalized()*w/2;fl=k.r.random()<.5;A,B=(HANG[0],HANG[1]) if not fl else (HANG[1],HANG[0]);k.face('BogLeaf',[p-d,p+d,p+d-UPV*l,p-d-UPV*l],[(A,1-HANG[2]),(B,1-HANG[2]),(B,1-HANG[3]),(A,1-HANG[3])],o)
def curtains():   # tirai lumut di kedua mulut batang berongga, di pinggang batang, dan di pangkal dahan tunggul
    k=ks('Curtain');r=k.r;roof=next(b for b in BL if b['Name']=='LogRoof');wall=next(b for b in BL if b['Name']=='LogWall');cx=roof['Position'][0];zc=wall['Position'][2];half=wall['Size'][2]/2
    for e in(-1,1):   # menggantung dari langit-langit, tinggi bersihnya tetap >= 7,5 stud supaya tidak menutup pandangan
        for x,y in((-4.4,11.7),(-2.3,12.4),(0,12.6),(2.2,12.4),(4.3,11.8)):hang(k,V((cx+x,y,zc+e*(half-.7))),V((1,0,0)),V((0,0,e)),2.7,r.uniform(2.2,4.0))
    for sx in(-1,1):
        z=-half+4
        while z<half-3:hang(k,V((cx+sx*11.35,r.uniform(11.2,13.2),zc+z)),V((0,0,1)),V((sx,0,0)),r.uniform(2.8,3.6),r.uniform(3,5.5));z+=r.uniform(3.6,5.6)
    b=next(b for b in BL if b['Name']=='Stump');c=V((b['Position'][0],0,b['Position'][2]))
    for a,y,L in((2.6,31,8),(5.4,24,6.5),(1.2,36,5)):
        dr=V((math.cos(a),.55,math.sin(a))).normalized();sd=dr.cross(UPV).normalized()
        for t in(.62,.88):hang(k,c+V((math.cos(a)*7.5,y,math.sin(a)*7.5))+dr*L*t+V((0,-.55,0)),V((dr.x,0,dr.z)),sd,2.6,r.uniform(3.5,5.5))
FINISH+=[ponds,curtains]
_shots=shots
def shots(pre,v,**kw):   # sudut pandang khusus pulau ini; mode 8 arah tetap bawaan
    W=[((-105,48,-150),(0,8,5),24),((12,6,-39),(25,.5,-51),20),((-62,12,-32),(-47,0,-54),20),((-28,9,58),(-46,1,46),20),((40,6,-62),(33,8,0),20),((6,14,62),(32,16,36),20),((33,6,-7),(33,9,20),16),((-22,13,-12),(8,14,34),18)]
    _shots(pre,v if pre.endswith('_arah') else [W[int(i)] for i in AV[6]] if len(AV)>6 else W,**kw)
