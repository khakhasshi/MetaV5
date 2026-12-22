"""Optional viewport movie. Run in background on the saved MetaV5_Rig.blend."""
import bpy,sys
from mathutils import Vector as V
from pathlib import Path
from math import pi
s=bpy.context.scene;root=Path(bpy.data.filepath).parent
folder=root/'.work'/'motion';folder.mkdir(exist_ok=True,parents=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s.render.engine='BLENDER_WORKBENCH';s.render.use_simplify=True;s.render.simplify_subdivision_render=2
s.display.shading.light='STUDIO';s.display.shading.studio_light='paint.sl';s.display.shading.color_type='MATERIAL'
s.display.shading.show_specular_highlight=True;s.display.shading.show_cavity=False;s.display.shading.show_object_outline=False
s.world.color=(.94,.97,1);s.view_settings.exposure=.75
s.display.render_aa='8';s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=14
s.render.filepath=str(folder/'f')
for o in s.objects:
    if o.name.startswith('Floor  /  contact'):o.hide_render=True
def cam(n,vec,span,c):
    o=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('%02d'%n))
    o.location=V(c)+V(vec).normalized()*5300;o.rotation_euler=(-V(vec)).to_track_quat('-Z','Y').to_euler();o.data.ortho_scale=span
    return o
wide=cam(2,(.54,-1,.245),2220,(194,0,205))
top=cam(5,(.97,-1,.56),1080,(490,0,565))
drive=cam(4,(-.17,-1,.12),971,(-197,-36,-6))
side=cam(1,(.065,-1,.075),2160,(198,0,215))
for t,c in [(1,wide),(65,top),(101,drive),(171,side)]:
    m=s.timeline_markers.new('Cut',frame=t);m.camera=c
s.camera=wide
if args:s.frame_start=int(args[0]);s.frame_end=int(args[1]);s.frame_step=int(args[2]) if len(args)>2 else 1
s.frame_set(s.frame_start);bpy.ops.render.render(animation=True)
