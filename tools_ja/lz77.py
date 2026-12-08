"""GBA の LZ77（BIOS の LZ77UnComp と同じ形、見出し 0x10）に圧縮する"""


def compress(src):
    src = bytes(src)
    n = len(src)
    out = bytearray([0x10, n & 0xFF, (n >> 8) & 0xFF, (n >> 16) & 0xFF])
    i = 0
    # 3 バイトの組み合わせの出てきた場所（速く探すため）
    table = {}
    while i < n:
        flag_pos = len(out)
        out.append(0)
        flag = 0
        for bit in range(8):
            if i >= n:
                break
            best_len, best_dist = 0, 0
            if i + 3 <= n:
                key = src[i:i + 3]
                for j in reversed(table.get(key, [])[-64:]):
                    dist = i - j
                    if dist > 0x1000:
                        break
                    if dist < 2:      # VRAM へ直接展開しても大丈夫なように 1 は使わない
                        continue
                    l = 3
                    while l < 18 and i + l < n and src[j + l] == src[i + l]:
                        l += 1
                    if l > best_len:
                        best_len, best_dist = l, dist
                        if l == 18:
                            break
            if best_len >= 3:
                flag |= 0x80 >> bit
                x = ((best_len - 3) << 12) | (best_dist - 1)
                out += bytes([x >> 8, x & 0xFF])
                for k in range(best_len):
                    if i + k + 3 <= n:
                        table.setdefault(src[i + k:i + k + 3], []).append(i + k)
                i += best_len
            else:
                out.append(src[i])
                if i + 3 <= n:
                    table.setdefault(src[i:i + 3], []).append(i)
                i += 1
        out[flag_pos] = flag
    while len(out) % 4:
        out.append(0)
    return bytes(out)
