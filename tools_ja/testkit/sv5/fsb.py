from boot import *
g=boot('/tmp/sv5/full.gba','/tmp/sv5/fs.sav','z')
for i in range(15): g.press('B'); g.run(40)
g.shot('/tmp/sv5/fs3.png'); g.save_state('/tmp/sv5/fs3.ss'); g.close()
