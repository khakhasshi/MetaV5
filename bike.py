"""Build from the saved frame: Blender -b --factory-startup -P bike.py -- profile perspective reverse transmission cockpit"""
import bpy, bmesh, sys, math, ast
from mathutils import Vector as V, Matrix, Quaternion
from math import pi, sin,cos,sqrt,atan2,acos,asin,radians
from pathlib import Path
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
draft='draft' in args
bpy.ops.wm.open_mainfile(filepath=str(root/'MetaV5.blend'))
s=bpy.context.scene;s.name='MetaV5   /   Trail'
bpy.context.preferences.filepaths.save_version=0
def named(seq,prefix):return next(o for o in seq if o.name.startswith(prefix))
main,trim,rear,link,susp,guard,logo,jigs,studio=[named(s.collection.children,'%02d'%i) for i in range(1,10)]
paint,accent,bronze,rubber,black,ink,deep,graphite,silver,gold,blue,red,grey,white=[named(bpy.data.materials,'%02d'%i) for i in range(1,15)]
assembly=named(main.objects,'META V5')
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
# Import only the modeling primitives, without executing the frame builder.
lib=(root/'frame.py').read_text()
for node in ast.parse(lib).body:
    if isinstance(node,(ast.FunctionDef,ast.ClassDef)) and (node.lineno<140 or node.name in ['panel','allen']):
        exec(ast.get_source_segment(lib,node))
    if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ['oval','soft','blade','chisel','sq']:exec(ast.get_source_segment(lib,node))
seat=pt(724,728);sa=dr(-.261,-.96534);sw=dr(-.96534,.261)
head=pt(1271,511);ha=dr(.4305111,.9025853);hw=dr(.9025853,-.4305111)
bb=pt(791,1156)
axle=pt(352,1128);fa=pt(1623,1128)
new=[]
for i,(n,col) in enumerate([('后轮   ·   Rear 29',4),('前轮   ·   Front 29',4),('避震前叉   ·   Fork',2),('液压碟刹   ·   Brakes',1),('牙盘与曲柄   ·   Cranks',5),('飞轮与后拨   ·   Drivetrain',5),('链条   ·   Chain',5),('升降座管与鞍座   ·   Saddle',6),('车把与控制器   ·   Cockpit',6),('线管   ·   Hoses',8)]):
    c=group('%02d   /   '%(10+i)+n);c.color_tag='COLOR_0'+str(col);new.append(c)
rw,fw,fork,brakes,cranks,drive,chain,saddle,bars,hoses=new
tread=material('Tread   /   soft compound','202123',.02,.63)
casing=material('Casing   /   EXO+','18191c',.08,.52)
rim=material('Carbon   /   matte','151619',.39,.36,.13)
yellow=material('Sidewall   /   race yellow','ffeb07',0,.39)
alloy=material('Alloy   /   bead blasted','d4d3cb',.74,.31)
steel=material('Alloy   /   nickel','abaea7',.82,.235)
spokemat=material('Steel   /   bladed black','2a2c2d',.64,.31)
stanchion=material('Kashima   /   fork','c07e30',.73,.225,.21)
leather=material('Saddle   /   microtex','232426',.05,.52)
orange=material('FOX   /   Factory orange','ff5106',.19,.25,.31)
forkblack=material('Casting   /   satin basalt','22252a',.32,.35,.17)
signal=material('Factory   /   vermilion','fc5231',.15,.32)
def radial(a):return X*cos(a)+Z*sin(a)
def tan(a):return Z*cos(a)-X*sin(a)
def shaft(n,a,b,r,m,be=.2,N=32):
    return cyl(n,(a+b)*.5,(b-a).normalized(),r,(b-a).length,m,be,N)
def ovalring(c,a,b,w,h,N=20):
    return [c+a*w*cos(2*pi*i/N)+b*h*sin(2*pi*i/N) for i in range(N)]
def finish(g,n,m,be=0,smooth=False):
    o=mesh(n,g.v,g.f,m,smooth)
    return bevel(o,be,2)
def beam(g,p,u,v,dims,slant=0):
    a,b,h=[x/2 for x in dims];w=u.cross(v).normalized()
    g.run([[p+u*(a*i+j*slant)+v*b*j+w*h*k for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]] for k in [-1,1]])
def rod(g,a,b,r,N=10,r2=None):
    u=(b-a).normalized();v=u.cross(Y if abs(u.y)<.88 else Z).normalized();w=u.cross(v)
    g.run([ovalring(a,v,w,r,r,N),ovalring(b,v,w,r2 or r,r2 or r,N)])
def prism(g,p,u,v,points,w):
    d=u.cross(v).normalized()*w/2
    g.run([[p+u*x+v*y+d*j for x,y in points] for j in [-1,1]])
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
    if height>=10:bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=2,use_grid_fill=True)
    for v in bm.verts:
        z=((v.co.y-z0)/(z1-z0)-.5)*height
        x=((v.co.x-x0)/(x1-x0)-.5)*width+z*slant
        v.co=mapper(x,z)
    bm.to_mesh(data);bm.free();data.materials.append(m)
    o=obj(n,data);return o
def circular(n,string,p,side,R,phi,width,h,m,depth,font='Arial Black',shear=.19):
    if phi<0:width=-width;h=-h
    return letters(n,string,lambda x,z:p+radial(phi+x*side/R)*(R+z)+Y*side*(depth(z) if callable(depth) else depth),width,h,m,font,shear)
