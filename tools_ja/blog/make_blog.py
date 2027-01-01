"""ブログ（Blogger に はりつける）用の 画像入り HTML を 作る。
  python3 -I tools_ja/blog/make_blog.py [パッチを あてた ROM]
    → tools_ja/blog/journey_blog.html（画像は すべて base64 で 中に 入れる。1 つの ファイルだけ）

  形は ソウルフレイムの ブログと 同じ（幅 720 の 入れもの・見出しの 帯・h3 の 下線・①② の 左線の 箱・
  2 まい ならべの 画像（2 倍の 画面 2 つ、あいだ 16）・画像の 下に 小さい 灰色の 説明（左）／（右））。色は Journey の
  タイトル画面（ロゴの だいだい・空の 青）。
  画面は tools_ja/blog/img/<名前>.png（240×160 の そのままの 画面。capture.py が 作る）。ここで 2 倍（近い 画素の まま）に する。
  見出しの 画像（banner）は title（3 倍）と 右の 3 まい（1 倍）から ここで 組み立てる（HTML の いちばん 上）。画面は
  かならず 整数倍で、たて よこの 比は かえない。
  パッチを あてた ROM の CRC32 は 引数の ROM（なければ work/journey_jp.gba）から 計算する。
  更新するとき：VERSION・HISTORY を 足して、新しい 画面は img/ に 置いて FEATURES などに 書き足す。
"""
import base64, io, os, sys, zlib, html
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
IMG = os.path.join(HERE, 'img')
OUT = os.path.join(HERE, 'journey_blog.html')

NAME = 'ポケットモンスター ジャーニー'
VERSION = '1.0.4'          # ダウンロードの ファイルの 版（いまの 公開する 版）
ZIP_NAME = '%s v%s' % (NAME, VERSION)
PATCHES = [                # （パッチの ファイル名、あてる ROM、CRC32）。make_patch.py の journey_jp_rev0／rev1.bps
    ('%s（初期版用）.bps' % ZIP_NAME, 'ポケットモンスター ファイアレッド（初期版）', '3B2056E9'),
    ('%s（後期版用）.bps' % ZIP_NAME, 'ポケットモンスター ファイアレッド（後期版）', 'BB640DF7'),
]
GITHUB = 'https://github.com/yyoossk/pkm-jp-full-color-patch/releases/tag/v3.0'
GDRIVE = 'https://drive.google.com/drive/folders/13Zafg1rnYMfOmXtTmUk_IYRQLW5Jj7ZR'
BACKUP = 'https://yyoossk.blogspot.com/2017/11/blog-post_13.html'
ROMCHECK = 'https://yyoossk.blogspot.com/2026/10/crcrom-checker.html'
UNIPATCHER = 'https://yyoossk.blogspot.com/2026/11/pcunipatcher.html'
ROMPATCHER = 'https://www.marcrobledo.com/RomPatcher.js/'
EMU = 'https://yyoossk.blogspot.com/2026/12/mgba.html'
GIGAFILE = 'https://gigafile.nu/'

# 更新履歴（新しい 版を 上に 足す）。（版、日付、中身の 文 または None ＝「公開」）。CRC は 書かない
HISTORY = [
    ('1.0.4', '2027年1月1日',
     'バトルタワーで7人に勝ち抜いたり、負けたり、やめたりしてロビーに戻ると、受付のカウンターの内側に出てしまい、'
     '右にしか動けず外に出られなくなる不具合を直しました。ロビーに戻ると、受付の前に出るようになりました。'
     'すでにカウンターの内側でレポートを書いてしまったデータも、続きから始めると受付の前に出ます。'),
    ('1.0.3', '2026年12月30日',
     '野生のポケモンやトレーナーのポケモンなどが、レベルアップでは覚えないわざを覚えていたり、'
     'そのレベルまでに覚えるはずのわざを覚えていなかったりする不具合を直しました'
     '（ニドラン♀・ニドラン♂が「どろかけ」を覚えていて「どくばり」を覚えていない、'
     'コリンクが「でんきショック」を覚えていない・レベル4になっても覚えない、など）。'
     'レベルアップや進化で覚えるわざ、思い出せるわざ、わざマシンなどで覚えられるわざ、タマゴわざも、'
     '図鑑に書かれているとおりになりました。<br />'
     'ムゲンダイナの色の一部と、ナマコブシの絵の一部がおかしくなっていた不具合を直しました。'),
    ('1.0.2', '2026年12月29日',
     '戦闘中に手持ちやバッグを開いて戦闘に戻ると、「OUT OF MEMORY」と表示されて止まることがある不具合を直しました'
     '（ポケモンを入れ替えたとき・入れ替えずに戻ったとき・ひんしになったポケモンを入れ替えたとき。イワヤマトンネルなど、洞窟の中の戦闘で起きていました）。<br />'
     '戦闘をすると、パソコンの「ボックス19」の27〜30番目に、まちがったデータが書きこまれてしまう不具合を直しました。'
     '書きこまれてしまったデータは、セーブデータを読みこんだときに消えます（そこにいたポケモンは元に戻せません）。'),
    ('1.0.1', '2026年12月27日',
     'L・Rボタンで手持ちやバッグを開いて閉じると、人や連れ歩きのポケモンの動きが止まったままになる不具合を直しました。<br />'
     '「せってい」の「ボタンモード」で、LをAボタンとして使う設定の名前が「LゅA」になっていたのを「LでA」に直しました。'),
    ('1.0.0', '2026年12月25日', None),
]

