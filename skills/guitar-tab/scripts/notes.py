"""Print strongest sounding pitches per time window, not chord labels."""
import numpy as np,subprocess,sys
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','fatal','-i',sys.argv[1],'-map','0:a:0','-ac','1','-ar','8000','-f','f32le','-']),dtype='<f4')
hop=int(8000*float(sys.argv[2] if len(sys.argv)>2 else .25))
for i in range(0,len(x),hop):
 y=x[i:i+2400]
 a=abs(np.fft.rfft(y*np.hanning(len(y)),8192))
 peaks=np.where((a[1:-1]>a[:-2])&(a[1:-1]>a[2:]))[0]+1
 out=[]
 for k in sorted(peaks,key=lambda k:-a[k]):
  if 66<k<1100 and a[k]>max(.05,a.max()*.13):
   n=round(69+12*np.log2(k*8000/8192/440))
   out.append('C C# D Eb E F F# G Ab A Bb B'.split()[n%12]+str(n//12-1))
   if len(out)==5:break
 print(f'{i/8000:.3f}',*out)