def band(n,p,axis,r,dep,a,b,m,N=72):
    g=Cage()
    for i in range(N+1):
        vec=radial(a+(b-a)*i/N)
        q=g.loop([p+vec*(r+x)+Y*(axis+y) for x,y in [(-dep,0),(dep,0),(dep,.25),(-dep,.25)]])
        if i:g.join(last,q)
        else:g.f.append(q)
        last=q
    g.f.append(q);return finish(g,n,m,0,True)
def wheel(p,outer,front):
    R=outer-58;inner=R-20;N=256
    # Low asymmetric rim section and folded bead shoulders.
    lathe('Rim  /  carbon',p,Y,[(-14,R+1),(-17,R),(-18,R-4),(-17,R-13),(-14,R-17),(-8,inner),(8,inner),(14,R-17),(17,R-13),(18,R-4),(17,R),(14,R+1)],rim,N,0,True)
    section=[(-15,R-2),(-21,R+1),(-25,R+4),(-28,R+9),(-29,R+15),(-30,R+23),(-30.3,R+28),(-30,R+32),(-28,R+38),(-25,R+43),(-20,R+47),(-14,R+49),(-7,R+50),(0,R+50.5)]
    lathe('Tyre  /  reinforced sidewall',p,Y,section+[(-d,r) for d,r in section[-2::-1]],casing,N,0,True)
    for sign in [-1,1]:
        for depth,r,w,m in [(18,R-5,.36,grey),(28.55,R+12,.58,tread),(30,R+32,.52,tread),(25,R+4,.72,rubber),(29.5,R+19,.26,rubber)]:
            tor('Bead  /  ridge',p+sign*Y*depth,Y,r,w,m,N)
    # Alternating ramped and siped blocks, shoulder lugs pitched outward.
    central=Cage();edge=Cage()
    count=84 if front else 78
    for i in range(count):
        for sign in [-1,1]:
            for side in (False,True):
                theta=2*pi*(i+(.48 if side else .06*sign))/count
                u=tan(theta);rad=radial(theta);j=i%2
                tilt=(.71 if side else .12+.135*j)*sign
                v=Y*cos(tilt)-rad*sin(tilt);w=rad*cos(tilt)+Y*sin(tilt)
                pos=p+rad*(R+((44.3 if j else 45.5) if side else (50 if not j else 49.3)))+Y*sign*((22 if j else 20.9) if side else (7 if not j else 10))
                l=17.8 if side else (15.5 if j else 13.4);b=11.8 if side else (10 if j else 12)
                slope=sign*((-1 if j else 1)*.13 if side else (-.24 if j else .21))
                g=edge if side else central
                for lo,hi in [(-.5,.10),(.157,.5)]:
                    rows=[]
                    for h,f in [(-2.4,1.24),(2,1.06),(7.8 if not side else 8.55,.86)]:
                        pts=[]
                        for x,y in [(lo+.062,-.5),(hi-.05,-.5),(hi,-.38),(hi,.42),(hi-.06,.5),(lo+.04,.5),(lo,.43),(lo,-.43)]:
                            pts.append(pos+u*((x+y*slope)*l*f)+v*(b*y*f)+w*(h-max(h,0)*x*.11))
                        rows.append(pts)
                    g.run(rows)
    finish(central,'Tread  /  siped centre lugs',tread,.51)
    finish(edge,'Tread  /  shoulder blocks',tread,.57)
    for sign in [-1,1]:
        def surface(z):return 30.74+z*.065-.005*z*z
        circular('Tyre  /  model','SCHWALBE',p,sign,R+23,pi/2,225,14,white,surface,'Arial Black',.18)
        circular('Tyre  /  brand','TACKY CHAN',p,sign,R+23,-pi/2,216,13,white,surface,'Arial Black',.19)
        for i,(v,w,m) in enumerate([('SOFT' if front else 'ULTRA',36,orange)]):
            circular('Tyre  /  spec',v,p,sign,R+23,pi/2+sign*(.43+i*.17),w,7,m,surface)
        for a in [pi/2,-pi/2]:
            band('Rim  /  label',p,sign*18.2,R-9,8,a-.05,a+.05,ink,8)
            circular('Rim  /  wordmark','DT SWISS',p,sign,R-9,a,98,10,white,18.45)
        for a in [.03,pi+.03]:
            for k in range(3):band('Rim  /  ink',p,17.74*sign,R-9,5.4,a+k*.101,a+.084+k*.101,graphite,6)
    # Hub body, spoke flanges and through axle
    left,right=(-35,28) if front else (-24,36)
    lathe('Hub  /  barrel',p,Y,[(left-6,15),(left,19),(left+4,15),(left+12,12),(right-10,13),(right,20),(right+6,16)],black,64,.6)
    length=55 if front else 74
    cyl('Hub  /  hollow spindle',p,Y,10.4,length*2,graphite)
    for sign,d in [(-1,left),(1,right)]:
        cyl('Hub  /  flange',p+Y*d,Y,24,4,black,.75)
        cyl('Hub  /  flange shoulder',p+Y*(d-sign*2.8),Y,21,4,graphite)
        cyl('Hub  /  spacer',p+Y*sign*(length-3),Y,14,9,black)
        tor('Hub  /  seal',p+Y*sign*(length-6),Y,14,.67,silver)
    rods=Cage();nipples=Cage();spokeheads=Cage()
    for i in range(32):
        a=2*pi*(i+.5)/32;other=i%2;facing=1 if i%4<2 else -1
        phi=a+facing*2*pi*5.5/32
        b=p+Y*((right if other else left)+facing*2)+radial(phi)*21
        e=p+radial(a)*(inner+1)+Y*(2 if other else -2)
        u=(e-b).normalized()
        rod(rods,b,e,1.02,8)
        rod(nipples,e-12*u,e,1.67,8,2.15)
        rod(spokeheads,b-Y*2.6,b+Y*2.6,1.86,8)
    finish(rods,'32   /   crossed spokes',spokemat,0,True)
    finish(nipples,'32   /   nipples',graphite,.2)
    finish(spokeheads,'Hub  /  spoke heads',steel)
    valve=radial(.77 if front else 3.92)
    lathe('Presta valve',p+valve*inner,-valve,[(-3,4),(4,4),(5,2.6),(20,2.6),(21,3),(29,3),(31,2)],black,20,.28)
    tor('Valve  /  lockring',p+valve*(inner-4),valve,4,.85,graphite,24)
