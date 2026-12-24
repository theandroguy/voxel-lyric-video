import bpy,json,math,numpy as np,colorsys,os
from mathutils import Vector,Matrix,Euler
D=os.environ['PROJ']; FPS=30   # PROJ = songs/<name>, set by make.py
GL=json.load(open(D+'/glyphs.json')); rng=np.random.default_rng(7)
def hexc(h):
    h=h.lstrip('#'); return tuple(((c/12.92) if c<=.04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2],16)/255 for i in (0,2,4)))
def C(c): return hexc(c) if isinstance(c,str) else tuple(c)
def ss(a,b,x):
    x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(np.asarray(a,float)*(1-k)+np.asarray(b,float)*k)
S=None; FOG=dict(col=(0,0,0),near=1e5,far=2e5); MATS={}
def link(o): S.collection.objects.link(o); return o
def material(kind):
    """kind: 'GEOMETRY' (box meshes) or 'INSTANCER' (gn voxels); alpha of col = emission."""
    if kind in MATS: return MATS[kind]
    m=bpy.data.materials.new(kind); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    a=n.new('ShaderNodeAttribute'); a.attribute_type=kind; a.attribute_name='col'
    p=n.new('ShaderNodeBsdfPrincipled'); p.inputs['Roughness'].default_value=.75; p.inputs['Specular IOR Level'].default_value=.25
    l.new(a.outputs['Color'],p.inputs['Base Color']); l.new(a.outputs['Color'],p.inputs['Emission Color']); l.new(a.outputs['Alpha'],p.inputs['Emission Strength'])
    cd=n.new('ShaderNodeCameraData'); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=FOG['near']; mr.inputs['From Max'].default_value=FOG['far']; mr.inputs['To Max'].default_value=FOG.get('max',.95)
    l.new(cd.outputs['View Distance'],mr.inputs['Value'])
    e=n.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*C(FOG['col']),1)
    x=n.new('ShaderNodeMixShader'); l.new(mr.outputs['Result'],x.inputs[0]); l.new(p.outputs[0],x.inputs[1]); l.new(e.outputs[0],x.inputs[2])
    o=n.new('ShaderNodeOutputMaterial'); l.new(x.outputs[0],o.inputs['Surface']); MATS[kind]=m; return m
CV=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])
CF=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
class Boxes:
    def __init__(s): s.p=[];s.s=[];s.c=[];s.r=[]
    def add(s,p,z,c,em=0,rz=0,j=.06):
        c=np.array(C(c))*(1+rng.uniform(-j,j)*2); s.p.append(p); s.s.append(z if hasattr(z,'__len__') else (z,)*3); s.c.append((*np.clip(c,0,1),em)); s.r.append(rz); return s
    def build(s,name='b',parent=None,loc=(0,0,0),rot=(0,0,0)):
        N=len(s.p); P=np.array(s.p,float)[:,None]; Z=np.array(s.s,float)[:,None]; v=CV[None]*Z; r=np.array(s.r,float)[:,None]
        co,si=np.cos(r),np.sin(r); v=np.stack([v[...,0]*co-v[...,1]*si,v[...,0]*si+v[...,1]*co,v[...,2]],-1)+P
        me=bpy.data.meshes.new(name); me.vertices.add(N*8); me.vertices.foreach_set('co',v.ravel().astype('f'))
        f=(CF[None]+np.arange(N)[:,None,None]*8).reshape(-1); me.loops.add(N*24); me.loops.foreach_set('vertex_index',f.astype('i'))
        me.polygons.add(N*6); me.polygons.foreach_set('loop_start',np.arange(0,N*24,4,dtype='i')); me.update(calc_edges=True)
        at=me.attributes.new('col','FLOAT_COLOR','FACE'); at.data.foreach_set('color',np.repeat(np.array(s.c),6,0).ravel().astype('f'))
        me.materials.append(material('GEOMETRY')); o=link(bpy.data.objects.new(name,me)); o.parent=parent; o.location=loc; o.rotation_euler=rot; return o
