# ポインタの 付けかえの 点検：英語 v1.0.4 と 日本語版で ちがう、そろった 4 バイトの うち 両方とも ROM の アドレスの 形の もの
# （日本語の 文を 別の 所に 書いて 付けかえた 所）について、英語 v1.0.5 に 前後 28 バイトが 同じ ならびで 残っていないか 見る。
# v1.0.5 は 作り直しで 文の 場所が かわったので、本当の ポインタなら v1.0.5 では ちがう 値に なる。
# 同じ ならびが 残っている ものは ポインタで ない データ（絵・音 など）を 書きかえた うたがい。
#   python3 ptr_v105.py [ROM]（初期値 work/journey_jp.gba）  → うたがいの 一覧と 数（v1.0.2 では 0x8B6BEB4 の 1 つ）
import sys, struct, time
import numpy as np
from lib import JJP_ROOT, JJP_ROM


def main():
    E = open(JJP_ROOT + '/roms/journey_v104.gba', 'rb').read()
    J = open(sys.argv[1] if len(sys.argv) > 1 else JJP_ROM, 'rb').read()
    F = open(JJP_ROOT + '/roms/journey_v105.gba', 'rb').read()
    ev = np.frombuffer(E, '<u4'); jv = np.frombuffer(J, '<u4')
    pos = (np.nonzero(((ev >> 25) == 4) & ((jv >> 25) == 4) & (ev != jv))[0] * 4).tolist()
    t0 = time.time(); bad = []
    for p in pos:
        if F.find(E[p - 12:p + 16]) >= 0:
            bad.append(p)
    for p in bad:
        print('うたがい %07X  英語 %08X → %08X' % (p, struct.unpack_from('<I', E, p)[0], struct.unpack_from('<I', J, p)[0]))
    print('付けかえ %d か所、うたがい %d（%.0f びょう）' % (len(pos), len(bad), time.time() - t0))
    print('OK' if not bad else 'NG')


if __name__ == '__main__':
    main()
