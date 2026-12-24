#!/bin/sh
# kit_a だけを入れた ROM（/tmp/kita.gba）と 入れない ROM（/tmp/kita_base.gba）を 同時に つくる
cd /home/claude/Journey-JP
O="kit_b,kit_c,kit_d,kit_e,kit_f"
(JP_SKIP=kit_a,$O JP_OUT=/tmp/kita_base.gba python3 tools_ja/build.py > /tmp/kita/base.log 2>&1; echo base $?) &
(JP_SKIP=$O JP_OUT=/tmp/kita.gba python3 tools_ja/build.py > /tmp/kita/build.log 2>&1; echo feat $?)
wait
grep "kit_a\|できた\|Error\|Traceback" /tmp/kita/build.log /tmp/kita/base.log