def vox(P,col,size=.1,t0=-99,d0=.4,off=0,t1=1e4,d1=.7,out=0,vel=0,sway=0,freq=2.,spin=0,scale=(1,1,1),wrap=None,rot=0,name='vox',loc=(0,0,0),orot=(0,0,0)):
    """Animated cube cloud (geometry nodes, evaluated on sub-frames so motion blur works).
    fly in from +off at t0, leave by +out at t1; drift vel (wrapped into wrap=(lo,size)); sway sine."""
    P=np.asarray(P,float).reshape(-1,3); N=len(P)
    def V(a): return np.broadcast_to(np.asarray(a,float),(N,3)).astype('f')
    def F(a): return np.broadcast_to(np.asarray(a,float),(N,)).astype('f')
    if isinstance(col,str) or (hasattr(col,'__len__') and len(np.shape(col))==1): col=np.tile((*C(col),0) if isinstance(col,str) or len(col)==3 else col,(N,1))
    col=np.asarray(col,float)
    if col.shape[1]==3: col=np.c_[col,np.zeros(N)]
    me=bpy.data.meshes.new(name); me.vertices.add(N); me.vertices.foreach_set('co',P.astype('f').ravel())
    for k,a in dict(off=off,out=out,vel=vel,sway=sway,spin=spin,rot0=rot).items(): me.attributes.new(k,'FLOAT_VECTOR','POINT').data.foreach_set('vector',V(a).ravel())
    for k,a in dict(t0=t0,d0=d0,t1=t1,d1=d1,size=size,ph=rng.uniform(0,6.28,N)).items(): me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',F(a))
    me.attributes.new('col','FLOAT_COLOR','POINT').data.foreach_set('color',col.astype('f').ravel())
    o=link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=orot
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    n=g.nodes; L=g.links
    def put(s,v):
        if hasattr(v,'links') or hasattr(v,'is_output'): L.new(v,s)
        else: s.default_value=v
    def M(op,*a,clamp=False):
        q=n.new('ShaderNodeMath'); q.operation=op; q.use_clamp=clamp
        for i,v in enumerate(a): put(q.inputs[i],v)
        return q.outputs[0]
    def VM(op,a,b=None,scale=None):
        q=n.new('ShaderNodeVectorMath'); q.operation=op; put(q.inputs[0],a)
        if b is not None: put(q.inputs[1],b)
        if scale is not None: put(q.inputs['Scale'],scale)
        return q.outputs[0]
    def A(k,t='FLOAT'):
        q=n.new('GeometryNodeInputNamedAttribute'); q.data_type=t; q.inputs['Name'].default_value=k; return q.outputs['Attribute']
    T=n.new('GeometryNodeInputSceneTime').outputs['Seconds']; VT='FLOAT_VECTOR'
    a=M('DIVIDE',M('SUBTRACT',T,A('t0')),A('d0'),clamp=True); ia=M('POWER',M('SUBTRACT',1.,a),3.); ea=M('SUBTRACT',1.,ia)
    b=M('DIVIDE',M('SUBTRACT',T,A('t1')),A('d1'),clamp=True); eb=M('POWER',b,1.6)
    p=n.new('GeometryNodeInputPosition').outputs[0]
    p=VM('ADD',p,VM('SCALE',A('vel',VT),scale=T))
    if wrap is not None:
        lo,sz=wrap; p=VM('ADD',VM('MODULO',VM('ADD',VM('MODULO',VM('SUBTRACT',p,tuple(lo)),tuple(sz)),tuple(sz)),tuple(sz)),tuple(lo))
    p=VM('ADD',p,VM('SCALE',A('off',VT),scale=ia)); p=VM('ADD',p,VM('SCALE',A('out',VT),scale=eb))
    p=VM('ADD',p,VM('SCALE',A('sway',VT),scale=M('SINE',M('ADD',M('MULTIPLY',T,freq),A('ph')))))
    r=VM('ADD',A('rot0',VT),VM('SCALE',A('spin',VT),scale=M('ADD',M('ADD',ia,eb),M('MULTIPLY',T,1. if np.any(vel) else 0.))))
    sc=M('MULTIPLY',A('size'),M('MULTIPLY',ea,M('SUBTRACT',1.,M('POWER',b,3.))))
    sp=n.new('GeometryNodeSetPosition'); gi=n.new('NodeGroupInput'); L.new(gi.outputs[0],sp.inputs['Geometry']); L.new(p,sp.inputs['Position'])
    mp=n.new('GeometryNodeMeshToPoints'); L.new(sp.outputs[0],mp.inputs[0])
    cu=n.new('GeometryNodeMeshCube'); cu.inputs['Size'].default_value=scale; sm=n.new('GeometryNodeSetMaterial'); L.new(cu.outputs[0],sm.inputs[0]); sm.inputs['Material'].default_value=material('INSTANCER')
    io=n.new('GeometryNodeInstanceOnPoints'); L.new(mp.outputs[0],io.inputs['Points']); L.new(sm.outputs[0],io.inputs['Instance']); L.new(r,io.inputs['Rotation'])
    cx=n.new('ShaderNodeCombineXYZ'); [L.new(sc,cx.inputs[i]) for i in range(3)]; L.new(cx.outputs[0],io.inputs['Scale'])
    go=n.new('NodeGroupOutput'); L.new(io.outputs[0],go.inputs[0]); o.modifiers.new('g','NODES').node_group=g; return o
