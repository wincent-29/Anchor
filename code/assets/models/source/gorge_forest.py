# Set tanaman tema Ngarai Hijau (World_Art_Rules 4): 3 pohon + 3 tanaman bawah. Pangkal tiap model di (0,0,0).
# Jalankan: blender --background --python gorge_forest.py -- <folder keluar> <folder kerja: *.py + tex2/> [shot]
# Objek: <Nama>_GorgeBark / <Nama>_GorgeLeaf. Alat (lembar, batang, massa daun) dipinjam dari mist_forest.py; atlasnya sesusunan.
import sys; AV=sys.argv[sys.argv.index('--')+1:]
SRC=open(f'{AV[1]}/mist_forest.py',encoding='utf8').read().replace('Mist','Gorge')
exec(SRC.split('# ---------- 1.')[0])
TARO=CAP
def dome(k,c,h,step=3.0,size=4.6,low=-.45,drop=0):   # gumpalan daun membulat: inti padat + rumpun daun menyebar di permukaannya
    r=k.r;c=V(c);PUFF.setdefault(k.n,[]).append((c,h));blob(k,c,(h[0]*.86,h[1]*.84,h[2]*.86),SOLID,12,r.uniform(0,3),1,((.50,-.62),(.93,-.30),(.98,.18),(.70,.70),(.30,.93)),4.6,.04)
    n=round(4*math.pi*((h[0]*h[2])**.8+2*(h[0]*h[1])**.8)/3/step**2*(1-low)/2*1.15)
    for i in range(n):
        y=1-(i+.5)/n*(1-low);a=i*2.39996+r.uniform(-.15,.15);q=math.sqrt(max(0,1-y*y));u=V((math.cos(a)*q,y,math.sin(a)*q));p=c+V((u.x*h[0],u.y*h[1],u.z*h[2]))*r.uniform(.90,1.0)
        N_=V((u.x/h[0],u.y/h[1],u.z/h[2])).normalized();N_=(N_+V((r.uniform(-.38,.38),r.uniform(-.1,.45),r.uniform(-.38,.38)))).normalized();t=N_.cross(UP if abs(N_.y)<.9 else V((1,0,0))).normalized();b=N_.cross(t);w=r.uniform(0,6.3);s=size*r.uniform(.85,1.12)
        card(k,p,t*math.cos(w)+b*math.sin(w),b*math.cos(w)-t*math.sin(w),s,s,MAT,N_,r.random()<.5)
    for i in range(drop):   # rumbai di bibir bawah
        a=2*math.pi*(i+r.uniform(-.25,.25))/drop;o=pol(a);p=c+V((o.x*h[0]*.86,-h[1]*.30,o.z*h[2]*.86));L=r.uniform(2.4,3.6);card(k,p-UP*L*.3,V((-o.z,0,o.x))+UP*r.uniform(-.15,.15),UP-o*.15,4.4,L,FRINGE,o,r.random()<.5)
def limb(k,P,w,n=7,end=.45):tube(k,P,[w*(1-(1-end)*i/(len(P)-1)) for i in range(len(P))],n,ridge=.05)
def buttress(k,n,R0,H,seed,w=.42):   # akar papan: sirip tegak tipis, ciri pohon hutan hujan
    for i in range(n):
        a=2*math.pi*i/n+seed+k.r.uniform(-.2,.2);R=R0*k.r.uniform(.85,1.15);h=H*k.r.uniform(.8,1.15);d=pol(a);s=pol(a+math.pi/2)
        prof=[(.3,h),(R*.32,h*.52),(R*.62,h*.20),(R,-.15),(R*1.05,-.9)];L=[d*q+UP*y for q,y in prof];tk=[w*.55,w*.8,w*.9,w*.75,w*.6]
        for j in range(4):
            for sg in(-1,1):
                low=[d*prof[j][0]+UP*-.9+s*sg*tk[j]*1.1,d*prof[j+1][0]+UP*-.9+s*sg*tk[j+1]*1.1];P=[L[j]+s*sg*tk[j]*.28,L[j+1]+s*sg*tk[j+1]*.28]+([low[1],low[0]] if j<3 else [low[0]])
                k.face('GorgeBark',P,[(p.dot(d)/7,p.y/7) for p in P],s*sg)
            P=[L[j]-s*tk[j]*.28,L[j]+s*tk[j]*.28,L[j+1]+s*tk[j+1]*.28,L[j+1]-s*tk[j+1]*.28];k.face('GorgeBark',P,[(0,L[j].y/7),(.06,L[j].y/7),(.06,L[j+1].y/7),(0,L[j+1].y/7)],UP+d)
