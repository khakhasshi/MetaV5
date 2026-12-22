"""Run in Blender 5.2 using -b --factory-startup -P rig_bike.py.
The saved rig is fully native. Python is used to build it, not to play it."""
from pathlib import Path
import sys,math,bpy,bmesh,numpy as np
from mathutils import Matrix,Vector as V,Quaternion
from math import sin,cos,pi,atan2,asin,sqrt,radians
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import mechanics as M
experiment='--idler' in sys.argv
if experiment:M.idler()
from mechanics import A,S,K,L,T,H,B,G,J,HEAD,FRONT,N,teeth,sense,radii,lateral
bpy.ops.wm.open_mainfile(filepath=str(root/'MetaV5_Bike.blend'))
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;vlay=bpy.context.view_layer
s.name='MetaV5   /   Mechanical rig'
s.frame_start=1;s.frame_end=240;s.render.fps=30;s.frame_set(1)
cols={int(c.name[:2]):c for c in s.collection.children}
vlay.layer_collection.children[cols[20].name].exclude=False
vlay.update()
rig=bpy.data.collections.new('00   /   控制台   ·   Controls');s.collection.children.link(rig);rig.color_tag='COLOR_04'
tech=bpy.data.collections.new('21   /   机械轴与解算   ·   Mechanisms');s.collection.children.link(tech);tech.color_tag='COLOR_07'
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def xyz(z,y=0):return V((z.real,y,z.imag))
parts={k:[o for o in c.objects if o.type in ['MESH','CURVE']] for k,c in cols.items()}
rest={o:o.matrix_world.copy() for lst in parts.values() for o in lst}
cen={o:(rest[o]@(sum((V(v) for v in o.bound_box),V())/8)) for o in rest}
base=bpy.data.objects['META V5  /  整车'];base.name='ROOT   /   整车位姿'
def handle(name,parent=None,at=0j,coll=tech):
    o=bpy.data.objects.new(name,None);coll.objects.link(o)
    o.parent=parent;o.location=xyz(at);o.empty_display_type='PLAIN_AXES';o.empty_display_size=12
    return o
ctrl=handle('CTRL   /   骑行控制  ·  Ride',base,0j,rig)
ctrl.location=V((10,-105,328));ctrl.empty_display_size=62;ctrl.empty_display_type='CIRCLE';ctrl.rotation_euler[0]=pi/2
ctrl.show_in_front=True;ctrl.lock_location=ctrl.lock_rotation=ctrl.lock_scale=(True,True,True)
demo=handle('DEMO   /   Timeline')
d=handle('SOLVE   /   Transfer');fit=handle('SOLVE   /   Linkage')
def control(name,default,low,high,desc):
    ctrl[name]=float(default)
    ctrl.id_properties_ui(name).update(min=low,max=high,default=float(default),description=desc,precision=2)
    return name
cp=control('01 踩踏角度  deg',0,-36000,36000,'正向每圈加 360°，后轮转 32/28 圈。')
st=control('02 车把转向  deg',0,-35,35,'正值左转，沿头管轴转动。')
fp=control('03 前叉压缩  mm',0,0,160,'沿前叉轴测量的行程。')
rp=control('04 后轮上移  mm',0,0,150,'相对主车架的垂直位移，驱动四连杆、后胆及链条。')
co=control('05 滑行增量  deg',0,0,36000,'后轮额外累计转角。保持曲柄静止并增加此值可模拟滑行。')
gr=control('06 双轮贴地',1,0,1,'1 为车身随避震俯仰，0 为固定主车架。')
go=control('07 沿 X 前进',0,0,1,'1 按后轮滚动距离沿本地 X 轴平移，转向不改变路线。')
mix=control('08 演示权重',1,0,1,'设为 0 关闭示范，单独使用前七项。第 1 帧示范输入为零。')
def var(id,key):return (id,'["'+key+'"]')
def drv(o,prop,index,expr,**kw):
    fc=o.driver_add(prop,index) if index is not None else o.driver_add(prop)
    u=fc.driver;u.type='SCRIPTED'
    for name,target in kw.items():
        if isinstance(target,str):target=var(fit if target in restfit else d,target)
        v=u.variables.new();v.type='SINGLE_PROP';v.name=name;v.targets[0].id=target[0];v.targets[0].data_path=target[1]
    u.expression=expr
    assert len(expr)<255 and u.is_simple_expression,expr
    return fc
