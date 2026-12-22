"""Rebuild with: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P frame.py
Photo coordinates (x, down, lateral), millimetres. Negative lateral = drive.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix, Quaternion
from math import cos,sin,pi,radians,sqrt
from pathlib import Path
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='MetaV5   /   Full suspension'
s.unit_settings.system='METRIC'
s.unit_settings.scale_length=.001
s.unit_settings.length_unit='MILLIMETERS'
bpy.context.preferences.filepaths.save_version=0
def pt(x,v,d=0):return V((x-791,d,1156-v))
def dr(x,v,d=0):return V((x,d,-v)).normalized()
Y=V((0,1,0));X=V((1,0,0));Z=V((0,0,1))
def group(n):
    c=bpy.data.collections.new(n);s.collection.children.link(c);return c
main=group('01   /   主车架   ·   Monocoque')
trim=group('02   /   头碗、座管夹与五通   ·   Interfaces')
rear=group('03   /   后三角   ·   Stays')
link=group('04   /   摇臂与转轴   ·   Linkage')
susp=group('05   /   气压避震器   ·   Damper')
guard=group('06   /   护板与走线   ·   Protection')
logo=group('07   /   涂装   ·   Graphics')
jigs=group('08   /   开孔工具   ·   Bore cutters')
studio=group('09   /   摄影棚   ·   Studio')
C=main
def color(h):
    return tuple(((i/255+.055)/1.055)**2.4 if i>10 else i/3294.6 for i in bytes.fromhex(h))+(1,)
def material(n,h,metal=0,rough=.3,coat=0):
    m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=color(h);m.metallic=metal;m.roughness=rough
    sh=m.node_tree.nodes.get('Principled BSDF')
    for k,val in [('Base Color',color(h)),('Metallic',metal),('Roughness',rough),('Coat Weight',coat),('Coat Roughness',.21)]:sh.inputs[k].default_value=val
    return m
paint=material('01  Chalk satin 6066','c3bdac',.27,.34,.19)
accent=material('02  Marking','161619',.05,.37,.12)
bronze=material('03  Link grey','24252b',.59,.28,.22)
rubber=material('04  Elastomer','242427',.04,.56)
black=material('05  Anodized black','191c21',.56,.29,.1)
ink=material('06  Carbon','0d1014',.24,.35)
deep=material('07  Bore','090a0c',.07,.57)
graphite=material('08  Graphite','404449',.66,.28)
silver=material('09  Brushed titanium','a9aaad',.84,.24)
gold=material('10  Kashima','be792e',.81,.22,.12)
blue=material('11  Compression','006eae',.62,.24,.22)
red=material('12  Rebound','b12b1a',.51,.3)
grey=material('13  Smoke print','686b6c',.36,.35)
white=material('14  Porcelain','efe7d6',.18,.33)
grey.use_fake_user=accent.use_fake_user=bronze.use_fake_user=blue.use_fake_user=True;white.use_fake_user=True
def obj(name,data,col=None):
    o=bpy.data.objects.new(name,data);(col or C).objects.link(o);return o
def mesh(n,vs,fs,mat,smooth=True,col=None,check=True):
    me=bpy.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update()
    if check:
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
    me.materials.append(mat)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return obj(n,me,col)
def sub(o,l=2):
    md=o.modifiers.new('Surface  /  Catmull-Clark','SUBSURF');md.levels=l;md.render_levels=min(3,l+1);return o
def bevel(o,w,steps=3):
    if w:
        md=o.modifiers.new('Edge radius','BEVEL');md.width=w;md.segments=steps;md.limit_method='ANGLE';md.angle_limit=.49;md.harden_normals=True
        md=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');md.keep_sharp=True;md.weight=40
    return o
def lathe(n,p,ax,profile,m,N=64,bev=0,closed=False,phase=0,col=None):
    ax=ax.normalized();a=(ax.cross(Z if abs(ax.z)<.9 else Y)).normalized();b=ax.cross(a)
    vs=[];fs=[]
    for t,r in profile:
        for j in range(N):
            th=j*2*pi/N+phase;vs.append(ax*t+r*(a*cos(th)+b*sin(th)))
    end=len(vs)-N
    for i in range(0,end+(N if closed else 0),N):
        u=(i+N)%len(vs)
        for j in range(N):
            k=(j+1)%N;fs.append((i+j,i+k,u+k,u+j))
    if not closed:fs.extend([list(reversed(range(N))),list(range(end,end+N))])
    o=mesh(n,vs,fs,m,True,col);o.location=p
    for f in o.data.polygons:
        if abs(f.normal.dot(ax))>.9999 or N<12:f.use_smooth=False
    return bevel(o,bev)
def cyl(n,p,ax,r,l,m,bev=.35,N=64,col=None):
    return lathe(n,p,ax,[(-l/2,r),(l/2,r)],m,N,bev,col=col)
def ring(n,p,ax,r,ri,l,m,bev=.25,N=64):
    return lathe(n,p,ax,[(-l/2,r),(l/2,r),(l/2,ri),(-l/2,ri)],m,N,bev,True)
def tor(n,p,ax,r,minor,m,N=64):
    return lathe(n,p,ax,[(sin(i*pi/8)*minor,r+cos(i*pi/8)*minor) for i in range(16)],m,N,0,True)
def cut(o,p,ax,r,l):
    tool=cyl('Ø %g  /  '%(r*2)+o.name,p,ax,r,l,deep,0,96,jigs)
    tool.hide_render=True;tool.display_type='WIRE';tool.hide_set(True)
    md=o.modifiers.new('Bore Ø %g'%(2*r),'BOOLEAN');md.operation='DIFFERENCE';md.object=tool;md.solver='EXACT'
def tube(n,points,r,m):
    cu=bpy.data.curves.new(n,'CURVE');cu.dimensions='3D';cu.resolution_u=16;cu.bevel_depth=r;cu.bevel_resolution=4;cu.use_fill_caps=True
    spl=cu.splines.new('BEZIER');spl.bezier_points.add(len(points)-1)
    for b,p in zip(spl.bezier_points,points):
        b.co=p;b.handle_left_type=b.handle_right_type='AUTO'
    cu.materials.append(m);return obj(n,cu)
def box(n,p,u,v,sz,m,bev=1):
    u=u.normalized();v=v.normalized();w=u.cross(v).normalized();v=w.cross(u)
    vs=[p+u*i*sz[0]/2+v*j*sz[1]/2+w*k*sz[2]/2 for i in [-1,1] for j in [-1,1] for k in [-1,1]]
    return bevel(mesh(n,vs,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,4,6,2),(1,5,7,3)],m),bev,5)
# Polygonal cross sections built between the two silhouette rails. Each profile
# stores the fraction across the rail and fractional half breadth.
oval=[(.5-.5*cos(i*pi/8),sin(i*pi/8)*1.026) for i in range(9)]
soft=[(0,0),(.012,.48),(.09,.84),(.24,.987),(.51,1.03),(.77,.975),(.92,.81),(.989,.46),(1,0)]
blade=[(0,0),(.018,.47),(.087,.83),(.18,.98),(.35,1.031),(.66,.94),(.894,.74),(.995,.45),(1,0)]
chisel=[(0,0),(.006,.49),(.055,.82),(.17,.965),(.306,1.042),(.40,1.027),(.895,.786),(.997,.565),(1,0)]
sq=[(0,0),(0,.59),(.05,.908),(.16,1),(.5,1.014),(.84,1),(.95,.908),(1,.59),(1,0)]
def profile(a,b,r,shape=soft):
    return [a.lerp(b,f)+Y*y*r for f,y in shape]+[a.lerp(b,f)-Y*y*r for f,y in shape[-2:0:-1]]
def station(x1,v1,x2,v2,r,shape=soft,d=0):
    return profile(pt(x1,v1,d),pt(x2,v2,d),r,shape)
def circle(c,across,r):
    return [c-across*(r*1.026*cos(i*pi/8))+Y*(r*1.026*sin(i*pi/8)) for i in range(16)]
class Cage:
    def __init__(self):self.v=[];self.f=[]
    def loop(self,points):
        start=len(self.v);self.v.extend(points);return list(range(start,len(self.v)))
    def join(self,a,b,skip=()):
        assert len(a)==len(b)
        for j in range(len(a)):
            k=(j+1)%len(a)
            if j not in skip:self.f.append([a[j],a[k],b[k],b[j]])
    def run(self,loops,cap=True):
        ii=[self.loop(l) for l in loops]
        for a,b in zip(ii,ii[1:]):self.join(a,b)
        if cap:self.f.extend([ii[0],ii[-1]])
        return ii
    def finish(self,n,m,l=2):
        o=mesh(n,self.v,self.f,m)
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free()
        return sub(o,l) if l else o
def loft(n,loops,m,l=2):
    cage=Cage();cage.run(loops);return cage.finish(n,m,l)
seat=pt(724,728);sa=dr(-.261,-.96534);sw=dr(-.96534,.261)
head=pt(1271,511);ha=dr(.4305111,.9025853);hw=dr(.9025853,-.4305111)
bb=pt(791,1156)
g=Cage();R=[];holes={}
def st(*a):
    R.append(g.loop(station(*a)));return len(R)-1
def port(first,low,high,span=4):
    # Rectangular opening in a loft. Return its perimeter in winding order.
    for i in range(first,first+span):holes.setdefault(i,set()).update(j%16 for j in range(low,high))
    last=first+span
    return ([R[first][j%16] for j in range(low,high)]+[R[i][high%16] for i in range(first,last)]+
            [R[last][j%16] for j in range(high,low,-1)]+[R[i][low%16] for i in range(last,first,-1)])
for t,r in [(0,17.8),(1,18),(9,18.15),(19,18.7)]:
    R.append(g.loop(circle(seat-sa*t,sw,r)))
st(754,768,715,780,20,oval)
st(767,809,725,823,20)
i=st(771,824,729,838,21)
st(777,839,733,855,22)
st(782,856,738,873,22)
st(787,871,742,888,22)
st(792,888,747,903,21)
tt1=port(i,-2,2)
st(798,914,754,930,20)
st(810,961,766,969,21,oval)
st(814,990,769,991,21)
st(813,1014,769,1011,22)
st(800,1064,756,1053,23)
st(797,1082,750,1081,24)
st(801,1105,749,1113,28)
st(808,1120,747,1136,31)
st(835,1115,762,1189,33)
st(888,1095,822,1185,33)
st(914,1073,916,1146,32)
st(936,1049,974,1087,31)
st(972,991,1023,1028,30)
st(1050,876,1101,911,30)
st(1126,764,1177,799,29)
st(1173,682,1238,713,30,soft)
j=st(1186,655,1254,680,30,soft)
st(1197,636,1264,663,30,soft)
st(1205,613,1277,648,30,soft)
st(1213,577,1293,634,30,blade)
st(1221,549,1316,623,30,soft)
tt2=port(j,-2,2)
st(1227,542,1333,612,30,soft)
st(1230,539,1341,607,30,oval)
bot=port(j+2,6,10)
st(1233,536,1318,563,29.5,oval)
for t,r in [(11,28.6),(3.5,28.2),(.6,28.15),(0,28.05),(0,27.4),(0,24.55),(.35,24.3),(1.2,24.3),(16,21.5),(36,22),(83,23.5),(101,26),(115,26),(116.6,26.05),(117,26.3),(117,30.7),(117,31.4),(116.5,31.55),(113,31.55)]:
    R.append(g.loop(circle(head+ha*(t*130/117),hw,r)))
# Blend the tangent of the top tube into the headset shoulder
for f in range(-4,5):
    g.v[R[-19][f]]+=dr(-1,-.7)*(9*(1-abs(f)/4))
    g.v[R[-18][f]]+=dr(-1,-.45)*(3.6*(1-abs(f)/4))
for idx,(a,b) in enumerate(zip(R,R[1:])):
    if idx>=len(R)-19:g.join(a,b)
# saddle and top junction
def shift(q,i,sign=1):return [q[(i+sign*j)%len(q)] for j in range(len(q))]
g.join(R[-1],shift(bot,2,-1))
for q,r in [(0,17.2),(0,16),(.5,15.87),(2,15.87),(42,15.87),(138,15.87),(160,15.87)]:
    new=g.loop(circle(seat-sa*q+X*max(0,(q-42)*.032),sw,r));g.join(R[0] if r==17.2 else prev,new);prev=new
g.f.append(prev)
a=shift(tt1,2)

for spec in [(801,827,817,855,21),(816,817,832,840,19),(839,801,855,824,17),(919,744,936,768,17),(1044,660,1061,685,17),(1142,604,1160,633,18),(1177,580,1195,618,21),(1198,566,1211,607,24)]:
    b=g.loop(station(*spec,blade));g.join(a,b);a=b
g.join(a,shift(tt2,10,-1))
for idx,(a,b) in enumerate(zip(R,R[1:])):
    if idx<len(R)-19:g.join(a,b,holes.get(idx,()))
shell=g.finish('Front triangle   /   continuous shell',paint)
shell.modifiers[0].levels=3
cut(shell,bb,Y,23.5,112)

C=trim
ring('BB  /  threaded shell',bb,Y,29.9,23,85,paint,.8,96)
ring('BB  /  internal sleeve',bb,Y,23.4,20.7,86,deep,.28)
for side in [-1,1]:
    u=Y*side
    ring('BB  /  dust seal',bb+u*43.5,u,25.4,20.1,2.5,black)
    ring('BB  /  bearing race',bb+u*44.7,u,21.8,19.7,1.7,graphite)
    tor('BB  /  retaining lip',bb+u*44.9,u,23.2,.45,graphite)
for d,t,r in [(-1,0,27.7),(1,130,31.3)]:
    p=head+ha*t;u=d*ha
    ring('Headset  /  bearing',p-u*4,u,r-4.2,r-7,11,graphite,.2)
    ring('Headset  /  seal',p+u*1.4,u,r,r-6.8,3,ink,.45)
    ring('Headset  /  chamfer',p+u*3,u,r-.9,r-7,1,black)
ring('Seat  /  liner',seat-sa*13,sa,15.91,15.5,26,deep,.1)
ring('Seat  /  clamp band',seat+sa*3,sa,21.2,18,12.5,black,.65)
ring('Seat  /  upper shoulder',seat+sa*9,sa,21.2,15.9,2,black)
for side in [-1,1]:
    box('Clamp  /  ears',seat+sw*22+sa*3+Y*side*5,sw,Y,(14,8,12),black,2.3)
cyl('Clamp  /  bolt',seat+sw*24+sa*3,Y,3,23,graphite)
def panel(n,points,d,w,m,rad=1):
    # planar forged/extruded sections. (cx,cy,x,y) specifies a quadratic segment
    vs=[]
    for key in points:
        if len(key)==2:vs.append(pt(*key,d))
        else:
            a,b,c=vs[-1],pt(*key[:2],d),pt(*key[2:],d)
            for j in range(1,7):
                t=j/6;vs.append((1-t)**2*a+2*t*(1-t)*b+t*t*c)
    if (vs[0]-vs[-1]).length<.0001:vs.pop()
    count=len(vs)
    faces=[list(range(count)),list(range(count,count*2))]
    for j in range(count):
        i=(j+1)%count;faces.append((i,j,count+j,count+i))
    o=mesh(n,[v+Y*t for t in [-w/2,w/2] for v in vs],faces,m)
    return bevel(o,rad,4)
def allen(n,p,u,r,m=black):
    # Recessed hex socket machined into a tapered flange
    cyl(n+'   /   flange',p-u*(r*.32),u,r,r*.31,m,r*.063,48)
    # 48 points are shared between the circular crown and the hex socket
    a=u.cross(Z if abs(u.z)<.9 else Y).normalized();b=u.cross(a)
    cage=Cage();loops=[]
    for t,rad,hexa in [(-.23,.84,0),(-.067,.82,0),(-.012,.71,0),(0,.663,0),(0,.397,1),(-.043,.335,1),(-.24,.335,1)]:
        v=[]
        for j in range(48):
            z=j*pi/24;d=a*cos(z)+b*sin(z)
            if hexa:d=d*(cos(pi/6)/cos((j%8-4)*pi/24))
            v.append(p+u*(t*r)+rad*r*d)
        loops.append(v)
    ids=cage.run(loops)
    cap=cage.finish(n+'   /   socket',m,0)
    cap.data.materials.append(graphite);cap.data.materials.append(deep)
    for f in cap.data.polygons:
        if 192<=f.index<240:f.material_index=1
        if f.index>=240:f.material_index=2
        if f.index>=144:f.use_smooth=False
    cyl(n+'   /   well',p-u*.164*r,u,r*.33,.018,deep,0,6)
def pivot(n,c,seatwidth,w,r):
    cyl(n+'   /   pin',c,Y,r*.58,w*2-1,graphite)
    for side in (-1,1):
        u=Y*side
        cyl(n+'   /   bushing',c+u*(seatwidth/2),u,r*.83,seatwidth,black,.45)
        cyl(n+'   /   cup',c+u*(w-1.5),u,r+1.45,3,ink,.6)
        tor(n+'   /   lip',c+u*w,u,r+.62,.44,graphite)
        allen(n,c+u*(w+2.5),u,r,black)
allen('Seat clamp',seat+sw*24+sa*3-Y*13,-Y,4.6,silver)
axle=pt(352,1128);swing=pt(774,1080);fulcrum=pt(819,1010)
toe=pt(827,1084);top=pt(813,904);anchor=pt(1001,767)
clevis=pt(779,903.578621434)
axis=(clevis-anchor).normalized();eye=anchor+axis*210
up=Y.cross(axis).normalized()
for sign in (-1,1):
    C=rear;u=Y*sign;tag='Drive  /  ' if sign<0 else 'Brake  /  '
    def stay(n,rows):
        return loft(tag+n,[station(*a[:5],soft,sign*a[5]) for a in rows],paint)
    low=stay('Chainstay',[(332,1121,332,1135,7,89),(343,1114,343,1145,9,88),(375,1115,375,1146,9,87),(493,1119,491,1150,10,72),(621,1122,619,1154,10,55),(703,1123,703,1157,9,50),(732,1119,745,1156,8,50),(777,1090,789,1130,8,50),(813,1069,827,1103,7,50),(837,1068,844,1094,6,50)])
    high=stay('Seatstay',[(332,1129,357,1141,7,89),(331,1117,365,1132,9,89),(362,1067,383,1097,10,86),(411,1049,425,1076,10,83),(562,985,575,1014,10,72),(724,919,739,951,9,58),(784,897,798,928,9,52),(816,882,822,922,8,50),(839,891,837,915,7,50)])
    panel(tag+'VCS upright',[(771,929),(797,938,797,955),(793,1078),(787,1101),(815,1101),(843,1096,843,1080),(842,931),(842,894,820,886),(809,882,786,897)],sign*50,14,paint,5)
    cut(low,axle,Y,6.25,250);cut(high,axle,Y,6.25,250)
    ring(tag+'Dropout',axle+u*87,u,16.5,6,22,graphite,.7)
    ring(tag+'Seal',axle+u*99,u,13,6,4,ink,.4)
    C=link
    panel('Rocker  /  '+tag,[(765,906),(764,888,783,889),(815,889),(829,889,829,909),(833,1007),(834,1024,820,1025),(804,1025,804,1008),(796,938),(788,919,765,916)],sign*36,10,black,3.5)
    panel('Lower link  /  '+tag,[(759,1081),(760,1062,775,1064),(829,1068),(845,1068,842,1087),(839,1102,825,1100),(771,1096),(760,1094,759,1081)],sign*36,10,black,4)
    C=main
    panel('VCS cradle  /  '+tag,[(780,973),(822,993),(844,1017,812,1028),(778,1032)],sign*16,12,paint,3)
    panel('Shock mount  /  '+tag,[(958,740),(1028,692),(1014,766),(1010,785,991,778)],sign*16,8,paint,3)
    C=susp
    a=clevis+u*26;b=eye+u*15
    loft('Piston  /  yoke '+tag,[profile(p+up*w,p-up*w,d,sq) for p,w,d in [(a+axis*10,9,3),(a,13,4),(a-axis*21,10,4),(b+axis*10,10,4),(b,13,4),(b-axis*9,8,4)]],black)
    C=link
    cyl('Rocker  /  clevis stub',clevis+u*32,Y,5.6,19,graphite)
    allen('Rocker  /  yoke fastener',clevis+u*42.4,u,7,black)
C=link
pivot('Pivot  /  rocker',fulcrum,25,42,10)
pivot('Pivot  /  main',swing,23,42,9)
pivot('Triangle  /  top',top,12,60,11)
pivot('Triangle  /  lower',toe,24,58,8)
pivot('Shock  /  front',anchor,20,22,7)
C=rear
hanger=panel('T-Type  /  hanger',[(341,1119),(344,1134),(337,1151),(340,1163,364,1145),(375,1128),(370,1112)],-86,8,black,1.5)
cut(hanger,pt(347,1151,-86),Y,5.2,21);cut(hanger,axle,Y,6,230)
ring('T-Type  /  thread',pt(347,1151,-86),Y,10,5,10,graphite,.4)
panel('Brake mount  /  fin',[(390,1078),(398,1012),(414,1011),(421,1029),(452,1020),(464,1003),(477,1002),(483,1037),(411,1085)],77,15,paint,2)
for i in range(2):
    p=pt(404+72*i,1008-8*i,76);u=dr(-.15,-1)
    ring('Brake mount  /  guide',p,u,8,3,17,black,.32)
    ring('Brake mount  /  washer',p+u*8.5,u,7.2,3,2,graphite,.25)
C=guard
loft('Chainstay  /  armour',[station(x,y,x,y+h,w,sq,-d) for x,y,h,w,d in [(417,1114,29,11,82),(489,1113,38,11,72),(615,1116,41,12,57),(703,1118,39,11,50),(727,1115,33,10,50)]],rubber)
for x in range(449,701,68):
    box('Chainstay  /  ridge',pt(x,1112+(x-449)*.018,-max(51,78-(x-449)*.12)),X,Y,(37,17,5),rubber,2)
loft('Downtube  /  bash guard',[station(x-6,y-6,x+3,y+3,w,soft) for x,y,w in [(841,1163,13),(910,1136,22),(963,1094,23),(992,1059,21)]],ink)
C=susp
cyl('Air  /  front eye',anchor,Y,12,23,black)
lathe('Air  /  Float X',anchor,axis,[(7,9),(17,13),(23,21),(26,23),(41,23),(45,23.5),(105,23.5),(108,24),(115,24),(118,21),(128,20),(130,17)],black,80,.65)
for t,r,m in [(26,23,graphite),(42,24,graphite),(48,24,graphite),(104,25,silver),(116,23,ink),(129,18,graphite)]:
    tor('Air  /  seal',anchor+axis*t,axis,r,.95,m)
p=anchor+axis*36-up*43
cyl('Air  /  neck',p+up*21,up,12,44,black)
lathe('Air  /  piggyback',p,axis,[(-17,12),(-13,16),(43,16),(49,18),(58,18),(61,14)],black,64,.6)
cyl('Air  /  compression dial',p-axis*20,axis,9,7,blue)
tor('Air  /  rebound',p-axis*13,axis,12,1.2,red)
for i in (57,63,101):tor('Air  /  band',anchor+axis*i,axis,23.65,.6,gold)
cyl('Piston  /  eye',eye,Y,13,30,black)
cyl('Piston  /  shaft',eye-axis*54,axis,12,94,gold)
tor('Piston  /  O-ring',eye-axis*19,axis,12,1.1,red)
pivot('Piston  /  pin',eye,14,20,7)
# fit skins and accessories against the evaluated subdivision surface
bpy.context.view_layer.update()
deps=bpy.context.evaluated_depsgraph_get()
ev=shell.evaluated_get(deps)
def hit(o,p,u,reach=115):
    ok,co,normal,i=o.ray_cast(p+reach*u,-u,distance=reach+50)
    if not ok:raise ValueError('ray missed: '+str(tuple(p)))
    return co
C=guard
for sign in [-1,1]:
    u=Y*sign;p=hit(ev,pt(1250,617),u)
    ax=dr(.74,-.67);b=ax.cross(u)
    box('Internal routing  /  gland',p-u*1.05,ax,b,(25,14.5,6.8),rubber,3.39)
    box('Internal routing  /  insert',p+u*2.2,ax,b,(19,10.8,2.65),ink,1.25)
    for k in [-1,1]:
        cyl('Internal routing  /  port',p+ax*k*4.5+u*3.55,u,3.45,.5,deep,.18)
        tor('Internal routing  /  lip',p+ax*k*4.5+u*3.75,u,3.56,.41,graphite,32)
fonts={}
def letters(n,string,mapper,width,height,m,font='Arial Black',slant=0):
    cu=bpy.data.curves.new(n,'FONT')
    if font not in fonts:
        import os
        path=Path(os.environ.get('BIKE_FONT_DIR','/System/Library/Fonts/Supplemental'))/(font+'.ttf')
        fonts[font]=bpy.data.fonts.load(str(path)) if path.is_file() else cu.font
    cu.body=string;cu.font=fonts[font];cu.size=10;cu.resolution_u=5;cu.space_character=1.04
    ob=obj(n,cu);bpy.context.view_layer.update()
    data=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.curves.remove(cu)
    bm=bmesh.new();bm.from_mesh(data)
    x0,x1=[func(v.co.x for v in bm.verts) for func in (min,max)]
    z0,z1=[func(v.co.y for v in bm.verts) for func in (min,max)]
    bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0001)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    if abs(height)>=10:bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=4,use_grid_fill=True)
    for v in bm.verts:
        z=((v.co.y-z0)/(z1-z0)-.5)*height
        x=((v.co.x-x0)/(x1-x0)-.5)*width+z*slant
        v.co=mapper(x,z)
    bm.to_mesh(data);bm.free();data.materials.append(m)
    o=obj(n,data);return o
C=logo
slope=dr(.556,-.831);cross=dr(-.831,-.556)
for sign in (-1,1):
    def map_logo(x,z):
        return hit(ev,pt(1088,875)-slope*sign*x+cross*z,Y*sign)+Y*sign*.55
    for k,character in enumerate('COMMENCAL'):
        letters('Down tube  /  '+character,character,lambda x,z:map_logo(x+(k-4)*44,z),15.8,23,accent,'Arial Black',.06)
    C=rear
    letters('Swingarm  /  META','META V5',lambda x,z:pt(725,939)+dr(.925,-.38)*(-x*sign)+dr(-.38,-.925)*z+Y*sign*(67+sign*x*.085),49,7,grey,'Arial Bold',.15)
    C=logo
C=susp
for sign in (-1,1):
    letters('Air  /  Fox','FOX',lambda x,z:anchor-up*(43-z)+axis*(62+x*sign)+Y*sign*16.6,30,9,red,'Arial Black',.17)
    letters('Air  /  Float','FLOAT X',lambda x,z:anchor+up*z+axis*(81+x*sign)+Y*sign*24.2,48,9,grey,'Arial Black',.15)
C=guard
for x,y in [(1047,703),(1102,666)]:
    normal=dr(.55,.84);p=hit(ev,pt(x,y),normal)
    cyl('Accessory boss',p+normal*2,normal,5.6,5,graphite)
    allen('Accessory screw',p+normal*6,normal,4.8,black)
# Weld ripples follow the evaluated head and seat junctions.
for sign in (-1,1):
    for x,y,dx,dy in [(1234,543,20,38),(1209,628,36,27),(763,815,13,52)]:
        points=[]
        for i in range(33):
            t=i/32
            try:points.append(hit(ev,pt(x+t*dx+sin(t*pi*16)*.65,y+t*dy),Y*sign))
            except ValueError:continue
        if len(points)>5:tube('TIG  /  bead',points,1.7,paint)
# Local origins keep small parts convenient to isolate and manipulate.
bpy.context.view_layer.update()
for col in [main,trim,rear,link,susp,guard,logo]:
    for o in col.objects:
        if o.type!='MESH' or o==shell or o.location.length>.001:continue
        p=sum((V(x) for x in o.bound_box),V())/8
        if 'Rocker' in o.name:p=fulcrum
        if 'Chainstay' in o.name and col==rear:p=swing
        if 'Seatstay' in o.name and col==rear and 'bridge' not in o.name:p=axle
        o.data.transform(Matrix.Translation(-p));o.location=p
# Keep the drill tools and all graphics attached to the whole frameset.
assembly=obj('META V5   /   整车架',None,main)
assembly.empty_display_size=28;assembly.empty_display_type='PLAIN_AXES'
for col in [main,trim,rear,link,susp,guard,logo,jigs]:
    for o in col.objects:
        if o!=assembly:o.parent=assembly
assembly['Scale']='Estimated from a single drive-side photo, approx. 0.90 pixels per mm.'
assembly['Purpose']='Static visual model. Hidden geometry inferred. Not a production drawing.'
assembly['Reference']='COMMENCAL META V5 Chalk • full suspension'
for i,col in enumerate([main,trim,rear,link,susp,guard,logo,jigs,studio]):
    col.color_tag='COLOR_0'+str([3,8,3,2,5,8,2,1,6][i])
bpy.context.view_layer.update()
for font in list(bpy.data.fonts):
    if font.filepath not in ('','<builtin>'):bpy.data.fonts.remove(font)
exec((root/"studio.py").read_text())
