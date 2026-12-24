# Batu alam yang berdiri (Boulder, Peak, Corner, BendRock) untuk semua pulau. Dijalankan di ruang nama island_model.py.
# Aturan (user 2026-12-24): batu TIDAK BOLEH tampak buatan manusia: bukan balok bertumpuk, tanpa sambungan mendatar, tanpa
# sisi tegak-lurus sejajar. Caranya: tiap bongkah dipahat dari satu massa dengan bidang miring acak (sisi agak miring, sudut
# terpotong, puncak menyempit), ditemani bongkah pendamping yang menembusnya & pecahan kecil di kaki.
# Kolisinya tetap balok plan, jadi setinggi pemain mesh harus dekat dengan balok itu: rock_check() memeriksa keduanya.
BOXY,OUTMAX,GAPMAX=.12,1.35,1.7   # bagian wajah lurus-sejajar balok; mesh menonjol / kurang dari kolisi (stud), setinggi pemain
SKIP=[0]
ROCKS=[]   # (nama, balok, wajah batu [(titik, normal)])
def carve(planes,lim):   # irisan setengah-ruang (normal, titik) -> bmesh cembung
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=2*lim)
    for n,p in planes:
        g=bm.verts[:]+bm.edges[:]+bm.faces[:];cut=bmesh.ops.bisect_plane(bm,geom=g,plane_co=p,plane_no=n,clear_outer=True)['geom_cut']
        e=[q for q in cut if isinstance(q,bmesh.types.BMEdge)]
        if e:bmesh.ops.holes_fill(bm,edges=e,sides=0)
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.06);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);return bm
def dirv(yaw,pitch):a,b=math.radians(yaw),math.radians(pitch);return V((math.cos(a)*math.cos(b),math.sin(b),math.sin(a)*math.cos(b)))
def mass(r,hw,hd,y0,y1,head,flat,keep=()):   # bidang pahat satu bongkah; head = tinggi yang harus dekat dengan kolisi
    P=[(V((0,-1,0)),V((0,y0,0)))];H=y1-max(y0,0);sup=lambda a:abs(math.cos(math.radians(a)))*hw+abs(math.sin(math.radians(a)))*hd;piv=min(head*.4,2.6)
    for i in range(4):   # sisi: dua bidang yang membentuk rusuk tak beraturan, kaki lebih lebar daripada puncak
        a=i*90;w=hd if i%2==0 else hw;e=hw if i%2==0 else hd;s=r.choice((-1,1));t=dirv(a+90,0)
        f=min(1,5.5/w)
        for q,(lo,hi) in((s,(6*f,13*f)),(-s,(12*f,22*f))):
            P.append((dirv(a+q*r.uniform(lo,hi),r.uniform(5,17 if w<5 else 11)),dirv(a,0)*(e+r.uniform(.15,.45)-max(max(hw,hd)-4,0)*.14)+t*q*w*r.uniform(.05,.35)+V((0,piv,0))))
    for i in range(4):   # sudut tegak terpotong
        a=math.degrees(math.atan2((1,1,-1,-1)[i]*hd,(1,-1,-1,1)[i]*hw))+r.uniform(-12,12);P.append((dirv(a,r.uniform(4,20)),dirv(a,0)*(sup(a)*r.uniform(.88,.97))+V((0,piv,0))))
    n=4 if H<16 else 6;o=r.uniform(0,360)
    for i in range(n):   # bahu miring
        a=o+360*i/n+r.uniform(-25,25);d=min(H*r.uniform(.12,.38),6) if not flat else min(r.uniform(.8,2.6),H*.45);P.append((dirv(a,r.uniform(25,55)),dirv(a,0)*sup(a)*r.uniform(.74,.95)+V((0,y1-d,0))))
    a=r.uniform(0,360)   # satu rompalan besar: siluet tidak pernah simetris
    P.append((dirv(a,r.uniform(36,50)),dirv(a,0)*sup(a)*r.uniform(.72,.86)+V((0,y1-(min(H*r.uniform(.42,.55),9) if not flat else min(H*.3,4)),0))))
    P.append((dirv(a+r.uniform(130,230),90-(r.uniform(2,4) if flat else r.uniform(9,18))),V((0,y1,0))))
    for i,(n,p) in enumerate(P[1:],1):   # bidang tidak boleh memotong tumpuan tanaman di puncak: ditegakkan dulu, lalu digeser
        over=lambda n:max([(q-p).dot(n) for q in keep] or [0])
        while over(n)>0 and n.y>.03 and i<=12:n=V((n.x,n.y*.7,n.z)).normalized()
        P[i]=(n,p+n*max(over(n),0))
    return P
