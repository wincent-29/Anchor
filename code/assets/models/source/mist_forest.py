# Set tanaman tema Hutan Berkabut (World_Art_Rules 4): 3 pohon + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python mist_forest.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot]
# Objek: <Nama>_MistBark / <Nama>_MistLeaf. MistLeaf = atlas (mist_forest_tex.py), dua sisi + alpha.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
exec(open(f'{AV[1]}/common.py',encoding='utf8').read())
MODE=AV[2] if len(AV)>2 else ''
MB,ML=mat('MistBark',0),mat('MistLeaf',0);MATS.update(MistBark=MB,MistLeaf=ML)
nt=ML.node_tree;im=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB');gt=nt.nodes.new('ShaderNodeMath');gt.operation='GREATER_THAN';gt.inputs[1].default_value=.5
nt.links.new(im.outputs['Alpha'],gt.inputs[0]);nt.links.new(gt.outputs[0],nt.nodes['Principled BSDF'].inputs['Alpha'])
MAT,FRINGE,FERN,HANG=(.01,.49,.01,.49),(.51,.99,.012,.49),(.012,.238,.51,.99),(.262,.488,.508,.98)      # (u0,u1,v atas,v bawah)
SOLID,MOSS,CAP,STEM=(.505,.745,.505,.745),(.756,.994,.506,.744),(.502,.748,.754,.996),(.756,.994,.756,.994)
UP=V((0,1,0));pol=lambda a,q=1,y=0:V((math.cos(a)*q,y,math.sin(a)*q))
def at(R,s,t):return (R[0]+(R[1]-R[0])*s,1-(R[2]+(R[3]-R[2])*t))
def card(k,c,right,up,w,h,R,out,flip=False):   # lembar datar; c = tengah tepi atas bila R menggantung, selain itu pusat
    a,b=right.normalized()*w/2,up.normalized()*h/2;f=(lambda s:1-s) if flip else (lambda s:s)
    k.face('MistLeaf',[c-a+b,c+a+b,c+a-b,c-a-b],[at(R,f(0),0),at(R,f(1),0),at(R,f(1),1),at(R,f(0),1)],out)
def tube(k,C,rad,n=8,su=7,g='MistBark',R=None,ridge=.08,cap=True):   # batang/dahan/akar; R = bagian atlas bila bukan kulit kayu
    rings=[];v=0;ph=k.r.uniform(0,6);C=[V(c) for c in C];side=None
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();side=(d.cross(UP if abs(d.y)<.95 else V((1,0,0))) if side is None else side-d*side.dot(d)).normalized();b=side.cross(d);v+=(c-C[i-1]).length if i else 0
        rings.append(([c+(side*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+ridge*math.cos(3*2*math.pi*q/n+ph)) for q in range(n)],v))
    turns=max(1,round(2*math.pi*max(rad)/su*2)/2)
    for i,((A,a),(B,c)) in enumerate(zip(rings,rings[1:])):
        m=(C[i]+C[i+1])/2
        for q in range(n):
            j=(q+1)%n;P=[A[q],A[j],B[j],B[q]];u=[(q/n*turns,a/su),((q+1)/n*turns,a/su),((q+1)/n*turns,c/su),(q/n*turns,c/su)]
            if R:u=[at(R,s,t) for s,t in((q/n,i/(len(C)-1)),((q+1)/n,i/(len(C)-1)),((q+1)/n,(i+1)/(len(C)-1)),(q/n,(i+1)/(len(C)-1)))]
            k.face(g,P,u,sum(P,V())/4-m,True)
    if cap:
        e=rings[-1][0];k.face(g,e,[(p.x/su,p.z/su) for p in e] if not R else [at(R,.5,.5)]*n,C[-1]-C[-2])
