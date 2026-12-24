cd /tmp/play104_b
timeout 2400 python3 explore.py c_r13a c_r13 c_r13b - 1 > c_r13.log 2>&1
timeout 900 python3 go.py c_r13b c_r14a 'W' >> c_r13.log 2>&1
timeout 2400 python3 explore.py c_r14a c_r14 c_r14b - 1 >> c_r13.log 2>&1
timeout 900 python3 go.py c_r14b c_r15a 'W' >> c_r13.log 2>&1
python3 /tmp/pb/q.py c_r13b c_r14a c_r14b c_r15a >> c_r13.log 2>&1
