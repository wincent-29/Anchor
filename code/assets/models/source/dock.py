import sys,os; exec(open(sys.argv[sys.argv.index('--')+2]+'/common.py',encoding='utf8').read())
def span(k,x0,x1,y,z,W,T,band): k.box(((x0+x1)/2,y,z),(1,0,0),(0,1,0),x1-x0,W,T,band)
for W in(8,10,14,18,22):
    for L in(20,5):
        k=K(f'Deck_W{W}_L{L}',W*7+L); planks(k,-W/2,W/2,-L/2,L/2,'x',5/3)
        for b in(-W/2-.1,W/2+.1):
            for y,h in((-1.0,1.0),(-3.1,.9)):k.box((b,y,0),(0,0,1),(0,1,0),L,h,.6,5 if y>-2 else 6,ch=.08)
        if L==20:
            for z in(-5,5):span(k,-W/2,W/2,-1.3,z,1.2,1.1,5)
        k.done()
    k=K(f'EndBeam_W{W}',W)
    for y,h in((-1.0,1.0),(-3.1,.9)):span(k,-W/2-.4,W/2+.4,y,0,h,.6,5 if y>-2 else 6)
    k.done()
def post(k,x,z,h=1.7,W=2.1,bot=-17):
    k.box((x,(h-3.2)/2,z),(0,1,0),(1,0,0),h+3.2,W,W,5,ch=.12); k.box((x,(bot-3.2)/2,z),(0,1,0),(1,0,0),-3.2-bot,W*1.02,W*1.02,7,ch=.12)
k=K('Post',2);post(k,0,0);k.done()
# tiang lentera (lengan ke -x): alas sama dengan Post
def lantern(k,x,z,y0,arms,H=9.4):
    k.box((x,y0+H/2,z),(0,1,0),(1,0,0),H,1.05,1.05,5,ch=.1)
    for s in arms:
        k.box((x+s*1.4,y0+H-.9,z),(1,0,0),(0,1,0),3.6,.65,.6,5,ch=.07); k.beam((x+s*.45,y0+H-3.1,z),(x+s*2.0,y0+H-1.2,z),.45,.45,6)
        cage(k,x+s*2.4,y0+H-2.75,z,1.0); k.beam((x+s*2.4,y0+H-2.0,z),(x+s*2.4,y0+H-1.2,z),.14,.14,IRON,'Metal')
k=K('LanternPost',3);post(k,0,0,1.5);lantern(k,0,0,0,(-1,));k.done()
k=K('Ladder',4)
for z in(-.95,.95):k.beam((0,-9,z),(0,1.2,z),.32,.32,5)
for i in range(10):k.beam((0,-8.4+i,-.95),(0,-8.4+i,.95),.24,.24,6)
k.done()
k=K('Gangplank',8)
a,b=V((0,.02,2.9)),V((0,.66,-2.6)); d=(b-a).normalized()
for x in(-1.35,0,1.35):k.box((a+b)/2+V((x,0,0)),d,(1,0,0),(b-a).length,1.3,.28,(0,3,1)[int(x/1.35)+1],ch=.05,plank=True)
for t in(.18,.4,.62,.84):p=a.lerp(b,t);k.box(p+V((0,.18,0)),(1,0,0),d,3.7,.35,.18,5,ch=.03)
k.done()
# showcase: pier di -x; lantai 7 x 12, papan z=+1.58, alas mannequin z=-3.9 (kontrak posisi sama dengan v1)
k=K('ShowcaseStand',12); planks(k,-3.5,3.5,-6,6,'x',1.5)
for y,h in((-1.0,1.0),(-3.1,.9)):
    k.box((3.6,y,0),(0,0,1),(0,1,0),12,h,.6,5 if y>-2 else 6)
for z in(-2.75,5.0):k.box((2.6,4.3,z),(0,1,0),(1,0,0),8.6,1.05,1.05,5,ch=.1)
for i in range(4):k.box((2.5,2.45+i*1.55,1.13),(0,0,1),(0,1,0),7.0,1.53,.4,(0,3,1,4)[i],ch=.05)
for y in(1.4,8.0):k.box((2.35,y,1.13),(0,0,1),(0,1,0),7.0,.55,.6,6)
k.box((2.45,9.0,1.13),(0,0,1),(1,0,0),10.6,3.4,.5,6,ch=.1)
k.box((-.1,.3,-3.9),(1,0,0),(0,0,1),3.9,3.9,.6,6,ch=.1);k.box((-.1,.63,-3.9),(1,0,0),(0,0,1),3.4,3.4,.14,1,ch=.04)
k.done()
k=K('BarrelStack',21)
for x,y in((-1.35,1.35),(1.35,1.35),(0,3.65)):barrel(k,(x,y,0),True)
k.done()
k=K('Barrel',22);barrel(k,(0,1.8,0),False);k.done()
k=K('Crate',23);crate(k,0,0,0,3.8);k.done()
# (versi lama; yang terpasang di Studio dibuat plaza_posts.py) panggung tinggi: lantai y=+9 dari quay (y0=0). x -20..20, z 0..-28; tangga z 0..15
k=K('HarbourPlatform',31); Y=9; X=20; D=28
n=len(k.f['Wood']);planks(k,-X,X,-D,0,'x',1.6)
for _ in(0,):k.f['Wood'][n:]=[([p+V((0,Y,0)) for p in pts],uv,s) for pts,uv,s in k.f['Wood'][n:]]
xs=[-X,-X/3,X/3,X]; zs=[0,-D/2,-D]
def rail(a,b):
    for yy in(Y+1.5,Y+3.0):k.beam((a[0],yy,a[1]),(b[0],yy,b[1]),.8,.5,5)
