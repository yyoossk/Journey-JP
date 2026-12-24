import sys,struct; sys.path.insert(0,'/tmp/final_a/lib'); from fa import *
from team import *
e=G('en','intro3'); print(e.rd(0x2005550,0x18).hex())
d=team_bytes()
give(e,0x2005568,0x2005554,d); e.st('team')
e.pk('start',1,60); e.sh('tm_start'); e.pk('down',1,30); e.pk('a',1,90); e.sh('tm_party')
