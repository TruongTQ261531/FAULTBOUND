from prep import *
from ranges import fetch
import zlib,struct
b=json.load(open('changeidx'))
lo=b[0][1];hi=b[-1][1]+b[-1][2]+30+len(b[-1][0])+28-1
d=fetch(lo,hi,'changes.bin')
info={}
for x in ds:
 prefix='long_running_test_suites/shadata/activemq/compare_commits/'+k(x)+'/'+x['trunk_sha']+'_'+x['build_head_sha']+'_page'
 files=[y for y in b if y[0].startswith(prefix)]
 assert files and set(y[0] for y in files)=={prefix+str(i+1)+'.json' for i in range(len(files))},k(x)
 for name,off,c,u,crc in files:
  i=off-lo
  n,e=struct.unpack_from('<HH',d,i+26)
  assert d[i+30:i+30+n].decode()==name
  j=i+30+n+e
  raw=d[j:j+c]
  if d[i+8]==8:raw=zlib.decompress(raw,-15)
  assert len(raw)==u and zlib.crc32(raw)==crc
  obj=json.loads(raw)
  assert 'commits' in obj and ('files' in obj or not name.endswith('_page1.json')),name
  dest=R/name.split('/',1)[1];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
  info[name]=sha(dest)
json.dump(info,open('changes.json','w'))
setup()
import extract_change_info_from_raw_data as ci
ci.extract_change_info(P)
print(len(info),'pages')
