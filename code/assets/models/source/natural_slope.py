# Tanjakan alami pengganti tangga batu (user 2026-12-24: tangga terlihat buatan manusia; lereng halus juga ditolak, "ngerusak style").
# Gayanya: pijakan-pijakan kecil bergaya balok teras yang tidak rata. Dijalankan di ruang nama island_model.py.
# incline(k, b): b = balok "Ramp" di Plan. Kolisi & jalur AI tetap baji yang sama, jadi hanya tampilannya yang berubah.
SLOPE_SEED=json.load(open(f'{AV[1]}/slope_seed.json',encoding='utf8'))   # tanjakan yang diacak ulang karena bertumpuk; diisi slope_fix.py
def cobble(k,c,r,h,rr,g='Rock'):   # batu kecil tertanam: tiga lingkar tak beraturan, tepi patah
    n=7;a0=rr.uniform(0,6);J=[rr.uniform(.78,1.2) for _ in range(n)];sq=rr.uniform(.7,1.);ry=rr.uniform(0,3.1);tilt=rr.uniform(-.12,.12);sc=SCALE[g];M=rot(math.degrees(ry))
    def ring(f,y):return [c+M@V((math.cos(a0+6.2832*i/n)*r*f*J[i],y+tilt*math.cos(a0+6.2832*i/n)*r*f,math.sin(a0+6.2832*i/n)*r*f*J[i]*sq)) for i in range(n)]
    A,B,T=ring(1.05,-.7),ring(1.,h*.45),ring(.62,h);top=sum(T,V())/n+V((0,h*.08,0));o=rr.uniform(0,5)
    for P_,Q in((A,B),(B,T)):
        for i in range(n):
            j=(i+1)%n;q=[P_[i],P_[j],Q[j],Q[i]];m=sum(q,V())/4-c;k.face(g,q,[(o+i*r*.9/sc,P_[i].y/sc),(o+(i+1)*r*.9/sc,P_[j].y/sc),(o+(i+1)*r*.9/sc,Q[j].y/sc),(o+i*r*.9/sc,Q[i].y/sc)],V((m.x,.35 if P_ is B else 0,m.z)))
    for i in range(n):q=[T[i],T[(i+1)%n],top];k.face(g,q,[(p.x/sc+o,p.z/sc) for p in q],V((0,1,0)))
def _foot_tone(b):   # bahan tanah di kaki tanjakan: 'Grass' atau 'Sand'
    R=rot(b.get('Yaw'));o=V(b['Position']);f=o+R@V((0,0,-b['Size'][2]/2-2.2));best=(0 if abs(f.x)<GR[0]/2 and abs(f.z)<GR[2]/2 else -99,'Sand')
    for q in BL:
        if q.get('Tone') not in('Grass','Sand') or q.get('Shape'):continue
        a=rot(q.get('Yaw')).transposed()@V((f.x-q['Position'][0],0,f.z-q['Position'][2]));top=q['Position'][1]+q['Size'][1]
        if abs(a.x)<q['Size'][0]/2 and abs(a.z)<q['Size'][2]/2 and top<o.y+1.2:best=max(best,(top,q['Tone']))
    return best[1] if best[0]>o.y-1.2 else 'Grass'   # kaki di teras: pasir di bawah terasnya tidak dihitung