def bake(o,fn,t0,t1,step=1):
    """fn(t)-> dict of loc/rot/scale"""
    for f in range(int(t0*FPS)-1,int(t1*FPS)+3,step):
        for k,v in fn(f/FPS).items(): setattr(o,k,v); o.keyframe_insert(k,frame=f)
def empty(parent=None,loc=(0,0,0)): o=link(bpy.data.objects.new('e',None)); o.parent=parent; o.location=loc; return o
SKIN='#c98655'
class Person:
    """facing -Y, feet at z=0, 1.85 tall"""
    def __init__(s,girl=False,loc=(0,0,0),rz=0,top=None,hair='#15100f'):
        s.root=empty(loc=loc); s.root.rotation_euler=(0,0,rz); s.hip=empty(s.root,(0,0,.72)); g=girl; top=top or ('#f2b21b' if g else '#b3263a'); leg='#c2186a' if g else '#efe6d2'
        b=Boxes(); b.add((0,0,.33),(.5,.28,.66),top); b.add((0,0,.70),(.17,.17,.1),SKIN)
        if g:
            b.add((0,0,-.12),(.54,.34,.3),leg).add((0,0,-.3),(.58,.38,.12),'#ffd24a')   # lehenga hem
            for k in range(6): b.add((-.2+k*.075,-.155,.6-k*.1),(.13,.05,.12),'#17a398')   # dupatta
            for k in range(5): b.add((.26,.12+.02*k,.55-k*.17),(.1,.09,.18),'#17a398')
        else:
            b.add((0,-.145,.4),(.05,.02,.5),'#ffd9a0').add((0,0,-.06),(.54,.31,.26),top).add((0,-.02,.63),(.3,.26,.07),'#7c1726')
        b.build('torso',s.hip)
        s.head=empty(s.hip,(0,0,.74)); h=Boxes(); h.add((0,0,.24),(.44,.42,.44),SKIN,j=0)
        h.add((0,.03,.47),(.5,.48,.12),hair,j=0).add((0,.2,.28),(.5,.12,.4),hair,j=0)
        for x in(-1,1):
            h.add((x*.235,.08,.32 if not g else .2),(.05,.3,.26) if not g else (.07,.36,.5),hair,j=0)
            h.add((x*.1,-.212,.24),(.1,.02,.11),'#ffffff',j=0).add((x*.095,-.222,.24),(.06,.02,.085),'#1a0f0c',j=0).add((x*.105,-.226,.262),(.02,.02,.025),'#ffffff',.5,j=0).add((x*.11,-.215,.35),(.1,.02,.02),hair,j=0).add((x*.085,-.213,.105),(.03,.02,.03),'#a02a2f',j=0)
            if g: h.add((x*.235,-.1,.15),(.04,.05,.09),'#ffd24a',.6,j=0)
        h.add((0,-.225,.18),(.05,.04,.07),'#8f5632',j=0).add((0,-.213,.09),(.13,.02,.03),'#8a2b2b' if not g else '#d3203f',j=0)
        if g:
            h.add((0,-.22,.38),(.035,.02,.035),'#e01040',.4,j=0).add((0,.3,.1),(.14,.12,.6),hair,j=0)
            for k in range(6): h.add((-.2+k*.08,.28,.42),(.075,.08,.08),'#ffffff',.25)
        else: h.add((-.07,-.2,.5),(.36,.14,.12),hair,j=0)
        h.build('head',s.head); s.arm=[];s.leg=[]
        for x in(-1,1):
            a=empty(s.hip,(x*.325,0,.6)); Boxes().add((0,0,-.15),(.15,.18,.34),top).add((0,0,-.4),(.13,.15,.24),SKIN).add((0,0,-.31),(.155,.185,.04),'#ffd24a').build('arm',a); s.arm.append(a)
            q=empty(s.hip,(x*.125,0,0)); Boxes().add((0,0,-.32),(.21,.24,.62),leg).add((0,-.04,-.67),(.22,.32,.1),'#5a3320').build('leg',q); s.leg.append(q)
    def walk(s,t0,t1,speed=2.2,amp=.6,path=None,bob=.04):
        w=lambda t:math.sin(t*speed*math.pi)
        for i,q in enumerate((1,-1)):
            bake(s.leg[i],lambda t,q=q:dict(rotation_euler=(q*amp*w(t),0,0)),t0,t1); bake(s.arm[i],lambda t,q=q:dict(rotation_euler=(-q*amp*.8*w(t),0,-q*.0)),t0,t1)
        bake(s.hip,lambda t:dict(location=(0,0,.72+bob*abs(math.cos(t*speed*math.pi))-bob)),t0,t1)
        if path: bake(s.root,path,t0,t1)
    def pose(s,armL=None,armR=None,legL=None,legR=None,head=None,hip=None):
        for o,r in((s.arm[0],armL),(s.arm[1],armR),(s.leg[0],legL),(s.leg[1],legR),(s.head,head),(s.hip,hip)):
            if r: o.rotation_euler=r
        return s
    def sway(s,t0,t1,a=.05,f=1.6): bake(s.head,lambda t,b=tuple(s.head.rotation_euler):dict(rotation_euler=(b[0]+a*.6*math.sin(t*f*2),b[1]+a*math.sin(t*f+1),b[2]+a*math.sin(t*f*.7))),t0,t1)
