import sys
a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
assert len(a)==len(b)
out=bytearray(b'PATCH'); i=0; n=len(a)
while i<n:
    if a[i]==b[i]: i+=1; continue
    j=i
    while j<n and j-i<0xFFFF and (b[j]!=a[j] or (j+1<n and b[j+1]!=a[j+1])): j+=1
    off=i
    if off==0x454f46: off-=1  # avoid 'EOF' marker
    chunk=b[off:j]
    out+=off.to_bytes(3,'big')+len(chunk).to_bytes(2,'big')+chunk
    i=j
out+=b'EOF'
open(sys.argv[3],'wb').write(out); print(len(out))
