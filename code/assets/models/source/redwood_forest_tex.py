# Tekstur tanaman tema Hutan Redwood. Jalankan dari folder kerja berisi tex2/, mist_forest_tex.py, pine_forest_tex.py: python redwood_forest_tex.py
# RedwoodBark 1024 (berulang mulus): kulit cokelat kemerahan berserat tegak, alurnya panjang & lembut.
# RedwoodLeaf 1024 + alpha: atlasnya sama dengan PineLeaf, kecuali: rumput -> daun pakis pedang, lumut padat -> hamparan semanggi (beralpha).
SRC=open('pine_forest_tex.py',encoding='utf8').read()
exec(SRC.split('# ---------- kulit kayu: sisik')[0])
N=1024;y,x=np.mgrid[0:N,0:N]/N
wv=noise(N,110,26)*.010+noise(N,40,12)*.0035;u=x+wv
def furrow(n,seed,k):   # alur tegak: puncak lebar, celah sempit, tiap alur terputus di tinggi yang berbeda
    q=random.Random(seed);p=(u*n)%1;i=np.floor(u*n).astype(int)%n;off=np.array([q.uniform(-.13,.13) for _ in range(n)])[i];d=np.abs(p-.5-off)*2;return sm(1-k,1.0,d)*(.45+.55*sm(-.9,.7,noise(N,90,9)))
a,b=furrow(13,3,.42),furrow(31,8,.55)*.45;gap=np.clip(a+b,0,1);fib=noise(N,46,1.7);long=noise(N,120,14);h=1-gap*.85+.07*fib+.10*long
t=(1-.20*soft(gap,1.5))*(1+.030*fib+.045*long);C=np.array([.475,.300,.222])[None,None]*t[...,None]
g=(sm(.5,2.0,noise(N,120,40)+.3*noise(N,24,8))*.34)[...,None];C=C*(1-g)+np.array([.44,.352,.300])*t[...,None]*g   # bercak kelabu hangat
out('RedwoodBark_Color',C);normal('RedwoodBark_Normal',soft(h,2.4),3.2);out('RedwoodBark_Roughness',np.full((N,N),.95))
A=SRC[SRC.index('# ---------- atlas daun'):].replace("'PineLeaf","'RedwoodLeaf").replace('PineBark_Color','RedwoodBark_Color').replace('PineLeaf_Color','RedwoodLeaf_Color').replace('prev_pine','prev_redwood')
A=A.replace("PINE=[(68,108,86),(76,118,92),(62,100,82),(86,128,98),(72,112,94)];DARK=[(54,86,70),(60,94,75),(48,78,65)]","PINE=[(80,120,68),(92,134,72),(72,110,64),(104,144,78),(86,126,66)];DARK=[(62,94,56),(70,104,60),(56,86,52)]")
A=A.replace("BERRY=[(80,118,78),(92,132,84),(72,108,76),(104,142,90)]","BERRY=[(84,120,62),(98,136,68),(74,108,58),(112,146,74)]")
NEW='''
def fernleaf(D,w,h):   # pakis pedang: anak daun rapat meruncing di kedua sisi tangkai
    cx=w/2;n=30
    for i in range(n):
        t=i/n;yy=h*(.985-.95*t);s=w*(.47*math.sin(math.pi*min(1,.20+.80*t)**.75)+.03)
        for sg in(-1,1):
            a=-math.pi/2+sg*(1.42-.55*t);q=h*.0135*(1.15-.4*t);X,Y=cx+math.cos(a)*s,yy+math.sin(a)*s;q*=1.25;c=(96,140,66) if sg>0 else (84,124,60);e=r.uniform(.92,1.08)
            D.polygon([(cx,yy-q),(cx+math.cos(a)*s*.35,yy+math.sin(a)*s*.35-q*1.15),(X,Y),(cx+math.cos(a)*s*.35,yy+math.sin(a)*s*.35+q*1.0),(cx,yy+q)],fill=col_(c,e*(.80+.30*t)))
    D.line([(cx,h*.03),(cx,h)],fill=(112,104,64,255),width=5*Q)
def clover(D,w,h):   # semanggi hutan dari atas: tiga daun hati, rapat di tengah, jarang di tepi
    n=150
    for i in range(n):
        q=.45*math.sqrt(r.random());a=r.uniform(0,6.28);X,Y=w*(.5+q*math.cos(a)*.93),h*(.5+q*math.sin(a)*.93);s=r.uniform(12,17)*Q;b=r.uniform(0,6.28);c=r.choice(((96,140,66),(108,152,72),(84,126,60)));e=.72+.36*i/n
        for k in range(3):
            d=b+k*2.094;P=lambda t,o:(X+math.cos(d)*t*s-math.sin(d)*o*s,Y+math.sin(d)*t*s+math.cos(d)*o*s)
            for sg,z in((1,1.06),(-1,.92)):D.polygon([P(0,0),P(.45,sg*.34),P(.85,sg*.50),P(1.05,sg*.32),P(.92,0)],fill=col_(c,e*z))
    for _ in range(5):
        q=.36*math.sqrt(r.random());a=r.uniform(0,6.28);X,Y,s=w*(.5+q*math.cos(a)),h*(.5+q*math.sin(a)),6*Q
        for k in range(5):D.ellipse([X+math.cos(k*1.257)*s*.8-s*.6,Y+math.sin(k*1.257)*s*.8-s*.6,X+math.cos(k*1.257)*s*.8+s*.6,Y+math.sin(k*1.257)*s*.8+s*.6],fill=(236,222,226,255))
'''
A=A.replace("cell(0,0,512,512,boughA)",NEW+"cell(0,0,512,512,boughA)").replace("cell(0,512,256,512,grass)","cell(0,512,256,512,fernleaf)").replace("cell(256,768,256,256,moss,MOSS[1]+(255,))","cell(256,768,256,256,clover)")
exec(A)
