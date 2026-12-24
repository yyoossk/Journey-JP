# ROM の中の文章を日本語に差しかえる
#   ポインタで指されている文章：入るなら同じ場所に書く。入らない・途中を指す別の文章と重なる
#   ときは、あき領域に書いてポインタを全部書きかえる
import os, sys, json, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from charmap import enc, dec

ROM_BASE = 0x08000000
# マップのスクリプトがある範囲（v1.0.4。スクリプトは 0x30BBCF〜0x43F6A1。v1.0.1 は 0x340000〜0x500000 で、
# 同じ所（前後のデータが同じ）に合わせた）
from romscan import CODE_END as SCRIPT_LO
SCRIPT_HI = 0x49D5E8


def map_header_slots(d, table=0x133CA28):    # gMapGroups の中（v1.0.4。v1.0.1 は 0x12C6FC4）
    """マップのヘッダーの +0〜+0F（4 つのポインタ）のバイトの場所の集まり"""
    P = lambda o: struct.unpack_from('<I', d, o)[0]
    ok = lambda v: 0x08000000 <= v < 0x0A000000
    s = table
    while ok(P(s - 4)):
        s -= 4
    e = table
    while ok(P(e + 4)):
        e += 4
    lists = sorted(set(P(o) - ROM_BASE for o in range(s, e + 4, 4)))
    out = set()
    for i, l in enumerate(lists):
        end = lists[i + 1] if i + 1 < len(lists) else s
        o = l
        while o < end and o < l + 1600 and ok(P(o)):
            h = P(o) - ROM_BASE
            if ok(P(h)) and ok(P(h + 4)):
                out.update(range(h, h + 16))
            o += 4
    return out


def _ptr_positions(d, targets):
    """{t: [ROM_BASE+t の 4 バイトがある場所（そろっていない所も、小さい順）]}。一度も無い t は入らない"""
    import numpy as np
    a = np.frombuffer(bytes(d), dtype=np.uint8)
    n = len(a) - 3
    v = (a[:n].astype(np.uint32) | (a[1:n + 1].astype(np.uint32) << 8)
         | (a[2:n + 2].astype(np.uint32) << 16) | (a[3:n + 3].astype(np.uint32) << 24))
    want = np.array(sorted(ROM_BASE + t for t in targets), dtype=np.uint32)
    hit = np.nonzero(np.isin(v, want))[0]
    out = collections.defaultdict(list)
    for i, x in zip(hit.tolist(), v[hit].tolist()):
        out[x - ROM_BASE].append(i)
    return out


class FreeList:
    """使わなくなった所（あき）の集まり。[始め, 終わり) の区間を持つ。
    take() は入るうちでいちばん小さい区間（同じ大きさなら前の方）から切り出す。
    used は ここから切り出した区間（あとで「書いてよい所」を確かめるのに使う）"""

    def __init__(self):
        self.iv = []              # [始め, 終わり)（場所の順）
        self.by_size = []         # (大きさ, 始め)（大きさの順）
        self.used = []
        self.total = 0

    def add(self, a, b):
        import bisect
        if b > a:
            bisect.insort(self.iv, [a, b])
            bisect.insort(self.by_size, (b - a, a))
            self.total += b - a

    def left(self):
        return sum(b - a for a, b in self.iv)

    def largest(self):
        return self.by_size[-1][0] if self.by_size else 0

    def _cut(self, a, b, s, n):
        import bisect
        k = bisect.bisect_left(self.iv, [a, b])
        assert self.iv[k] == [a, b]
        repl = []
        if s > a:
            repl.append([a, s])
        if s + n < b:
            repl.append([s + n, b])
        self.iv[k:k + 1] = repl
        j = bisect.bisect_left(self.by_size, (b - a, a))
        del self.by_size[j]
        for x, y in repl:
            bisect.insort(self.by_size, (y - x, x))
        self.used.append((s, s + n))
        return s

    def take(self, size, align=1, near=None, reach=0x3FF000):
        """size バイトを切り出して その場所（align の倍数）を返す（なければ None）。
        near があれば、切り出す所の全部が near から reach の中にあるものだけ"""
        import bisect
        if near is None:
            j = bisect.bisect_left(self.by_size, (size, -1))
            for j in range(j, len(self.by_size)):
                n, a = self.by_size[j]
                s = (a + align - 1) & ~(align - 1)
                if s + size <= a + n:
                    return self._cut(a, a + n, s, size)
            return None
        best = None
        for a, b in self.iv:
            s = (a + align - 1) & ~(align - 1)
            if s + size > b or abs(s - near) > reach or abs(s + size - near) > reach:
                continue
            if best is None or b - a < best[1] - best[0]:
                best = (a, b, s)
        return None if best is None else self._cut(best[0], best[1], best[2], size)

    def inside(self, a, b):
        """[a, b) が、あきに入れた区間（使ったもの・まだのもの）と重なるか"""
        import bisect
        k = bisect.bisect_right(self.iv, [b, b]) - 1
        if k >= 0 and self.iv[k][1] > a:
            return True
        for x, y in self.used:
            if x < b and a < y:
                return True
        return False


