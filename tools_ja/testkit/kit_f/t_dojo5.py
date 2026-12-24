from k import *
m = M('dojo_inbattle', ('base',), 'dojo5')
for s in range(3):
    b = m.rd('base', 0x02036130 + 600 + 100 * s, 100)
    print(s, 'lvl', b[0x54], 'pers %08X' % struct.unpack_from('<I', b, 0)[0])