def setup(sky,fog=None,sun=None,fov=65):
    """sky: [(z,hex)...] gradient bottom->top; sun=(euler deg,hex,strength,angle)"""
    global S; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; MATS.clear()
    FOG.clear(); FOG.update(dict(col=(0,0,0),near=1e5,far=2e5)); FOG.update(fog or {})
    w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear()
    tc=n.new('ShaderNodeTexCoord'); sx=n.new('ShaderNodeSeparateXYZ'); r=n.new('ShaderNodeValToRGB'); bg=n.new('ShaderNodeBackground'); o=n.new('ShaderNodeOutputWorld')
    mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-1
    l.new(tc.outputs['Generated'],sx.inputs[0]); l.new(sx.outputs[2],mr.inputs['Value']); l.new(mr.outputs[0],r.inputs[0]); l.new(r.outputs[0],bg.inputs[0]); l.new(bg.outputs[0],o.inputs[0])
    e=r.color_ramp.elements
    for i,(z,c) in enumerate(sky):
        q=e[i] if i<2 else e.new(1); q.position=(z+1)/2; q.color=(*C(c),1)
    if sun:
        L=bpy.data.lights.new('sun','SUN'); L.color=C(sun[1]); L.energy=sun[2]; L.angle=math.radians(sun[3] if len(sun)>3 else 3); q=link(bpy.data.objects.new('sun',L)); q.rotation_euler=[math.radians(a) for a in sun[0]]
    cd=bpy.data.cameras.new('c'); cam=link(bpy.data.objects.new('c',cd)); cd.sensor_fit='VERTICAL'; cd.angle=math.radians(fov); cd.clip_end=600; cd.clip_start=.03; S.camera=cam; cam.rotation_mode='QUATERNION'
    r=S.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=1080,1920; r.fps=FPS; r.use_motion_blur=True; r.motion_blur_shutter=.5
    ev=S.eevee; ev.taa_render_samples=20; ev.use_shadows=True; ev.use_raytracing=False; ev.use_fast_gi=True; ev.motion_blur_max=64
    S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
    ng=bpy.data.node_groups.new('C','CompositorNodeTree'); ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); S.compositing_node_group=ng
    a=ng.nodes.new('CompositorNodeRLayers'); g=ng.nodes.new('CompositorNodeGlare'); z=ng.nodes.new('NodeGroupOutput')
    for k,v in dict(Type='Bloom',Threshold=1.0,Strength=.35,Size=.45).items():
        try: g.inputs[k].default_value=v
        except Exception as x: print('glare',k,x)
    ng.links.new(a.outputs['Image'],g.inputs['Image']); ng.links.new(g.outputs['Image'],z.inputs[0]); return S
