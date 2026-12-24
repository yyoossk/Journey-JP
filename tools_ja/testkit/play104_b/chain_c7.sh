cd /tmp/play104_b
timeout 900 python3 tc.py c1 c_r11a 37 29 2 15 > c_r11.log 2>&1
python3 setflag.py c_r11a c_r11t "$(cat /tmp/pb/tflags.txt)" >> c_r11.log 2>&1
python3 setvar.py c_r11t c_r11u 4020=2000 >> c_r11.log 2>&1
timeout 3000 python3 explore.py c_r11u c_r11 c_r11b "35:36,35:37,35:38,56:0,56:1" 3 >> c_r11.log 2>&1