# 書いては いけない ことば（ユーザーの 決まり）
NG_WORDS = ['日本語', '日本版', '海外版', '欧州版', '移植']

# 字（Noto Sans CJK。Ubuntu・Debian なら apt の fonts-noto-cjk・fonts-noto-cjk-extra）。JJP_FONT_DIR で 置き場所を かえられる
def _font(name):
    dirs = [os.environ.get('JJP_FONT_DIR', ''), '/usr/share/fonts/opentype/noto', '/usr/share/fonts/noto-cjk',
            '/usr/share/fonts/google-noto-cjk', '/Library/Fonts', os.path.expanduser('~/.fonts'),
            os.path.expanduser('~/.local/share/fonts')]
    for d in dirs:
        if d and os.path.exists(os.path.join(d, name)):
            return os.path.join(d, name)
    raise SystemExit('字 %s が 見つからない（fonts-noto-cjk-extra を 入れるか、JJP_FONT_DIR に 置き場所を）' % name)


FONT_BLACK = _font('NotoSansCJK-Black.ttc')
FONT_BOLD = _font('NotoSansCJK-Bold.ttc')
FONT_REG = _font('NotoSansCJK-Regular.ttc')

# 色（Journey の タイトル画面から：ロゴの だいだい・空の 青）
C_MAIN = '#b8461a'     # 見出しの 帯・リンク・表の 見出し・①② の 線（白い 字と 5.3：1）
C_LINE = '#6ec3f5'     # h3 の 下線・箱の ふち
C_BG = '#eef8ff'       # 箱の 中


# ---------------------------------------------------------------- 画像
def shot(name, k=2):
    im = Image.open(os.path.join(IMG, name + '.png')).convert('RGB')
    assert im.size == (240, 160), (name, im.size)
    return im.resize((240 * k, 160 * k), Image.NEAREST)


def png_b64(im):
    # ゲームの 画面は 256 色 いかなので パレットに して 小さく（色は かわらない）
    if im.mode == 'RGB' and len(im.getcolors(1 << 16) or range(300)) <= 256:
        im = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True)
    return base64.b64encode(b.getvalue()).decode()


def pair_image(names):
    """2 倍の 画面を よこに ならべる（あいだ 16 の 白）。1 まいなら そのまま"""
    ims = [shot(n) for n in names]
    if len(ims) == 1:
        return ims[0]
    out = Image.new('RGB', (480 * 2 + 16, 320), (255, 255, 255))
    out.paste(ims[0], (0, 0)); out.paste(ims[1], (496, 0))
    return out


BANNER_SIDE = ('ow_wild', 'hp', 'camp1')


def banner_image():
    """見出しの 画像：上に 題と ひとこと、左に タイトル画面（3 倍）、右に 3 まい（1 倍）。どれも 整数倍で 比は そのまま"""
    pad, top, fm, fs = 24, 150, 8, 4
    main = shot('title', 3)                                   # 720×480
    sides = [shot(n, 1) for n in BANNER_SIDE]                 # 240×160
    mw, mh = 720 + fm * 2, 480 + fm * 2                       # 736×496
    sw, sh = 240 + fs * 2, 160 * 3 + fs * 4                   # 248×496（白い ふちと しきり 4）
    assert sh == mh
    W = pad + mw + 16 + sw + pad
    H = top + mh + pad
    bg = Image.new('RGB', (W, H))
    d = ImageDraw.Draw(bg)
    for y in range(H):        # 上の こい 青 → 下の 空の 青
        t = y / (H - 1)
        d.line([(0, y), (W, y)], fill=(int(22 + 60 * t), int(78 + 110 * t), int(178 + 70 * t)))
    f1 = ImageFont.truetype(FONT_BLACK, 66, index=0)
    f2 = ImageFont.truetype(FONT_BOLD, 30, index=0)
    title = NAME
    catch = 'ファイアレッドのカントーを、自由に旅する オープンワールドの冒険'
    # 題（かげ つき・こい あい色の ふち）
    sh_l = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh_l)
    sd.text((pad + 4, 14 + 5), title, font=f1, fill=(0, 0, 0, 170), stroke_width=5, stroke_fill=(0, 0, 0, 170))
    sh_l = sh_l.filter(ImageFilter.GaussianBlur(3))
    bg.paste(sh_l, (0, 0), sh_l)
    d = ImageDraw.Draw(bg)
    d.text((pad, 14), title, font=f1, fill=(255, 255, 255), stroke_width=5, stroke_fill=(20, 40, 110))
    d.text((pad + 2, 100), catch, font=f2, fill=(255, 224, 110), stroke_width=3, stroke_fill=(20, 40, 110))
    # 画面（白い ふち）
    d.rectangle([pad, top, pad + mw - 1, top + mh - 1], fill=(255, 255, 255))
    bg.paste(main, (pad + fm, top + fm))
    xs = pad + mw + 16
    d.rectangle([xs, top, xs + sw - 1, top + sh - 1], fill=(255, 255, 255))
    for i, im in enumerate(sides):
        bg.paste(im, (xs + fs, top + fs + i * (160 + fs)))
    return bg


# ---------------------------------------------------------------- HTML の 部品（ソウルフレイムの ブログと 同じ 形）
def esc(s):
    return html.escape(s, quote=False)


def a(url, text=None, bold=True, color=C_MAIN):
    # 字が URL の ときは 細い 画面で はみ出さないように どこでも 折りかえす
    return ('<a href="%s" target="_blank" rel="noopener" style="color:%s;%s%s">%s</a>'
            % (url, color, 'font-weight:bold;' if bold else '', '' if text else 'word-break:break-all;', esc(text or url)))


