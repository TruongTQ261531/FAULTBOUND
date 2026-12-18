import subprocess as sp,pathlib
def fetch(lo,hi,name):
 p=pathlib.Path(name)
 if not p.exists() or p.stat().st_size!=hi-lo+1:
  sp.run(['curl.exe','-fsSL','--retry','3','--range',f'{lo}-{hi}','--max-filesize',str(hi-lo+1),'-o',name,'https://drive.usercontent.google.com/download?id=13vnCA0tY2BMY9irfn0nV01bJnST6z4kx&export=download&confirm=t'],check=True)
 assert p.stat().st_size==hi-lo+1
 return p.read_bytes()
if __name__=='__main__':
 import zipfile,io,json
 z=zipfile.ZipFile(io.BytesIO(fetch(2952729595,3016466103,'central')))
 a=[(i.filename,i.header_offset,i.compress_size,i.file_size,i.CRC) for i in z.infolist() if '/activemq/' in '/'+i.filename]
 json.dump(a,open('index.json','w'))
 print(len(a),a[:3],a[-3:])