C=rw;wheel(axle,373,False)
C=fw;wheel(fa,373,True)
# Disc rings are built as an annulus tiled around a pair of offset vent rows.
def pierced(n,p,R,row,count,m,h,holes=1.95,phase=0,scallop=0):
    vs=[];fs=[];r1=R-row/2;r2=R+row/2
    for j in range(count):
        phi=2*pi*j/count+phase
        u=radial(phi);v=tan(phi)
        for k in range(12):
            a=k*2*pi/12;vs.append(p+u*(R+holes*cos(a))+v*holes*sin(a))
        for k in range(12):
            a=k*2*pi/12;mag=max(abs(cos(a)),abs(sin(a)))
            theta=phi+pi/count*sin(a)/mag
            r=R+row*.5*cos(a)/mag
            if r>R:r+=scallop*(.5+.5*cos(theta*18))*(r-R)/(.5*row)
            vs.append(p+radial(theta)*r)
        b=j*24
        for k in range(12):
            k2=(k+1)%12
            fs.append((b+k,b+k+12,b+k2+12,b+k2))
    o=mesh(n,vs,fs,m,False,check=False)
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.001);bm.to_mesh(o.data);bm.free()
    mod=o.modifiers.new('Gauge','SOLIDIFY');mod.thickness=h;mod.offset=0
    return bevel(o,.11,2)
def disc(center,offset,R):
    p=center+Y*offset
    pierced('Rotor  /  swept track A',p,R-4.25,6.8,78,alloy,1.94,1.86,0,1.48)
    pierced('Rotor  /  swept track B',p,R-10.7,6.5,78,steel,1.91,1.94,pi/78)
    ring('Rotor  /  inner rail',p,Y,R-13.7,R-15.55,1.95,steel,.12,192)
    ring('Rotor  /  centrelock',p,Y,26,13,2.3,graphite)
    ring('Rotor  /  locknut',p+Y*2,Y,18,11,4,black)
    cyl('Rotor  /  adapter',p-Y*4,Y,17,9,graphite,.4)
    g=Cage()
    for i in range(6):
        a=i*pi/3+.12;u=radial(a);v=tan(a)
        prism(g,p,u,v,[(19,-6),(30,-6),(62,5),(R-16,2),(R-14,10),(66,13),(49,10),(68,33),(R-26,45),(R-32,51),(32,9),(19,6)],2.1)
        cyl('Rotor  /  bolt',p+u*21+Y*1.6,Y,3.55,3.2,steel,.3,16)
        cyl('Rotor  /  hex',p+u*21+Y*3.3,Y,1.96,.45,deep,.07,6)
        for t in (a+.068,a+.59):
            cyl('Rotor  /  rivet',p+radial(t)*(R-15.1),Y,4.3,2.9,steel,.3,24)
            cyl('Rotor  /  rivet core',p+radial(t)*(R-15.1),Y,1.8,3.12,graphite,.15,16)
    finish(g,'Rotor  /  spider',silver,.65)
def caliper(p,u):
    v=Y.cross(u).normalized()
    for side in (-1,1):
        box('Caliper  /  pad',p+Y*side*5,u,v,(49,18,5),graphite,1.6)
        box('Caliper  /  piston body',p+Y*side*12,u,v,(63,25,15),black,6.5)
        for a in (-14,14):
            cyl('Caliper  /  piston',p+u*a+Y*side*15,Y,11,13,black,1.6)
            cyl('Caliper  /  cover',p+u*a+Y*side*21,Y,8,3,graphite,.6)
    for a in (-22,22):
        box('Caliper  /  bridge',p+u*a+v*14,u,v,(14,11,35),ink,3.2)
        allen('Caliper',p+u*a+v*14+Y*19,Y,4.25,silver)
C=brakes;disc(fa,46,101.5);disc(axle,62,93)
caliper(pt(1530,1115,46),ha);caliper(pt(402,1042,62),dr(1,.5))
shaft('Adapter  /  rear',pt(404,1008,77),pt(426,1048,77),7.5,black)
shaft('Adapter  /  rear',pt(476,1000,77),pt(426,1048,77),7.5,black)
C=fork
# Steerer, offset crown and two independent cast lowers.
crown=head+ha*130
cyl('Steerer',head+ha*37,ha,15.4,203,black,.8)
lathe('Fork  /  shoulder',crown,ha,[(2,29),(7,31),(15,28),(23,23)],black,64,1)
legOrigin=crown+hw*20
length=(fa-legOrigin).dot(ha)
offset=(fa-legOrigin).dot(hw)
def leg(sign,t):return legOrigin+ha*t+Y*(66*sign)
def bridgepath(stations,name,m):
    loft(name,[ovalring(c,hw,ha,w,h,24) for c,w,h in stations],m)
