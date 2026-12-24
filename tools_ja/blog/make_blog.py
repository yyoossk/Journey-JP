"""ブログ（Blogger に はりつける）用の 画像入り HTML を 作る。
  python3 -I tools_ja/blog/make_blog.py [パッチを あてた ROM]
    → tools_ja/blog/journey_blog.html（画像は すべて base64 で 中に 入れる。1 つの ファイルだけ）

  画面は tools_ja/blog/img/<名前>.png（240×160 の そのままの 画面。capture.py が 作る）。ここで 2 倍（近い 画素の まま）に して 入れる。
  見出しの 画像（header）は title・ow_wild・hp の 3 まいから ここで 組み立てる（HTML の いちばん 上）。
  パッチを あてた ROM の CRC32 は 引数の ROM（なければ work/journey_jp.gba）から 計算する。
  更新するとき：VERSION・HISTORY を 足して、新しい 画面は img/ に 置いて FEATURES などに 書き足す。
"""
import base64, io, os, sys, zlib, html, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
IMG = os.path.join(HERE, 'img')
OUT = os.path.join(HERE, 'journey_blog.html')

VERSION = '1.0.0'          # ダウンロードの ファイルの 版（いまの 公開する 版）
ROM_DATE = '2026-12-25'    # パッチを あてた ROM の CRC32 を 計算した 組み立ての 日
ORIG_ROMS = [              # パッチを あてる ROM（tools_ja/check_roms.py・make_patch.py と 同じ）
    ('ポケットモンスター ファイアレッド 初期版（Rev 0）', '3B2056E9', '16MB', '初期版用のパッチ'),
    ('ポケットモンスター ファイアレッド 後期版（Rev 1）', 'BB640DF7', '16MB', '後期版用のパッチ'),
]
GITHUB = 'https://github.com/yyoossk/Journey-JP/releases'
GDRIVE = 'https://drive.google.com/drive/folders/17Uv6gW3tZ17VvZ44O8_Ux95ZSyWNkUlI'
ROMPATCHER = 'https://www.marcrobledo.com/RomPatcher.js/'
FLIPS = 'https://github.com/Alcaro/Flips/releases'
GIGAFILE = 'https://gigafile.nu/'

# 書いては いけない ことば（ユーザーの 決まり）
NG_WORDS = ['日本語', '日本版', '海外版', '欧州版', '移植']

FONT_BLACK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'
FONT_REG = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'


# ---------------------------------------------------------------- 画像
def scaled(name, k=2):
    im = Image.open(os.path.join(IMG, name + '.png')).convert('RGB')
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def png_b64(im):
    # ゲームの 画面は 256 色 いかなので パレットに して 小さく（色は かわらない）
    if im.mode == 'RGB' and len(im.getcolors(1 << 16) or range(300)) <= 256:
        im = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        # 色の 数が 256 いかなら quantize で 色は かわらない
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode()


