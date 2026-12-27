# Tunggul pinus (tema Pine Forest): PineStump = ditebang (bidang gergaji + takik), PineStumpOld = patah & lapuk. Pangkal di (0,0,0).
# Jalankan seperti pine_forest.py: blender --background --python pine_stump.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|check]
# Tekstur & alat dipinjam dari pine_forest.py; di Studio memakai SurfaceAppearance milik PineLog (tanpa unggah tekstur baru).
import sys; AV=sys.argv[sys.argv.index('--')+1:]
PF=open(f'{AV[1]}/pine_forest.py',encoding='utf8').read();exec(PF.split('\ntall();twin()')[0])
def stump(name,seed,N,R0,top,LB,moss,tufts,rot):
    """top(a) = tinggi tepi atas di sudut a; LB = akar (sudut, kekuatan); rot = dalamnya lubang lapuk (0 = bidang gergaji rata)."""
    k=K(name,seed);r=k.r;A=[2*math.pi*(i+.5)/N for i in range(N)];lb=lambda a:max(q*max(0,math.cos((a-p+math.pi)%(2*math.pi)-math.pi))**7 for p,q in LB)
    rad=lambda a,y:R0*(1+.05*math.sin(2*a+seed)+.03*math.sin(5*a+y))-.07*y+math.exp(-max(0,y+.1)/.62)*(.12+.85*lb(a))
    F=(0,.10,.24,.46,.74,1);rows=[[pol(a,rad(a,y),y) for a in A for y in [-.55+(top(a)+.55)*f]] for f in F]
    for q,(P0,P1) in enumerate(zip(rows,rows[1:])):
        for i in range(N):j=(i+1)%N;G=[P0[i],P0[j],P1[j],P1[i]];k.face('PineBark',G,[(i/N*2,P0[i].y/7),((i+1)/N*2,P0[j].y/7),((i+1)/N*2,P1[j].y/7),(i/N*2,P1[i].y/7)],pol((A[i]+A[j]+(6.2832 if j==0 else 0))/2)+UP*.2,True)
    e=rows[-1];cu=lambda i,q:at(CUT,.5+.49*q*math.cos(A[i%N]),.5+.49*q*math.sin(A[i%N]))
    IN=[V((p.x*.86,p.y-(.05 if not rot else .30+.25*r.random()),p.z*.86)) for p in e]   # kulit sedikit lebih tinggi daripada kayunya
    LOW=min(p.y for p in IN)-rot;C2=[V((p.x*.52,(p.y if not rot else LOW+.25*r.random()),p.z*.52)) for p in IN];m=sum(C2,V())/N-UP*(.12 if rot else 0)
    for i in range(N):
        j=(i+1)%N;k.face('PineBark',[e[i],e[j],IN[j],IN[i]],[(i/N*2,.0),((i+1)/N*2,.0),((i+1)/N*2,.06),(i/N*2,.06)],UP-pol(A[i])*.4,True)
        g=(lambda i,q:at(TWIG,.5+.5*math.cos(A[i%N])*q,.5+.4*math.sin(A[i%N])*q)) if rot else cu
        k.face('PineLeaf',[IN[i],IN[j],C2[j],C2[i]],[cu(i,1),cu(j,1),cu(j,.55),cu(i,.55)],UP-pol(A[i])*(.9 if rot else 0));k.face('PineLeaf',[C2[i],C2[j],m],[g(i,.55),g(j,.55),g(i,0)],UP)
    for p,q in LB:   # punggung akar menjalar lalu masuk tanah
        s=r.choice((-1,1));b=R0+.62*q;w=.42*q;L=1.7*q*r.uniform(.85,1.2);tube(k,[pol(p,b*.62,.62*q),pol(p,b*.98,.22*q),pol(p+.10*s,b+L*.40,.10),pol(p+.22*s,b+L*.72,-.05),pol(p+.30*s,b+L,-.55)],(w*1.05,w,w*.72,w*.5,w*.26),7,cap=False)
    prof=((.9,-1),(1,-.2),(.86,.5),(.45,.95))
    for a,y,h,o in moss:c=pol(a,rad(a,y)-o,y);blob(k,c,h,MOSS,11,-a+1.57,.9,prof,2.4,.10)
    for a,d,n in tufts:
        for i in range(n):b=2*math.pi*i/n+a;h=1.25*r.uniform(.8,1.15);p=pol(a,d,-.12)+pol(b,.12);bough(k,[p,p+pol(b,h*.16)+UP*h*.55,p+pol(b,h*.5)+UP*h*.95],h*.5,pol(b+math.pi/2),.22,GRASS,pol(b),.105)
    k.done()
cd=lambda a,b:math.cos(a-b)
stump('PineStump',71,26,1.42,lambda a:2.35+.10*cd(a,.6)-.42*(1 if cd(a,2.4)>.35 else 0)+(.16 if .12<cd(a,2.4)<.35 else 0),[(.2,1.),(1.5,.8),(2.7,1.1),(3.9,.85),(5.1,1.05)],((4.5,.24,(.78,.26,.52),.02),(1.0,.30,(.70,.30,.50),.05)),((3.3,2.3,4),(.85,2.2,3)),0)
J=(.2,.9,1.7,1.1,.4,.1,.6,1.3,2.1,1.5,.7,.2,.0,.4,.9,.5,.1,.3,1.0,1.6,.8,.3,.1,.5)
stump('PineStumpOld',83,24,1.55,lambda a:1.75+J[int(a/(2*math.pi)*24)%24]*.95,[(.6,1.05),(1.9,.85),(3.0,.95),(4.3,1.1),(5.5,.8)],((2.6,.30,(.74,.30,.46),.04),(5.0,.42,(.80,.34,.52),.05),(.05,.22,(.60,.24,.44),.03)),((1.25,2.35,4),(3.7,2.3,4),(5.0,2.5,3)),.55)
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE=='shot':
    exec('if 1:\n'+SRC[SRC.index("    def put("):SRC.index("    put('PineGiant'")]);bpy.context.scene.cycles.transparent_max_bounces=64
    put('PineStump',-3.6,0,.2);put('PineStumpOld',3.4,0,.1);man(0,3.5)
    shots('stump_',[((0,5,-13),(0,1.2,0),40),((-7.5,5.5,-5),(-3.4,1.1,0),36),((7.5,3.6,-6),(3.4,1.5,0),36),((-3.6,3.6,9),(0,1.2,0),40)],res=(900,560),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
for n,q in O.items():print(n);zcheck(q,stop=MODE!='check')
if MODE=='check':sys.exit()
for n,q in O.items():
    for o in q:o.data.name=o.name
export('PineStump')
