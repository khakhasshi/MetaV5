"""Run: Blender -b --disable-autoexec MetaV5_Rig.blend --python-exit-code 1 -P measure.py
All control changes are in memory, in a background session. Never saves the .blend."""
import bpy, csv, math, json
from pathlib import Path
from math import atan2,pi,hypot,sqrt,sin,degrees,radians,asin
s=bpy.context.scene
out=Path(__file__).resolve().parent
def obj(prefix):return next(o for o in s.objects if o.name.startswith(prefix))
ctrl=obj('CTRL ');body=obj('Frame   /   Pitch')
crank=obj('DRIVE   /   Crank');cass=obj('DRIVE   /   Cassette')
wheel=obj('WHEEL   /   Rear');pedal=obj('PEDAL   /   R')
rotor=next(o for o in s.objects if o.name.startswith('Rotor  /  swept track A') and o.parent==wheel)
cal=next(o for o in s.objects if o.name.startswith('Caliper  /  pad') and o.parent.name.startswith('LINK   /   Seatstays'))
fit=obj('SOLVE   /   Linkage')
def setp(**changes):
    for name in ctrl.keys():
        if 'p'+name[:2] in changes:ctrl[name]=float(changes['p'+name[:2]])
    ctrl.update_tag();bpy.context.view_layer.update()
def relative(o):return body.matrix_world.inverted() @ o.matrix_world
def spin(o):
    a=relative(o)
    return atan2(-a[2][0],a[0][0])
def wrap(a):return atan2(sin(a),math.cos(a))
s.frame_set(1)
setp(p01=0,p02=0,p03=0,p04=0,p05=0,p06=0,p07=0,p08=0)
c0=spin(crank);w0=spin(wheel);f0=spin(cass);cal0=spin(cal);b0=spin(rotor)-cal0
p0=relative(pedal).translation;arm=hypot(p0.x,p0.z)
def geometry():
    p=(relative(wheel).translation-relative(crank).translation)
    length=hypot(p.x,p.z);delta=6.35/sin(pi/32)-6.35/sin(pi/28)
    return length,sqrt(length**2-delta**2+(68-45.82)**2),atan2(p.z,p.x)-math.acos(delta/length)
base,top0,ang0=geometry()
setp(p01=30)
ratio=wrap(spin(wheel)-w0)/radians(30)
assert abs(ratio-32/28)<1e-5
peak={}
def check(k,v):peak[k]=max(peak.get(k,0.),abs(v))
rows=[];axles=[]
for i in range(151):
    setp(p01=0,p04=i,p05=0)
    r,l,a=geometry()
    p=relative(wheel).translation
    axles.append([i,p.x,p.z,p.x+439,fit['travel']])
    demand=wrap(spin(cass)-f0)
    calangle=wrap(spin(cal)-cal0)
    # Upper chain length and common tangent change. Independent of cage position.
    predicted=(l-top0)*2*pi/(12.7*32)+(1-28/32)*wrap(a-ang0)
    check('unforced_crank_deg',degrees(wrap(spin(crank)-c0)))
    check('cassette_to_wheel_deg',degrees(wrap(spin(wheel)-w0-demand)))
    setp(p01=-degrees(demand/ratio))
    k=-wrap(spin(crank)-c0)
    check('fixed_wheel_deg',degrees(wrap(spin(wheel)-w0)))
    check('geometry_deg',degrees(k-predicted))
    check('pedal_tracking_mm',abs((relative(pedal).translation-p0).length-2*arm*sin(k/2)))
    setp(p01=-degrees((demand-calangle)/ratio))
    br=-wrap(spin(crank)-c0)
    check('locked_brake_deg',degrees(wrap(spin(rotor)-spin(cal)-b0)))
    # Impose overrun: the hub advances an extra 0.2 degrees/mm relative to its freehub.
    setp(p01=0,p05=i*.2)
    coast=-wrap(spin(crank)-c0)
    check('overrun_deg',degrees(wrap(spin(wheel)-w0-demand))-i*.2)
    rows.append([i,fit['travel'],r-base,l-top0,degrees(demand),degrees(calangle),degrees(k),arm*k,degrees(br),arm*br,abs(degrees(coast))])
for name,v in peak.items():assert v<.002,(name,v)
with open(out/'AxlePath.csv','w',encoding='utf-8-sig',newline='') as fo:
    w=csv.writer(fo,lineterminator='\n');w.writerow(['travel_mm','axle_x_mm','axle_z_mm','delta_x_mm','shock_mm'])
    for row in axles:w.writerow([round(v,6) for v in row])
assert abs(arm-170)<.01
print('measured ratio',ratio,'crank mm',arm,'peak errors',peak)
print('travel,shock,growth,span,cassette,caliper,fixed,k_arc,braked,b_arc,coast')
for i in [0,40,51,80,120,150]:print(*[round(x,5) for x in rows[i]])
print('51 to 150',rows[150][6]-rows[51][6],rows[150][7]-rows[51][7],rows[150][8]-rows[51][8])
print('rate range',[(min(b[j]-a[j] for a,b in zip(rows,rows[1:])),max(b[j]-a[j] for a,b in zip(rows,rows[1:]))) for j in [6,8]])
with open(out/'Kickback.csv','w',encoding='utf-8-sig',newline='') as fo:
    w=csv.writer(fo,lineterminator='\n')
    w.writerow(['后轮上移_mm','后胆压缩_mm','五通至后轴增量_mm','上链段伸长_mm','固定曲柄时飞轮前转_deg','卡钳随动_deg','后轮相对主架固定_曲柄回击_deg','后轮相对主架固定_脚踏轴弧长_mm','碟片相对卡钳固定_曲柄回击_deg','碟片相对卡钳固定_脚踏轴弧长_mm','假设塔基持续超越_链传动回击_deg'])
    for row in rows:w.writerow([round(v,6) for v in row])
