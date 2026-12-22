from pathlib import Path
import json, bpy, math
s=bpy.context.scene
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
body=obj('Frame   /   Pitch');rear=obj('WHEEL   /   Rear');rod=obj('SHOCK   /   Air can');shock=obj('SHOCK   /   Piston')
fork=obj('FORK   /   Slider');steer=obj('STEER   /   Headset')
trans=obj('SOLVE   /   Transfer')
rows=json.loads((Path(__file__).resolve().parent/'motion.json').read_text())
assert len(rows)==s.frame_end==390 and s.render.fps==30
err={}
for row in rows:
    s.frame_set(row['frame'])
    assert s.camera.name.startswith('FILM %02d'%(1+row['cut']))
    z=(body.matrix_world.inverted() @ rear.matrix_world.translation).z
    eye=(rod.matrix_world.translation-shock.matrix_world.translation).length
    if row['frame']==1:z0=z;eye0=eye
    for k,value in dict(rear=z-z0,shock=eye0-eye,front=fork.location.length,steer=math.degrees(steer.rotation_axis_angle[0]),crank=math.degrees(trans['turn'])).items():
        err[k]=max(err.get(k,0.),abs(value-row[k]))
drivers=[d for ob in [*s.objects,*bpy.data.node_groups,*bpy.data.shape_keys] if ob.animation_data for d in ob.animation_data.drivers]
print('Max errors:',err,'driver count',len(drivers))
assert all(d.driver.is_valid for d in drivers) and max(err.values())<.002
print('PASS all frames')