# ---------- 1. pohon hutan hujan: akar papan, dahan membuka, tajuk payung lebar bergumpal ----------
def canopy_tree():
    k=K('GorgeCanopy',6);C=[(0,-.9,0),(0,2,0),(.3,6,.1),(.2,10.5,.3),(-.1,14,.1)];tube(k,C,(1.55,1.4,1.2,1.12,1.0),10,ridge=.05);buttress(k,5,4.0,5.2,.3)
    T=V((-.1,13.6,.1));E=((8.0,20.0,1.8),(-7.6,20.6,2.6),(1.8,21.0,-7.0),(-1.6,20.2,7.6),(.4,20.5,.2))
    for i,e in enumerate(E[:4]):e=V(e);limb(k,[T-UP*(.5+.4*i),T.lerp(e,.34)-UP*.2,T.lerp(e,.72)+UP*.3,e],.78)
    limb(k,[T,V((.2,17,.2)),V(E[4])],.8)
    for c,h,dr in(((8.0,21.2,1.8),(5.4,3.1,4.8),8),((-7.8,21.8,2.8),(5.2,3.0,4.9),8),((2.2,22.0,-7.2),(5.3,3.2,4.7),8),((-1.4,21.4,8.0),(4.9,2.9,4.5),8),((3.6,24.8,2.6),(4.4,3.0,4.2),0),((-3.4,25.4,-1.4),(4.8,3.3,4.6),0)):dome(k,c,h,1.75,3.3,drop=dr)
    k.done()
# ---------- 2. pohon tinggi ramping: batang pucat lurus, tajuk kecil bertumpuk di pucuk ----------
def spire():
    k=K('GorgeSpire',9);C=[(0,-.9,0),(0,1.5,0),(.25,7,.1),(.1,14,.3),(.5,21,.2),(.4,28,.0),(.6,32.5,.1)];tube(k,C,(1.25,.95,.80,.72,.62,.48,.3),9,ridge=.04);buttress(k,4,2.3,3.0,.8,.34)
    for P,w in(([(.35,18,.3),(2.2,19.6,1.0),(3.6,21.2,1.4)],.34),([(.5,22.5,.2),(-1.6,24.0,-1.2),(-3.4,25.8,-1.8)],.36),([(.45,25.5,.1),(2.4,27.2,-1.4),(3.6,28.6,-2.0)],.32)):limb(k,P,w,6)
    for c,h,dr in(((3.8,22.0,1.5),(2.8,2.0,2.6),0),((-3.6,26.6,-1.9),(3.2,1.9,2.9),0),((3.6,29.4,-1.8),(3.0,1.8,2.7),0),((-1.2,31.0,2.0),(3.3,2.0,3.0),0),((.7,34.0,.1),(3.4,3.0,3.2),0)):dome(k,c,h,1.5,2.7,-.65,dr)
    k.done()
