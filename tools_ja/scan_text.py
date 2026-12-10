# Journey の ROM から、ポインタで指されている英語の文字列を探して一覧にする
import os, struct, json, collections
HERE = os.path.dirname(os.path.abspath(__file__))
# 環境変数 JOURNEY_SRC で別の版の ROM を指定できる（なしなら roms/journey.gba）
d = open(os.environ.get('JOURNEY_SRC') or os.path.join(HERE, '..', 'roms', 'journey.gba'), 'rb').read()
ptr = collections.Counter()
for o in range(0, len(d) - 3, 4):
    v = struct.unpack_from('<I', d, o)[0]
    if 0x08000000 <= v < 0x0A000000:
        ptr[v - 0x08000000] += 1
ok = set(range(0xA1, 0x100)) | set(range(0x00, 0x30))
out = []
for t, n in sorted(ptr.items()):
    if t >= len(d):
        continue
    e = d.find(b'\xff', t, t + 2000)
    if e < 0 or e - t < 3:
        continue
    s = d[t:e]
    letters = sum(1 for b in s if 0xBB <= b <= 0xEE)
    if letters >= 3 and letters / len(s) > 0.5 and all(b in ok for b in s):
        out.append({'offset': '%07X' % t, 'len': e - t, 'refs': n})
os.makedirs(os.path.join(HERE, '..', 'work'), exist_ok=True)
json.dump(out, open(os.path.join(HERE, '..', 'work', 'text_list.json'), 'w'), indent=0)
print('文字列', len(out), '件', sum(x['len'] + 1 for x in out), 'バイト')
