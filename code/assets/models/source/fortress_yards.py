# Area terbuka yang dibeli (YardBarracksL1..3, YardWorkshopL1..3) + barrel stok Fortress (FortBarrel). Di-exec oleh fortress.py.
# Koordinat lokal: titik bangun di y 0, depan = -z, lantai 13 x 18. Lajur tengah |x| < 2.4 selalu kosong untuk dilewati.
# BLOCK = kolisi sederhana tiap bagian: [nama, pusat xyz, ukuran xyz], dipasang generators/Fortress.luau.
BLOCK=[]
def solid_(n,x0,x1,y0,y1,z0,z1):BLOCK.append([n]+[round(q,2) for q in((x0+x1)/2,(y0+y1)/2,(z0+z1)/2,x1-x0,y1-y0,z1-z0)])
def ring(k,c,R,n,out,layers):   # cakram berlapis menghadap out: (jari-jari, warna, bahan, maju)
    out=V(out).normalized();t=V((0,1,0)).cross(out).normalized();b=out.cross(t);c=V(c)
    for r,q,g,o in layers:
        r*=R;A=[c+out*o+t*(r*math.cos(2*math.pi*i/n))+b*(r*math.sin(2*math.pi*i/n)) for i in range(n)];k.face(g,A,[k.uv(g,(p-c).dot(t),.5+(p-c).dot(b)/r*.4,q) for p in A],out)
        for i in range(n):j=(i+1)%n;k.face(g,[A[i],A[j],A[j]-out*.3,A[i]-out*.3],[k.uv(g,u,.5,q) for u in(0,.4,.4,0)],A[i]+A[j]-(c+out*o)*2)
def yard_floor(k,paved):
    stone(k,(0,-.03,0),I3,(6.2,.22,8.7),.06,'Grass',14.)
    for s in(-1,1):
        k.beam((s*6.35,.12,-9),(s*6.35,.12,9),.42,.62,5,ch=.06)
        for a,b in((-6.05,-2.6),(2.6,6.05)) if s<0 else((-6.05,6.05),):k.beam((a,.1,s*8.8),(b,.1,s*8.8),.4,.56,6,ch=.06)
    for x,z in((-6.35,-9.1),(6.35,-9.1),(-6.35,9.1),(6.35,9.1)):k.beam((x,-.3,z),(x,1.5,z),.92,.92,5,ch=.1)
    r=k.r
    for i in range(6 if paved else 0):stone(k,(r.uniform(-.5,.5),.12,-7.2+i*2.85),rot(r.uniform(-7,7)),(1.7,.22,1.05),.08)
def dummy(k,x,z,yaw):   # orang-orangan latihan dari jerami
    def d():
        k.beam((0,0,0),(0,6.1,0),.6,.6,4,ch=.05);k.beam((-2.25,4.35,0),(2.25,4.35,0),.36,.36,1)
        for s in(-1,1):k.beam((s*1.0,.22,0),(0,1.5,0),.3,.26,5);k.beam((0,.22,s*1.0),(0,1.36,0),.26,.3,5)
        k.lathe((0,0,0),[(0,2.1),(.62,2.15),(.88,3.0),(.95,4.2),(.6,4.95),(.2,5.05)],10,CREAM,'Cloth');k.lathe((0,0,0),[(.2,5.0),(.52,5.2),(.6,5.65),(.44,6.1),(0,6.2)],9,CREAM,'Cloth')
        for y,w in((2.75,.92),(3.6,1.05)):k.lathe((0,0,0),[(w-.2,y-.14),(w,y-.14),(w,y+.14),(w-.2,y+.14)],10,ROPE)
        for s in(-1,1):k.box((s*1.5,4.35,0),XA,YA,.9,.62,.62,CREAM,'Cloth',ch=.12)
        k.lathe((0,0,0),[(1.0,5.98),(1.06,6.1),(.56,6.22),(.48,6.75),(0,6.95)],9,5,'Wood')   # topi lebar
        ring(k,(0,3.2,-1.02),.62,12,(0,0,-1),((1,RED,'Cloth',.1),(.55,CREAM,'Cloth',.24)))
    local([k],(x,.15,z),yaw,d)
def sword(k,x,y,z,h,lean=0):   # pedang kayu latihan, ujung ke bawah
    a=V((x,y,z));u=V((0,1,lean)).normalized();k.beam(a,a+u*h*.72,.3,.12,1);k.beam(a+u*h*.72-V((.42,0,0)),a+u*h*.72+V((.42,0,0)),.18,.36,6);k.beam(a+u*h*.74,a+u*h,.18,.2,5)
