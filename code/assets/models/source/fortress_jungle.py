# Sulur di tembok + cetakan tanaman Fortress (PlantFern, PlantBanana). Di-exec oleh fortress.py. Tekstur: FortFoliage.
PLAN=luau_config.load(AV[2]+'/Plans/FortressPlan.luau');SITES,BARRELS=PLAN['Sites'],PLAN['Barrels']
def strip(k,rings,u0,u1,v0,v1,out):   # lembar daun: rings = [(kiri, kanan)], v0 di ring pertama
    n=len(rings)-1
    for i,((a,b),(c,d)) in enumerate(zip(rings,rings[1:])):
        s,t=v0+(v1-v0)*i/n,v0+(v1-v0)*(i+1)/n;k.face('Foliage',[a,b,d,c],[(u0,s),(u1,s),(u1,t),(u0,t)],V(out),True)
def vine(k,ax,s,at,a,w,y1,y0,lip=.24,thin=False):   # sulur menjuntai dari bibir tembok; s = arah keluar
    f=lambda o,q,y:V((q,y,at+s*o)) if ax=='x' else V((at+s*o,y,q));r=k.r;h=y1-y0;fl=r.random()<.5
    P=[(lip+.14,0),(lip+.75,.07),(lip+.80,.24),(.62,.45),(.85,.7),(.5,1)]
    R=[[f(o+b+r.uniform(0,.12),a+q*w/2,y1-h*t) for q,b in((-1,0),(0,.35),(1,0))] for o,t in P]
    u0,u1=(.785,.965) if thin else (.004,.496);v0,v1=(.482,.015) if thin else (.995,.01)
    if fl:u0,u1=u1,u0
    m=(u0+u1)/2;out=V((0,0,s)) if ax=='x' else V((s,0,0))
    for j,(x0,x1) in enumerate(((u0,m),(m,u1))):strip(k,[(q[j],q[j+1]) for q in R],x0,x1,v0,v1,out)
def jungle():
    r=random.Random(77)
    V_=[('WallFront','x',-1,-66,((-51,6,17.2,6),(-45,5,17.2,9),(-30,6.5,17.2,5),(-22,5,17.2,9.5),(22,6,17.2,7),(29,5,17.2,10),(46,7,17.2,4.5))),
        ('WallBack','x',1,66,((-44,6,17.2,5),(-28,7,17.2,7),(-20,5,17.2,10),(20,6,17.2,6),(27,5,17.2,9),(46,6,17.2,5))),
        ('WallEast','z',1,64,((-46,6,17.2,6),(-8,7,17.2,8),(16,6,17.2,5),(23,5,17.2,9),(32,6,17.2,7),(46,6,17.2,5))),
        ('WallWest','z',-1,-64,((-46,6,17.2,5),(-32,7,17.2,7),(-20,5,17.2,9),(4,6,17.2,6),(46,6,17.2,6))),
        ('Terrace','x',-1,-20,((-37,5,13.2,4),(-29,6,13.2,6.5),(-20,4,13.2,3.5),(20,5,13.2,5),(28,4,13.2,7),(36,6,13.2,3.5))),
        ('Terrace','x',1,50,((-33,6,13.2,3),(-13,5,13.2,6),(13,7,13.2,4),(31,5,13.2,3))),
        ('Terrace','z',1,41,((-12,5,13.2,5),(20,7,13.2,3),(36,6,13.2,5))),('Terrace','z',-1,-41,((-12,5,13.2,4),(4,6,13.2,6),(36,6,13.2,3))),
        ('Keep','x',-1,4,((-21,5,23.2,15),(-14,6,23.2,17.5),(-4,5,23.2,16)))]
    for c,ax,s,at,L in V_:
        for a,w,y1,y0 in L:vine(ks('Vines'+c),ax,s,at,a,w,y1,y0+r.uniform(-.6,.6))
    for s in(-1,1):vine(ks('VinesKeep'),'x',-1,14,s*(9.4),4,37.2,28.5)
    for x in(-5.5,5.8):vine(ks('VinesTerrace'),'x',-1,-19,x,2.6,23.4,18.6,.9,True)
    for (cx,cz) in((-60,-62),(60,-62),(-60,62),(60,62)):   # sudut menara: dua sisi luarnya
        for q in(-1,1):
            kk=ks('Vines'+('WallFront' if cz<0 else 'WallBack'));n=len(kk.f['Foliage']) if 'Foliage' in kk.f else 0
            vine(kk,'z',1,12,q*1.5,7,17.2,5+q);yaw=math.degrees(math.atan2(-(1 if cz>0 else -1),1 if cx>0 else -1))+q*45;R=rot(yaw)
            kk.f['Foliage'][n:]=[([R@p+V((cx,0,cz)) for p in P],u,t) for P,u,t in kk.f['Foliage'][n:]]
    k=ks('Courtyard')   # petak tanah berbatu di sudut belakang halaman (sudut depan = tenda, fort_stalls.py)
    for s in(-1,1):
        for x,z,a,b in((51.6,53.4,3.8,3.6),(24.5,55.6,5.4,1.9)):
            stone(k,(s*x,.35,z),I3,(a,.42,b),.12);stone(k,(s*x,.55,z),I3,(a-.5,.36,b-.5),.1,'Grass',14.)
    k=ks('BeachFront');z=-70.5   # batu pijakan dari dermaga ke gerbang
    for i in range(11):
        for x in((-2.6,2.5) if i%2 else (-4.7,.1,4.6)):
            w=r.uniform(1.8,2.15);stone(k,(x+r.uniform(-.2,.2),.12 if i<5 else -.1,z-i*3.1),rot(r.uniform(-5,5)),(w,.26,r.uniform(1.15,1.4)),.1)