# ---------- 3. pohon condong berselimut sulur ----------
def vine():
    k=K('GorgeVine',17);r=k.r;C=[(0,-.9,0),(.3,1.4,0),(2.1,5.0,.4),(3.6,8.6,.9),(3.3,12.4,1.0),(1.8,15.8,.6)];tube(k,C,(2.0,1.55,1.30,1.15,1.0,.7),10,ridge=.09)
    for i in range(4):a=1.57*i+.5;tube(k,[pol(a,.7,1.5),pol(a,2.0,.6),pol(a+.2,3.5,-.1),pol(a+.3,4.2,-.8)],(.7,.55,.38,.25),6,cap=False)
    B=([(3.5,8.2,.8),(6.8,10.2,1.8),(10.0,11.4,1.8),(12.2,12.8,1.4)],[(3.4,11.8,1.0),(2.6,14.0,-2.4),(3.4,16.0,-5.4)],[(1.9,15.4,.7),(-.8,17.6,1.4),(-3.4,19.2,1.6)])
    for P,w in zip(B,(.72,.6,.6)):limb(k,P,w)
    for c,h,dr in(((12.0,13.8,1.4),(4.2,2.1,3.7),6),((3.6,17.6,-5.4),(4.3,2.4,3.9),6),((-3.6,20.6,1.6),(4.4,2.6,4.2),6),((3.0,20.0,1.2),(4.6,2.8,4.3),0)):dome(k,c,h,1.75,3.2,drop=dr)
    for c,q,n,L0 in(((12.0,12.8,1.4),3.3,5,6.0),((3.6,16.6,-5.4),3.3,5,8.5),((-3.6,19.4,1.6),3.5,6,10.5)):   # tirai sulur dari bibir tajuk
        for i in range(n):a=2*math.pi*i/n+r.uniform(-.3,.3);o=pol(a);l=L0*r.uniform(.65,1.05);card(k,V(c)+o*q-UP*(l/2-.3),V((-o.z,0,o.x)),UP,l*.40,l,HANG,o,r.random()<.5)
    for q0,turn in((0,1.7),(2.6,-1.35)):   # dua sulur melilit batang sampai ke percabangan
        P=[]
        for i in range(19):
            t=i/18*3.7+.35;j=min(int(t),4);c=V(C[j]).lerp(V(C[j+1]),t-j);w=(2.0,1.55,1.30,1.15,1.0,.7);a=q0+turn*2*math.pi*i/18;P.append(c+pol(a,(w[j]*(1-t+j)+w[j+1]*(t-j))*1.06+.05))
        tube(k,P,[.23-.006*i for i in range(19)],5,g='GorgeLeaf',R=STEM,ridge=0)
        for i in range(2,18,3):o=(P[i]-V((C[min(i//5+1,4)][0],P[i].y,C[min(i//5+1,4)][2]))).normalized();card(k,P[i]+o*.22-UP*.55,V((-o.z,0,o.x)),UP,.75,1.5,HANG,o,i%2>0)
    k.done()
# ---------- 4. pakis raksasa berbentuk corong ----------
def fronds(k,top,n,L,e0,bend,w,seed=0,S=6):   # pelepah melengkung, dua belah daun membentuk huruf V
    r=k.r
    for i in range(n):
        a=2.39996*i+seed;l=L*r.uniform(.86,1.1);e=e0+r.uniform(-.14,.14);W_=w*r.uniform(.9,1.1);p=V(top)+pol(a,.16);t=V((-math.sin(a),0,math.cos(a)));rows=[]
        for j in range(S+1):rows.append(p.copy());p=p+(pol(a)*math.cos(e)+UP*math.sin(e))*l/S;e-=bend
        for j in range(S):
            for sg in(-1,1):
                P=[rows[j],rows[j+1],rows[j+1]+t*W_*sg+UP*.25*W_,rows[j]+t*W_*sg+UP*.25*W_];k.face('GorgeLeaf',P,[at(FERN,.5,1-j/S),at(FERN,.5,1-(j+1)/S),at(FERN,.5+.5*sg,1-(j+1)/S),at(FERN,.5+.5*sg,1-j/S)],UP-pol(a)*.4)
def tree_fern():   # corong pakis raksasa: pelepah tegak dari tanah lalu membuka, tanpa batang tinggi (batang + tajuk terbaca palem kecil)
    k=K('GorgeTreeFern',23)
    for C,w in(([(0,-.6,0),(0,.35,0),(.05,.95,.05)],(.85,.75,.5)),([(1.75,-.6,1.1),(1.8,.2,1.1),(1.85,.6,1.15)],(.55,.48,.32))):tube(k,C,w,8,su=3,ridge=.16)
    fronds(k,(.05,.75,.05),9,5.6,1.30,.24,.95);fronds(k,(.05,.65,.05),8,4.9,.85,.27,.95,.9);fronds(k,(1.85,.45,1.15),7,3.3,1.15,.30,.62,.5,5)
    for i in range(3):   # pucuk yang masih menggulung
        a=2.1*i+.4;q=V((.05,.8,.05))+pol(a,.15);h=(2.6,1.9,3.1)[i];P=[q,q+UP*h*.6+pol(a,.1),q+UP*h+pol(a,.25)]+[q+UP*(h+.08+.24*math.sin(b))+pol(a,.48-.24*math.cos(b)) for b in(.7,1.6,2.5,3.4,4.3,5.2)];tube(k,P,(.11,.10,.09,.08,.075,.07,.06,.055,.045),5,g='GorgeLeaf',R=STEM,ridge=0)
    k.done()
# ---------- 5. talas raksasa ----------
def taro():
    k=K('GorgeTaro',29);r=k.r
    for i in range(9):
        a=2.39996*i+.3;o=pol(a);h=(3.5,2.3,2.9,1.7,3.1,1.5,2.5,1.9,1.3)[i];q=.55+.32*h*(1.25 if h<2.4 else .75);b=pol(a,.22,-.3);e=b+o*q+UP*(h+.3);tube(k,[b,b.lerp(e,.45)-o*q*.16,e],(.13,.10,.07),5,g='GorgeLeaf',R=STEM,ridge=0,cap=False)
        s=1.9+.42*h;tilt=r.uniform(.35,.6);f=(o*math.cos(tilt)-UP*math.sin(tilt)).normalized();t=V((-o.z,0,o.x));n=t.cross(f);n=n if n.y>0 else -n   # daun: dua belah terlipat di tulangnya, ujung merunduk
        pts=[e-f*s*.20+n*.02,e+f*s*.32,e+f*s*.80-UP*s*.13]
        for j,(v0,v1) in enumerate(((0,.52),(.52,1))):
            for sg in(-1,1):
                P=[pts[j],pts[j+1],pts[j+1]+t*sg*s*.47+n*s*.13,pts[j]+t*sg*s*.47+n*s*.13];k.face('GorgeLeaf',P,[at(TARO,.5,v0),at(TARO,.5,v1),at(TARO,.5+.5*sg,v1),at(TARO,.5+.5*sg,v0)],n)
    k.done()
# ---------- 6. semak lebat bersulur ----------
def bush():
    k=K('GorgeBush',37)
    for c,h in(((0,1.35,0),(2.3,1.75,2.1)),((2.0,.85,.9),(1.55,1.15,1.45)),((-1.7,.8,1.1),(1.5,1.05,1.35)),((.2,.75,-1.8),(1.45,1.0,1.25))):dome(k,c,h,.95,1.5,-.35)
    fronds(k,(.1,2.3,.1),5,2.9,1.05,.30,.5,.4,4)
    k.done()
canopy_tree();spire();vine();tree_fern();taro();bush()
exec(SRC[SRC.index('def shade('):SRC.index('for o in bpy.data.objects:\n')])   # arah cahaya tajuk
for o in bpy.data.objects:
    n=o.name.split('_')[0]
    if not o.name.endswith('_GorgeLeaf'):continue
    if n=='GorgeVine':g_=puffs(PUFF[n]);shade(o,lambda p:g_(p) if p.y>10 or abs(p.x-2.4)>2.6 else (V((p.x-1.9,0,p.z-.4)).normalized()+UP*.3).normalized())   # sulur batang ikut arah batangnya
    elif n in PUFF:shade(o,puffs(PUFF[n]))
    elif n=='GorgeTreeFern':shade(o,lambda p:(V((p.x,0,p.z))*.14+UP).normalized())
    else:shade(o,lambda p:(V((p.x,0,p.z))*.10+UP).normalized())
O={};[O.setdefault(o.name.split('_')[0],[]).append(o) for o in bpy.context.scene.objects if o.type=='MESH']
print('TRIS',{n:sum(len(o.data.polygons) for o in q) for n,q in O.items()});i_=info([o for q in O.values() for o in q]);print('UKURAN',{n:(q['size'],q['center']) for n,q in i_.items()})
if MODE=='shot':
    S0=SRC[SRC.index("    def put("):SRC.index("    put('GorgeGiant'")];exec('if 1:\n'+S0)
    put('GorgeCanopy',-27,0,.3);put('GorgeSpire',-2,0,.4);put('GorgeVine',23,0,.1);man(-12,-6);man(9,-6)
    put('GorgeTreeFern',-9,-70);put('GorgeTaro',.4,-70);put('GorgeBush',8.6,-70);man(4.4,-68)
    shots('gorge_',[((0,15,-92),(0,18,0),34),((0,7.5,-97),(0,3.0,-70),36),((-8,7,-40),(-15,20,0),26),((14,6,-34),(20,13,0),30)],res=(1100,620),sun=(.75,-.35,3.3));sys.exit()
exec(compile(open(f'{AV[1]}/zfight.py',encoding='utf8').read(),'zfight.py','exec'),globals())
if MODE=='check':
    for q in O.values():zcheck(q,stop=False)
    sys.exit()
for q in O.values():zcheck(q)   # berhenti sebelum ekspor bila ada permukaan bertumpuk
for n,q in O.items():   # satu kit; belum dipasang di game
    for o in q:o.data.name=o.name
export('GorgeForest')
