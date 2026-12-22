"""Drive-side chalk finish on charcoal. Use with the static bike in background mode."""
from pathlib import Path
import bpy
s=bpy.context.scene
s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('01 '))
s.camera.data.ortho_scale=2160
s.camera.location.z+=10
for n in s.world.node_tree.nodes:
    if n.type=='VALTORGB':
        n.color_ramp.elements[0].color=(.048,.045,.041,1)
        n.color_ramp.elements[1].color=(.005,.006,.009,1)
    if n.type=='BACKGROUND' and not n.inputs[0].is_linked:n.inputs[1].default_value=.14
for o in s.objects:
    if o.type=='LIGHT':
        o.data.energy*=1.65 if o.name.startswith('Rim') else .87
    if o.name.startswith('Floor  /  contact'):
        o.active_material.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(.0006,.0008,.001,1)
s.render.resolution_x=2160
s.render.resolution_y=1440
s.render.resolution_percentage=100
s.cycles.samples=12
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=96
s.render.use_stamp=False
s.render.filepath=str(Path(__file__).resolve().parent/'gallery'/'Chalk.jpg')
bpy.ops.render.render(write_still=True)