bridgepath([(legOrigin+Y*d+ha*t-hw*f,w,h) for d,t,w,h,f in
            [(-75,48,19,17,1),(-64,47,24,20,2),(-48,27,24,13,4),(-25,13,26,10,11),(0,12,26,10,19),(25,13,26,10,11),(48,27,24,13,4),(64,47,24,20,2),(75,48,19,17,1)]],'Fork  /  crown',forkblack)
for sign in [-1,1]:
    u=Y*sign;q=leg(sign,0)
    lathe('Crown  /  stanchion seat',q,ha,[(23,21),(25,23.6),(61,23),(66,21.2)],forkblack,64,.9)
    for t,r,h,m in [(22,19.5,4,ink),(19,15,4,graphite),(16,13.5,3,blue if sign<0 else black),(14,9.1,3,blue),(12,4.6,2,silver)]:
        cyl('Fork  /  compression',q+ha*t,ha,r,h,m,.55,48)
    cyl('Fork  /  36 mm stanchion',q+ha*157,ha,18,196,stanchion,.18)
    for t,r,h,m in [(244,21.1,5,rubber),(248,23,6,ink),(251,24.1,3,graphite),(259,24.7,15,black),(268,24.25,4,graphite)]:
        cyl('Fork  /  wiper',q+ha*t,ha,r,h,m,.35)
    lathe('Fork  /  magnesium lower',q,ha,[(265,23.9),(286,24.5),(311,23.7),(358,22.9),(490,22.7),(539,22.1),(length+7,20),(length+11,18)],orange,80,.85)
    cyl('Fork  /  foot',q+ha*(length+13),ha,14.8,7,black,.65)
    cyl('Fork  /  rebound',q+ha*(length+17),ha,9,3,red if sign==1 else graphite,.42)
    center=fa+u*66
    box('Fork  /  dropout bridge',center-hw*14-ha*7,hw,ha,(55,39,22),orange,10)
    cyl('Fork  /  dropout',center,Y,18.8,26,black,1.2)
    allen('Fork  /  axle cap',center+u*16,u,13.3,graphite)
    tor('Fork  /  shoulder',center+u*13,u,15,.46,silver)
    def label(n,txt,t,r,w,h,m,shear=0):
        def project(x,z):
            a=z/r
            return q+ha*(t-x*sign)+(u*cos(a)+hw*sign*sin(a))*(r+.36)
        letters(n,txt,project,w,h,m,'Arial Black',shear)
    label('Fork  /  graphite decal','FOX',433,23,97,31,ink,.18)
    def crossmark(n,txt,t,r,w,h,m):
        letters(n,txt,lambda x,z:q+ha*(t-z)+(u*cos(x/r)-hw*sign*sin(x/r))*(r+.38),w,h,m,'Arial Black',.12)
    crossmark('Fork  /  series','36',365,23.2,32,18,ink)
    crossmark('Stanchion  /  finish','FLOAT',90,18,21,4,grey)
    crossmark('Fork  /  tune','GRIP',260,24.8,18,4,white)
    for t in [341,348,499]:
        ring('Casting  /  stripes',q+ha*t,ha,23.59,22,3,graphite,.15)
# bridge clears the tread at the leading edge
rows=[]
for d,t,k,w,h in [(-68,291,4,21,22),(-66,272,18,20,17),(-56,239,38,15,13),(-49,207,48,12,12),(-38,187,49,11,11),(-22,178,49,11,9),(0,174,49,11,9),(22,178,49,11,9),(38,187,49,11,11),(49,207,48,12,12),(56,239,38,15,13),(66,272,18,20,17),(68,291,4,21,22)]:
    v=(ha*max(.09,1-abs(d)/54)-Y*max(-1,min(1,d/42))).normalized()
    rows.append(ovalring(legOrigin+ha*(t-16)+hw*k+Y*d,hw,v,w,h))
loft('Fork  /  sculpted arch',rows,orange)
rows=[]
for a,r,w,h in [(.14,390,21,1),(.21,389,37,2.4),(.39,388,43,3),(.54,388,44,3),(.68,388,43,2.8),(.91,389,39,2.4),(1.02,391,30,2),(1.05,392,20,1)]:
    fenderdir=Z*cos(a)-X*sin(a)
    rows.append(ovalring(fa+fenderdir*(r-8),Y,fenderdir,w*.83,h*.62))
loft('Fork  /  mudguard',rows,rubber)
for sign in (-1,1):
    shaft('Fork  /  mudguard brace',fa+ha*(-380)+Y*sign*28,legOrigin+ha*165+hw*49+Y*sign*28,5,rubber,1)
for t in [-26,26]:
    p=pt(1530,1115,64)+ha*t
    shaft('Fork  /  brake boss',p,p+hw*46,9.5,orange,.8)
    allen('Brake mount',p-hw*4,-hw,5,silver)
C=fw;cyl('15 mm axle',fa,Y,7.5,158,ink)
C=rw;cyl('12 mm axle',axle,Y,6,215,ink)
for sign in [-1,1]:
    allen('Rear axle',axle+Y*109*sign,Y*sign,10.2,black)
C=saddle
lathe('Dropper  /  insert',seat,sa,[(-28,15.35),(10,15.45),(38,15.65),(44,17.8),(58,17.8),(60,15.5)],graphite,64,.5)
cyl('Dropper  /  collar',seat+sa*51,sa,18.15,14.5,ink,1)
for t,r,m in [(45,17.65,graphite),(57,17.6,black),(60,15.7,rubber),(62,14,graphite)]:
    tor('Dropper  /  seal',seat+sa*t,sa,r,.77,m,48)
