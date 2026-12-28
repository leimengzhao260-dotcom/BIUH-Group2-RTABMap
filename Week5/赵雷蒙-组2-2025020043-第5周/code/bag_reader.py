import sys, struct, io, bz2, math, collections, json, bisect
I=struct.Struct('<I');D=struct.Struct('<d');F=struct.Struct('<f')
def fields(b):
 d={};i=0
 while i<len(b):
  n=I.unpack_from(b,i)[0];i+=4;k,v=b[i:i+n].split(b'=',1);i+=n;d[k.decode()]=v
 return d
def records(f):
 while x:=f.read(4):
  n=I.unpack(x)[0];h=fields(f.read(n));m=I.unpack(f.read(4))[0];b=f.read(m)
  if len(b)!=m:raise ValueError('truncated')
  yield h,b
def lz4block(b):
 o=bytearray();p=0
 def extra(n):
  nonlocal p
  if n==15:
   while True:
    k=b[p];p+=1;n+=k
    if k!=255:break
  return n
 while p<len(b):
  t=b[p];p+=1;n=extra(t>>4);o.extend(b[p:p+n]);p+=n
  if p>=len(b):break
  offset=int.from_bytes(b[p:p+2],'little');p+=2;n=extra(t&15)+4
  if offset==0 or offset>len(o):raise ValueError('LZ4 offset')
  v=o[-offset:];o.extend((v*((n+offset-1)//offset))[:n])
 return o
def lz4frame(b):
 assert b[:4]==b'\x04\x22\x4d\x18';fl=b[4];assert fl&0x20,'dependent blocks unsupported'
 p=6+(8 if fl&8 else 0)+(4 if fl&1 else 0)+1;o=bytearray()
 while True:
  n=I.unpack_from(b,p)[0];p+=4
  if not n:break
  u=n>>31;n&=0x7fffffff;v=b[p:p+n];p+=n;o.extend(v if u else lz4block(v))
  if fl&16:p+=4
 return bytes(o)
def unpack_bag(path):
 con={};msgs=[]
 def walk(f):
  for h,b in records(f):
   op=h['op'][0]
   if op==7:con[I.unpack(h['conn'])[0]]=(h['topic'].decode(),fields(b))
   elif op==2:msgs.append((I.unpack(h['conn'])[0],ns(h['time']),b))
   elif op==5:
    fmt=h['compression'];d=b if fmt==b'none' else bz2.decompress(b) if fmt==b'bz2' else lz4frame(b)
    assert len(d)==I.unpack(h['size'])[0];walk(io.BytesIO(d))
 with open(path,'rb') as f:
  assert f.readline()==b'#ROSBAG V2.0\n';walk(f)
 return con,msgs
def ns(b,p=0):
 sec,nsec=struct.unpack_from('<II',b,p);return sec*10**9+nsec
def st(b,p):
 n=I.unpack_from(b,p)[0];return b[p+4:p+4+n].decode(),p+4+n
def header(b,p=0):
 seq=I.unpack_from(b,p)[0];t=ns(b,p+4);frame,p=st(b,p+12);return seq,t,frame,p
def tf(b):
 n=I.unpack_from(b)[0];p=4
 for j in range(n):
  seq,t,parent,p=header(b,p);child,p=st(b,p);v=struct.unpack_from('<7d',b,p);p+=56;yield t,parent,child,v
def odom(b):
 seq,t,frame,p=header(b);child,p=st(b,p);v=struct.unpack_from('<7d',b,p);return seq,t,frame,child,v
def scan(b):
 seq,t,frame,p=header(b);a=struct.unpack_from('<7f',b,p);p+=28;n=I.unpack_from(b,p)[0];r=struct.unpack_from('<%df'%n,b,p+4);return seq,t,frame,a,r
def yaw(v):
 x,y,z,w=v[3:];return math.atan2(2*(w*z+x*y),1-2*(y*y+z*z))
def inspect(path):
 con,msgs=unpack_bag(path);c=collections.Counter();tfs=collections.defaultdict(list);od=[];sc=[]
 for cid,bt,m in msgs:
  topic=con[cid][0];c[topic]+=1
  if topic=='/odom':od.append(odom(m))
  if topic=='/scan':sc.append(scan(m))
  if topic.startswith('/tf'):
   for item in tf(m):tfs[(topic,item[1],item[2])].append((item[0],item[3]))
 print('COUNT',c);print('BAG TIME',min(x[1] for x in msgs),max(x[1] for x in msgs))
 print('OD first/last',od[0],od[-1]);print('scan first/last',[(x[0:4],len(x[4]),sum(math.isfinite(v) for v in x[4])) for x in (sc[0],sc[-1])])
 for k,x in tfs.items():print('TF',k,len(x),min(t for t,v in x),max(t for t,v in x),x[0][1],x[-1][1])
 print('OD ranges',min(x[4][0] for x in od),max(x[4][0] for x in od),min(x[4][1] for x in od),max(x[4][1] for x in od))
 return con,msgs,tfs,od,sc
if __name__=='__main__':inspect(sys.argv[1])

