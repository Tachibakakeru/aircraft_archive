"""Apply a rotation witness mark to selected smooth, axisymmetric spinner cones.

Run after the baseline model, ground-access kit and spoiler bays. Existing textured
cones are deliberately excluded. Re-running replaces our paint only.
"""
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from export_blender_glb import export
import build_concorde_blender as conv

ROOT=Path(__file__).resolve().parents[1]/'models'
NAMES={'a319n':'a319neo','a320n':'a320neo','a321n':'a321neo'}
LEAP={'a319n','a320n','a321n','a321xlr','c919','b37m','b38m','b39m','b3xm'}
TYPES=LEAP|{'a35k','a359'}
PREFIX='Spinner spiral '


def paint(rotor,cone,mark,leap):
    # Read the actual revolved profile, not a flat decal on the front plane.
    local=rotor.matrix_world.inverted()@cone.matrix_world
    rings={}
    for v in cone.data.vertices:
        x,y,z=local@v.co
        rings[round(math.hypot(y,z),5)]=x
    profile=sorted(rings.items())
    radius=profile[-1][0]
    assert .20<radius<.50
    def depth(r):
        for (a,x),(b,y) in zip(profile,profile[1:]):
            if r<=b:
                return x+(y-x)*(r-a)/(b-a)
        raise ValueError(r)
    points=[]
    # LEAP uses a compact comma with a broad head. XWB has a finer, longer curl.
    for i in range(161):
        t=i/160
        a=1.4-(5.42 if leap else 8.94)*t
        r=profile[0][0]+(.79*radius-profile[0][0])*t
        width=radius*(.225*(1-t)+.025 if leap else .115-.055*t)
        for v in (r,r+width):
            points.append((depth(v)+.0025,(v+.002)*math.cos(a),(v+.002)*math.sin(a)))
    name=PREFIX+rotor.name
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(points,[],[(j,j+2,j+3,j+1) for j in range(0,320,2)])
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    ob.parent=rotor
    ob['joint']=rotor.name
    ob['partId']='engine'
    mesh.materials.append(mark)
    return ob


def fit(model):
    assert model in TYPES,model
    path=ROOT/(model+'.json')
    data=json.loads(path.read_bytes())
    source=ROOT/'blender'/((NAMES.get(model,model))+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(source))
    sc=bpy.context.scene
    sc.frame_set(1)
    for ob in list(sc.objects):
        if ob.name.startswith(PREFIX):
            bpy.data.objects.remove(ob,do_unlink=True)
    def mat(name,rgb):
        return bpy.data.materials.get(name) or conv.material(name,rgb,0.)
    dark=mat('Spinner charcoal',(.025,.032,.045))
    mark=mat('Spinner paint',(.98,.985,1.) if model in LEAP else (1.,.79,.38))
    rotors=[s for s in data['surfaces'] if 'rpm' in s]
    assert len(rotors)==2
    for rig in rotors:
        rotor=sc.objects[rig['id']]
        cone,=[o for o in rotor.children if 'spinner' in o.name.lower()]
        conv.SCALE=abs(rig['pv'][2]/rotor.matrix_world.translation.y)
        assert (Vector(conv.world(rotor.matrix_world.translation))-Vector(rig['pv'])).length<.0001
        rig['e']=[e for e in rig['e'] if not e.get('name','').startswith(PREFIX)]
        entry,=[e for e in rig['e'] if e['qs'][1]*65535<.3]
        cone.data.materials[0]=dark
        entry['c']=list(dark.diffuse_color)
        stripe=paint(rotor,cone,mark,model in LEAP)
        bpy.context.view_layer.update()
        raw=conv.encode(stripe)
        assert abs(raw['qo'][2]-rig['pv'][2])<.11
        rig['e'].append(dict(raw,name=stripe.name))
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(source))
    export()
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')


if __name__=='__main__':
    for model in sys.argv[sys.argv.index('--')+1:] or sorted(TYPES):
        fit(model)