def _low_bytes(head):
    """head の中の 0x01〜0x1F のバイトの数（文字の色・効果音などの制御コード FC xx… / FD xx の引数は数えない。
    「{FC 06 01}{FD 01} flashed…」「Mild {FC 01 06}…」のような文が、ポインタの表とまちがえられて外れていた）"""
    from charmap import FC_ARGS
    n, i = 0, 0
    while i < len(head):
        c = head[i]
        if c == 0xFC and i + 1 < len(head):
            op = head[i + 1]
            i += 2 + (FC_ARGS[op] if op < len(FC_ARGS) else 0)
            continue
        if c == 0xFD:
            i += 2
            continue
        if 0 < c < 0x20:
            n += 1
        i += 1
    return n


class TextWriter:
    def __init__(self, rom, data_base, data_end):
        self.r = rom
        self.base = data_base
        self.pos = data_base
        self.end = data_end
        self.done = {}            # 元の場所 → 新しい場所
        self.first = {}           # 元の場所 → (英語の最初のバイト, 日本語の最初のバイト)
        self.tails = []           # 同じ所に書いて余った所 [始め, 終わり)（終わりの FF のあと〜英語の FF まで）
        self.free = FreeList()    # 使わなくなった英語の所（build.py が reclaim.collect のあとに入れる）
        self.freed = []           # あきに入れた区間（英語版の中身のまま読む所はない、と確かめた所）
        self.spill = None         # データのあきが足りないときに使う ほかの領域（build.py が入れる）
        self._index()

    def _index(self):
        from romscan import find_refs
        self.refs = find_refs(self.r.d)
        # マップのスクリプトからたどれる文章（前のバイトが FF などでなくても文章の始まり）も加える
        from reach import reachable
        d = bytes(self.r.d)
        reach = set(reachable(d))
        # スクリプトの命令のあと（02/03 の次）から始まる本当の文章も加える
        #  （ROM の中を 1 つずつ find すると v1.0.4 では 10 分以上かかるので、まとめて調べる。結果は同じ）
        cand = set()
        for t in list(reach):
            e = d.find(b'\xff', t)
            for k in range(t + 1, min(e, t + 48)):
                if d[k - 1] in (2, 3) and d[k] not in (0xff, 0xfe):
                    cand.add(k)
        reach |= set(_ptr_positions(d, cand))
        # スクリプトの loadword 0（0F 00 ＋ポインタ）で読む文（木・がけ・ジムの再戦など、マップから直接たどれない所）
        import re as _re
        for m in _re.finditer(rb'\x0f\x00(...)\x08', d[SCRIPT_LO:SCRIPT_HI], _re.S):
            t = int.from_bytes(m.group(1), 'little')
            if SCRIPT_LO <= t < 0x1000000 and d[t - 1] in (0xff, 2, 3):
                reach.add(t)
        # たどれる文章は、ROM のどこにあるポインタも（そろっていないものも）書きかえる
        pos = _ptr_positions(d, reach)
        for t in sorted(pos):
            have = set(self.refs.get(t, []))
            for i in pos[t]:
                if i not in have:
                    self.refs[t].append(i)
        # 文章らしくない始まり（1 文字だけ・ポインタの表）は、そこを指すポインタ（そらをとぶ の表など）まで
        # 付けかえてこわすので外す
        for t in list(self.refs):
            e = d.find(b'\xff', t, t + 4000)
            head = d[t:t + 8]
            body = d[t:e] if e > t else d[t:t + 16]
            if 0 <= t < len(d) - 8 and (0 <= e - t < 2 or (d[t + 3] in (8, 9) and d[t + 7] in (8, 9))
                                         or d[t + 3] in (8, 9) and head[:3].count(0) == 0 and d[t + 2] >= 0x40 and d[t + 2] < 0xA0
                                         or _low_bytes(head) >= 2
                                         or (len(body) > 4 and body.count(0) * 2 >= len(body))):
                del self.refs[t]
        # マップのヘッダー（レイアウト・イベント・マップのスクリプト表・つながり）のポインタは文章ではない。
        # 空のスクリプト表（00 が 1 バイト）が「 I caught…」のような空白で始まる文と重なり、付けかえると固まる
        bad = map_header_slots(d)
        import script_guard
        sb, sp = script_guard.bad_slots(bytes(d)), script_guard.ptr_slots(bytes(d))
        bad = bad | {p for t in self.refs for p in self.refs[t] if not script_guard.slot_ok(p, sb, sp)}
        self.protect = {struct.unpack_from('<I', d, h)[0] - ROM_BASE for h in bad if h % 4 == 0}
        for t in list(self.refs):
            self.refs[t] = [p for p in self.refs[t] if p not in bad]
            if not self.refs[t]:
                del self.refs[t]
        self.starts = sorted(self.refs)

    def strings(self, minlen=1):
        """ポインタで指されている文章（FF で終わる）を (場所, 英語) で返す"""
        d = self.r.d
        for t in self.starts:
            e = d.find(b'\xff', t, t + 4000)
            if e < 0 or e - t < minlen:
                continue
            yield t, dec(d[t:e])

    def _gone(self, a, b):
        """[a, b) が、あきにした所にかかるか（英語の文がもうそこにないことがある）"""
        return bool(self.freed) and self.free.inside(a, b)

    def _end(self, t):
        if self._gone(t, t + 1):
            # あきにした所はもう英語が残っていないことがあるので、英語版で長さを見る
            return self.r.src.find(b'\xff', t, t + 4000)
        return self.r.d.find(b'\xff', t, t + 4000)

    def _inner_ref(self, t, e):
        import bisect
        i = bisect.bisect_right(self.starts, t)
        return i < len(self.starts) and self.starts[i] <= e

    def alloc(self, b):
        """b に FF をつけて置く。あき（free）に入ればそこ、なければデータの領域、それもなければ spill"""
        return self.place(b + b'\xff', 1)

    def place(self, b, align):
        o = self.free.take(len(b), align) if self.free.iv else None
        if o is None:
            p = (self.pos + align - 1) & ~(align - 1)
            if p + len(b) <= self.end:
                o = p
                self.pos = p + len(b)
            elif self.spill is not None:
                o = self.spill(len(b), align)
            if o is None:
                raise SystemExit('データのあき領域が足りない（%X + %X > %X、あき %d バイト・いちばん大きい %d バイト）'
                                 % (self.pos, len(b), self.end, self.free.left(), self.free.largest()))
        self.r.put(o, b)
        return o

    def replace(self, t, jp_bytes):
        """t（ROM オフセット）から始まる文章を jp_bytes（FF なし）にする"""
        e = self._end(t)
        if jp_bytes and self.r.d[t] != jp_bytes[0]:
            self.first[t] = (self.r.d[t], jp_bytes[0])
        gone = self._gone(t, e + 1)
        if len(jp_bytes) <= e - t and not self._inner_ref(t, e) and t not in self.protect and not gone:
            self.r.d[t:t + len(jp_bytes)] = jp_bytes
            self.r.d[t + len(jp_bytes)] = 0xFF
            for i in range(t + len(jp_bytes) + 1, e + 1):
                self.r.d[i] = 0xFF
            if e > t + len(jp_bytes):
                self.tails.append((t + len(jp_bytes) + 1, e + 1))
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
