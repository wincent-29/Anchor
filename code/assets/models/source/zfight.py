# Pemeriksa permukaan bertumpuk (z-fighting), untuk SEMUA model. Aturan: vault World_Art_Rules bagian "Permukaan bertumpuk".
# Dua permukaan searah yang bertumpuk & sama-sama terlihat wajib berjarak >= GAP; bila tidak, keduanya berkedip di game.
# Pemakaian sebelum ekspor: exec file ini, lalu zcheck(objek, kotak, gap) -> berhenti dengan daftar pelanggaran.
# `kotak` = balok yang baru ada di game (kolisi yang terlihat, inti, Part kode): (nama, Matrix dunia Blender,
# ukuran xyz Blender, baji). Baji = WedgePart: sisi tegaknya di +Z Roblox (-Y Blender). Lihat game_box().
import bpy,math,sys
from collections import Counter,defaultdict
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
GAP=.1          # stud; jarak terkecil antarpermukaan searah yang bertumpuk
AREA=.02        # stud persegi; tumpukan lebih kecil dari ini tidak terlihat
SEAM=.15        # stud persegi; batas untuk dua muka yang berbagi titik (sambungan permukaan melengkung, bukan lapisan)
REACH=1.5       # stud; celah lebih sempit dari ini tidak bisa dilihat kamera
def _clip(P,Q):   # irisan dua poligon cembung 2D (Q berlawanan jarum jam)
    for i in range(len(Q)):
        a,b=Q[i],Q[(i+1)%len(Q)];ex,ey=b[0]-a[0],b[1]-a[1];out=[];f=lambda p:ex*(p[1]-a[1])-ey*(p[0]-a[0])
        for j in range(len(P)):
            p,q=P[j],P[(j+1)%len(P)];u,v=f(p),f(q)
            if u>=0:out.append(p)
            if (u>0>v) or (u<0<v):t=u/(u-v);out.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        P=out
        if len(P)<3:return []
    return P
def _area(P):return sum(P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1] for i in range(len(P)))/2
def game_box(name,pos,size,yaw=0,wedge=False):   # dari angka Roblox: pos = pusat balok, yaw derajat
    M=Matrix.Rotation(math.radians(yaw or 0),4,'Z');M.translation=Vector((pos[0],-pos[2],pos[1]));return name,M,(size[0],size[2],size[1]),wedge