def blob(k,c,h,R,seg=16,yaw=0,pw=.42,prof=((.80,-1),(1,-.55),(1.02,.35),(.82,1)),su=5.,wob=.05):   # massa agak kotak (superelips) berisi bagian atlas padat
    ph=[k.r.uniform(0,6) for _ in range(2)];M=Matrix.Rotation(yaw,3,'Y');rows=[]
    def pt(a,s,y):
        x,z=math.cos(a),math.sin(a);q=s*(1+wob*math.sin(3*a+ph[0])+wob*.7*math.sin(5*a+ph[1]+y));return c+M@V((math.copysign(abs(x)**pw,x)*h[0]*q,y*h[1],math.copysign(abs(z)**pw,z)*h[2]*q))
    A=[2*math.pi*(i+.5)/seg for i in range(seg)]
    for s,y in prof:rows.append([pt(a,s,y) for a in A])
    def uv(P):
        n=max(((P[1]-P[0]).length,(P[2]-P[1]).length,.01));l=min(1,n/su);s,t=k.r.uniform(0,1-l),k.r.uniform(0,1-l);return s,t,l
    for A_,B in zip(rows,rows[1:]):
        for i in range(seg):
            j=(i+1)%seg;P=[A_[i],A_[j],B[j],B[i]];s,t,l=uv(P);k.face('MistLeaf',P,[at(R,s,t+l),at(R,s+l,t+l),at(R,s+l,t),at(R,s,t)],sum(P,V())/4-c,True)
    for row,y in((rows[0],-1),(rows[-1],1)):
        m=sum(row,V())/seg+V((0,.12*y*h[1],0))
        for i in range(seg):
            P=[row[i],row[(i+1)%seg],m];s,t=k.r.uniform(0,.4),k.r.uniform(0,.4);k.face('MistLeaf',P,[at(R,s,t),at(R,s+.55,t),at(R,s+.3,t+.55)],V((0,y,0)),True)
    return pt
PUFF={}   # pusat & ukuran tiap tajuk: arah cahaya daun mengikuti bentuk tajuknya, bukan arah lembarannya
def canopy(k,c,h,yaw,fringe=.62):   # satu lapis tajuk: inti padat + lembar daun di sisi, atas, dan rumbai di bibir bawah
    r=k.r;c=V(c);PUFF.setdefault(k.n,[]).append((c,h));pt=blob(k,c,h,SOLID,18,yaw,.32);per=4*(h[0]+h[2])*.9;n=max(8,round(per/3.1))
    def frame(a,y,s=1.0):
        p,q=pt(a,s,y),pt(a+.12,s,y);t=(q-p).normalized();o=t.cross(UP);o=o if o.dot(p-c)>0 else -o;return p,t,V((o.x,0,o.z)).normalized()
    for row,(y,s) in enumerate(((-.45,1.0),(.10,.99))):
        for i in range(n):
            a=2*math.pi*(i+row*.5+r.uniform(-.18,.18))/n;p,t,o=frame(a,y,s);w=r.uniform(3.4,4.3);tl=r.uniform(.10,.30)*(1 if row else -.5)
            card(k,p+o*r.uniform(.25,.55),t+UP*r.uniform(-.22,.22),UP+o*-tl,w,min(w*.86,h[1]*1.7),MAT,o+UP*.2,r.random()<.5)
    for i in range(n):
        a=2*math.pi*(i+r.uniform(-.2,.2))/n;p,t,o=frame(a,-.8,.95);L=r.uniform(2.2,3.3)
        if r.random()<fringe:card(k,p+o*.2-UP*L*.18,t,UP-o*.10,4.2,L,FRINGE,o,r.random()<.5)
    gx,gz=max(2,round(h[0]*2/4.2)),max(2,round(h[2]*2/4.2));M=Matrix.Rotation(yaw,3,'Y')
    for i in range(gx):
        for j in range(gz):
            q=V((((i+.5)/gx*2-1)*h[0]*.62+r.uniform(-.5,.5),h[1]+r.uniform(.24,.28)+.13*((i+j)%2),((j+.5)/gz*2-1)*h[2]*.62+r.uniform(-.5,.5)));a=r.uniform(0,6.3);d=pol(a);n_=(UP+pol(r.uniform(0,6.3),r.uniform(.03,.12))).normalized();e=n_.cross(d).normalized();card(k,c+M@q,e,n_.cross(e),5.2,5.2,MAT,UP)
def moss(k,C,rad,n,L=(3,5.5)):   # lumut menggantung dari bawah dahan
    for i in range(n):
        t=(i+.5)/n*(len(C)-1);j=min(int(t),len(C)-2);p=V(C[j]).lerp(V(C[j+1]),t-j);d=(V(C[j+1])-V(C[j]));d.y=0;d=(d if d.length>.1 else pol(k.r.uniform(0,6))).normalized();l=k.r.uniform(*L);card(k,p-UP*(l/2+rad*.4)+d.cross(UP)*(i%3-1)*.17,d,UP,min(2.6,l*.62),l,HANG,d.cross(UP),k.r.random()<.5)
