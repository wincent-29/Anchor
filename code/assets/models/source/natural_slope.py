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
    return best[1]
def chunk(k,P,c,w,d,y,foot,yaw,tilt,cap,rock,rr):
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
        for j in range(n):m=(j+1)%n;f=[low[j],low[m],body[m],body[j]];k.face(cap,f,[(p.x/s,p.z/s) for p in f],V((0,-1,0)))
    band(body,[at(x,z,foot) for x,z in ins(-.12)],rock)
def incline(k,b):   # pijakan-pijakan kecil bergaya balok teras: lebar, tinggi, arah, & kemiringannya berbeda-beda; kolisinya tetap tanjakan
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
