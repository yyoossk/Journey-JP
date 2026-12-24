import sys
p=sys.argv[1]
s=open(p,encoding='utf-8').read()
L=["    (0xFA7934, 'Size compared to ', 'おおきさくらべ: '),\n",
   "    (0x9BCC3C, 'Search for Pokémon based on\\\\nselected parameters.', 'じょうけんを えらんで\\\\nポケモンを さがします'),\n",
   "    (0x9BCAF8, 'Searching…\\\\nPlease wait.', 'さがしています…\\\\nおまちください'),\n"]
for l in L:
    assert s.count(l)==1,l; s=s.replace(l,'')
o="print('ボックスの名前・たたかいの じょうほうの画面の「+」の直し %d'"
assert s.count(o)==1; s=s.replace(o,"print('たたかいの じょうほうの画面の「+」の直し %d'")
open(p,'w',encoding='utf-8').write(s)
