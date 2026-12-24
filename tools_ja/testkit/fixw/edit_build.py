import sys
s=sys.stdin.read()
old1="""    for a in (0x19D422, 0x19D478):
        r.put(a, b'\\x00', b'\\x3a')
"""
if '0x2751EE' not in s:
    assert s.count(old1)==1
    s=s.replace(old1, old1+"""    # GetGlyphWidth（0x2751DC）も isJapanese が 0 のとき CHAR_ZWS（＝げ）の幅を 0 にしていた（bne → b）。
    # 自動の折り返し（道具を拾ったときの説明・戦闘の文など）が「げ」を 0 ドットと計り、窓の右で切れていた
    r.put(0x2751EE, b'\\x02\\xe0', b'\\x02\\xd1')
""")
new_block="""        # 英語のように 背景は すけたままで ふちどりの字にする（tools_ja/ability_outline.py）：
        # ふちの色（色の 語 0x567AE8 = 背景 0・字 1・かげ 2 の 2）で 上下左右に 1 ドット ずらして 4 回 描いてから、
        # もとの色で 描く。ふちが 帯の線に かからないよう 1 行目の y を 0 → 1、2 行目を 11 → 13 に（1〜12・13〜24）
        import ability_outline
        ability_outline.patch(r, alloc_raw, tw)
        # 字体 12・13 で 入らない 説明（とくせいの説明など）は 小さい字（11）で 出す（tools_ja/desc_fit.py）
        import desc_fit
        desc_fit.patch(r, tw, enc, dec)
"""
if "        # 色（0x08567AE0 の表の +8 の u32" in s:
    a=s.index("        # 色（0x08567AE0 の表の +8 の u32"); b=s.index("        r.put(0xF8392, b'\\x0d\\x23', b'\\x0b\\x23')")
    b=s.index('\n',b)+1
else:
    a=s.index("        # 英語のように 背景は すけたままで"); b=s.index("        ability_outline.patch(r, alloc_raw, tw)\n")+len("        ability_outline.patch(r, alloc_raw, tw)\n")
s=s[:a]+new_block+s[b:]
sys.stdout.write(s)
