"""Test physical part transforms, including full compression beyond the demo."""
from mathutils import Vector
import bpy, numpy as np
s=bpy.context.scene
def one(name): return next(o for o in s.objects if o.name.startswith(name))
def group(name): return [o for o in s.objects if o.name.startswith(name)]
steer=one('STEER   /   Headset')
ctrl=one('CTRL ')
fork=one('FORK   /   Slider')
wheel=one('WHEEL   /   Front')
hose=one('Front  /  hydraulic hose')
fixed=[one('Fork  /  crown')]+group('Fork  /  36 mm')+group('Crown  /  stanchion')+group('Stanchion  /  finish')
sliding=group('Fork  /  wiper')+group('Fork  /  magnesium')+group('Fork  /  sculpted')+group('Fork  /  mudguard')+[one('15 mm axle'),one('Front  /  hose clip')]
assert len(group('Fork  /  36 mm'))==2 and len(group('Fork  /  wiper'))==10
axis=Vector((.4305111,0,-.9025853)).normalized()
s.frame_set(1)
local={o:sum((Vector(p) for p in o.bound_box),Vector())/8 for o in fixed+sliding}
local[wheel]=Vector()
def sample():
    inv=steer.matrix_world.inverted()
    return {o:inv @ (o.matrix_world @ p) for o,p in local.items()}
rest=sample()
errors={}
def measure(name,v): errors[name]=max(errors.get(name,0),v)
def test(stroke):
    pts=sample()
    for o,p in pts.items():
        if o in fixed:measure('crown & tubes', (p-rest[o]).length)
        else:measure('sliding group', (p-rest[o]+axis*stroke).length)
    blocks=hose.data.shape_keys.key_blocks
    measure('hose stroke',abs(sum(i*10*k.value for i,k in enumerate(blocks))-stroke))
for f in range(1,s.frame_end+1):
    s.frame_set(f)
    test(one('SOLVE   /   Transfer')['fork'])
s.frame_set(1)
for a in [-35,0,35]:
    for f in range(161):
        for key in ctrl.keys():
            if key[:2] in ('02','03','08'):ctrl[key]=float({'02':a,'03':f,'08':0}[key[:2]])
        ctrl.update_tag();bpy.context.view_layer.update()
        test(f)
print(s.frame_end,'frames + 483 test positions, peak errors (mm)', errors)
assert max(errors.values()) < 0.002
print('PASS')
