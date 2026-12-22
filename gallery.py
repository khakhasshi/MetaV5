from pathlib import Path
import bpy, sys
s=bpy.context.scene
root=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
s.render.resolution_percentage=53 if 'draft' in args else 74
s.cycles.samples=4 if 'draft' in args else 8
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=95
s.render.use_stamp=False
for i,name in enumerate(['Profile','Perspective','Reverse','Transmission','Cockpit']):
    if name.lower() not in args:continue
    s.camera=next(o for o in s.objects if o.type=='CAMERA' and o.name.startswith('%02d'%(i+1)))
    s.render.filepath=str(root/'gallery'/(('Idler' if s.get('Idler') else name)+'.jpg'));bpy.ops.render.render(write_still=True)
