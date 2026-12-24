#!/bin/sh
# ステートごとに 新しい ROM（あきを見張る）と くらべる ROM を動かす（2 本ずつ並列）
cat /tmp/sp/states2.txt | xargs -P 2 -I{} sh -c 'timeout 400 python3 /tmp/sp/rtest2.py /tmp/sp/new4.gba /tmp/sp/free4.txt {} new; timeout 400 python3 /tmp/sp/rtest2.py /tmp/sp/ref4.gba - {} ref' > /tmp/sp/rt/all.out 2>&1
echo DONE >> /tmp/sp/rt/all.out
