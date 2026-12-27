# Pemeriksa lubang: Roblox tidak menggambar sisi belakang muka, jadi kulit satu sisi / celah tampak tembus ke langit.
# Menembakkan sinar dari tempat kamera pemain ke bangunan; bila yang pertama kena adalah SISI BELAKANG muka, pemain melihat lubang.
# Pakai: exec file ini, lalu see_through(objek, kotak) -> jumlah temuan. `kotak` = game_box() (zfight.py).
# Lahir dari atap balai Raider Outpost yang tembus pandang (laporan user 2026-12-24).
import random as _rnd
def see_through(objs,boxes=(),rays=90000,groups=('Hull','Wood','Canvas','Metal','Bark','Black'),limit=12,sealed=()):   # sealed = game_box() ruang tertutup rapat: kamera di dalamnya dilewati
    SE=[(M.inverted(),s) for _,M,s,_w in sealed]
    vs=[];ps=[];own=[];aim=[]
    objs=[o for o in objs if not o.name.split('.')[0].endswith(('Leaf','Foliage','Fronds','Water'))]   # daun = dua sisi di game
    for o in objs:
        M=o.matrix_world;me=o.data;me.calc_loop_triangles();n0=len(vs);vs+=[M@v.co for v in me.vertices];g=o.name.rsplit('_',1)[-1].split('.')[0]
        for t in me.loop_triangles:
            ps.append([n0+i for i in t.vertices]);own.append(o.name)
            if g in groups and not o.name.startswith('Palm') and t.area>.15:aim.append((len(ps)-1,t.area**.5))
    for name,M,s,wedge in boxes:   # inti yang terlihat: selalu dianggap padat
        x,y,z=[q/2 for q in s];P=[M@Vector(q) for q in((-x,y,-z),(x,y,-z),(x,-y,-z),(-x,-y,-z),(-x,y,z),(x,y,z),(x,-y,z),(-x,-y,z))]
        f=((0,1,2,3),(7,6,5,4),(4,5,1,0),(3,2,6,7),(0,3,7,4),(1,5,6,2)) if not wedge else((0,1,2,3),(0,3,7),(1,6,2),(3,2,6,7),(0,7,6,1));n0=len(vs);vs+=P
        for q in f:ps.append([n0+i for i in q]);own.append('inti')
    if not aim:return 0
    tree=BVHTree.FromPolygons(vs,ps);r=_rnd.Random(11);idx=r.choices([a for a,_ in aim],[w for _,w in aim],k=rays);bad={};cams=0
    for i in idx:
        a,b,c=[vs[j] for j in ps[i]];u,v=sorted((r.random(),r.random()));p=a*u+b*(v-u)+c*(1-v)
        d=Vector((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.55,.8)))
        if d.length<.2 or p.z<-.5:continue   # di bawah tanah tidak terlihat
        d.normalize();cam=p+d*r.uniform(5,26)
        # kamera harus di udara terbuka: ke atas & ke empat arah tidak boleh menyentuh sisi belakang (= di dalam benda)
        inside=any(all(abs(c)<h/2 for c,h in zip(I@cam,s)) for I,s in SE)
        for e in((0,0,1),(1,.1,.05),(-1,.07,.05),(.1,1,.05),(.07,-1,.05),(0,0,-1)):
            h=tree.ray_cast(cam,Vector(e))
            if h[0] is not None and h[1].dot(Vector(e))>0 and own[h[2]]!='inti':inside=True;break
        if inside:continue
        cams+=1;w=(p-cam).normalized();h=tree.ray_cast(cam,w)
        if h[0] is None or own[h[2]]=='inti' or h[1].dot(w)<=.03 or h[0].z<-.5:continue
        # sisi belakang yang masih tertutup benda lain <= 1,2 stud di belakangnya tidak terbaca sebagai lubang
        q=tree.ray_cast(h[0]+w*.02,w,1.2)
        if q[0] is not None and (own[q[2]]=='inti' or q[1].dot(w)<0):continue
        nn=h[1]   # kain tipis dilihat tepat dari tepinya: lembar satunya menempel di baliknya
        if any((lambda z:z[0] is not None)(tree.ray_cast(h[0]+nn*s*.01,nn*s,.3)) for s in(-1,1)):continue
        bad.setdefault(own[h[2]],[]).append(h[0])
    n=sum(map(len,bad.values()));print('LUBANG',n,'dari',cams,'pandangan')
    for k,v in sorted(bad.items(),key=lambda q:-len(q[1]))[:limit]:print('LUBANG  ',k,len(v),[tuple(round(e,1) for e in(p.x,p.z,-p.y)) for p in v[:4]])
    return n if n>max(8,cams*.0004) else 0   # beberapa dari puluhan ribu = sinar yang menyerempet tepi, bukan lubang; pulau besar: bagian yang sama