mode='09 回击台架  0 骑行  1 定轮  2 锁刹'
ctrl[mode]=0
ctrl.id_properties_ui(mode).update(min=0,max=2,default=0,description='台架忽略手动踩踏与滑行，按双向刚性啮合反解。')
restfit=M.solve(0)
def calc(key,expr,**kw):
    d[key]=0.;drv(d,'["'+key+'"]',None,expr,**kw)
for k,key,expr in [('turn',cp,'(a+m*b)*pi/180'),('steer',st,'min(35,max(-35,a+m*b))*pi/180'),('fork',fp,'min(160,max(0,a+m*b))'),('rear',rp,'min(150,max(0,a+m*b))'),('coast',co,'(a+m*b)*pi/180')]:
    demo[k]=0.
    calc('input_'+k if k in ('turn','coast') else k,expr,a=var(ctrl,key),b=var(demo,k),m=var(ctrl,mix))
calc('unit','z/75.-1',z='rear')
# Approximate the single degree-of-freedom solution over a bounded continuous
# interval. Horner polynomials compile as native Blender Simple Expressions.
samples=np.linspace(-1,1,201)
table=[M.solve(75.*float(x+1)) for x in samples]
for key in restfit:
    # Preserve small shock and lower-link angle changes across Blender's near-zero property threshold.
    scale=1000 if key in ('damper','lo') else 1
    values=[h[key]*scale for h in table]
    coeff=np.polynomial.polynomial.polyfit(samples,values,12)
    err=max(abs(np.polynomial.polynomial.polyval(samples,coeff)-values))
    assert err<.00005*scale,(key,err)
    expr='0'
    for a in coeff[::-1]:expr=f'({a:.9g}+u*{expr})'
    fit[key]=restfit[key]*scale;drv(fit,'["'+key+'"]',None,expr,u='unit')
calc('demand',f'({restfit["a1"]:.12g}-t)+2*pi/28*(b-{restfit["s1"]:.12g})+32/28*(u-({restfit["a0"]:.12g}))',t='a1',b='s1',u='a0')
calc('turn','r if m==0 else ((h if m==2 else 0)-q)*28/32',m=var(ctrl,mode),r='input_turn',q='demand',h='hi')
calc('coast','c if m==0 else 0',m=var(ctrl,mode),c='input_coast')
# Match the phase of the existing teeth. Vertex 0 was built half a tooth
# before the tooth centre on each sprocket.
def toothstart(col,name,center):
    o=next(o for o in parts[col] if o.name==name)
    p=rest[o]@o.data.vertices[0].co-xyz(center)
    return atan2(p.z,p.x)
old=[toothstart(14,'Chainring  /  narrow-wide',0j),toothstart(15,'Cassette   /   28 T',A),toothstart(15,'Pulley  /  01',G),toothstart(15,'Pulley  /  02',J)]
calc('phase',f'({old[0]:.12f}-a-r)*32/(2*pi)',a='a0',r='turn')
if experiment:old.append(0.)
for i in M.order[1:]:
    factor=sense[i]*2*pi/teeth[i]
    r0=old[i]-restfit['a'+str(i)]+factor*(restfit['s'+str(i)]-(old[0]-restfit['a0'])*32/(2*pi))
    bias=old[i]-round(r0/factor)*factor
    calc('gear'+str(i),f'{bias:.12g}-a+({factor:.12g})*(b-p)',a='a'+str(i),b='s'+str(i),p='phase')
# The hub follows the cassette while engaged and may advance beyond it.
calc('rear_spin',f'r*32/28+c+({restfit["a1"]:.12g}-t)+2*pi/28*(b-{restfit["s1"]:.12g})+32/28*(u-({restfit["a0"]:.12g}))',r='turn',c='coast',t='a1',b='s1',u='a0')
ha=V((.4305111,0,-.9025853)).normalized();hw=V((-ha.z,0,ha.x))
perp=(xyz(FRONT)-xyz(HEAD)).dot(hw)
for k,v,index in [('fx',FRONT.real,0),('fz',FRONT.imag,2)]:
    calc(k,f'{v}-f*({ha[index]:.11g})+({perp*hw[index]:.11g})*(cos(a)-1)',f='fork',a='steer')
