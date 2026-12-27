# Buang balok penutup (Bulge) yang menggantung di udara atau menutup titik isi, menurut laporan body_check.py (dijalankan tanpa `tulis`).
#   python bulge_trim.py <berkas Bulge.luau> <laporan body_check>
import math, re, sys
path, report = sys.argv[1:3]
bad = []
for line in open(report, encoding='utf8', errors='ignore'):
    if 'MELAYANG Bulge' in line:   # (x,y,z)xN/tinggi: hanya yang luas atau tinggi
        bad += [tuple(map(float, m[:3])) for m in re.findall(r'\(([-\d.]+),([-\d.]+),([-\d.]+)\)x(\d+)/([\d.]+)', line) if int(m[3]) > 8 or float(m[4]) > 3]
    elif ' TITIK ' in line and 'Bulge' in line:
        bad.append(tuple(map(float, re.search(r'\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)', line).groups())))
out, gone = [], 0
for line in open(path, encoding='utf8'):
    m = re.search(r'Size = Vector3.new\(([^)]*)\), Position = Vector3.new\(([^)]*)\)(?:, Yaw = ([-\d.]+))?', line)
    if m:
        s, p = ([float(v) for v in m[k].split(',')] for k in (1, 2)); y = math.radians(float(m[3] or 0))
        def near(q):
            dx, dz = q[0] - p[0], q[2] - p[2]
            u, v = dx * math.cos(y) - dz * math.sin(y), dx * math.sin(y) + dz * math.cos(y)
            return abs(u) < s[0] / 2 + 1.3 and abs(v) < s[2] / 2 + 1.3 and p[1] - 3 < q[1] < p[1] + s[1] + 2
        if any(near(q) for q in bad): gone += 1; continue
    out.append(line)
open(path, 'w', encoding='utf8', newline='\n').write(''.join(out)); print('dibuang', gone, 'dari', gone + sum('Size =' in l for l in out))