for z in zs:
    for x in xs:
        edge=z!=-D/2 or abs(x)==X
        top=Y+3.7 if edge else Y-1
        k.box((x,(top-7)/2,z),(0,1,0),(1,0,0),top+7,1.8,1.8,5,ch=.12); k.box((x,-14,z),(0,1,0),(1,0,0),14,1.84,1.84,7,ch=.12)
    k.box((0,Y-1.1,z),(1,0,0),(0,1,0),2*X,1.3,1.1,6)
for x in xs:k.box((x,Y-1.15,-D/2),(0,0,1),(0,1,0),D,1.3,1.1,6)
for z in(0,-D):
    for a,b in zip(xs,xs[1:]):
        if z==0 and a==xs[1]:continue
        k.beam((a,.5,z+.12),(b,Y-1.8,z+.12),1.0,.5,5);k.beam((a,Y-1.8,z-.12),(b,.5,z-.12),1.0,.5,5); rail((a,z),(b,z))
for x in(-X,X):
    for a,b in((0,-D/2),(-D/2,-D)):
        k.beam((x+.12,.5,a),(x+.12,Y-1.8,b),1.0,.5,5);k.beam((x-.12,Y-1.8,a),(x-.12,.5,b),1.0,.5,5); rail((x,a),(x,b))
N=11; w=5.9
for i in range(N):
    y=Y*(i+1)/(N+1); z=15-15*(i+.5)/N
    k.box((0,y-.2,z),(1,0,0),(0,0,1),2*w,1.62,.45,i%5,ch=.05,plank=True)
for x in(-w,w):
    k.beam((x,-.3,15.3),(x,Y-.6,0),1.3,.7,5); k.box((x,1.7,15.2),(0,1,0),(1,0,0),3.6,1.4,1.4,5,ch=.1)
    for o in(1.5,2.9):k.beam((x,o,15.2),(x,Y+o,.2),.6,.45,5)
    k.box((x,5.5,7.4),(0,1,0),(1,0,0),5.4,.9,.9,5,ch=.08)
for x in(-X,X):lantern(k,x,-D,Y+3.5,(-1,1),5.6)
for x in(-X/3,X/3):lantern(k,x,0,Y+3.5,(-1 if x<0 else 1,),5.6)
cx,cz,cy=9,-21,Y   # crane rangka, lengan ke laut-kanan
for s in(-1,1):
    k.beam((cx-1,cy,cz+s*1.8),(cx+9,cy+19,cz+s*.5),1.0,.9,5);k.beam((cx-7,cy,cz+s*1.8),(cx-5.5,cy+8,cz+s*1.4),1.0,.9,5);k.beam((cx-5.5,cy+8,cz+s*1.4),(cx+8,cy+17.5,cz+s*.5),.7,.6,6);k.beam((cx-7.4,cy+.5,cz+s*1.8),(cx+1,cy+.5,cz+s*1.8),1,1,5)
for t in(.22,.42,.62,.82):k.beam((cx-1+10*t,cy+19*t,cz-1.8+1.3*t),(cx-1+10*t,cy+19*t,cz+1.8-1.3*t),.55,.55,6)
k.rope([(cx+9,cy+18.8,cz),(cx+9.2,cy+6,cz)],.16); crate(k,cx+9.2,cy+2.6,cz,3.4)
k.done()
export('FishboneDockKit')
# pratinjau: kontak lembar modul
src={o.name:o for o in bpy.data.objects}
pos={'Deck_W14_L20':(0,0,0),'Deck_W8_L20':(16,0,0),'Post':(-10,0,0),'LanternPost':(-14,0,0),'ShowcaseStand':(30,0,0),'BarrelStack':(38,0,4),'Crate':(44,0,4),'Barrel':(41,0,-2),'Gangplank':(24,0,6),'Ladder':(-18,0,4),'HarbourPlatform':(0,0,-40)}
for n,o in src.items():
    b=n.rsplit('_',1)[0]
    if b in pos:p=pos[b];o.location=(p[0],-p[2],p[1])
    else:o.hide_render=True
shots('d',[((10,14,34),(12,0,0),22),((-34,22,0),(0,8,-50),22)],-4)
