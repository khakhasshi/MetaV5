"""Half-speed cutaway view in the reference frame of the steering assembly."""
from pathlib import Path
import bpy, json
from mathutils import Vector
s=bpy.context.scene
def obj(n):return next(o for o in s.objects if o.name.startswith(n))
s.timeline_markers.clear()
camera=bpy.data.cameras.new('Fork detail');camera.type='ORTHO';camera.ortho_scale=754;camera.clip_end=10000
cam=bpy.data.objects.new('Fork detail',camera);s.collection.objects.link(cam)
cam.parent=obj('STEER   /   Headset')
look=Vector((.52,-.86,.13)).normalized()
cam.location=Vector((146,0,-214))+look*4200
cam.rotation_euler=(-look).to_track_quat('-Z','Y').to_euler()
s.camera=cam
out=Path(__file__).parent/'.work'/'slow'
out.mkdir(exist_ok=True)
s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.render.filepath=str(out/'f')
s.render.frame_map_old=1;s.render.frame_map_new=2;s.frame_start=146;s.frame_end=277
import math
rows=[]
for i in range(146,278):
    s.frame_set(i)
    rows.append(dict(frame=i/2,cut=1,front=obj('FORK   /   Slider').location.length,steer=math.degrees(cam.parent.rotation_axis_angle[0])))
assert abs(rows[54]['front']-160)<.001
(out/'rows.json').write_text(json.dumps(rows))
s.frame_set(146)
bpy.ops.render.render(animation=True)