def plants():
    k=ks('PlantFern');r=k.r;n=10
    for i in range(n):
        a=2*math.pi*i/n+r.uniform(-.2,.2);L=r.uniform(2.5,3.3);e=r.uniform(.75,1.15) if i%2 else r.uniform(1.1,1.35);d=V((math.cos(a),0,math.sin(a)));t=V((-d.z,0,d.x));p=d*.1+V((0,-.05,0));R=[(p-t*.75,p+t*.75)]
        for j in range(4):p=p+(d*math.cos(e)+V((0,1,0))*math.sin(e))*L/4;e-=.42;R.append((p-t*.75-V((0,.1,0)),p+t*.75-V((0,.1,0))))
        strip(k,R,.512,.738,.016,.48,d*-.4+V((0,1,0)))
    k=ks('PlantBanana');r=k.r
    for i in range(6):   # batang semu: warna tulang daun
        a,b=[2*math.pi*q/6 for q in(i,i+1)];P=[V((math.cos(q)*w,y,math.sin(q)*w)) for q,w,y in((a,.42,-.3),(b,.42,-.3),(b,.24,3),(a,.24,3))]
        k.face('Foliage',P,[(.6235,.60),(.6265,.60),(.6265,.9),(.6235,.9)],P[0]+P[1]-V((0,P[0].y*2,0)),True)
    for i in range(9):
        a=2.4*i+r.uniform(-.2,.2);L=r.uniform(5,6.4);e=r.uniform(1.0,1.3)-(i%3)*.16;d=V((math.cos(a),0,math.sin(a)));t=V((-d.z,0,d.x));p=d*.15+V((0,2.3+(i%3)*.3,0));w=r.uniform(.95,1.2);R=[(p-t*w,p+t*w)]
        for j in range(5):p=p+(d*math.cos(e)+V((0,1,0))*math.sin(e))*L/5;e-=.34;R.append((p-t*w,p+t*w))
        u=(.521,.729) if i%2 else (.764,.986);strip(k,R,*u,.508,.988,d*-.4+V((0,1,0)))
def props(prefix,c,yaw=0,scale=1):   # salinan objek berawalan sama, di titik c
    R=[]
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(prefix)]:
        q=bpy.data.objects.new('p:'+o.name,o.data);bpy.context.scene.collection.objects.link(q);m=Matrix.Rotation(math.radians(yaw or 0),4,'Z')@Matrix.Scale(scale,4);m.translation=V((c[0],-c[2],c[1]));q.matrix_world=m;R.append(q)
    bpy.context.view_layer.update();return R
