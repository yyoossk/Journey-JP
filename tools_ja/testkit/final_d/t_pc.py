from f import *
PC={'jp':0x83E9E2E,'e5':0x844D547}
m=M('home',('jp','e5'),'pc')
m.run(300)
# custom script per version
import f as F
for t in m.vers:
    sub=M.__new__(M); sub.G={t:m.G[t]}; sub.vers=(t,); sub.n=m.n; sub.rows=[]; sub.tag='pc'
    sub.script(b'\x04'+struct.pack('<I',PC[t]),press=True)
m.run(200); m.keys('.')
for k in 'A . A . A . D . A . A . U . A . D . D . A . A . B .'.split():
    m.keys(k if k=='.' else k+' W60')
m.save('pc1')
m.flush('pc',2)