def lamp(p,col,power,r=.2):
    L=bpy.data.lights.new('p','POINT'); L.color=C(col); L.energy=power; L.shadow_soft_size=r; o=link(bpy.data.objects.new('p',L)); o.location=p; return o
CAM=None
def camera(fn,t0,t1,win=None,wout=None,roll=None,shake=.02):
    """fn(t)->(pos,target). win/wout=(yaw,pitch,dolly) whip offsets at the cut, so motion blur hides the join."""
    global CAM
    def pose(t):
        p,q=fn(t); p=Vector(p); q=Vector(q); p+=Vector((math.sin(t*1.3)*shake,math.sin(t*.9+1)*shake,math.sin(t*1.7+2)*shake))
        d=(q-p); R=d.to_track_quat('-Z','Y').to_matrix(); a=math.exp(-max(0,t-t0)*7) if win else 0; b=math.exp(-max(0,t1-t)*7) if wout else 0
        w=win or (0,0,0); u=wout or (0,0,0); R=R@Euler((w[1]*a+u[1]*b,w[0]*a+u[0]*b,(roll(t) if roll else 0)),'XYZ').to_matrix(); return p+R@Vector((0,0,-(w[2]*a+u[2]*b))),R
    CAM=(fn,roll); prev=None
    for f in range(int(t0*FPS)-2,int(t1*FPS)+4):
        p,R=pose(f/FPS); S.camera.location=p; q=R.to_quaternion()
        if prev and prev.dot(q)<0: q.negate()
        prev=q; S.camera.rotation_quaternion=q; S.camera.keyframe_insert('location',frame=f); S.camera.keyframe_insert('rotation_quaternion',frame=f)
def word(txt,t0,t1,x,y,dist,width,col,em=.25,mode='swarm',out='burst',tm=None,rx=0,ry=0,depth=3,maxcell=.09):
    """Place a word on screen: x,y in -1..1 of the frame at time tm, `width` = fraction of frame width."""
    fn,_=CAM; tm=tm if tm is not None else t0+.6*(t1-t0); p,q=map(Vector,fn(tm)); R=(q-p).to_track_quat('-Z','Y').to_matrix()
    hh=math.tan(S.camera.data.angle_y/2)*dist if S.camera.data.sensor_fit=='VERTICAL' else 1; hw=hh*9/16
    g=np.array(GL[txt],float); W=g[:,0].max()+1; H=g[:,1].max()+1; c=min(width*2*hw/W,maxcell*dist/8)
    P=np.c_[(g[:,0]-W/2)*c,(g[:,1]-H/2)*c,np.zeros(len(g))]; N=len(P); u=g[:,0]/W
    rn=rng.normal(size=(N,3))
    off={'swarm':rn*[1.6,1.2,1.2]*dist/8,'drop':np.c_[rn[:,0]*.1,2.5+rn[:,1]*.8,rn[:,2]*.1]*dist/8,'rise':np.c_[rn[:,0]*.4,-2.5+rn[:,1]*.8,rn[:,2]*.6]*dist/8,'left':np.c_[-3+rn[:,0],rn[:,1]*.7,rn[:,2]*.7]*dist/8}[mode]
    ou={'burst':np.c_[P[:,0]*1.5,P[:,1]*1.5,np.zeros(N)]+rn*1.3*dist/8,'fall':np.c_[rn[:,0]*.4,-4+rn[:,1],rn[:,2]*.4]*dist/8,'wind':np.c_[5+rn[:,0]*1.5+u*2,2+rn[:,1]*1.2,rn[:,2]]*dist/8}[out]
    k=1+rng.uniform(-.13,.13,(N,1)); cc=np.c_[np.clip(np.array(C(col))*k,0,1),np.full(N,em)]
    o=vox(P,cc,c*.95,t0=t0+u*.16+rng.uniform(-.06,.06,N)-.1,d0=.32,off=off,t1=t1+u*.2+rng.uniform(0,.12,N),d1=.5,out=ou,spin=rn*2.5,scale=(1,1,depth),name='w_'+str(t0))
    o.matrix_world=Matrix.Translation(p+R@Vector((x*hw,y*hh,-dist)))@(R@Euler((rx,ry,0)).to_matrix()).to_4x4(); return o