lathe('Dropper  /  sliding post',seat,sa,[(50,12.7),(257,12.7),(270,14.5),(278,17),(282,17.5)],stanchion,64,.4)
basept=pt
def pt(x,y,d=0):return basept(x-4,y-14,d)
box('Dropper  /  cradle',pt(655,474),X,Y,(48,48,11),black,4)
box('Dropper  /  clamp',pt(654,462),X,Y,(53,47,6),black,2.65)
for sign in [-1,1]:
    p=pt(653+sign*21,475)
    shaft('Dropper  /  seat bolt',p-Z*10,p+Z*18,3.8,graphite)
    allen('Dropper  /  clamp bolt',p-Z*10,-Z,5.3,black)
    tube('Saddle  /  rail',[pt(x,y,sign*d) for x,y,d in [(560,422,51),(587,444,37),(616,467,21),(653,467,21),(694,464,21),(736,443,14),(756,440,12)]],3.65,silver)
# Longitudinal saddle sections, relieved channel, separate base pan
sections=[(537,409,414,37),(540,407,419,56),(554,410,426,68),(578,416,440,73),(599,420,447,71),(625,424,450,62),(651,426,449,48),(675,426,446,34),(701,426,443,25),(741,426,443,20),(774,428,445,19),(788,430,443,14),(792,433,441,7),(793,436,439,2)]
def sad(name,offset,m):
    loops=[]
    for x,y,z,r in sections:
        p=pt(x,y);h=z-y
        width=(.96 if offset else 1)*r
        a=[(0,.24),(.22,.18),(.33,.03),(.63,-.018),(.88,.05),(.998,.24),(1,.54),(.94,.81),(.7,.95),(0,1)]
        loop=[]
        for f,k in a+[(-f,k) for f,k in a[-2:0:-1]]:
            if offset:dz=h*(.64+.36*k)+3
            else:dz=h*k
            loop.append(p+Y*(f*width)-Z*dz)
        loops.append(loop)
    loft(name,loops,m)
sad('Saddle  /  shell',1,ink);sad('Saddle  /  padding',0,leather)
for sign in [-1,1]:
    tube('Saddle  /  seam',[pt(x,y+.69*(z-y),r*.942*sign) for x,y,z,r in sections[1:-1]],.64,graphite)
    letters('Saddle  /  mark','FIZIK',lambda x,z:pt(748-x*sign,435-z,sign*21.05),27,4.2,white,'Arial Bold',.1)
pt=basept
C=bars
lathe('Stem  /  headset stack',head,-ha,[(2,27),(10,24.7),(12,23.6),(20,22)],black,64,.6)
for d in (4,11,17):tor('Headset  /  spacer',head-ha*d,ha,25-d*.15,.66,graphite)
stem=head-ha*39
handle=stem+hw*44
cyl('Stem  /  steerer clamp',stem,ha,23.4,39,black,.8)
cyl('Stem  /  cap',head-ha*69,ha,18,4,ink,.7)
cyl('Stem  /  spacer',head-ha*63,ha,19,9,graphite,.8)
allen('Stem  /  preload',head-ha*73,-ha,5.9,black)
box('Stem  /  ear',stem-hw*19,hw,Y,(16,29,36),black,4)
for t in [-10,10]:allen('Stem  /  pinch',stem-hw*22+ha*t-Y*16,-Y,5.1,graphite)
loft('Stem  /  body',[ovalring(stem+hw*d,ha,Y,h,b) for d,h,b in [(0,18,18),(12,18,20),(26,16,19),(40,22,23),(44,22,23)]],forkblack)
cyl('Stem  /  bar clamp',handle,Y,23.6,48,black,.8)
for sign in [-1,1]:
    box('Stem  /  faceplate',handle+hw*17+Y*16*sign,hw,Y,(11,15,51),black,4)
    for j in [-1,1]:
        allen('Stem  /  faceplate screw',handle+hw*24+Y*16*sign+ha*19*j,hw,5,graphite)
