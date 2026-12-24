# Set tanaman tema Bog (World_Art_Rules 4): 3 pohon kerdil/mati + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python bog_plants.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|views|check] [nomor kamera | nama tanaman]
# Objek: <Nama>_BogBark (kulit hidup & kayu mati satu atlas) / <Nama>_BogLeaf. Alat dipinjam dari mist_forest.py & birch_meadow.py.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
BS=open(f'{AV[1]}/birch_meadow.py',encoding='utf8').read().replace('Birch','Bog')
exec(BS.split('\n# ---------- 1.')[0])
exec(BS[BS.index('def blades('):BS.index('def grass()')].replace('.42+1.2*','.88+.24*'))   # lebar hampir tetap: lembar yang melebar membuat gambar helainya patah zigzag
LEAF_={'O':px(2,2,338,338),'D':px(343,2,679,338)};CORE={'O':px(4,348,252,596)};HANG=px(690,4,1014,336)
MOSS,RUST=px(260,348,508,596),px(516,348,764,596);STEM,SPIKE=px(772,348,892,468),px(900,348,1020,468);PUFFS=(px(769,473,895,599),px(897,473,1023,599))
REED,SEDGE,HEATH=px(4,612,330,1020),px(342,612,662,1020),px(684,612,1016,1020)
def beard(k,P,rad,n,L):moss(k,P,rad,n,L)   # lumut janggut di bawah dahan
def cushion(k,x,z,a,h,c,yaw=0,R=MOSS,seg=11,y=0):   # bantal lumut: kubah rendah yang tepinya masuk ke tanah
    blob(k,V((x,y+h*.30,z)),(a,h*.70,c),R,seg,yaw,.88,((1.22,-1),(1.04,-.42),(.80,.32),(.44,.84)),2.6,.07);f=k.f['BogLeaf'];del f[len(f)-2*seg:len(f)-seg]   # alasnya terkubur: dibuang
def claw(k,n,q,w,seed,h,dead=False,vary=.25):   # akar menonjol yang melengkung lalu masuk ke gambut
    for i in range(n):
        a=2*math.pi*i/n+seed+k.r.uniform(-.25,.25);l=q*k.r.uniform(1-vary,1+vary);limb(k,[pol(a,q*.08,h),pol(a+.05,l*.38,h*.62),pol(a+.18,l*.72,h*.16),pol(a+.10,l,-.55)],w,w*.38,6,dead,2,6)
# ---------- 1. pohon kerdil bengkok: rendah, batang memuntir, bantalan daun tipis & jarang ----------
def dwarf():
    k=K('BogDwarf',8);r=k.r;C=spline([(0,-.9,0),(-.1,.8,0),(-1.3,2.7,.5),(-1.0,4.7,1.0),(.8,6.2,.5),(1.1,8.0,-.5),(.2,9.6,-.6)],3)
    wood(k,C,[1.45-1.10*(i/(len(C)-1))**.9 for i in range(len(C))],9,su=8,ridge=.10);claw(k,6,3.1,.55,.3,1.25)
    at_=lambda y:along(C,y);L=[]
    for a,q,y0,y,w,h in((3.3,6.0,3.7,6.6,.52,(2.5,.75,2.0)),(.35,6.2,6.0,7.5,.50,(2.6,.8,2.1)),(1.75,4.8,5.4,8.9,.40,(2.1,.7,1.8)),(4.75,5.2,7.2,8.8,.38,(2.2,.7,1.8)),(2.7,3.6,8.2,11.0,.28,(1.9,.7,1.7)),(5.9,3.2,8.8,11.7,.26,(1.9,.7,1.6))):
        s=at_(y0);e=pol(a,q,y);z=.55 if len(L)%2 else -.55;R=limb(k,[s,s.lerp(e,.30)+pol(a+1.57,z)-UP*.25,s.lerp(e,.62)+pol(a+1.57,-z*.7)+UP*.55,e-UP*.35],w,.12,6,m=3);L.append((e,h,a,R))
        f=R[5];g=f+pol(a+(1.1 if z>0 else -1.1),1.7)+UP*1.1;limb(k,[f,f.lerp(g,.5)-UP*.15,g],w*.42,.07,5,m=2)
        tuft(k,e+UP*.1,h,'O',18,1.85,core=.62,low=-.35,mix=('D',.05),sprig=0);tuft(k,g+UP*.1,(1.15,.5,1.0),'O',9,1.45,core=.55,low=-.3,mix=('D',.08),sprig=0)
    e=C[-1];tuft(k,e+UP*.9,(1.7,.75,1.6),'O',16,1.7,core=.6,low=-.3,mix=('D',.05),sprig=0);limb(k,[e-UP*.3,e+UP*.8],.32,.12,5,m=1)
    for i in(0,1):beard(k,L[i][3][3:8],.18,2,(1.7,2.6))
    CROWN[k.n]=[(V((.1,7.4,.1)),V((7.4,4.6,6.6)))];k.done()
