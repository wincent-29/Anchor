# Set tanaman tema Hutan Redwood (World_Art_Rules 4): 3 pohon + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python redwood_forest.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot|check]
# Objek: <Nama>_RedwoodBark / <Nama>_RedwoodLeaf. Alat (batang, lapisan dahan, semak) dipinjam dari mist_forest.py & pine_forest.py.
# Pohonnya dibentuk kecil lalu dibesarkan (BIG); tebal x tinggi ukuran 1: Giant 25 x 240, Tall 15 x 165, Young 6,5 x 72 stud
# = KIND di tools/island_timberfall_chute.py. Game tidak punya angin: semua batang tegak.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
rd=lambda n:open(f'{AV[1]}/{n}.py',encoding='utf8').read()
PF=rd('pine_forest').replace('Pine','Redwood');SRC=rd('mist_forest').replace('Mist','Redwood')
exec(PF[PF.index("exec(SRC.split"):PF.index('# ---------- 1. pinus')])
MOSS=BLEAF;FERN=(.004,.246,.503,.997);CLOVER=(.252,.498,.752,.998);BIG={}
def trunk(k,H,R,lobes,flare,su,top=.05,rows=(-.012,.0,.012,.03,.055,.09,.15,.25,.38,.52,.68,.84,1),n=24,lean=.0):
    # batang lurus: pangkal melebar berpunggung-punggung, alurnya memudar ke atas
    r=k.r;ph=r.uniform(0,6);A=[2*math.pi*i/n for i in range(n)];L=[(2*math.pi*(i+r.uniform(-.22,.22))/lobes+ph,r.uniform(.65,1.25)) for i in range(lobes)];X=[]
    def rad(a,t):
        lobe=max(q*max(0,math.cos((a-p+math.pi)%(2*math.pi)-math.pi))**9 for p,q in L);f=math.exp(-max(t,0)/.034)
        return R*(1-(1-top)*max(t,0)**1.3)*(1+.055*math.cos(7*a+ph)+.022*math.sin(5*a+ph*2))+R*f*(.12+flare*lobe)+R*.10*math.exp(-max(t,0)/.10)
    ax=lambda t:V((lean*math.sin(t*4),t*H,lean*math.cos(t*3.2)-lean))
    for t in rows:X.append([ax(t)+pol(a,rad(a,t)) for a in A])
    turns=max(1,round(2*math.pi*R/su))
    for (P,t0),(Q_,t1) in zip(zip(X,rows),list(zip(X,rows))[1:]):
        for i in range(n):
            j=(i+1)%n;F=[P[i],P[j],Q_[j],Q_[i]];k.face('RedwoodBark',F,[(i/n*turns,t0*H/su),((i+1)/n*turns,t0*H/su),((i+1)/n*turns,t1*H/su),(i/n*turns,t1*H/su)],sum(F,V())/4-ax((t0+t1)/2),True)
    return lambda y:ax(y/H)
def spire(k,ax,T,limb,spin=2.4,mix=.4,under=True):   # tajuk redwood: lapisan dahan mendatar yang tak seragam, renggang, menyempit ke pucuk
    r=k.r
    for i,(y,R,h,d,n) in enumerate(T):
        s=R*r.uniform(.05,.16);tier(k,ax(y)+pol(i*spin,s),lambda a,R=R,i=i:R*(1+.20*math.cos(a-i*spin)),h*1.75,d*1.5,n+1,r.uniform(0,6),.18,.60,limb=limb*(1-i/len(T)),vary=.20,mix=mix,reach=1.06,tuft=0,core=.84,under=under and i<2,root=ax(y-R*.22))
def giant():
    k=K('RedwoodGiant',20);BIG[k.n]=6.;H=40;ax=trunk(k,H,1.98,7,.62,2.9,lean=.10,n=36)
    T=((19.6,4.3,1.3,1.1,6),(21.6,5.9,1.4,1.2,7),(23.7,5.1,1.4,1.2,7),(25.7,5.6,1.4,1.1,7),(27.8,4.5,1.35,1.05,6),(29.8,4.8,1.3,1.0,6),(31.9,3.7,1.25,.95,6),(33.9,3.4,1.2,.85,5),(35.8,2.4,1.1,.8,5),(37.7,1.6,1.0,.7,4));spire(k,ax,T,.34)
    crown(k,ax(39.2),1.9,4,.48,.22)
    for y,a,L in((11.4,.6,1.9),(13.6,3.9,2.6),(15.4,2.2,2.2),(17.0,5.2,2.8)):stub(k,ax(y)+pol(a,1.62-.03*y),a,L,.23,.05)
    for y,a,R in((17.4,1.1,1.9),(16.1,4.3,1.6)):   # gumpal rendah di dahan samping
        p=ax(y)+pol(a,1.3);q=ax(y)+pol(a,3.5)+UP*.5;tube(k,[p,p.lerp(q,.5)-UP*.1,q],(.26,.2,.12),6,cap=False);tier(k,q,R,.8,.45,5,a,.2,.72,vary=.18,mix=.5,core=.66)
    k.done()
