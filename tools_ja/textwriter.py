# ROM の中の文章を日本語に差しかえる
#   ポインタで指されている文章：入るなら同じ場所に書く。入らない・途中を指す別の文章と重なる
#   ときは、あき領域に書いてポインタを全部書きかえる
import os, sys, json, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc, dec

ROM_BASE = 0x08000000
SCRIPT_LO, SCRIPT_HI = 0x340000, 0x500000   # マップのスクリプトがある範囲


class TextWriter:
    def __init__(self, rom, data_base, data_end):
        self.r = rom
        self.base = data_base
        self.pos = data_base
        self.end = data_end
        self.done = {}            # 元の場所 → 新しい場所
        self.first = {}           # 元の場所 → (英語の最初のバイト, 日本語の最初のバイト)
        self._index()

    def _index(self):
        from romscan import find_refs
        self.refs = find_refs(self.r.d)
        # マップのスクリプトからたどれる文章（前のバイトが FF などでなくても文章の始まり）も加える
        from reach import reachable
        d = bytes(self.r.d)
        reach = set(reachable(d))
        # スクリプトの命令のあと（02/03 の次）から始まる本当の文章も加える
        for t in list(reach):
            e = d.find(b'\xff', t)
            for k in range(t + 1, min(e, t + 48)):
                if d[k - 1] in (2, 3) and d[k] not in (0xff, 0xfe) \
                        and d.find(struct.pack('<I', ROM_BASE + k)) >= 0:
                    reach.add(k)
        # スクリプトの loadword 0（0F 00 ＋ポインタ）で読む文（木・がけ・ジムの再戦など、マップから直接たどれない所）
        import re as _re
        for m in _re.finditer(rb'\x0f\x00(...)\x08', d[SCRIPT_LO:SCRIPT_HI], _re.S):
            t = int.from_bytes(m.group(1), 'little')
            if SCRIPT_LO <= t < 0x1000000 and d[t - 1] in (0xff, 2, 3):
                reach.add(t)
        # たどれる文章は、ROM のどこにあるポインタも（そろっていないものも）書きかえる
        for t in sorted(reach):
            ptr = struct.pack('<I', ROM_BASE + t)
            have = set(self.refs.get(t, []))
            i = d.find(ptr)
            while i >= 0:
                if i not in have:
                    self.refs[t].append(i)
                i = d.find(ptr, i + 1)
        self.starts = sorted(self.refs)

    def strings(self, minlen=1):
        """ポインタで指されている文章（FF で終わる）を (場所, 英語) で返す"""
        d = self.r.d
        for t in self.starts:
            e = d.find(b'\xff', t, t + 4000)
            if e < 0 or e - t < minlen:
                continue
            yield t, dec(d[t:e])

    def _end(self, t):
        return self.r.d.find(b'\xff', t, t + 4000)

    def _inner_ref(self, t, e):
        import bisect
        i = bisect.bisect_right(self.starts, t)
        return i < len(self.starts) and self.starts[i] <= e

    def alloc(self, b):
        b = b + b'\xff'
        if self.pos + len(b) > self.end:
            raise SystemExit('あき領域が足りない')
        o = self.pos
        self.r.put(o, b)
        self.pos += len(b)
        return o

    def replace(self, t, jp_bytes):
        """t（ROM オフセット）から始まる文章を jp_bytes（FF なし）にする"""
        e = self._end(t)
        if jp_bytes and self.r.d[t] != jp_bytes[0]:
            self.first[t] = (self.r.d[t], jp_bytes[0])
        if len(jp_bytes) <= e - t and not self._inner_ref(t, e):
            self.r.d[t:t + len(jp_bytes)] = jp_bytes
            self.r.d[t + len(jp_bytes)] = 0xFF
            for i in range(t + len(jp_bytes) + 1, e + 1):
                self.r.d[i] = 0xFF
            return t
        o = self.alloc(jp_bytes)
        for p in self.refs[t]:
            # 4 バイトそろえでないポインタは、スクリプトの範囲の中のものだけが本物。
            # それ以外はたまたまポインタの形をした画像などのデータなので書きかえない
            if p % 4 and not (SCRIPT_LO <= p < SCRIPT_HI):
                continue
            struct.pack_into('<I', self.r.d, p, ROM_BASE + o)
        self.done[t] = o
        return o
