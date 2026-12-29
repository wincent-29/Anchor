"""Selaraskan pose semua musuh yang berubah (tanpa gambar), lalu tulis yang masih cacat.  python warm.py [EnemyId ...]"""
import os, subprocess, sys, kit, solid
ALL = [e for e, (b, _) in kit.ENEMIES.items() if not b.startswith('Skeleton')]
def one(e):
    for n, p in kit.load(e).items():
        W, G, i = kit.solve(p); t = kit.judge(p, i) + ['tembus ' + q for q in solid.bad(e, W, G, kit.off(W))]
        if t: print(e, n, '|', '; '.join(t))
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf8'); E = sys.argv[1:] or ALL
    if len(E) == 1: one(E[0])
    else:   # tiga musuh sekaligus, masing-masing 4 proses
        from concurrent.futures import ThreadPoolExecutor
        go = lambda e: subprocess.run([sys.executable, __file__, e], capture_output=True, text=True, encoding='utf8', env=dict(os.environ, FIT='4'))
        with ThreadPoolExecutor(3) as pool:
            for r in pool.map(go, E): print(r.stdout, r.stderr[-700:], end='')
