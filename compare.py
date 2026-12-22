"""Check the two constraint modes against independently computed chain tangencies."""
import sys,bpy,csv,math
from pathlib import Path
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import mechanics as m
s=bpy.context.scene
s.frame_set(1)
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
control=obj('CTRL ');crank=obj('DRIVE   /   Crank');rear=obj('WHEEL   /   Rear')
stay=obj('LINK   /   Seat');body=obj('Frame   /   Pitch')
keys={k[:2]:k for k in control.keys()}
def angle(o):return (body.matrix_world.inverted()@o.matrix_world).to_euler('XYZ').y
if s.get('Idler'):m.idler()
for i in ('06','07','08'):control[keys[i]]=0.
def run(z,mode):
    control[keys['04']]=float(z);control[keys['09']]=mode
    control.update_tag();bpy.context.view_layer.update()
    return -math.degrees(angle(crank)),angle(rear)-(angle(stay) if mode==2 else 0)
def demand(d):return (11.25*d['s1']+math.degrees(d['a0']-28/32*d['a1']))
initial=demand(m.solve(0))
rows=[]
for z in range(151):
    d=m.solve(z)
    row=[z]
    for mode in [1,2]:
        k,w=run(z,mode)
        assert abs(w)<1e-5,(w,z)
        target=demand(d)-initial-(math.degrees(d['hi'])*28/32 if mode==2 else 0)
        assert abs(k-target)<.001,(k,target,z)
        row.append(round(k,6))
    rows.append(row)
print('Locked wheel, locked brake in degrees',rows[51],rows[-1])
if s.get('Idler'):
    with open(root/'Idler.csv','w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([['travel_mm','fixed_deg','brake_deg']]+rows)
else:
    with open(root/'Kickback.csv',encoding='utf-8-sig') as f:
        for r,k in zip(rows,list(csv.reader(f))[1:]):
            assert abs(r[1]-float(k[6]))<.001 and abs(r[2]-float(k[8]))<.001
print('PASS')
