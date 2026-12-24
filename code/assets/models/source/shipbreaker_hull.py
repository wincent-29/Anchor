# Bentuk kapal terbelah Shipbreaker Yard; dipakai denah (tools/island_shipbreaker_yard.py) DAN model (island_extra_ShipbreakerYard.py),
# supaya kolisi dan mesh selalu cocok. t = sepanjang badan kapal dari pusat pulau (+ = haluan), s = ke samping, y = tinggi. Studs.
import math
YAW=-50;A=math.radians(YAW);UX,UZ=-math.sin(A),-math.cos(A);VX,VZ=math.cos(A),-math.sin(A)
CUT,TIP,TRANSOM,CASTLE=97,154,-137,-114.8       # sekat palka, ujung haluan, papan buritan, awal anjungan
MID=18.4
def xz(t,s):return t*UX+s*VX,t*UZ+s*VZ
def half(t):   # setengah lebar setinggi badan pemain
    if t>CUT:return MID*max(1-((t-CUT)/(TIP-CUT))**2.3,0)**.75
    if t<-CUT:return MID-2.9*((-t-CUT)/(-TRANSOM-CUT))**1.5
    return MID
def rail(t):   # puncak pagar geladak
    if t>0:return 25.2 if t<CUT else 26.4+7*((t-CUT)/(TIP-CUT))**1.5
    return 40.8 if t<=CASTLE else 28.8+.6*max(-t-CUT,0)/18
BOW=(97,106,115,123,131,138,144,149);STERN=(-97,-106,-114.8,-126,-137)
