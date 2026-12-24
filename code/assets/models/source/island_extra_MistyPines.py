# Bentuk khas Misty Pines (tema Pine Forest): batu abu kebiruan, pilar camar tanpa tutup rumput, sarang camar di puncaknya.
# Dijalankan oleh island_model.py. Tanpa tekstur baru: Rock & Grass Lobby, Beach, kulit kayu AO_CanopyTree, semuanya diberi tint.
# Tidak ada balok baru di Plan, jadi HIDDEN_EXTRA kosong; sarang hanya tampilan di puncak yang sudah tertutup NoStand.
TINT=dict(Rock=(.66,.79,1.),RockDark=(.52,.63,.82),Grass=(.86,.80,.98),Sand=(.90,.92,.94),Bark=(.86,.80,.74))   # angka yang sama untuk Island.luau
THEMES[ID]=dict(Rock='Rock',tint=dict(TINT,RockDark=tuple(q**2.2 for q in TINT['RockDark'])))   # RockDark dikali apa adanya (linear) oleh island_model.py
DECOR_LIBS['PineForest']=[f'Pine{n}_Pine{g}' for n in('Tall','Twin','Young','Berry','Grass','Log') for g in('Bark','Leaf')]
GULL=[]   # pilar camar = Peak yang puncaknya > 30
_mass=mass
def slim(r,hw,hd,y0,y1,head,flat,keep=()):   # menara laut: sisi hampir tegak supaya puncaknya tetap lebar, tetap tak sejajar & bersudut patah
    if y1<20:return _mass(r,hw,hd,y0,y1,head,flat,keep)
    P=[(V((0,-1,0)),V((0,y0,0)))];sup=lambda a:abs(math.cos(math.radians(a)))*hw+abs(math.sin(math.radians(a)))*hd
    for i in range(4):   # tiap sisi: bidang bawah tegak + bidang atas yang makin miring, patah di tinggi yang berbeda
        a=i*90;w=hd if i%2==0 else hw;e=hw if i%2==0 else hd;s=r.choice((-1,1));t=dirv(a+90,0)
        for q,(lo,hi) in((s,(5,12)),(-s,(12,24))):P.append((dirv(a+q*r.uniform(lo,hi),r.uniform(1.6,4.2)),dirv(a,0)*(e+r.uniform(.05,.3))+t*q*w*r.uniform(.05,.35)+V((0,2.6,0))))
        P.append((dirv(a+r.uniform(-25,25),r.uniform(3,7)),dirv(a,0)*e*r.uniform(.88,.98)+V((0,y1*r.uniform(.5,.75),0))))
    for i in range(4):a=math.degrees(math.atan2((1,1,-1,-1)[i]*hd,(1,-1,-1,1)[i]*hw))+r.uniform(-12,12);P.append((dirv(a,r.uniform(2,6)),dirv(a,0)*(sup(a)*r.uniform(.86,.96))+V((0,2.6,0))))
    o=r.uniform(0,360)
    for i in range(5):a=o+72*i+r.uniform(-20,20);P.append((dirv(a,r.uniform(30,55)),dirv(a,0)*sup(a)*r.uniform(.66,.84)+V((0,y1-r.uniform(.8,3.5),0))))   # bahu puncak
    a=r.uniform(0,360);P.append((dirv(a,r.uniform(40,52)),dirv(a,0)*sup(a)*r.uniform(.66,.8)+V((0,y1-r.uniform(7,13),0))))   # satu rompalan besar
    P.append((dirv(a+r.uniform(130,230),90-r.uniform(4,8)),V((0,y1,0))));return P
def lean(r,hw,hd,y0,y1,head,flat,keep=()):   # batu besar: puncaknya terbelah dua bidang miring (bukan datar seperti nisan)
    P=_mass(r,hw,hd,y0,y1,head,flat,keep)
    if min(hw,hd)>2.4:a=r.uniform(0,360);w=min(hw,hd);P+=[(dirv(a,r.uniform(56,66)),dirv(a,0)*w*r.uniform(-.25,.05)+V((0,y1,0))),(dirv(a+r.uniform(130,210),r.uniform(66,76)),V((0,y1-.2,0)))]
    return P
