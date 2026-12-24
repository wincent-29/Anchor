# Tekstur tanaman tema Ngarai Hijau. Jalankan dari folder kerja berisi tex2/ & mist_forest_tex.py: python gorge_forest_tex.py
# GorgeBark 1024 (berulang mulus): kulit kayu pucat halus, alur tegak tipis, bercak lumut kerak.
# GorgeLeaf 1024 + alpha, susunan bagiannya sama dengan MistLeaf (dipakai bersama alat di mist_forest.py): kiri atas = tikar daun
#   lonjong, kanan atas = rumbai daun, bawah: pelepah pakis | tirai sulur berdaun hati | daun padat, daun muda padat (atas), daun talas, tangkai (bawah).
exec(open('mist_forest_tex.py',encoding='utf8').read().split('# ---------- kulit kayu')[0])   # noise, sm, soft, out, normal
# ---------- kulit kayu ----------
N=1024;y,x=np.mgrid[0:N,0:N]/N
rib=noise(N,70,9);fib=noise(N,26,1.8);h=sm(-1.6,1.2,rib*.75+fib*.45);t=(.88+.14*h)*(1+.025*noise(N,90))
C=np.array([.50,.445,.365])[None,None]*t[...,None]
lic=(sm(.7,1.7,noise(N,36)+.35*noise(N,9))*.55)[...,None];C=C*(1-lic)+np.array([.56,.57,.46])*lic
m=(sm(.8,2.0,noise(N,60)+.4*noise(N,12)+(1-h)*.4)*.6)[...,None];C=C*(1-m)+np.array([.30,.41,.17])*m
out('GorgeBark_Color',C);normal('GorgeBark_Normal',soft(h,1.6),2.4);out('GorgeBark_Roughness',np.full((N,N),.93))
# ---------- atlas daun ----------
Q=2;N=1024*Q;F=Image.new('RGBA',(N,N),(0,0,0,0));D=ImageDraw.Draw(F)
def col_(c,t):return tuple(int(min(255,max(0,q*t))) for q in c)+(255,)
LEAF=[(92,140,52),(104,152,56),(82,128,50),(116,160,62),(88,142,60)];YOUNG=[(126,168,66),(112,156,60),(138,176,74)]
def leaf(x,y,a,s,c,w=.46):   # daun lonjong berujung runcing, tulang daunnya memisah dua sisi
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s);sh=[(0,0),(.14,.55),(.36,1),(.58,.92),(.80,.5),(1,0)]
    for sg,t in((1,1.07),(-1,.90)):D.polygon([P(q,sg*o*w/2) for q,o in sh],fill=col_(c,t))
def heart(x,y,a,s,c):   # daun hati: pangkal melekuk, ujung runcing ke arah a
    ux,uy=math.cos(a),math.sin(a);P=lambda t,o:(x+ux*t*s-uy*o*s,y+uy*t*s+ux*o*s);sh=[(.16,0),(0,.16),(.02,.34),(.16,.46),(.36,.45),(.60,.30),(.82,.12),(1,0)]
    for sg,t in((1,1.07),(-1,.90)):D.polygon([P(q,sg*o) for q,o in sh],fill=col_(c,t))
def fill(x0,y0,x1,y1,n,keep,size,pal=LEAF,lo=.66,hi=1.08,spread=1.5):
    P=[]
    while len(P)<n:
        u,v=r.random(),r.random()
        if keep(u,v):P.append((u,v))
    for i,(u,v) in enumerate(P):
        s=r.uniform(*size)*Q;a=math.pi/2+r.uniform(-spread,spread);leaf((x0+(x1-x0)*u)*Q-math.cos(a)*s/2,(y0+(y1-y0)*v)*Q-math.sin(a)*s/2,a,s,col_(r.choice(pal),lo+(hi-lo)*i/n)[:3])
