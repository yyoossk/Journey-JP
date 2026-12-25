"""work/journey_jp.gba から BPS パッチを2つ作り、確かめる。
  work/journey_jp_rev0.bps：日本版ファイアレッドの初期版（rev0、CRC32 3B2056E9）に当てる
  work/journey_jp_rev1.bps：日本版ファイアレッドの後期版（rev1、CRC32 BB640DF7）に当てる

BPS は元の ROM の CRC32 を持っているので、Flips や RomPatcher.js はほかの ROM に当てるのをことわる。
そのうえ、元の ROM と同じ所は元の ROM から写す形（SourceRead / SourceCopy）で書くので、
チェックを外して別の ROM に当てても正しい ROM にはならない。
パッチは tools_ja/bps_encode.c（C で書いた BPS の作り手。ハッシュの鎖でいちばん長い一致を探す）で作る。

確かめ方（作り手とは別の当て手を使う）：
  - Flips（https://github.com/Alcaro/Flips、ext/flips にソースを取ってビルド。tools_ja/setup.sh が する）
  - RomPatcher.js（https://github.com/marcrobledo/RomPatcher.js、ext/RomPatcher.js。node があるときだけ）
  ext/ は 環境変数 JJP_EXT で かえられる（ext/ が なく ../flips・../RomPatcher.js が あれば そちらを 使う）
  正しい版に当てる → work/journey_jp.gba と同じ CRC32
  もう片方の版・英語版ファイアレッド・英語版 Journey・0 でうめたファイル（16MB と 32MB）→ ことわられる
"""
import os, subprocess, sys, zlib, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
ENC_SRC = os.path.join(ROOT, 'tools_ja', 'bps_encode.c')
ENC = os.path.join(WORK, 'bps_encode')
EXT = os.environ.get('JJP_EXT') or os.path.join(ROOT, 'ext')


def ext_dir(name):
    """ext/<名前>。なくて ../<名前> が あれば そちら（前の 置き方）"""
    p = os.path.join(EXT, name)
    old = os.path.join(ROOT, '..', name)
    return old if not os.path.exists(p) and os.path.isdir(old) else p


FLIPS_DIR = ext_dir('flips')
FLIPS = os.path.join(FLIPS_DIR, 'flips')
RP_DIR = ext_dir('RomPatcher.js')
REVS = {'rev0': 0x3B2056E9, 'rev1': 0xBB640DF7}

RP_JS = r"""
const RomPatcher = require(process.argv[1] + '/rom-patcher-js/RomPatcher.js');
const rom = new BinFile(process.argv[2]), p = RomPatcher.parsePatchFile(new BinFile(process.argv[3]));
try {
  const out = RomPatcher.applyPatch(rom, p, {requireValidation: true});
  console.log('OK ' + out.hashCRC32().toString(16).toUpperCase().padStart(8, '0'));
} catch (e) { console.log('ERR ' + e.message); }
"""


def crc(path):
    return zlib.crc32(open(path, 'rb').read())


def build_tools():
    os.makedirs(WORK, exist_ok=True)
    if not os.path.exists(ENC) or os.path.getmtime(ENC) < os.path.getmtime(ENC_SRC):
        subprocess.run(['gcc', '-O2', '-Wall', '-o', ENC, ENC_SRC], check=True)
    if not os.path.exists(FLIPS):
        if not os.path.isdir(FLIPS_DIR):
            subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/Alcaro/Flips', FLIPS_DIR], check=True)
        subprocess.run(['make', 'TARGET=cli'], cwd=FLIPS_DIR, check=True, stdout=subprocess.DEVNULL)
    if shutil.which('node') and not os.path.isdir(RP_DIR):
        subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/marcrobledo/RomPatcher.js', RP_DIR],
                       check=True)


def flips_apply(patch, src, out):
    """Flips で当てる。(終了コード, できた ROM の CRC32 または None, メッセージ)"""
    if os.path.exists(out):
        os.remove(out)
    r = subprocess.run([FLIPS, '--apply', patch, src, out], capture_output=True, text=True)
    got = crc(out) if os.path.exists(out) else None
    if os.path.exists(out):
        os.remove(out)
    return r.returncode, got, (r.stdout + r.stderr).strip()


