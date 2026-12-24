# ROM がそろっているか、CRC32 が正しいかを確かめる
import os, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROMS = os.path.join(HERE, '..', 'roms')
WANT = {
    'journey_v104.gba': ('10DC853A', 'Pokémon Journey v1.0.4（組み立てのもと）'),
    'journey_v105.gba': ('D7AA5389', 'Pokémon Journey v1.0.5（機能をくらべる英語版）'),
    'fr_jp_rev0.gba': ('3B2056E9', 'ファイアレッド 初期版'),
    'fr_jp_rev1.gba': ('BB640DF7', 'ファイアレッド 後期版'),
    'fr_us.gba':      ('DD88761C', 'FireRed (USA)'),
}
ok = True
for name, (crc, label) in WANT.items():
    p = os.path.join(ROMS, name)
    if not os.path.exists(p):
        print('ない   ', name, label); ok = False; continue
    got = '%08X' % zlib.crc32(open(p, 'rb').read())
    print('OK     ' if got == crc else 'ちがう ', name, label, got)
    ok &= got == crc
sys.exit(0 if ok else 1)
