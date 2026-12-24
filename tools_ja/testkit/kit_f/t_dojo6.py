from k import *
m = M('dojo_ac', ('base',), 'dojo6')
g = m.G['base']
g.watch(0x020363DC, 0x020363DD)
m.script(b'\x25' + struct.pack('<H', 0x2AD) + b'\x27')
m.run(400)
g.wlog('/tmp/kitf/wlog.txt')
print(open('/tmp/kitf/wlog.txt').read()[:2000])