def br(lines):
    """文の かたまりを <br /> で つなぐ（1 文 1 行）"""
    return '<br />'.join(lines)


def p(*lines):
    return '<p style="line-height:1.9;">%s</p>' % br(lines)


def h2(t):
    return ('<h2 style="background:%s;color:#fff;padding:6px 10px;border-radius:4px;margin:2em 0 0.8em;'
            'font-size:1.25em;">%s</h2>' % (C_MAIN, esc(t)))


def h3(t):
    return ('<h3 style="border-bottom:2px solid %s;padding-bottom:3px;margin:1.6em 0 0.6em;font-size:1.1em;">%s</h3>'
            % (C_LINE, esc(t)))


def ul(items, style='line-height:1.9;'):
    return '<ul style="%s">%s</ul>' % (style, ''.join('<li>%s</li>' % i for i in items))


def ol(items):
    return '<ol style="line-height:1.9;">%s</ol>' % ''.join('<li>%s</li>' % i for i in items)


def strip_tags(s):
    import re
    return re.sub(r'<[^>]+>', '', s)


_n_img = [0]


def figure(names, caps):
    """画像（2 まい ならべ か 1 まい）と 下の 説明。caps は 行の リスト（2 まいなら （左）・（右）を つける）"""
    im = pair_image(names)
    _n_img[0] += 1
    if len(names) == 2:
        lines = ['%s（左）。' % caps[0], '%s（右）' % caps[1]]
        mw = 656
    else:
        lines = list(caps)
        mw = 480          # 1 まいは 2 倍の まま（ひろげない）
    alt = ''.join(lines)
    return ('<div style="text-align:center;margin:1.2em 0;">\n'
            '<img src="data:image/png;base64,%s" alt="%s" style="width:100%%;max-width:%dpx;height:auto;border:0;'
            'image-rendering:-moz-crisp-edges;image-rendering:crisp-edges;image-rendering:pixelated;" />\n'
            '<div style="font-size:85%%;color:#666;margin-top:4px;">%s</div>\n</div>'
            % (png_b64(im), esc(strip_tags(alt)), mw, br(lines)))


def box(title, body):
    """①② の 左線の 箱"""
    return ('<div style="border-left:5px solid %s;padding:2px 0 2px 12px;margin:1.4em 0;">'
            '<h4 style="margin:0.6em 0 0.4em;color:%s;">%s</h4>%s\n</div>' % (C_MAIN, C_MAIN, esc(title), body))


def infobox(title, body):
    """■ もとの … の 機能 の うすい 箱"""
    return ('<div style="background:%s;border:1px solid %s;border-radius:6px;padding:4px 14px;margin:1em 0;">'
            '<h4 style="margin:0.8em 0 0.4em;">%s</h4>%s\n</div>' % (C_BG, C_LINE, esc(title), body))


def bold_label(t):
    return '<p style="margin:0.6em 0 0;"><b>%s</b></p>' % esc(t)


def table(head, rows):
    td = 'padding:6px 4px;border:1px solid #ccc;'
    o = ['<table style="border-collapse:collapse;margin:0.5em 0 1em;font-size:95%%;"><tr style="background:%s;color:#fff;">'
         % C_MAIN]
    o += ['<th style="%s">%s</th>' % (td, h) for h in head]
    o.append('</tr>')
    for r in rows:
        o.append('<tr>' + ''.join('<td style="%s">%s</td>' % (td, c) for c in r) + '</tr>')
    o.append('</table>')
    return ''.join(o)


# ---------------------------------------------------------------- 中身
INTRO = [
    'strey さんが作った『ファイアレッド』の改造「<b>Pokémon Journey</b>（ポケモン ジャーニー）」を、'
    '『ポケットモンスター ファイアレッド』に当てて遊べるパッチ「<b>%s</b>」を作りました。' % NAME,
    'ジムを回る順番が決まっていない、<b>オープンワールドのカントー</b>を自由に旅できます。',
    '<b>昼と夜</b>、<b>連れ歩き</b>、姿の見える野生のポケモン、段差や塀を飛びこえる<b>ライドポケモン</b>、'
    '<b>キャンプ</b>と<b>どうぐづくり</b>、クエスト、トロフィーなど、新しい遊びがたくさん入っていて、'
    '<b>第1〜第9世代</b>のポケモンに会えます。',
    'もとにしたのは Journey v1.0.4 で、その上に <b>v1.0.5 の機能を全部</b>入れ、'
    'さらにファイアレッド改良パッチの<b>遊びやすくする機能</b>を足しました。',
    'もとのゲームのバグもいくつか直しています。',
]

