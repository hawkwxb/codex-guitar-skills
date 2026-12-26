"""Shared vocal entry positions. Bar and slot numbers start at one."""
def grid(score):
    slots,group={'2/4':(4,2),'3/4':(6,2),'4/4':(8,2),'6/8':(6,3)}[score['meter']]
    starts=[float(b[0]) for b in score['bars']]
    starts.append(starts[-1]+60*slots/group/float(score['bpm']))
    if any(b<=a for a,b in zip(starts,starts[1:])):
        raise ValueError('小节起点必须递增')
    marks=set()
    for bar,count in score.get('entries',[]):
        if not 1<=bar<len(starts) or not 0<=count<slots or (count and bar==1):
            raise ValueError('检查进唱小节及弱起格数')
        for k in range((bar-1)*slots-count,(bar-1)*slots+1):
            n,j=divmod(k,slots)
            marks.add((n,j))
    return starts,slots,group,marks