calc('fy',f'{perp:.11g}*sin(a)',a='steer')
calc('span','sqrt((x-u)*(x-u)+(z-v)*(z-v))',x='fx',z='fz',u='x1',v='z1')
calc('slope','atan2(z-v,x-u)',x='fx',z='fz',u='x1',v='z1')
calc('lean','0-373*(1-sqrt(1-sin(a)*sin(a)*.1853398))',a='steer')
calc('body','g*(r-asin(h/l))',g=var(ctrl,gr),r='slope',h='lean',l='span')
calc('lift',f'g*({A.imag}-v*cos(a)+u*sin(a))',g=var(ctrl,gr),v='z1',u='x1',a='body')
calc('front_spin','r*373/373+(l-1271)/373',r='rear_spin',l='span')
travel=handle('Motion   /   Rollout',base)
drv(travel,'location',0,'m*373*r',m=var(ctrl,go),r='rear_spin')
body=handle('Frame   /   Pitch',travel)
drv(body,'rotation_euler',1,'a',a='body');drv(body,'location',2,'a',a='lift')
def axis(n,p,parent=body,origin=0j,code=None,**kw):
    o=handle(n,parent,p-origin)
    if code is not None:drv(o,'rotation_euler',1,code,**kw)
    return o
steer=axis('STEER   /   Headset',HEAD);steer.rotation_mode='AXIS_ANGLE';steer.rotation_axis_angle=(0,*(-ha))
drv(steer,'rotation_axis_angle',0,'a',a='steer')
fork=axis('FORK   /   Slider',HEAD,steer,HEAD)
for i in (0,2):drv(fork,'location',i,f'f*({-ha[i]:.11g})',f='fork')
front=axis('WHEEL   /   Front',FRONT,fork,HEAD,'a',a='front_spin')
swing=axis('LINK   /   Chainstays',S,code='a/1000+2*pi',a='lo')
upper=axis('LINK   /   Seatstays',L,swing,S,'a-b/1000-2*pi',a='hi',b='lo')
rock=axis('LINK   /   Rocker',K,code='a',a='rock')
shock=axis('SHOCK   /   Air can',B,code='a/1000+2*pi',a='damper')
rod=axis('SHOCK   /   Piston',H,rock,K,'a/1000-b+2*pi',a='damper',b='rock')
rear=axis('WHEEL   /   Rear',A,upper,L,'r-a',r='rear_spin',a='hi')
cas=axis('DRIVE   /   Cassette',A,upper,L,'r-a+2*pi',r='gear1',a='hi')
cage=axis('DRIVE   /   Tension arm',G,upper,L,'r-a',r='cage',a='hi')
guide=axis('DRIVE   /   Guide 11T',G,upper,L,'r-a',r='gear2',a='hi')
jockey=axis('DRIVE   /   Tension 12T',J,cage,G,'r-a',r='gear3',a='cage')
crank=axis('DRIVE   /   Crank 32T',0j,code='a',a='turn')
pv=170*complex(1,-.037)/abs(complex(1,-.037))
ped=[axis('PEDAL   /   '+name,p,crank,0j,'-a-b',a='turn',b='body') for name,p in [('R',pv),('L',-pv)]]
origins={body:0j,steer:HEAD,fork:HEAD,front:FRONT,swing:S,upper:L,rock:K,shock:B,rod:H,rear:A,cas:A,cage:G,guide:G,jockey:J,crank:0j,ped[0]:pv,ped[1]:-pv}
def attach(o,parent):
    o.parent=parent;o.matrix_parent_inverse=Matrix.Identity(4)
    o.matrix_basis=Matrix.Translation(-xyz(origins[parent]))@rest[o]