# もとの Journey の 機能（v1.0.4）：（見出し、文の リスト）
JOURNEY = [
    ('カントーを自由に旅できる', [
        'ジムを回る順番が決まっていない、オープンワールドのカントー',
        '手持ちのレベルには「<b>レベルせいげん</b>」があり、バッジが増えると上がる（STARTメニューの左に出る）',
        '草むら・洞くつ・水の上では、<b>野生のポケモンが姿を見せて歩いている</b>',
    ]),
    ('ひでんわざがいらない・ライドポケモン', [
        'なみのりなどの ひでんわざを覚えさせなくても、水に向かって歩けば そのまま なみのりできる',
        '<b>ライドポケモン</b>に乗って、段差や塀を飛びこえることもできる',
    ]),
    ('ポケトレ・トロフィー', [
        'STARTメニューの「<b>ポケトレ</b>」で、近くにいる野生のポケモン（りく・みず・き）を探せる',
        '「<b>トロフィー</b>」には旅の実績が47個ある',
    ]),
    ('はじめるときに選べるルール', [
        '新しく始めるときに、色ちがいの確率・タマゴのかえる速さ・ランダマイザー・ナズロック・むずかしさ・チャレンジなどを選べる',
        '「<b>ステータスへんこう</b>」をオンにすると、手持ちから能力・個体値・努力値を変えられる',
    ]),
    ('そのほか', [
        '<b>連れ歩き</b>、<b>キャンプ</b>とカレー、<b>どうぐづくり</b>（クラフト）、クエスト、サバイバルどうじょう、'
        'ジムリーダーやトレーナーとの毎日の再戦、メガシンカ・ダイマックス、ゲームコーナーのくじ など、たくさんの機能がある',
        '<b>第1〜第9世代</b>のポケモンに会える',
    ]),
]
JOURNEY_FIGS = [
    (('ow_wild', 'rule_stat'), ('草むらを歩く 姿の見える野生のポケモン', 'はじめるときの「きのう」の設定')),
    (('radar', 'trophy'), ('ポケトレ', 'トロフィー')),
    (('camp1', 'campmenu'), ('キャンプ。たきびの そばで ポケモンたちと休む', 'キャンプのメニュー（ねる・クラフト・じかんけいか）')),
]

# Journey v1.0.5 の 機能（v1.0.4 に 足した もの）
V105 = [
    ('STARTメニュー・たびのまとめ', [
        'STARTメニューが<b>ソード・シールドふう</b>に',
        'STARTメニューで SELECT を押すと「<b>たびの まとめ</b>」が開き、選んだルールを確かめられる',
    ]),
    ('そらをとぶ・ボックス21個', [
        '「<b>そらをとぶ</b>」は、カントーの地図の1つの画面から行き先を選べる',
        'パソコンのボックスは<b>21個</b>（つかまえたときにボックスがいっぱいなら、となりのボックスへ入る）',
    ]),
    ('設定・ルールの追加', [
        'ゲーム中の「せってい」に、<b>オートセーブ</b>（なし・500ほ・1000ほ・2000ほ）と、「やせい しゅつげん」の「<b>オフ</b>」'
        '（姿の見える野生のポケモンを出さない）',
        '始めるときのルールに、色ちがいの確率 1/128・1/8、なつき度の倍率（x1〜x8）、しんかのきせきを持たせると進化しない、'
        '<b>カモモンズ</b>（わざのタイプになる）、<b>さかさしんか</b>（トレーナー戦でたおれると進化前にもどる）',
    ]),
    ('ポケモン・道具・お店', [
        'ゲームコーナーのくじが<b>4台</b>（パラドックス・ウルトラビースト・まぼろし・でんせつ）',
        'わざマシンは<b>226番</b>まで（197〜226の30個をカントーに置いた）、バッグの道具は<b>220個</b>まで入る',
        'タマムシデパートに わざマシン27・フォルムを変える道具・伝説のメガストーン、ゲームコーナーにガラルの化石ポケモン、'
        'ショップにルアーが並ぶ',
        'ゲームコーナーでは、持っている わざマシンは買えない',
        'カントーの151匹をつかまえると、オーキドはかせが <b>ひかるおまもり</b>をくれる',
    ]),
    ('そのほかの変更', [
        'ゴージャスボールでつかまえると、個体値が3つ最大になる',
        '決まった場所のポケモン・もらうポケモン・化石も、レベルが合うように',
        'なつき進化に必要な なつき度は220',
        '「バッジの じょうけん」をオフにすると、ショップもバッジを見なくなる',
        'ヘリオプテが9ばんどうろとサファリゾーンに出る',
        'タマゴわざが増え、殿堂入りの画面が黒い背景で成績のランクが出るように',
    ]),
]
V105_FIGS = [
    (('startmenu', 'summary'), ('STARTメニュー', 'たびの まとめ')),
    (('fly', 'box21'), ('そらをとぶ', 'ボックス21')),
    (('wildoff', 'shiny'), ('「やせい しゅつげん」の「オフ」', '色ちがいの確率 1/128')),
]