from mathutils import noise as NOISE
def weather(bm,seed,edge=3.1,amp=.34):   # permukaan pecah tak beraturan: jaring rapat yang digeser derau besar + kecil
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    for _ in range(6):
        L=[e for e in bm.edges if e.calc_length()>edge and max(v.co.y for v in e.verts)>-2]
        if not L:break
        bmesh.ops.subdivide_edges(bm,edges=L,cuts=1);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
    bm.normal_update();S_=V((seed*1.7%97,seed*2.3%89,seed*.9%83))
    for v,n in [(v,v.normal.copy()) for v in bm.verts]:
        q=v.co*.27+S_;d=NOISE.noise(q)*amp*1.5+NOISE.noise(v.co*.75+S_)*amp*.7;v.co+=n*d+V((NOISE.noise(q+V((9,0,0))),NOISE.noise(q+V((0,9,0)))*.6,NOISE.noise(q+V((0,0,9)))))*amp*.6
    bm.normal_update()
# Nomor pahatan yang lolos disimpan di folder kerja (crag_cache.json): batu yang tidak berubah tidak dicari ulang dari nol.
# Hasil simpanan tetap diukur ulang; bila tidak lolos lagi, pencarian penuh diulang.
import json as _json,hashlib as _hash
_CRAG=f'{SCR}/crag_cache.json'
try:CRAG_T=_json.load(open(_CRAG))
except Exception:CRAG_T={}
def crag(k,b,top,g,green=False):   # coba beberapa pahatan (tetap sama tiap dijalankan), ambil yang pertama lolos rock_measure
    best=None;key=_hash.md5(repr((ID,b,top,g,green)).encode()).hexdigest();hit=CRAG_T.get(key)
    for t in ([hit] if hit is not None else [])+list(range(400)):
        n={q:len(f) for q,f in k.f.items()};R_=carve_crag(k,b,top,g,green,t);m=rock_measure(R_);new={q:f[n[q]:] for q,f in k.f.items()}
        for q in k.f:del k.f[q][n[q]:]
        s=max(m[0]/BOXY,m[1]/OUTMAX,m[2]/GAPMAX);z=hanging(R_) if s<=1 else 0;z=z*3 if z else stacked(R_[5]) if s<=1 else 0;s=s if not z else 1.02+.05*z
        if best is None or s<best[0]:best=(s,R_,new)
        if s<=1:
            if hit!=t:CRAG_T[key]=t;_json.dump(CRAG_T,open(_CRAG,'w'))
            break
    for q,f in best[2].items():k.f[q]+=f
    for _ in range(4):   # wajah tersembunyi yang ternyata masih terlihat dikembalikan
        z=holes(best[1])
        for g_ in z:k.f[g_[2]].append(g_[3]);best[1][5].append(g_[4]);best[1][6].remove(g_)
        if not z:break
    ROCKS.append(best[1])
