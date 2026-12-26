"""Mix beat cues into a short excerpt of a supplied recording."""
import json,sys,subprocess
import numpy as np
from entry import grid
source,path,out=sys.argv[1:4]
with open(path,encoding='utf8') as f:
    d=json.load(f)
starts,N,G,marks=grid(d)
bar=int(sys.argv[4]) if len(sys.argv)>4 else (d.get('entries') or [[1,0]])[0][0]
if not 1<=bar<len(starts):
    raise ValueError('无此小节')
lo=max(0,bar-2)
hi=min(len(starts)-1,bar+3)
start=max(0,starts[lo])
sr=44100
raw=subprocess.check_output(['ffmpeg','-v','fatal','-ss',str(start),'-i',source,'-t',str(starts[hi]-start),'-map','0:a:0','-ar',str(sr),'-ac','1','-f','f32le','-'])
x=np.frombuffer(raw,dtype='<f4')*.70
if len(x)/sr<=starts[bar-1]-start:
    raise ValueError('录音未覆盖指定进唱小节')
t=np.arange(2205)/sr
for n in range(lo,hi):
    for j in range(N):
        pos=starts[n]+(starts[n+1]-starts[n])*j/N
        k=round((pos-start)*sr)
        if not 0<=k<len(x):continue
        hz,gain=(1550,.36) if j==0 else (950,.22) if j%G==0 else (650,.09)
        part=x[k:k+len(t)]
        part+=gain*np.sin(2*np.pi*hz*t[:len(part)])*np.exp(-100*t[:len(part)])
        if (n,j) in marks:
            print(n+1,j+1,round(pos,3),d['bars'][n][3][j] if d['bars'][n][3] else '·')
x/=max(1,np.max(abs(x))/.98)
tail=x[-6600:]
tail*=np.linspace(1,0,len(tail))
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-b:a','192k',out],input=x.tobytes(),check=True)