wob=lambda t,k:.05*math.sin(t*13+k)+.035*math.sin(t*37+k*2)
fill(4,4,508,508,1000,lambda u,v:((u-.5)**2+(v-.5)**2)**.5<.385+wob(math.atan2(v-.5,u-.5)*.9,1)*.8,(38,62))   # rumpun membulat
dep=[.50+.34*abs(math.sin(i*1.9+.7)) for i in range(9)]
fill(516,4,1020,508,900,lambda u,v:.06<u<.94 and .08<v<min(.90,dep[int(u*9)]) and (v<.40 or abs((u*9)%1-.5)<.44-.3*(v-.40)/.5),(34,54),spread=.7)
cx,y0,y1=128*Q,522*Q,1014*Q;n=24   # pelepah pakis pohon: anak daun ramping rapat
for i in range(n):
    t=i/n;yy=y1-22*Q+(y0-y1+40*Q)*t;s=(108*math.sin(math.pi*min(1,.20+.80*t)**.85)+10)*Q
    for sg in(-1,1):
        a=-math.pi/2+sg*(1.30-.5*t);leaf(cx,yy,a,s,(98,148,58) if sg>0 else (86,134,54),.24)
        for j in range(6):
            q=(j+.8)/7
            for b in(-1,1):leaf(cx+math.cos(a)*s*q,yy+math.sin(a)*s*q,a+b*.75,s*.17*(1-.5*q)+4*Q,(104,154,60) if b>0 else (84,132,52),.5)
D.line([(cx,y0+16*Q),(cx,y1)],fill=(120,112,66,255),width=5*Q)
for i in range(9):   # tirai sulur
    X0=(278+i*26.5+r.uniform(-4,4))*Q;L=(.50+.46*abs(math.sin(i*2.3+.5)))*486*Q;p=r.uniform(0,6);P=[(X0+5*Q*math.sin(j*.55+p),516*Q+L*j/22) for j in range(23)]
    D.line(P,fill=(92,104,52,255),width=4*Q)
    for j in range(1,23):
        X,Y=P[j];sg=1 if j%2 else -1;heart(X,Y-6*Q,math.pi/2-sg*r.uniform(.5,.95),r.uniform(23,31)*Q*(1-.35*j/23),col_(r.choice(LEAF),r.uniform(.82,1.08))[:3])
for x0,base,size,pal,lo,hi in((512,(70,108,44),(34,52),LEAF,.72,1.0),(768,(104,146,58),(28,44),YOUNG,.8,1.02)):   # daun padat; petak sendiri supaya tidak meluber
    S_=Image.new('RGBA',(256*Q,256*Q),base+(255,));D_=D;D=ImageDraw.Draw(S_);fill(0,0,256,256,520,lambda u,v:True,size,pal,lo,hi);D=D_;F.paste(S_,(x0*Q,512*Q))
heart(640*Q,776*Q,math.pi/2,238*Q,(96,146,60))   # daun talas, pangkal di atas
D.line([(640*Q,814*Q),(640*Q,1002*Q)],fill=(148,176,92,255),width=4*Q)
for i in range(5):
    for sg in(-1,1):
        yy=(826+i*30)*Q;D.line([(640*Q,yy),((640+sg*(88-15*i))*Q,yy+(16+3*i)*Q)],fill=(128,164,80,255),width=2*Q)
D.rectangle([768*Q,768*Q,1024*Q,1024*Q],fill=(112,140,66,255))
for i in range(16):D.line([((776+i*16)*Q,768*Q),((776+i*16)*Q,1024*Q)],fill=(100,126,60,255),width=5*Q)
F=F.resize((1024,1024),Image.LANCZOS);a=np.asarray(F,float)/255;al=a[...,3];rgb=a[...,:3];ok=al>.5
for s in(2,6,16,48,120):   # warna dilebarkan ke piksel transparan
    g=lambda q:soft(np.asarray(q,float),s);W=g(al>.5);f=np.dstack([g(a[...,i]*(al>.5)) for i in range(3)])/np.maximum(W,1e-3)[...,None]
    new=(W>.02)&~ok;rgb=np.where(new[...,None],f,rgb);ok=ok|new
out('GorgeLeaf_Color',np.dstack([np.clip(rgb*(1+.03*noise(1024,1.2)[...,None]),0,1),al>.45]))
normal('GorgeLeaf_Normal',np.asarray(F.convert('L').filter(ImageFilter.GaussianBlur(1.8)),float)/255*al,1.4);out('GorgeLeaf_Roughness',np.full((1024,1024),.9))
P=Image.new('RGB',(1640,820),(176,186,186));P.paste(Image.open('tex2/GorgeBark_Color.png').resize((800,800)),(10,10));f=Image.open('tex2/GorgeLeaf_Color.png').resize((800,800));P.paste(f,(830,10),f);P.save('prev_gorge.png')
