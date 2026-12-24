#!/bin/sh
# /tmp/final_c/ss・/tmp/final_d/ss の ステート（_jp・_e5）を /tmp/kitb/ss の _kb・_jb・_e5 に 写す
#   sh stcopy.sh 名前 [名前…]
mkdir -p /tmp/kitb/ss /tmp/kitb/shots /tmp/kitb/sav
for n in "$@"; do
  for d in /tmp/final_d/ss /tmp/final_c/ss /tmp/final_f/ss; do
    if [ -f $d/${n}_jp.ss ]; then
      cp $d/${n}_jp.ss /tmp/kitb/ss/${n}_kb.ss; cp $d/${n}_jp.ss /tmp/kitb/ss/${n}_jb.ss
      [ -f $d/${n}_e5.ss ] && cp $d/${n}_e5.ss /tmp/kitb/ss/${n}_e5.ss
      echo "$n <- $d"; break
    fi
  done
done