def zfind(objs,boxes=(),gap=GAP,hot=None):   # hot = daftar kotak (min,max) Blender: hanya pasangan yang salah satunya menyentuh kotak itu yang diperiksa (dipakai znudge.py)
    F=[];vs=[];ps=[]   # wajah: (nama, titik, normal, d)
    def add(name,pts):
        n=Vector((0,0,0))
        for i in range(len(pts)):n+=pts[i].cross(pts[(i+1)%len(pts)])
        if n.length<1e-5:return
        n.normalize();ps.append(range(len(vs),len(vs)+len(pts)));vs.extend(pts);F.append((name,pts,n,sum(p.dot(n) for p in pts)/len(pts)))
    for o in objs:
        M=o.matrix_world;me=o.data;me.calc_loop_triangles();flat={}
        for p in me.polygons:
            pts=[M@me.vertices[i].co for i in p.vertices];n=(M.to_3x3()@p.normal).normalized()
            if len(pts)<5 and max(abs((q-pts[0]).dot(n)) for q in pts)<.002:add(o.name,pts);flat[p.index]=1
        for t in me.loop_triangles:
            if t.polygon_index not in flat:add(o.name,[M@me.vertices[i].co for i in t.vertices])
    for name,M,s,wedge in boxes:
        x,y,z=[q/2 for q in s];P=[M@Vector(q) for q in((-x,y,-z),(x,y,-z),(x,-y,-z),(-x,-y,-z),(-x,y,z),(x,y,z),(x,-y,z),(-x,-y,z))]
        f=((3,2,1,0),(0,1,2,3)[::-1],(4,7,6,5),(0,4,5,1),(3,2,6,7),(0,3,7,4),(1,5,6,2))[1:] if not wedge else((0,1,2,3),(0,3,7),(1,6,2),(3,2,6,7),(0,7,6,1))
        c=sum(P,Vector())/8 if not wedge else sum((P[i] for i in(0,1,2,3,6,7)),Vector())/6
        for q in f:
            q=[P[i] for i in q];n=(q[1]-q[0]).cross(q[2]-q[0]);add(name,q if n.dot(q[0]-c)>0 else q[::-1])
    near=None
    if hot is not None:
        import numpy as np
        L=np.array([[min(p[a] for p in f[1]) for a in range(3)] for f in F]);H=np.array([[max(p[a] for p in f[1]) for a in range(3)] for f in F]);near=np.zeros(len(F),bool)
        for lo,hi in hot:near|=((L<=np.array(hi))&(H>=np.array(lo))).all(1)
        near=near.tolist()
    tree=BVHTree.FromPolygons(vs,ps);G=defaultdict(list)
    for i,f in enumerate(F):   # dua kisi bergeser setengah, supaya arah di batas kisi tetap bertemu
        for o in(0,.5):G[(o,)+tuple(round(c*40+o) for c in f[2])].append(i)
    UP=[Vector((math.cos(a)*r,math.sin(a)*r,1)).normalized() for a,r in((.37,.21),(1.71,.62),(2.93,.34),(4.19,.83),(5.47,.47))]
    def outside(p):   # di luar semua benda padat: tiap sinar ke atas masuk & keluar benda sama banyak (alas boleh terbuka)
        ok=0
        for d in UP:
            q,n=p.copy(),0
            for _ in range(60):
                h=tree.ray_cast(q,d)
                if h[0] is None:break
                n+=1 if F[h[2]][2].dot(d)<0 else -1;q=h[0]+d*.0005
            ok+=n>=0
        return ok>=3
    def seen(p,n):   # terlihat bila di luar benda & kamera bisa mundur REACH stud tanpa terhalang
        if n.z<-.9 and p.z<-13:return False   # alas balok pantai, terkubur di dasar laut
        if not outside(p):return False
        t=n.orthogonal().normalized();b=n.cross(t)
        for h,m in((1,1),(.6,8),(.25,8)):
            for i in range(m):
                a=i*2*math.pi/m+.3;d=(n*h+(t*math.cos(a)+b*math.sin(a))*math.sqrt(1-h*h)).normalized();hit=tree.ray_cast(p,d)
                if hit[0] is None or hit[3]>REACH:return True
        return False
    R=[];done=set()
    for ids in G.values():
        ids.sort(key=lambda i:F[i][3]);n=F[ids[0]][2];t=n.orthogonal().normalized();b=n.cross(t);U={}
        for i in ids:
            P=[(p.dot(t),p.dot(b)) for p in F[i][1]]
            U[i]=(P,min(p[0] for p in P),max(p[0] for p in P),min(p[1] for p in P),max(p[1] for p in P))
        for x,i in enumerate(ids):
            A=U[i]
            for j in ids[x+1:]:
                if F[j][3]-F[i][3]>gap+3:break   # arah dalam satu kisi sedikit berbeda, jadi jarak sebenarnya dihitung di titik tumpuknya
                if (i,j) in done or near and not(near[i] or near[j]):continue
                B=U[j]
                if A[1]>=B[2] or B[1]>=A[2] or A[3]>=B[4] or B[3]>=A[4]:continue
                C=_clip(A[0],B[0])
                if not C or _area(C)<AREA:continue
                if _area(C)<SEAM and sum(any((p-q).length<.03 for q in F[j][1]) for p in F[i][1])>=1:continue
                at=lambda i,q:(F[i][3]-q.dot(F[i][2]))/n.dot(F[i][2])   # tinggi bidang i di atas titik q
                q=sum((t*p[0]+b*p[1] for p in C),Vector())/len(C);hi,hj=at(i,q),at(j,q)
                if abs(hi-hj)>gap-.002:continue
                w=sum((Vector((p[0],p[1],0)) for p in C),Vector())/len(C);dirs=[(w.x,w.y)]+[((p[0]*.9+w.x*.1),(p[1]*.9+w.y*.1)) for p in C]
                for u,v in dirs:
                    p=t*u+b*v;p=p+n*(max(at(i,p),at(j,p))+.004)
                    if seen(p,n):R.append((F[i][0],F[j][0],abs(hi-hj),_area(C),p,n));done.add((i,j));break
    return R
def zcheck(objs,boxes=(),gap=GAP,stop=True):
    R=zfind(objs,boxes,gap);C=defaultdict(list)
    for r in R:C[tuple(sorted(r[:2]))].append(r)
    print(f'ZFIGHT {len(R)} tumpukan < {gap} stud')
    for k,v in sorted(C.items(),key=lambda q:-sum(r[3] for r in q[1])):
        v.sort(key=lambda r:-r[3]);print('  ',*k,f'x{len(v)} luas {sum(r[3] for r in v):.2f}',*[f'| jarak {r[2]:.3f} di ({r[4].x:.1f}, {r[4].z:.1f}, {-r[4].y:.1f}) arah ({r[5].x:.1f}, {r[5].z:.1f}, {-r[5].y:.1f})' for r in v[:4]])
    if R and stop:sys.exit('GAGAL: geser atau ubah ukuran salah satu permukaan di atas, lalu ekspor lagi.')
    return R
