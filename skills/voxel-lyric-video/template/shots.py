"""Starter: works for any song as it is (3 simple worlds, repeated). Replace the worlds line by line with your own.
Ready-made scenes to copy from: examples/demo/shots.py in the skill. Building blocks: scripts/kit.py"""
import kit; from kit import *
END=60.0      # <- video length in seconds: song length + about 2
pi=math.pi; WH,RED,PINK,GOLD='#fff6e6','#ff2338','#ff5a8a','#ffc531'
J=json.load(open(D+'/words.json')); LN=[[(o['s'],o['e']) for o in J if o['line']==i] for i in range(J[-1]['line']+1)]
HI=[l.split('|')[1].split() for l in open(D+'/lyrics.txt',encoding='utf-8-sig') if l.strip()]
CUT=[0]+[LN[i][0][0]-.35 for i in range(1,len(LN))]+[END]
def auto_say(i,dist=8,col=WH,hot=RED):
    """Lays the line out by itself: up to 3 words a row, 2 rows on screen, the longest word in the hot colour."""
    n=len(HI[i]); gw=lambda t:max(x for x,_ in GL[t])+1; big=max(range(n),key=lambda k:gw(HI[i][k])); rows=[list(range(n))[a:a+3] for a in range(0,n,3)]
    for r,ks in enumerate(rows):
        tot=sum(gw(HI[i][k]) for k in ks)+7*(len(ks)-1); T=min(.74,.0085*tot); x=-T; nxt=(r//2+1)*2
        out=(LN[i][rows[nxt][0]][0] if nxt<len(rows) else CUT[i+1])-.35
        for k in ks: w=gw(HI[i][k])/tot*T; word(HI[i][k],LN[i][k][0],max(out,LN[i][k][0]+.45),x+w,(.72,.4)[r%2],dist,w,hot if k==big else col,em=.55); x+=2*w+14/tot*T
def couple(t0,t1):
    m=Person(False,(-.8,0,0),rz=.3); g=Person(True,(.8,0,0),rz=-.3); m.sway(t0,t1); g.sway(t0,t1)
def cam(t0,t1): camera(lambda t:lerp3((-.4,-8.4,1.6),(.4,-7.7,1.5),ss(t0,t1,t)),t0,t1,(-1.6,0,0),(1.6,0,0))
def lerp3(a,b,k): return lerp(a,b,k),(0,0,2.6)
def night(i,t0,t1):
    setup([(-1,'#0a1030'),(-.02,'#4b3a78'),(.12,'#283a86'),(1,'#050a24')],dict(col='#2a2f6c',near=20,far=90,max=.8),((50,0,-35),'#b4c6ff',2.4,4)); stars(); b=Boxes(); ground(b,-14,14,-9,30,.8,['#4c4f62','#565a6e']); [house(b,x,16,4,3,rng.uniform(4,8),'#5a5f8e') for x in range(-12,13,5)]; b.build()
    P,Q=disc((0,45,17),5,.5,'#ffe2b0',2.5); vox(P,Q,.48); couple(t0,t1); lamp((0,-4,4),'#ffd9a0',400,.5); drift(90,(-7,-6,0),(14,14,9),['#ffd9e2','#ffb0c4'],.06); cam(t0,t1); auto_say(i)
def day(i,t0,t1):
    setup([(-1,'#e8d9b8'),(-.02,'#ffe7bd'),(.18,'#8fd0f2'),(1,'#2b6fc4')],dict(col='#cfe4ee',near=18,far=110,max=.8),((48,8,38),'#fff0cf',4.2,2)); b=Boxes(); ground(b,-16,16,-9,34,.8,['#6fbf5a','#7fcf66','#62b050']); [tree(b,(rng.uniform(4,14)*rng.choice([-1,1]),rng.uniform(5,28),0)) for _ in range(14)]; b.build()
    couple(t0,t1); drift(70,(-8,-6,0),(16,14,9),['#ffd23a','#ff5a8a','#ffffff'],.06,(1,0,.2)); cam(t0,t1); auto_say(i,col=WH,hot='#e8302f')
def dusk(i,t0,t1):
    setup([(-1,'#7a4a3a'),(-.02,'#ffb15a'),(.1,'#ff8a5c'),(.3,'#c75a86'),(1,'#33307a')],dict(col='#f09a62',near=20,far=100,max=.85),((60,0,-30),'#ffc890',3,3)); b=Boxes(); ground(b,-18,18,-9,40,.8,['#c98a2e','#d9a03a','#b87a2c']); [tree(b,(rng.uniform(4,15)*rng.choice([-1,1]),rng.uniform(8,30),0),cols=['#a8552b','#c46a30']) for _ in range(12)]; b.build()
    P,Q=disc((0,60,11),7,.8,'#ffdf80',3); vox(P,Q,.77); couple(t0,t1); drift(80,(-7,-6,0),(14,14,8),['#ffe9a8'],.05,(.3,0,.3),2.5); cam(t0,t1); auto_say(i,hot=GOLD)
WORLDS=[night,day,dusk]
SH=[(lambda t0,t1,i=i:WORLDS[i%len(WORLDS)](i,t0,t1)) for i in range(len(LN))]