# 追加した 機能（①②…）：（見出し、リストの 中身、画像）
ADDED = [
    ('① ボタン・メニュー', [
        'フィールドで <b>L</b> ボタンを押すと<b>手持ち</b>、<b>R</b> ボタンを押すと<b>バッグ</b>が開く。<br />'
        '閉じると そのままフィールドにもどる。<br />'
        'ゲーム中の「せってい」の「ボタンモード」が「ふつう」のときだけ使える。<br />'
        'L＋SELECT（チートの入力）や R＋START は今までどおり使える。<br />'
        'ポケトレにポケモンを登録しているときの R は、今までどおり探す動きになる',
        '手持ちのメニューに「<b>わすれさせる</b>」。<br />'
        'セキチクシティの わざを忘れさせる人のところへ行かなくても、その場で わざを忘れさせられる',
        'わざを覚えるときの「ほかの わざを わすれて 〜を おぼえますか？」で、カーソルが<b>「いいえ」から</b>始まる。<br />'
        'Aボタンの連打で、うっかり わざを忘れてしまうことがない（バトル・進化・ふしぎなアメ・わざマシンなど）',
        'ゲーム中の「せってい」に「<b>ニックネーム</b>」（する・しない）。<br />'
        '「しない」にすると、つかまえたあとに ニックネームを聞かれない（ナズロックの「かならず つける」ルールのときは、いつも聞かれる）',
    ], [
        (('lr_l', 'lr_r'), ('L で手持ち', 'R でバッグ')),
        (('forget_menu', 'forget_yes'), ('手持ちのメニューの「わすれさせる」', '「わすれさせますか？」')),
        (('learn_no', 'nick'), ('わざを覚えるときは「いいえ」から', '「せってい」の「ニックネーム」')),
    ]),
    ('② 戦闘の画面', [
        'バトルで、<b>相手のポケモンのHP</b>も「のこり／最大」の<b>数字</b>で出る。<br />ダブルバトルでも出る',
        '状態異常の しるしを、『ファイアレッド』と同じ「<b>どく</b>」「<b>まひ</b>」「<b>ねむり</b>」「<b>こおり</b>」「<b>やけど</b>」の文字に'
        '（しもやけ も）。<br />'
        'たたかいの体力の窓と、手持ちの画面の しるしの両方（もうどく は「どく」、ポケルス・ひんし も）',
    ], [
        (('hp', 'hp_double'), ('相手のHPを数字で表示', 'ダブルバトルでも数字で表示')),
        (('status_battle', 'status_party'), ('体力の窓の「まひ」「どく」', '手持ちの画面の しるし')),
    ]),
    ('③ 殿堂入りのあとの楽しみ', [
        'つかまえずにたおしてしまった（にげられた）<b>伝説・まぼろしのポケモン</b>（フリーザー・サンダー・ファイヤー・ミュウツー・'
        'ミュウ・ルギア・ホウオウ・デオキシス）が、<b>殿堂入りのあとに元の場所へもどる</b>',
        'ぜんこくずかんを完成させて、タマムシマンション3かいのデザイナーから賞状をもらうと、<b>しんぴのチケット</b>ももらえる。<br />'
        '<b>オーロラチケット</b>は、バトルタワーで28連勝するともらえる。<br />'
        'クチバの港の船乗りに見せると、へそのいわ（ルギア・ホウオウ）・たんじょうのしま（デオキシス）へ行ける',
        '殿堂入りのあと、タマムシデパート2かいで、<b>わざマシン1〜226を全部</b>買える（ぶつり・とくしゅ・へんかに分けて並ぶ）',
        '殿堂入りのあと、クチバのさんばしの船乗りから、船で<b>バトルタワー</b>へ行ける。<br />'
        '3匹で7人続けて戦う。<br />「レベル50」と「オープンレベル」があり、連勝の記録とごほうびがある',
        '殿堂入りのあと、カントーのあちこちに<b>151人のマスタートレーナー</b>が現れる。<br />'
        'その人と同じポケモンを先頭にして話しかけると、1対1で勝負できる。<br />勝つと称号がもらえる。<br />'
        '151人全員に勝つと、オーキドはかせと戦える',
    ], [
        (('legend_gone', 'legend_back'), ('たおしたあと', '殿堂入りのあと、もどってきた')),
        (('ticket', 'navel'), ('しんぴのチケット', 'へそのいわへ')),
        (('tower_boat', 'tower_desk'), ('バトルタワーへの船', 'バトルタワーの受付')),
        (('tm_all', 'master'), ('わざマシンのお店', 'マスタートレーナー')),
    ]),
    ('④ 道具・お店・つり', [
        'チャンピオンになったあと（またはシルフの社長からマスターボールをもらったあと）、'
        'セキエイこうげんのショップで<b>マスターボール</b>を10000円で買える',
        '<b>むげんスプレー</b>：何度でも使える むしよけスプレー。<br />使うたびにオン・オフが切りかわる。<br />'
        '新しいゲームでは、はじめから「だいじなもの」に入っている（はじめはオフ）',
        'つれる場所なら、どのつりざおでも<b>必ずポケモンがかかる</b>',
    ], [
        (('masterball', 'fish'), ('セキエイこうげんで マスターボールを買う', 'つりざおで必ずかかる')),
        (('repel_bag', 'repel_on'), ('むげんスプレー', 'オンにした')),
    ]),
    ('⑤ 化石・そだてや・ランニングシューズ', [
        'グレンじまの研究所で化石をわたすと、<b>その場で復活</b>したポケモンをもらえる',
        '5ばんどうろの そだてやで、どれだけ育ったかのあとに「いまは レベル◯だ！」と、<b>今のレベル</b>を教えてくれる',
        'Bボタンで走る<b>ランニングシューズの速さ</b>を上げた（1マス8フレーム → 6フレーム）。<br />'
        '連れ歩きのポケモンも ちゃんとついてくる',
    ], [
        (('fossil', 'daycare_now'), ('化石がその場で復活', 'そだてやで「いまは レベル15だ！」')),
        (('run',), ('ランニングシューズで走っているところ',)),
    ]),
]

