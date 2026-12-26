from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('cn','/System/Library/Fonts/STHeiti Light.ttc'))
import sys,json
d=json.load(open(sys.argv[1],encoding="utf8"))
from entry import grid
_,_,_,marks=grid(d)
bars=d["bars"]
meter=d["meter"]
slots,group={"6/8":(6,3),"2/4":(4,2),"3/4":(6,2),"4/4":(8,2)}[meter]
unit="附点四分音符" if group==3 else "四分音符"
counts="123456" if group==3 else "1&2&3&4&"[:slots]
ch=d["shapes"]
assert bars and all(len(r)==6 for r in ch.values())
c=Canvas(sys.argv[2],pagesize=(595,842))
c.setTitle(d["title"])
def t(x,y,w,z=10,f='cn'):
 c.setFont(f,z);c.drawCentredString(x,842-y,str(w))
def line(x,y,X,Y,w=.5):
 c.setLineWidth(w);c.line(x,842-y,X,842-Y)
def dot(x,y,r,fill=1):c.circle(x,842-y,r,stroke=1,fill=fill)
pages=(len(bars)+23)//24
for start in range(0,len(bars),24):
 page=start//24+1
 end=min(start+24,len(bars))
 t(297,42,'《%s》  新手吉他弹唱谱'%d["title"],19)
 t(108,65,'原唱  %s    /    标准调弦'%d.get("artist",""),10)
 t(413,65,'夹第 %s 品     %s 拍     %s = %s'%(d["capo"],d.get("meter","4/4"),unit,d["bpm"]),10)
 c.setFillColorRGB(.06,.34,.33)
 t(297,16,'开发者：Nicholas Huang 开发',10)
 c.setFillColorRGB(0,0,0)
 line(32,75,563,75,1)
 for i in range(start,end,4):
  y=133+(i-start)//4*118
  sec=round(bars[i][0])
  t(52,y-31,bars[i][1] or '续',10)
  t(52,y-18,'%02d:%02d'%divmod(sec,60),9,'Helvetica')
  for j in range(6):line(32,y+j*6,67+124*min(4,end-i),y+j*6)
  for j,a in enumerate('TAB'):t(49,y+8+9*j,a,9,'Helvetica-Bold')
  line(32,y,32,y+30,1)
  for k in range(min(4,end-i)):
   n=i+k;x=67+124*k;_,label,name,word,pattern=bars[n];r=ch[name]
   line(x,y,x,y+30,1)
   u=x+47;v=y-36
   t(x+22,v+14,name,9,'Helvetica-Bold')
   for j in range(5):line(u,v+j*6,u+22,v+j*6,1 if not j else .45)
   for j,a in enumerate(r):
    q=u+4.4*j;line(q,v,q,v+24,.45)
    if a=='x':t(q,v-2,'x',7,'Helvetica')
    elif a=='0':dot(q,v-4,1.45,0)
    else:dot(q,v+6*int(a)-3,1.85)
   root=str(len(r.lstrip('x')))
   seq=pattern.split() if pattern else [root]+list({4:'323',6:'32123',8:'4321232'}[slots])
   if len(seq)==1:seq+=['-']*(slots-1)
   if len(seq)!=slots or (word and (len(word)!=slots or any(not 1<=len(a)<=2 for a in word))):
    raise ValueError(f'第 {n+1} 小节应有 {slots} 格，请复核歌词及拨弦')
   step=124/slots
   for j,ev in enumerate(seq):
    X=x+(j+.5)*step
    t(X,y+51,counts[j],8,'Helvetica-Bold' if j%group==0 else 'Helvetica')
    if word:
     token=word[j]
     if (n,j) in marks:c.setFillColorRGB(.76,.16,.03)
     for h,letter in enumerate(token):
      cx=X+(h-.5)*step/2 if len(token)==2 else X
      if letter=='—':
       c.saveState()
       c.setStrokeColorRGB(0,.49,.53)
       width=min(12,step*.8)/len(token)
       c.setDash(width/5,width/5)
       line(cx-width/2,y+61,cx+width/2,y+61,.95)
       c.restoreState()
      else:
       t(cx,y+65,letter,step*.46 if len(token)==2 else 11)
     c.setFillColorRGB(0,0,0)
    if ev=='-':continue
    for e in ev.split('+'):
     Y=y+(int(e[0])-1)*6
     if len(e)>1:
      a=e[1:];w=len(a)*4.2+2
      c.setFillColorRGB(1,1,1);c.rect(X-w/2,842-Y-3,w,6,stroke=0,fill=1);c.setFillColorRGB(0,0,0)
      t(X,Y+2.5,a,7.3,'Helvetica-Bold')
     else:
      for sign in [-1,1]:line(X-2.3,Y+sign*2.3,X+2.3,Y-sign*2.3,.85)
    if len(seq)>1:
     line(X,y+33,X,y+41)
     if j%group and seq[j-1]!="-":line(X-step,y+41,X,y+41,1.5)
   if not word:t(x+62,y+65,label,9)
  line(x+124,y,x+124,y+30,1)
  if i+4>=end:line(x+121,y,x+121,y+30,1.8)
 t(297,807,'数字从变调夹起算，0 为空弦。h 击弦，p 勾弦。按上方和弦图拨响叉号所在弦。',9)
 line(32,797,563,797)
 t(258,820,'录音听写简化版   /   逐字对拍    蓝绿虚线表示延音    · 停唱    ？ 存疑    双字各半格    红字标进拍',9)
 t(539,820,str(page)+" / "+str(pages),9,'Helvetica')
 c.showPage()
c.save()
