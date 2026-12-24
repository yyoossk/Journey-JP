import sys; sys.path.insert(0,'/tmp/gt'); from one import *
rom=sys.argv[1]; st=sys.argv[2]; out=sys.argv[3]
o=One(rom, st, '/tmp/gt/re')
L0=o.rd(o.sb1()+4,2)
print(o.walkto((14,20)), o.pos())
o.g.hold('down'); o.g.run(60); o.g.hold('none'); o.g.run(120)
print('out', o.rd(o.sb1()+4,2).hex(), o.pos())
o.g.hold('up'); o.g.run(40); o.g.hold('none'); o.g.run(150)
print('in', o.rd(o.sb1()+4,2).hex(), o.pos(), L0.hex())
o.snap('in')
o.g.save_state(out)
