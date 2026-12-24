from k import *
m = M('dojo_ac', ('base',), 'dojo7')
g = m.G['base']
m.script(b'\x25' + struct.pack('<H', 0x2AD) + b'\x27', press=False)
for gg in m.G.values(): gg.press('a', 6, 20)
n = g.bp(0x0A1EA970, 40000000, '/tmp/kitf/bp.txt')
print(n); print(open('/tmp/kitf/bp.txt').read()[:3000])