def peak(k,b):   # tanpa tutup rumput: puncak batu telanjang yang tak rata
    global mass
    top=b['Position'][1]+b['Size'][1]+.02;tall=top>30;mass=slim if tall else lean
    crag(ks('Peak') if tall else k,b,top,'RockDark' if b.get('Tone')=='RockDark' else 'Rock',False);mass=_mass
    if tall:GULL.append((b,top))
SPECIAL['Peak']=SPECIAL['Boulder']=peak
def twig(k,a,b,w):   # ranting segi tiga
    d=(b-a).normalized();s=d.cross(V((0,1,0)));s=s.normalized() if s.length>.05 else V((1,0,0));u=s.cross(d);R_=[[p+(s*math.cos(2.094*q)+u*math.sin(2.094*q))*w*f for q in range(3)] for p,f in((a,1),(b,.6))];L=(b-a).length;v=k.r.uniform(0,1)
    for q in range(3):
        j=(q+1)%3;F=[R_[0][q],R_[0][j],R_[1][j],R_[1][q]];k.face('Bark',F,[(q*.05,v),(q*.05+.05,v),(q*.05+.05,v+L/5),(q*.05,v+L/5)],sum(F,V())/4-(a+b)/2)
    for e,s_ in((0,-1),(1,1)):k.face('Bark',R_[e],[(0,v),(.04,v),(.02,v+.04)],d*s_)
def nest(k,c,floor,R):   # mangkuk ranting: tiga lapis melingkar, tepi bawahnya mengikuti permukaan batu (floor = tinggi batu di 14 arah)
    r=k.r;N=14;rad=lambda y:R*(.80+.26*y);H=.95
    prof=((R*.92,0),(R*1.04,.30),(R*1.10,H),(R*.80,H-.05),(R*.52,.42));ring=[[c+V((math.cos(2*math.pi*i/N)*q*(1+.05*math.sin(i*2.6+j)),y+.07*math.sin(i*3.1+j),math.sin(2*math.pi*i/N)*q*(1+.05*math.sin(i*2.6+j)))) for i in range(N)] for j,(q,y) in enumerate(prof)]
    for v,y in zip(ring[0],floor):v.y=min(y-.2,c.y-.05)
    for j,(A,B) in enumerate(zip(ring,ring[1:])):
        for i in range(N):
            m=(i+1)%N;F=[A[i],A[m],B[m],B[i]];o=sum(F,V())/4-c;o.y=0;k.face('Bark',F,[(j*.3,i*.22),(j*.3,i*.22+.22),(j*.3+.28,i*.22+.22),(j*.3+.28,i*.22)],o.normalized()*(1 if j<2 else -.6)+V((0,.1 if j<2 else 1,0)))
    k.face('Bark',ring[0],[(p.x/6,p.z/6) for p in ring[0]],V((0,-1,0)))   # alas: sarangnya menjorok dari batu
    k.face('Bark',ring[-1],[(p.x/6,p.z/6) for p in ring[-1]],V((0,1,0)))
    for i in range(24):   # ranting panjang menyilang di dinding luar & bibir, ujungnya mencuat
        a=2*math.pi*i/24+r.uniform(-.1,.1);da=r.uniform(.55,.95)*r.choice((-1,1));y=(.18,.62,1.02)[i%3];q=R*(1.10 if i%3<2 else 1.0)
        twig(k,c+V((math.cos(a)*q*1.04,y+r.uniform(-.12,.1),math.sin(a)*q*1.04)),c+V((math.cos(a+da)*q*1.16,y+r.uniform(-.05,.4),math.sin(a+da)*q*1.16)),r.uniform(.10,.15))
    for i in range(3):   # telur pucat
        a=2.1*i+.5;p=c+V((math.cos(a)*R*.24,.74,math.sin(a)*R*.24));n=6;P_=[[p+V((math.cos(2*math.pi*q/n)*w,y,math.sin(2*math.pi*q/n)*w)) for q in range(n)] for w,y in((.20,-.30),(.33,-.05),(.22,.24))]
        for A,B in zip(P_,P_[1:]):
            for q in range(n):F=[A[q],A[(q+1)%n],B[(q+1)%n],B[q]];k.face('Sand',F,[(z.x/16,z.y/16) for z in F],sum(F,V())/4-p,True)
        k.face('Sand',P_[-1],[(z.x/16,z.z/16) for z in P_[-1]],V((0,1,0)),True)
