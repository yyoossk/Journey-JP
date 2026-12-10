# ROM の中の、文章を指すポインタを探す
# スクリプトの中のポインタは 4 バイトそろえになっていないので、全部のバイト位置を調べる
import numpy as np
import collections

ROM_BASE = 0x08000000
CODE_END = 0x2DD508      # Journey v1.0.4 のプログラムと定数の終わり（＝スクリプトの範囲の始め。v1.0.1 は 0x340000）
                         # プログラムそのものは 0x2A8B00 まで、そのあとは C の定数の表（.rodata）


def starts_text(d, t):
    """t が文章の始まりらしいか（前が FF、または 4 バイトそろえのすき間の 00）"""
    if t <= 0:
        return False
    if d[t - 1] == 0xFF:
        return True
    if d[t - 1] == 0xFE and 0 < d[t - 2] < 0xA0 and (0xA1 <= d[t] <= 0xEE or d[t] in (0xFC, 0xFD)):
        # 動きのデータ（命令＋終わりの FE）のすぐあとに置かれた文章。
        # 文の途中（\n のあと）はその前が文字なので外れる
        return True
    if d[t - 1] == 0x00 and t % 4 == 0:
        i = t - 1
        while i > t - 4 and d[i] == 0x00:
            i -= 1
        return d[i] in (0xFF, 0x00)
    return False


def find_refs(d, only_text_starts=True):
    """{文章の場所: [ポインタの場所, …]}"""
    a = np.frombuffer(bytes(d), dtype=np.uint8)
    n = len(a) - 3
    v = (a[:n].astype(np.uint32) | (a[1:n + 1].astype(np.uint32) << 8)
         | (a[2:n + 2].astype(np.uint32) << 16) | (a[3:n + 3].astype(np.uint32) << 24))
    m = (v > ROM_BASE) & (v < ROM_BASE + len(a))
    pos = np.nonzero(m)[0]
    tg = (v[pos] - ROM_BASE).astype(np.int64)
    # プログラムの定数（4 バイトそろえ、CODE_END より前）から指されている 4 バイトそろえの場所は、
    # C の文字列の始まり（前のバイトが FF でなくてもよい）
    code = set(tg[(pos % 4 == 0) & (pos < CODE_END) & (tg % 4 == 0)].tolist())
    if only_text_starts:
        prev = a[tg - 1]
        keep = (prev == 0xFF) | (prev == 0xFE) | ((prev == 0x00) & (tg % 4 == 0)) | np.isin(tg, list(code))
        pos, tg = pos[keep], tg[keep]
    refs = collections.defaultdict(list)
    for p, t in zip(pos.tolist(), tg.tolist()):
        if not only_text_starts or t in code or starts_text(d, t):
            refs[t].append(p)
    return refs
