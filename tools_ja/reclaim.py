# 日本語化で使わなくなった英語の文の所（あき）を集める
#
#   build.py の main() が、もとからの日本語化の部分（文・絵・直し）が全部終わったあと（v1.0.5 の機能を足す前）に
#   collect(r, tw) を呼び、返した区間を あき（tw.free / r.free）に入れる。そのあとの tw.alloc・alloc_raw・r.add_code は
#   この あきも使う。
#
#   あきにするのは次の 2 つだけ：
#   1. 日本語を別の所に書いて、ポインタを全部 付けかえた英語の文（tw.done）の [始め, 終わりの FF]。
#      いまの ROM で中身が英語版のまま（だれも書いていない）こと
#   2. 日本語を同じ所に書いて、短くなって余った所（終わりの FF のあと〜英語の終わりの FF。tw.tails）。
#      いまの ROM で全部 FF のまま（summary_labels などが使っていない）こと
#   どちらも、次のどれかに当たる区間は（その文ごと）使わない：
#   - いまの ROM のどこか（そろっていない所も）に、区間の中を指す 4 バイト（0x08〜0x09 の ROM アドレス）がある
#   - 英語版のプログラムの定数（ldr rX,=A）で、A から先を「A＋ずらし」で読んでいる（section anchor・表の頭）
#     所の範囲（そのような読み方を見つけたら A〜A＋ずらし（ずらしが命令の中にないものは A〜A＋4KB））
#   - 音の波形（ptr_audit_fix.find_waves）の中
#   - 前後 16 バイト以内に英語版のスクリプトの命令のバイト（script_guard.bad_slots）がある所（念のため）
#   - プログラムを置く所・データを置く所・v1.0.4 が使っている所（KEEP_OUT）
#   - 8 バイトより小さい区間（使いみちがない）
import struct, bisect
import numpy as np

R = 0x08000000


def _u32_all(d):
    a = np.frombuffer(bytes(d), dtype=np.uint8)
    n = len(a) - 3
    return (a[:n].astype(np.uint32) | (a[1:n + 1].astype(np.uint32) << 8)
            | (a[2:n + 2].astype(np.uint32) << 16) | (a[3:n + 3].astype(np.uint32) << 24))


def _real_pos(pos, uranges):
    """ポインタとして読まれうる場所：4 バイトそろえ（C の表・定数）か、そろっていない引数のある所
    （マップのスクリプト・日本語化で書いた所。uranges）。それ以外のそろっていない 4 バイト（絵・音の中の
    たまたまの形）は読まれない"""
    ok = pos % 4 == 0
    for a, b in uranges:
        ok |= (pos >= a) & (pos < b)
    return ok


def pointed(d, uranges):
    """いまの ROM の中で、ROM のアドレス（0x08000000〜0x09FFFFFF）の形の 4 バイトが指す所（並べたもの）"""
    v = _u32_all(d)
    pos = np.nonzero((v >> 25) == 4)[0]
    pos = pos[_real_pos(pos, uranges)]
    return np.unique((v[pos] - R).astype(np.int64))


def _thumb_anchor_uses(src, prog_end):
    """英語版のプログラムで、定数 A を読んだ（ldr rd,[pc,#]）レジスタを、そのあと 24 命令の中で
    ずらして使っている所。{A: 読む範囲の大きさ}"""
    h = np.frombuffer(src[:prog_end & ~1], dtype='<u2')
    out = {}
    idx = np.nonzero((h & 0xF800) == 0x4800)[0]
    L = len(src)
    for i in idx.tolist():
        ins = int(h[i])
        rd = (ins >> 8) & 7
        lit = ((i * 2 + 4) & ~3) + (ins & 0xFF) * 4
        if lit + 4 > L:
            continue
        A = struct.unpack_from('<I', src, lit)[0]
        if not (R <= A < R + L) or A & 1 and A - R < prog_end:
            continue
        A -= R
        ext = 0
        live = {rd}
        for k in range(i + 1, min(i + 25, len(h))):
            x = int(h[k])
            top5 = x >> 11
            # 読み書き [rn, #imm]
            if top5 in (0b01100, 0b01101, 0b01110, 0b01111, 0b10000, 0b10001):
                rn = (x >> 3) & 7
                imm = (x >> 6) & 0x1F
                sc = 4 if top5 in (0b01100, 0b01101) else (1 if top5 in (0b01110, 0b01111) else 2)
                if rn in live:
                    ext = max(ext, imm * sc + 4)
                rt = x & 7
                if rt in live and top5 in (0b01101, 0b01111, 0b10001):     # 読みこみで上書き
                    live.discard(rt)
                continue
            # 読み書き [rn, rm]（ずらしが分からない）
            if (x >> 12) == 0b0101:
                rn = (x >> 3) & 7
                rm = (x >> 6) & 7
                if rn in live or rm in live:
                    ext = max(ext, 0x1000)
                continue
            # adds rd, rn, #imm3 / subs
            if (x >> 9) in (0b0001110, 0b0001111):
                rn = (x >> 3) & 7
                if rn in live:
                    ext = max(ext, ((x >> 6) & 7) + 4)
                    live.add(x & 7)
                continue
            # adds rd, rn, rm / subs rd, rn, rm
            if (x >> 9) in (0b0001100, 0b0001101):
                rn, rm = (x >> 3) & 7, (x >> 6) & 7
                if rn in live or rm in live:
                    ext = max(ext, 0x1000)
                    live.add(x & 7)
                continue
            # adds rd, #imm8
            if (x >> 11) == 0b00110:
                if (x >> 8) & 7 in live:
                    ext = max(ext, (x & 0xFF) + 4)
                continue
            # add rd, rm（上位レジスタ）・mov
            if (x >> 8) in (0x44, 0x46):
                rdm = (x & 7) | ((x >> 4) & 8)
                rm = (x >> 3) & 15
                if (x >> 8) == 0x44 and (rm in live or rdm in live):
                    ext = max(ext, 0x1000)
                    if rdm < 8:
                        live.add(rdm)
                elif (x >> 8) == 0x46 and rm in live and rdm < 8:
                    live.add(rdm)
                continue
            # 流れが変わる所（b・bx・pop pc・bl）で終わり
            if (x >> 11) == 0b11100 or (x >> 7) == 0x8E or (x & 0xFF00) == 0xBD00 or (x >> 11) == 0b11110:
                break
            # レジスタを書きかえる命令（movs rd,#imm・ldr rd,[pc]・lsl など）で、追っているレジスタが消える
            if (x >> 11) in (0b00100, 0b01001):
                live.discard((x >> 8) & 7)
            elif (x >> 13) == 0 and (x >> 11) != 0b00011:
                live.discard(x & 7)
            if not live:
                break
        if ext:
            out[A] = max(out.get(A, 0), ext)
    return out


