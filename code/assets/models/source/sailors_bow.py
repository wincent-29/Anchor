# Bentuk tugu haluan kapal Sailor's Rest: dipakai denah (tools/island_sailors_rest.py) DAN model (island_extra_SailorsRest.py),
# jadi mesh rata dengan kolisi. Haluan ditancapkan tegak: arah maju kapal = ke atas. Lokal: x = samping, y = tinggi, +z = sisi geladak
# (menghadap arena), -z = lunas. Satuan stud, y 0 = tanah.
import math
H=64.; BEAM=14.2; KEEL=22.; RAIL=2.2; LEAN=.045   # tinggi, setengah lebar, dalam lambung, tinggi pagar geladak, condong ke samping
def u_(y): return min(max(y,0)/H,1)
def half(y): return max(BEAM*(1-u_(y)**3.1)**.62,.9)                 # haluan tumpul: lebar sampai jauh ke atas, lalu membulat ke linggi
def deck(y): return 10+6.5*u_(y)**3                                  # geladak melengkung naik (sheer) = condong ke arah arena
def deep(y): return max(KEEL*(1-u_(y)**2.5)**.55,3.2)                # linggi melengkung dari lunas sampai kepala haluan
def shift(y): return LEAN*max(y,0)
def rim(y,a,out=0.):   # titik kulit lambung; a = 0 tepi geladak .. 1 lunas; + = kanan
    t=a*math.pi/2; p=.62+.5*u_(y)**1.5; c,s=max(math.cos(t),0)**p,math.sin(t)**(.9+.25*u_(y)); b=1+.07*math.sin(2*t)
    x,z=half(y)*c*b*(.95+.05*min(a*6,1)),deck(y)-deep(y)*s
    n=(max(math.cos(t),.02)/half(y),-math.sin(t)/deep(y)); l=math.hypot(*n); return x+n[0]/l*out, z+n[1]/l*out
def width(y,z):   # setengah lebar lambung pada kedalaman z
    lo,hi=0.,1.
    for _ in range(30):
        m=(lo+hi)/2
        if rim(y,m)[1]>z: lo=m
        else: hi=m
    return rim(y,lo)[0]
def solids():   # balok kolisi: (x, z, lebar, dalam, alas, puncak). Rapat setinggi pemain (tanah & lantai arena 14,8), kasar di atasnya
    out=[]
    for i,(y0,y1,n) in enumerate(((-.5,8,6),(8,14.3,3),(14.3,25,6),(25,38,3),(38,50,3),(50,58,2),(58,63,1))):
        y=(max(y0,0)+y1)/2; z1=deck(y)-RAIL; z0=deck(y)-deep(y); d=(z1-z0)/n
        for k in range(n):
            a=z1-d*k; w=width(y,a-d*(.5 if k<n-1 else .42)); out.append((shift(y),a-d/2,2*w,d,y0,y1-.05*k-.02*i))
        if y1<=50:
            for s in (-1,1): out.append((shift(y)+s*(half(y)*.95-.55),deck(y)-RAIL/2+.03,1.1,RAIL,y0,y1-.33-.02*i-.04*(s>0)))
    return out