# ---------- 2. pohon mati perak: batang pecah, dahan gundul bercabang seperti tanduk ----------
def dead():
    k=K('BogDead',5);r=k.r;C=spline([(0,-.9,0),(-.15,1.0,0),(.55,3.4,.25),(0,5.8,0),(-.15,7.9,.1)],3);wood(k,C,[1.62,1.45,1.24,1.10,1.02,.98,.96,.95,.93,.88,.62,.34,.05][:len(C)],10,True,su=7,ridge=.17);claw(k,5,3.2,.50,.5,1.25,True,.48)
    def horn(P,w,tip=.05,sub=()):   # satu tanduk + anak cabangnya
        R=limb(k,P,w,tip,7 if w>.5 else 5,True,3,8)
        for t,a,l,u in sub:b=R[int(t*(len(R)-1))];e=b+pol(a,l)+UP*u;limb(k,[b,b.lerp(e,.45)-UP*u*.16,e],w*(1-.62*t)*.62,.035,5,True,2,6)
        return R
    A=horn([(.15,4.5,.1),(1.35,7.6,.45),(3.6,10.2,.2),(4.2,13.2,-.5),(5.6,16.4,-.2)],.78,sub=((.30,1.0,2.0,2.2),(.48,6.0,3.0,1.8),(.62,2.4,1.9,3.0),(.80,5.6,1.7,1.6)))
    B=horn([(0,4.4,0),(-1.4,7.0,-.55),(-3.0,8.6,-1.0),(-4.6,11.4,-.4),(-4.3,13.8,.4)],.68,sub=((.28,4.4,2.4,1.4),(.50,2.6,2.8,1.4),(.70,3.9,1.8,2.2),(.84,1.3,1.3,1.8)))
    horn([(.1,4.7,.2),(.1,7.5,1.3),(-.5,9.6,3.0),(.3,11.6,4.0)],.42,sub=((.45,1.0,1.9,1.0),(.70,2.6,1.6,1.7)))
    horn([(.1,4.9,-.2),(.7,8.2,-1.4),(.2,10.4,-3.2),(1.1,12.6,-3.9)],.38,sub=((.42,5.4,1.8,1.5),(.72,4.0,1.5,1.3)))
    horn([(.5,3.2,.3),(1.6,3.7,1.7),(1.9,3.9,2.8)],.36,.04);horn([(.15,3.8,0),(-1.7,4.3,1.0),(-2.4,4.9,1.4)],.34,.05)
    beard(k,A[4:9],.4,2,(2.0,3.1));beard(k,B[4:8],.35,2,(1.7,2.7))
    for x,z,a,h,c in((1.7,1.5,1.25,.60,1.0),(-1.9,.9,1.1,.50,.95),(.2,-2.0,1.2,.55,.9)):cushion(k,x,z,a,h,c,x)
    k.done()
