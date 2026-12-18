import struct,json,collections
d=open('central','rb').read()
i=0;a=[]
while d[i:i+4]==b'PK\x01\x02' and len(d)>i+46:
 crc,c,u,n,e,m=struct.unpack_from('<3I3H',d,i+16)
 off=struct.unpack_from('<I',d,i+42)[0]
 name=d[i+46:i+46+n].decode()
 if '/activemq/' in name:a.append([name,off,c,u,crc])
 i+=46+n+e+m
print(collections.Counter('/'.join(x[0].split('/')[:4]) for x in a).most_common(7))
b=[x for x in a if 'compare_commits' in x[0]]
if b:print(b[0],b[-1],sum(x[2] for x in b));json.dump(b,open('changeidx','w'))