def rp_apply(patch, src):
    r = subprocess.run(['node', '-e', RP_JS, os.path.abspath(RP_DIR), src, patch], capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()


def main():
    sys.stdout.reconfigure(line_buffering=True)
    build_tools()
    rom = os.path.join(WORK, 'journey_jp.gba')
    want = crc(rom)
    print('できる ROM：%s  CRC32 %08X' % (rom, want))
    zero16 = os.path.join(WORK, '_zero16.gba')
    zero32 = os.path.join(WORK, '_zero32.gba')
    open(zero16, 'wb').write(bytes(16 << 20))
    open(zero32, 'wb').write(bytes(32 << 20))
    tmp = os.path.join(WORK, '_patched.gba')
    use_rp = shutil.which('node') and os.path.isdir(RP_DIR)
    ok = True
    for rev, rev_crc in REVS.items():
        src = os.path.join(ROOT, 'roms', 'fr_jp_%s.gba' % rev)
        if crc(src) != rev_crc:
            print('%s の CRC32 が %08X ではない' % (src, rev_crc))
            sys.exit(1)
        patch = os.path.join(WORK, 'journey_jp_%s.bps' % rev)
        subprocess.run([ENC, src, rom, patch], check=True)
        print('パッチ：%s（%d バイト）' % (patch, os.path.getsize(patch)))

        rc, got, _ = flips_apply(patch, src, tmp)
        good = rc == 0 and got == want
        print('  Flips：%s に当てる → %s %s' % (rev, '%08X' % got if got is not None else 'なし', 'OK' if good else 'ちがう！'))
        ok &= good
        if use_rp:
            m = rp_apply(patch, src)
            good = m == 'OK %08X' % want
            print('  RomPatcher.js：%s に当てる → %s %s' % (rev, m, 'OK' if good else 'ちがう！'))
            ok &= good

        other = 'rev1' if rev == 'rev0' else 'rev0'
        wrong = [('日本版 %s' % other, os.path.join(ROOT, 'roms', 'fr_jp_%s.gba' % other)),
                 ('英語版ファイアレッド', os.path.join(ROOT, 'roms', 'fr_us.gba')),
                 ('英語版 Journey v1.0.4', os.path.join(ROOT, 'roms', 'journey_v104.gba')),
                 ('0 でうめた 16MB', zero16), ('0 でうめた 32MB', zero32)]
        for name, path in wrong:
            if not os.path.exists(path):
                print('  %s がないので確かめていない' % name)
                continue
            rc, got, msg = flips_apply(patch, path, tmp)
            good = rc != 0 and got is None
            print('  Flips：%s → %s（%s）' % (name, 'ことわられた' if good else '当たってしまった！', msg))
            ok &= good
            if use_rp:
                m = rp_apply(patch, path)
                good = m.startswith('ERR')
                print('  RomPatcher.js：%s → %s（%s）' % (name, 'ことわられた' if good else '当たってしまった！', m))
                ok &= good

        # チェックを外して、もう片方の版に当てても正しい ROM にならない（元の ROM のデータを使っている）
        if os.path.exists(tmp):
            os.remove(tmp)
        subprocess.run([FLIPS, '--apply', '--ignore-checksum', patch,
                        os.path.join(ROOT, 'roms', 'fr_jp_%s.gba' % other), tmp], capture_output=True)
        got = crc(tmp) if os.path.exists(tmp) else None
        good = got is not None and got != want
        print('  Flips（チェックを外す）：日本版 %s → %s %s' % (
            other, '%08X' % got if got is not None else 'なし',
            '正しい ROM にならない（元の ROM のデータを使っている）OK' if good else 'ちがう！'))
        ok &= good
        if os.path.exists(tmp):
            os.remove(tmp)
    os.remove(zero16)
    os.remove(zero32)
    print('すべて OK' if ok else 'まちがいあり')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
