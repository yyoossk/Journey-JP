cd /tmp/final_c/lib
for a in "$@"; do set -- $(echo $a | tr ':' ' '); python3 sweep.py $1 $2 $3 -1 -1 > ../log/sw_$1.log 2>&1; done