FIXES = [
    ('そだてやの「レベルが ?1 あがったな」', [
        '5ばんどうろの そだてやで、あずけたポケモンのレベルが レベルせいげんより上だと「レベルが ?1 あがったな」と出て、'
        '引き取るお金が22200円になっていました。',
        '正しく上がったレベルとお金になるように直しました。',
    ], (('daycare_fix',), ('そだてやで「レベルが 5 あがったな」',))),
    ('進化の「わすれさせますか？」で AとBを同時に押すと真っ暗になる', [
        '進化で わざを覚えるときの「はい／いいえ」で、AとBを同じタイミングで押すと、画面が真っ暗になって先へ進めなくなっていました。',
        'わざを選ぶ画面へ進むように直しました。',
    ], (('evo_ab',), ('AとBを同時に押しても わざを選ぶ画面へ',))),
    ('サバイバルどうじょうで、やめると いつも「1れんしょう」', [
        'サバイバルどうじょうで、何回勝っていても、とちゅうで「やめる」を選ぶと、いつも「1れんしょう しました！」と出ていました。',
        '本当に勝ちぬいた数が出るように直しました。',
    ], None),
]
FIX_V105 = [
    '手持ちの画面で持ち物を入れかえると、窓の色と持ち物のアイコンがこわれる',
    'バトルでコンピューターが相手の とくせいを調べるときに、赤い画面で止まる',
    'サトシゲッコウガが「きずなへんげ」でサトシゲッコウガにならない',
    'あいぼうのピカチュウ・イーブイが進化できない（ブイズ・ライチュウ・アローラライチュウに進化できるように）',
    '道具のランダマイザーを使うと、いあいぎりの木から「まき」が出ない',
]


def bug_box(ex_patch, ex_crc):
    red = '#d00'
    o = ['<div style="border:2px solid %s;border-radius:6px;padding:10px 14px;margin:1.2em 0;background:#fff;">' % red,
         '<div style="font-weight:bold;font-size:1.1em;color:%s;">バグ報告をする前に確認してください</div>' % red,
         '<p style="line-height:1.9;margin:6px 0 4px;">次のどれかに当てはまるときは、パッチの不具合ではないことがあります。'
         '<br />報告の前に確認してください。</p>']
    items = [
        '<b>パッチを当てた後のROMのCRC32が合っているか</b>（この記事の下の方にある「パッチ後のROMの確認用の値」と比べてください。'
        '<br />ちがうときは、元のROMか当て方がまちがっています）',
        '<b>チートを使っていないか</b>（チートコード・改造コードを使うと、絵や動きがおかしくなったり、フリーズしたりすることがあります）',
        '<b>古いパッチで作ったエミュレーターの途中セーブ（ステートセーブ）を使っていないか</b>（ふつうのセーブ「レポート」はそのまま使えます）',
        '<b>「レポートが こわれているので けされました」と出る（RetroArch など）</b>：RetroArch は、セーブデータを数秒おき'
        '（ふつうは10秒ごと）にファイルへ書き出します。<br />「レポートを かきこみました」の直後にアプリを終了すると、'
        '書きかけのレポートが残って壊れることがあります。<br />終わるときは、レポートのあと<b>10秒以上待つ</b>か、'
        'クイックメニューの<b>「コンテンツを閉じる」</b>で閉じてから終了してください。<br />壊れても、一つ前のレポートは読み込めます。',
        '<b>32MBのROMに対応していないエミュレーターを使っていないか</b>：このパッチを当てたROMは<b>32MB</b>です'
        '（ふつうのゲームボーイアドバンスのROMは16MBまで）。<br />16MBまでしか読めないエミュレーターや、古い中華エミュレーター機では、'
        '<b>起動してすぐ、またはゲームの途中で、変な音が出てフリーズ</b>します。<br />パソコンは mGBA、Android は Pizza Boy GBA・'
        'Lemuroid・RetroArch の mGBA コア、iPhone は Delta など、32MBのROMに対応したエミュレーターで遊んでください'
        '（セーブデータはそのまま使えます）。',
        '<b>My Boy! を使っていないか</b>：Android のエミュレーター「My Boy!」では、パッチもROMも正しくても、'
        'ゲームの途中でフリーズしたり、タイトル画面に戻されたりすることがあります（ほかのエミュレーターでは起きません）。'
        '<br />My Boy! のくせによるもので、パッチの側では直せません。<br />Android では Pizza Boy GBA か Lemuroid'
        '（どちらも Google Play で無料）、または RetroArch の mGBA コアで遊んでください。<br />セーブデータは、My Boy! で'
        'ROMと同じフォルダにある、ROMと同じ名前の「.sav」ファイルを、新しいエミュレーターのROMと同じフォルダに置けば、'
        'そのまま続きから遊べます（.sav の名前はROMと同じにしてください）。',
        '<b>おすすめのエミュレーターで遊んでいるか</b>：Android 用のエミュレーターは、以下のものがおすすめです。<br />' + a(EMU),
        '<b>古い中華エミュレーター機や、エミュレーターそのものの不具合</b>のときは、パッチでは直せないことがあります。'
        '<br />その場合でも、<b>セーブデータ</b>をいっしょに送ってもらえれば対応できるかもしれません。',
    ]
    o.append(ul(items, 'line-height:1.9;margin:0 0 8px;'))
    o.append('<p style="line-height:1.9;margin:0 0 8px;">セーブデータを送るときは、%s（%s）にアップロードして、'
             'そのリンクを送ってください。</p>' % (a(GIGAFILE, 'ギガファイル便', color=red), GIGAFILE))
    o.append('<div style="font-weight:bold;font-size:1.1em;color:%s;">バグ報告をするときの注意</div>' % red)
    o.append('<p style="line-height:1.9;margin:6px 0 4px;">報告は、<b>次のテンプレートのとおりに</b>書いてください。'
             '<br />足りないところがあると、原因を調べられないことがあります。</p>')
    tpl = ['【パッチのファイル名】', '（例：%s）' % esc(ex_patch), '【パッチを当てた後のROMのCRC32】', '（例：%s）' % ex_crc,
           '【使っている端末とエミュレーター】',
           '（例：パソコン（Windows）・mGBA／Android・Pizza Boy GBA／iPhone・Delta／中華エミュレーター機（機種名））',
           '【バグの詳しい内容】', '（どこで・何をしたら・どうなったか）', '【画像】', '（バグが出ている画面の写真やスクリーンショット）',
           '【セーブデータ（あれば）】', '（ギガファイル便にアップロードしたリンク）']
    o.append('<div style="font-family:monospace;font-size:14px;background:#fff4f4;border:1px solid #f2b0b0;border-radius:4px;'
             'padding:8px 10px;line-height:1.8;">%s</div>' % br(tpl))
    o.append('</div>')
    return '\n'.join(o)


