# HoldGlass.glb: kaca mulut tangga dek bawah, 10 x 10 stud, sisinya terlihat dari atas tetapi normalnya ke BAWAH.
# Dengan begitu matahari & langit tidak memantul di sana (kilau putih), sedangkan laut di belakangnya tetap terhapus.
import json, struct, os
P = [(-5, 0, -5), (-5, 0, 5), (5, 0, 5), (5, 0, -5)]
N = [(0, -1, 0)] * 4
UV = [(0, 0), (0, 1), (1, 1), (1, 0)]
I = [0, 1, 2, 0, 2, 3]
pack = lambda rows: b''.join(struct.pack('<%df' % len(r), *r) for r in rows)
parts = [pack(P), pack(N), pack(UV), struct.pack('<6H', *I)]
views, blob = [], b''
for p, target in zip(parts, (34962, 34962, 34962, 34963)):
    views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(p), 'target': target})
    blob += p + b'\0' * (-len(p) % 4)
doc = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': 'HoldGlass'}],
       'meshes': [{'name': 'HoldGlass', 'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3}]}],
       'buffers': [{'byteLength': len(blob)}], 'bufferViews': views,
       'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': 4, 'type': 'VEC3', 'min': [-5, 0, -5], 'max': [5, 0, 5]},
                     {'bufferView': 1, 'componentType': 5126, 'count': 4, 'type': 'VEC3'},
                     {'bufferView': 2, 'componentType': 5126, 'count': 4, 'type': 'VEC2'},
                     {'bufferView': 3, 'componentType': 5123, 'count': 6, 'type': 'SCALAR'}]}
j = json.dumps(doc).encode(); j += b' ' * (-len(j) % 4)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'HoldGlass.glb')
with open(out, 'wb') as f:
    f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)))
    f.write(struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
