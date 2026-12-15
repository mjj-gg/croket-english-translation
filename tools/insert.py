"""Insert English translations into the Croket ROM.
usage: insert.py rom_in script.json tl_dir rom_out
Translation files: tl_dir/en_*.txt, lines "id|english" ('/' = newline).
"""
import sys, json, glob, struct

MAXW = 36
FREE_START = 0x700000
REPL = {'…': '...', '’': "'", '‘': "'", '“': '"', '”': '"', '—': '-', '–': '-', 'é': 'e', '～': '~'}

def encode(t):
    out = bytearray()
    for c in t:
        c = REPL.get(c, c)
        for ch in c:
            if ch == '\n' or 0x20 <= ord(ch) < 0x7f:
                out += ch.encode('ascii')
            else:
                out += ch.encode('shift_jis')  # keep full-width symbols like ♪
    return bytes(out)

def main(rom_in, script, tldir, rom_out):
    d = bytearray(open(rom_in, 'rb').read())
    S = {s['id']: s for s in json.load(open(script))}
    for s in S.values():  # Japanese text is read from your own ROM, not shipped
        if 'jp' not in s:
            s['jp'] = bytes(d[s['off']:s['off'] + s['len']]).decode('shift_jis', 'replace')
    tl = {}
    for fn in sorted(glob.glob(tldir + '/en_*.txt')):
        for ln in open(fn, encoding='utf-8'):
            ln = ln.rstrip('\n')
            if not ln.strip() or ln.startswith('#'):
                continue
            i, en = ln.split('|', 1)
            tl[int(i)] = en.replace('/', '\n')
    byjp = {}
    for i, en in tl.items():
        byjp.setdefault(S[i]['jp'], en)
    for i, s in S.items():
        if i not in tl and s['jp'] in byjp:
            tl[i] = byjp[s['jp']]
    free = FREE_START
    assert all(b in (0, 0xff) for b in d[FREE_START:])
    warn = []; moved = 0
    for i, en in sorted(tl.items()):
        s = S[i]
        b = encode(en)
        jl = s['jp'].split('\n'); el = en.split('\n')
        if len(jl) != len(el):
            warn.append(f'{i}: line count {len(el)} != {len(jl)}')
        for l in b.split(b'\n'):
            if len(l) > MAXW:
                warn.append(f'{i}: line too wide ({len(l)}): {l!r}')
        if len(b) <= s['len']:
            o = s['off']
            d[o:o + s['len']] = b + b'\0' * (s['len'] - len(b))
        else:
            o = free
            d[o:o + len(b) + 1] = b + b'\0'
            free = (o + len(b) + 1 + 3) & ~3
            for p in s['ptrs']:
                struct.pack_into('<I', d, p, 0x08000000 + o)
            moved += 1
    assert free < 0x800000
    open(rom_out, 'wb').write(d)
    print(f'inserted {len(tl)}/{len(S)} strings, {moved} relocated, free used to {hex(free)}')
    for w in warn:
        print('WARN', w)

if __name__ == '__main__':
    main(*sys.argv[1:])
