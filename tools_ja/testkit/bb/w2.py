exec(open('w.py').read().split("for s in ['Stat'")[0])
for f in range(16):
    try: print(f, W(f,'どりょくち'), W(f,'のうりょく'), W(f,'ABC',False))
    except Exception as e: print(f,e)
