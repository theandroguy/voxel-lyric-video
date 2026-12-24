"""Demo: 12 worlds, one per lyric line, with original lyrics. Copy scenes from here and change them."""
import kit; from kit import *
END=60.0; pi=math.pi
J=json.load(open(D+'/words.json')); LN=[[(o['s'],o['e']) for o in J if o['line']==i] for i in range(J[-1]['line']+1)]
CUT=[0]+[LN[i][0][0]-.35 for i in range(1,len(LN))]+[END]
WH,RED,PINK,GOLD='#fff6e6','#ff2338','#ff5a8a','#ffc531'
def say(i,spec,dist=8,t1=None):
    """spec: (text, wordindex, x, y, width, col, {opts}); opts.until = word index that clears it"""
    spec=[list(q)+([{}] if len(q)<7 else []) for q in spec]; gw=lambda t:max(x for x,_ in GL[t])+1; done=set()
    for q in spec:   # words sharing a row get one cell size and even gaps
        row=[r for r in spec if abs(r[3]-q[3])<.06 and r[6].get('until')==q[6].get('until')]
        if len(row)<2 or id(row[0]) in done: continue
        done.add(id(row[0])); T=min(.84,sum(r[4] for r in row)); tot=sum(gw(r[0]) for r in row)+7*(len(row)-1); x=-T
        for r in row: w=gw(r[0])/tot*T; r[2]=x+w; r[4]=w; r[3]=row[0][3]; x+=2*w+7/tot*T*2
    for s in spec:
        s[6].setdefault('em',.55 if s[5]==WH else .3)
        txt,k,x,y,w,c=s[:6]; o=dict(s[6]) if len(s)>6 else {}; u=o.pop('until',None); d=o.pop('dist',dist)
        out=(LN[i][u][0]-.35) if u is not None else (t1 or CUT[i+1])-.35
        word(txt,LN[i][k][0],max(out,LN[i][k][0]+.45),x,y,d,w,c,**o)
def mix(t,ks):
    """piecewise smooth keys [(t,pos,target)...]"""
    if t<=ks[0][0]: return ks[0][1:]
    for a,b in zip(ks,ks[1:]):
        if t<=b[0]: k=ss(a[0],b[0],t); return lerp(a[1],b[1],k),lerp(a[2],b[2],k)
    return ks[-1][1:]
def bay():
    b=Boxes(); R=30
    for a in np.arange(-135,136,1.6):
        q=math.radians(a); c,s=math.cos(q),math.sin(q)
        for r,w,col,h in((30.4,.8,'#cbb994',.55),(32,2.6,'#8c8794',.2),(35.5,4.4,'#34343f',.1),(39,2.6,'#8c8794',.2)): b.add((c*r,s*r,h/2),(w,1.02*r*math.radians(1.6),h),col,rz=q)
        if int(round((a+135)/1.6))%4==0 and abs(a+90)>4: b.add((c*33,s*33,1.5),(.12,.12,3),'#3b3b48',rz=q).add((c*33,s*33,3.1),(.42,.42,.42),'#ffdf9a',9)
        if int(round((a+135)/1.6))%3==0 and not(-125<a<-55):
            h=rng.uniform(3.5,9.5); col=['#5a5f8e','#7a5a82','#8f6a70','#4d6e8a'][int(rng.integers(4))]; r=43+rng.uniform(0,2); b.add((c*r,s*r,h/2),(4,4.1,h),col,rz=q)
            for z in np.arange(1,h-.5,1.1):
                for u in(-1.3,0,1.3):
                    on=rng.random()<.6; b.add((c*(r-2.02)-s*u,s*(r-2.02)+c*u,z),(.1,.6,.6),'#ffcf7a' if on else '#1d2340',3 if on else 0,rz=q)
    for x in np.arange(-60,31,1.5):
        for y in np.arange(-31,31,1.5):
            if x*x+y*y<30.2**2 or (x<-18 and abs(y)<abs(x)+1): b.add((x,y,-.5+rng.uniform(-.05,.05)),(1.49,1.49,.7),['#0e2b57','#12356a','#0b244c','#17407a'][int(rng.integers(4))])
    for x in np.arange(-75,76,5):
        for y in np.arange(-75,60,5):
            r=math.hypot(x,y)
            if r<47.5 or r>82 or (x<-20 and abs(y)<abs(x)+6): continue
            b.add((x,y,-.3),(4.9,4.9,.6),['#23304a','#2b3a4c','#27424a'][int(rng.integers(3))]); h=rng.uniform(.8,3)
            for u in(-1.3,1.3):
                for v in(-1.3,1.3):
                    b.add((x+u,y+v,h/2),(2,2,h*rng.uniform(.6,1.2)),['#54588a','#77577c','#86656c','#4a6a84'][int(rng.integers(4))])
                    if rng.random()<.6: b.add((x+u,y+v+rng.uniform(-.5,.5),h*.62+.1),(.35,.35,.5+h*.4),'#ffcf7a',2.5)
    b.build('bay')
    n=240; a=rng.uniform(-1.6,1.6,n)*.9+pi/4; r=rng.uniform(17,28,n)
    vox(np.c_[np.cos(a)*r,np.sin(a)*r,np.full(n,-.12)],np.tile((1,.7,.3,2.2),(n,1)),rng.uniform(.12,.3,n),scale=(1,3,.2),sway=(.2,0,0))
