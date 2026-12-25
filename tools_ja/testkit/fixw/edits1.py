import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys
R = f'{JJP_ROOT}/tr/'
E = [
 ('manual_reach.txt', 1110, 'わたしの いわポケモンと', r'ニビに もどって きたか\pふははは！ おれの いわポケモンと\nもう いちど ちからを ためすか？'),
 ('manual_reach.txt', 856, 'ぼくの ポリシーは', r'あら みない かおね！\pポケモンに たいする ポリシーを\nもつ トレーナーだけが プロに なれるの\pあなたは ポケモンを つかまえて\nそだてるとき なにを かんがえてる？\pわたしの ポリシーはね…\nみずタイプで ぜんりょく こうげき よ！'),
 ('manual_reach.txt', 1120, 'おい ぼうず！', r'ヘイ キッド！\nまた くるとは ガッツ あるネ！\pもう いちど シビレる じゅんび\nオッケー？'),
 ('ja/jo_003.txt', 80, 'こいつは しびれたぜ', r'オー ノー！ シビレたネ！\pユーの つよさ トゥルース！\nつまり ほんもの ネー！\pオッケー！ オレンジバッジ やるヨ！\p{FD 01}は マチスから\nオレンジバッジを もらった！{FC 17}{FC 0B 71 01}{FC 0A}{FC 18}'),
 ('ja/fr_012.txt', 293, 'ひとつ アドバイス', r'ヘイ！\nそれから ユーに アドバイス！\pエレクトリック パワー\nビリビリ つよいネー！\pでも じめん タイプには\nパワー すいとられて しまって\lぜんぜん きかないヨー！'),
 ('manual_reach.txt', 1118, 'おい ぼうず！ まちな', r'ヘイ キッド！ ストップ！\pバッジ 5こ？ それは まさに\nハイボルテージ ネ！\pこれ うけとるヨ ソルジャー！'),
 ('ja/jo_003.txt', 68, 'おれの いなずまを', r'その バッジは ミーの イナズマに\nたえた しょうこ ネ キッド！\pリマッチ いつでも オッケー！\nほんとの シビレ みせるヨ！'),
 ('ja/jo_003.txt', 71, 'ユーは スペシャルだ', r'ユーは スペシャル！\nこれも もっていくネ！'),
 ('ja/jo_003.txt', 77, 'おしえてやりな', r'{FD 03}の なかみは\n{FD 02}\pでんき ポケモンに\nおしえて あげるネ！'),
 ('ja/fr_012.txt', 296, 'カバンを かたづけて', r'ヘイ キッド！\nバッグを かたづけて くるネ！'),
 ('ja/jo_003.txt', 92, 'ユーは ほんものだ ボーイ', r'ワオ！\nユーは ほんもの ネー！'),
 ('ja/jo_003.txt', 95, 'へいしを するどく', r'いい シビレは ソルジャーを\nシャープに するネ！\pハイボルテージな バトル したく\nなったら いつでも くるヨ キッド！'),
 ('ja/jo_004.txt', 119, 'わしに いどんで', r'ピンクバッジは ゆるがぬ\nこころの あかし\pせいちょう したら\nまた せっしゃに いどんで まいれ！'),
 ('manual_reach.txt', 1132, 'わたしからの', r'あら {FD 01}…\nもう バッジ 5こ なのね\pポケモンとの きずなが\nとても きれいに さいたわ\pどうぞ わたくしからの\nおくりものを うけとって くださいな'),
 ('ja/fr_013.txt', 269, 'きれいじゃない', r'あら まあ…\nずかんを つくって ますのね\lほんとに えらいわ\pわたし でしたら\nきれいな ポケモンしか\lほしく なりません もの'),
]
for f, ln, old, new in E:
    p = R + f; L = open(p, encoding='utf-8').read().split('\n')
    assert old in L[ln - 1], (f, ln, L[ln - 1])
    L[ln - 1] = new
    open(p, 'w', encoding='utf-8').write('\n'.join(L))
print('ok', len(E))