# ---------- 3. pohon kurus tinggi di gundukan gambut: dahan pendek jarang, sebagian gundul ----------
def spar():
    k=K('BogSpar',12);r=k.r;C=spline([(0,-.9,0),(.05,1.6,0),(.35,6,.2),(-.15,11,.25),(.30,16,-.1),(.10,21.4,0)],3);n=len(C)
    wood(k,C,[.80-.72*(i/(n-1))**.85 for i in range(n)],8,su=8,ridge=.07);claw(k,5,2.6,.46,.2,1.55)
    for i in range(19):
        t=i/18;y=4.2+15.6*t;a=.6+i*2.39996+r.uniform(-.25,.25);b=along(C,y);q=(3.5-2.5*t)*r.uniform(.72,1.15);bare=i in(0,1,2,4,7,10);dr=.55-.5*t
        if bare:limb(k,[b,b+pol(a,q*.32)+UP*.10,b+pol(a,q*.62)-UP*.18],.13,.03,4,True,2);continue
        e=b+pol(a,q)-UP*dr;R=limb(k,[b,b+pol(a,q*.5)+UP*.22,e],.17-.08*t,.05,4,m=2)
        s=1.55-.45*t;tuft(k,e+UP*.10,(1.12-.35*t,.46,1.12-.35*t),'O',9,s,core=.55,low=-.45,mix=('D',.20),sprig=3)
        if q>1.7:tuft(k,R[2]+UP*.12,(.62,.32,.62),'O',6,s*.82,core=.5,low=-.3,mix=('D',.18),sprig=2)
        if i in(3,6,9):beard(k,R,.10,2,(1.6,2.5))
    tuft(k,C[-1]-UP*.35,(.52,1.05,.52),'O',9,1.1,core=.5,mix=('D',.18),sprig=2)
    for x,z,a,h,c,R in((.9,.6,1.7,.75,1.4,MOSS),(-1.1,.5,1.45,.62,1.25,RUST),(.1,-1.2,1.5,.58,1.15,MOSS)):cushion(k,x,z,a,h,c,z,R,12)
    CROWN[k.n]=[(V((.1,12.6,0)),V((3.6,9.4,3.6)))];k.done()
# ---------- 4. alang-alang bertongkol ----------
def stalk(k,b,e,w,R=STEM):   # tangkai segitiga sedikit melengkung; penampangnya diputar per tangkai supaya tidak sejajar lembar daun
    m=b.lerp(e,.55)-V((e.x-b.x,0,e.z-b.z))*.10
    for A,B,w0,w1 in((b,m,w,w*.85),(m,e,w*.85,w*.7)):
        x=(B-A).cross(pol(b.x*37+b.z*53)).normalized();y=(B-A).cross(x).normalized();P=lambda c,q,j:c+(x*math.cos(2.094*j)+y*math.sin(2.094*j))*q
        for j in range(3):X=[P(A,w0,j),P(A,w0,j+1),P(B,w1,j+1),P(B,w1,j)];k.face('BogLeaf',X,[at(R,.2,.9),at(R,.5,.9),at(R,.5,.1),at(R,.2,.1)],sum(X,V())/4-(A+B)/2)
    return (e-m).normalized()
def reed():
    k=K('BogReed',63);r=k.r
    for c,n,h,q in((V((0,0,0)),12,4.9,.75),(V((1.9,0,.8)),7,3.9,.5),(V((-1.6,0,1.1)),7,3.5,.5)):blades(k,n,h,REED,1.95,q,.85,c0=c,seed=c.x,var=(.70,1.12))
    for x,z,h,a in((.1,.2,5.9,.4),(-.55,-.35,5.2,3.6),(.65,-.45,5.5,5.4),(1.8,.9,4.6,.7),(2.3,.5,4.1,6.0),(-1.7,1.2,4.3,2.6)):
        b=V((x,-.3,z));e=b+pol(a,h*.12)+UP*h;d=stalk(k,b,e,.055);p=e-d*1.25;tube(k,[p,p+d*.10,p+d*.88,p+d*.98],(.07,.165,.165,.07),7,g='BogLeaf',R=SPIKE,ridge=0)
    k.done()
# ---------- 5. rumput kapas ----------
def cotton():
    k=K('BogCotton',71);r=k.r
    for c,n,h,q in((V((0,0,0)),11,2.3,.55),(V((1.05,0,-.45)),7,1.8,.4),(V((-.9,0,.65)),7,1.7,.4)):blades(k,n,h,SEDGE,1.6,q,1.25,c0=c,seed=c.z,var=(.68,1.12))
    for i in range(16):
        c=(V((0,0,0)),V((1.05,0,-.45)),V((-.9,0,.65)))[(0,0,1,2)[i%4]];a=i*2.39996;q=.25+.95*((i*.618)%1);h=(3.5 if i%4<2 else 2.8)*r.uniform(.80,1.08)-.35*q;b=c+pol(a,q*.25+.16,-.2);e=c+pol(a,q+.10,h);d=stalk(k,b,e,.034);s=r.uniform(.38,.52)
        c_=e-UP*s*.12;R=PUFFS[i%2];k0=len(k.f['BogLeaf']);blob(k,c_,(s*.40,s*.42,s*.40),(R[0]+.034,R[1]-.034,R[2]+.034,R[3]-.034),5,z:=r.uniform(0,6),1,((.55,-.95),(1,-.25),(.88,.45),(.42,.92)),1.2,.08)
        for j in range(4):   # serat yang menjuntai menutupi gumpalan: rapat di atas, membuka di bawah
            a=z+1.5708*j+r.uniform(-.2,.2);o=pol(a);t=pol(a+1.5708);l=s*r.uniform(.95,1.2);m=c_+o*s*(.40+.035*(j%3))-UP*l*.12;u=(UP-o*.42).normalized();w=s*.50;k.face('BogLeaf',[m-t*w+u*l/2,m+t*w+u*l/2,m+t*w-u*l/2,m-t*w-u*l/2],[at(R,*q_) for q_ in((0,.12),(1,.12),(1,1),(0,1))],o+UP*.3)
    k.done()
