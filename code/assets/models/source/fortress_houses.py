# Bangunan pejal Fortress (Blacksmith, Shipwright). Di-exec oleh fortress.py.
# Badannya persis balok layout; konter, pintu, kanopi, & barang menempel di depan (-z lokal) tanpa kolisi.
def house(name,front,face,h_roof=3.6,awning=False):
    b=BL[name][0];w,h,d=b['Size']
    if front%180:w,d=d,w
    k,r=ks(name),ks(name+'Top')
    def draw():
        x,z=w/2,d/2;e=SKIN
        for n,t,hn,ha in((V((0,0,-1)),V((1,0,0)),z,x),(V((0,0,1)),V((1,0,0)),z,x),(V((1,0,0)),V((0,0,1)),x,z),(V((-1,0,0)),V((0,0,1)),x,z)):
            plane(k,'Plaster',[n*(hn+e)+t*(i*(ha+e))+V((0,y,0)) for i,y in((-1,0),(1,0),(1,h),(-1,h))],n)
        for s in(-1,1):rb(k,-x-.22,x+.22,0,1.4,*sorted((s*(z-.1),s*(z+.22))),.14);rb(k,*sorted((s*(x-.1),s*(x+.22))),0,1.4,-z+.1,z-.1,.14)
        for i in(-1,1):
            for j in(-1,1):bx(k,i*x-.5,i*x+.5,1.2,h,j*z-.5,j*z+.5,5,ch=.1)
            bx(k,-x,x,h-.9,h,i*z-.4,i*z+.4,5,ch=.08);bx(k,i*x-.4,i*x+.4,h-.9,h,-z,z,5,ch=.08)
        face(k,w,d,h)
        if awning:
            n=max(5,round(w/1.6))|1
            for i in range(n):
                a,c=-x+.3+(w-.6)*i/n,-x+.3+(w-.6)*(i+1)/n;q=[V((a,h-.7,-z-.4)),V((c,h-.7,-z-.4)),V((c,h-2,-z-3)),V((a,h-2,-z-3))]
                col_=CREAM if i%2 else RED;uv=[k.uv('Cloth',p.z,v,col_) for p,v in zip(q,(.1,.9,.9,.1))]
                k.face('Cloth',q,uv,V((0,1,0)));k.face('Cloth',[p-V((0,.06,0)) for p in q],uv,V((0,-1,0)))
                q=[q[3],q[2],q[2]-V((0,.6,0)),q[3]-V((0,.6,0))]
                for s in(-1,1):k.face('Cloth',[p+V((0,0,s*.03)) for p in q],uv,V((0,0,s)))
            for s in(-1,1):k.beam((s*(x-.2),h-3.6,-z-.2),(s*(x-.2),h-2.05,-z-2.9),.3,.3,6)
            lamp(k,0,h-2.7,-z-1.6,h-1.45,.6)
        else:wlamp(k,(x-1.3,h-.9,-z-.4),(0,0,-1),.7,1,1.2)
        cap(r,-x,x,-z,z,h,h_roof,ridge=abs(w-d)+1.5,over=1.2)
    local([k,r],b['Position'],front,draw)
def counter(k,z,x0,x1):
    n=round((x1-x0)/1.1)
    for i in range(n):bx(k,x0+(x1-x0)*i/n+.03,x0+(x1-x0)*(i+1)/n-.03,.1,2.9,z-1.25,z-1.05,k.r.randrange(5))
    bx(k,x0,x1,2.9,3.25,z-1.55,z,5,ch=.07)
def backboard(k,z,h,x0,x1):   # papan gelap di belakang konter
    n=round((x1-x0)/1.2)
    for i in range(n):bx(k,x0+(x1-x0)*i/n+.03,x0+(x1-x0)*(i+1)/n-.03,1.2,h-1,z-.34,z,5 if i%2 else 6)
def smith(k,w,d,h):   # landasan, palu, alat tergantung
    z=-d/2;backboard(k,z,h,-w/2+.6,w/2-.6);counter(k,z,-w/2+.8,w/2-.8)
    k.box((1.8,3.7,z-.8),XA,ZA,.9,.7,.9,IRON,'Metal',ch=.08);k.box((1.8,4.35,z-.8),XA,ZA,2.2,.8,.5,IRON,'Metal',ch=.1);k.box((3.15,4.4,z-.8),XA,ZA,.8,.5,.32,IRON,'Metal',ch=.05,taper=.3)
    k.beam((-1.2,3.4,z-.9),(.1,3.4,z-.6),.22,.22,4);k.box((-1.3,3.45,z-.92),ZA,XA,.9,.45,.45,IRON,'Metal',ch=.05)
    for i,x in enumerate((-3.2,-2.2,-1.2)):k.beam((x,4.4,z-.42),(x,6.3,z-.42),.18,.18,4);k.box((x,6.3,z-.5),XA,YA,(.9,.6,1.0)[i],(.35,.7,.3)[i],.3,IRON,'Metal',ch=0)
def wright(k,w,d,h):   # papan kayu, roda kemudi, peti
    z=-d/2;backboard(k,z,h,-w/2+.6,w/2-.6);counter(k,z,-w/2+.8,w/2-.8)
    for i in range(3):bx(k,-3.6,-.4,3.25+i*.28,3.5+i*.28,z-1.2+i*.12,z-.5,i)
    c=V((1.4,5.1,z-.5))
    for i in range(8):
        u,v=[V((math.cos(a),math.sin(a),0)) for a in(i*math.pi/4,(i+1)*math.pi/4)];k.beam(c,c+u*1.7,.16,.16,4);k.beam(c+u*1.25-V(ZA)*.12,c+v*1.25-V(ZA)*.12,.3,.24,5)
    k.box(c+V((0,0,-.1)),ZA,XA,.3,.5,.5,BRASS,'Metal',ch=.06);crate(k,3.4,3.48,z-.87,1.1)
