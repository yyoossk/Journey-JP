import sys,struct
d=open(sys.argv[1],'rb').read()
for a in sys.argv[2:]:
    a=int(a,16)
    print(hex(a), hex(struct.unpack_from('<I',d,a)[0]))