def header_image():
    """見出しの 画像：上に 題、下に タイトル画面・フィールド・たたかい の 3 まい（どれも 2 倍）"""
    shots = [scaled('title'), scaled('ow_wild'), scaled('hp')]
    gap, pad, top = 16, 24, 186
    W = pad * 2 + 480 * 3 + gap * 2
    H = top + 320 + pad + 44
    bg = Image.new('RGB', (W, H), (18, 32, 72))
    d = ImageDraw.Draw(bg)
    for y in range(H):      # 上から 下へ こい 青 → むらさき
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(18 + 40 * t), int(40 - 10 * t), int(96 + 20 * t)))
    # 題（かげ つき）
    f1 = ImageFont.truetype(FONT_BLACK, 84, index=0)
    f2 = ImageFont.truetype(FONT_REG, 30, index=0)
    f3 = ImageFont.truetype(FONT_REG, 24, index=0)
    title = 'ポケモン ジャーニー'
    sub = 'ファイアレッドで遊ぶ、オープンワールドのカントー'
    tw = d.textlength(title, font=f1)
    x = (W - tw) / 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.text((x + 5, 14 + 5), title, font=f1, fill=(0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(3))
    bg.paste(sh, (0, 0), sh)
    d = ImageDraw.Draw(bg)
    d.text((x, 14), title, font=f1, fill=(255, 214, 40), stroke_width=4, stroke_fill=(40, 70, 170))
    sw = d.textlength(sub, font=f2)
    d.text(((W - sw) / 2, 130), sub, font=f2, fill=(255, 255, 255))
    for i, im in enumerate(shots):
        x0 = pad + i * (480 + gap)
        d.rectangle([x0 - 4, top - 4, x0 + 480 + 3, top + 320 + 3], fill=(255, 255, 255))
        bg.paste(im, (x0, top))
    cr = 'もとのゲーム：Pokémon Journey（strey さん作）'
    cw = d.textlength(cr, font=f3)
    d.text(((W - cw) / 2, top + 320 + 14), cr, font=f3, fill=(220, 225, 255))
    return bg


# ---------------------------------------------------------------- 文
def esc(s):
    return html.escape(s, quote=False)


def link(url):
    """押せば ひらく リンク（字は URL そのもの なので コピーも しやすい）"""
    return ('<a href="%s" target="_blank" rel="noopener" style="color:#1a56c4;word-break:break-all;">%s</a>'
            % (url, esc(url)))


S_SEC = ('margin:34px 0 12px;padding:8px 12px;font-size:1.25em;line-height:1.4;color:#fff;'
         'background:#2747a6;border-radius:6px;')
S_SUB = 'margin:24px 0 8px;padding:4px 0 4px 10px;font-size:1.1em;border-left:6px solid #f2b705;color:#1e2a52;'
S_FEAT = ('margin:16px 0;padding:12px;border:1px solid #cdd6ee;border-radius:8px;background:#f7f9ff;')
S_FT = 'margin:0 0 6px;font-weight:bold;font-size:1.05em;color:#1e2a52;'
S_P = 'margin:6px 0;line-height:1.75;'
S_IMGBOX = 'display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 4px;'
S_IMG = ('display:block;width:100%;max-width:480px;height:auto;image-rendering:pixelated;'
         'image-rendering:crisp-edges;border:1px solid #888;box-sizing:border-box;')
S_TABLE = 'border-collapse:collapse;width:100%;margin:8px 0;font-size:0.95em;'
S_TD = 'border:1px solid #b9c3de;padding:6px 8px;vertical-align:top;line-height:1.6;'
S_TH = S_TD + 'background:#e6ebf8;text-align:left;'
S_NOTE = 'margin:10px 0;padding:10px 12px;background:#fff6e0;border:1px solid #f0c75e;border-radius:6px;line-height:1.75;'
S_CODE = ('font-family:Consolas,Menlo,monospace;background:#eef1f8;padding:1px 5px;border-radius:4px;'
          'font-size:1.05em;letter-spacing:0.05em;')

_img_cache = {}


def img_tag(name, alt):
    if name not in _img_cache:
        _img_cache[name] = png_b64(scaled(name))
    return ('<div style="flex:1 1 300px;max-width:480px;"><img src="data:image/png;base64,%s" alt="%s" '
            'width="480" height="320" style="%s"></div>' % (_img_cache[name], esc(alt), S_IMG))


def feature(title, texts, imgs=()):
    o = ['<div style="%s">' % S_FEAT, '<p style="%s">%s</p>' % (S_FT, esc(title))]
    for t in texts:
        o.append('<p style="%s">%s</p>' % (S_P, t))
    if imgs:
        o.append('<div style="%s">' % S_IMGBOX)
        for n, alt in imgs:
            o.append(img_tag(n, alt))
        o.append('</div>')
    o.append('</div>')
    return '\n'.join(o)


def ul(items):
    return ('<ul style="margin:6px 0 6px 1.2em;padding:0;line-height:1.75;">'
            + ''.join('<li style="margin:3px 0;">%s</li>' % i for i in items) + '</ul>')


def ol(items):
    return ('<ol style="margin:6px 0 6px 1.4em;padding:0;line-height:1.75;">'
            + ''.join('<li style="margin:4px 0;">%s</li>' % i for i in items) + '</ol>')

# ---------------------------------------------------------------- 中身
# Journey に もとから ある 機能（v1.0.4）
JOURNEY = [
    ('カントーを自由に旅できる',
     ['ジムを回る順番が決まっていない、オープンワールドのカントーです。'
      '手持ちのレベルには「レベルせいげん」があり、バッジが増えると上がります（STARTメニューの左に出ます）。'
      '草むら・洞くつ・水の上では、野生のポケモンが姿を見せて歩いています。'],
     [('ow_wild', '姿の見える野生のポケモン')]),
    ('ひでんわざがいらない・ライドポケモン',
     ['なみのりなどのひでんわざを覚えさせなくても、水に向かって歩けばそのままなみのりできます。'
      'ライドポケモンに乗って、段差や塀を飛びこえることもできます。'], []),
    ('ポケトレ・トロフィー',
     ['STARTメニューの「ポケトレ」で、近くにいる野生のポケモン（りく・みず・き）を探せます。'
      '「トロフィー」には旅の実績が47個あります。'],
     [('radar', 'ポケトレ'), ('trophy', 'トロフィー')]),
    ('はじめるときに選べるルール',
     ['新しく始めるときに、色ちがいの確率・タマゴのかえる速さ・ランダマイザー・ナズロック・むずかしさ・'
      'チャレンジなどを選べます。「ステータスへんこう」をオンにすると、手持ちから能力・個体値・努力値を変えられます。'],
     [('rule_stat', 'はじめるときの「きのう」の設定')]),
    ('そのほか',
     ['連れ歩き、キャンプとカレー、どうぐづくり、クエスト、サバイバルどうじょう、ジムリーダーやトレーナーとの毎日の再戦、'
      'メガシンカ・ダイマックス、ゲームコーナーのくじなど、たくさんの機能があります。第1〜第9世代のポケモンに会えます。'], []),
]

# Journey v1.0.5 の 機能（v1.0.4 に 足した もの）
V105 = [
    ('剣盾ふうのSTARTメニュー・たびのまとめ',
     ['STARTメニューがソード・シールドふうになりました。STARTメニューでSELECTを押すと「たびの まとめ」が開き、'
      '選んだルールを確かめられます。'],
     [('startmenu', 'STARTメニュー'), ('summary', 'たびの まとめ')]),
    ('そらをとぶ・ボックス21個',
     ['「そらをとぶ」は、カントーの地図の1つの画面から行き先を選べます。'
      'パソコンのボックスは21個になりました（つかまえたときにボックスがいっぱいなら、となりのボックスへ入ります）。'],
     [('fly', 'そらをとぶ'), ('box21', 'ボックス21')]),
    ('設定・ルールの追加',
     ['ゲーム中の「せってい」に、オートセーブ（なし・500ほ・1000ほ・2000ほ）と、「やせい しゅつげん」の「オフ」'
      '（姿の見える野生のポケモンを出さない）が増えました。'
      '始めるときのルールには、色ちがいの確率1/128・1/8、なつき度の倍率（x1〜x8）、しんかのきせきを持たせると進化しない、'
      'カモモンズ（わざのタイプになる）、さかさしんか（トレーナー戦でたおれると進化前にもどる）が増えました。'],
     [('wildoff', 'やせい しゅつげん オフ'), ('shiny', '色ちがいの確率 1/128')]),
    ('ポケモン・道具・お店',
     ['ゲームコーナーのくじが4台（パラドックス・ウルトラビースト・まぼろし・でんせつ）になりました。'
      'わざマシンは226番まで（197〜226の30個をカントーに置きました）、バッグの道具は220個まで入ります。'
      'タマムシデパートにわざマシン27・フォルムを変える道具・伝説のメガストーン、'
      'ゲームコーナーにガラルの化石ポケモン、ショップにルアーが並びます。'
      'ゲームコーナーでは、持っているわざマシンは買えません。'
      'カントーの151匹をつかまえると、オーキドはかせがひかるおまもりをくれます。'],
     []),
    ('そのほかの変更',
     ['ゴージャスボールでつかまえると、個体値が3つ最大になります。決まった場所のポケモン・もらうポケモン・化石も、'
      'レベルが合うようになりました。なつき進化に必要ななつき度は220です。'
      '「バッジの じょうけん」をオフにすると、ショップもバッジを見なくなります。'
      'ヘリオプテが9ばんどうろとサファリゾーンに出ます。タマゴわざが増え、殿堂入りの画面が黒い背景で成績のランクが出るようになりました。'],
     []),
]

# ファイアレッド改良パッチ から 入れた 機能
KIT = [
    ('L＝てもち・R＝バッグ',
     ['フィールドでLボタンを押すと手持ち、Rボタンを押すとバッグが開きます。閉じるとそのままフィールドにもどります。'
      'ゲーム中の「せってい」の「ボタンモード」が「ふつう」のときだけ使えます。L＋SELECT（チートの入力）やR＋STARTは今までどおり使えます。'
      'ポケトレにポケモンを登録しているときのRは、今までどおり探す動きになります。'],
     [('lr_l', 'Lで手持ち'), ('lr_r', 'Rでバッグ')]),
    ('相手のHPを数字で',
     ['バトルで、相手のポケモンのHPも「のこり／最大」の数字で出ます。ダブルバトルでも出ます。'],
     [('hp', '相手のHPの数字'), ('hp_double', 'ダブルバトル')]),
    ('セキエイこうげんでマスターボール',
     ['チャンピオンになったあと（またはシルフの社長からマスターボールをもらったあと）、'
      'セキエイこうげんのショップでマスターボールを10000円で買えます。'],
     [('masterball', 'マスターボールを買う')]),
    ('伝説のポケモンが殿堂入りでもどる',
     ['つかまえずにたおしてしまった（にげられた）伝説・まぼろしのポケモン（フリーザー・サンダー・ファイヤー・ミュウツー・'
      'ミュウ・ルギア・ホウオウ・デオキシス）が、殿堂入りのあとに元の場所へもどります。'],
     [('legend_gone', 'たおしたあと'), ('legend_back', '殿堂入りのあと、もどってきた')]),
    ('しんぴのチケット・オーロラチケット',
     ['ぜんこくずかんを完成させて、タマムシマンション3かいのデザイナーから賞状をもらうと、しんぴのチケットももらえます。'
      'オーロラチケットは、バトルタワーで28連勝するともらえます。'
      'クチバの港の船乗りに見せると、へそのいわ（ルギア・ホウオウ）・たんじょうのしま（デオキシス）へ行けます。'],
     [('ticket', 'しんぴのチケット'), ('navel', 'へそのいわへ')]),
    ('殿堂入りのあと、わざマシンを全部買える',
     ['殿堂入りのあと、タマムシデパート2かいで、わざマシン1〜226を全部買えます（ぶつり・とくしゅ・へんかに分けて並びます）。'],
     [('tm_all', 'わざマシンのお店')]),
    ('バトルタワー',
     ['殿堂入りのあと、クチバのさんばしの船乗りから、船でバトルタワーへ行けます。'
      '3匹で7人続けて戦います。「レベル50」と「オープンレベル」があり、連勝の記録とごほうびがあります。'],
     [('tower_boat', 'バトルタワーへの船'), ('tower_desk', '受付')]),
    ('マスタートレーナー151人',
     ['殿堂入りのあと、カントーのあちこちに151人のマスタートレーナーが現れます。'
      'その人と同じポケモンを先頭にして話しかけると、1対1で勝負できます。勝つと称号がもらえます。'
      '151人全員に勝つと、オーキドはかせと戦えます。'],
     [('master', 'マスタートレーナー')]),
    ('手持ちから、わざを忘れさせる',
     ['手持ちのメニューに「わすれさせる」が増えました。セキチクシティのわざを忘れさせる人のところへ行かなくても、'
      'その場でわざを忘れさせられます。'],
     [('forget_menu', '手持ちのメニュー'), ('forget_yes', 'わすれさせますか？')]),
    ('「わすれさせますか？」は「いいえ」から',
     ['わざを覚えるときの「ほかの わざを わすれて 〜を おぼえますか？」で、カーソルが「いいえ」から始まります。'
      'Aボタンの連打で、うっかりわざを忘れてしまうことがありません（バトル・進化・ふしぎなアメ・わざマシンなど）。'],
     [('learn_no', '「いいえ」から')]),
    ('化石がすぐ復活',
     ['グレンじまの研究所で化石をわたすと、その場で復活したポケモンをもらえます。'],
     [('fossil', 'その場で復活')]),
    ('そだてやで今のレベルを教えてくれる',
     ['5ばんどうろのそだてやで、どれだけ育ったかのあとに「いまは レベル◯だ！」と、今のレベルを教えてくれます。'],
     [('daycare_now', 'いまは レベル15だ！')]),
    ('つりざおで必ずかかる',
     ['つれる場所なら、どのつりざおでも必ずポケモンがかかります。'],
     [('fish', 'ポケモンが かかった！')]),
    ('設定「ニックネーム」',
     ['ゲーム中の「せってい」に「ニックネーム」（する・しない）が増えました。'
      '「しない」にすると、つかまえたあとにニックネームを聞かれません'
      '（ナズロックの「かならず つける」ルールのときは、いつも聞かれます）。'],
     [('nick', '設定のニックネーム')]),
    ('むげんスプレー',
     ['何度でも使えるむしよけスプレーです。使うたびにオン・オフが切りかわります。'
      '新しいゲームでは、はじめから「だいじなもの」に入っています（はじめはオフ）。'],
     [('repel_bag', 'むげんスプレー'), ('repel_on', 'オンにした')]),
    ('ランニングシューズが速くなる',
     ['Bボタンで走る速さが上がりました（1マス8フレーム → 6フレーム）。連れ歩きのポケモンもちゃんとついてきます。'],
     [('run', '走っているところ')]),
]

FIXES = [
    ('そだてやの「レベルが ?1 あがったな」',
     ['5ばんどうろのそだてやで、あずけたポケモンのレベルがレベルせいげんより上だと「レベルが ?1 あがったな」と出て、'
      '引き取るお金が22200円になっていました。正しく上がったレベルとお金になるように直しました。'],
     [('daycare_fix', 'レベルが 5 あがったな')]),
    ('進化の「わすれさせますか？」でAとBを同時に押すと真っ暗になる',
     ['進化でわざを覚えるときの「はい／いいえ」で、AとBを同じタイミングで押すと、画面が真っ暗になって先へ進めなくなっていました。'
      'わざを選ぶ画面へ進むように直しました。'],
     [('evo_ab', 'わざを選ぶ画面')]),
    ('サバイバルどうじょうで、やめるといつも「1れんしょう」',
     ['サバイバルどうじょうで、何回勝っていても、とちゅうで「やめる」を選ぶと、いつも「1れんしょう しました！」と出ていました。'
      '本当に勝ちぬいた数が出るように直しました。'],
     []),
    ('Journey v1.0.5で直ったバグ', None, []),
]
FIX_V105 = [
    '手持ちの画面で持ち物を入れかえると、窓の色と持ち物のアイコンがこわれる',
    'バトルでコンピューターが相手のとくせいを調べるときに、赤い画面で止まる',
    'サトシゲッコウガが「きずなへんげ」でサトシゲッコウガにならない',
    'あいぼうのピカチュウ・イーブイが進化できない（ブイズ・ライチュウ・アローラライチュウに進化できるように）',
    '道具のランダマイザーを使うと、いあいぎりの木から「まき」が出ない',
]

HISTORY = [
    ('1.0.0', '2026-12-25', [
        'はじめての公開',
        'もとにしたゲーム：Pokémon Journey v1.0.4（strey さん作）',
        'Journey v1.0.5 の機能を全部入れた（ボックス21個・オートセーブ・剣盾ふうのSTARTメニュー・たびのまとめ・'
        'くじ4台・わざマシン226・バッグ220・殿堂入りの画面など）',
        'ファイアレッド改良パッチの機能を16個入れた（L＝てもち・R＝バッグ、相手のHPの数字、マスターボール、'
        '伝説の再出現、しんぴ・オーロラのチケット、わざマシン全部、バトルタワー、マスタートレーナー151人、'
        '手持ちからわざを忘れさせる、「いいえ」から、化石、そだてや、つり、設定のニックネーム、むげんスプレー、ランニングシューズ）',
        'もとのゲームのバグを直した（そだてやの「?1」、進化のA＋Bで真っ暗、サバイバルどうじょうの「1れんしょう」、v1.0.5で直った5つ）',
        'ゲームの中の版の表示（タイトル画面・殿堂入り）を消した',
    ]),
]


def section(title, anchor):
    return '<h2 id="%s" style="%s">%s</h2>' % (anchor, S_SEC, esc(title))


def sub(title):
    return '<h3 style="%s">%s</h3>' % (S_SUB, esc(title))


def para(t):
    return '<p style="%s">%s</p>' % (S_P, t)


def build(rom):
    rom_crc = '%08X' % (zlib.crc32(open(rom, 'rb').read()) & 0xFFFFFFFF)
    rom_size = os.path.getsize(rom) >> 20
    o = ['<meta charset="utf-8">',
         '<div style="max-width:1000px;margin:0 auto;padding:0 6px;font-family:\'Hiragino Kaku Gothic ProN\',Meiryo,'
         '\'Noto Sans JP\',sans-serif;font-size:16px;color:#222;line-height:1.75;word-wrap:break-word;">']
    # 見出しの 画像（いちばん 上）
    hd = header_image()
    o.append('<div style="margin:0 0 14px;"><img src="data:image/png;base64,%s" alt="ポケモン ジャーニー" width="%d" '
             'height="%d" style="display:block;width:100%%;height:auto;image-rendering:pixelated;image-rendering:crisp-edges;'
             'border-radius:8px;"></div>' % (png_b64(hd), hd.width, hd.height))
    # はじめに
    o.append(section('どんなゲーム？', 'intro'))
    o.append(para('strey さんが作ったファイアレッドの改造ゲーム「<b>Pokémon Journey</b>（ポケモン ジャーニー）」を、'
                  'ファイアレッドにあてて遊べるパッチです。カントーを自由に旅できるオープンワールドで、'
                  '第1〜第9世代のポケモン・ライドポケモン・キャンプ・どうぐづくりなど、新しい遊びがたくさん入っています。'))
    o.append(para('もとにしたのは Journey v1.0.4 で、その上に v1.0.5 の機能を全部入れ、'
                  'さらにファイアレッド改良パッチの遊びやすくする機能を足しました。もとのゲームのバグもいくつか直しています。'))
    o.append('<div style="%s">もとのゲーム：<b>Pokémon Journey</b>（作者：<b>strey</b> さん）。'
             'Journey は、pret の pokeemerald と Rom Hacking Hideout の pokeemerald-expansion をもとに作られています。'
             'すてきなゲームを作ってくれた strey さんと、そのもとを作ったみなさんに感謝します。</div>' % S_NOTE)
    # 目次
    toc = [('features', '機能の説明'), ('fixes', 'もとのロムのバグを直した内容'), ('howto', '遊び方'),
           ('crc', '確認用の値'), ('notice', '注意'), ('download', 'ダウンロード'), ('bug', 'バグ報告'),
           ('history', '更新履歴')]
    o.append('<div style="margin:16px 0;padding:10px 14px;border:1px solid #cdd6ee;border-radius:8px;background:#fafbff;">'
             '<b>もくじ</b>' + ul(['<a href="#%s" style="color:#1a56c4;">%s</a>' % (a, esc(t)) for a, t in toc]) + '</div>')

    # 機能
    o.append(section('機能の説明', 'features'))
    o.append(sub('Journey のおもな機能'))
    for t, ps, im in JOURNEY:
        o.append(feature(t, [esc(p) for p in ps], im))
    o.append(sub('Journey v1.0.5 の機能（全部入れました）'))
    for t, ps, im in V105:
        o.append(feature(t, [esc(p) for p in ps], im))
    o.append(sub('ファイアレッド改良パッチの機能（足したもの）'))
    for t, ps, im in KIT:
        o.append(feature(t, [esc(p) for p in ps], im))

    # もとの バグ
    o.append(section('もとのロムのバグを直した内容', 'fixes'))
    o.append(para('もとの Journey（と、そのもとになったプログラム）にあったバグを直しました。'))
    for t, ps, im in FIXES:
        if ps is None:
            o.append(feature(t, ['Journey v1.0.5 で直った次のバグも、同じように直してあります。' + ul([esc(x) for x in FIX_V105])]))
        else:
            o.append(feature(t, [esc(p) for p in ps], im))

    # 遊び方
    o.append(section('遊び方', 'howto'))
    o.append(para('パッチは <b>BPS</b> 形式のファイルです。<b>ポケットモンスター ファイアレッド</b>の'
                  '<b>初期版（Rev 0）</b>か<b>後期版（Rev 1）</b>のROMにだけあてられます。'
                  'どちらにあてても同じゲームになります。パッチは2つあるので、ROMに合うほうを使ってください'
                  '（リーフグリーンなど、ほかのROMにはあてられません）。'))
    o.append(ul(['<b>%s</b> → %s（CRC32 <span style="%s">%s</span>）' % (esc(n), esc(p), S_CODE, c) for n, c, s, p in ORIG_ROMS]))
    o.append(para('どちらの版かわからないときは、下の RomPatcher.js でROMを選ぶと出る CRC32 を、「確認用の値」とくらべてください。'))
    o.append(sub('RomPatcher.js であてる（パソコン・Android・iPhone のブラウザ）'))
    o.append(ol([
        'ブラウザで RomPatcher.js のページを開きます：%s' % link(ROMPATCHER),
        'いちばん上の「<b>ROM file</b>」のボタンを押して、ファイアレッドのROM（.gba）を選びます。',
        'ROMの下に出る「<b>CRC32</b>」が、「確認用の値」の初期版（%s）か後期版（%s）と同じか確かめます。'
        % (ORIG_ROMS[0][1], ORIG_ROMS[1][1]),
        '「<b>Patch file</b>」のボタンを押して、その版に合うパッチ（.bps）を選びます。'
        '版の合わないパッチを選ぶとエラーになります。',
        '「<b>Apply patch</b>」のボタンを押します。パッチをあてたROMが、ダウンロードのフォルダに保存されます。',
        '保存されたファイルの名前の最後が「.gba」になっていなければ、「.gba」に変えます。',
    ]))
    o.append(sub('Flips であてる（Windows のパソコン）'))
    o.append(ol([
        'Flips をダウンロードします：%s（いちばん新しい版の「Assets」にある Windows 用の zip）' % link(FLIPS),
        'zip を解凍して、「<b>flips.exe</b>」をダブルクリックして開きます。',
        '「<b>Apply Patch</b>」のボタンを押します。',
        '最初に開く窓で、パッチ（.bps）を選びます。',
        '次に開く窓で、ファイアレッドのROM（.gba）を選びます。',
        '最後の窓で、保存する場所と名前（最後は「.gba」）を決めて「保存」を押します。'
        'ROMの版がパッチと合わないときはエラーが出て、ファイルは作られません。',
    ]))
    o.append(para('できたROMを、32MBのROMに対応したエミュレーターで開いて遊びます（下の「注意」を見てください）。'))

    # 確認用の 値
    o.append(section('確認用の値', 'crc'))
    rows = [('パッチをあてるROM', '%s（%s）' % (n, s), c) for n, c, s, p in ORIG_ROMS]
    rows.append(('パッチをあてたROM', 'ポケモン ジャーニー（%dMB）' % rom_size, rom_crc + '<br><small>（いまの組み立てから計算）</small>'))
    o.append('<table style="%s"><tr><th style="%s">種類</th><th style="%s">ROM</th><th style="%s">CRC32</th></tr>'
             % (S_TABLE, S_TH, S_TH, S_TH)
             + ''.join('<tr><td style="%s">%s</td><td style="%s">%s</td><td style="%s"><span style="%s">%s</span></td></tr>'
                       % (S_TD, esc(a), S_TD, esc(b), S_TD, S_CODE, c) for a, b, c in rows) + '</table>')
    o.append(para('パッチをあてたROMの値は、いまの組み立て（%s、v%s）から計算した値です。'
                  '初期版・後期版のどちらにあてても、この値になります。' % (ROM_DATE, VERSION)))

    # 注意
    o.append(section('注意', 'notice'))
    o.append(ul([
        'パッチをあてたROMは<b>32MB</b>です。<b>32MBのROMに対応したエミュレーター</b>で遊んでください。'
        '16MBまでのエミュレーターでは、変な音が出てフリーズします（このパッチは mGBA 0.10.3 で確かめています）。',
        'Android の「<b>My Boy!</b>」は、フリーズしたりタイトル画面にもどされたりすることがあるので、おすすめしません。',
        'ほかの版のセーブデータ（もとの Journey のセーブなど）は使えません。新しく始めてください。',
        'パッチは、何も手を加えていないファイアレッドのROM（初期版・後期版）にあててください。',
    ]))

    # ダウンロード
    o.append(section('ダウンロード', 'download'))
    o.append(para('いまのファイルは <b>v%s</b> です（パッチ2つ：初期版用・後期版用）。どちらにも同じファイルを置いています。' % VERSION))
    o.append(ul(['GitHub：' + link(GITHUB), 'Google ドライブ：' + link(GDRIVE)]))

    # バグ報告
    o.append(section('バグ報告', 'bug'))
    o.append(para('バグを見つけたら、コメントで教えてください。次のことを書いてもらえると助かります。'))
    o.append(ul([
        '使った<b>エミュレーター</b>の名前（と版）',
        '遊んだ<b>端末</b>（パソコン・Android・iPhone・中華エミュレーター機など。機種の名前もわかれば）',
        'パッチの版（v%s など）と、あてたROM（初期版・後期版）' % VERSION,
        'どこで、何をしたら起きたか（できれば画面の写真も）',
    ]))
    o.append('<div style="%s"><b>報告の前に</b><br>'
             '古い中華エミュレーター機や、エミュレーター固有のバグは直せない可能性があります。<br>'
             'セーブデータも送ってもらえれば、対応できるかもしれません。セーブデータはギガファイル便（%s）に'
             'アップロードして、そのリンクを送ってください。</div>' % (S_NOTE, link(GIGAFILE)))

    # 更新履歴
    o.append(section('更新履歴', 'history'))
    for v, d, items in HISTORY:
        o.append(sub('v%s（%s）' % (v, d)))
        o.append(ul([esc(x) for x in items]))
    o.append('</div>')
    out = '\n'.join(o) + '\n'
    bad = [w for w in NG_WORDS if w in out]
    if bad:
        sys.exit('書いては いけない ことばが ある：%s' % bad)
    open(OUT, 'w', encoding='utf-8').write(out)
    print('できた：%s（%d KB、画像 %d まい＋見出し）  パッチを あてた ROM の CRC32 %s'
          % (OUT, len(out.encode()) >> 10, len(_img_cache), rom_crc))


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'journey_jp.gba'))