def tall():
    k=K('RedwoodTall',29);BIG[k.n]=4.;H=41.25;ax=trunk(k,H,1.80,6,.55,3.4,lean=.06,n=26,rows=(-.012,.0,.014,.035,.07,.14,.27,.42,.58,.76,.92,1))
    T=((17.4,3.9,1.2,1.0,6),(20.0,5.0,1.4,1.2,7),(22.8,4.8,1.4,1.15,7),(25.6,4.4,1.35,1.05,7),(28.4,3.9,1.3,1.0,6),(31.2,3.3,1.2,.9,6),(34.0,2.6,1.1,.8,6),(36.8,1.9,1.0,.7,5),(39.0,1.2,.85,.5,5));spire(k,ax,T,.28,2.1)
    crown(k,ax(40.2),1.8,4,.46,.2)
    for y,a,L in((9.4,2.6,1.6),(12.2,5.5,2.2),(14.6,.9,2.4)):stub(k,ax(y)+pol(a,1.35),a,L,.20,.05)
    k.done()
def young():
    k=K('RedwoodYoung',44);BIG[k.n]=2.2;H=32.7;ax=trunk(k,H,1.36,5,.34,3.6,lean=.05,n=12,rows=(-.02,.0,.03,.08,.22,.45,.72,1))
    T=((7.4,4.3,1.2,1.0,6),(10.4,5.0,1.35,1.15,7),(13.4,4.6,1.3,1.1,7),(16.4,4.1,1.25,1.05,6),(19.4,3.5,1.2,.95,6),(22.4,2.9,1.1,.85,6),(25.4,2.2,1.0,.75,5),(28.2,1.6,.95,.65,5),(30.6,1.05,.8,.5,5));spire(k,ax,T,.20,1.9,.3)
    crown(k,ax(31.6),1.9,4,.44,.2);k.done()
def sorrel():   # hamparan semanggi: tikar rendah bertumpuk, sedikit miring
    k=K('RedwoodSorrel',61);r=k.r
    for i,(x,z,s) in enumerate(((0,0,3.6),(1.9,.7,2.9),(-1.5,1.3,3.0),(-.5,-1.8,3.0),(1.5,-1.3,2.4))):
        y=.20+.11*i;a=r.uniform(0,6.28);u=pol(a)+UP*r.uniform(-.09,.09);w=pol(a+math.pi/2)+UP*r.uniform(-.09,.09);card(k,V((x,y,z)),u,w,s,s,CLOVER,UP)
    k.done()
giant();tall();young()
exec(SRC[SRC.index('# ---------- 4. pakis besar'):SRC.index('# ---------- 5.')].replace('range(3)','range(0)').replace('range(17)','range(20)').replace('w=r.uniform(.70,.88)','w=r.uniform(.62,.78)'));fern()
exec(PF[PF.index('# ---------- 4. semak beri'):PF.index('# ---------- 5.')].replace('RedwoodBerry','RedwoodHuckle'));berry();sorrel()
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])
exec(PF[PF.index('def layers(P)'):PF.index('for o in bpy.data.objects:\n')])
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if o.name.endswith('Leaf'):
        if n in PUFF:g_=puffs(PUFF[n]);shade(o,lambda p:(lambda q:(V((q.x,0,q.z))+UP*max(.35,q.y*.8)).normalized())(g_(p)))
        elif n in LIT:shade(o,layers(LIT[n]))
        else:shade(o,lambda p:(V((p.x,0,p.z))*.10+UP).normalized())
    if n in BIG:o.data.transform(Matrix.Scale(BIG[n],4))
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q])
for n,q in i_.items():print('UKURAN',n,q['size'],q['center'])
if MODE=='shot':
    S0=SRC[SRC.index("    def put("):SRC.index("    put('RedwoodGiant'")];exec('if 1:\n'+S0);bpy.context.scene.cycles.transparent_max_bounces=64
    put('RedwoodGiant',-60,0,.3);put('RedwoodTall',10,0);put('RedwoodYoung',52,0);man(-36,-14);man(30,-8);man(62,-10)
    put('RedwoodFern',-9,-120,.4);put('RedwoodHuckle',0,-120);put('RedwoodSorrel',8,-120);man(4,-117)
    shots('redwood_',[((0,90,-420),(0,122,0),42),((0,6,-145),(0,1.8,-120),40),((-30,6,-60),(-58,20,0),24),((-20,5,-40),(-55,150,0),20)],res=(900,760),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
for n,q in O.items():print(n);zcheck(q,stop=MODE!='check')
if MODE=='check':sys.exit()
for n,q in O.items():
    for o in q:o.data.name=o.name
export('RedwoodForest')
