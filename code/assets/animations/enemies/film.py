"""Strip film klip dengan model asli + periksa tembus.  python film.py <keluaran.png> <EnemyId> <yaw> <kolom> <Klip> ...   yaw: 145 serong depan, -90 samping kanan, 0 belakang
Tiap klip satu baris (bingkai tersebar rata); pemeriksa memakai SEMUA bingkai. Tanpa gambar: keluaran '-'"""
import json, os, subprocess, sys, tempfile, time
from kit import ENEMIES, HERE, MODELS
def main(out, e, yaw, cols, *names):
    import msvcrt
    names = names or sorted(n[:-5] for n in os.listdir(f'{HERE}/clips/{e}')); b, w = ENEMIES[e]; tmp = tempfile.mktemp('.json'); json.dump(dict(out=out if out == '-' else os.path.abspath(out), blend=f'{MODELS}/{b}.blend', k=json.load(open(f'{MODELS}/{b}.json'))['k'], weapon=w, yaw=float(yaw), cols=int(cols), clips=[dict(name=n, frames=json.load(open(f'{HERE}/clips/{e}/{n}.json'))) for n in names]), open(tmp, 'w')); fh = open(f'{tempfile.gettempdir()}/enemy_pose_blender.lock', 'w')
    while True:
        try: msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(.3)
    r = subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe', '--background', '--python-exit-code', '1', '--python', f'{HERE}/film_render.py', '--', tmp], capture_output=True, text=True, encoding='utf8', errors='replace'); fh.close(); os.remove(tmp)
    print('\n'.join(e + ' ' + q[4:] for q in r.stdout.splitlines() if q.startswith('CEK '))); r.returncode and sys.exit(r.stderr[-2000:])
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf8'); main(*sys.argv[1:])