def cap_(k,c,rr,hh,tilt=0,ta=0,seg=12):   # topi jamur + bilah di bawahnya
    M=Matrix.Rotation(tilt,3,pol(ta));P=((0,hh),(.38,hh*.93),(.72,hh*.66),(.94,hh*.28),(1,0),(.90,-hh*.10));rows=[[V(c)+M@pol(2*math.pi*i/seg,q*rr,y) for i in range(seg)] for q,y in P[1:]];top=V(c)+M@V((0,hh,0))
    def u(q,i):return at(CAP,.5+.48*q*math.cos(2*math.pi*i/seg),.5+.48*q*math.sin(2*math.pi*i/seg))
    for i in range(seg):
        k.face('MistLeaf',[top,rows[0][i],rows[0][(i+1)%seg]],[u(0,0),u(.38,i),u(.38,i+1)],M@UP,True)
        for q in range(len(rows)-1):
            A,B=rows[q],rows[q+1];X=[A[i],A[(i+1)%seg],B[(i+1)%seg],B[i]];k.face('MistLeaf',X,[u(P[q+1][0],i),u(P[q+1][0],i+1),u(min(P[q+2][0],1),i+1),u(min(P[q+2][0],1),i)],sum(X,V())/4-V(c)+M@V((0,hh*.1,0)),True)
        B=rows[-1];m=V(c)+M@V((0,hh*.18,0));k.face('MistLeaf',[B[i],B[(i+1)%seg],m],[at(STEM,i/seg,0),at(STEM,(i+1)/seg,0),at(STEM,(i+.5)/seg,1)],-(M@UP))
# ---------- 1. pohon raksasa bertajuk kotak berlapis ----------
def giant():
    k=K('MistGiant',3);r=k.r;N=18;H=25;lean=lambda y:V((.9*math.sin(y*.11),y,.7*math.sin(y*.09+1)));ph=r.uniform(0,6);rows=[]
    ys=[-.8,.5,1.8,3.4,5.6,9,13,17,21,H]
    def rad(a,y):b=max(0,math.cos(5*a+ph))**1.6;return 2.05-.045*y+.10*math.sin(9*a+ph)+(.35+3.1*b)*math.exp(-max(y+.4,0)/2.3)
    for y in ys:rows.append([lean(y)+pol(2*math.pi*i/N,rad(2*math.pi*i/N,y)) for i in range(N)])
    for q,(A,B) in enumerate(zip(rows,rows[1:])):
        for i in range(N):
            j=(i+1)%N;P=[A[i],A[j],B[j],B[i]];k.face('MistBark',P,[(i/N*2,ys[q]/7),((i+1)/N*2,ys[q]/7),((i+1)/N*2,ys[q+1]/7),(i/N*2,ys[q+1]/7)],sum(P,V())/4-lean((ys[q]+ys[q+1])/2),True)
    L=(((-6.4,14.2,1.6),(5.0,1.5,4.4),.25),((6.2,18.8,-1.8),(5.6,1.6,4.8),-.3),((-3.4,23.8,-1.2),(6.6,1.9,5.6),.12),((2.2,29.6,.8),(5.0,1.7,4.6),.5))
    for (c,h,y) in L[:2]:
        a=lean(c[1]-5);b=V(c);tube(k,[a,a.lerp(b,.45)+V((0,-.5,0)),a.lerp(b,.85)-V((0,.6,0)),b],(1.05,.85,.62,.4),8)
    tube(k,[lean(20),V((1.6,25,.8)),V((2.2,29,.8))],(1.4,.9,.5),8)
    for c,h,y in L:canopy(k,c,h,y)
    moss(k,[lean(10)+V((-1.6,0,.6)),V((-6.2,12.9,1.6)),V((-9.5,13,2.4))],.5,3,(3.5,6));k.done()
# ---------- 2. pohon miring di atas akar tinggi ----------
def stilt():
    k=K('MistStilt',11);r=k.r;C=[(0,4.6,0),(.9,8.2,.2),(2.7,12,.5),(5.3,15.6,.5),(7.6,18.6,.1)];tube(k,C,(1.75,1.5,1.3,1.1,.8),10)
    for i,(a,q) in enumerate(((.3,3.4),(1.5,4.4),(2.6,5.4),(3.6,5.6),(4.7,4.4),(5.6,3.6))):   # akar lengkung; sisi berlawanan condongnya lebih jauh
        a+=r.uniform(-.15,.15);tube(k,[V((0,6.3-.2*(i%3),0))+pol(a,.5),pol(a,q*.42,5.0+.4*(i%2)),pol(a+.08,q*.80,2.7),pol(a+.12,q,.2),pol(a+.12,q*1.08,-1)],(.85,.70,.55,.52,.45),7,cap=False)
    B=[V(C[2]),V((.2,14.8,-1.8)),V((-2.6,16.4,-3.0))];tube(k,B,(.85,.62,.4),7);B2=[V(C[3]),V((6.4,16.2,3.0)),V((7.6,17.0,5.2))];tube(k,B2,(.7,.5,.35),7)
    canopy(k,(8.0,20.4,-.8),(5.6,1.6,4.6),.35);canopy(k,(-3.4,17.2,-3.2),(3.8,1.25,3.3),-.2);canopy(k,(7.6,16.6,5.8),(3.0,1.1,2.7),.6)
    moss(k,[C[2],C[3],C[4]],1.0,4,(3.5,6.5));moss(k,B,.6,2,(3,4.5));k.done()
