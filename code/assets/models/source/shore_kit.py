# Hamparan pasir / tanah menyatu bertepi patah: merged(persegi) -> garis tepi, sheet() -> mesh. Butuh rot(), SCALE, V, Vector.
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
def merged(rects,out,cut=1.3):   # gabungan persegi (x,z,w,d,yaw) -> garis tepi; sudutnya dipotong sedikit
    co=[];ed=[]
    for x,z,w,d,yaw in rects:
        R=rot(yaw);n=len(co)
        for a,c in((-1,-1),(1,-1),(1,1),(-1,1)):
            q=R@V((a*(w/2+out),0,c*(d/2+out)));co.append(Vector((q.x+x,q.z+z)))
        ed+=[(n+i,n+(i+1)%4) for i in range(4)]
    def inside(p):
        for x,z,w,d,yaw in rects:
            q=rot(yaw).transposed()@V((p.x-x,0,p.y-z))
            if abs(q.x)<w/2+out and abs(q.z)<d/2+out:return True
    P,_,F,*_=delaunay_2d_cdt(co,ed,[],0,1e-4);E={}
    for f in F:
        if not inside(sum((P[i] for i in f),Vector((0,0)))/len(f)):continue
        for a,b in zip(f,f[1:]+f[:1]):
            if (b,a) in E:del E[b,a]
            else:E[a,b]=1
    nxt={};loops=[]
    for a,b in E:nxt.setdefault(a,[]).append(b)
    while nxt:
        s=next(iter(nxt));L=[];c=s
        while c in nxt:
            L.append(P[c]);t=nxt[c].pop()
            if not nxt[c]:del nxt[c]
            c=t
            if c==s:break
        area=sum(a.x*b.y-b.x*a.y for a,b in zip(L,L[1:]+L[:1]))/2
        if abs(area)<14 and area<0:continue   # lubang sempit di antara pelat ditutup
        L=[p for i,p in enumerate(L) if (p-L[i-1]).length>.05]
        L=[p for i,p in enumerate(L) if abs((p-L[i-1]).normalized().cross((L[(i+1)%len(L)]-p).normalized()))>.02]
        R_=[]
        for i,p in enumerate(L):
            for q in(L[i-1],L[(i+1)%len(L)]):d=q-p;R_.append(p+d.normalized()*min(cut,d.length*.4))
        loops.append(R_)
    return loops
def inset(L,e):   # geser garis tepi ke dalam sejauh e (wilayah di kiri arah garis)
    r=[]
    for i,p in enumerate(L):
        a=(p-L[i-1]).normalized();b=(L[(i+1)%len(L)]-p).normalized();n=Vector((-a.y,a.x))+Vector((-b.y,b.x));r.append(p+n*(e*2/max(n.length_squared,1)))
    return r
def sheet(k,g,loops,y0,y1,ch):   # hamparan utuh: atas rata tanpa sambungan, tepi tebal berbevel
    sc=SCALE[g];top=[inset(L,ch) for L in loops]
    def cap(LS,y,n):
        co=[p for L in LS for p in L];ed=[];s=0
        for L in LS:ed+=[(s+i,s+(i+1)%len(L)) for i in range(len(L))];s+=len(L)
        def inside(p):return sum((co[a].y>p.y)!=(co[b].y>p.y) and p.x<(co[b].x-co[a].x)*(p.y-co[a].y)/(co[b].y-co[a].y)+co[a].x for a,b in ed)%2
        P,_,F,*_=delaunay_2d_cdt(co,ed,[],0,1e-4)
        for f in F:
            if inside(sum((P[i] for i in f),Vector((0,0)))/len(f)):k.face(g,[V((P[i].x,y,P[i].y)) for i in f],[(P[i].x/sc,P[i].y/sc) for i in f],V((0,n,0)))
    cap(top,y1,1)
    if y0>-13:cap(loops,y0,-1)
    for L,T in zip(loops,top):
        u=0
        for i in range(len(L)):
            j=(i+1)%len(L);d=L[j]-L[i];n=V((d.y,0,-d.x)).normalized();w=u+d.length
            at=lambda q,y:V((q.x,y,q.y))
            k.face(g,[at(L[i],y0),at(L[j],y0),at(L[j],y1-ch),at(L[i],y1-ch)],[(u/sc,y0/sc),(w/sc,y0/sc),(w/sc,(y1-ch)/sc),(u/sc,(y1-ch)/sc)],n)
            k.face(g,[at(L[i],y1-ch),at(L[j],y1-ch),at(T[j],y1),at(T[i],y1)],[(u/sc,(y1-ch)/sc),(w/sc,(y1-ch)/sc),(w/sc,(y1+ch*.4)/sc),(u/sc,(y1+ch*.4)/sc)],n+V((0,1,0)));u=w
