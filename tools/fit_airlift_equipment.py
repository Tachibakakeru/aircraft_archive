"""Blender -b -P tools/fit_airlift_equipment.py -- an225 c5m ...
Set SKY_EQUIPMENT_BASE to the directory with the original models/ pair.
"""
import sys, json, os, math
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airlift_equipment import Equipment,ROOT,LENGTH,GALAXY,unpack
from export_blender_glb import export
from freight_decks import Freight,FREIGHT
from passenger_cabins import Cabin,LAYOUT
from cabin_decks import file_stem

def xyz(a):
    x,y,z=a
    return Vector((x,-z,y))

def build(k):
    base=Path(os.environ.get('SKY_EQUIPMENT_BASE',ROOT)).resolve()/'models'
    out=ROOT/'models'
    model=json.loads((base/f'{k}.json').read_bytes())
    stem=file_stem(k)
    builder=Cabin if k in LAYOUT else Freight if k in FREIGHT else Equipment
    # Retrofit the two winches without rebuilding the deck, pitch/trim or panel
    # of an already fitted An-32. The clean-base path uses the same INSTALL.
    retrofit=k=='an32' and model['meta'].get('equipmentViews')
    if retrofit:
        from airlift_equipment import INSTALL
        old=[s for s in model['surfaces'] if s['id'].startswith(('lift_0','lift_1'))]
        assert len(old) in (4,8)
        fit=Equipment(k,model)
        model['surfaces']=[s for s in model['surfaces'] if s not in old]
        fit.remove.extend(n for s in old for n in [s['id']]+[e['name'] for e in s['e']])
        fit.piece=550
        _,h,_,_,stations,drop,*_=INSTALL[k]
        for i,(x,dx) in enumerate(stations):
            bridge=fit.hinge(str(i)+'bridge','crane',(x,h,0),(dx,0,0))
            fit.machine(str(i)+'_0',x,h-.028,0,.587,drop,bridge)
        model['meta']['equipmentViews'][0]['follow']=fit.coord((stations[0][1],-drop*.61,0))
    else:
        fit=builder(k,model).fit()
    if k.startswith(('b70','b72','b741','b742','b743','b74s','dc1010','dc1040','dc9','md8','md90')) and model['meta'].get('batch')==429:
        from boeing_classic import clear_collapsed_triangles
        clear_collapsed_triangles(model)
    bpy.ops.wm.open_mainfile(filepath=str(base/'blender'/f'{stem}.blend'))
    scene=bpy.context.scene
    scene.frame_set(1)
    objects=bpy.data.objects
    carrier={'an225':'kneel-fuselage','an124':'Loading attitude','an178':'Loading attitude'}
    anchor='Kneeling airframe' if k in GALAXY else carrier.get(k)
    body=objects[anchor] if anchor else None
    bpy.data.batch_remove(ids=[objects[n] for n in fit.remove])
    groups={}
    materials={}
    # Later yaw/trim clips can follow the lift animation.
    start=int(objects['lift_desk_4'].animation_data.action.frame_range[0]) if retrofit else scene.frame_end
    if fit.nodes and k not in LAYOUT and not retrofit:scene.frame_end=start+120

    def create(name,data,parent):
        obj=objects.new(name,data)
        scene.collection.objects.link(obj)
        if parent:
            obj.parent=parent
            obj.matrix_parent_inverse=parent.matrix_world.inverted()
        return obj

    for s in fit.nodes:
        key=s['id']
        obj=create(key,None,groups.get(s.get('parent'),body))
        obj.empty_display_size=.1
        obj.location=xyz(s['pv'])/fit.scale
        bpy.context.view_layer.update()
        groups[key]=obj
    for e,s in fit.items+[(e,None) for e in fit.replace]:
        v,f=unpack(e)
        mesh=bpy.data.meshes.new(e['name'])
        v=v[:,[0,2,1]]/fit.scale
        v[:,1]*=-1
        mesh.from_pydata(v.tolist(),[],f.tolist())
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
        mesh.set_sharp_from_angle(angle=math.radians(48))
        obj=create(e['name'],mesh,groups[s['id']] if s else body)
        obj['partId']=next((part for part,entries in model['parts'].items()
                            if any(item is e for item in entries)), 'fuselage') if not s else 'fuselage'
        col=tuple(e['c'])
        if col not in materials:
            mat=bpy.data.materials.new('Airlift '+e['name'].split()[-1])
            mat.diffuse_color=col
            mat.use_nodes=True
            mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=col
            materials[col]=mat
        mesh.materials.append(materials[col])
    for s in fit.nodes:
        obj=groups[s['id']]
        obj['channel']=s['channel']
        obj.rotation_mode='AXIS_ANGLE'
        if s['channel'] in ('tray','overhead_bin'):
            # Open on the apron segment. Keep the airframe's original range.
            for frame,value in [(1,0),(start-58,0),(start-39,1),(start-18,1),(start,0)]:
                obj.rotation_axis_angle=(value*s['angle'],*xyz(s['ax']))
                obj.keyframe_insert(data_path='rotation_axis_angle',frame=frame)
            continue
        if 'gauge' in s:
            # Mirror the source hinge's actual motion during the loading clip.
            for u,value in s['motion']:
                obj.rotation_axis_angle=(value*s['angle'],*xyz(s['ax']))
                for key in (91+60*u,181-30*u):
                    obj.keyframe_insert(data_path='rotation_axis_angle',frame=key)
            continue
        if s.get('panel'):
            obj['panel']=json.dumps(s['panel'])
        for frame in range(0,121,2):
            t=min(frame,120-frame)
            first,last={'crane':(12,38),'load_panel':(0,12),'hoist':(38,58)}[s['channel']]
            a=max(0,min(1,(t-first)/(last-first)))
            if s.get('motion'):a=float(np.interp(a,*zip(*s['motion'])))
            if s.get('travel'):
                obj.location=(xyz(s['pv'])+a*xyz(s['travel']))/fit.scale
                channel='location'
            elif s.get('payout'):
                obj.scale.z=1+a*s['payout']
                channel='scale'
            else:
                obj.rotation_axis_angle=(s['angle']*a,*xyz(s['ax']))
                channel='rotation_axis_angle'
            obj.keyframe_insert(data_path=channel,frame=start+frame)
    scene.frame_set(1)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'blender'/f'{stem}.blend'),compress=True)
    export()
    (out/f'{k}.json').write_text(json.dumps(model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('BUILT',k,len(fit.items),flush=True)

if __name__=='__main__':
    for key in sys.argv[sys.argv.index('--')+1:]:
        build(key)
