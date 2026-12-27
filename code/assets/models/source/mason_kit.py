# Kit batu potong & lantai bersama untuk island_extra_*.py: masonry (tembok batu tak seragam), quad, slab (poligon ditebalkan), flag (ubin murah), ground (cari lantai datar).
# Juga prune (buang muka terkubur), lawns (rumput semua tingkat satu mesh), pavers (batu pijakan murah).
# Jalankan SESUDAH cliff_kit.py; butuh bahan 'Stone' di MATS. Isinya disalin dari Lighthouse Point & Shipbreaker Yard (keduanya masih memakai salinannya sendiri).
def masonry(k,W,ax,u0,u1,y0,y1,v0,v1,yaw,g='Stone',course=2.1,wide=4.0,ragged=0):   # tembok batu potong tak seragam; ax=0 sepanjang x lokal
    y=y0;j=0;r=k.r;gone=[]
    while y<y1-.3:
        t=min(course*r.uniform(.88,1.12),y1-y);t=y1-y if y1-y-t<.8 else t;n=max(round((u1-u0)/wide),1);c=[u0]+[u0+(u1-u0)*(i+(.25 if j%2 else -.2)+r.uniform(-.1,.1))/n for i in range(1,n)]+[u1]
        now=[]
        for i,(a,b) in enumerate(zip(c,c[1:])):
            if sum(max(min(b,q)-max(a,p),0) for p,q in gone)>.3*(b-a) or ragged and y>y1-ragged and r.random()<.34+.25*(y>y1-ragged/2):now.append((a,b));continue
            e=.05+.09*((i+j)%2);p=((a+b)/2,y+t/2,(v0+v1)/2);h=((b-a)/2-.04,t/2-.03,(v1-v0)/2+e)
            stone(k,W(*(p if ax==0 else (p[2],p[1],p[0]))),yaw,h if ax==0 else (h[2],h[1],h[0]),.16,g)
        y+=t;j+=1;gone=now
def quad(k,g,P,out,s=None):   # bidang datar, UV menurut arah bidangnya
    s=s or SCALE[g];n=(V(P[1])-V(P[0])).cross(V(P[2])-V(P[0])).normalized();u=UP.cross(n) if abs(n.y)<.9 else V((1,0,0));u=u.normalized();v=n.cross(u);k.face(g,[V(p) for p in P],[(V(p).dot(u)/s,V(p).dot(v)/s) for p in P],out)
def slab(k,g,P,d,s=None):   # poligon datar ditebalkan sejauh d
    P=[V(p) for p in P];Q=[p+d for p in P];c=sum(P,V())/len(P);quad(k,g,P,-d,s);quad(k,g,Q,d,s)
    for a,b,e,f in zip(P,P[1:]+P[:1],Q,Q[1:]+Q[:1]):quad(k,g,[a,b,f,e],(a+b)/2-c,s)
def ground():   # tinggi lantai bila seluruh lingkaran jari-jari q datar; None di tanjakan, tepi, atau dekat benda
    T=[(b,rot(b.get('Yaw')).transposed()) for b in BL if b['Name'] in('Terrace','Pad') or b.get('Shape')=='Ramp'];busy=[(b,rot(b.get('Yaw')).transposed()) for b in BL if b['Name'] in('Boulder','Peak','TreeTrunk','LampPost','Pillar','Dais','CampLog','FirePedestal','TowerWall','HallWall')]
    def f(x,z,q):
        H_=[]
        for dx,dz in((0,0),(q,0),(-q,0),(0,q),(0,-q)):
            t=0
            for b,M in T:
                p=M@V((x+dx-b['Position'][0],0,z+dz-b['Position'][2]))
                if abs(p.x)<b['Size'][0]/2 and abs(p.z)<b['Size'][2]/2:t=max(t,99 if b.get('Shape') else b['Position'][1]+b['Size'][1])
            H_.append(t)
        if max(H_)>min(H_)+.01 or max(H_)>50:return None
        for b,M in busy:
            p=M@V((x-b['Position'][0],0,z-b['Position'][2]))
            if abs(p.x)<b['Size'][0]/2+q and abs(p.z)<b['Size'][2]/2+q:return None
        return H_[0]
    return f
def prune():   # muka yang tidak pernah terlihat dibuang: di bawah tanah, terkubur di dalam teras, atau di bawah hamparan rumput puncaknya sendiri
    def box(b):y=math.radians(b.get('Yaw') or 0);return b['Position'][0],b['Position'][2],math.cos(y),math.sin(y),b['Size'][0]/2,b['Size'][2]/2,tops(b)
    def in_(B,P,pad):
        x0,z0,c,s,w,d,_=B
        return all(abs((p.x-x0)*c-(p.z-z0)*s)<w-pad and abs((p.x-x0)*s+(p.z-z0)*c)<d-pad for p in P)
    T=[box(b) for b in BL if b['Name']=='Terrace'];M_=[box(b) for b in BL if massy(b)];n=m=0
    def hid(P,cliff):
        y0,y1=min(p.y for p in P),max(p.y for p in P)
        if y1<-.45 and all(abs(p.x)<GR[0]/2-2 and abs(p.z)<GR[2]/2-2 for p in P):return True
        return any(y1<B[6]-1.5 and in_(B,P,.6) for B in T) or cliff and any(B[6]-2.7<y0 and y1<B[6]-.4 and in_(B,P,1.4) for B in M_)
    for name,k in KS.items():
        if name=='Ground':continue   # ukurannya acuan letak (ANCHOR_CENTER)
        for g in k.f:n+=len(k.f[g]);k.f[g]=[f for f in k.f[g] if not hid(f[0],name.startswith('Cliff'))];m+=len(k.f[g])
    print('MASSA tampak',m,'dari',n)
def lawns():   # sama dengan cliff_kit, tetapi semua tingkat dalam satu mesh (segitiganya sedikit, menghemat draw call)
    lv={}
    for b in BL:
        if b['Name']=='Terrace':lv.setdefault(round(tops(b),2),[]).append(rect(b))
    for y,q in lv.items():sheet(ks('Lawn'),'Grass',merged(q,.62),y-1.4,y+.02,.24)
def pavers():   # sesudah ini island_model.py hanya menaruh batu pijakan ke Beacon: balok 9 muka, bukan 26
    global stone
    def stone(k,c,yaw,h,ch=.1,g='Rock'):
        R=rot(yaw);c=V(c);o=k.r.uniform(0,9);k.r.uniform(0,9);s=SCALE[g];Q=[(-1,-1),(1,-1),(1,1),(-1,1)];ring=lambda f,y:[c+R@V((x*(h[0]-f),y,z*(h[2]-f))) for x,z in Q]
        T,M,B=ring(.14,h[1]),ring(0,h[1]-.12),ring(0,-h[1]);k.face(g,T,[(p.x/s+o,p.z/s) for p in T],V((0,1,0)))
        for A,C,u in((T,M,1),(M,B,0)):
            for i in range(4):j=(i+1)%4;f=[A[i],A[j],C[j],C[i]];m=sum(f,V())/4-c;k.face(g,f,[(p.x/s+o,p.z/s+p.y/s) for p in f],V((m.x,0,m.z)).normalized()+V((0,u,0)))
