# Thumb のアセンブリを、置く場所（ROM オフセット）に合わせて機械語にする
# clang（armv4t）と ld.lld を使う
import os, subprocess, tempfile


def assemble(src, rom_offset):
    """src を ROM オフセット rom_offset に置くものとしてアセンブルし、bytes を返す"""
    with tempfile.TemporaryDirectory() as t:
        s, o, e, b = (os.path.join(t, n) for n in ('a.s', 'a.o', 'a.elf', 'a.bin'))
        open(s, 'w').write('.syntax unified\n.thumb\n.text\n' + src + '\n')
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-c', s, '-o', o], check=True)
        subprocess.run(['ld.lld', '-Ttext=0x%X' % (0x08000000 + rom_offset), '-e', '0', o, '-o', e], check=True,
                       stderr=subprocess.DEVNULL)
        subprocess.run(['llvm-objcopy', '-O', 'binary', '-j', '.text', e, b], check=True)
        return open(b, 'rb').read()