def chunk(k,P,c,w,d,y,foot,yaw,tilt,cap,rock,rr,under=True):
    """Satu pijakan: balok pendek bersudut patah, atasnya sedikit miring. c = (x, z) pusat; y = tinggi pusat; foot = dasar batunya."""
    a=math.radians(yaw);C=[]
    for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1)):C.append((sx*w/2*rr.uniform(.86,1.04),sz*d/2*rr.uniform(.88,1.05)))
    i=rr.randrange(4);(x0,z0),(xa,za),(xb,zb)=C[i],C[i-1],C[(i+1)%4];q=rr.uniform(.16,.34)   # satu sudut terpotong miring
    C[i:i+1]=[(x0+(xa-x0)*q,z0+(za-z0)*q),(x0+(xb-x0)*q,z0+(zb-z0)*q)];n=len(C);co,si=math.cos(a),math.sin(a)
    at=lambda x,z,h:P(c[0]+x*co+z*si,h,c[1]-x*si+z*co);lvl=lambda x,z:y+x*tilt[0]+z*tilt[1]
    ins=lambda f:[(x*(1-f*2/w),z*(1-f*2/d)) for x,z in C];cx=at(0,0,y);th=.5 if cap!=rock else 0;top=[at(x,z,lvl(x,z)) for x,z in ins(.2)];rim=[at(x,z,lvl(x,z)-.18) for x,z in C]
    s=SCALE[cap];k.face(cap,top,[(p.x/s,p.z/s) for p in top],V((0,1,0)))
    def band(A,B,g,up=0):
        s=SCALE[g];u=0
        for j in range(n):
            m=(j+1)%n;l=(A[m]-A[j]).length;f=[A[j],A[m],B[m],B[j]];o=sum(f,V())/4-cx;k.face(g,f,[(u/s,A[j].y/s),((u+l)/s,A[m].y/s),((u+l)/s,B[m].y/s),(u/s,B[j].y/s)],V((o.x,0,o.z)).normalized()+V((0,up,0)));u+=l
    band(top,rim,cap,1);body=rim
    if th:
        low=[at(x,z,lvl(x,z)-.18-th) for x,z in C];band(rim,low,cap);body=[at(x,z,lvl(x,z)-.18-th) for x,z in ins(.2)]
        s=SCALE[cap]
        for j in range(n if under else 0):m=(j+1)%n;f=[low[j],low[m],body[m],body[j]];k.face(cap,f,[(p.x/s,p.z/s) for p in f],V((0,-1,0)))
    band(body,[at(x,z,foot) for x,z in ins(-.12)],rock)
def flanks(b):   # lebar bukit di sisi kiri & kanan tanjakan (balok "Flank" dari island_kit.flank)
    R=rot(b.get('Yaw')).transposed();w={-1:0,1:0}
    for f in BL:
        if f['Name']!='Flank' or abs(f['Position'][1]-b['Position'][1])>.05:continue
        q=R@(V(f['Position'])-V(b['Position']));s=1 if q.x>0 else -1;W=f['Size'][0] if s>0 else f['Size'][2]
        if abs(q.z)<.1 and abs(abs(q.x)-(b['Size'][0]+W)/2)<.1:w[s]=W
    return w
LAID=[]   # bongkah bukit yang sudah ditaruh (semua tanjakan): (pusat dunia, sumbu x, sumbu z, w, d, y, tilt)
def settle(P,c,w,d,y,yaw,tilt,H,walk):   # tinggi terdekat yang permukaannya tidak hampir berimpit dengan bongkah tetangga
    a=math.radians(yaw);co,si=math.cos(a),math.sin(a);o=P(c[0],0,c[1]);ex=P(c[0]+co,0,c[1]-si)-o;ez=P(c[0]+si,0,c[1]+co)-o
    near=[t for t in LAID if (V((t[0].x-o.x,0,t[0].z-o.z))).length<(math.hypot(w,d)+math.hypot(t[3],t[4]))/2 and abs(t[5]-y-o.y)<1.6];pts=[]
    for i in range(-5,6):
        for j in range(-4,5):
            u,v=i/10*w*1.04,j/8*d*1.04;q=o+ex*u+ez*v
            for t in near:
                r=q-t[0];lx,lz=r.x*t[1].x+r.z*t[1].z,r.x*t[2].x+r.z*t[2].z
                if abs(lx)<t[3]*.53 and abs(lz)<t[4]*.53:pts.append(t[5]+lx*t[6][0]+lz*t[6][1]-(o.y+u*tilt[0]+v*tilt[1]))
    best=None
    for e in (0,-.1,.1,-.2,.2,-.3,.3,-.4,.4)+(() if walk else (-.5,.5,-.6,.6,-.7,.7)):
        z=min(y+e,H-.12);bad=sum(abs(h-z-g)<.125 for h in pts for g in (0,))
        if best is None or bad<best[0]:best=(bad,z)
        if not bad:break
    LAID.append((V((o.x,0,o.z)),ex,ez,w,d,best[1]+o.y,tilt));return best[1]
