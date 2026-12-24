cd /tmp/play104_b
timeout 2400 python3 explore.py c_lv0r c_lvh c_lv1 "$(python3 -c "print(','.join(['42:%d'%i for i in range(10)]))")" 1 > c_lvh.log 2>&1
timeout 900 python3 go.py c_lv1 c_r12a 'S' > c_r12.log 2>&1
timeout 2400 python3 explore.py c_r12a c_r12 c_r12b - 1 >> c_r12.log 2>&1
python3 /tmp/pb/q.py c_r12b >> c_r12.log 2>&1