def assignment(k,o):
    n=o.name;p=cen[o];x=p.x+791;z=1156-p.z
    if k==3:return upper
    if k==4:
        if n.startswith('Rocker'):return rock
        if n.startswith("Lower link"):return swing
        return upper if n.startswith("Triangle") else body
    if k==5:return shock if n.startswith("Air") else rod
    if k==6 and n.startswith('Chainstay'):return upper
    if k==8:
        if any(t in n for t in ('Seatstay','Chainstay','T-Type')):return upper
        if 'Crank arm' in n:return crank
    if k in (10,11):
        if n.startswith(('12 mm axle','15 mm axle','Rear axle','Hub  /  hollow','Hub  /  spacer')):return upper if k==10 else fork
        return rear if k==10 else front
    if k==12:
        fixed=n=='Fork  /  shoulder' or n.startswith(('Steerer','Crown','Stanchion','Fork  /  compression','Fork  /  crown','Fork  /  36 mm'))
        return steer if fixed else fork
    if k==13:
        if n.startswith('Rotor'):return front if x>1000 else rear
        return fork if x>1000 else upper
    if k==14:return body if n.startswith(('Chain guide','Crank  /  bearing','Crank  /  spacer')) else crank
    if k==15:
        if n.startswith(('Cassette','Freehub')):return cas
        if n.startswith('Pulley  /  01'):return guide
        if n.startswith('Pulley  /  02'):return jockey
        if 'cage' in n or ('Pulley' in n and z>1260):return cage
        return upper
    if k==18:return steer
    if k==19:
        if 'ferrule' in n:return steer
        if 'hose clip' in n:return fork
        if 'hose exit' in n or 'AXS battery' in n:return upper
    if k==20:return ped[0 if p.y<0 else 1]
    return body
for k,objects in parts.items():
    if k in (9,16):continue
    for o in objects:attach(o,assignment(k,o))
if experiment:
    import idler
    ic=bpy.data.collections.new('23   /   导轮实验   ·   Idler')
    s.collection.children.link(ic)
    rotor=axis('DRIVE   /   Idler',M.I,code='r',r='gear4')
    idler.install(s,ic,M,body,rotor)
    s['Idler']='Smooth'
# Clearance for the moving wheel and drivetrain. Only alter the rigged copy.
for o in parts[13]:
    if cen[o].x>400 and cen[o].y<37 and o.name.startswith('Caliper'):
        o.location.y+=5.25
for o in parts[12]:
    if o.name.startswith('Fork  /  magnesium') and cen[o].y>0:
        # Relief on the disc-facing wall of the lower leg
        for vert in o.data.vertices:
            p=rest[o]@vert.co
            if p.z<195 and p.y<54:vert.co.y+=(54-p.y)*.62
        o.data.update()
# Geometry hidden by boolean modifiers moves with the part it cuts.
for k in (3,14):
    for o in parts[k]:
        for m in o.modifiers:
            if m.type=='BOOLEAN':assert m.object.parent==o.parent,(m.object.name,o.name)
# Flexible service loops. A complete Bézier triplet moves at each attachment.
def hook(o,node,points,strength=1):
    m=o.modifiers.new(node.name,'HOOK');m.object=node;m.strength=strength;m.falloff_type='NONE'
    m.matrix_inverse=Matrix.Translation(-xyz(origins[node]))@rest[o]
    m.vertex_indices_set([3*i+j for i in points for j in range(3)])
for o in parts[19]:
    if o.type!='CURVE':continue
    if o.name.startswith(('Rear  /  hydraulic','Control')):
        hook(o,steer,[0,1]);hook(o,steer,[2],.72);hook(o,steer,[3],.27)
    if o.name.startswith('Derailleur'):
        hook(o,upper,[0,1]);hook(o,upper,[2,3,4,5])
# Keep the service loop in the steering frame. The lever end stays fixed,
# the clip and caliper end move with the lowers. Fit the forward bow to the
# extended curve's length, baking only relative shape keys for native playback.
leg_origin=xyz(HEAD)+ha*130+hw*20
def station(t,k,y):return leg_origin+ha*t+hw*k+Y*y
clip=next(o for o in parts[19] if o.name.startswith('Front  /  hose clip'))
clip.location+=station(257,9,92)-cen[clip]
hose=next(o for o in parts[19] if o.name.startswith('Front  /  hydraulic'))
attach(hose,steer)
sp=hose.data.splines[0];bp=sp.bezier_points
start=bp[0].co.copy()
out=(bp[1].co-start).normalized()
# Replace the ten original points with explicit tangent handles.
hose.data.splines.clear()
sp=hose.data.splines.new('BEZIER');sp.bezier_points.add(5)
hose.data.resolution_u=24
for b in sp.bezier_points:b.handle_left_type=b.handle_right_type='FREE'
def hose_shape(f,bow):
    top=station(-42-.32*f,bow,92)
    tangent=(ha-.24*Y).normalized()
    nodes=[(start,out,40,69),(top,tangent,80,111-.23*f),
           (station(257-f,9,94),ha-.31*hw,95-.15*f,34),
           (station(360-f,-23,84),ha-.34*hw-.20*Y,31,31),
           (station(450-f,-65,65),ha-.39*hw-.21*Y,26,21),
           (station(520-f,-64,51),ha+.08*hw-.22*Y,15,15)]
    return [(p-d*l,p,p+d*r) for p,d,l,r in nodes]
