# Hiasan Fortress terbengkalai (sebelum Beacon menyala). Di-exec oleh fortress.py. Awalan mesh = versi:
# Ruin* hanya tampil saat terbengkalai, Tidy* (bendera & panji) hanya saat bersih, sisanya selalu tampil.
# Sisa kayu gerbang bukan di sini: ikut daun "Broken" (leaf di fortress_kit.py), jadi hilang saat gerbangnya ditambal.
def placed(k,M,o,fn):   # menggambar di koordinat lokal, lalu diputar M & digeser o
    n={g:len(v) for g,v in k.f.items()};fn();o=V(o)
    for g in k.f:k.f[g][n.get(g,0):]=[([M@p+o for p in P],u,s) for P,u,s in k.f[g][n.get(g,0):]]
def tilt(r,a):return rot(r.uniform(0,360))@Matrix.Rotation(math.radians(r.uniform(4,a)),3,'X')@Matrix.Rotation(math.radians(r.uniform(4,a)),3,'Z')
def rubble(k,x,y,z,n,w,big=1.):   # reruntuhan: balok besar di tengah, kecil di tepi
    r=k.r
    for i in range(n):
        t=i/n;a=r.uniform(0,6.28);d=w*t**.7;s=big*(1.25-.8*t)*r.uniform(.8,1.1);stone(k,(x+math.cos(a)*d,y+s*.28,z+math.sin(a)*d),tilt(r,17),(s*r.uniform(.9,1.3),s*.62,s*r.uniform(.7,.95)),.14)
def boards_(k,x,y,z,n,w,L=5.):   # papan berserakan
    r=k.r
    for i in range(n):
        a=r.uniform(0,3.14);l=L*r.uniform(.55,1)/2;c=V((x+r.uniform(-w,w),y+.2+.22*i,z+r.uniform(-w,w)));d=V((math.cos(a)*l,r.uniform(.05,.16)*l,math.sin(a)*l));k.beam(c-d,c+d,r.uniform(.7,1.0),.24,r.choice((2,5,6)),ch=.06)
def weeds(k,x,y,z,s):   # pakis kecil dari cetakan PlantFern
    M=rot(k.r.uniform(0,360))*s;k.f['Foliage']+=[([M@p+V((x,y,z)) for p in P],u,t) for P,u,t in KS['PlantFern'].f['Foliage']]
def fallen_flag(k):   # lokal: tiang sepanjang +x dari x 0, kain di +z, mendatar di tanah
    k.beam((-1.5,.75,0),(17,.62,0),.8,.8,5,ch=.16);r=k.r;nx,nz=12,7;W,D=12.,6.4
    h=lambda x,z:.62+.17*math.sin(x*.85+z*.5)+.13*math.sin(z*1.5-x*.35)+(.28 if z<.1 else 0)
    cut=[r.uniform(-.75,.3) for _ in range(nx+1)]
    P=lambda i,j,o:(lambda x,z:V((x,h(x,z)+o,z)))(3.5+W*i/nx+.25*math.sin(j*1.1),(D+(cut[i] if j==nz else 0))*j/nz)
    for o,s in((.04,1),(-.04,-1)):
        for i in range(nx):
            for j in range(nz):
                q=[P(i,j,o),P(i+1,j,o),P(i+1,j+1,o),P(i,j+1,o)];k.face('Cloth',q,[k.uv('Cloth',p.x,.06+.88*min(1,max(0,p.z/D)),RED) for p in q],V((0,s,0)),True)
    placed(k,Matrix.Rotation(math.radians(90),3,'X'),(9.6,.86,3.2),lambda:anchor(k,0,0,0,3.6))
def torn(k,w,h):   # panji lokal: palangnya miring, ujung kainnya sobek
    k.box((0,.1,-.5),XA,YA,w+1,.4,.56,5,ch=.05);E=[-h*q for q in(.5,.36,.56,.3,.44,.24,.31)];n=len(E)-1
    for z in(-.5,-.4):
        for i in range(n):
            a,b=-w/2+w*i/n,-w/2+w*(i+1)/n;q=[V((a,0,z)),V((b,0,z)),V((b,E[i+1],z)),V((a,E[i],z))];k.face('Cloth',q,[k.uv('Cloth',p.y,.5+p.x/w*.9,RED) for p in q],V((0,0,-1 if z<-.45 else 1)))
