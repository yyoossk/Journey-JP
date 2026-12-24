import sys, struct
d = open(sys.argv[1], 'rb').read()
tg = [int(x, 16) for x in sys.argv[2:]]
for at in range(0, 0x1000000, 2):
    h1, h2 = struct.unpack_from('<HH', d, at)
    if h1 >> 11 != 0b11110 or h2 >> 11 != 0b11111: continue
    off = ((h1 & 0x7FF) << 12) | ((h2 & 0x7FF) << 1)
    if off & 0x400000: off -= 0x800000
    t = at + 4 + off
    if t in tg: print(hex(t), hex(at))
