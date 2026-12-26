"""Read the supplied scene in an isolated Blender instance and test a reversible edit in memory.
Usage from a clean process:
  blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python check_scene.py
or, with the official bpy 4.5 LTS wheel:
  python check_scene.py
No write or save operators. The working .blend on disk remains untouched.
"""
import bpy,hashlib,math,collections
from pathlib import Path
root=Path(__file__).resolve().parent
path=root/'Fern06.blend'
if not path.is_file():path=root/'out'/'Fern06.blend'
before=hashlib.sha256(path.read_bytes()).hexdigest()
ret=bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
assert 'FINISHED' in ret
s=bpy.context.scene
def counts(values):return dict(sorted(collections.Counter(values).items()))
assert len(bpy.data.libraries)==0
assert not list(bpy.utils.blend_paths(absolute=False,packed=False,local=True))
assert not any(im.source in {'FILE','SEQUENCE','MOVIE','TILED'} and not im.packed_file for im in bpy.data.images)
assert all(not f.filepath or f.filepath.startswith('<builtin>') or f.packed_file for f in bpy.data.fonts)
assert s.camera and s.camera.type=='CAMERA'
assert s.unit_settings.system=='METRIC' and math.isclose(s.unit_settings.scale_length,1.)
print('Blender',bpy.app.version_string,'file',path.name)
print('SHA256',before)
print('Collections',len(s.collection.children),'Objects',len(s.objects),'Materials',len(bpy.data.materials))
print('By object type',counts(o.type for o in s.objects))
print('Live modifiers',counts(m.type for o in s.objects for m in o.modifiers))
print('Cameras',', '.join(sorted(o.name for o in s.objects if o.type=='CAMERA')))
print('External resource files / linked libraries: 0 / 0')
assert all((not o.modifiers or all(m.show_render for m in o.modifiers)) for o in s.objects if o.type=='MESH')
assert sum(o.type=='CAMERA' for o in s.objects)==6 and len(s.collection.children)==11
assert not bpy.data.actions and not bpy.data.armatures
assert all(not o.data.validate(verbose=False,clean_customdata=False) for o in s.objects if o.type=='MESH'), 'One or more source meshes required automatic correction'
for label in ('Bar Top','Door leaf','Recess - bottle green','Burr grinder','E 02 | Two group espresso','Wishbone Chair','Menu board','Cappuccino','Wordmark','Terrazzo / 750 module','Potted foliage','Pendant 1'):
    assert label in s.objects, label
    assert not s.objects[label].hide_render
assert s.objects['Wordmark'].data.body=='F E R N'
o=s.objects['Counter Flutes']
assert o.parent.name=='Counter - assembly'
assert [p.type for p in o.modifiers]==['BEVEL','WEIGHTED_NORMAL','ARRAY']
m=o.modifiers['Vertical rhythm']
assert m.count==83 and m.use_constant_offset and not m.use_relative_offset
def extent():
    bpy.context.view_layer.update()
    obj=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=obj.to_mesh()
    try:
        xs=[(obj.matrix_world@v.co).x for v in mesh.vertices]
        lo,hi=min(xs),max(xs)
        return (lo,hi,len(xs))
    finally:obj.to_mesh_clear()
init=extent()
pitch=m.constant_offset_displace.x
assert abs(pitch-.0576)<1e-6
span=pitch*(m.count-1)
print('Before: 83 ribs; constant X step',format(pitch,'.9f'),'m; evaluated X limits',tuple(round(v,6) for v in init[:2]),'m;',init[2],'vertices')
try:
    m.count=69
    failed=extent()
    print('Negative control: Count alone moves the right edge by',format((init[1]-failed[1])*1000,'.3f'),'mm')
    assert abs(init[1]-failed[1]-.8064)<.0001
    m.constant_offset_displace[0]=span/68
    after=extent()
    print('Edit: 69 ribs; constant X step',format(m.constant_offset_displace.x,'.9f'),'m; evaluated X limits',tuple(round(v,6) for v in after[:2]),'m;',after[2],'vertices')
    assert init[2]*69==after[2]*83
    assert abs(hierr:=max(abs(v-w) for v,w in zip(init[:2],after[:2])))<.0001
    assert abs(init[1]-init[0]-4.7622)<.0001
    print('Largest edge displacement',format(hierr*1000,'.6f'),'mm, threshold 0.1 mm')
finally:
    m.count=83
    m.constant_offset_displace[0]=pitch
    assert extent()==init
door=s.objects['Street entry / swing']
leaf=s.objects['Door glass']
assert leaf.parent==door and s.objects['Vertical pull'].parent==door
def place(item):
    bpy.context.view_layer.update()
    return item.matrix_world.translation.copy()
start=place(leaf);fixed=place(door);wall=place(s.objects['Street glass'])
initial=door.rotation_euler.z
try:
    door.rotation_euler.z=math.radians(70.)
    offset=place(leaf)-fixed
    assert (place(door)-fixed).length<.00001 and (place(s.objects['Street glass'])-wall).length<.00001
    assert abs(offset.x-.4735*math.cos(math.radians(70.)))<.0001
    assert abs(offset.y-.4735*math.sin(math.radians(70.)))<.0001
    print('Independent hierarchy test: 70 deg swing, glass XY from hinge [mm]',round(1000*offset.x,3),round(1000*offset.y,3),'static jamb and neighbouring glazing')
finally:
    door.rotation_euler.z=initial
    assert (start-place(leaf)).length<.00001
assert hashlib.sha256(path.read_bytes()).hexdigest()==before
print('PASS: self-contained, editable, reversible, disk hash unchanged.')
