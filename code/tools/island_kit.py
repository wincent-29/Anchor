# Kit menulis layout polos pulau (Config/Plans/<Nama>Plan.luau) menurut SOP pulau (vault Architecture/Island_SOP.md).
# Dipakai skrip denah pertama kali saja; setelah itu user menggeser di Workspace.Design (tools/design_plan.py).
# Sumbu: X kanan, Z- = depan. Y 0 = tanah terendah (4 stud di atas laut). Yaw derajat, sama dengan Studio.
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_plan
BOTTOM = -14          # kaki balok, jauh di bawah garis air
SLOPE = 2.0           # panjang tanjakan = tinggi x ini (26,6 derajat)
GAP = 0.1             # permukaan sebidang yang saling menumpuk (World_Art_Rules 1.1)

# Rentang ukuran tanaman tema (cetakannya sudah besar); selain ini memakai bawaan di cluster()
SCALES = dict(MistFern=(.5, .9), MistMushroom=(.45, .95), MistMoss=(.6, 1.15),
              PineBerry=(.75, 1.2), PineGrass=(.7, 1.15), PineLog=(.8, 1.05), BirchGrass=(.75, 1.2), BirchFlower=(.7, 1.1), BirchShrub=(.7, 1.05),
              BogFern=(.6, 1.0), BogMoss=(.6, 1.0), BogReed=(.7, 1.05), BogPitcher=(.7, 1.0),
              RedwoodFern=(.7, 1.3), RedwoodSorrel=(.7, 1.2), RedwoodHuckle=(.7, 1.1))