NIGHT=[(-1,'#0a1030'),(-.02,'#4b3a78'),(.12,'#283a86'),(.5,'#0b1440'),(1,'#050a24')]
def moon(p,r,cell,col='#fff1cf',em=1.6): P,Q=disc(p,r,cell,col,em); vox(P,Q,cell*.97,scale=(1,1,1))
def s0(t0,t1):
    setup(NIGHT,dict(col='#2a2f6c',near=40,far=190,max=.75),((50,0,-35),'#9fb4ff',1.6,4)); bay(); stars()
    g=Person(True,(.75,-32.2,.2),rz=-.35); m=Person(False,(-.75,-32.1,.2),rz=.35)
    g.walk(t0,t1,1.5,.0,bob=.03); m.walk(t0,t1,1.5,.0,bob=.03); g.sway(t0,t1); m.sway(t0,t1)
    a=LN[0][4][0]; bake(m.arm[1],lambda t:dict(rotation_euler=(1.25*ss(a-.6,a,t),0,-.3)),t0,t1); bake(g.arm[0],lambda t:dict(rotation_euler=(1.1*ss(a-.3,a+.3,t),0,.3)),t0,t1)
    lamp((0,-36,3.6),'#ffd9a0',420,.5); lamp((-3,-33.5,3.2),'#ffb060',160)
    s=max(1.4,min(LN[0][0][0]+.3,3.2)); camera(lambda t:mix(t,[(t0,(0,-92,62),(0,-4,0)),(s,(0,-38.9,1.9),(0,-32,2.6)),(t1,(.5,-38.1,1.8),(0,-32,2.6))]),t0,t1,None,(1.6,0,0))
    moon((0,30,14.5),5,.45,'#ffd9a8',2.5); hp=[(x*.3,-32.2,2.75+z*.3) for x,z in heart2d(13)]
    vox(hp,(*C(RED),1.2),.056,t0=a+rng.uniform(0,.3,len(hp)),off=rng.normal(size=(len(hp),3))*2,spin=2,sway=(0,.03,.04))
    drift(110,(-7,-38,0),(14,10,8),['#ffd9e2','#ffb0c4'],.07,(.5,0,-.5),.4)
    say(0,[('चाँद',0,-.42,.62,.4,WH,dict(until=2)),('तले',1,.42,.62,.4,WH,dict(until=2)),('हम',2,-.42,.66,.34,WH),('तुम',3,.38,.66,.4,WH),('मुस्कुराए',4,0,0.36,0.84,RED,dict(em=.7,mode='drop'))],7)
def kite(p,col,col2,r=.7):
    P=[];Q=[]
    for i in range(-5,6):
        for j in range(-5,6):
            if abs(i)+abs(j)<6: P.append((i*r/5,0,j*r/5)); Q.append((*C(col if (i<0)==(j<0) else col2),.25))
    for k in range(8): P.append((math.sin(k)*.12,0,-r*1.25-k*.16)); Q.append((*C(col2),.2))
    return vox(P,Q,r/5*.96,loc=p,sway=(0,.04,.02))
def s1(t0,t1):
    setup([(-1,'#e8d9b8'),(-.02,'#ffe7bd'),(.18,'#8fd0f2'),(.6,'#3f94e0'),(1,'#2b6fc4')],dict(col='#cfe4ee',near=18,far=110,max=.8),((48,8,38),'#fff0cf',4.2,2))
    b=Boxes(); ground(b,-6,6,-6,3,.75,['#d98f6a','#c97f5e','#e09c78']); 
    for x in np.arange(-6,6.1,.6): b.add((x,3,.35),(.58,.3,.8),'#f1e2c4'); b.add((x,3,.8),(.62,.4,.14),'#e2734f')
    for k in range(60):
        x,y=rng.uniform(-26,26),rng.uniform(9,55); h=rng.uniform(3,8); b2=['#f0b8a0','#9fd3c7','#f6d488','#e59a9a','#a9b8e8','#f3e6cf'][k%6]; q=Boxes()
        house(b,x,y,rng.uniform(3,5),3,h-7+3,b2,.0,win='#3a5670') if h>5 else b.add((x,y,-2),(3.5,3.5,h),b2)
    b.build(); g=Person(True,(1,-.2,0),rz=-.25).pose(head=(-.25,0,0)); m=Person(False,(-1,0,0),rz=.25).pose(head=(-.3,0,0))
    for p,q in((g,1),(m,0)):
        bake(p.arm[1],lambda t,q=q:dict(rotation_euler=(2.9,.5+.25*math.sin(t*7+q),0)),t0,t1); bake(p.arm[0],lambda t,q=q:dict(rotation_euler=(2.8,-.6+.25*math.sin(t*6+q*2),0)),t0,t1)
        bake(p.hip,lambda t,q=q:dict(location=(0,0,.72+.1*abs(math.sin(t*5+q)))),t0,t1)
    for k in range(16):
        c=[('#ff3b4e','#ffd23a'),('#17a398','#fff4dd'),('#ff7a1a','#7a2fd0'),('#2f6bff','#ffffff'),('#ff4f9a','#39d07a')][k%5]; p=(rng.uniform(-8,8),rng.uniform(5,18),rng.uniform(4.5,14)); o=kite(p,*c,r=rng.uniform(.55,1.1))
        bake(o,lambda t,p=p,k=k:dict(location=(p[0]+math.sin(t*1.2+k)*.8,p[1],p[2]+math.sin(t*1.7+k*2)*.5+.25*(t-t0)),rotation_euler=(0,.5*math.sin(t*1.5+k),.4*math.sin(t+k))),t0,t1)
    c=Boxes(); [blob(c,(rng.uniform(-30,30),50,rng.uniform(14,34)),(rng.uniform(3,6),1.5,1.4),'#ffffff',.7,em=.25) for _ in range(9)]; c.build()
    camera(lambda t:mix(t,[(t0,(-.8,-8.2,1.3),(0,0,2.9)),(t1,(.8,-6.9,1.1),(0,0,3.3))]),t0,t1,(-1.6,0,0),(0,1.5,0)); drift(70,(-8,-5,0),(16,14,10),['#ffd23a','#ff5a8a','#ffffff'],.06,(1.8,0,.3),.1)
    say(1,[('आओ',0,0,.7,.44,'#e8452f',dict(until=3,out='wind')),('हवा',1,-.2,.34,.5,'#fff8e8',dict(until=3,out='wind')),('में',2,.55,.34,.24,'#fff8e8',dict(until=3,out='wind')),('उड़',3,-.18,.52,.62,'#ffd21f',dict(em=.4,out='wind',mode='rise')),('चलें',4,.6,.52,.32,'#ffd21f',dict(em=.4,out='wind',mode='rise'))],7.5)