barStations=[(0,0,0,17.5),(38,0,0,17.5),(58,0,0,16.8),(80,-1,1,15.5),(110,-1,11,14),(140,0,20,12.5),(169,-1,21,11.2),(220,-8,24,11.2),(345,-26,30,11.2),(392,-33,32,11.2)]
loft('Handlebar  /  riser',[ovalring(handle+Y*d+X*x+Z*z,X,Z,r,r,24) for d,x,z,r in [(-d,x,z,r) for d,x,z,r in barStations[:0:-1]]+barStations],rim)
for sign in [-1,1]:
    u=Y*sign;dir=(u-X*.144+Z*.047).normalized()
    gstart=handle+u*260-X*13.6+Z*25.9
    lathe('Lock-on grip',gstart,dir,[(0,13),(6,15),(13,15.6),(116,15.6),(126,16.7),(132,16.5),(134,15)],rubber,64,.55)
    ridges=Cage()
    for k in range(39):
        a=k*2*pi/39
        v=dir.cross(Z).normalized()
        vec=Quaternion(dir,a)@v
        for start,end in [(12,47),(49,83),(85,123)]:
            rod(ridges,gstart+dir*start+vec*15.5,gstart+dir*end+vec*15.5,.8,6)
    finish(ridges,'Grip  /  longitudinal ribs',tread,.17)
    for t in [0,125]:
        cyl('Grip  /  locking collar',gstart+dir*(t+3),dir,16.7,7,graphite,.6)
        tor('Grip  /  retainer',gstart+dir*(t+5.5),dir,16.7,.35,black,40)
    p=gstart+dir*134
    cyl('Grip  /  end',p,dir,16.4,3,ink,.9)
    tor('Grip  /  end plug',p+dir*1.65,dir,10.9,.68,graphite)
    allen('Grip',p+dir*2.7,dir,4.8,black)
    for t in [-14,-40]:
        ring('Lever  /  split clamp',gstart+dir*t,dir,15,10.7,10,black,.58)
        box('Lever  /  clamp ears',gstart+dir*t+Z*13,Y,Z,(10,10,15),black,1.6)
        allen('Lever  /  screw',gstart+dir*t+Z*13+X*8,X,3.8,silver)
    down=dr(.8,.6);lever=gstart-dir*16+down*42
    shaft('Brake lever  /  piston',gstart-dir*16+down*8,lever,9.2,black,1)
    box('Brake lever  /  reservoir',lever-dir*13,down,dir,(26,46,18),forkblack,4)
    box('Brake lever  /  reservoir cap',lever-dir*13+dr(.6,-.8)*9,down,dir,(21,42,3),black,1.3)
    cyl('Brake lever  /  pivot',lever,dr(.6,-.8),6,22,graphite,.7)
    allen('Brake lever',lever+dr(.6,-.8)*12,dr(.6,-.8),4.4,silver)
    tube('Brake lever  /  blade',[lever,lever+dir*14+down*13,lever+dir*39+down*20,lever+dir*67+down*15,lever+dir*76+down*18],4.9,black)
    shaft('Shifter  /  body',gstart-dir*39,gstart-dir*34-Z*30,11,ink,1.7)
    for j in [0,1]:
        box('Shifter  /  thumb paddle',gstart-dir*(21-j*14)-Z*(27+j*6)-X*10,dir,X,(35,20,6),black,2.8)
    C=hoses
    start=lever-dir*34
    shaft('Brake  /  ferrule',start,start-dir*19,4,graphite)
    if sign==1:
        tube('Front  /  hydraulic hose',[start,start-dir*36,pt(1329,460,75),pt(1350,488,42),pt(1380,619,43),pt(1450,747,45),pt(1423,857,56),pt(1439,985,61),pt(1456,1064,60),pt(1520,1101,55)],2.38,rubber)
        box('Front  /  hose clip',pt(1405,768,44),ha,Y,(12,13,12),black,2)
    else:
        tube('Rear  /  hydraulic hose',[start,start-dir*35,pt(1326,463,-103),pt(1340,491,-67),pt(1323,541,-51),pt(1250,617,-32)],2.28,ink)
    tube('Control  /  housing',[gstart-dir*40-Z*25,gstart-dir*92-Z*29,pt(1306,471,sign*90),pt(1336,516,sign*64),pt(1250,617,sign*32)],1.85,rubber)
    C=bars
C=hoses
tube('Rear  /  hose exit',[pt(510,1014,79),pt(483,1021,85),pt(450,1014,91),pt(416,1020,83),pt(403,1034,73)],2.35,ink)
# 1x12 transmission. Build the four pitch circles and common tangents before
# meshing teeth, and clock each sprocket to the nearest chain roller.
C=drive
stack=[52,44,38,32,28,24,21,18,16,14,12,10]
def plane(i):return -31.5-i*3.58
cy=plane(4)
guide=pt(399,1227,cy);jockey=pt(328,1303,cy)
wheelpath=[(bb-Y*68,32,1),(axle+Y*cy,28,1),(guide,11,-1),(jockey,12,1)]
def pitch(t):return 6.35/sin(pi/t)
def tangents():
    incoming=[];outgoing=[]
    for i,(p,n,w) in enumerate(wheelpath):
        q,k,f=wheelpath[(i+1)%4]
        v=q-p;v.y=0
        angle=atan2(v.z,v.x)-w*acos((pitch(n)-f*w*pitch(k))/v.length)
        outgoing.append(angle);incoming.append(angle+(pi if f!=w else 0))
    incoming=incoming[-1:]+incoming[:-1]
    lengths=[];segments=[];starts=[]
    for i,(p,n,w) in enumerate(wheelpath):
        q,k,f=wheelpath[(i+1)%4]
        span=(w*(outgoing[i]-incoming[i]))%(2*pi)
        starts.append(sum(lengths))
        lengths.append(pitch(n)*span)
        segments.append(lambda t,p=p,r=pitch(n),a=incoming[i],b=w*span:p+radial(a+t*b)*r)
        end=p+radial(outgoing[i])*pitch(n);start=q+radial(incoming[(i+1)%4])*pitch(k)
        lengths.append((end-start).length)
        segments.append(lambda t,a=end,b=start:a.lerp(b,t))
    total=sum(lengths);N=round(total/25.4)*2;step=total/N
    def at(distance):
        for l,fn in zip(lengths,segments):
            if distance<l:return fn(distance/l)
            distance-=l
        return segments[0](0)
    print('Chain: links',N,'nominal spacing',step)
    return [at(step*i) for i in range(N)],[incoming[i]+w*(pi/n-(starts[i]%step)/pitch(n)) for i,(p,n,w) in enumerate(wheelpath)]
