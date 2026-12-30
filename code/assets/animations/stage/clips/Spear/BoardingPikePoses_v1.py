# Lembar POSE KUNCI Boarding Pike (titik cek 2, belum animasi). Kartu disetujui user 2026-12-30: tusuk -> sapuan -> tusukan panjang; Charge Forth lari tegak.
# Acuan tarikan & tempo: tombak The Forge, vault Ref_Spear_Two_Handed
from stance import TALL, YAW
GROUND = .5
MARGIN = .42   # avatar pemain: lengannya beda ukuran, tombak mendekat 0,2-0,37 stud ke dada
GAP = 999   # lembar pose: tidak perlu pose tengah
SPAN = (-2.4, -.75)   # tangan kiri di depan tangan kanan
TOOL, END, HOME, ANCHOR = 'BoardingPike', 800, 'BoardingPikeIdle', 200
BEATS = dict(Diam=40, Tarik1=120, KENA1=200, Tarik2=280, KENA2=360, Akhir2=440, Tarik3=520, KENA3=600, Lari=680, KENASkill=760)
LABEL = dict(Diam='Diam: santai, dua tangan, tombak menyilang rendah di depan perut', Tarik1='1. Tusuk, tarikan: tombak ditarik ke belakang pinggul', KENA1='1. Tusuk, KENA: menyentak lurus ke depan',
    Tarik2='2. Sapuan, ancang-ancang: mata tombak dibawa ke kanan', KENA2='2. Sapuan, KENA: menyapu setinggi pinggang di depan badan', Akhir2='2. Sapuan, akhir: berhenti di kiri depan',
    Tarik3='3. Tusukan panjang, tarikan: tombak setinggi dada, badan condong mundur', KENA3='3. Tusukan panjang, KENA: melangkah & condong, jangkauan terjauh', Lari='Charge Forth, siap lari: tombak dikunci di pinggang', KENASkill='Charge Forth, hentakan akhir: musuh terdorong ke depan')

def motion(k):
    # hand = letak tangan kanan terhadap DADA. Badan menyamping: bahu kiri di depan, arah tombak +-45 derajat dari dada; kalau dada menghadap penuh, pangkal menabrak dada & tangan kiri tidak sampai.
    def pose(f, hips, chest, hand, d, grip, pitch=0, low=-.1, fwd=0, step=0, tall=True):
        k.body('HIPS', f, (0, hips, 0), (0, fwd, low)); k.body('CHEST', f, (pitch, chest, 0)); k.body('HEAD', f, (0, 0, 0))
        (p, q), (u, v) = TALL if tall else ((-.48, .28), (.56, -.3)); k.foot('L', f, (p, q + step, 0), 8); k.foot('R', f, (u, v, 0), YAW['R'] if tall else -20)
        k.weapon(f, hand, d, edge=(0, 0, -1)); k.grip(f, -grip); k.elbow('R', f, (2, -.6, -1.6)); k.elbow('L', f, (-1.9, .4, -1.7))
    pose(40, -14, -14, (.95, .85, -.65), (32, 9), .9, low=-.07, tall=False)
    pose(120, -35, -50, (1.8, .85, -.6), (0, 3), 1.9, pitch=2)
    pose(200, -20, -42, (.5, 1.3, -.2), (0, 0), .85, pitch=-5, fwd=.15)
    pose(280, -45, -66, (.75, 1.1, -.4), (-52, 8), .95, pitch=2)
    pose(360, -20, -40, (.7, 1.1, -.4), (4, -9), .9, pitch=-4)
    pose(440, -4, -16, (.7, .95, .0), (46, -10), .78, pitch=-5)
    pose(520, -40, -52, (1.9, 1.05, .1), (0, -2), 1.5, pitch=8, fwd=-.2)
    pose(600, -14, -44, (.5, 1.35, .05), (0, -2), .85, pitch=-14, fwd=.75, low=-.24, step=.95)
    pose(680, -28, -42, (1.1, .95, -.6), (0, 3), 1.3, pitch=-9, fwd=.1)
    pose(760, -14, -44, (.5, 1.3, -.05), (0, 9), .85, pitch=-11, fwd=.6, low=-.2, step=.8)
    k.loose(END, every=40, home=None)