def hose_length(rows):
    total=0
    for (_,a,b),(c,d,_) in zip(rows,rows[1:]):
        last=a
        for i in range(1,33):
            u=i/32;v=1-u
            p=a*(v**3)+b*(3*u*v*v)+c*(3*u*u*v)+d*(u**3)
            total+=(p-last).length;last=p
    return total
def apply_hose(pts,rows):
    for b,(left,p,right) in zip(pts,rows):
        b.co=p;b.handle_left=left;b.handle_right=right
extended=hose_shape(0,98)
apply_hose(sp.bezier_points,extended)
hose.shape_key_add(name='Extended',from_mix=False)
length0=hose_length(extended)
for i in range(1,17):
    f=i*10
    lo,hi=98.,290.
    for _ in range(18):
        bow=(lo+hi)*.5
        if hose_length(hose_shape(f,bow))<length0:lo=bow
        else:hi=bow
    key=hose.shape_key_add(name=f'Fork {f} mm',from_mix=False)
    apply_hose(key.data,hose_shape(f,bow))
    drv(key,'value',None,f'max(0,1-abs(f-{f})/10)',f='fork')
print('Front hose length and maximum bow',length0,bow)
for o in parts[9]:
    if 'contact' in o.name:
        frontpatch=cen[o].x>0
        o.parent=travel
        drv(o,'location',0,f'x*cos(p)+z*sin(p)-({cen[o].x})',x='fx' if frontpatch else 'x1',z='fz' if frontpatch else 'z1',p='body')
        if frontpatch:drv(o,'location',1,'a',a='fy')
# Remove superseded assembly empties left by the static edition.
for c in cols.values():
    for o in list(c.objects):
        if o.type=='EMPTY' and o!=base and not o.children:bpy.data.objects.remove(o,do_unlink=True)
vlay.update()
print('pose',d['rear_spin'],fit['lo'],fit['s1'],ctrl.name,flush=True)
# Reusable chain links. Pin centres live on the pitch circles, the alternating
# plate spans are oriented from each pin to the next one, including the seam.
samplescol=bpy.data.collections.new('22   /   链节原型   ·   Link masters');s.collection.children.link(samplescol)
def prototype(name,offset,steel):
    bm=bmesh.new()
    mats=[next(m for m in bpy.data.materials if m.name.startswith(a)) for a in [steel,'08 ', 'Alloy   /   nickel']]
    def prism(outline,y,th,ma):
        faces=[];corners=[[bm.verts.new((x,y+sign*th/2,z)) for x,z in outline] for sign in [-1,1]]
        faces.extend(bm.faces.new(row) for row in corners)
        a,b=corners
        for i in range(len(a)):faces.append(bm.faces.new([a[i-1],a[i],b[i],b[i-1]]))
        for f in faces:f.material_index=ma
    L=12.7
    outline=[(-3.92,0),(-3.25,-2.28),(-1.94,-3.63),(0,-3.98),(L*.42,-2.74),(L*.58,-2.74),(L,-3.98),(L+1.94,-3.63),(L+3.25,-2.28),(L+3.92,0)]
    outline+= [(x,-z) for x,z in outline[-2:0:-1]]
    for sign in [-1,1]:prism(outline,offset*sign,.76,0)
    for r,width,mat in [(3.76,3.35,2),(1.65,7.4,1)]:
        prism([(r*cos(j*pi/8),r*sin(j*pi/8)) for j in range(16)],0,width,mat)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free()
    for m in mats:me.materials.append(m)
    o=bpy.data.objects.new(name,me);samplescol.objects.link(o)
    md=o.modifiers.new('Rolled edge','BEVEL');md.width=.16;md.segments=2
    o.hide_set(True);o.hide_render=True
    return o