path,phases=tangents()
def cog(name,p,n,th,m,arms,phase=0,style=0):
    R=pitch(n);ri=max(R-(11 if style==1 else 8.7),9.5)
    start=8 if style==2 else min(17,ri-1.35)
    cage=Cage()
    for j in range(n):
        for x,y in [(-.5,-3.3),(-.33,-3.1),(-.23,-1.6),(-.147,2.3),(-.104,3.6),(.088,3.6),(.15,2.6),(.224,-1.8),(.319,-3.02)]:
            a=phase+(j+x)*2*pi/n;v=radial(a)
            t=th*.5 if y<0 else th*(.45 if j%2==0 else .32)
            loop=cage.loop([p+v*r+Y*w for r,w in [(ri,-th/2),(R+y,-t),(R+y,t),(ri,th/2)]])
            if not j and x==-.5:first=loop
            else:cage.join(last,loop)
            last=loop
    cage.join(last,first)
    o=finish(cage,name,m,.16);o['Teeth']=n
    ring(name+'   /   carrier',p,Y,start+1.3,start-(3 if style==2 else 4),th+.48,m,.25,48)
    if ri<=start+6:
        ring(name+'   /   web',p,Y,ri+1,start-.5,th,m,.14)
        return
    g=Cage();rivets=Cage()
    for j in range(arms):
        a=phase+2*pi*j/arms
        u=radial(a);v=tan(a)
        if style==1:
            poly=[(12,-8),(23,-6),(ri-8,-3),(ri+1,-7),(ri+2,9),(ri-5,6),(29,4),(15,9)]
        elif style==2:poly=[(5,-2),(ri+1,-1.55),(ri+1,2),(5,2)]
        else:
            b=.11*ri
            poly=[(start-2,-4),(ri*.68,-1.8),(ri+1,b-5),(ri+1,b+5),(ri*.67,5),(start-2,4)]
            if ri>44:
                prism(g,p,u,v,[(ri*.52,1),(ri*.75,4),(ri*.9,-ri*.32),(ri*.925,-ri*.41),(ri*.84,-ri*.42)],th*.93)
                c=p+u*(ri+2)+v*b;rod(rivets,c-Y*(th*.5+.22),c+Y*(th*.5+.22),1.7,12)
        prism(g,p,u,v,poly,th+.15)
    finish(g,name+'   /   spider',m,.41)
    if rivets.v:finish(rivets,name+'   /   rivets',graphite,.08)
cyl('Freehub  /  splines',axle-Y*52,Y,14,47,black,.4)
for i,n in enumerate(stack):
    cog('Cassette   /   %02d T'%n,axle+Y*plane(i),n,1.85,steel if i==0 else graphite,7 if i<6 else 5,phases[1] if i==4 else i*.46)
ring('Cassette  /  lockring',axle-Y*72.3,Y,17.1,9,4,black)
for i,p in enumerate([guide,jockey]):
    cog('Pulley  /  %02d'%(i+1),p,11+i,2.5,black,6,phases[i+2],2)
    cyl('Pulley  /  bearing',p,Y,7.5,15.6,graphite,.55)
    allen('Pulley',p-Y*9.5,-Y,5.7,silver)
def pt(x,y,d=0):return basept(x+12,y-19,d)
for sign in (-1,1):
    y=cy+sign*5.9
    panel('Derailleur  /  long cage',[(309,1315),(322,1301),(376,1231),(403,1241),(378,1269),(360,1272),(326,1320),(324,1328,315,1330),(307,1328,309,1315)],y,3.3,black,1.15)
    panel('Derailleur  /  cage guard',[(319,1317),(350,1329),(348,1343),(318,1330),(307,1327),(280,1311),(281,1303),(331,1295),(326,1302),(292,1308),(302,1315)],y,2.8,ink,.8)
    ring('Derailleur  /  cage boss',jockey+Y*sign*6,Y,10,5,4,graphite)
cyl('Derailleur  /  clutch',guide-Y*16,Y,21,20,black,1.9)
cyl('Derailleur  /  clutch dial',guide-Y*27,Y,16,6,ink,.8)
allen('Clutch',guide-Y*31,-Y,8,graphite)
mount=pt(329,1180,-91)
cyl('Derailleur  /  B pivot',mount,Y,13.6,25,black,1.3)
allen('B pivot',mount-Y*14,-Y,8.2,graphite)
panel('Derailleur  /  knuckle',[(310,1173),(326,1166),(341,1178),(359,1192),(350,1214),(306,1208),(300,1191)],-85,21,black,3)
panel('Derailleur  /  P knuckle',[(345,1207),(371,1206),(402,1231),(389,1257),(375,1252),(356,1233)],-64,22,forkblack,3)
for i in (0,1):
    a=pt(312+i*28,1197,-89);b=pt(352+i*25,1226,-73)
    box('Derailleur  /  parallelogram',(a+b)*.5,b-a,Z,((b-a).length+10,13,17),black,3.8)
    for p in [a,b]:
        cyl('Derailleur  /  boss',p,Y,7.4,20,black)
        allen('Derailleur',p-Y*11,-Y,4.5,graphite)
box('Derailleur  /  cover',pt(349,1216,-93),dr(1,.52),Y,(52,9,21),graphite,4.2)
letters('Derailleur  /  mark','GX',lambda x,z:pt(349,1216,-97.65)+dr(1,.52)*x+dr(.52,-1)*z,32,7,white,'Arial Bold Italic',.18)
C=hoses
box('Derailleur  /  AXS battery',pt(306,1183,-86),dr(.88,.47),Y,(27,24,42),graphite,5)
pt=basept
C=cranks
cyl('Crank  /  axle',bb,Y,15.4,166,black,.6)
for sign in (-1,1):
    cyl('Crank  /  spacer',bb+Y*47*sign,Y,20.1,6,graphite)
    ring('Crank  /  bearing cover',bb+Y*50*sign,Y,22,13,2.5,ink,.35)
