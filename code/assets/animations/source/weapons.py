# Data senjata untuk semua skrip animasi (pose_check, pose_sheet, stage/...). Tanpa numpy, jadi bisa dipakai di dalam Blender.
# Archetype, jumlah tangan, dan genggaman (Grip) DIBACA dari src/shared/Config, jadi game & Blender tidak bisa berbeda.
# Yang ditulis di sini hanya bentuk model yang tidak dibutuhkan game. Senjata baru: tambah barisnya di SHAPE.
#   python weapons.py                 -> daftar senjata + pemeriksaan
#   python weapons.py folder <Klip>   -> folder klip itu (= archetype-nya), dipakai run.sh
import glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); CONFIG = f'{HERE}/../../../src/shared/Config'; ANIM = os.path.dirname(HERE)
PALM = (0, -.158, 0)   # Grip kosong di Config
# edge  = sisi tajam: 'one' (-Y saja) | 'both'; kosong = tidak diperiksa
# trail = garis mata bilah di ruang tangan (sumbu Blender), untuk jejak pratinjau
# guard = letak pelindung tangan di sepanjang senjata (hanya senjata yang dipikul)
# mid   = titik yang diukur sebagai ujung (kosong = 80% panjang)
# led   = True: sudah dibuat dengan badan memimpin & limb lepas (user 2026-12-24), jadi aturan itu WAJIB lulus; senjata lama baru ditandai LIHAT
# grip  = genggaman model baru yang BELUM terpasang (Config masih untuk model lama); saat memasang: pindahkan ke Config, hapus dari sini
# slam  = klip hantaman dari atas kepala: wajib jatuh tegak lurus
SHAPE = dict(
    BoardingAxe=dict(edge='one', trail=((0, 1.55, -1.15), (0, 3.15, -1.3)), mid=-2.4, slam=('CleaveDown', 'Swing3'), led=True),
    BoardingPike=dict(trail=((0, 5.9, 0), (0, 8, 0)), led=True),
    Blunderbuss=dict(),
    CaptainsGreatsword=dict(edge='both', trail=((0, 1.6, 0), (0, 5.2, 0)), guard=(-1.15, -1.75), slam=('Slash3', 'Leap')),
    Cutlass=dict(edge='one', trail=((0, 1.4, .1), (0, 3.65, .3)), mid=-2.9, led=True),
    Flintlock=dict(),
    DualDagger=dict(edge='both', trail=((0, 1.3, -.16), (0, 3.3, -.16))))
def _read(p): return open(f'{CONFIG}/{p}', encoding='utf8').read()
def _archetypes():
    out = {}
    for n, body in re.findall(r'^\t(\w+) = \{(.*?\}),?\s*\},?$', _read('ArchetypesConfig.luau'), re.M | re.S):
        out[n] = dict(kind=re.search(r'Kind = "(\w+)"', body)[1], hands=int(re.search(r'Hands = (\d)', body)[1]), paired='Paired = true' in body, swings=re.findall(r'"(\w+)"', re.search(r'Swings = \{(.*?)\}', body, re.S)[1]))
    return out
def _tools():
    out = {}
    for n, body in re.findall(r'^\t(\w+) = \{\n(.*?)^\t\},', _read('ToolsConfig.luau').split('local WEAPONS')[1].split('local WEAPON_ORDER')[0], re.M | re.S):
        a = re.search(r'Archetype = "(\w+)"', body)
        if a: out[n] = dict(archetype=a[1], own='OwnCombo = true' in body)
    return out
def _grip(tool):
    p = f'{CONFIG}/Moves/{tool}.luau'; m = os.path.exists(p) and re.search(r'^\tGrip = CFrame\.new\(([^)]*)\)', open(p, encoding='utf8').read(), re.M)
    return tuple(float(x) for x in m[1].split(',')) if m else PALM
