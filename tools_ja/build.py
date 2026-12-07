# roms/journey.gba から日本語化した ROM（work/journey_jp.gba）を作る
#   python3 -I tools_ja/build.py
# あき領域の使い方（Journey v1.0.1 の使用領域は 0x1F7AAAC まで）
#   0x1F80000〜0x1F8FFFF：追加のプログラム
#   0x1F90000〜          ：日本語の文章などのデータ
import os, sys, struct, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from asm import assemble

ROOT = os.path.join(HERE, '..')
SRC = os.path.join(ROOT, 'roms', 'journey.gba')
OUT = os.path.join(ROOT, 'work', 'journey_jp.gba')

CODE_BASE = 0x1F80000


class Rom:
    def __init__(self, data):
        self.d = bytearray(data)
        self.code = CODE_BASE

    def put(self, off, b, expect=None):
        if expect is not None and bytes(self.d[off:off + len(expect)]) != expect:
            raise SystemExit('ちがう中身 %07X: %s（予定 %s）' % (off, self.d[off:off + len(expect)].hex(), expect.hex()))
        self.d[off:off + len(b)] = b

    def add_code(self, src):
        """あき領域にプログラムを置いて、その ROM オフセットを返す"""
        off = self.code
        b = assemble(src, off)
        self.put(off, b)
        self.code = (off + len(b) + 3) & ~3
        return off

    def hook(self, off, expect, stub_src):
        """off の命令（expect）を、あき領域のプログラムへ飛ぶ形にする。
        off は 4 の倍数で、expect は 8 バイト（ldr r3,[pc,#0]; bx r3; .word 先）。
        stub_src の中の RET は戻り先（off+8、Thumb）になる。"""
        assert off % 4 == 0 and len(expect) == 8
        stub = self.add_code(stub_src.replace('RET', '0x%X' % (0x08000000 + off + 8 + 1)))
        self.put(off, assemble('ldr r3, [pc, #0]\nbx r3\n.word 0x%X' % (0x08000000 + stub + 1), off), expect)


def patch_japanese_font(r):
    """文字を全部日本語フォントで表示する（HeartSoul-JP の text.c の変更と同じ）"""
    # RenderText（0x2B010C）の入口で TextPrinter の japanese（0x23 バイト目の bit5）を立てる
    r.hook(0x2B010C, bytes.fromhex('f0b5 4546 de46 5746'.replace(' ', '')), '''
        push {r4, r5, r6, r7, lr}
        mov r5, r8
        mov lr, r11
        mov r7, r10
        movs r3, #0x23
        ldrb r2, [r0, r3]
        movs r1, #0x20
        orrs r2, r1
        strb r2, [r0, r3]
        ldr r3, =RET
        bx r3
        .ltorg
    ''')
    # GetStringWidth の isJapanese を 1 に（movs r3,#0 → movs r3,#1）
    r.put(0x2B255C, b'\x01\x23', b'\x00\x23')


def main():
    r = Rom(open(SRC, 'rb').read())
    if zlib.crc32(r.d) != 0xE64F66A8:
        raise SystemExit('roms/journey.gba が Journey v1.0.1 ではない')
    patch_japanese_font(r)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'wb').write(r.d)
    print('できた: work/journey_jp.gba  CRC32 %08X  プログラム %X まで' % (zlib.crc32(r.d), r.code))


if __name__ == '__main__':
    main()
