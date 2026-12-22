"""Run inside a fresh Blender instance with automatic scripts disabled."""
import bpy
from pathlib import Path

scene = bpy.context.scene
assert len(scene.objects) > 10
assert not bpy.data.libraries
assert not [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and i.filepath]
assert not [f.name for f in bpy.data.fonts if not f.packed_file and f.filepath not in ('', '<builtin>')]
assert not [text.name for text in bpy.data.texts if text.use_module]
if any(o.name.startswith('CTRL ') for o in scene.objects):
    for frame in (1, scene.frame_end // 2, scene.frame_end):
        scene.frame_set(frame)
        bpy.context.view_layer.update()
        for o in scene.objects:
            if o.name.startswith('Fork  /  36 mm stanchion'):
                assert o.parent.name.startswith('STEER '), o.name
            if o.name.startswith(('Fork  /  magnesium', 'Fork  /  wiper')):
                assert o.parent.name.startswith('FORK '), o.name
print("Opened", Path(bpy.data.filepath).name, len(scene.objects), "objects")