proto=[prototype('Inner plate',2.09,'Alloy   /   nickel'),prototype('Outer plate',2.99,'Alloy   /   bead'),prototype('Quick link',2.99,'02 ')]
for o in parts[16]:bpy.data.objects.remove(o,do_unlink=True)
chain=bpy.data.objects.new(f'CHAIN   /   {N} links  ·  32 × 28',bpy.data.meshes.new('Pitch points'))
cols[16].objects.link(chain);chain.parent=body
ng=bpy.data.node_groups.new('META V5   /   Pitch path','GeometryNodeTree')
ng.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
md=chain.modifiers.new('Live roller chain','NODES');md.node_group=ng
def node(kind,x,y,name=''):
    n=ng.nodes.new(kind);n.location=(x,y)
    if name:n.label=name
    return n
def plug(n,k,val):
    if isinstance(val,bpy.types.NodeSocket):ng.links.new(val,n.inputs[k])
    else:n.inputs[k].default_value=val
def scalar(k,x,y):
    n=node('ShaderNodeValue',x,y,k)
    drv(n.outputs[0],'default_value',None,'v',v=k)
    return n.outputs[0]
def mathop(op,a,b,x,y):
    n=node('ShaderNodeMath',x,y);n.operation=op;plug(n,0,a)
    if b!=None:plug(n,1,b)
    return n.outputs[0]
def vec(a,b,c,x,y,name=''):
    n=node('ShaderNodeCombineXYZ',x,y,name)
    for i,u in enumerate((a,b,c)):plug(n,i,u)
    return n.outputs[0]
def vm(op,a,b,x,y):
    n=node('ShaderNodeVectorMath',x,y);n.operation=op
    plug(n,0,a)
    if b!=None:plug(n,3 if op=='SCALE' else 1,b)
    return n.outputs[1 if op=='LENGTH' else 0]
def choose(cond,false,true,x,y):
    n=node('GeometryNodeSwitch',x,y);n.input_type='VECTOR'
    for i,val in enumerate((cond,false,true)):plug(n,i,val)
    return n.outputs[0]
idx=node('GeometryNodeInputIndex',-2410,300,'Link index').outputs[0]
phase=scalar('phase',-2410,100)
pitch=mathop('FLOORED_MODULO',mathop('ADD',idx,phase,-2220,300),N,-2030,300)
arcs=[];entry=[];exitpts=[];starts=[];ends=[];runs=[]
for i,(r,ns,sgn,lateralpos) in enumerate(zip(radii,teeth,sense,lateral)):
    key=str(i);y=-i*1220
    p=vec(scalar('x'+key,-1670,y),lateralpos,scalar('z'+key,-1670,y-150),-1460,y,'Axis · %s T'%ns)
    a=scalar('a'+key,-1670,y-300);start=scalar('s'+key,-1670,y-460)
    end=scalar('b'+key,-1670,y-620);length=scalar('d'+key,-1670,y-780)
    starts.append(start);ends.append(end);runs.append(length)
    def onarc(t,h):
        x=-1400
        angle=mathop('ADD',a,mathop('MULTIPLY',mathop('SUBTRACT',t,start,x,h),2*pi*sgn/ns,x+190,h),x+380,h) if t!=None else a
        direction=vec(mathop('COSINE',angle,None,x+570,h),0,mathop('SINE',angle,None,x+570,h-170),x+750,h)
        return vm('ADD',p,vm('SCALE',direction,r,x+940,h),x+1120,h)
    entry.append(onarc(None,y-80));arcs.append(onarc(pitch,y-425));exitpts.append(onarc(end,y-820))