def s2(t0,t1):
    setup([(-1,'#1d1a26'),(0,'#4a3b44'),(1,'#e9d3a4')],dict(col='#17131d',near=9,far=44,max=.97),None); H=60
    b=Boxes()
    for z in np.arange(-H,14,2.6):
        for k in range(10):
            a=k*2*pi/10+(z*.37); r=5.3+rng.uniform(-.3,.5); c,s=math.cos(a),math.sin(a); tint=['#efe4c8','#e4d6b4','#f5ecd6'][int(rng.integers(3))]
            def put(u,v,w,h,col,lift): b.add((c*(r-lift)-s*u,s*(r-lift)+c*u,z+v),(.05,w,h),col,rz=a,j=.03)
            put(0,0,3.1,2.4,tint,0); put(0,.93,2.6,.26,'#2a2422',.05)
            red=rng.random()<.3; put(-.7,.05,1.2,1.05,'#c23a35' if red else '#6d6660',.05); put(-.7,-.1,.5,.5,'#2a2422',.09)
            for q in range(7): put(.72,.52-q*.22,1.15-(.5 if q==6 else 0),.09,'#4c443f',.05)
            for q in range(2): put(-.7,-.72-q*.22,1.2,.09,'#4c443f',.05)
    b.build(); m=Person(False); L=t1-t0; zf=lambda t:-8*(t-t0)
    m.pose((1.9,0,-.7),(2.1,0,.7),(.5,0,-.3),(-.5,0,.3)); bake(m.root,lambda t:dict(location=(.4*math.sin(t*1.7),.3*math.cos(t*1.3),zf(t)-9.3),rotation_euler=(-1.25+.25*math.sin(t*1.9),.3*math.sin(t*1.4),(t-t0)*.75)),t0,t1)
    for i in(0,1): bake(m.arm[i],lambda t,i=i:dict(rotation_euler=(2+.6*math.sin(t*7+i*2),0,(-.7,.7)[i])),t0,t1); bake(m.leg[i],lambda t,i=i:dict(rotation_euler=(.6*math.sin(t*6+i*3),0,0)),t0,t1)
    for p,c,w in(((.8,-1,-3),'#ffe3b0',1500),((-1,1,-13),'#ffc890',1300)):
        o=lamp(p,c,w,.6); bake(o,lambda t,p=p:dict(location=(p[0],p[1],p[2]+zf(t))),t0,t1)
    vox(np.c_[rng.uniform(-3.8,3.8,(240,2)),rng.uniform(-H,8,240)],np.tile((*C('#f3e9cf'),.15),(240,1)),rng.uniform(.12,.38,240),scale=(1,.75,.05),spin=rng.normal(size=(240,3)),vel=(0,0,.4),sway=.2)
    fn=lambda t:((.001,0,zf(t)),(0,.35,zf(t)-9)); camera(fn,t0,t1,(0,-1.5,0),(0,0,5))
    # words ride with the fall: parent to a falling empty
    e=empty(); bake(e,lambda t:dict(location=(0,0,zf(t))),t0,t1)
    keep=set(kit.S.collection.objects); cam=kit.CAM; kit.CAM=((lambda t:((.001,0,0),(0,.35,-9))),None)
    say(2,[('दिन',0,-.62,.62,.24,WH,dict(until=4)),('भर',1,.02,.62,.4,GOLD,dict(until=4,em=.5)),('शोर',2,.62,.62,.36,WH,dict(until=4)),('बहुत',3,0,.28,.46,WH,dict(until=4)),('अख़बार',4,0,.72,.6,WH),('सारे',5,0,.36,.66,RED,dict(em=.6)),('झूठे',6,0,-.58,.6,WH,dict(mode='rise'))],7)
    for o in set(kit.S.collection.objects)-keep: M_=o.matrix_world.copy(); o.parent=e; o.matrix_basis=M_
    kit.CAM=cam
def s3(t0,t1):
    setup([(-1,'#7a4a3a'),(-.02,'#ffb15a'),(.1,'#ff8a5c'),(.3,'#c75a86'),(.65,'#5a3f94'),(1,'#33307a')],dict(col='#f09a62',near=20,far=100,max=.85),((66,0,150),'#ffb070',3.4,3))
    b=Boxes()
    for x in np.arange(-24,24,.8):
        for y in np.arange(-7,46,.8):
            z=.0 if y<4 else (.10*(y-4)+1.1*math.sin(x*.28+y*.1))*min(1,(y-4)/8); b.add((x,y,z-1+rng.uniform(-.04,.04)),(.79,.79,2),['#c98a2e','#d9a03a','#b87a2c','#9fa03c'][int(rng.integers(4))])
    for _ in range(22): x=rng.uniform(-20,20); y=rng.uniform(10,40); tree(b,(x,y,.1*(y-4)),rng.uniform(2,3.4),rng.uniform(1,1.6),['#a8552b','#8a6a2c','#c46a30'],.36)
    b.build(); n=2600; q=np.c_[rng.uniform(-9,9,n),rng.uniform(-5,8,n)]; vox(np.c_[q,np.full(n,.12)],np.array([C(['#e8b84a','#d79b35','#f3d070'][i%3]) for i in range(n)]),rng.uniform(.25,.42,n),scale=(.1,.1,1),sway=(.05,0,0))
    moon((0,60,10.5),7.5,.8,'#ffdf80',3)
    m=Person(False,(-1.85,0,0),rz=1.0); g=Person(True,(1.85,0,0),rz=-1.0); m.pose(armR=(2.0,0,.35)); g.pose(armL=(2.0,0,-.35)); m.sway(t0,t1); g.sway(t0,t1)
    B=Boxes().add((-1.25,-.35,1.52),(.24,.24,.24),'#ff4a4a',.2).add((1.25,-.35,1.52),(.24,.24,.24),'#2fc4b2',.2); B.build()
    u=np.linspace(0,1,70); st=np.c_[-1.15+2.3*u,np.full(70,-.35),1.52-.16*np.sin(u*pi)]; vox(st,np.tile((1,1,1,.8),(70,1)),.04,sway=(0,0,.025),freq=22)
    for k,(s,_) in enumerate(LN[3]):
        P=np.array([(x*.17,0,z*.17) for x,z in heart2d(8)]); vox(P+[1.1,-.4,1.52],np.tile((*C(RED),1.6),(len(P),1)),.05,t0=s-.1,d0=.5,off=0,t1=s+.05,d1=1.1,out=(-2.2,0,.0))
    camera(lambda t:mix(t,[(t0,(-1.2,-8.6,1.5),(0,0,2.3)),(t1,(1.0,-7.4,1.6),(0,0,2.35))]),t0,t1,(0,0,-5),(-1.6,0,0)); drift(90,(-8,-5,0),(16,12,8),['#ffe9a8','#ffd070'],.05,(.4,0,.35),2.5)
    say(3,[('सुन',0,-.45,.62,.3,WH,dict(until=2)),('लो',1,.25,.62,.46,WH,dict(until=2)),('धीमे',2,0,.68,.62,RED,dict(em=.6)),('से',3,-.26,.3,.42,WH),('बोलूँ',4,.42,.3,.26,WH)],7.6)
