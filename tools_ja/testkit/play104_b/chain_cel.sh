cd /tmp/play104_b
timeout 1500 python3 explore.py r7a r7 r7b "35:33" 1 > r7.log 2>&1
timeout 900 python3 go.py r7b cl0 'W' >> r7.log 2>&1
timeout 5000 python3 explore.py cl0 cl cl1 "$(python3 -c "print(','.join('44:%d'%i for i in range(20)))")" 3 > cl.log 2>&1
