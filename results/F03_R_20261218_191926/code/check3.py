import zipfile,pathlib,stat,hashlib
P=pathlib.Path
def check(src,dest,extract=False):
 z=zipfile.ZipFile(src); names=set()
 for i in z.infolist():
  p=P(i.filename)
  assert not p.anchor and '..' not in p.parts and ':' not in i.filename and not stat.S_ISLNK(i.external_attr>>16) and str(p).lower() not in names and i.file_size<20000000
  names.add(str(p).lower())
 assert sum(i.file_size for i in z.infolist())<50000000 and z.testzip()==None
 if extract:
  assert not dest.exists()
  z.extractall(dest)
 for n in z.namelist():assert z.read(n)==(dest/n).read_bytes()
 sums=next(dest.rglob('SHA256SUMS'))
 for l in sums.read_text().splitlines():
  h,n=l.split(maxsplit=1);assert h==hashlib.sha256((sums.parent/n).read_bytes()).hexdigest(),n
 print(src,len(names),'OK',hashlib.sha256(P(src).read_bytes()).hexdigest())
check('D:/App/FAULTBOUND_F03R.zip',P('work/r3'),True)
check('outputs/F03_A_LOCAL.zip',P('outputs/F03_A'))
assert P('D:/App/CODEX_FAULTBOUND_F03R.md').read_bytes()==P('work/r3/F03R/CODEX_FAULTBOUND_F03R.md').read_bytes()
