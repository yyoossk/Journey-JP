"""たたかいの ステートを 作る：python3 mkstates.py [jp e4 old]
  act＝イワヤマトンネル 1F（35:81）の トレーナー（やまおとこ）、wcave＝同じ所で 野生 1 ぴき、wcave2＝野生 2 ひき（ダブル）、
  wout＝外（final_d の home）で 野生。どれも「〜は どうする？」の 所で とめる。old は V102_OLD の ROM"""
from common import *
seed_states()
vers = sys.argv[1:] or ['jp', 'e4']


def at_menu(g):
    """「〜は どうする？」の 4 つの ボタンが 出ているか（ボタンの わくの 白）"""
    from PIL import Image
    fn = f'{DIR}/_m_{os.getpid()}.png'; g.shot(fn)
    im = Image.open(fn).convert('RGB'); os.remove(fn)
    return im.getpixel((178, 122)) == (255, 255, 255) and im.getpixel((178, 145)) == (255, 255, 255)


def to_menu(M, g):
    for i in range(40):
        if at_menu(g):
            return True
        g.press('a', 6, 20); g.run(60)
    return False


for t in vers:
    for name, base, how in (('act', 'map_d81', 'trainer'), ('wcave', 'map_d81', 'w1'), ('wcave2', 'map_d81', 'w2'),
                            ('wout', 'home', 'w1')):
        M = f.M(base, (t,), tag='mk' + t + name); g = M.G[t]
        if how == 'trainer':
            M.warp(35, 81, 20, 18); g.hold('up'); g.run(3); g.hold('none'); g.run(30)
            for i in range(30):
                g.press('a', 6, 20); g.run(40)
                if not M.in_ow(t) and i > 3:
                    break
            g.run(400)
        else:
            f.wild(M, 74, 30, 0, 95, 30) if how == 'w2' else f.wild(M, 74, 30)
            g.run(600)
        ok = to_menu(M, g)
        g.shot(f'{SH}/st_{name}_{t}.png')
        M.save(name)
        print(t, name, 'OK' if ok and not M.in_ow(t) else 'しっぱい')
        M.close()