for ix,i in enumerate(M.order):
    y=-i*1220
    u=mathop('DIVIDE',mathop('SUBTRACT',pitch,ends[i],-50,y-240),runs[i],150,y-240)
    delta=vm('SUBTRACT',entry[M.order[(ix+1)%len(M.order)]],exitpts[i],-50,y-520)
    line=vm('ADD',exitpts[i],vm('SCALE',delta,u,360,y-390),560,y-390)
    segment=choose(mathop('LESS_THAN',pitch,ends[i],540,y),line,arcs[i],770,y-120)
    if i==0:pos=segment
    else:pos=choose(mathop('LESS_THAN',pitch,starts[i],810,y+310),segment,pos,1040+i*170,y+210)
line=node('GeometryNodeMeshLine',1720,-1450,f'{N} rollers');line.inputs['Count'].default_value=N
setp=node('GeometryNodeSetPosition',1950,-1450,'Solve roller centres');plug(setp,'Geometry',line.outputs[0]);plug(setp,'Position',pos)
p=node('GeometryNodeInputPosition',1780,-1830).outputs[0]
nextidx=mathop('MODULO',mathop('ADD',idx,1,1530,-2110),N,1720,-2110)
at=node('GeometryNodeFieldAtIndex',1960,-1880);at.data_type='FLOAT_VECTOR';at.domain='POINT'
plug(at,'Index',nextidx);plug(at,'Value',p)
vecdir=vm('SUBTRACT',at.outputs[0],p,2160,-1840)
align=node('FunctionNodeAlignRotationToVector',2390,-1780,'Yaw');align.axis='X';align.pivot_axis='Y';plug(align,'Vector',vecdir)
lean=node('FunctionNodeAlignRotationToVector',2580,-1780,'Chainline');lean.axis='X';lean.pivot_axis='Z';plug(lean,'Vector',vecdir);plug(lean,'Rotation',align.outputs[0])
scale=vec(mathop('DIVIDE',vm('LENGTH',vecdir,None,2360,-2160),12.7,2560,-2160),1,1,2760,-2160,'Pin spacing')
join=node('GeometryNodeJoinGeometry',3550,-1320)
parity=mathop('MODULO',idx,2,2160,-990)
for i,ob in enumerate(proto):
    y=-1020-i*660
    ins=node('GeometryNodeInstanceOnPoints',3260,y,ob.name)
    info=node('GeometryNodeObjectInfo',3000,y-220);info.inputs['Object'].default_value=ob
    if i==0:sel=mathop('LESS_THAN',parity,.5,2870,-750)
    elif i==1:sel=mathop('MULTIPLY',parity,mathop('LESS_THAN',idx,N-1.5,2620,-1270),2840,-1350)
    else:sel=mathop('GREATER_THAN',idx,N-1.5,2860,-2360)
    for k,val in zip(['Points','Selection','Instance','Rotation','Scale'],[setp.outputs[0],sel,info.outputs['Geometry'],lean.outputs[0],scale]):plug(ins,k,val)
    plug(join,0,ins.outputs[0])
real=node('GeometryNodeRealizeInstances',3780,-1320);plug(real,0,join.outputs[0])
out=node('NodeGroupOutput',3990,-1320);plug(out,0,real.outputs[0])
vlay.update()
print('chain',len(chain.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices),flush=True)
# Independent performance layer, additive to the manual controls.
def ease(t):
    t=max(0.,min(1.,t));return t*t*(3-2*t)
def pulse(t,a,b,c):
    return ease((t-a)/(b-a))-ease((t-b)/(c-b))
crank_angle=free=0
for frame in range(1,241):
    speed=8.1*ease((frame-1)/18)*ease((240-frame)/23)
    free_frac=pulse(frame,123,135,136) if frame<135 else 1-ease((frame-161)/14)
    crank_angle+=speed*(1-free_frac)
    free+=speed*free_frac*32/28
    f=(103*pulse(frame,34,48,70)+23*pulse(frame,64,76,92)+61*pulse(frame,113,132,157)+160*pulse(frame,169,185,216)+13*pulse(frame,211,221,234))
    r=(83*pulse(frame,46,61,86)+19*pulse(frame,81,91,107)+52*pulse(frame,106,126,153)+150*pulse(frame,176,192,220)+12*pulse(frame,216,224,237))
    angle=23*pulse(frame,9,32,68)-25*pulse(frame,70,102,138)+14*pulse(frame,145,167,209)
    for key,val in [('turn',crank_angle),('coast',free),('fork',f),('rear',r),('steer',angle)]:
        demo[key]=float(val);demo.keyframe_insert(data_path='["'+key+'"]',frame=frame,group='Performance')