class Island:
    def __init__(s, width, depth): s.w, s.d, s.blocks, s.groups, s.decor = width, depth, [], {}, []; s.far = 13; s.see = 10; s.memo = None; s.rng = random.Random(7)
    def add(s, name, size, pos, shape=None, yaw=0, tone=None, label=None):
        r = dict(Name=name, Size=tuple(round(v, 3) for v in size), Position=tuple(round(v, 3) for v in pos))
        if shape: r['Shape'] = shape
        if yaw: r['Yaw'] = yaw
        if tone: r['Tone'] = tone
        if label: r['Label'] = label
        s.blocks.append(r); return r
    def rock(s, x, z, w, d, top, yaw=0, tone='Rock', name='Rock', base=BOTTOM): return s.add(name, (w, top-base, d), (x, base, z), None, yaw, tone)
    def shore(s, x, z, w, d, top, yaw=0, name='Shore'): return s.rock(x, z, w, d, top, yaw, 'Sand', name)   # pantai SELALU pasir; pakai sedikit tingkat tinggi saja, yang setingkat menyatu (Island_SOP 1)
    def terrace(s, x, z, w, d, top, yaw=0, label=None, name='Terrace'): return s.add(name, (w, top-BOTTOM, d), (x, BOTTOM, z), None, yaw, 'Grass', label)
    def pad(s, x, z, w, d, top, yaw=0, tone='Grass', label=None, name='Pad'): return s.add(name, (w, top, d), (x, 0, z), None, yaw, tone, label)
    def turf(s, x, z, w, d, base, yaw=0, tone='Grass'): return s.add('Pad', (w, .85, d), (x, base-.5, z), None, yaw, tone)   # rumput di atas batu setinggi `base`
    def ramp(s, block, side, offset, width, bottom, tone='Path'):
        """Tanjakan menempel di sisi `side` ('-z','+z','-x','+x') balok, dari `bottom` naik ke puncaknya."""
        a = math.radians(block.get('Yaw', 0)); hx, hz = block['Size'][0]/2, block['Size'][2]/2
        rise = block['Position'][1]+block['Size'][1]-bottom; run = rise*SLOPE
        lx, lz, turn = {'-z': (offset, -hz-run/2, 0), '+z': (offset, hz+run/2, 180), '-x': (-hx-run/2, offset, 90), '+x': (hx+run/2, offset, -90)}[side]
        x = block['Position'][0]+lx*math.cos(a)+lz*math.sin(a); z = block['Position'][2]-lx*math.sin(a)+lz*math.cos(a)
        return s.add('Ramp', (width, rise, run), (x, bottom, z), 'Ramp', block.get('Yaw', 0)+turn, tone)
    def flank(s, ramp, lo=1.05, hi=1.75, ledge=True):
        """Bukit di samping tanjakan (Island_SOP 2.2): baji sudut di sisi yang terbuka, supaya tanjakan membaur jadi bukit, bukan tangga
        yang berdiri sendiri. Panggil sesudah semua teras & tanjakan, sebelum batu, titik isi, dan tanaman. `ledge` = teras diperlebar
        bila sisinya langsung jurang."""
        W, H, L = ramp['Size']; cx, y0, cz = ramp['Position']; a = math.radians(ramp.get('Yaw', 0)); out = []
        at = lambda lx, lz: (cx+lx*math.cos(a)+lz*math.sin(a), cz-lx*math.sin(a)+lz*math.cos(a)); others = [b for b in s.blocks if b.get('Shape') and b is not ramp]
        for side in (-1, 1):
            edge = [s.height(*at(side*(W/2+1.2), L*t)) - (y0+H*(t+.5)) for t in (-.3, -.1, .1, .3)]
            if sum(e > -.6 for e in edge) >= 3: continue   # sudah menempel dinding
            def fits(w):
                pts = [at(side*(W/2+w*u), L*(v-.5)) for u in (.08, .35, .65, 1) for v in (.03, .3, .6, .95) if min(1-u, v) > .02 or u == 1]
                if any(s.inside(x, z, b, .6) for x, z in pts for b in others): return 'tanjakan'
                return 'jurang' if any(s.height(x, z) < y0-.15 for x, z in pts) else ''
            w = H*s.rng.uniform(.86, 1)*hi; why = fits(w)
            while why and w > H*lo: w = max(w-1, H*lo); why = fits(w)
            if why == 'jurang' and ledge and y0 > 2:
                w = H*lo*1.05; x, z = at(side*(W/2+w/2-1), 1.5); s.add('Terrace', (w+9, y0-BOTTOM, L+9), (x, BOTTOM, z), None, ramp.get('Yaw', 0)+s.rng.uniform(-6, 6), 'Grass'); why = fits(w)
            while why and w > H*.4: w = max(w-1, H*.4); why = fits(w)   # sela sempit: lereng curam masih lebih baik daripada dinding tegak
            if why: out.append((side, why)); continue
            x, z = at(side*(W/2+w/2), 0); size, turn = ((w, H, L), 180) if side > 0 else ((L, H, w), -90)   # baji sudut tertinggi di +X -Z
            s.add('Flank', size, (x, y0, z), 'Corner', ramp.get('Yaw', 0)+turn, ramp.get('Tone', 'Path'))
        return out
    def shrub(s, names=('AO_TropicalBush', 'PlantFern', 'PlantFern')):   # tanaman di lereng bukit samping tanjakan
        for b in [b for b in s.blocks if b['Name'] == 'Flank' and b['Size'][1] > 6]:
            a = math.radians(b.get('Yaw', 0)); w, h, d = b['Size']
            for u, v in ((s.rng.uniform(-.1, .1), s.rng.uniform(-.1, .1)), (s.rng.uniform(.12, .3), s.rng.uniform(.0, .3)))[:1 if min(w, d) < 9 else 2]:
                x, z = b['Position'][0]+u*w*math.cos(a)+v*d*math.sin(a), b['Position'][2]-u*w*math.sin(a)+v*d*math.cos(a); y = s.surface(b, x, z); n = names[len(s.decor) % len(names)]
                if abs(s.height(x, z)-y) < .05: s.decor.append(dict(Name=n, Position=(round(x, 2), round(y-.35, 2), round(z, 2)), Yaw=round(s.rng.uniform(0, 360)), Scale=round(s.rng.uniform(.75, 1.1) if n[0] == 'A' else s.rng.uniform(1.1, 1.6), 2)))
    @staticmethod
    def surface(r, x, z):   # tinggi permukaan satu balok di (x, z)
        y, h = r['Position'][1], r['Size'][1]
        if not r.get('Shape'): return y+h
        a = math.radians(r.get('Yaw', 0)); dx, dz = x-r['Position'][0], z-r['Position'][2]; u, v = (dx*math.cos(a)-dz*math.sin(a))/r['Size'][0], (dx*math.sin(a)+dz*math.cos(a))/r['Size'][2]
        return y+h*(min(u+.5, .5-v) if r['Shape'] == 'Corner' else v+.5)
    def palm(s, x, y, z, height, width, lean, yaw=0, label=None, name='Palm'):
        """Batang melengkung dari 5 ruas, tajuk 3 pelepah silang."""
        t = width; dx, dz = lean
        n = 5
        for i in range(n):   # tiap ruas bergeser kurang dari setengah lebarnya, supaya batangnya tidak putus
            k = (i/(n-1))**1.5; w = t*(1-.09*i)
            s.add(name+('TrunkTop' if i else 'Trunk'), (w, height/n+(.6 if i < n-1 else 0), w), (x+dx*k, y+height*i/n, z+dz*k), None, yaw+i*5, 'Trunk')
        for i in range(3): s.add(name+'Leaves', (height*.62, 2.4-.5*i, height*.2), (x+dx, y+height-1+.15*i, z+dz), None, yaw+60*i, 'Leaves', label if i == 0 else None)
    def points(s, group, prefix, spots): s.groups[group] = {f'{prefix}{i+1:02d}': dict(Position=p) for i, p in enumerate(spots)}
    # --- tanaman (cetakan ServerStorage.Assets.Fortress.Decor): panggil sesudah titik isi, supaya tidak menutupinya
    def plant(s, name, x, z, scale, yaw=None): s.decor.append(dict(Name=name, Position=(round(x, 2), round(s.height(x, z), 2)-.05, round(z, 2)), Yaw=round(s.rng.uniform(0, 360) if yaw is None else yaw), Scale=round(scale, 2)))
    def cluster(s, x, z, r, n, names=('AO_TropicalBush', 'PlantFern', 'AO_TropicalBush')):
        """n tanaman di sekitar (x, z): hanya di rumput, tidak di jalan, tanjakan, atau titik isi."""
        spots = [v['Position'] for g in s.groups.values() for v in g.values()]; done = 0
        for _ in range(80):
            if done == n: break
            a, q = s.rng.uniform(0, 2*math.pi), r*math.sqrt(s.rng.uniform(.15, 1)); px, pz = x+math.cos(a)*q, z+math.sin(a)*q
            on = [b for b in s.solid() if s.inside(px, pz, b, -1.5)]; h = s.height(px, pz)
            if not on or max(on, key=lambda b: b['Position'][1]+b['Size'][1]).get('Tone') != 'Grass' or any(b.get('Shape') and s.inside(px, pz, b, 1.2 if b['Shape'] == 'Corner' else 5) for b in s.blocks): continue
            if any(s.inside(px, pz, b, 1.2) and b['Position'][1]+b['Size'][1] > h+.6 for b in s.solid()): continue   # tidak tumbuh di dalam batu
            if any(math.dist((px, pz), (v[0], v[2])) < 4.5 for v in spots) or any(math.dist((px, pz), (d['Position'][0], d['Position'][2])) < 2.6 for d in s.decor if not d['Name'].startswith('AO_Palm')): continue
            name = names[done % len(names)]; s.plant(name, px, pz, s.rng.uniform(*SCALES.get(name, (.7, 1.2) if name == 'AO_TropicalBush' else (1, 1.5)))); done += 1
    # --- pemeriksaan
    @staticmethod
    def inside(x, z, r, pad=0):
        a = math.radians(r.get('Yaw', 0)); dx, dz = x-r['Position'][0], z-r['Position'][2]
        return abs(dx*math.cos(a)-dz*math.sin(a)) < r['Size'][0]/2+pad and abs(dx*math.sin(a)+dz*math.cos(a)) < r['Size'][2]/2+pad
    def solid(s): return [r for r in s.blocks if not r['Name'].endswith(('Leaves', 'TrunkTop'))]
    def height(s, x, z):
        if s.memo is None: return s._height(x, z)
        if (x, z) not in s.memo: s.memo[(x, z)] = s._height(x, z)
        return s.memo[(x, z)]
    def _height(s, x, z):
        top = 0 if abs(x) < s.w/2 and abs(z) < s.d/2 else -99
        for r in s.solid():
            if s.inside(x, z, r):
                top = max(top, s.surface(r, x, z))
        return top
    def prefill(s): return {}   # pulau besar mengisinya sekaligus (Big.raster di island_timberfall_chute.py)
    def check(s):
        bad = []; s.memo = s.prefill()   # balok tidak berubah selama pemeriksaan
        for g, items in s.groups.items():
            for k, v in items.items():
                x, y, z = v['Position']; h = s.height(x, z)
                if abs(h-y) > .05: bad.append(f'{g}.{k}: tinggi data {y}, lantai {h:.2f}'); v['Position'] = (x, round(h, 3), z)
                if g != 'Places' and any(s.height(x+dx, z+dz) > h+1.2 for dx in (-2.5, -1.2, 0, 1.2, 2.5) for dz in (-2.5, -1.2, 0, 1.2, 2.5)): bad.append(f'{g}.{k}: mepet balok')
                if abs(x) > s.w/2-5 or abs(z) > s.d/2-5: bad.append(f'{g}.{k}: di luar daratan')
        flat = [r for r in s.solid() if not r.get('Shape')]
        for i, a in enumerate(flat):
            for b in flat[i+1:]:
                if a.get('Tone') == b.get('Tone') == 'Sand': continue   # pasir setingkat menyatu jadi satu hamparan
                ya, yb = a['Position'][1]+a['Size'][1], b['Position'][1]+b['Size'][1]
                if abs(ya-yb) < GAP and s.overlap(a, b): bad.append(f"sebidang: {a['Name']} {a['Position']} & {b['Name']} {b['Position']} (Y {ya:.2f})")
        # tepi air: sisi yang bisa dinaiki dari laut (puncak pertama <= 2,5 stud di atas air)
        easy = total = 0
        for i in range(120):
            a = 2*math.pi*i/120; prev = -99
            for k in range(max(700, int(s.d*.65/.35)), 0, -1):
                rr = k*.35; x, z = math.cos(a)*rr*s.w/s.d, math.sin(a)*rr; h = s.height(x, z)
                if h > -50: easy += h <= -1.5; total += 1; break
        bad += s.traps() + s.unreachable() + s.around()
        area = [(x, z) for x in range(-int(s.w/2), int(s.w/2), 2) for z in range(-int(s.d/2), int(s.d/2), 2)]
        hs = [s.height(x, z) for x, z in area]; low = sum(h < 2 for h in hs)/len(hs); high = sum(h > 8 for h in hs)/len(hs)
        print(f'balok {len(s.blocks)} | rendah {low:.0%} sedang {1-low-high:.0%} tinggi {high:.0%} | tepi air yang mudah dinaiki {easy/total:.0%}')
        print('\n'.join(bad) or 'BERSIH'); return bad
    def traps(s, step=2, jump=6.5):
        """Tempat yang bisa dimasuki pemain tetapi tidak bisa ditinggalkan (lompat setinggi `jump`)."""
        nx, nz = int((s.w/2+25)/step), int((s.d/2+25)/step)
        h = {(i, j): max(s.height(i*step, j*step), -4) for i in range(-nx, nx+1) for j in range(-nz, nz+1)}
        start = s.groups['Places']['Arrival']['Position']; start = (round(start[0]/step), round(start[2]/step))
        def spread(ok):
            seen, todo = {start}, [start]
            while todo:
                i, j = todo.pop()
                for c in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                    if c in h and c not in seen and ok(h[(i, j)], h[c]): seen.add(c); todo.append(c)
            return seen
        into = spread(lambda a, b: b-a <= jump); back = spread(lambda a, b: a-b <= jump)
        return [f'terjebak di sekitar ({i*step}, {j*step}), lantai {h[(i, j)]:.1f}' for i, j in sorted(into-back)]
    def unreachable(s, step=2, jump=7.4, walk=1.05):   # mesin jalur Roblox: undakan 1,0 dijalani, 1,1 sudah tidak (terukur di Three Palms)
        """Tempat yang bisa diinjak pemain (lompat) tetapi tidak bisa dijalani musuh (langkah <= `walk`, tanpa lompat)."""
        nx, nz = int((s.w/2+25)/step), int((s.d/2+25)/step)
        h = {(i, j): max(s.height(i*step, j*step), -4) for i in range(-nx, nx+1) for j in range(-nz, nz+1)}
        a = s.groups['Places']['Arrival']['Position']
        def spread(start, up, down, sea):
            seen, todo = {start}, [start]
            while todo:
                i, j = todo.pop()
                for c in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                    if c in h and c not in seen and (sea or h[c] > -3.9) and -down <= h[c]-h[(i, j)] <= up: seen.add(c); todo.append(c)
            return seen
        player = spread((-nx, -nz), jump, 99, True); enemy = spread((round(a[0]/step), round(a[2]/step)), walk, walk, False)
        lost = {c for c in player-enemy if h[c] > -3.9 and not any((c[0]+u, c[1]+v) in enemy and abs(h[(c[0]+u, c[1]+v)]-h[c]) < 1 for u in (-1, 0, 1) for v in (-1, 0, 1))}
        out = []
        trunks = [r for r in s.blocks if r['Name'].endswith('Trunk')]   # puncak batang tertutup tajuk: tidak bisa dipijak
        lost = {c for c in lost if not any(s.inside(c[0]*step, c[1]*step, r) for r in trunks)}
        flanks = [r for r in s.blocks if r['Name'] == 'Flank']   # lereng curam bukit: pemain merosot, bukan tempat aman
        lost = {c for c in lost if not any(s.inside(c[0]*step, c[1]*step, r, 1) for r in flanks)}
        while lost:   # satu baris per kelompok
            todo = [lost.pop()]; group = list(todo)
            while todo:
                i, j = todo.pop()
                for c in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
                    if c in lost and abs(h[c]-h[(i, j)]) < 1: lost.discard(c); todo.append(c); group.append(c)
            i, j = group[len(group)//2]; out.append(f'AI tidak bisa ke sekitar ({i*step}, {j*step}), lantai {h[(i, j)]:.1f}, {len(group)*step*step} stud persegi')
        return out
    # --- tanpa sisi belakang (user 2026-12-24, Island_SOP 2.3): kapal datang dari segala arah, jadi tiap arah diperiksa sama
    def around(s, sides=12, wall=4, deck=12, off=45, monolith=22):
        """Tiap arah datang: tepi mudah dinaiki >= 45%, tertutup dinding <= 45%, Beacon <= `far` detik (Tipe 1: 13); Beacon terlihat dari >= 10 arah."""
        bx, by, bz = s.groups['Places']['Beacon']['Position']; bad, table, seen = [], [], 0; out = max(150, .62*math.hypot(s.w, s.d))
        step = 2; walk = s.walk_from(bx, bz, step)
        for k in range(sides):
            mid = 360*k/sides; easy = blocked = rays = 0; best = 1e9
            for t in range(-6, 7):   # 13 garis dari laut ke tengah pulau
                a = math.radians(mid+t*360/sides/13); dx, dz = math.sin(a), -math.cos(a); r = out; h = -99   # 0 = depan (-Z), 90 = +X
                while r > 20 and s.height(dx*r, dz*r) < -50: r -= .5
                rays += 1; edge = r; prev = s.height(dx*r, dz*r); easy += prev <= -1.5+1.6; stop = prev > .5
                while r > edge-45 and not stop:   # dinding = naik > `wall` dalam 1,5 stud sebelum 45 stud ke dalam
                    r -= 1.5; now = s.height(dx*r, dz*r); stop = now-prev > wall; prev = now
                blocked += stop
                for q in range(0, 16, 2): best = min(best, walk.get((round(dx*(edge-q)/step), round(dz*(edge-q)/step)), 1e9)+q)
            a = math.radians(mid); r = out; dx, dz = math.sin(a), -math.cos(a)
            while r > 20 and s.height(dx*r, dz*r) < -50: r -= .5
            ex, ez = dx*(r+off), dz*(r+off); clear = True; n = 160; ty = by+monolith*.6
            for i in range(1, n-4):
                u = i/n
                if s.height(ex+(bx-ex)*u, ez+(bz-ez)*u) > deck+(ty-deck)*u: clear = False; break
            seen += clear; sec = best/16
            table.append(f'{mid:.0f}:naik {easy/rays:.0%} dinding {blocked/rays:.0%} {sec:.1f}dtk {"lihat" if clear else "TERTUTUP"}')
            if easy/rays < .45: bad.append(f'arah {mid:.0f}: tepi yang mudah dinaiki hanya {easy/rays:.0%}')
            if blocked/rays > .45: bad.append(f'arah {mid:.0f}: {blocked/rays:.0%} tertutup dinding, terasa seperti sisi belakang')
            if sec > s.far: bad.append(f'arah {mid:.0f}: {sec:.1f} detik jalan ke Beacon')
        if seen < s.see: bad.append(f'Beacon hanya terlihat dari {seen} dari {sides} arah laut')
        print('ARAH (0 = -Z, 90 = +X) '+' | '.join(table)); return bad
    def walk_from(s, x, z, step=2, up=1.05):
        """Jarak jalan kaki (stud) dari tiap titik kisi ke (x, z), aturan langkah sama dengan unreachable()."""
        import heapq
        nx, nz = int((s.w/2+25)/step), int((s.d/2+25)/step)
        h = {(i, j): s.height(i*step, j*step) for i in range(-nx, nx+1) for j in range(-nz, nz+1)}
        o = (round(x/step), round(z/step)); far = {o: 0}; todo = [(0, o)]
        while todo:
            d, (i, j) = heapq.heappop(todo)
            if d > far[(i, j)]: continue
            for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                c = (i+u, j+v); e = d+step*math.hypot(u, v)
                if h.get(c, -99) > -50 and abs(h[c]-h[(i, j)]) <= up*math.hypot(u, v) and e < far.get(c, 1e9): far[c] = e; heapq.heappush(todo, (e, c))
        return far
    def overlap(s, a, b):
        for n in range(-9, 10):
            for m in range(-9, 10):
                t = math.radians(a.get('Yaw', 0)); lx, lz = a['Size'][0]/2*n/9.01, a['Size'][2]/2*m/9.01
                x = a['Position'][0]+lx*math.cos(t)+lz*math.sin(t); z = a['Position'][2]-lx*math.sin(t)+lz*math.cos(t)
                if s.inside(x, z, b):
                    y = a['Position'][1]+a['Size'][1]
                    if s.height(x, z) < y+.02: return True   # benar-benar terlihat, tidak tertutup balok lain
        return False
    def write(s, name): design_plan.write(name, dict(Blocks=s.blocks, **s.groups, Decor=s.decor))
