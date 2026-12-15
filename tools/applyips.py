import sys
d=bytearray(open(sys.argv[1],'rb').read()); p=open(sys.argv[2],'rb').read()
assert p[:5]==b'PATCH'; i=5
while p[i:i+3]!=b'EOF':
    o=int.from_bytes(p[i:i+3],'big'); n=int.from_bytes(p[i+3:i+5],'big'); i+=5
    if n==0:
        r=int.from_bytes(p[i:i+2],'big'); d[o:o+r]=p[i+2:i+3]*r; i+=3
    else: d[o:o+n]=p[i:i+n]; i+=n
open(sys.argv[3],'wb').write(d)
