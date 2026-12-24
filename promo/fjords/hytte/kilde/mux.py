import struct,json,hashlib,os,subprocess
def boxes(b,o=0,e=None):
    e=len(b) if e is None else e; r=[]
    while o<e:
        n,t=struct.unpack('>I4s',b[o:o+8]); h=8
        if n==1: n=struct.unpack('>Q',b[o+8:o+16])[0]; h=16
        r.append((t,o,n,h)); o+=n
    return r
def top(fn):
    f=open(fn,'rb'); p=0; S=os.path.getsize(fn); r={}
    while p<S:
        f.seek(p); n,t=struct.unpack('>I4s',f.read(8)); h=8
        if n==1: n=struct.unpack('>Q',f.read(8))[0]; h=16
        r[t]=(p,n,h); p+=n
    return r
def rd(fn,p,n): f=open(fn,'rb'); f.seek(p); return f.read(n)
O=[l.split('/')[-1][:-6] for l in open('l.txt') if l.strip()]
subprocess.run('ffmpeg -y -v error -f concat -safe 0 -i l.txt -map 0:v -c copy -movflags +faststart v.mp4; ffmpeg -y -v error -i /tmp/cab/a.m4a -c copy -t 3600 -movflags +faststart -f mp4 a.mp4',shell=True,check=True)
tv,ta=top('v.mp4'),top('a.mp4'); vm=rd('v.mp4',*tv[b'moov'][:2]); am=rd('a.mp4',*ta[b'moov'][:2])
vs=tv[b'mdat'][1]-tv[b'mdat'][2]; as_=ta[b'mdat'][1]-ta[b'mdat'][2]
k=vm.find(b'stsz'); cnt=struct.unpack('>I',vm[k+12:k+16])[0]; assert cnt==90000; sz=struct.unpack('>90000I',vm[k+16:k+16+360000]); assert sum(sz)==vs
p0=tv[b'mdat'][0]+tv[b'mdat'][2]; seen={}; O2=[]
for u,n in enumerate(O):
    s_=sum(sz[u*1000:u*1000+1000]); d=rd('v.mp4',p0,s_); p0+=s_; h=hashlib.md5(d).hexdigest()
    if h not in seen: seen[h]=f'v{len(seen):02d}-{n}'; open(f'up/{seen[h]}.bin','wb').write(d)
    O2.append(seen[h])
O=O2; print(len(seen),'unique')
def trak(m): return [m[o:o+n] for t,o,n,h in boxes(m,8) if t==b'trak'][0]
def shift(tr,d):
    tr=bytearray(tr); i=tr.find(b'stco'); assert i>0 and tr.find(b'co64')<0; c=struct.unpack('>I',tr[i+8:i+12])[0]
    for k in range(c): q=i+12+4*k; tr[q:q+4]=struct.pack('>I',struct.unpack('>I',tr[q:q+4])[0]+d)
    return bytes(tr)
mv=[vm[o:o+n] for t,o,n,h in boxes(vm,8) if t==b'mvhd'][0]; mv=mv[:-4]+struct.pack('>I',3)
A=bytearray(trak(am)); i=A.find(b'tkhd'); ver=A[i+4]; q=i+8+(16 if ver else 8); A[q:q+4]=struct.pack('>I',2)
ft=rd('v.mp4',*tv[b'ftyp'][:2]); V=trak(vm); L=8+len(mv)+len(V)+len(A); base=len(ft)+L+8
V=shift(V,base-(tv[b'mdat'][0]+tv[b'mdat'][2])); A=shift(A,base+vs-(ta[b'mdat'][0]+ta[b'mdat'][2]))
hdr=ft+struct.pack('>I4s',L,b'moov')+mv+V+A+struct.pack('>I4s',8+vs+as_,b'mdat')
open('up/hdr.bin','wb').write(hdr); ab=rd('a.mp4',ta[b'mdat'][0]+ta[b'mdat'][2],as_); open('up/audio.bin','wb').write(ab)
json.dump({'order':O,'total':len(hdr)+vs+as_},open('up/plan.json','w'))
f=open('film2.mp4','wb'); f.write(hdr); [f.write(open(f'up/{n}.bin','rb').read()) for n in O]; f.write(ab); f.close(); print(os.path.getsize('film2.mp4'),len(hdr))