def nests():
    from mathutils.bvhtree import BVHTree
    vs=[];ps=[]
    for g in('Rock','RockDark'):
        for p,_,_ in KS['Peak'].f[g]:ps.append(range(len(vs),len(vs)+len(p)));vs+=p
    T=BVHTree.FromPolygons(vs,ps);k=ks('Nest')
    for b,top in GULL:   # tempat tertinggi yang paling rata di puncak tiap pilar
        o=V(b['Position']);M=rot(b.get('Yaw'));best=None;hit=lambda x,z:T.ray_cast(V((x,top+6,z)),V((0,-1,0)),40)[0]
        for i in range(-8,9):
            for j in range(-8,9):
                q=M@V((i/8*b['Size'][0]/2,0,j/8*b['Size'][2]/2))+o;P_=[(q.x,q.z)]+[(q.x+math.cos(math.pi*a/4)*e,q.z+math.sin(math.pi*a/4)*e) for e in(.6,1.2,1.7) for a in range(8)];H=[hit(*p) for p in P_]
                for n,R in((25,1.65),(17,1.25)):
                    if any(h is None for h in H[:n]):continue
                    y=[h.y for h in H[:n]];d=max(y)-min(y);s=max(y)*.45-6*max(d-.5,0)+R*3
                    if best is None or s>best[0]:best=(s,V((q.x,max(y)-.25,q.z)),d,R)
        c,R=best[1],best[3]*1.4;H=[hit(c.x+math.cos(2*math.pi*i/14)*R*.92,c.z+math.sin(2*math.pi*i/14)*R*.92) for i in range(14)];nest(k,c,[max(h.y if h else -99,c.y-1.5) for h in H],R)   # sarang sedikit menjorok dari puncak yang sempit;print('SARANG',[round(v,1) for v in c],'selisih',round(best[2],2),'jari-jari',R)
FINISH+=[nests,lambda:ks('Path').r.seed(5)]   # benih batu pijakan: tidak saling tumpang tindih
# sudut pratinjau khusus pulau ini (bawaan: semua; pilih dengan CAMS=03). Lampu & laut lama dibuang supaya mode around tidak menumpuk matahari.
VIEWS=[((-105,85,-165),(0,8,5),26),((105,70,150),(0,8,0),26),((0,235,-1),(0,0,0),28),((-8,5,-86),(0,14,0),18),((90,5,8),(0,14,0),18),((6,5,86),(0,14,0),18),((-90,5,6),(0,14,0),18),((-16,14.5,-14),(24,16,20),17),((12,14.5,14),(-20,11,-12),17),((8,14.5,-16),(-6,12,30),17),((50,68,-4),(28,50,22),24),((66,12,34),(30,22,20),18),((-60,9,-104),(-66,7,-62),24),((86,10,86),(66,9,60),24),((-50,12,-50),(-32,13,-24),24)]
_shots=shots
def shots(name,cams,**kw):
    for o in [o for o in bpy.data.objects if o.type in('LIGHT','CAMERA') or o.name.startswith('Plane')]:bpy.data.objects.remove(o)
    bpy.context.scene.cycles.transparent_max_bounces=64   # bawaan 8: lembar daun bertumpuk dirender hitam
    _shots(name,[VIEWS[int(i,16)] for i in os.environ.get('CAMS','0123456789a')] if name==NAME+'_' else cams,**kw)
