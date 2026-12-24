cd /tmp/play104_b
timeout 900 python3 go.py c_fu2 c_r18a 'W' > c_r18.log 2>&1
timeout 2400 python3 explore.py c_r18a c_r18 c_r18b - 1 >> c_r18.log 2>&1
python3 /tmp/pb/q.py c_r18a c_r18b >> c_r18.log 2>&1
