"""Offline scrolling companion for PDFs made by render.py."""
import argparse,base64,html,json,subprocess,tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image
from entry import grid
p=argparse.ArgumentParser()
for key in ('score','pdf','out'):p.add_argument(key,type=Path)
p.add_argument('--audio',type=Path)
p.add_argument('--layout',help='rows:spacing per page, e.g. 5:128,6:118,6:118')
a=p.parse_args()
d=json.loads(a.score.read_text(encoding='utf8'))
ts,N,G,_=grid(d)
rows=(len(ts)+2)//4
layout=[(min(6,rows-i),118) for i in range(0,rows,6)] if not a.layout else [tuple(map(int,x.split(':'))) for x in a.layout.split(',')]
assert sum(n for n,h in layout)==rows
enc=lambda b:base64.b64encode(b).decode()
images=[]
with tempfile.TemporaryDirectory() as tmp:
 subprocess.run(['pdftoppm','-scale-to','2526','-png',str(a.pdf),tmp+'/p'],check=True,stderr=subprocess.PIPE)
 pics=sorted(Path(tmp).glob('p-*.png'),key=lambda f:int(f.stem[2:]))
 assert len(pics)==len(layout)
 for path,(n,h) in zip(pics,layout):
  with Image.open(path) as im:
   for j in range(n):
    buf=BytesIO()
    im.crop((24*3,(85+j*h)*3,571*3,(204+j*h)*3)).save(buf,'PNG')
    images.append('<div class="row"><img draggable="false" src="data:image/png;base64,'+enc(buf.getvalue())+'"></div>')
src=''
if a.audio:
 raw=subprocess.check_output(['ffmpeg','-v','fatal','-i',str(a.audio),'-map','0:a:0','-b:a','128k','-f','mp3','-'])
 src='src="data:audio/mpeg;base64,'+enc(raw)+'"'
meta=dict(ts=ts,n=N,labels=[b[1] for b in d['bars']])
out=Path(__file__).with_name('scroll.html').read_text(encoding='utf8')
for key,value in [('DATA',json.dumps(meta).replace('<',r'\u003c')),('ROWS',''.join(images)),('AUDIO',src),('TITLE',html.escape(d['title'])),('CAPO',str(d['capo'])),('METER',html.escape(d['meter']))]:
 out=out.replace('@@'+key+'@@',value)
a.out.write_text(out,encoding='utf8')
