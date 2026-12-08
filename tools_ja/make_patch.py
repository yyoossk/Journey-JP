"""work/journey_jp.gba から .xdelta パッチ（work/journey_jp.xdelta）を作り、
日本版ファイアレッドの初期版（rev0）・後期版（rev1）の両方に当てて同じ ROM になるか確かめる。

Journey の ROM は日本版ファイアレッドとほとんど同じ所がない（rev0 を元にしても 5% ほどしか小さくならない）ので、
元の ROM を使わない形（ソースなし）で作る。こうすると、初期版・後期版のどちらに当てても同じ ROM になる。
xdelta3 は ../xdelta（https://github.com/jmacd/xdelta）のソースからビルドする。"""
import os, subprocess, sys, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XD = os.path.join(ROOT, 'work', 'xdelta3')
SRC = os.path.join(ROOT, '..', 'xdelta', 'xdelta3')


def build_xdelta3():
    if os.path.exists(XD):
        return
    if not os.path.isdir(SRC):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/jmacd/xdelta',
                        os.path.dirname(SRC)], check=True)
    subprocess.run(['gcc', '-O2', '-DXD3_MAIN=1', '-DXD3_DEBUG=0', '-DSECONDARY_DJW=1', '-DSECONDARY_FGK=1',
                    '-DEXTERNAL_COMPRESSION=0', '-DXD3_USE_LARGEFILE64=1', '-DSIZEOF_SIZE_T=8',
                    '-DSIZEOF_UNSIGNED_LONG_LONG=8', '-DSHELL_TESTS=0', '-o', XD,
                    os.path.join(SRC, 'xdelta3.c'), '-lm'], check=True)


def main():
    build_xdelta3()
    rom = os.path.join(ROOT, 'work', 'journey_jp.gba')
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'journey_jp.xdelta')
    want = zlib.crc32(open(rom, 'rb').read())
    subprocess.run([XD, '-e', '-f', '-9', '-S', 'djw', '-B', str(32 << 20), rom, out], check=True)
    print('パッチ: %s（%d バイト）  できる ROM の CRC32 %08X' % (out, os.path.getsize(out), want))
    ok = True
    for rev in ('rev0', 'rev1'):
        src = os.path.join(ROOT, 'roms', 'fr_jp_%s.gba' % rev)
        if not os.path.exists(src):
            print(rev, 'の ROM がないので確かめていない')
            continue
        tmp = os.path.join(ROOT, 'work', '_patched_%s.gba' % rev)
        subprocess.run([XD, '-d', '-f', '-B', str(32 << 20), '-s', src, out, tmp], check=True)
        got = zlib.crc32(open(tmp, 'rb').read())
        os.remove(tmp)
        print('%s に当てた結果 CRC32 %08X %s' % (rev, got, 'OK' if got == want else 'ちがう！'))
        ok &= got == want
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