# ---------- 3. pohon mati berlumut ----------
def snag():
    k=K('MistSnag',21);r=k.r;C=[(0,-.8,0),(.1,1.2,0),(-.2,5,.2),(.5,10,-.1),(.1,14.5,-.4),(.9,19,-.2),(1.2,22.4,0)];tube(k,C,(2.7,1.75,1.4,1.25,1.0,.62,.12),10,ridge=.12)
    for i in range(5):a=2*math.pi*i/5+.4;tube(k,[pol(a,.7,1.7),pol(a,2.0,.75),pol(a+.15,3.7,.1),pol(a+.2,4.6,-.7)],(.75,.6,.4,.25),6,cap=False)
    D=(([(.4,9,0),(3.0,11.2,1.2),(5.4,11.6,1.6),(7.4,13.8,1.2)],.72,5),([(0,12.6,-.3),(-2.6,15.0,-1.4),(-5.4,15.4,-1.7),(-7.0,17.6,-1.2)],.66,5),([(.4,16,-.3),(1.8,18,-2.4),(2.0,18.6,-4.6)],.45,3),([(-.1,6.6,.2),(-1.9,7.6,1.7),(-3.0,7.5,2.7)],.5,2))
    for P,w,n in D:
        tube(k,P,[w*(1-.72*i/(len(P)-1)) for i in range(len(P))],7);moss(k,P[1:],w*.6,n,(3.2,6.2))
    for P,w in(([(5.4,11.6,1.6),(6.6,11.4,3.2),(7.6,12.4,4.2)],.32),([(-5.4,15.4,-1.7),(-6.4,14.8,-3.4)],.3),([(3.0,11.2,1.2),(3.4,13.4,.4),(4.2,15.0,.4)],.34)):tube(k,P,[w*(1-.7*i/(len(P)-1)) for i in range(len(P))],6)
    for y,a,q in((3.4,.6,1.25),(4.7,1.1,1.05),(6.0,.4,.85),(8.2,3.6,.95)):cap_(k,V((.05,y,.1))+pol(a,1.35),q,.38,seg=9)   # jamur papan
    k.done()
# ---------- 4. pakis besar ----------
def fern():
    k=K('MistFern',31);r=k.r
    for i in range(17):
        inn=i%3==0;a=2.4*i+r.uniform(-.2,.2);L=r.uniform(4.6,5.8)*(.72 if inn else 1);e=r.uniform(1.25,1.45) if inn else r.uniform(.70,1.05);w=r.uniform(.70,.88);p=pol(a,.12,-.1);t=V((-math.sin(a),0,math.cos(a)));S=6;rows=[]
        for j in range(S+1):
            rows.append(p.copy());p=p+(pol(a)*math.cos(e)+UP*math.sin(e))*L/S;e-=.30 if inn else .40
        for j in range(S):
            for sg in(-1,1):   # dua belah daun membentuk huruf V
                P=[rows[j],rows[j+1],rows[j+1]+t*w*sg+UP*.22*w,rows[j]+t*w*sg+UP*.22*w];k.face('MistLeaf',P,[at(FERN,.5,1-j/S),at(FERN,.5,1-(j+1)/S),at(FERN,.5+.5*sg,1-(j+1)/S),at(FERN,.5+.5*sg,1-j/S)],UP-pol(a)*.4)
    for i in range(3):   # pucuk yang masih menggulung
        a=1.7*i+.5;q=pol(a,.3);h=r.uniform(1.8,2.6);P=[q,q+UP*h*.6+pol(a,.15),q+UP*h+pol(a,.35)]+[q+UP*(h+.10+.30*math.sin(b))+pol(a,.62-.30*math.cos(b)) for b in(.6,1.3,2.0,2.7,3.4,4.1,4.8,5.5)];tube(k,P,(.08,.075,.07,.07,.068,.065,.06,.06,.055,.05,.04),5,g='MistLeaf',R=MOSS,ridge=0)
    k.done()