cog('Chainring  /  narrow-wide',bb-Y*68,32,3.65,steel,5,phases[0],1)
for i in range(5):
    a=phases[0]+2*pi*i/5
    allen('Chainring bolt',bb+radial(a)*24-Y*71,-Y,4.8,graphite)
for angle in [pi*.48,pi*1.57]:
    circular('Chainring  /  print','EAGLE',bb,-1,52.9,angle,42,3.7,white,70.15,'Arial Bold Italic')
for sign in (-1,1):
    u=Y*sign;v=dr(1,.037)*(-sign);normal=dr(.037,-1)
    shift=10 if sign==-1 else 6
    loops=[]
    for t,w,d,r in [(-20,6,71,7),(-17,15,71,10),(-7,21,71,11),(5,21,71,11),(31,19,75,10.6),(88,16.7,80,9.8),(147,15.2,84,10.1),(171,15.8,85,10.5),(182,12,85,10.5),(187,4,85,8)]:
        p=bb+v*t+u*(d+shift)
        loops.append(profile(p+normal*w,p-normal*w,r,sq))
    arm=loft('Crank arm  /  170 mm',loops,black)
    end=bb+v*170+u*(85+shift)
    cut(arm,end,Y,8,48)
    ring('Crank  /  pedal thread',end,u,10,7.2,21.1,graphite,.36)
    cyl('Crank  /  fixing bolt',bb+u*(82+shift),u,15.4,4,graphite,.46)
    tor('Crank  /  retaining ring',bb+u*(84+shift),u,13.9,.45,silver,48)
    allen('Crank  /  extractor',bb+u*(85+shift),u,11.4,ink)
    def crankText(x,z):
        t=101+x
        return bb+v*t+u*(90.75+shift+.056*(t-88))+normal*(z-3.0)
    letters('Crank  /  model','GX',crankText,36,11,white,'Arial Bold Italic',.37)
    letters('Crank  /  icon','GX',lambda x,z:bb+v*(28+x)+normal*z+u*(85.9+shift),10,9,white,'Arial Black',.13)
# Two rows of real inner/outer plates, with individual rollers and pin heads.
C=chain
plates=[Cage(),Cage()];pins=Cage();rollers=Cage()
for i,p in enumerate(path):
    q=path[(i+1)%len(path)];v=(q-p).normalized();w=Y.cross(v).normalized();u=v.cross(w).normalized()
    L=(q-p).length
    outline=[(-3.92,0),(-3.25,-2.28),(-1.94,-3.63),(0,-3.98),(L*.42,-2.74),(L*.58,-2.74),(L,-3.98),(L+1.94,-3.63),(L+3.25,-2.28),(L+3.92,0)]
    outline+= [(x,-y) for x,y in outline[-2:0:-1]]
    for sign in [-1,1]:
        prism(plates[i%2],p+u*sign*(2.05 if i%2==0 else 2.94),v,w,outline,.78)
    rod(rollers,p-u*1.78,p+u*1.78,3.79,14)
    rod(pins,p-u*3.68,p+u*3.68,1.7,12)
finish(plates[0],'Chain  /  inner plates',steel,.19)
finish(plates[1],'Chain  /  outer plates',alloy,.2)
finish(pins,'Chain  /  rivets',graphite,.15)
finish(rollers,'Chain  /  rollers',steel,.13,True)
# The supplied photograph shows bare crank ends. The optional flat pedals
# are in their own collection, initially excluded in the photograph view.
pedals=group('20   /   可选平踏   ·   Flat pedals');pedals.color_tag='COLOR_05'
C=pedals
for sign in (-1,1):
    u=Y*sign;v=dr(1,.037)*(-sign)
    p=bb+v*170+u*(105.5 if sign<0 else 101.5)
    lathe('Pedal  /  spindle',p,u,[(-21,6.8),(0,6.8),(0,10.4),(6,10.4),(9,8.2),(19,8.2),(21,10.5),(41,10.5),(80,8.6),(115,8.6)],black,40,.42)
    tor('Pedal  /  bushing',p+u*7,u,8.9,.86,silver)
    cage=Cage()
    outline=[(-43,13),(43,13),(54,26),(54,96),(38,117),(-38,117),(-54,96),(-54,26)]
    inside=[(-36,24),(36,24),(43,32),(43,91),(31,106),(-31,106),(-43,91),(-43,32)]
    for j,((x,y),(xx,yy)) in enumerate(zip(outline,inside)):
        ids=cage.loop([p+X*a+u*b+Z*c for a,b,c in [(x,y,-7),(x,y,7),(xx,yy,6),(xx,yy,-6)]])
        if j:cage.join(last,ids)
        else:first=ids
        last=ids
    cage.join(last,first)
    finish(cage,'Pedal  /  platform',forkblack,1.85)
    for j in (-1,1):
        for t in (1,-1):
            a=p+u*67+X*2*j;b=p+u*(67+25*t)+X*47*j
            box('Pedal  /  rib',(a+b)/2,b-a,Z,((b-a).length,11,8),black,1.65)
        for x,y in [(48*j,28),(48*j,55),(48*j,91),(33*j,111),(26*j,18)]:
            cyl('Pedal  /  grip pin',p+X*x+u*y,Z,2.05,21,graphite,.23,8)
    allen('Pedal  /  end',p+u*118,u,6.5,graphite)
exec((root/"cycle_studio.py").read_text())