def holes(rock):   # wajah yang dibuang tetapi masih terlihat dari luar = lubang hitam
    from mathutils.bvhtree import BVHTree
    vs=[];ps=[];bad=[]
    for p,*_ in rock[5]:ps.append(range(len(vs),len(vs)+len(p)));vs+=p
    for q in BL:
        if q['Name']!='Terrace':continue
        c=V(q['Position']);R=rot(q.get('Yaw'));w,h,d=q['Size'];n=len(vs);vs+=[c+R@V((x*w/2,y*h,z*d/2)) for y in(0,1) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))];ps+=[[n+i for i in f] for f in((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    T=BVHTree.FromPolygons(vs,ps)
    for g in rock[6]:
        c,n=g[:2];t=n.cross(V((0,1,0)));t=t.normalized() if t.length>.1 else V((1,0,0))
        if c.y>-3 and any(T.ray_cast(c+n*.05,(n+e).normalized(),60)[0] is None for e in(V((0,0,0)),t*.7,-t*.7,V((0,.7,0)))):bad.append(g)
    return bad
def hanging(rock):   # tanaman di puncak yang tidak punya batu di bawahnya
    from mathutils.bvhtree import BVHTree
    _,b,FL,top,F,*_d=rock;o=V(b['Position']);Rt=rot(b.get('Yaw')).transposed();vs=[];ps=[];bad=0
    for p,_ in F:ps.append(range(len(vs),len(vs)+len(p)));vs+=p
    T=BVHTree.FromPolygons(vs,ps)
    for d in PLAN['Decor']:
        p=V(d['Position']);q=Rt@(p-o)
        if abs(p.y-top)>2.5 or abs(q.x)>b['Size'][0]/2 or abs(q.z)>b['Size'][2]/2:continue
        c=V((o.x-p.x,0,o.z-p.z));c=c.normalized() if c.length>.1 else V((1,0,0));side=V((-c.z,0,c.x))
        for e in(V((0,0,0)),c*1.2,-c*.6,side*.9,-side*.9):
            h=T.ray_cast(p+e+V((0,3,0)),V((0,-1,0)),9);bad+=not h[0] or h[0].y<p.y-1.1
    return bad
def stacked(F):   # jumlah wajah bongkah berbeda yang searah & hampir sebidang (bakal berkedip)
    from mathutils.kdtree import KDTree
    C=[sum(p,V())/len(p) for p,_,_ in F];T=KDTree(len(C));bad=0
    for i,c in enumerate(C):T.insert(c,i)
    T.balance()
    def over(c,p,n):   # titik c jatuh di dalam wajah p bila dilihat searah n
        return all((b-a).cross(c-a).dot(n)>-.02 for a,b in zip(p,p[1:]+p[:1])) or all((b-a).cross(c-a).dot(n)<.02 for a,b in zip(p,p[1:]+p[:1]))
    def lap(i,j,n):
        P,Q=F[i][0],F[j][0];return any(over(c,Q,n) for c in[C[i]]+[C[i].lerp(p,.8) for p in P]) or any(over(c,P,n) for c in[C[j]]+[C[j].lerp(p,.8) for p in Q])
    for i,(_,n,t) in enumerate(F):
        for c,j,_d in T.find_range(C[i],2.2):
            if j>i and n.dot(F[j][1])>.985:
                d=abs((c-C[i]).dot(n));bad+=(d<.12 if F[j][2]!=t else t[1]=='Grasstepi' and .03<d<.12) and lap(i,j,n)
    return bad
def carve_crag(k,b,top,g,green,attempt):   # satu balok plan -> satu gugus batu alam
    seed=attempt*1009+sum(map(ord,b['Name']))+int(abs(b['Position'][0])*31+abs(b['Position'][2])*17);r=random.Random(seed)
    W,_,D=b['Size'];o=V(b['Position']);base=o.y-.5;R=rot(b.get('Yaw'));Rt=R.transposed();FL=max([0]+[q['Position'][1]+q['Size'][1] for q in BL if q['Name'] in('Terrace','Fill') and all(abs(v)<=s/2+.5 for v,s in zip((rot(q.get('Yaw')).transposed()@(o-V(q['Position'])))[::2],q['Size'][::2]))])
    H=top-FL;faces=[];solid=[];drawn=[];gone=[];tag=[0]
    deco=[Rt@(V(d['Position'])-o) for d in PLAN['Decor'] if abs(d['Position'][1]-top)<2.5]
    deco=[d for d in deco if abs(d.x)<W/2 and abs(d.z)<D/2]
    def emit(P,c,yaw,mat_,small=False,grass_=False,me=-1):
        tag[0]+=1;M=rot(yaw);bm=carve(P,60);weather(bm,seed+len(faces),.99 if small else 2.9+max(W,D)*.13,.1 if small else .34)
        W_=lambda v:R@(M@v+c)+V((o.x,FL,o.z));turf={f for f in bm.faces if grass_ and f.normal.y>.87 and f.calc_center_median().y>P[-1][1].y-5}
        def put(g_,p,n,rim=''):
            s=SCALE[g_]
            if abs(n.y)>.8:uv=[(q.x/s,q.z/s) for q in p]
            else:t=V((0,1,0)).cross(V((round(n.x*1.5),0,round(n.z*1.5))) if abs(n.x)+abs(n.z)>.6 else n).normalized();uv=[(q.dot(t)/s+seed%7*.13,q.y/s) for q in p]
            k.face(g_,p,uv,n);drawn.append((p,n,(tag[0],g_+rim)))
        lift={v:v.co+V((0,.42,0))+V((v.co.x,0,v.co.z)).normalized()*.3 for f in turf for v in f.verts}
        for f in bm.faces:
            n=(R@(M@f.normal)).normalized()
            if f.calc_area()<.003 or (n.y<-.95):continue
            p=[W_(v.co) for v in f.verts]
            put(mat_,p,n)
            if covered(p) or buried(p,me):gone.append((sum(p,V())/len(p),n,mat_,k.f[mat_].pop(),drawn.pop()))
            faces.append((p,n))
            if f in turf:put('Grass',[W_(lift[v]) for v in f.verts],n)
        for e in {e for f in turf for e in f.edges}:   # tepi rumput setebal dedaunan, mengikuti pecahan batunya
            if sum(f in turf for f in e.link_faces)==1:
                u,v=e.verts;f=next(f for f in e.link_faces if f in turf);m=(u.co+v.co)/2-f.calc_center_median();m.y=0
                x=[lift[u],lift[v],lift[v]-V((0,.75,0)),lift[u]-V((0,.75,0))];put('Grass',[W_(q) for q in x],(R@(M@m)).normalized(),'tepi')
        bm.free()
    slabs=[(V(q['Position']),rot(q.get('Yaw')).transposed(),q['Size']) for q in BL if q['Name']=='Terrace']
    def covered(p):   # seluruh wajah ada di dalam satu teras
        return any(all(q.y<c.y+S_[1]-.5 and abs((M@(q-c)).x)<S_[0]/2-.4 and abs((M@(q-c)).z)<S_[2]/2-.4 for q in p) for c,M,S_ in slabs)
    def buried(p,me):   # wajah yang seluruhnya di dalam bongkah lain tidak pernah terlihat
        for i,(P,c,M) in enumerate(solid):
            if i!=me and all((M.transposed()@(Rt@(q-V((o.x,FL,o.z)))-c)-a).dot(n)<-1 for q in p for n,a in P):return True
    # bongkah utama: batu lebar dibagi beberapa bongkah berbeda tinggi yang saling menembus
    L=max(W,D);S=min(W,D);ax=0 if W>=D else 2;n=1 if L<11 or (H<12 and L/S<1.5) else 2 if L<17 else 3;cols=[]
    cut=[0]+sorted((i+r.uniform(-.14,.14))/n for i in range(1,n))+[1];keep=r.randrange(n)
    for i in range(n):
        lo,hi=(cut[i]-.5)*L-(.9 if i else 0),(cut[i+1]-.5)*L+(.9 if i<n-1 else 0);c=V((0,0,0));c[ax]=(lo+hi)/2;h=[W/2,D/2];h[ax//2]=(hi-lo)/2
        full=i==keep or any(lo<=d[ax]<=hi for d in deco);cols.append((c,h[0],h[1],H if full else H*r.uniform(.78,.9)))
    def grounded(c,s):   # pecahan harus menapak lantai yang sama; di bibir teras ia akan melayang
        def on(w):return any(abs(q['Position'][1]+q['Size'][1]-FL)<.7 and all(abs(v)<e/2 for v,e in zip((rot(q.get('Yaw')).transposed()@(w-V(q['Position'])))[::2],q['Size'][::2])) for q in BL if q['Name'] in('Terrace','Fill','Pad','Shore')) or (abs(FL)<.7 and abs(w.x)<GR[0]/2 and abs(w.z)<GR[2]/2)
        return all(on(R@c+o+V((x*s,0,z*s))) for x,z in((1,0),(-1,0),(0,1),(0,-1)))
    low=H<2.5   # batu pijakan rendah: satu lempeng alami, puncaknya tetap bisa diinjak
    if low:cols=[(V((0,0,0)),W/2,D/2,H)]
    J=[(mass(r,hw,hd,base-FL,h,min(H,7),green or bool(deco),[d+V((x,h+FL-o.y-d.y-.45,z))-c-V((0,FL-o.y,0)) for d in deco if abs(d.x-c.x)<=hw+.1 and abs(d.z-c.z)<=hd+.1 for x in(-1.1,1.1) for z in(-1.1,1.1)]),c,0,g,False,green or bool(deco)) for c,hw,hd,h in cols]
    if low:J=[(mass(r,W/2,D/2,base-FL,H,H,True),V((0,0,0)),0,g,True)]
    for q_ in range(0 if low else 1 if L<9 else 2):   # bongkah pendamping: lebih rendah, bersandar & menyembul dari sisi
        a=r.uniform(0,360);q=dirv(a,0);h=H*r.uniform(.3,.58);s=S*r.uniform(.27,.38);m=1/max(abs(q.x)/(W/2),abs(q.z)/(D/2));J.append((mass(r,s,s*r.uniform(.75,1.1),base-FL,h,min(h,5),False),q*max(m-max(s*.7,s-.6),0),r.uniform(0,90),g))
    solid+=[(j[0],j[1],rot(j[2])) for j in J]
    for i,j in enumerate(J):emit(*j,me=i)
    for _ in range(3 if L<11 else 5):   # pecahan di kaki, setengah tertanam
        a=r.uniform(0,360);q=dirv(a,0);s=r.uniform(.6,1.2);m=1/max(abs(q.x)/(W/2),abs(q.z)/(D/2));c=q*(m+s*.45);w=R@c+o
        if not grounded(c,s):SKIP[0]+=1;continue
        if any(z.get('Shape')=='Ramp' and all(abs(v)<=e/2+1.2 for v,e in zip((rot(z.get('Yaw')).transposed()@(w-V(z['Position'])))[::2],z['Size'][::2])) for z in BL):continue
        emit(mass(r,s,s*r.uniform(.7,1),-.7,s*r.uniform(.55,.9),.5,False),c,r.uniform(0,90),g,True)
    return f"{b['Name']} {b['Position'][0]:g},{b['Position'][2]:g}",b,FL,top,faces,drawn,gone
def rock_measure(rock):
    from mathutils.bvhtree import BVHTree
    _,b,FL,top,F,*_d=rock;R=rot(b.get('Yaw'));Rt=R.transposed();o=V(b['Position']);W,_,D=b['Size'];tot=box=0;vs=[];ps=[]
    for p,n in F:
        a=sum(((p[i]-p[0]).cross(p[i+1]-p[0]) for i in range(1,len(p)-1)),V()).length/2;m=Rt@n;tot+=a
        if max(abs(m.x),abs(m.y),abs(m.z))>math.cos(math.radians(4)):box+=a
        ps.append(range(len(vs),len(vs)+len(p)));vs+=p
    T=BVHTree.FromPolygons(vs,ps);out=gap=0
    for y in(1.2,3,5):
        if FL+y>top-2.5:continue
        for i in range(48):
            a=2*math.pi*i/48;q=V((math.cos(a),0,math.sin(a)));nx=abs(q.x)*D>abs(q.z)*W;m=1/max(abs(q.x)/(W/2),abs(q.z)/(D/2));h=T.ray_cast(R@(q*(m+9))+V((o.x,FL+y,o.z)),-(R@q),9+m)
            e=(9-h[3])*(abs(q.x) if nx else abs(q.z)) if h[0] else -9
            out=max(out,e-(.5 if y<2 else 0));gap=max(gap,-e-(.4 if y>4 else 0))   # kaki boleh lebih lebar, setinggi kepala boleh lebih ramping
    return box/tot,out,gap
def rock_check():   # gagal bila tampak seperti kotak, atau terlalu jauh dari kolisinya setinggi pemain
    M=[(r[0],rock_measure(r)) for r in ROCKS];bad=0
    for q in ROCKS:
        z=hanging(q)
        if z:bad+=1;print('BATU gagal',q[0],'tanaman menggantung',z)
    for q in ROCKS:
        z=holes(q)
        if z:bad+=1;print('BATU gagal',q[0],'berlubang',len(z))
    for n,(f,o,g) in M:
        if f>BOXY or o>OUTMAX or g>GAPMAX:bad+=1;print('BATU gagal',n,f'kotak {f:.0%} menonjol {o:.2f} celah {g:.2f}')
    w=[max([m[1][i] for m in M] or [0]) for i in range(3)];print('BATU',len(M),f'gagal {bad}; terburuk: kotak {w[0]:.0%}, menonjol {w[1]:.2f}, celah {w[2]:.2f} stud');return bad