def mound(k,b,F):   # bukit berundak: tiap tingkat satu lingkar bongkah yang membungkus dari dinding ke dinding, panjang & tingginya acak
    R=rot(b.get('Yaw'));o=V(b['Position']);W,H,L=b['Size'];rr=random.Random(round(o.x*7+o.z*13+H*101)+1009*SLOPE_SEED.get(f'{NAME} {o.x:.1f} {o.z:.1f}',0));P=lambda x,y,z:R@V((x,y,z))+o
    n=max(round(H/.95),2);n+=n%2;sand=_foot_tone(b)=='Sand';rock='RockDark' if b.get('Tone')=='RockDark' else 'Rock';last=''
    for i in range(n):
        q=i/n;mid=(i+.5)/n;zf=-L/2+q*L;xl,xr=-W/2-F[-1]*(1-q),W/2+F[1]*(1-q);T=dict(f=L/n,l=F[-1]/n,r=F[1]/n)
        cl,cr=[min(w*(1-q)*.5,(L/2-zf)*.55,5.5) if w else 0 for w in(F[-1],F[1])]   # sudut membulat
        path=[]
        if F[-1]:path+=[((xl,L/2+.3),(xl,zf+cl),'l'),((xl,zf+cl),(xl+cl,zf),'f')]
        path+=[((xl+cl,zf),(xr-cr,zf),'f')]
        if F[1]:path+=[((xr-cr,zf),(xr,zf+cr),'f'),((xr,zf+cr),(xr,L/2+.3),'r')]
        # samping: undakan besar setiap dua tingkat, jadi terbaca bukit; bagian yang dijalani tetap rapat supaya kaki pas dengan kolisinya
        if i%2:path=[(tuple(Vector((max(min(u.x,W/2+.8),-W/2-.8),u.y)) for u in map(Vector,(p_,q_)))+(kd,)) for p_,q_,kd in path if kd=='f']
        j=0
        for p_,q_,kind in path:
            p_,q_=Vector(p_),Vector(q_);d=q_-p_;l=d.length
            if l<.8:continue
            d/=l;inn=Vector((-d.y,d.x));m=max(1,round(l/(rr.uniform(6.4,9.6) if kind=='f' and abs((p_+q_).x/2)<W/2 else rr.uniform(6.5,11))));cut=[0]+sorted((e+rr.uniform(-.28,.28))/m for e in range(1,m))+[1]
            for u,v in zip(cut,cut[1:]):
                j+=1;walk=kind=='f' and abs(((p_+d*l*(u+v)/2).x))<W/2
                if not walk and i<n-2 and rr.random()<.12:continue   # tingkat yang hilang: undakan samping tidak seragam
                w=(v-u)*l+rr.uniform(.7,1.5);dep=T[kind]*(1 if walk else globals().get('MOUND_DEEP',2))+1.5+rr.uniform(0,.7);out=rr.uniform(-.25,.55) if walk else rr.uniform(-.7,1.3)
                c=p_+d*l*(u+v)/2+inn*(dep/2-out);y=min((mid if walk else mid+.5/n)*H+((-.15,.02,.19)[(i+j)%3] if walk else (-.42,-.05,.3)[(i//2*2+j)%3])+rr.uniform(-.03,.03),H-.12-.1*(j%2))
                opts=('Sand','Rock','Sand') if sand and mid<.4 else ('Grass','Grass','Grass','Rock');cap=rr.choice([e for e in opts if e!=last or e!='Rock'] or ['Grass']);last=cap;cap=rock if cap=='Rock' else cap
                yaw=math.degrees(math.atan2(inn.x,inn.y))+rr.uniform(-9,9)
                if inn.y<.5:c.y=min(c.y,L/2-.2)
                tilt=(rr.uniform(-.02,.02),rr.uniform(.02,.05));y=settle(P,c,w,dep,y,yaw,tilt,H,walk)
                chunk(k,P,(c.x,c.y),w,dep,y,-.75,yaw,tilt,cap,rock,rr,False)
    for s in(-1,1):   # batu lepas di kaki bukit
        if not F[s]:continue
        for _ in range(3 if H>6 else 1):   # bongkah tertanam di lereng, sebagian besar terpendam
            t=rr.uniform(-.2,.42);e=rr.uniform(.25,.8);hx=min(t+.5,1-e)*H;u=rr.uniform(1.3,2.5)*(1 if H>6 else .6);cobble(k,P(s*(W/2+F[s]*e),hx-.5,L*t),u,u*rr.uniform(.6,.85),rr,rr.choice(('Rock','RockDark')))
        for _ in range(2):   # batu lepas di kaki bukit
            t=rr.uniform(-.45,.3);x=s*(W/2+F[s]*(.5-t)+rr.uniform(.2,1.2));u=rr.uniform(.6,1.25);cobble(k,P(x,-.35,L*t),u,u*rr.uniform(.55,.8),rr,rr.choice(('Rock','RockDark')))
def incline(k,b):   # pijakan-pijakan kecil bergaya balok teras: lebar, tinggi, arah, & kemiringannya berbeda-beda; kolisinya tetap tanjakan
    F=flanks(b)
    if F[-1] or F[1]:return mound(k,b,F)
    R=rot(b.get('Yaw'));o=V(b['Position']);W,H,L=b['Size'];rr=random.Random(round(o.x*7+o.z*13+H*101)+1009*SLOPE_SEED.get(f'{NAME} {o.x:.1f} {o.z:.1f}',0));P=lambda x,y,z:R@V((x,y,z))+o
    n=max(round(H/.82),2);r=H/n;d=L/n;sand=_foot_tone(b)=='Sand';side=rr.choice((-1,1));last=None
    for i in range(n):
        q=(i+.5)/n;y=q*H;z=-L/2+(i+.5)*d;rock='RockDark' if b.get('Tone')=='RockDark' else 'Rock';cut=rr.uniform(.30,.44)*side*(1 if i%2 else -1);x0=-W/2-.3;x1=W/2+.3;m=cut*W*.5
        parts=[(x0,m+.25,rr.uniform(-.05,.17)),(m-.25,x1,rr.uniform(-.21,-.09))] if W>8 else [(x0,x1,0)]
        if rr.random()<.5:parts=[(a,e,-h) for a,e,h in parts]
        ahead=rr.random()<.5   # satu pijakan selalu lebih maju daripada sebelahnya
        for j,(a,e,h) in enumerate(parts):
            a+=rr.uniform(-.4-1.0*(1-q),.7) if j==0 else 0;e+=rr.uniform(-.7,.4+1.0*(1-q)) if j==len(parts)-1 else 0
            c=[g for g in(('Sand','Rock','Sand') if sand and q<.5 else ('Grass','Rock','Grass','Grass')) if g!=last or g=='Grass'];cap=rr.choice(c or ['Rock']);cap=rock if cap=='Rock' else cap;last='Rock' if cap==rock else cap
            zc=z+d*.32+((-.42,.16) if (j==0)==ahead else (.16,-.42))[0]*rr.uniform(.6,1.);dep=d*1.0+1.5+rr.uniform(-.1,.5);yy=min(y+h,H-.12)
            chunk(k,P,((a+e)/2,min(zc,L/2-dep/2+.5)),e-a,dep,yy,-.75,rr.uniform(-9,9),(rr.uniform(-.022,.022),rr.uniform(.02,.075)),cap,rock,rr)
    for s in(-1,1):   # sedikit batu lepas di tepinya
        if rr.random()<.75:z=rr.uniform(-L*.45,L*.25);u=rr.uniform(.55,1.0);cobble(k,P(s*(W/2+rr.uniform(.1,.6)),H*(z/L+.5)-.35,z),u,u*rr.uniform(.55,.8),rr,rr.choice(('Rock','RockDark')))