# ---------- 5. rumpun jamur ----------
def mushroom():
    k=K('MistMushroom',41)
    for x,z,h,q,t,a in((0,0,3.3,1.75,.12,.6),(1.75,.75,2.0,1.15,.2,.4),(-1.45,.95,1.45,.9,.22,2.4),(-.55,-1.5,1.05,.68,.18,4.4),(1.2,-1.25,.7,.46,.1,5.4)):
        d=pol(a,h*t*.6);b=V((x,-.2,z));tube(k,[b,b+V((0,h*.2,0)),b+d*.4+V((0,h*.6,0)),b+d+V((0,h+.1,0))],(q*.36,q*.25,q*.20,q*.23),8,g='MistLeaf',R=STEM,ridge=.03,cap=False);cap_(k,b+d+V((0,h,0)),q,q*.62,t,a+math.pi/2)
    k.done()
# ---------- 6. gundukan lumut ----------
def mound():
    k=K('MistMoss',51);r=k.r
    for x,z,a,h,c,y in((0,0,2.2,.95,1.7,.3),(2.0,.9,1.3,.60,1.2,.9),(-1.5,1.4,1.2,.52,1.1,-.4),(.4,-1.5,1.0,.42,.9,.2)):blob(k,V((x,h*.25,z)),(a,h,c),MOSS,12,y,.85,((.96,-1),(1.04,-.2),(.88,.55),(.48,.95)),3.2,.06)
    for i in range(16):   # tunas kecil di sela lumut
        a=r.uniform(0,6.3);p=pol(a,r.uniform(.6,2.3));L=r.uniform(1.2,1.9);t=V((-math.sin(a),0,math.cos(a)));o=(pol(a,.55)+UP).normalized();c=p+V((0,.55+L*.32,0));k.face('MistLeaf',[c-t*.38-o*L/2,c+t*.38-o*L/2,c+t*.38+o*L/2,c-t*.38+o*L/2],[at(FERN,0,1),at(FERN,1,1),at(FERN,1,0),at(FERN,0,0)],pol(a)*-.5+UP)
    k.done()
giant();stilt();snag();fern();mushroom();mound()
def shade(o,f):   # normal buatan: tajuk terbaca sebagai satu massa yang terang di atas
    me=o.data;N_=[f(V((v.co.x,v.co.z,-v.co.y))) for v in me.vertices];me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices([(n.x,-n.z,n.y) for n in N_])
def puffs(P):
    def f(p):
        c,h=min(P,key=lambda q:sum(((p[i]-q[0][i])/(q[1][i]+(1.5 if i==1 else 0)))**2 for i in range(3)));return (V([(p[i]-c[i])/(h[i]+.6)**1.2 for i in range(3)])+UP*.35).normalized()
    return f
for o in bpy.data.objects:
    if o.name=='MistSnag_MistLeaf':shade(o,lambda p:(V((p.x,0,p.z)).normalized()+UP*.6).normalized())
    elif o.name=='MistFern_MistLeaf':shade(o,lambda p:(V((p.x,0,p.z))*.12+UP).normalized())
    elif o.name.endswith('_MistLeaf') and o.name.split('_')[0] in PUFF:shade(o,puffs(PUFF[o.name.split('_')[0]]))
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE=='shot':
    def put(n,x,z,yaw=0,s=1):
        for o in O[n]:
            c=bpy.data.objects.new('t',o.data);bpy.context.scene.collection.objects.link(c);c.matrix_world=Matrix.Translation((x,-z,0))@Matrix.Rotation(yaw,4,'Z')@Matrix.Scale(s,4)
    for q in O.values():
        for o in q:o.hide_render=True
    g=K('Tanah',1);g.face('Grass',[V((-400,0,-400)),V((400,0,-400)),V((400,0,400)),V((-400,0,400))],[(0,0),(57,0),(57,57),(0,57)],UP);g.done()
    def man(x,z):   # pembanding: karakter 5 stud
        m=bpy.data.materials.new('org');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.75,.35,.12,1)
        for sx,sy,sz,cy in((2,2,1,3),(2,2,1,1),(1.2,1.2,1.2,4.6)):bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-z,cy));o=bpy.context.object;o.scale=(sx,sz,sy);o.data.materials.append(m)
    put('MistGiant',-27,0,.3);put('MistStilt',-2,0,.0);put('MistSnag',25,0,.2);man(-14,-5);man(12,-5)
    put('MistFern',-8.5,-70);put('MistMushroom',.5,-70);put('MistMoss',8.5,-70);man(4.6,-68)
    shots('mist_',[((0,13,-78),(0,15.5,0),32),((0,7,-95),(0,1.6,-70),36),((-14,6,-40),(-20,17,0),26)],res=(1100,620));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
for q in O.values():zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():   # satu kit; belum dipasang di game
    for o in q:o.data.name=o.name
export('MistForest')
