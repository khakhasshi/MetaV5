import bpy,sys
from pathlib import Path
s=bpy.context.scene
root=Path(bpy.data.filepath).parent;out=root/'.work'/'frames';out.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
s.render.film_transparent=True;s.render.image_settings.color_mode='RGBA';s.render.filepath=str(out/'f')
s.render.use_overwrite=True;s.render.use_placeholder=False
if 'preview' in args:
    s.render.resolution_percentage=48;s.display.render_aa='5'
    for t in map(int,args[1:]):
        s.frame_set(t);print(t,s.camera.name,flush=True)
        s.render.filepath=str(root/'.work'/('p%03d.png'%t));bpy.ops.render.render(write_still=True)
else:
    if args:s.frame_start=int(args[0]);s.frame_end=int(args[1])
    s.frame_set(s.frame_start);bpy.ops.render.render(animation=True)