# ---------- 6. hamparan lumut: bantal rendah hijau & merah karat + semak rawa kecil ----------
def carpet():
    k=K('BogMoss',84);r=k.r;P=[(0,0,1.55,.88,1.3,MOSS),(1.6,.75,1.35,.62,1.15,MOSS),(-1.5,.55,1.3,.62,1.1,MOSS),(.35,-1.45,1.25,.54,1.0,MOSS),(-1.1,-1.15,.95,.52,.8,RUST),(.35,1.65,.85,.50,.75,RUST),(2.75,-.15,.95,.44,.8,MOSS),(1.75,-1.05,.80,.52,.7,RUST),(-2.75,.05,.95,.38,.8,MOSS),(-1.35,1.75,.95,.38,.85,MOSS),(2.0,2.05,.8,.34,.7,MOSS),(-2.5,-1.35,.7,.30,.6,MOSS),(3.45,.85,.55,.25,.5,RUST)]
    for i,(x,z,a,h,c,R) in enumerate(P):cushion(k,x,z,a,h,c,i*.7,R,11)
    for x,z,y,h,s in((.15,.05,.62,1.45,1),(-1.3,.45,.40,1.15,2),(1.75,-.95,.30,1.10,3),(.5,1.6,.35,1.0,4)):blades(k,4,h,HEATH,1.15,.22,.55,2,V((x,y,z)),s,.12,(.8,1.15))
    k.done()
