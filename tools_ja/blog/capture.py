"""ブログ用の 画面を いまの ROM で とりなおして tools_ja/blog/img/ に 入れる（make_blog.py が 使う 画面）。
  python3 tools_ja/blog/capture.py [名前 …]   （名前を わたすと その 画面だけ）
  - ROM は BLOG_ROM（初期値 work/journey_jp.gba。ふつうに python3 tools_ja/build.py で 組んだ もの）
  - ステートは 作業の ときの もの（work/scratch/final_d/ss・work/scratch/kita/ss・work/scratch/kite/ss・work/scratch/fixb/st）。トロフィーの 帯が 出ない
    ように home を 1200 フレーム うごかした ものを work/scratch/blogcap/home_clean.ss に 作って 使う
  - kit_e（マスターボール・伝説・チケット・わざマシン）は testkit/kit_e の t45_buy・t47_mewtwo・t51_mystic・t51_ferry・
    t52_tm を FF_DIR=work/scratch/blogcap/ke で うごかした 画面を つかう（下の KE）。そだてやは testkit/daycare/r5t.py
  画面は 240×160 の まま 入れる（2 倍に するのは make_blog.py）。BLOG_NOCOPY=1 なら img/ に 入れない（BLOG_SHOTS に のこす だけ）
"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import os, sys, struct, shutil, subprocess, multiprocessing as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cap
F = cap.F
TK = os.path.join(HERE, '..', 'testkit')
IMG = os.path.join(HERE, 'img')
W = f'{JJP_SCR}/blogcap'
SH = cap.SH
HOME = W + '/home_clean.ss'


def M(st, tag):
    m = cap.M(st, tag); m.run(10); return m


def seq(m, tag, ks):
    """'.' で 画面（tag_00, tag_01 …）、ほかは f.py の M.keys の キー"""
    n = 0
    for k in ks.split():
        if k == '.':
            m.snap('%s_%02d' % (tag, n)); n += 1
        else:
            m.keys(k)


def home_clean():
    m = cap.M('home', 'hc'); m.run(1200 * 4); m.g.save_state(HOME); m.close()


def title():
    g = cap.GBA(cap.ROM, sav=W + '/sav/title.sav')
    for i in range(5): g.run(150)
    g.shot(SH + '/title.png'); g.close()


def startmenu():
    for i, (name, extra) in enumerate([('startmenu', ''), ('fly', ' D W30 D W30 D W30 A W400'),
                                       ('radar', ' D W30 D W30 D W30 D W30 A W400'),
                                       ('trophy', ' D W30 D W30 D W30 D W30 D W30 A W200')]):
        m = M(HOME, name); m.keys('S W60' + extra); m.snap(name); m.close()
    m = M(HOME, 'summary'); m.keys('S W60 E W120'); m.snap('summary'); m.close()


def options():
    m = M(HOME, 'wildoff'); m.keys('S W40 U W20 A W90' + ' D W8' * 7 + ' W10 R W20 R W20'); m.snap('wildoff'); m.close()
    m = M(HOME, 'nick'); m.keys('S W40 U W20 A W90' + ' D W8' * 15 + ' W10 R W20'); m.snap('nick'); m.close()
    m = M(f'{JJP_SCR}/final_d/ss/ngm0_jp.ss', 'shiny'); m.keys('W20' + ' R W20' * 5); m.snap('shiny'); m.close()
    m = M(f'{JJP_SCR}/final_d/ss/ng1_jp.ss', 'rule'); m.run(20); m.snap('rule_stat'); m.close()
    m = M(f'{JJP_SCR}/final_d/ss/map_mm1_jp.ss', 'ow'); m.run(1500); m.snap('ow_wild'); m.close()


def party():
    m = M(HOME, 'lr'); m.keys('Lb W90'); m.snap('lr_l'); m.close()
    m = M(HOME, 'bag')
    for it, q in ((28, 10), (29, 5), (32, 3), (33, 4), (102, 3), (120, 2), (135, 1), (114, 5)): m.additem(it, q)
    m.keys('Rb W120'); m.snap('lr_r'); m.close()
    m = M(HOME, 'box'); m.keys('Lb W90 Rb W200 U W30 L W60'); m.snap('box21'); m.close()
    m = M(HOME, 'fg'); m.keys('Lb W90 A W40 U W20 U W20'); m.snap('forget_menu'); m.keys('A W90 W60 A W40'); m.snap('forget_yes'); m.close()
    m = M(HOME, 'rp'); m.additem(1014, 1); m.keys('Rb W120 L W60'); m.snap('repel_bag'); m.keys('A W40 A W60 W60'); m.snap('repel_on'); m.close()
    m = M(HOME, 'run'); m.g.hold('b,right'); m.run(26); m.snap('run'); m.g.hold('none'); m.close()


def battle():
    m = M(HOME, 'hp'); m.wild(19, 30); m.run(300); m.keys('W100 A W60 A W60 A W30 W60 W60 W60'); m.snap('hp'); m.close()
    m = M(HOME, 'hpd'); m.wild(19, 30, 16, 32); m.run(300); m.keys('W100 A W60 W100'); m.snap('hp_double'); m.close()
    m = M(f'{JJP_SCR}/kita/ss/bat0_jp.ss', 'bat'); m.keys('A W60 A W60 A W60 A W60 A W60 A W60 W30'); m.snap('learn_no'); m.close()
    m = M(f'{JJP_SCR}/kita/ss/evoyn_jp.ss', 'evo'); m.g.press('up', 4, 16); m.run(10); m.g.press('a+b', 4, 0); m.run(160)
    m.snap('evo_ab'); m.close()


def places():
    m = M(HOME, 'bt'); F.setteam(m); m.setflag(0x82C)
    m.warp(37, 5, 38, 45, wait=200); m.keys('HL3 W20 A W60'); m.snap('tower_boat')
    m.keys('A W60 A W40 A W80 W600'); m.warp(31, 0, 11, 8, wait=120)
    m.keys('HU3 W20 A W60 A W60 A W60 A W60'); m.snap('tower_desk'); m.close()
    m = M(HOME, 'ms')
    for slot, (sp, mv, it) in enumerate([(63, [94, 85, 0, 0], 0)] + F.TEAM[:3]):
        b = F.mkmon(m, 'jp', slot, sp, mv, it, lvl=40)
        for i in range(0, 100, 4): m.g.w32(F.V['jp']['party'] + 100 * slot + i, struct.unpack_from('<I', b, i)[0])
    m.g.w8(F.V['jp']['count'], 4); m.setflag(0x82C)
    m.warp(37, 1, 7, 31, wait=200); m.keys('HL3 W20 A W60'); m.snap('master'); m.close()
    m = M(f'{JJP_SCR}/final_d/ss/home2_jp.ss', 'fos'); m.run(10); m.warp(46, 4, 12, 4); m.keys('B B'); m.additem(165)
    m.g.press('up', 3, 10); m.run(10); m.keys('A W30 A W30 A W30 A W30')
    m.run(800); m.snap('fossil'); m.close()   # トロフィー「グレンの いぶつ」の 帯が きえるまで まつ（文は A を まって のこる）
    # つり：マサラタウンの いけの まえ（8,16）で 下を むいて StartFishing(すごいつりざお)
    m = M(HOME, 'fish'); m.warp(37, 0, 8, 16, wait=200); g = m.g
    b18 = g.r8(F.V['jp']['obj'] + 0x18); g.w8(F.V['jp']['obj'] + 0x18, (b18 & 0xF0) | 1)
    m.setvar(0x40FC, (m.getvar('jp', 0x40FC) & ~3) | 1)
    stub = struct.pack('<HHHHI', 0x2002, 0x4B01, 0x4718, 0x46C0, 0x0816F4B9)
    for i, b in enumerate(stub): g.w8(0x0203FF00 + i, b)
    m.script(b'\x23' + struct.pack('<I', 0x0203FF01), press=False)
    g.run(180); g.press('a', 6, 20); g.run(60); m.snap('fish'); m.close()   # さおを たらして まってから A（「ポケモンが かかった！」の 文が 出きった ところ）


KE = {'masterball': 'mb_buy_001', 'legend_gone': 'mt_003', 'legend_back': 'mt_004', 'ticket': 'mys_006',
      'navel': 'ferry_navel_006', 'tm_all': 'tm_clear_phys_001'}


def kit_e():
    d = W + '/ke'
    for s in ('ss', 'shots', 'sav'): os.makedirs('%s/%s' % (d, s), exist_ok=True)
    for f in os.listdir(f'{JJP_SCR}/kite/ss'): shutil.copy(f'{JJP_SCR}/kite/ss/' + f, '%s/ss/%s' % (d, f))
    env = dict(os.environ, JP_ROM=cap.ROM, FF_DIR=d)
    ps = [subprocess.Popen(['python3', s], cwd=TK + '/kit_e', env=dict(env, **x))
          for s, x in (('t45_buy.py', {}), ('t47_mewtwo.py', {}), ('t51_mystic.py', {}),
                       ('t51_ferry.py', {'WHICH': 'navel'}), ('t52_tm.py', {}))]
    for p in ps: p.wait()
    for k, v in KE.items(): shutil.copy('%s/shots/%s_ke.png' % (d, v), '%s/%s.png' % (SH, k))


def daycare():
    os.makedirs(f'{JJP_SCR}/dcfix', exist_ok=True)
    subprocess.run(['python3', TK + '/daycare/r5t.py', cap.ROM, f'{JJP_SCR}/fixb/st/dcfix_r5dep.jp.ss', 'blogdc', '20000', '560',
                    'AAAA'], check=True)
    shutil.copy(f'{JJP_SCR}/dcfix/blogdc_01.png', SH + '/daycare_fix.png')
    shutil.copy(f'{JJP_SCR}/dcfix/blogdc_03.png', SH + '/daycare_now.png')


def status():
    """じょうたいの しるし：たたかいの わく（こちら どく・あいて まひ）と、てもちの 画面（5 ひき べつべつ）"""
    m = M(HOME, 'st'); g = m.g; party = F.V['jp']['party']
    m.script(b'\xb6' + struct.pack('<HBHHBH', 19, 5, 0, 0, 0, 0), press=True)
    m.run(60); m.keys('B W30 B W30')
    for i, st in enumerate((0x08, 0x40, 0x07, 0x20, 0x10)):
        g.w32(party + 100 * i + 0x50, st)
    g.w32(0x02036388 + 0x50, 0x40)
    m.script(b'\xb7', press=True)
    m.run(300); m.keys('B W400'); m.snap('status_battle'); m.close()
    m = M(HOME, 'stp'); g = m.g          # てもちの 画面（フィールドで L）
    for i, st in enumerate((0x08, 0x40, 0x07, 0x20, 0x10)):
        g.w32(party + 100 * i + 0x50, st)
    m.keys('Lb W120'); m.snap('status_party'); m.close()


def camp():
    """キャンプ（作業の ときの ステート camp1・campmenu）"""
    for st in ('camp1', 'campmenu'):
        m = M(f'{JJP_SCR}/final_d/ss/%s_jp.ss' % st, st); m.run(20); m.snap(st); m.close()


JOBS = [title, startmenu, options, party, battle, places, kit_e, daycare, status, camp]

if __name__ == '__main__':
    os.makedirs(W + '/sav', exist_ok=True)
    if not os.path.exists(HOME):
        home_clean()
    want = sys.argv[1:]
    ps = [mp.Process(target=j) for j in JOBS if not want or j.__name__ in want]
    for p in ps: p.start()
    for p in ps: p.join()
    n = 0
    for f in ([] if os.environ.get('BLOG_NOCOPY') else sorted(os.listdir(IMG))):
        s = os.path.join(SH, f)
        if os.path.exists(s) and os.path.getmtime(s) > os.path.getmtime(os.path.join(IMG, f)):
            shutil.copy(s, os.path.join(IMG, f)); n += 1
    print('img/ に 入れた 画面：%d まい（画面を 見て たしかめてから make_blog.py を うごかす）' % n)