def s4(t0,t1):
    setup([(-1,'#120610'),(-.02,'#5a1a2a'),(.2,'#3a1030'),(1,'#0f0618')],dict(col='#3a1020',near=16,far=70,max=.9),((42,0,-30),'#ffd0a0',1.5,4))
    P=[];Q=[]
    for x in np.arange(-6.4,6.5,.2):
        for y in np.arange(-6.4,6.5,.2):
            r=math.hypot(x,y)
            if r<6.3:
                c='#d3222f' if r<1.9 else ('#24202b' if int(r*5)%3 else '#4a4354'); 
                if 1.55<r<1.75: c='#ffd24a'
                P.append((x,y,-.1+(.03 if int(r*5)%3 else 0))); Q.append((*np.array(C(c))*(1.6 if abs(math.atan2(y,x)%pi-.6)<.22 else 1),0))
    d=vox(P,Q,.2); bake(d,lambda t:dict(rotation_euler=(0,0,-t*1.1)),t0,t1)
    b=Boxes(); ground(b,-14,14,-12,22,1,['#5a2a1c','#6b3320','#4d2318'],z=-.35)
    for k in range(26):
        u=k/25; r=.35+2.9*u**2.2; cx,cy,cz=(3.6-1.3*u,8.5-3.2*u,3.0+2.2*u); n=int(10+r*13)
        for i in range(n): a=i*2*pi/n; b.add((cx+r*math.cos(a),cy-.3*r*0,cz+r*math.sin(a)),(.36,.3,.36),'#b8701a' if (i//3)%2 else '#935210',.02,j=.04)
    for k in range(14): b.add((3.4+math.sin(k*.22)*.5,8.7,.0+k*.25),.34,'#d98f1c')
    b.add((3.6,8.8,.2),(4,3,1.1),'#7a2f1c').add((3.6,8.8,.85),(4.3,3.3,.2),'#a5482a'); b.build()
    e=empty(loc=(0,0,.05)); bake(e,lambda t:dict(rotation_euler=(0,0,-t*1.1)),t0,t1)
    m=Person(False,(-.42,0,0),rz=pi/2); g=Person(True,(.42,0,0),rz=-pi/2); m.root.parent=e; g.root.parent=e
    for p in(m,g): p.walk(t0,t1,2.4,.25,bob=.07)
    for i,(q,p) in enumerate(((1,m),(0,g))): [bake(p.arm[j],lambda t,j=j:dict(rotation_euler=(1.35+.12*math.sin(t*5+j),0,0)),t0,t1) for j in(0,1)]
    lamp((-3,-5,5),'#ffd0a0',1300,.6); lamp((4,-2,3.5),'#ff5a7a',420,.6); lamp((0,3,6),'#ffe0a0',500,.6)
    camera(lambda t:((6.6*math.sin(-.35+.16*(t-t0)),-7.4*math.cos(-.35+.16*(t-t0)),2.7),(.2,0,2.25)),t0,t1,(1.6,0,0),(0,1.4,0)); drift(120,(-7,-6,0),(14,14,9),['#ffd24a','#ff8a5a'],.06,(.2,.2,.5),3)
    say(4,[('गोल',0,-.42,.66,.4,WH,dict(until=2)),('गोल',1,.42,.66,.4,WH,dict(until=2)),('घूमे',2,-.42,.7,.34,WH),('मेरा',3,.38,.7,.4,WH),('ग्रामोफ़ोन',4,0,.44,.88,RED,dict(em=.9))],6.6)
def s5(t0,t1):
    setup([(-1,'#ffd9c4'),(-.05,'#ffcf9a'),(.1,'#ff9a98'),(.35,'#8f7fe0'),(1,'#3a55c8')],dict(col='#ffb89a',near=22,far=120,max=.8),((52,0,48),'#ffd9b0',3.6,3))
    e=empty(); b=Boxes()
    for y in np.arange(-3,3,.2):
        u=(y+3)/6; w=.2+u*2.6           # nose at -Y, tail at +Y
        for x in np.arange(0,w,.2):
            for s in(-1,1): b.add((s*(x+.1),y,.05+x*.16),(.195,.195,.08),'#ffffff' if int(x*5+y*5)%7 else '#cfe0ff',.1)
        b.add((0,y,-.12-.22*u),(.12,.2,.35+.45*u),'#dfe8fa')
        if int(y*5)%5==0: [b.add((s*w*.95,y,.09+w*.16),(.18,.18,.05),RED,.2) for s in(-1,1)]
    b.build('plane',e); m=Person(False,(-.5,1.0,-.42)); g=Person(True,(.5,1.4,-.38)); 
    for p in(m,g): p.root.parent=e; p.pose(legL=(1.4,0,0),legR=(1.4,0,0))
    g.pose(armL=(2.9,-.65,0),armR=(2.9,.65,0)); m.pose(armR=(2.9,.6,0),armL=(.6,0,0)); g.sway(t0,t1,.09,2); m.sway(t0,t1,.09,2)
    bake(e,lambda t:dict(location=(.4*math.sin(t*1.1),0,1.2+.3*math.sin(t*1.6)),rotation_euler=(.12+.05*math.sin(t*1.3),.2*math.sin(t*1.1+1),.12*math.sin(t*.8))),t0,t1)
    for k in range(34):
        c=Boxes(); r=rng.uniform(1.2,3.2); x=rng.choice([-1,1])*rng.uniform(3.5,20); z=rng.uniform(-6,-1.5) if k<24 else rng.uniform(4,12)
        for j in range(3): blob(c,((j-1)*r*.9,rng.uniform(-.5,.5),0),(r*(1 if j==1 else .7),r*.8,r*(.6 if j==1 else .42)),['#ffffff','#fff0ea','#ffe6e6'],.42,.1,.12)
        o=c.build(); y0=rng.uniform(-10,70); bake(o,lambda t,x=x,y0=y0,z=z:dict(location=(x,(y0+13*(t-t0)+10)%80-10,z)),t0,t1)
        for fc in []: pass
    c=Boxes(); [blob(c,(rng.uniform(-30,30),rng.uniform(5,70),-9),(6,6,2),['#ffffff','#ffeef0'],1.0,.1,.15) for _ in range(34)]; c.build()
    for k in range(7):
        q=empty(); B=Boxes().add((0,0,0),(.16,.5,.14),'#ffffff'); B.build('bird',q); W=[]
        for s in(-1,1): w=empty(q); Boxes().add((s*.32,0,0),(.6,.26,.06),'#ffffff').add((s*.68,.05,0),(.2,.18,.06),'#40405a').build('wing',w); W.append((s,w))
        p=(rng.uniform(-3.4,3.4),rng.uniform(4,9),rng.uniform(4.6,7)); bake(q,lambda t,p=p,k=k:dict(location=(p[0]+.5*math.sin(t+k),p[1],p[2]+.3*math.sin(t*1.4+k))),t0,t1)
        for s,w in W: bake(w,lambda t,s=s,k=k:dict(rotation_euler=(0,s*.7*math.sin(t*10+k),0)),t0,t1)
    camera(lambda t:mix(t,[(t0,(-2.4,-8.4,2.6),(0,.6,2.5)),(t1,(2.2,-7.6,2.0),(0,.6,2.8))]),t0,t1,(0,-1.4,0),(0,-1.5,0)); vox(np.c_[rng.uniform(-6,6,60),rng.uniform(-8,12,60),rng.uniform(-2,8,60)],(1,1,1,.4),.03,scale=(1,18,1),vel=(0,16,0),wrap=((-6,-8,-2),(12,20,10)))
    say(5,[('ऊपर',0,0,.74,.42,RED,dict(until=3,out='wind')),('बादल',1,-.2,.38,.5,WH,dict(until=3,out='wind')),('में',2,.55,.38,.24,WH,dict(until=3,out='wind')),('तैर',3,-.18,.58,.64,RED,dict(em=.4,out='wind',mode='left')),('चले',4,.62,.58,.32,RED,dict(em=.4,out='wind',mode='left'))],7.6)
def s6(t0,t1):
    setup([(-1,'#04161c'),(0,'#0a2a36'),(1,'#0c3b4a')],None,((28,14,0),'#a8c8ff',1.7,3)); b=Boxes(); n=31; c=1.0; cells={}
    sh=lambda x,y,k=1.:((x/k)**2+(y/k)**2-1)**3-(x/k)**2*(y/k)**3<0
    ground(b,-24,24,-26,28,1,['#2b5d50','#2f6656','#27564b'],z=0)
    for i in range(-15,16):
        for j in range(-17,17):
            x,y=i/12.5,j/12.5+.05; ring=sum(sh(x,y,k) for k in(.22,.42,.62,.82,1.02))
            inner=sum(sh(x,y,k-.09) for k in(.22,.42,.62,.82,1.02)); wall=ring!=inner; cells[i,j]=ring
            gap=(abs(x)<.07 and (ring%2==0)) or (abs(y+.1)<.06 and ring%2==1)
            if wall and not gap:
                b.add((i,j,.75),(1,1,1.5),['#1f8a4c','#23994f','#1a7a44'][int(rng.integers(3))])
                for q in range(3): b.add((i+rng.uniform(-.4,.4),j+rng.uniform(-.4,.4),1.52),.24,'#2fb45f' if rng.random()<.72 else '#ff6f9f',0 if rng.random()<.8 else .3)
            elif ring: b.add((i,j,.03),(.97,.97,.08),['#d9b98a','#cfae80','#e2c596'][int(rng.integers(3))])
    b.build()
    for a in range(0,360,30):
        q=math.radians(a); x=16*math.sin(q)**3*.86; y=(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q))*.86; Boxes().add((x,y,1.7),.5,'#ffd070',7).build(); 
    for p in((-7,6),(7,6),(0,-8),(0,2)): lamp((*p,4.5),'#ffc070',420,.5)
    # boy runs a lane between hedge rings, hopelessly round and round
    m=Person(False); m.walk(t0,t1,3.2,.8); Boxes().add((0,.02,.6),(.54,.52,.2),'#ffffff',.9).add((0,.02,.72),(.4,.4,.08),RED,.6).build('cap',m.head)
    def lane(q,k=.475):
        a=pi/2-q; r=.2
        while sh(r*math.cos(a),r*math.sin(a)) and r<1.6: r+=.01
        return Vector((k*r*math.cos(a)*12.5,(k*r*math.sin(a)-.05)*12.5,.07))
    def path(t):
        q=(t-t0)*.95+2.2; P=lane; d=P(q+.05)-P(q); return dict(location=P(q),rotation_euler=(0,0,math.atan2(d.y,d.x)+pi/2),scale=(2.3,)*3)
    bake(m.root,path,t0,t1); L=lamp((0,0,3),'#fff0d0',700,.4); bake(L,lambda t:dict(location=path(t)['location']+Vector((0,-1,4))),t0,t1)
    camera(lambda t:mix(t,[(t0,(0,-7,27),(0,2.6,0)),(t1,(0,-11,31),(0,3.4,0))]),t0,t1,(0,1.5,0),(0,0,7),roll=lambda t:.10*math.sin((t-t0)*.7)); drift(90,(-12,-14,2),(24,28,14),['#fff2b0'],.09,(.2,.2,.3),4)
    say(6,[('ये',0,-.62,.72,.24,WH,dict(until=4)),('गली',1,.02,.72,.4,GOLD,dict(until=4,em=.5)),('वो',2,.62,.72,.36,WH,dict(until=4)),('गली',3,0,.02,.54,WH,dict(until=4)),('दिल',4,0,.74,.6,WH),('भूलभुलैया',5,0,.02,.66,RED,dict(em=.7)),('है',6,0,-.58,.5,WH)],17,)
def s7(t0,t1):
    setup([(-1,'#1a1030'),(-.02,'#6a3a70'),(.1,'#3a2f80'),(.45,'#141a55'),(1,'#080c30')],dict(col='#43306e',near=18,far=100,max=.85),((55,0,-40),'#b8c4ff',2.0,4)); b=Boxes()
    for x in np.arange(-22,22,.7):
        for y in np.arange(-8,46,.7): z=.7*math.sin(x*.3+1)*math.sin(y*.22)+(.0 if y<6 else .07*(y-6)); b.add((x,y,z*min(1,max(0,(abs(x+1.2)+max(0,y)-2)/5))-1),(.69,.69,2),['#c98f6a','#d59b74','#bd845f'][int(rng.integers(3))],j=.03)
    b.build(); stars(420,em=6); P=[];Q=[]; c=.17
    for i in range(-17,18):
        for j in range(-17,18):
            x,z=i*c,j*c
            if x*x+z*z<2.7**2 and (x+.35)**2+(z-1.25)**2>2.35**2:
                for d in(0,1): P.append((x,d*c,z)); Q.append((*np.array(C('#ffe39a'))*rng.uniform(.88,1.08),1.0))
    e=empty(); mo=vox(P,Q,c*.97); mo.parent=e; g=Person(True,(-.35,0,-1.78)); g.root.parent=e; g.pose(legL=(1.35,0,0),legR=(1.35,0,0),armL=(.4,0,-.5),armR=(.4,0,.5),head=(.3,0,-.25)); g.sway(t0,t1)
    bake(e,lambda t:dict(location=(.75,3,4.0+.12*math.sin(t*1.5)),rotation_euler=(0,.09*math.sin(t*1.7),0)),t0,t1)
    for i in(0,1): bake(g.leg[i],lambda t,i=i:dict(rotation_euler=(1.2+.3*math.sin(t*3+i*2),0,0)),t0,t1)
    u=np.arange(0,4,.13); vox(np.c_[np.full(len(u),.75),np.full(len(u),3),6.8+u*2],(1,.95,.7,1),.05)
    m=Person(False,(-1.35,-.3,0),rz=pi-.75); a=LN[7][2][0]; bake(m.arm[1],lambda t:dict(rotation_euler=(2.4*ss(a-.4,a+.1,t),0,.0)),t0,t1); m.pose(head=(-.4,0,0)); lamp((.6,.6,4.4),'#ffe0a0',520,1); lamp((-2.5,-4,3),'#ffb890',150,.6)
    ed=[(math.sin(q)**3,(13*math.cos(q)-5*math.cos(2*q)-2*math.cos(3*q)-math.cos(4*q))/16) for q in np.linspace(0,2*pi,44,endpoint=False)]; n=len(ed)
    ang=np.array([(math.atan2(x,z)%(2*pi))/(2*pi) for x,z in ed]); a2=LN[7][3][0]; vox([(x*5.2,40,24.5+z*4.4) for x,z in ed],np.tile((1,.55,.65,7),(n,1)),.55,t0=a2-.3+ang*.5,d0=.35,off=rng.normal(size=(n,3))*6)
    camera(lambda t:mix(t,[(t0,(-.6,-9.6,1.9),(-.2,0,3.5)),(t1,(.2,-8.9,1.5),(-.1,0,3.9))]),t0,t1,(0,0,-5),(0,1.4,0)); drift(60,(-7,-5,0),(14,12,9),['#ffe9a8'],.05,(.1,0,.25),4)
    say(7,[('चाँद',0,-.45,.74,.28,WH,dict(until=2)),('पर',1,.25,.74,.42,WH,dict(until=2)),('बैठी',2,-.0,.7,.56,GOLD,dict(em=.8)),('रात',3,-.3,-.66,.46,WH,dict(dist=4.4)),('हँसी',4,.44,-.66,.3,WH,dict(dist=4.4))],7.4)
def s8(t0,t1):
    setup([(-1,'#23263a'),(-.02,'#8a7f9a'),(.12,'#7a84b4'),(.5,'#39508e'),(1,'#1d2c5e')],dict(col='#7f7c9c',near=16,far=75,max=.95),((46,0,-32),'#fff0dc',3.0,3)); b=Boxes(); ground(b,-14,14,-14,34,.8,['#4c4f62','#565a6e','#444759'],z=-.06)
    for k in range(16): s=(-1,1)[k%2]; house(b,s*(8.5+rng.uniform(0,1.5)),2+k*2.1,4,4,rng.uniform(5,9),['#5b5f78','#6a6680','#565a74'][k%3],.35,side=-s)
    b.build(); v=1.05; y=lambda t:5.0-v*(t-t0); g=Person(True); T0=LN[8][1][0]; sp=2.0; g.walk(t0,t1,sp,.55,path=lambda t:dict(location=(0,y(t),.0)))
    st=[T0+k*.5 for k in range(int((t1-T0)/.5)+1)]; cell=.4; P=[];Q=[];Z=[];F=[];FC=[];FT=[]
    for i in range(-16,17):
        for j in range(-22,28):
            px,py=i*cell,j*cell; tt=min(s+math.hypot(px-(.13,-.13)[k%2],py-(y(s)-.3))/(3.2+k*.8) for k,s in enumerate(st)); tt+=rng.uniform(0,.15)
            if tt<t1: P.append((px,py,0.02)); Z.append(tt); Q.append((*C(['#3fae5a','#4fc06a','#6fd07a','#38a055'][int(rng.integers(4))]),.0))
            if tt<t1 and rng.random()<.42 and abs(px)>.35:
                h=rng.uniform(.28,.55); c=C([PINK,GOLD,'#ffffff','#ff4538','#c77dff'][int(rng.integers(5))])
                for dx,dy in((0,0),(1,0),(-1,0),(0,1),(0,-1)): F.append((px+dx*.1,py+dy*.1,h)); FC.append((*(C('#ffd24a') if dx==dy==0 else c),.25)); FT.append(tt+.15)
                F.append((px,py,h*.55)); FC.append((*C('#2a8a40'),0)); FT.append(tt+.1)
    vox(P,Q,cell*.98,t0=np.array(Z),d0=.35,off=(0,0,-.5),scale=(1,1,.35)); vox(F,FC,.1,t0=np.array(FT),d0=.45,off=(0,0,-.6),sway=(.02,.01,0))
    camera(lambda t:((1.1*math.sin((t-t0)*.4-.6),y(t)-6.7+.5*ss(t0,t1,t),.95+.5*ss(t0,t1,t)),(0,y(t),1.75)),t0,t1,(0,-1.4,0),(0,0,4)); drift(100,(-6,-8,0),(12,18,7),['#ffd0de','#fff0b0'],.06,(.3,0,.5),1)
    say(8,[('तुम',0,0,0.72,0.36,WH,dict(until=3)),('चली',1,-.18,.32,.56,GOLD,dict(em=.6,until=3,mode='drop')),('तो',2,.6,.32,.26,WH,dict(until=3)),('फूल',3,0,.74,.4,WH,dict()),('खिले',4,-.16,.38,.58,'#6fe07a',dict(em=.5,mode='rise')),('यहाँ',5,.6,.38,.28,WH,dict())],7.5)
def beat(t,p=.581,t0=0): x=((t-t0)%p)/p; return math.exp(-x*7)+.55*math.exp(-abs(x-.28)*16)
def s9(t0,t1):
    setup([(-1,'#120205'),(0,'#3a060e'),(1,'#1a0308')],dict(col='#1c0207',near=9,far=36,max=.96),None); b=Boxes()
    for z in np.arange(-2,34,1.5):   # ribs of a palace: arches receding
        r=5.2+rng.uniform(-.1,.1); N=30
        for i in range(N+1):
            a=-.35+i*(pi+.7)/N; b.add((r*math.cos(a),z,1.5+r*math.sin(a)*1.35),(.62,.55,.62),'#b0383c' if int(z/1.5)%2 else '#8a2430',rz=0)
            b.add(((r+.7)*math.cos(a),z+.75,1.5+(r+.7)*math.sin(a)*1.35),(.8,1,.8),'#4a0f18')
    ground(b,-6,6,-6,34,.75,['#5a1a20','#6b2028','#4c141a'],z=-.3); b.build(); P=[];Q=[]
    for x,z in heart2d(27):
        e=max(0,1-(x*x+(z-.1)**2)*.62)
        for d in range(-int(1+4*e),int(2+4*e)): P.append((x*2,d*.185,z*2)); s=rng.uniform(.82,1.1); Q.append((*np.array(C('#ff2036'))*s,.55))
    h=vox(P,Q,.18); p=LN[9][3][0]; bake(h,lambda t:dict(location=(0,9,3.1),scale=(1+.14*beat(t,.581,p),)*3,rotation_euler=(0,0,.25*math.sin(t*1.4))),t0,t1)
    hl=lamp((0,5.6,3.2),'#ff4050',900,1.2)
    for f in range(int(t0*30),int(t1*30)+2): hl.data.energy=500+1500*beat(f/30,.581,p); hl.data.keyframe_insert('energy',frame=f)
    lamp((0,-3,5.5),'#ffb070',420,.6); lamp((-3,14,4),'#ff7040',500,.8); lamp((3,18,4),'#ff7040',500,.8)
    for k in range(34):  # bells ring when the big word lands
        s=(-1,1)[k%2]; x=s*(1.9+(k%7)*.36); y=1.5+(k*1.9)%11; e=empty(loc=(x,y,7.6)); L=rng.uniform(2.4,4.8); B=Boxes()
        for q in np.arange(0,L,.16): B.add((0,0,-q),(.045,.045,.12),'#e8b060',.2)
        blob(B,(0,0,-L-.2),.27,['#ffc83a','#ffb020','#ffe070'],.12,.05,.35); B.add((0,-.02,-L-.42),(.3,.3,.06),'#6a3a10'); B.build('bell',e)
        bake(e,lambda t,k=k:dict(rotation_euler=(.03*math.sin(t*3+k),(.03+.26*ss(p-.2,p+.1,t)*math.exp(-max(0,t-p)*.5))*math.sin(t*13+k*1.7),0)),t0,t1)
    for j in range(7):   # sound rings
        tt=p+j*.35; a=np.linspace(0,2*pi,90,endpoint=False); R=np.c_[np.cos(a),np.zeros(90),np.sin(a)]; vox(R*2.2+[0,8.2,3.1],np.tile((1,.72,.25,3),(90,1)),.09,t0=tt,d0=.1,off=0,t1=tt+.02,d1=1.3,out=R*7+[0,-5,0])
    camera(lambda t:mix(t,[(t0,(0,-4.6,2.3),(0,9,3.2)),(p,(.4,-3.6,2.5),(0,9,3.3)),(t1,(-.2,-2.6,2.6),(0,9,3.4))]),t0,t1,(0,0,-5),(0,0,6)); drift(110,(-4,-3,0),(8,16,8),['#ffc050','#ff7050'],.05,(.1,0,.4),4)
    say(9,[('दिल',0,-.24,.64,.42,WH,dict(until=3)),('में',1,.55,.64,.22,WH,dict(until=3)),('कोई',2,0,-.5,.44,WH,dict(until=3)),('घुँघरू',3,0,0.6,0.62,GOLD,dict(em=.8)),('बजे',4,0,-.52,.4,WH,dict())],6.4)
def petal(b,H,W,cols,tip=.0,cell=.14):
    """curved petal in local XZ, base at the origin, bulging toward -Y"""
    for z in np.arange(0,H,cell):
        u=z/H; w=W*(math.sin(pi*min(1,u*.92+.06))**.8); y=-(.95*math.sin(pi*u**.85))*H*.27
        for x in np.arange(-w,w+.001,cell):
            k=(x/max(W,.01))**2; b.add((x,y+k*.55*W,z),(cell*.99,cell*.8,cell*1.25),lerp(cols[0],cols[1],min(1,u*1.1)),.06+.12*u,j=.035)
def s10(t0,t1):
    setup([(-1,'#0b1238'),(-.02,'#3a3f8e'),(.15,'#25307c'),(.5,'#0e1650'),(1,'#060a2c')],dict(col='#252d74',near=20,far=100,max=.8),((48,0,-35),'#b4c6ff',2.4,4)); stars(420,em=6); moon((13,60,22),6,.6,'#fff0c8',3)
    a,o=LN[10][1][0],LN[10][5][0]; cols=(C('#ff4f94'),C('#ffd3e2')); B=empty(loc=(0,3,1.1)); k_=lambda t:ss(a-.3,o+.5,t)
    for ring,(n,H,W,op,z) in enumerate(((6,3.5,1.02,1.38,0),(5,3.1,.86,.95,.1))):
        for i in range(n):
            pv=empty(B); pv.rotation_euler=(0,0,i*2*pi/n+ring*.5); h=empty(pv,(0,-.16-.0*ring,z)); b=Boxes(); petal(b,H,W,cols); b.build('petal',h); bake(h,lambda t,op=op,i=i:dict(rotation_euler=(-.10+(op+.1)*ss(0,1,k_(t)*1.15-.03*i),0,0)),t0,t1)
    b=Boxes()
    for i in range(6): q=i*pi/3; [b.add((math.cos(q)*r,3+math.sin(q)*r,1.0+.12*r*r),(.3,.3,.14),'#2f9a55',rz=q) for r in np.arange(.1,1.4,.2)]
    for z in np.arange(-1,1,.2): b.add((.1*math.sin(z*2),3,z),(.26,.26,.22),'#2a8a4a')
    for _ in range(85): x,y=rng.uniform(-12,12),rng.uniform(-4.5,24); blob(b,(x,y,-1.1),(rng.uniform(1.4,2.8),1.6,.9),['#c9d0ff','#b4bcf4','#dfe2ff'],.34,.1,.05)
    # the dreamer, asleep on a charpai
    for x in(-1.35,1.05):
        for y in(-1.5,-.6): b.add((x,y,.2),(.14,.14,.6),'#6b3a20')
    b.add((-.15,-1.05,.42),(2.5,.98,.12),'#e6d3a8').add((-1.05,-1.05,.55),(.5,.7,.16),'#ffffff')
    for i in range(7):
        for j in range(5): b.add((-.25+i*.2,-1.45+j*.2,.72),(.195,.195,.34),['#c23a4a','#f2b84a','#2f8f9a','#f3e6cf'][(i+j*2)%4])
    b.build(); m=Person(False); m.root.location=(1.0,-1.05,.68); m.root.rotation_euler=(-pi/2,0,pi/2); m.root.scale=(.97,)*3; m.pose(head=(0,0,-.8)); E=Boxes(); [E.add((x*.1,-.222,.24),(.125,.035,.135),SKIN,j=0).add((x*.1,-.243,.2),(.11,.01,.025),'#15100f',j=0) for x in(-1,1)]; E.build('lids',m.head)
    g=Person(True,(0,3,1.3)); g.pose(armL=(.25,0,-.3),armR=(.25,0,.3)); g.sway(t0,t1); bake(g.root,lambda t:dict(scale=(max(.02,1.05*ss(.25,.8,k_(t))),)*3,location=(0,3,1.35+.95*ss(.3,1,k_(t))+.04*math.sin(t*2))),t0,t1)
    bake(g.arm[0],lambda t:dict(rotation_euler=(.2+2.6*ss(o-.3,o+.6,t),-.6*ss(o-.3,o+.6,t),0)),t0,t1); bake(g.arm[1],lambda t:dict(rotation_euler=(.2+2.6*ss(o-.3,o+.6,t),.6*ss(o-.3,o+.6,t),0)),t0,t1)
    L=lamp((0,1.6,3.0),'#ffd0a8',500,.7)
    for f in range(int(t0*30),int(t1*30)+2): L.data.energy=60+170*k_(f/30); L.data.keyframe_insert('energy',frame=f)
    lamp((-2.5,-4.5,3.2),'#a8b8ff',160,.8); n=160; q=rng.uniform(0,2*pi,n); r=rng.uniform(.3,1,n); vox(np.tile((0,3,2.4),(n,1)),np.tile((1,.8,.6,3),(n,1)),rng.uniform(.03,.09,n),t0=a+rng.uniform(.2,1.2,n),d0=.1,t1=a+rng.uniform(.3,1.6,n),d1=3.2,out=np.c_[np.cos(q)*5*r,np.sin(q)*4*r,rng.uniform(1,6,n)],sway=.05)
    camera(lambda t:mix(t,[(t0,(-.4,-7.6,1.6),(0,2,3.0)),(o,(.2,-6.0,2.5),(0,2.4,3.6)),(t1,(.3,-5.2,3.0),(0,2.6,3.5))]),t0,t1,(0,0,-5),(1.6,0,0)); drift(90,(-7,-4,0),(14,14,9),['#ffd6e6','#ffffff'],.06,(.2,0,-.3),1)
    say(10,[('बंद',0,-.36,.76,.46,WH,dict(until=2)),('कली',1,.42,.76,.46,PINK,dict(em=.6,until=2)),('ने',2,-.55,0.7,0.22,WH,dict()),('आँखें',3,.28,0.7,0.42,GOLD,dict(em=.7)),('खोल',4,-.38,0.36,0.22,WH,dict()),('दीं',5,.3,0.36,0.3,PINK,dict(em=.6))],7)
def s11(t0,t1):
    setup(NIGHT,dict(col='#2a2f6c',near=40,far=190,max=.75),((50,0,-35),'#9fb4ff',1.7,4)); bay(); stars(); moon((0,30,14.5),5,.45,'#ffd9a8',2.5); Y=-32.2; h=LN[11][3][0]
    m=Person(False,(-.42,Y,.2),rz=pi/2-.45); g=Person(True,(.42,Y,.2),rz=-pi/2+.45); m.sway(t0,t1,.03); g.sway(t0,t1,.03)
    for i in(0,1): bake(g.arm[i],lambda t,i=i:dict(rotation_euler=(.2+1.5*ss(h-.6,h,t),0,(-.0,.0)[i])),t0,t1); bake(m.arm[i],lambda t,i=i:dict(rotation_euler=(.2+1.0*ss(h-.3,h+.4,t),0,0)),t0,t1)
    bake(m.root,lambda t:dict(location=(-.55+.17*ss(h-.4,h+.5,t),Y,.2)),t0,t1); bake(g.root,lambda t:dict(location=(.55-.17*ss(h-.4,h+.5,t),Y,.2)),t0,t1)
    # night petals whirl in and thread themselves into one garland round both of them
    F=[];Q=[];T=[];O=[]; n=46
    for i in range(n):
        q=2*pi*i/n; c=np.array((.86*math.cos(q),Y+.40*math.sin(q)-.02,1.42-.42*(.5-.5*math.sin(q))-(.12 if math.sin(q)<0 else 0))); col=C(['#ffffff','#ff9a1f','#ff5a8a','#ffffff'][i%4]); of=np.array((rng.normal()*4,-1.5+rng.normal(),rng.uniform(1,5))); tt=LN[11][1][0]-.2+rng.uniform(0,.2)+(h-LN[11][1][0])*i/n
        for d in((0,0,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0)): F.append(c+np.array(d)*.05); Q.append((*(C('#ffd24a') if d==(0,-1,0) else col),.35)); T.append(tt); O.append(of)
    vox(F,Q,.058,t0=np.array(T),d0=.9,off=np.array(O),spin=2)
    lamp((0,-36,3.4),'#ffd9a0',430,.5); lamp((-3,-34,2.8),'#ff9a80',150); drift(160,(-7,-39,0),(14,12,9),['#ffd9e2','#ffffff','#ffb0c4'],.07,(.5,0,-.6),.5)
    # everything that glitters: lights of the bay swell for the Queen's Necklace reveal
    te=LN[11][4][1]; rs=LN[11][4][1]+.27; a=np.radians(np.arange(-135,136,3.2)); vox(np.c_[np.cos(a)*33,np.sin(a)*33,np.full(len(a),3.3)],np.tile((1,.8,.42,8),(len(a),1)),1.15,t0=rs+.55+np.abs(np.degrees(a)+90)/225*1.3,d0=.35)
    camera(lambda t:mix(t,[(t0,(-.6,Y-6.6,1.7),(0,Y,2.25)),(h+.2,(.2,Y-5.2,1.8),(0,Y,2.2)),(rs,(.3,Y-5.0,1.8),(0,Y,2.2)),(t1-.3,(1,-84,58),(1,-5,0)),(t1,(1,-85,59),(1,-5,0))]),t0,t1,(-1.6,0,0),None,shake=.015)
    say(11,[('रोशनी',0,-.5,.74,.3,WH),('का',1,0,.74,.3,WH),('यह',2,.5,.74,.24,WH),('हार',3,-.2,.42,.44,RED,dict(em=.9,mode='drop')),('तेरा',4,.45,.42,.34,WH)],5.4,t1=rs+.6)
SH=[s0,s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11]