def blob(b,c,r,col,cell=.25,noise=.25,em=0):
    r=r if hasattr(r,'__len__') else (r,)*3; k=[np.arange(-math.ceil(q/cell),math.ceil(q/cell)+1)*cell for q in r]
    for x in k[0]:
        for y in k[1]:
            for z in k[2]:
                d=math.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2)
                if d<1-rng.uniform(0,noise) and d>1-2.2*cell/min(r): b.add((c[0]+x,c[1]+y,c[2]+z),cell*1.02,col[int(rng.integers(len(col)))] if isinstance(col,list) else col,em)
def tree(b,p,h=2.5,r=1.1,cols=['#2f7a3a','#3c8f45','#28683a'],cell=.28):
    x,y,z=p; b.add((x,y,z+h*.4),(.28,.28,h*.8),'#6b4428'); blob(b,(x,y,z+h),(r,r,r*.8),cols,cell)
def ground(b,x0,x1,y0,y1,cell,cols,z=0,j=.03,em=0):
    for x in np.arange(x0,x1,cell):
        for y in np.arange(y0,y1,cell): b.add((x+cell/2,y+cell/2,z-.5+rng.uniform(-j,j)),(cell*.985,cell*.985,1),cols[int(rng.integers(len(cols)))],em)
def house(b,x,y,w,d,h,col,lit=.6,face=-1,win='#ffd68a',side=0):
    """box building; windows on the face toward -Y (face=-1) or on X side (side=+-1)"""
    b.add((x,y,h/2),(w,d,h),col).add((x,y,h+.08),(w+.2,d+.2,.18),lerp(C(col),(1,1,1),.25))
    fl=int(h//1.3)
    for f in range(fl):
        z=.8+f*1.3
        L=w if not side else d; m=max(1,int(L//1.1))
        for i in range(m):
            u=-L/2+(i+.5)*L/m; on=rng.random()<lit; c=win if on else '#27304a'; e=2.2 if on else 0
            if side: q=x+side*w/2; b.add((q,y+u,z),(.08,.56,.76),'#e9dcc0').add((q+side*.03,y+u,z),(.08,.42,.62),c,e)
            else: q=y+face*d/2; b.add((x+u,q,z),(.56,.08,.76),'#e9dcc0').add((x+u,q+face*.03,z),(.42,.08,.62),c,e)
def stars(n=260,R=160,zmin=.05,em=5):
    a=rng.uniform(0,6.28,n); z=rng.uniform(zmin,1,n); q=np.sqrt(1-z*z); return vox(np.c_[q*np.cos(a),q*np.sin(a),z]*R,np.tile((1,.95,.85,em),(n,1)),rng.uniform(.25,.8,n))
def drift(n,lo,sz,col,size=.06,vel=(0,0,-.5),em=0,spin=1.5):
    lo=np.array(lo,float); sz=np.array(sz,float); cs=[C(c) for c in ([col] if isinstance(col,str) else col)]
    c=np.array([(*cs[int(rng.integers(len(cs)))],em) for _ in range(n)]); return vox(lo+rng.random((n,3))*sz,c,rng.uniform(.6,1.3,n)*size,vel=np.array(vel)*rng.uniform(.6,1.4,(n,1)),sway=(size*3,size*3,size),spin=rng.normal(size=(n,3))*spin,wrap=(lo,sz))
def disc(c,r,cell,col,em=0,normal='y',depth=1):
    k=np.arange(-r,r+cell,cell); P=[];Q=[]
    for a in k:
        for b in k:
            if a*a+b*b<r*r: P.append((c[0]+a,c[1],c[2]+b) if normal=='y' else (c[0]+a,c[1]+b,c[2])); s=1+rng.uniform(-.09,.09); Q.append((*np.clip(np.array(C(col))*s,0,1),em))
    return P,Q
def heart2d(n):
    """cells of a heart, n cells wide, in -1..1"""
    r=[]
    for i in range(n):
        for j in range(n):
            x=(i+.5)/n*2.5-1.25; y=(j+.5)/n*2.5-1.15
            if (x*x+y*y-1)**3-x*x*y**3<0: r.append((x,y))
    return r
