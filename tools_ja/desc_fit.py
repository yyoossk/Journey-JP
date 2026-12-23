"""せまい窓に 入らない 説明を 小さい字で 出す。

  GetFontIdToFit（0x827592C）は 字が 窓に 入らないとき sNarrowerFontIds（0x08FB25B4 ＋ 0x60、字体の番号ごと 1 バイト）を
  たどって より せまい 字体を えらぶ。英語では FONT_SHORT_NARROW（12）→ FONT_SHORT_NARROWER（13）→ なし（−1）。
  日本語の字は 12・13 では どちらも 幅 10 なので、せまく ならずに 窓の右で 切れていた
  （能力の画面の とくせいの説明は 幅 144 に 12 で 14 字まで。98 件が 切れて「…」に なっていた）。
  13 の つぎを FONT_SMALL_NARROWER（11、日本語の字は 幅 8 の 小さい字）にして、12・13 で 入らない文は 小さい字で 出す
  （144 ドットに 18 字）。GetFontIdToFit を 使う 画面（能力の画面・バッグ・ずかん など）ぜんぶに きく。

  小さい字でも 入らない（18 字を こえる）とくせいの説明は 短い文を 新しく 置いて ポインタを かえる
  （tr の文に なく、辞書（work/names_dict.json）から 入っている もの。tr にある ものは tr を なおす）。
"""
import struct

NARROWER = 0xFB25B4 + 0x60
ABILITY_DESC = 0xF70EC8 - 0x1C + 0x14          # gAbilitiesInfo の 説明（0x1C おき）
SHORT = {
    224: ('Raises best stat after KOs.', 'たおすと たかい のうりょく アップ'),
    282: ('Electr. field ups best stat.', 'エレキで たかい のうりょく アップ'),
}


def patch(r, tw, enc, dec):
    assert bytes(r.src[NARROWER:NARROWER + 14]) == bytes([8, 7, 12, 12, 12, 12, 0xFF, 10, 11, 0xFF, 0xFF, 0xFF, 13, 0xFF])
    r.put(NARROWER + 13, b'\x0b', b'\xff')
    for i, (en, jp) in SHORT.items():
        slot = ABILITY_DESC + 0x1C * i
        p = struct.unpack_from('<I', r.src, slot)[0] - 0x08000000
        assert dec(r.src[p:r.src.index(b'\xff', p)]).lower() == en.lower(), (i, en)
        r.put(slot, struct.pack('<I', 0x08000000 + tw.alloc(enc(jp))))
