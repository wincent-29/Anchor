# Kit kayu & kain untuk bentuk khas pulau: tube (batang/tali), rope, local, logpile, camplog. Dipakai island_extra_*.py lewat:
# exec(open(f'{AV[1]}/wood_kit.py',encoding='utf8').read()) SESUDAH bahan 'Wood', 'Canvas' (dan 'Hull' bila memakai tumpukan papan) ada di MATS.
UP=V((0,1,0))
RED,BLUE,CREAM,OCHRE=0,1,2,3
def cuv(band,u,f):return (u/9,1-(band+.06+.88*f)/4)
def tube(k,C,rad,n=8,g='Bark',su=5,band=OCHRE,cap=True,wob=0):   # batang / tali menyusuri titik C
    rings=[];v=0;ph=k.r.uniform(0,6)
    for i,c in enumerate(C):
        d=(C[min(i+1,len(C)-1)]-C[max(i-1,0)]).normalized();a=d.cross(V((0,1,0)));a=a.normalized() if a.length>.05 else V((1,0,0));b=a.cross(d);v+=(c-C[i-1]).length if i else 0
        rings.append(([c+(a*math.cos(2*math.pi*q/n)+b*math.sin(2*math.pi*q/n))*rad[i]*(1+wob*math.cos(6*math.pi*q/n+ph+i*.3)) for q in range(n)],v,c))
    for (A,a,ca),(B,b,cb) in zip(rings,rings[1:]):
        for q in range(n):
            j=(q+1)%n;F=[A[q],A[j],B[j],B[q]];w=(A[q]-A[j]).length
            U=[cuv(band,a,.1),cuv(band,a,.9),cuv(band,b,.9),cuv(band,b,.1)] if g=='Canvas' else [(q*w/su,a/su),((q+1)*w/su,a/su),((q+1)*w/su,b/su),(q*w/su,b/su)]
            k.face(g,F,U,sum(F,V())/4-(ca+cb)/2,True)
    if cap:
        for (R_,_,c),d in((rings[0],C[0]-C[1]),(rings[-1],C[-1]-C[-2])):wood=g=='Bark' and globals().get('LOG_END');k.face('Wood' if wood else 'Canvas',R_,[k.uv('Wood',.8*math.cos(6.2832*q/n)+3,.5+.42*math.sin(6.2832*q/n),3) for q in range(n)] if wood else [cuv(CREAM if g!='Canvas' else band,.9*math.cos(q),.5+.4*math.sin(2*math.pi*q/n)) for q in range(n)],d)   # LOG_END=True: ujung gelondong = kayu terang, bukan kain
def rope(k,p,q,sag=.6,r=.13):tube(k,[p.lerp(q,i/6)-V((0,sag*4*(i/6)*(1-i/6),0)) for i in range(7)],[r]*7,5,'Canvas',cap=False,band=CREAM)
def local(b):R=rot(b.get('Yaw'));o=V(b['Position']);return lambda x,y,z:R@V((x,y,z))+V((o.x,o.y,o.z))
def logpile(k,b):
    W=local(b);w,h,d=b['Size'];g=.55;R=rot(b.get('Yaw'));ax=0 if w>d else 2;L,D=max(w,d),min(w,d);r=k.r;pt=lambda u,y,v:W(u,y,v) if ax==0 else W(v,y,u);U=R@(V((1,0,0)) if ax==0 else V((0,0,1)));S=R@(V((0,0,1)) if ax==0 else V((1,0,0)));k=ks('Piles'+area(V(b['Position'])))
    if b['Tone']=='Trunk':   # gelondong: baris berselang, ditahan pasak
        n=max(round(D/2.35),2);R_=D/n/2;rows=4;st=(h-g-2*R_)/(rows-1)
        for j in range(rows):
            m=n-(j%2)
            for i in range(m):
                v=(i-(m-1)/2)*2*R_;e=r.uniform(-.35,.35);tube(k,[pt(-L/2+.2+e,g+R_+st*j,v),pt(e,g+R_+st*j+r.uniform(-.05,.05),v),pt(L/2-.2+e,g+R_+st*j,v)],[R_*r.uniform(.98,1.05),R_,R_*r.uniform(.9,1.0)],8,'Bark',6)
        for u in(-L*.32,L*.32):
            for s in(-1,1):k.beam(pt(u,-.6,s*(D/2+.05)),pt(u,h-1.0,s*(D/2+.05)),.7,.6,5,'Wood')
    else:   # barang bongkaran: papan lambung bertumpuk silang di atas peti
        y=g
        for i,t in enumerate((2.9,1.0,2.4,.9,1.0)):
            t=min(t,h-y)
            if t<.3:break
            if t>2:
                n=max(round(L/4.2),2);q=max(round(D/4.2),1)
                for a in range(n):
                    for c in range(q):s_=min(L/n,D/q);k.box(pt((a-(n-1)/2)*L/n,y+t/2,(c-(q-1)/2)*D/q),U,S,L/n-.36,D/q-.36,t-.04,r.choice((0,1,2)),'Wood',ch=.14);k.box(pt((a-(n-1)/2)*L/n,y+t/2,(c-(q-1)/2)*D/q),U,S,L/n-.1,D/q-.1,.5,5,'Wood',ch=.06)
            else:
                m=max(round((D if i%2 else L)/2.2),2)
                for a in range(m):
                    if i%2:k.box(pt(r.uniform(-.3,.3),y+t/2,(a-(m-1)/2)*D/m),U,S,L+r.uniform(-.4,.5),D/m-.08,t-.06,r.choice(PLANK),'Hull',ch=.12)
                    else:k.box(pt((a-(m-1)/2)*L/m,y+t/2,r.uniform(-.3,.3)),S,U,D+r.uniform(-.4,.5),L/m-.08,t-.06,r.choice(PLANK),'Hull',ch=.12)
            y+=t
def camplog(k,b):   # gelondong rebah yang puncaknya setinggi balok kolisinya
    o=V(b['Position']);w,h,d=b['Size'];R=rot(b.get('Yaw'));L=max(w,d);ax=R@(V((1,0,0)) if w>d else V((0,0,1)));y=o.y+h-.98
    tube(k,[V((o.x,y+.05*math.sin(i*2),o.z))+ax*(-L/2+L*i/5) for i in range(6)],[1.02,.95,.92,.94,.92,.98],9,'Bark',6,wob=.05)