def ruin():
    k=ks('RuinVines');r=k.r
    for ax,s,at,y1,L in(   # (tengah, lebar, panjang) di sela sulur yang sudah ada
        ('x',-1,-66,17.2,((-37.5,7,13),(-15,5,8),(14.5,5,11),(37.5,8,12))),('x',1,66,17.2,((-36,7,12),(36,8,10))),
        ('z',1,64,17.2,((-16,7,12),(0,6,10),(9,6,13),(39.5,7,11))),('z',-1,-64,17.2,((-39,7,11),(-12,7,13),(-4,6,9),(38.5,7,12))),
        ('x',1,-58,16.1,((-46,8,11),(-33,7,8),(-14,5,7),(15,6,10),(33,7,12),(46,8,8))),('x',-1,58,16.1,((-40,8,10),(-12,8,7),(12,8,12),(40,8,9))),
        ('z',-1,56,16.1,((-48,7,9),(-8,7,12),(40,8,10))),('z',1,-56,16.1,((-40,8,12),(-28,7,8),(44,8,10))),
        ('x',-1,-20,13.2,((-24.6,3.6,9),(-33,2.6,7),(24.4,3.2,8),(32.2,2.8,9))),('z',1,41,13.2,((-3,7,8),(5,6,10),(28,6,7))),('z',-1,-41,13.2,((-4,6,9),(14,8,10),(27,7,7))),
        ('x',-1,14,37.2,((14.6,3.4,10),))):
        for a,w,h in L:vine(k,ax,s,at,a,w,y1,y1-h+r.uniform(-.5,.5))
    for x,y1,h in((-6.2,10.4,6),(-2.5,11.6,3.6),(3.6,11.4,4.4),(6.3,10.4,5.4)):vine(k,'x',-1,-67.4,x,2.4,y1,y1-h,.3,True)   # menjuntai di ambang gerbang depan
    f=.3;k=ks('RuinYard')   # halaman
    for x,z,n,w,b in((-24,-55,11,3.4,1.25),(24,-55,11,3.4,1.2),(53,-13,8,2.6,1.1),(-53,-37,9,2.6,1.15),(25,55,9,3,1.2),(-25,55,9,3,1.1),(21,-23,8,2.6,1.1),(-9.5,-51,4,1.8,.7),(8.8,-38,4,1.5,.7),(49,-34,4,2,.8),(-49,28,5,2.2,.8)):rubble(k,x,f,z,n,w,b)
    for x,z,n,w in((-28,-50,4,2.4),(30,-53,4,2),(12,-54,3,1.6),(48,30,5,2.4),(-46,12,4,2.2),(-12,55,4,2.4),(-31,-30,3,2)):boards_(k,x,f+.1,z,n,w)
    for x,z in((-17,-56),(16,-56.4),(35,-56),(-47,-55),(54,-50),(54,-5),(-54,-44),(-54,38),(40,55),(-40,56),(12,-22),(-12,-22),(-38,-26),(43,10),(43,36),(-43,20),(0,53),(8.6,-46),(-9,-43),(31,-39)):weeds(k,x,f-.05,z,r.uniform(.5,.95))
    k=ks('RuinOutside')   # kaki tembok luar
    for x,z,n,w,b in((-36,-70,10,3.2,1.3),(36,-70,10,3.2,1.2),(69,5,9,3,1.2),(-69,-5,9,3,1.2),(12,-72,5,2,.8),(-36,71,8,3,1.1)):rubble(k,x,0,z,n,w,b)
    for x,z,n,w in((-14,-74,4,2.2),(17,-77,3,2),(71,-22,4,2)):boards_(k,x,.1,z,n,w)
    for x,z in((-46,-69.5),(-27,-69),(24,-69),(47,-69.5),(68,-14),(68,20),(-68,-18),(-68,8),(11.5,-69.4),(-11.4,-69.2)):weeds(k,x,-.05,z,r.uniform(.7,1.2))
    k=ks('RuinTerrace')
    for x,y,z,n,w,b in((-30,12,-14,6,2.2,.9),(27,12,-15,6,2.2,.9),(10,12,-6,4,1.6,.7),(-9,22,9,5,1.8,.8),(16,36,24,5,1.4,.7),(37,12,33,6,2,.9)):rubble(k,x,y+.05,z,n,w,b)
    for x,y,z,n,w in((32,12,26,6,3.2),(-32,12,25,6,3.2),(11,22,9,3,1.5)):boards_(k,x,y+.1,z,n,w)
    for x,y,z in((-39,12,-5),(39,12,4),(-39,12,30),(12.5,12,-18),(-12.5,12,-18),(28,12,46),(-25,12,47),(23,22,12),(-12,22,12.8),(26.5,12,14)):weeds(k,x,y,z,r.uniform(.5,.85))
    k=ks('RuinFlag');x,y,z=BL['FlagPole'][0]['Position'];k.lathe((x,y,z),[(.5,0),(.46,6.2),(.2,6.9),(0,7.8)],7,6,'Wood',True,True)   # patahan tiang
    placed(k,rot(28),(11.5,.1,-36),lambda:fallen_flag(k))
    w,h=GATES[1]['Size'][0],GATES[1]['Size'][1];t=4
    for q,a in((-1,16),):placed(k,Matrix.Rotation(math.radians(a),3,'Z'),(q*(w/2+6.2),h+.2,-62-t),lambda:torn(k,3.6,8.6))
    placed(k,Matrix.Rotation(math.radians(-11),3,'Z'),(-14.6,33.2,14),lambda:torn(k,2.7,5.4))