def shield(k,c,out,r=1.05,col_=RED):ring(k,c,r,14,out,((1,IRON,'Metal',0),(.86,col_,'Cloth',.14),(.3,BRASS,'Metal',.3)))
def table(k,x0,x1,z0,z1,y):
    n=max(2,round((x1-x0)/1.0))
    for i in range(n):bx(k,x0+(x1-x0)*i/n+.02,x0+(x1-x0)*(i+1)/n-.02,y-.3,y,z0,z1,(3,1,0,2)[i%4],ch=.05)
    for x in(x0+.3,x1-.3):
        for z in(z0+.5,z1-.5):k.beam((x,0,z),(x,y-.3,z),.4,.4,5)
        k.beam((x,y-.6,z0+.5),(x,y-.6,z1-.5),.3,.66,6)
def yards():
    k=ks('YardBarracksL1');n='BarracksL1';yard_floor(k,False)
    for z,y in((-5,-90),(1.2,-90)):dummy(k,4.1,z,90);solid_(n,3.3,4.9,0,7,z-.8,z+.8)
    for z in(-6.9,-2.5):k.beam((-5.5,0,z),(-5.5,3.7,z),.45,.45,5,ch=.06)   # rak pedang kayu
    for y,x in((1.0,-5.05),(3.1,-5.2)):k.beam((x,y,-7.35),(x,y,-2.05),.34,.4,6)
    for i in range(5):sword(k,-4.75,.4,-6.4+i*.87,4.2,0)
    solid_(n,-5.9,-4.5,0,4,-7.2,-2.2)
    k=ks('YardBarracksL2');n='BarracksL2'   # kanvas peneduh + sasaran tembak
    for x in(2.7,5.8):
        for z in(4.0,8.2):k.beam((x,0,z),(x,7.6 if z>5 else 6.6,z),.46,.46,5,ch=.06);solid_(n,x-.3,x+.3,0,7,z-.3,z+.3)
    for z,y in((4.0,6.6),(8.2,7.6)):k.beam((2.3,y,z),(6.2,y,z),.36,.7,6)
    P=[(3.3,6.6),(5.2,6.75),(6.7,7.28),(8.9,8.05)]
    for i in range(5):
        a,b=2.0+i*.9,2.0+(i+1)*.9;c=RED if i%2==0 else CREAM
        for (z0,y0),(z1,y1) in zip(P,P[1:]):
            q=[V((a,y0+.3,z0)),V((b,y0+.3,z0)),V((b,y1+.3,z1)),V((a,y1+.3,z1))];uv=[k.uv('Cloth',p.z,v,c) for p,v in zip(q,(.1,.9,.9,.1))];k.face('Cloth',q,uv,V((0,1,0)));k.face('Cloth',[p-V((0,.05,0)) for p in q],uv,V((0,-1,0)))
    crate(k,4.2,.16,7.0,1.7);crate(k,4.15,2.2,7.0,1.15);tong(k,4.5,.16,4.9,2.5,.8);solid_(n,3.4,5.9,0,3,4.2,8.1)
    for s in(-1,1):k.beam((-4.7+s*1.2,0,6.0),(-4.7+s*.5,5.6,6.5),.34,.34,5)   # sasaran di ujung, menghadap depan
    k.beam((-4.7,0,8.2),(-4.7,4.7,6.9),.32,.32,5);ring(k,(-4.7,3.5,5.75),1.45,18,(0,0,-1),((1.12,5,'Wood',0),(1,CREAM,'Cloth',.14),(.7,RED,'Cloth',.28),(.4,CREAM,'Cloth',.42),(.17,RED,'Cloth',.56)))
    solid_(n,-6.2,-3.2,0,5.4,5.3,8.2)
    k=ks('YardBarracksL3');n='BarracksL3'   # panji besar, rak zirah & perisai
    k.beam((-5.7,0,-8.1),(-5.7,10.6,-8.1),.36,.36,5,ch=.07);k.lathe((-5.7,10.6,-8.1),[(0,-.05),(.36,.16),(.4,.4),(0,.8)],8,BRASS);k.beam((-5.7,9.8,-8.1),(-2.6,9.8,-8.1),.34,.14,6)
    local([k],(-4.0,9.45,-7.6),0,lambda:banner(k,2.2,5,True));solid_(n,-6,-5.4,0,10,-8.4,-7.8)
    k.beam((-5.6,0,1.6),(-5.6,4.5,1.6),.44,.44,5);k.beam((-5.6,0,4.4),(-5.6,4.5,4.4),.44,.44,5);k.beam((-5.6,4.1,1.1),(-5.6,4.1,4.9),.4,.68,6)
    shield(k,(-5.25,2.6,1.9),(1,0,0));shield(k,(-5.25,2.6,4.15),(1,0,0),1.05,NAVY);solid_(n,-5.9,-4.8,0,4.4,1.1,5)
    for z in(-2.0,):   # zirah di tiang
        k.beam((5.2,0,z),(5.2,4.9,z),.56,.56,4);k.beam((4.5,.22,z),(5.9,.22,z),.4,.3,5);k.beam((5.2,.22,z-.75),(5.2,.22,z+.75),.6,.3,5);k.lathe((5.2,0,z),[(0,2.0),(.6,2.05),(.74,2.9),(.86,3.8),(.5,4.3),(0,4.35)],10,IRON)
        k.lathe((5.2,0,z),[(.5,2.45),(.8,2.45),(.8,2.75),(.5,2.75)],10,BRASS);k.lathe((5.2,0,z),[(.44,4.65),(.5,5.0),(.4,5.4),(0,5.65)],9,IRON);solid_(n,4.4,6,0,5.4,z-.7,z+.7)
    k=ks('YardWorkshopL1');n='WorkshopL1';yard_floor(k,True)
    table(k,-5.8,-3.1,-7.2,-1.8,3.1);solid_(n,-5.8,-3.1,0,3.1,-7.2,-1.8)
    k.box((-4.4,3.23,-5.9),ZA,XA,2.4,.8,.2,0);k.beam((-3.9,3.24,-3.9),(-4.68,3.24,-3.1),.22,.2,4);k.box((-4.95,3.34,-2.95),XA,ZA,.5,.9,.42,IRON,'Metal',ch=.05)
    k.box((-5.35,3.3,-4.6),ZA,YA,.5,.5,.6,IRON,'Metal',ch=.06);k.box((-3.45,3.16,-4.9),ZA,XA,1.7,.46,.1,IRON,'Metal');k.box((-3.45,3.26,-3.75),ZA,XA,.6,.3,.22,4)
    for row,m in((0,4),(1,3),(2,2)):   # tumpukan kayu gelondong
        for i in range(m):
            x=4.35+(i-(m-1)/2)*1.02;c=len(k.f['Wood']);y=.72+row*.9;k.lathe((0,-3.1,0),[(0,0),(.5,0),(.5,6.2+.2*(i%2)),(0,6.2+.2*(i%2))],9,(0,3,1)[(i+row)%3],'Wood',True,True)
            M=Matrix.Rotation(math.pi/2,3,'X');k.f['Wood'][c:]=[([M@p+V((x,y,4.8)) for p in q],u,s) for q,u,s in k.f['Wood'][c:]]
    for z in(2.6,7.0):k.beam((2.2,.2,z),(6.1,.2,z),.4,.46,5)
    solid_(n,2.5,6.2,0,3,1.7,7.9)
    k=ks('YardWorkshopL2');n='WorkshopL2'   # batu asah + balok batu
    c=V((4.2,2.35,-4.6));M=Matrix.Rotation(math.pi/2,3,'Z');q0=len(k.f['Rock'])
    prof=[(.2,-.4),(1.5,-.4),(1.62,-.28),(1.62,.28),(1.5,.4),(.2,.4)];m=16
    for (r0,y0),(r1,y1) in zip(prof,prof[1:]):
        for i in range(m):
            a,b=[2*math.pi*i/m for i in(i,i+1)];P=[V((r*math.cos(t),y,r*math.sin(t))) for r,y,t in((r0,y0,a),(r1,y1,a),(r1,y1,b),(r0,y0,b))]
            out=V((0,-1,0)) if y1==y0<0 else V((0,1,0)) if y1==y0 else P[0]+P[3]+V((0,y0+y1,0))*.5-V((0,P[0].y+P[3].y,0));k.face('Rock',P,[(p.x/9+.3*math.atan2(p.z,p.x),p.y/9+p.z/9) for p in P],out)
    k.f['Rock'][q0:]=[([M@p+c for p in q],u,s) for q,u,s in k.f['Rock'][q0:]]
    k.beam(c-V((1.25,0,0)),c+V((1.22,0,0)),.3,.3,IRON,'Metal');k.beam(c+V((1.3,0,0)),c+V((1.3,-.9,.1)),.2,.24,IRON,'Metal');k.beam(c+V((1.2,-.85,.1)),c+V((1.9,-.85,.1)),.2,.2,4)
    for s in(-1,1):
        for t in(-1,1):k.beam((4.2+s*.85,.1,-4.6+t*1.25),(4.2+s*.85,2.2,-4.6+t*.22),.34,.34,5)
        k.beam((4.2+s*.85,.6,-5.9),(4.2+s*.85,.6,-3.3),.26,.62,6)
    solid_(n,2.6,6.1,0,4,-6.2,-3)
    for x,y,z,a,h in((-4.4,0,3.0,4,(1.35,.75,1.0)),(-4.6,0,5.4,-5,(1.3,.7,.95)),(-4.5,1.45,4.1,14,(1.25,.65,.95))):stone(k,(x,y+h[1]+.1,z),rot(a),h,.12)
    solid_(n,-6,-3,0,2.8,2,6.4)
    k.lathe((-3.4,.15,7.6),[(0,0),(.62,0),(.78,1.3),(.62,1.3),(.55,.9),(0,.9)],10,2,'Wood');k.beam((-3.4,1.0,7.6),(-2.9,2.9,7.5),.16,.16,4)   # ember & sekop kecil
    k=ks('YardWorkshopL3');n='WorkshopL3'   # derek kayu mengangkat balok batu
    c=V((-5.1,0,7.6));k.beam(c,c+V((0,11.2,0)),.8,.8,5,ch=.1)
    for s in(-1,1):k.beam(c+V((s*.95,.25,0)),c+V((0,2.6,0)),.4,.36,6);k.beam(c+V((0,.25,s*.95)),c+V((0,2.4,0)),.36,.4,6)
    tip=c+V((1.6,12.3,-5.4));k.beam(c+V((0,7.6,0)),tip,.56,.56,3,ch=.08);k.rope([c+V((0,11.1,0)),tip],.09);k.beam(c+V((-.15,10.2,.1)),c+V((.75,9.5,-1.95)),.3,.28,6)
    ring(k,tip+V((-.3,-.35,0)),.55,10,(-1,0,.3),((1,IRON,'Metal',0),(.6,5,'Wood',.14)))
    g=tip+V((0,-.4,0));k.rope([g,V((g.x,7.0,g.z))],.09)
    for s in(-1,1):k.rope([V((g.x,7.0,g.z)),V((g.x+s*1.02,5.62,g.z))],.07);k.rope([V((g.x+s*1.16,5.7,g.z)),V((g.x+s*1.16,4.0,g.z))],.07)
    stone(k,(g.x,4.85,g.z),I3,(1.05,.7,.8),.12)
    k.box(c+V((.75,2.9,0)),ZA,XA,1.5,.7,.7,4,ch=.14);k.beam(c+V((.75,2.9,-.9)),c+V((.75,3.6,-.9)),.16,.16,IRON,'Metal');solid_(n,-6,-4,0,11,6.7,8.5)
    # ---------- barrel stok: lebih besar & gelap dari barrel pulau, gelang merah, jangkar emas ----------
    k=ks('FortBarrel');h,r=4.0,1.6;n=14
    k.lathe((0,0,0),[(0,.16),(r*.78,.16),(r*.82,0),(r*.97,h*.3),(r,h*.5),(r*.97,h*.7),(r*.82,h),(r*.75,h),(r*.75,h-.22),(0,h-.22)],n,6,'Wood',True,True)
    R=lambda y:r*(.82+.18*(1-(2*y/h-1)**2)**.6)+.12
    for a,b in((.3,.75),(h-.75,h-.3)):k.lathe((0,0,0),[(R(a)-.2,a),(R(a),a),(R(b),b),(R(b)-.2,b)],n,RED,'Cloth')
    for a,b in((1.12,1.3),(h-1.3,h-1.12)):k.lathe((0,0,0),[(R(a)-.2,a),(R(a),a),(R(b),b),(R(b)-.2,b)],n,BRASS)
    anchor(k,0,h/2+.02,-r+.02,1.25);k.lathe((0,h-.22,0),[(.34,0),(.34,.2),(.2,.32),(0,.34)],8,BRASS)