def build(rom):
    data = open(rom, 'rb').read()
    rom_crc = '%08X' % (zlib.crc32(data) & 0xFFFFFFFF)
    assert len(data) == 32 << 20, len(data)
    o = ['<div style="max-width:720px;margin:0 auto;">']
    # 見出しの 画像（いちばん 上）
    o.append('<div style="text-align:center;margin:1.2em 0;">\n<img src="data:image/png;base64,%s" alt="%s" '
             'style="width:100%%;max-width:720px;height:auto;border:0;" />\n'
             '<div style="font-size:85%%;color:#666;margin-top:4px;">%s</div>\n</div>'
             % (png_b64(banner_image()), NAME, NAME))
    o.append(p(*INTRO))
    o.append(bug_box(PATCHES[0][0], rom_crc))

    # ---- このパッチの特徴
    o.append(h2('このパッチの特徴'))
    o.append(h3('1. タイトル画面'))
    o.append(p('タイトル画面の「Pokémon」のロゴを、『ファイアレッド』と同じ「<b>ポケットモンスター</b>」のロゴにしました。',
               '太い字の、黄色からだいだいへ変わる色で、まわりは こい ちゃ色・白・あい色と青の ふちです。',
               '「<b>JOURNEY</b>」の文字や光、イーブイとピカチュウは そのままです。',
               'ゲームの中の版の表示（タイトル画面・殿堂入り）は出しません。'))
    o.append(figure(('title',), ('タイトル画面',)))

    o.append(h3('2. Pokémon Journey の機能'))
    o.append(p('もとになった「Pokémon Journey」の機能と、Journey v1.0.5 で増えた機能は、このパッチでも そのまま使えます。',
               'ここに まとめて紹介します。'))
    body = [p('「Pokémon Journey」は、strey さんが作った『ファイアレッド』の改造で、カントーを自由に旅できるオープンワールドの'
              'ポケモンです。')]
    for t, items in JOURNEY:
        body.append(bold_label(t)); body.append(ul(items))
    for names, caps in JOURNEY_FIGS:
        body.append(figure(names, caps))
    o.append(infobox('■ もとの Pokémon Journey の機能', '\n'.join(body)))
    body = [p('もとにした v1.0.4 のあとに出た v1.0.5 の機能も、全部入れました。')]
    for t, items in V105:
        body.append(bold_label(t)); body.append(ul(items))
    for names, caps in V105_FIGS:
        body.append(figure(names, caps))
    o.append(infobox('■ Journey v1.0.5 の機能（全部入れました）', '\n'.join(body)))

    o.append('<p style="line-height:1.9;"><b>ここからが、追加した機能です。</b></p>')
    for t, items, figs in ADDED:
        o.append(box(t, ul(items) + ''.join('\n' + figure(n, c) for n, c in figs)))

    # ---- もとの バグ
    o.append(h2('もとのロムのバグを直した内容'))
    o.append(p('もとの Journey（と、そのもとになったプログラム）にあったバグを直しました。'))
    for i, (t, ps, fig) in enumerate(FIXES, 1):
        o.append(h3('%d. %s' % (i, t)))
        o.append(p(*ps))
        if fig:
            o.append(figure(*fig))
    o.append(h3('%d. Journey v1.0.5 で直ったバグ' % (len(FIXES) + 1)))
    o.append(p('Journey v1.0.5 で直った次のバグも、同じように直してあります。'))
    o.append(ul(FIX_V105))

    # ---- 遊び方
    o.append(h2('遊び方（パッチの当て方）'))
    o.append(h3('1. パッチをダウンロードする'))
    o.append(ul([a(GITHUB, 'GitHub'), a(GDRIVE, 'Google ドライブ')]))
    o.append(p('「%s.zip」を展開すると、次のようにパッチが入っています。' % ZIP_NAME))
    o.append('<pre style="font-size:13px;line-height:1.7;background:%s;border:1px solid %s;border-radius:4px;padding:8px 10px;'
             'white-space:pre-wrap;">%s/\n├ %s\n└ %s</pre>' % (C_BG, C_LINE, ZIP_NAME, PATCHES[0][0], PATCHES[1][0]))
    o.append(p('パッチは2つあります。<br />吸い出したROMが『ファイアレッド』の<b>初期版</b>か<b>後期版</b>かで、合うほうを使ってください'
               '（どちらに当てても同じゲームになります）。'))
    o.append(h3('2. ゲームをバックアップ（吸い出し）する'))
    o.append(p('手持ちの『ポケットモンスター ファイアレッド』のカートリッジから、ROMをパソコンに吸い出します。',
               'ゲームのバックアップ方法は下のリンク', a(BACKUP)))
    o.append(h3('3. ROMをCRC32で確かめる'))
    o.append(p('吸い出したROMのCRC32を調べて、下の表と見くらべてください。',
               '調べ方はこちら：' + a(ROMCHECK, 'CRC32の確認方法（ROM Checker）')))
    o.append(table(['ソフト', '元のROMのCRC32', '使うパッチ'],
                   [(esc(rn), '<code>%s</code>' % c, esc(pn)) for pn, rn, c in PATCHES]))
    o.append(p('ファイルサイズは 16,777,216 バイト（16MB）です。', 'パッチを当てると 33,554,432 バイト（32MB）になります。',
               'どちらとも合わないときは、リーフグリーンなど ほかのソフトのROMか、吸い出しに失敗しています（パッチは当てられません）。'))
    o.append(h3('4. UniPatcher でパッチを当てる'))
    o.append(p('パッチを当てるには、<b>UniPatcher</b>（Windows・Android で使えます）を使ってください。',
               'ダウンロードと使い方はこちら：' + a(UNIPATCHER, 'パッチを当てる＆パッチを作成できるソフト「UniPatcher」')))
    o.append(p('このパッチは <b>.bps</b> 形式です。', 'パッチを当てた後のROMが16MBより大きい（32MB）ため、.ips 形式では作れません。',
               '<b>WinIPS では当てられない</b>ので、UniPatcher を使ってください。',
               'iPhone などでは、ブラウザで使える RomPatcher.js でも当てられます：' + a(ROMPATCHER, bold=False)))
    o.append(ol(['吸い出したROMをコピーしておく（元のROMは残しておくと安心です）',
                 'UniPatcher を起動して、吸い出したROMと、その版に合うパッチ（初期版なら「初期版用」、後期版なら「後期版用」の .bps）を選び、'
                 'パッチを当てる（版の合わないパッチはエラーになって当たりません）',
                 'UniPatcher に出るCRC32が、下の「パッチ後のROMの確認用の値」と同じか確かめる']))
    o.append(h3('5. 当てた後のROMを確かめて遊ぶ'))
    o.append(p('当てた後のROMのCRC32が、下の「パッチ後のROMの確認用の値」と同じなら成功です。',
               'ゲームボーイアドバンスのエミュレーターや、フラッシュカートリッジで遊べます。',
               'セーブの種類は <b>128KB のフラッシュ</b>です（エミュレーターはふつう自動で選びます）。',
               'ROMは<b>32MB</b>なので、<b>32MBのROMに対応したエミュレーター</b>（mGBA、Pizza Boy GBA、Lemuroid、RetroArch の mGBA コア、'
               'Delta など）で遊んでください（このパッチは mGBA 0.10.3 で確かめています）。',
               '16MBまでしか対応していないエミュレーターでは、起動してすぐ、またはゲームの途中で変な音が出てフリーズします。',
               'Android の My Boy! はおすすめしません。',
               'パッチもROMも正しくても、ゲームの途中でフリーズしたり、タイトル画面に戻されたりすることがあります。',
               'Pizza Boy GBA・Lemuroid（どちらも Google Play で無料）、または RetroArch の mGBA コアで遊んでください。'))
    o.append(p('Android 用のエミュレーターは、以下のものがおすすめです。', a(EMU)))
    o.append('<div style="border:2px solid %s;border-radius:6px;padding:10px 14px;margin:1.2em 0;background:%s;">'
             '<div style="font-weight:bold;font-size:1.1em;color:%s;">セーブデータについて</div>%s</div>'
             % (C_MAIN, C_BG, C_MAIN, ul([
                 '元の『ファイアレッド』や、もとの「Pokémon Journey」のセーブデータは使えません。<br />「さいしょから」で始めてください。',
                 '元の『ファイアレッド』のセーブデータが入っているときは、念のためコピーして残しておいてください。'],
                 'line-height:1.9;margin:6px 0 0;')))

    # ---- 確認用の 値
    o.append(h2('パッチ後のROMの確認用の値'))
    o.append(table(['パッチ', 'パッチ後のROMのCRC32'], [(esc(pn), '<code>%s</code>' % rom_crc) for pn, rn, c in PATCHES]))
    o.append(p('初期版・後期版のどちらに当てても、同じ値になります。'))

    # ---- 更新履歴
    o.append(h2('更新履歴'))
    o.append(ul(['<b>v%s</b>（%s）%s' % (v, d, '：公開' if t is None else '<br />' + t) for v, d, t in HISTORY]))

    # ---- クレジット
    o.append(h2('クレジット・注意事項'))
    o.append(ul([
        '<b>Pokémon Journey</b>：strey さん',
        '<b>pokeemerald-expansion</b>：RHH（Rom Hacking Hideout）のみなさん',
        '<b>pret</b> の pokeemerald（エメラルドの解析）',
        'このパッチは、ROMのデータを含んでいません。<br />遊ぶには、自分で持っているソフトから吸い出したROMが必要です。',
        'ポケットモンスター・ポケモンは、任天堂・クリーチャーズ・ゲームフリークの登録商標です。<br />'
        'このパッチは個人が作った非公式のもので、各社とは関係ありません。',
    ]))
    o.append('</div>')
    out = '\n'.join(o) + '\n'
    bad = [w for w in NG_WORDS if w in out]
    if bad:
        sys.exit('書いては いけない ことばが ある：%s' % bad)
    open(OUT, 'w', encoding='utf-8').write(out)
    print('できた：%s（%d KB、画像 %d まい＋見出し）  パッチを あてた ROM の CRC32 %s'
          % (OUT, len(out.encode()) >> 10, _n_img[0], rom_crc))


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'work', 'journey_jp.gba'))
