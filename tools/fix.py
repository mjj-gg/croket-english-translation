import sys,glob
# usage: fix.py id 'text'
i,t=sys.argv[1],sys.argv[2]
for fn in glob.glob('translation/en_*.txt'):
    L=open(fn).read().split('\n'); ch=False
    for k,l in enumerate(L):
        if l.split('|',1)[0]==i: L[k]=f'{i}|{t}'; ch=True
    if ch: open(fn,'w').write('\n'.join(L)); print('fixed',fn)
