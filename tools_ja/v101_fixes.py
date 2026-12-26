"""v1.0.1 の 直し（v1.0.0 を 出したあとに とどいた バグ報告）。build.py の いちばん 最後に 呼ぶ。

  1. せってい「ボタンモード」の「L=A」が「LゅA」に なっていた
     0x35 は 英語の字では「=」、日本語の字では「ゅ」（日本語の字に「=」は ない）→「LでA」。
  2. フィールドで L・R から てもち・バッグを 開いて とじると、人と つれあるきの ポケモンが 止まったまま
     kit_d の L・R が とじるときの もどり方に CB2 0x81C9358（FieldCB_ContinueScript 0x8162B88 ＝ スクリプトの
     つづきに もどる。開くときに 止めた 人を 動かさない）を 使っていた。
     → FieldCB_ReturnToFieldNoScript（0x8162CC4。タスク 0x8161980 が 操作の かぎを 外し、
       ScriptUnfreezeObjectEvents 0x813942C で みんなを 動かす）に もどる CB2 を 足して、2 か所を つけかえる。

ほかの 番地を 動かさないように、足す プログラムは あきの いちばん 後ろ（AT）に 置く。だから
v1.0.0 の ROM（F93D9E25）に この 直しだけを 当てても、始めから 組んでも 同じ ROM に なる：
  python3 tools_ja/v101_fixes.py v1.0.0の.gba 出す.gba
"""
import struct
AT = 0x1FFFF00
OLD_CB2 = 0x081C9359              # CB2_ReturnToFieldContinueScript
FIELD_CALLBACK = 0x03006E98       # gFieldCallback
CB_NOSCRIPT = 0x08162CC5          # FieldCB_ReturnToFieldNoScript
CODE_AREA = (0x1FF0400, 0x2000000)


def cb2_code():
    """push {lr} ; ldr r3,=OLD_CB2 ; bl 1f ; ldr r3,=gFieldCallback ; ldr r2,=CB_NOSCRIPT ; str r2,[r3] ; pop {r0} ; bx r0 ; 1: bx r3"""
    code = bytes.fromhex('00b5044b00f005f8034b044a1a6001bc0047184759931c08986e0003c52c1608')
    assert code.endswith(struct.pack('<III', OLD_CB2, FIELD_CALLBACK, CB_NOSCRIPT))
    return code


def apply(d):
    """d：bytearray の ROM"""
    n = 0
    # 1. LゅA → LでA
    assert bytes(d[0x44A5BB:0x44A5BF]) == bytes.fromhex('C635BBFF'), d[0x44A5BB:0x44A5BF].hex()
    d[0x44A5BC] = 0x44
    n += 1
    # 2. L・R の もどり方
    code = cb2_code()
    assert set(d[AT:AT + len(code)]) <= {0xFF} or set(d[AT:AT + len(code)]) <= {0}, 'AT が あいていない'
    old, new = struct.pack('<I', OLD_CB2), struct.pack('<I', 0x08000000 + AT + 1)
    at, i = [], d.find(old, CODE_AREA[0], CODE_AREA[1])
    while i >= 0:
        at.append(i)
        i = d.find(old, i + 1, CODE_AREA[1])
    assert at and all(a % 4 == 0 for a in at), at
    for a in at:
        d[a:a + 4] = new
    d[AT:AT + len(code)] = code
    return n + len(at)


if __name__ == '__main__':
    import sys, zlib
    d = bytearray(open(sys.argv[1], 'rb').read())
    assert zlib.crc32(d) == 0xF93D9E25, 'v1.0.0 の ROM ではない'
    print('直した所', apply(d))
    open(sys.argv[2], 'wb').write(d)
    print('CRC32 %08X' % zlib.crc32(d))