for t,name in [(1,'起步  |  Start'),(32,'左转  |  Steer'),(48,'前叉  |  Fork'),(61,'后悬挂  |  Rear'),(102,'右转  |  Turn'),(135,'滑行  |  Coast'),(175,'踩踏  |  Pedal'),(192,'联动  |  Travel'),(240,'停止  |  Rest')]:
    s.timeline_markers.new(name,frame=t)
s.sync_mode='FRAME_DROP'
for ob in list(bpy.context.selected_objects):ob.select_set(False)
ctrl.select_set(True);vlay.objects.active=ctrl
for a in bpy.context.screen.areas:
    if a.type=='PROPERTIES':
        a.spaces.active.context='OBJECT'
    elif a.type=='VIEW_3D':
        sp=a.spaces.active;sp.overlay.show_overlays=False
        sp.shading.studio_light='paint.sl';sp.shading.show_object_outline=False
        sp.region_3d.view_distance=1810
        sp.region_3d.view_rotation=Quaternion(Z,.33)@Quaternion(X,1.38)
for ob in tech.objects:ob.hide_set(True)
s.frame_set(1);vlay.update()
s.render.filepath='//Motion/Frame_'
s.camera=next(o for o in cols[9].objects if 'Perspective' in o.name)
s.camera.data.ortho_scale=2340
s.camera.location.z-=25
for o in cols[9].objects:
    if o.type=='CAMERA' and 'Profile' in o.name:o.data.ortho_scale=2270
notes=bpy.data.texts.new('00  使用说明  ·  Controls')
if experiment:notes.write('传动侧光面导轮实验 · 保留原后刹。设 08 和 06 为 0，可切换 09 后拖动 04 对照回击。1 代表定轮，2 代表锁刹，均为双向刚性约束。\n')
notes.write("""META V5   /   TRAIL     •     32T × 28T

按空格播放，1–240 帧，30 fps。默认可见平踏，集合 20 可隐藏。
在大纲选中 00 集合中的 CTRL，在物体属性底部展开 自定义属性。
先将 08 演示权重设成 0，就可以完全手动操作。鼠标放在数值上按 I 插入关键帧。
01 踩踏角度为累计度数，0 到 360 是一圈。前进时持续增大。
02 转向 ±35°，03 前叉行程 0–160 mm，04 后轮相对车身上移 0–150 mm。
05 滑行增量是累积量。保持踏角不变并继续增加滑行角，轮组转动，链条休止。
06 默认补偿车身俯仰，设成 0 即原地架车。07 设为 1 时沿本地 X 前进，建议使用自由视角。
09 台架模式分别为骑行、定轮、锁刹。后两种忽略 01、05，按双向刚性啮合反解。
08 保持 1 时手动输入与演示叠加，演示关键帧保存在 DEMO 物体中。
调整整车位置和朝向用 ROOT。轮组、刹车、传动和软管已绑定。链节原型在集合 22。
深色快扣用于观察链条。在后轮运动时，链条切点、张力臂及齿轮相位会随之改变。

本模型按照片估算尺寸。行程是本模型的演示范围。仅做运动学展示，不含换挡、动力学、轮胎变形或自动循迹。
""")
# Bake constant bore geometry in the motion copy. Leaving moving Boolean
# operands live forces full topology recomputation on every frame.
dg=bpy.context.evaluated_depsgraph_get()
cache=[]
for o in list(s.objects):
    if any(m.type=='BOOLEAN' for m in o.modifiers):
        ev=o.evaluated_get(dg)
        me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg)
        cache.append((o,me))
for o,me in cache:
    o.modifiers.clear();o.data=me
    o['Geometry']='Bores applied for playback. Editable source in MetaV5_Bike.blend.'
for o in list(cols[8].objects):bpy.data.objects.remove(o,do_unlink=True)
bpy.data.collections.remove(cols[8])
vlay.update()
print('Saving',s.frame_current,d['rear_spin'],tuple(rear.matrix_world.translation))
bpy.ops.wm.save_as_mainfile(filepath=str(root/('MetaV5_Idler.blend' if experiment else 'MetaV5_Rig.blend')))