ARCHETYPES = _archetypes(); WEAPONS = _tools(); TOOLS = tuple(SHAPE)
def _tilt(tool):   # kemiringan senjata satu tangan di genggaman (derajat, 0 = tegak lurus lengan bawah, 90 = meneruskan lengan): TILT di Config/Moves/<Tool>. Pergelangan tidak dianimasikan (user 2026-12-29)
    p = f'{CONFIG}/Moves/{tool}.luau'; m = os.path.exists(p) and re.search(r'^local TILT = ([\d.]+)', open(p, encoding='utf8').read(), re.M); return float(os.environ.get('TILT_' + tool, m[1] if m else 0))
TILT = {t: _tilt(t) for t in TOOLS}
GRIP = {t: SHAPE[t].get('grip') or _grip(t) for t in TOOLS}
FREE = tuple(t for t in TOOLS if os.path.exists(f'{CONFIG}/Moves/{t}.luau') and re.search(r'^\tFreeWeapon = true', _read(f'Moves/{t}.luau'), re.M))
pick = lambda k: {t: s[k] for t, s in SHAPE.items() if k in s}
EDGE, TRAIL, GUARD, MID, LED = pick('edge'), pick('trail'), pick('guard'), pick('mid'), tuple(pick('led'))
of = lambda t: ARCHETYPES[WEAPONS[t]['archetype']]
TWO = tuple(t for t in TOOLS if of(t)['kind'] == 'Melee' and of(t)['hands'] == 2)   # jarak dekat dua tangan
PAIRED = tuple(t for t in TOOLS if of(t)['paired'])
SLAM = tuple(t + c for t, s in SHAPE.items() for c in s.get('slam', ()))
STANCE = {k: float(v) for k, v in re.findall(r'(\w+) = ([\d.]+)', re.search(r'Stance = \{(.*?)\n\t\t\}', _read('CombatConfig.luau'), re.S)[1])}   # penegak kaki di game (AttackStepSimulation)
_walks = {}
def walks():   # nama klip tanpa versi -> gerak ber-Walk (kakinya ditegakkan kode)? Klip baru yang belum di Config tidak ada di sini = dinilai apa adanya
    if not _walks:
        ids = {str(v): k.split('_v')[0] for k, v in json.load(open(f'{HERE}/clip_ids.json')).items()}
        for t in TOOLS:
            if not os.path.exists(f'{CONFIG}/Moves/{t}.luau'): continue   # senjata yang geraknya belum dipasang
            text = _read(f'Moves/{t}.luau'); helper = re.search(r'local function (\w+)\(', text)   # mis. slash(...) di DualDagger
            for i, body in re.findall(r'Animation = "rbxassetid://(\d+)"((?:(?!Animation = ).)*?Walk = (?:true|false))', text, re.S):
                if i in ids: _walks[ids[i]] = body.endswith('true')
            if helper and 'Walk = true' in text:
                for i in re.findall(helper[1] + r'\("rbxassetid://(\d+)"', text):
                    if i in ids: _walks[ids[i]] = True
    return _walks
def tool_of(clip): return next((t for t in (*TOOLS, *WEAPONS) if clip.startswith(t)), None)
def folder(clip): t = tool_of(clip); return WEAPONS[t]['archetype'] if t else 'Other'   # Other = tanpa archetype (Magic Lab, langkah tanpa senjata)
def design(clip): return f'{ANIM}/stage/clips/{folder(clip)}/{clip}.py'
def blend(clip): return f'{ANIM}/blend/{folder(clip)}/{clip}.blend'
if __name__ == '__main__':
    if sys.argv[1:2] == ['folder']: print(folder(sys.argv[2])); sys.exit()
    for a, d in ARCHETYPES.items(): print(f"{a:11} {d['kind']:7} {d['hands']} tangan  {' > '.join(d['swings']):38}", *(t + ('*' if w['own'] else '') for t, w in WEAPONS.items() if w['archetype'] == a))
    print('* = urutan pukulan sendiri'); print('Grip:', GRIP)
    lost = [os.path.basename(p) for p in glob.glob(f'{ANIM}/stage/clips/*/*.py') + glob.glob(f'{ANIM}/blend/*/*.blend') if os.path.basename(os.path.dirname(p)) != folder(os.path.basename(p))]
    print('Salah folder:', lost or 'tidak ada')
