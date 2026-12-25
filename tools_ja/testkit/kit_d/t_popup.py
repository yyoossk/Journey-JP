"""#27：あいての とくせいの 帯（いかく）が 出るときに わくと かさならないか（シングル・ダブル）。
  KD_ROM=… python3 t_popup.py [jp|base]"""
import os as _jo  # 作業用の環境の場所（tools_ja/testkit/README.md。環境変数でかえられる）
JJP_ROOT = _jo.environ.get('JJP_ROOT') or _jo.path.normpath(_jo.path.join(_jo.path.dirname(_jo.path.abspath(__file__)), '../../..'))
JJP_TK, JJP_EXT, JJP_SCR = JJP_ROOT + '/tools_ja/testkit', _jo.environ.get('JJP_EXT') or JJP_ROOT + '/ext', _jo.environ.get('JJP_SCR') or JJP_ROOT + '/work/scratch'
JJP_ROM = _jo.environ.get('JJP_ROM') or JJP_ROOT + '/work/journey_jp.gba'  # いまの 日本語版
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
t = sys.argv[1] if len(sys.argv) > 1 else 'jp'
shots = []
for args in ((130, 30), (130, 30, 130, 30)):
    m = lib.M('home', vers=(t,), tag='pp_%s_%d' % (t, len(args)))
    m.run(400); m.wild(*args); m.run(200)
    for i in range(40):
        m.keys('A') if i % 8 == 7 else m.run(20)
        if i % 2 == 0: shots += m.shot()
    m.close()
lib.sheet(shots, f'{JJP_SCR}/kd/shots/pp_%s_sheet.png' % t, cols=8)
