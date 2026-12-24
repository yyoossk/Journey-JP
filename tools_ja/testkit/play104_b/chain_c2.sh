cd /tmp/play104_b
while pgrep -f "explore.py c_lv0r" > /dev/null; do sleep 10; done
timeout 900 python3 go.py c_lv1 c_r12a 'S' > c_r12.log 2>&1
timeout 2400 python3 explore.py c_r12a c_r12 c_r12b - 1 >> c_r12.log 2>&1
timeout 900 python3 go.py c_r12b c_r13a 'S' >> c_r12.log 2>&1
python3 /tmp/pb/q.py c_r12b c_r13a >> c_r12.log 2>&1
