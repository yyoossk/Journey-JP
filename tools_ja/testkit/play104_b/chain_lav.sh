cd /tmp/play104_b
timeout 900 python3 go.py sf1 r8a 'w:62,27 w:11,5' > r8.log 2>&1
timeout 1500 python3 explore.py r8a r8 r8b "54:0" 1 >> r8.log 2>&1
timeout 900 python3 go.py r8b lv0 'E' >> r8.log 2>&1
timeout 5000 python3 explore.py lv0 lv lv1 "$(python3 -c "print(','.join(['42:%d'%i for i in range(6)]+['35:%d'%i for i in range(88,95)]))")" 8 > lv.log 2>&1