def _merge(iv):
    iv.sort()
    out = []
    for a, b in iv:
        if out and a <= out[-1][1]:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def collect(r, tw, prog_end, avoid, uranges):
    """あきにしてよい区間 [(始め, 終わり), …] と、数のまとめ を返す。avoid は さけたい区間 [(始め, 終わり), …]。
    uranges はそろっていないポインタがありうる所（_real_pos）"""
    src, d = r.src, r.d
    cand = []          # (始め, 終わり, 種類)
    for t in sorted(tw.done):
        e = src.find(b'\xff', t, t + 4000)
        if e < 0:
            continue
        if bytes(d[t:e + 1]) == src[t:e + 1]:
            cand.append((t, e + 1, 'moved'))
    for a, b in tw.tails:
        if b > a and set(d[a:b]) == {0xFF}:
            cand.append((a, b, 'tail'))
    stat = {'候補': len(cand), '候補のバイト': sum(b - a for a, b, _ in cand)}
    # 指されている所
    pts = pointed(d, uranges)
    # 英語版のプログラムが ずらして読む所
    anc = _thumb_anchor_uses(src, prog_end)
    anc_iv = sorted((A, A + n) for A, n in anc.items())
    anc_s = [a for a, _ in anc_iv]
    anc_maxlen = max([n for n in anc.values()] + [0])
    # 音の波形
    import ptr_audit_fix
    waves = sorted((p, p + 16 + n) for p, n in ptr_audit_fix.find_waves(src).items())
    bad = [tuple(x) for x in _merge([list(x) for x in list(avoid) + waves])]
    bad_s = [a for a, _ in bad]
    # スクリプトの命令のバイト（英語版）の前後 16 バイト
    import script_guard
    sb = np.array(sorted(script_guard.bad_slots(src)), dtype=np.int64)
    keep = []
    why = {'指されている': 0, 'ずらして読む': 0, 'さける所': 0, '小さい': 0}
    for a, b, kind in cand:
        i = np.searchsorted(pts, a)
        if i < len(pts) and pts[i] < b:
            why['指されている'] += 1
            continue
        j = bisect.bisect_right(anc_s, b)
        hit = False
        k = j - 1
        while k >= 0 and anc_iv[k][0] >= a - anc_maxlen:
            if anc_iv[k][1] > a and anc_iv[k][0] < b:
                hit = True
                break
            k -= 1
        if hit:
            why['ずらして読む'] += 1
            continue
        j = bisect.bisect_right(bad_s, b)
        if j and bad[j - 1][1] > a:
            why['さける所'] += 1
            continue
        i = np.searchsorted(sb, a - 16)
        if i < len(sb) and sb[i] < b + 16:
            why['スクリプトのそば'] = why.get('スクリプトのそば', 0) + 1
            continue
        keep.append((a, b))
    out = []
    for a, b in _merge(keep):
        if b - a >= 8:
            out.append((a, b))
        else:
            why['小さい'] += 1
    stat.update(why)
    stat['あきの区間'] = len(out)
    stat['あきのバイト'] = sum(b - a for a, b in out)
    return out, stat



def final_check(r, free, skip, uranges):
    """ROM を書き出す前の確かめ：あきにして まだ使っていない所（free.iv）を指す 4 バイトが、新しく書いた所
    （skip：データ・プログラムの領域、あきから切り出した所）の外に ないこと。
    reclaim のあとで、英語版の文のアドレス（もう あきになった所）を指すように書いたものを見つける。
    見つかったら [(ポインタの場所, 指す所), …] を返す"""
    if not free.iv:
        return []
    v = _u32_all(r.d)
    pos = np.nonzero((v >> 25) == 4)[0]
    pos = pos[_real_pos(pos, uranges)]
    for a, b in list(skip) + list(free.used):
        pos = pos[(pos < a - 3) | (pos >= b)]
    tg = (v[pos] - R).astype(np.int64)
    iv = np.array(free.iv, dtype=np.int64)
    k = np.searchsorted(iv[:, 0], tg, side='right') - 1
    hit = (k >= 0) & (tg < iv[np.maximum(k, 0), 1])
    return list(zip(pos[hit].tolist(), tg[hit].tolist()))
