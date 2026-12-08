"""ROM の一部を Thumb で逆アセンブルする: python3 disasm.py rom 開始(16進) 長さ(16進)"""
import sys, subprocess, tempfile, os
rom, a, n = sys.argv[1], int(sys.argv[2], 16), int(sys.argv[3], 16)
d = open(rom, 'rb').read()[a:a + n]
with tempfile.TemporaryDirectory() as t:
    b, o = os.path.join(t, 'a.bin'), os.path.join(t, 'a.o')
    open(b, 'wb').write(d)
    subprocess.run(['llvm-objcopy', '-I', 'binary', '-O', 'elf32-littlearm',
                    b, o], check=True)
    out = subprocess.run(['llvm-objdump', '-D', '--triple=thumbv4t-none-eabi', '--print-imm-hex', '-j', '.data',
                          '--adjust-vma=0x%X' % (0x08000000 + a), o], capture_output=True, text=True).stdout
import re
print('\n'.join(l for l in out.split('\n') if re.match(r'\s*[0-9a-f]+:', l)))
