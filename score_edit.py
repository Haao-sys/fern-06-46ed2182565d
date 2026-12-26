"""Pass a path to a trusted, edited scene after --, or use --selftest on the supplied master.
The test checks the modifier stack, original transforms, top dimensions and side array settings.
Run Blender in a fresh process. This script never saves a .blend.
"""
from pathlib import Path
import sys,math
import bpy
def score(s):
    obj=s.objects.get('Counter Flutes')
    if not obj or not obj.parent or obj.parent.name!='Counter - assembly':return ['Front flutes missing or detached']
    if [m.type for m in obj.modifiers]!=['BEVEL','WEIGHTED_NORMAL','ARRAY']:return ['Native modifier stack lost']
    m=obj.modifiers.get('Vertical rhythm')
    if not m or m.type!='ARRAY':return ['Named array missing']
    errors=[]
    def check(test,message):
        if not test:errors.append(message)
    def near(x,y,t=.00001):return abs(x-y)<t
    def same(u,v,t=.00001):return all(near(x,y,t)for x,y in zip(u,v))
    def identity_pose(item):return same(item.scale,(1,1,1)) and same(item.rotation_euler,(0,0,0))
    check(m.count==69 and m.fit_type=='FIXED_COUNT','Count is not fixed at 69')
    check(m.use_constant_offset and not m.use_relative_offset and not m.use_object_offset,'Use only constant offset')
    check(same(m.constant_offset_displace,(4.7232/68,0,0),.000001),'Pitch or axis is wrong')
    check(all(q.show_viewport and q.show_render for q in obj.modifiers) and not obj.hide_render,'Stack or object hidden')
    check(near(obj.modifiers[0].width,.012) and obj.modifiers[0].segments==5,'Bevel changed')
    check(identity_pose(obj) and identity_pose(obj.parent) and same(obj.location,(-2.363,-.402,.515)) and same(obj.parent.location,(-.46,1.11,0)),'Original transforms changed')
    top=s.objects.get('Bar Top')
    check(top is not None and top.parent==obj.parent and same(top.location,(0,0,.972)) and same(top.dimensions,(4.99,.957,.074),.0001),'Countertop changed')
    sides=[p for p in obj.parent.children if p.name.startswith('Return flutes')]
    check(len(sides)==2 and all(any(mm.type=='ARRAY' and mm.count==14 and same(mm.constant_offset_displace,(0,.057,0)) for mm in p.modifiers) for p in sides),'Return arrays changed')
    if not m.count==69 or len(obj.data.vertices)!=8 or any(m.type=='SUBSURF' for m in obj.modifiers):return errors+['Check input mesh and count before evaluation']
    bpy.context.view_layer.update()
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    g=ev.to_mesh()
    try:
        x=[(ev.matrix_world@v.co).x for v in g.vertices]
        check(bool(x) and near(min(x),-2.8425,.0001) and near(max(x),1.9197,.0001),'Outside X limits miss 0.1 mm tolerance')
    finally:ev.to_mesh_clear()
    return errors
def main():
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    demo=(args==['--selftest'])
    source=Path(__file__).resolve().parent/'Fern06.blend' if demo else (Path(args[0]) if len(args)==1 else None)
    if source and demo and not source.is_file():source=source.parent/'out'/source.name
    if not source or not source.is_file() or source.suffix.lower()!='.blend':raise ValueError('Provide one local, trusted edited .blend path, or --selftest')
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(source.resolve()),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    if not demo:
        issues=score(s)
        if issues:raise ValueError('FAIL: '+' | '.join(issues))
        print('PASS: editable 69-rib counter, pitch, bounds, top and side arrays')
        return
    obj=s.objects['Counter Flutes'];m=obj.modifiers['Vertical rhythm']
    def run(label,valid):
        issues=score(s)
        print(label,'=>','REJECT' if issues else 'PASS','| '+' | '.join(issues) if issues else '')
        assert (not issues)==valid
    run('Unedited master',False)
    m.count=69
    run('Count without pitch',False)
    m.constant_offset_displace.x=4.7232/68
    run('Reference edit',True)
    obj.location.x+=.001
    run('Moved first rib 1 mm',False)
    obj.location.x-=.001
    m.show_render=False
    run('Disabled for render',False)
    m.show_render=True
    run('Restored reference edit',True)
    print('PASS: 6 scoring cases. No disk writes.')
if __name__=='__main__':main()