dwarf();dead();spar();reed();cotton();carpet()
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])   # arah cahaya
exec(BS[BS.index('def crown(P)'):BS.index('for o in bpy.data.objects:\n')])
flat=lambda p:(V((p.x,0,p.z)).normalized()+UP*.45).normalized()
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if not o.name.endswith('_BogLeaf'):continue
    if n in CROWN:g_=crown(CROWN[n]);shade(o,lambda p,g_=g_:(pol(math.atan2(p.z,p.x),.35)+UP).normalized() if p.y<.95 else g_(p))
    elif n in('BogReed','BogCotton'):shade(o,lambda p,n=n:(flat(p)+UP*(.6 if n=='BogCotton' and p.y>1.9 else 0)).normalized())
    elif n=='BogDead':shade(o,flat)
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE in('shot','views'):
    exec('if 1:\n'+SRC[SRC.index("    def put("):SRC.index("    put('BogGiant'")])
    def tint(m,c):   # tanah tema: warna rumput dikalikan, seperti SurfaceAppearance.Color di game
        nt=m.node_tree;b=nt.nodes['Principled BSDF'].inputs['Base Color'];s=b.links[0].from_socket;x=nt.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=(*c,1);nt.links.new(s,x.inputs[6]);nt.links.new(x.outputs[2],b)
    tint(MATS['Grass'],(1.05,.62,.62));bpy.context.scene.cycles.transparent_max_bounces=64
    put('BogDead',-19,0,.2);put('BogSpar',0,0,.4);put('BogDwarf',18,0,.1);man(-9,-6);man(8,-6)
    put('BogReed',-8.4,-70);put('BogCotton',-1.6,-70);put('BogMoss',8.4,-70,.3);man(3.2,-68)
    pick=lambda C:[C[int(i)] for i in AV[3].split(',')] if len(AV)>3 else C
    if MODE=='views':shots('view_',pick([((0,10,70),(0,9.5,0),34),((-12,5,-26),(-19,8.5,0),28),((6,6,-24),(0,11.5,0),25),((12,5,-24),(18,6.5,0),30),((18,24,-20),(18,7,0),32),((-8.4,2.8,-79),(-8.4,2.4,-70),32),((-1.6,2.6,-77),(-1.6,1.6,-70),34),((8.4,3.6,-78),(8.4,.5,-70),34),((0,4,-60),(0,1.5,-70),30),((24,3,-10),(18,7,0),22)]),res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
    shots('bog_',[((0,10,-74),(0,10,0),35),((0,5.2,-90),(0,2.2,-70),36)],res=(1100,620),sun=(.75,-.35,3.3))
    # suasana Bog: tanah gambut, genangan dangkal, kabut hijau; susunan contoh, bukan pulau
    for o in list(bpy.context.scene.objects):
        if o.name.startswith('t') and o.type=='MESH' and o.name.split('.')[0]=='t' or o.name.startswith('Cube'):bpy.data.objects.remove(o)
    w=bpy.data.materials.new('Genangan');w.use_nodes=True;b=w.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.030,.036,.026,1);b.inputs['Roughness'].default_value=.10
    rr=random.Random(4)
    for x,z,a,c in((-7,-24,8,3.4),(12,-8,9,4.2),(-20,4,8,4),(4,18,12,5)):
        bpy.ops.mesh.primitive_circle_add(vertices=28,radius=1,fill_type='NGON',location=(x,-z,.05));o=bpy.context.object;o.scale=(a,c,1);o.data.materials.append(w)
        for v in o.data.vertices:v.co*=rr.uniform(.86,1.08)
        for i in range(8):t=i*.785+rr.uniform(-.2,.2);put(rr.choice(('BogMoss','BogReed','BogMoss','BogCotton')),x+math.cos(t)*(a+1.6),z+math.sin(t)*(c+1.6),t*2.3,rr.uniform(.75,1.15))
    for n,x,z,y,s in(('BogDead',-15,-8,.6,1),('BogDwarf',19,-20,2.2,.95),('BogSpar',3,4,1,1),('BogSpar',9,9,2.9,.86),('BogDwarf',-27,16,.2,1.1),('BogSpar',-7,38,.2,1.12),('BogDead',28,24,2.6,.9),('BogDwarf',14,48,3,1),('BogSpar',-32,50,1.5,.95),('BogMoss',-13,-30,1,1.1),('BogCotton',-2,-32,0,1.05),('BogMoss',5,-28,2,1),('BogReed',-19,-24,1,.95),('BogMoss',22,-30,1,1.1)):put(n,x,z,y,s)
    man(1,-12);bpy.ops.mesh.primitive_plane_add(size=900,location=(0,-170,0),rotation=(math.pi/2,0,0));o=bpy.context.object;o.data.materials.append(w);o.visible_shadow=False;FOG=(.40,.50,.42)
    for m in bpy.data.materials:
        if not m.use_nodes or not m.node_tree.nodes.get('Material Output'):continue
        nt=m.node_tree;u=nt.nodes['Material Output'].inputs['Surface']
        if not u.links:continue
        s=u.links[0].from_socket;cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['From Min'].default_value=22;mr.inputs['From Max'].default_value=125;mr.inputs['To Max'].default_value=.96;mr.interpolation_type='SMOOTHSTEP';e=nt.nodes.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOG,1);tr=nt.nodes.new('ShaderNodeBsdfTransparent');mx=nt.nodes.new('ShaderNodeMixShader');a=nt.nodes['Principled BSDF'].inputs['Alpha']
        nt.links.new(cd.outputs['View Distance'],mr.inputs[0]);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(s,mx.inputs[1]);nt.links.new(e.outputs[0],mx.inputs[2])
        if a.links:ma=nt.nodes.new('ShaderNodeMixShader');nt.links.new(a.links[0].from_socket,ma.inputs[0]);nt.links.new(tr.outputs[0],ma.inputs[1]);nt.links.new(mx.outputs[0],ma.inputs[2]);nt.links.new(ma.outputs[0],u)
        else:nt.links.new(mx.outputs[0],u)
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA'):bpy.data.objects.remove(o)
    shots('mood_',[((0,6.5,-52),(0,7.5,0),30)],res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
if MODE=='check':
    for n,q in O.items():
        if len(AV)<4 or n==AV[3]:print(n);zcheck(q,stop=False)
    sys.exit()
for n,q in O.items():print(n);zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():
    for o in q:o.data.name=o.name
export('BogPlants')
