"""Render guitar-tab JSON into aligned practice stems."""
import argparse, json, re, subprocess, wave
from functools import lru_cache
from pathlib import Path
import numpy as np

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("score",type=Path)
p.add_argument("out",type=Path)
p.add_argument("--audio",type=Path)
p.add_argument("--grid",action="store_true",help="Ignore bar timestamps and start after one count-in bar")
a=p.parse_args()
d=json.loads(a.score.read_text(encoding="utf8"))
bars=d["bars"]
beats,den=map(int,d.get("meter","4/4").split("/"))
capo=int(d.get("capo",0))
sr=44100
length=beats*240/den/float(d["bpm"])
compound = (beats,den)==(6,8)
unit = d.get("bpm_unit", "dotted_quarter" if compound and "entries" in d else "quarter")
if unit not in ("quarter","dotted_quarter"): raise ValueError("Invalid bpm_unit")
if unit=="dotted_quarter": length*=2/3
if not bars or not 0<=capo<=12 or length<=0: raise ValueError("Check score, capo and tempo")
if a.grid and a.audio: raise ValueError("Use timestamps for reference audio")
ts=[(i+1)*length if a.grid else float(b[0]) for i,b in enumerate(bars)]
ts.append(ts[-1]+float(d.get("last_seconds",length)))
if ts[1]<=0 or not np.all(np.diff(ts)>0): raise ValueError("Bar starts must increase")
a.out.mkdir(parents=True,exist_ok=True)
if any(a.out.iterdir()): raise ValueError("Choose an empty folder")
n=round(sr*(ts[-1]+1.5))
if a.audio:
    ref=a.out/"01原曲.wav"
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-i",str(a.audio),"-map","0:a:0","-ar","44100","-ac","2","-c:a","pcm_s16le",str(ref)],check=True)
    with wave.open(str(ref)) as w: n=w.getnframes()
    if ts[-2]>=n/sr: raise ValueError("Last bar starts beyond audio")
g=np.zeros(n,dtype="f")
click=np.zeros_like(g)
def put(track,t,y):
    i=round(t*sr)
    if i<0 or i>=n: raise ValueError(f"Event outside audio at {t}")
    track[i:i+len(y)]+=y[:n-i]
@lru_cache(None)
def pluck(note):
    t=np.arange(65000)/sr
    f=440*2**((note-69)/12)
    y=sum(np.sin(2*np.pi*f*k*t*(1+.000019*k*k))*np.sin(.52*k)/k*np.exp(-(2.6+.72*k)*t) for k in range(1,15) if f*k<sr/2)
    return (y*(1-np.exp(-950*t))*np.minimum(1,(t[-1]-t)*12)).astype("f")
def play(t,event,shape,step,vol):
    if event=="-":return
    for k,e in enumerate(event.split("+")):
        if not re.fullmatch(r"[1-6](?:[0-9]+(?:[hp][0-9]+)*)?",e):raise ValueError(e)
        string=int(e[0])
        frets=re.split("[hp]",e[1:] or shape[6-string])
        for h,fret in enumerate(frets):
            if fret=="x":raise ValueError(f"Muted string {string} at {t}")
            note=[0,64,59,55,50,45,40][string]+capo+int(fret)
            put(g,t+k*.009+h*step/len(frets),pluck(note)*vol)
z=np.arange(3400)/sr
def clicks(start,dur):
    for j in range(beats):
        at=start+j*dur/beats
        if 0<=at<n/sr:
            hz,level = (1260,1) if not j else (880,.65)
            if compound and j not in (0,3): hz,level = 650,.32
            put(click,at,np.sin(2*np.pi*hz*z)*np.exp(-65*z)*level)
clicks(ts[0]-length,length)
for t,event in d.get("pickup",[]):
    play(float(t)+(length-float(bars[0][0]) if a.grid else 0),event,"xxxxxx",.2,.7)
for i,(_,label,name,words,pattern) in enumerate(bars):
    shape=d["shapes"][name]
    if not re.fullmatch("[0-9x]{6}",shape): raise ValueError(shape)
    dur=ts[i+1]-ts[i]
    clicks(ts[i],dur)
    root=6-(len(shape)-len(shape.lstrip("x")))
    fingers={(2,4):"323",(3,4):"32123",(6,8):"32123"}.get((beats,den),"4321232")
    seq=pattern.split() or [str(root),*fingers]
    for j,event in enumerate(seq):
        play(ts[i]+dur*j/len(seq),event,shape,dur/len(seq),.68 if j else 1)
for name,y,peak in [("02木吉他",g,.32),("03节拍",click,.11)]:
    level=np.max(abs(y))
    if not level>0:raise ValueError(name)
    with wave.open(str(a.out/(name+".wav")),"wb") as w:
        w.setparams((1,2,sr,0,"NONE",""))
        w.writeframes((y*(peak*32767/level)).astype("<i2").tobytes())
print(len(bars),"bars,",n,"frames per track,",round(n/sr,3),"seconds")
