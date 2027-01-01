"""Blender background regression for the EMB-203 paired clips and console.
Run with -- <flight_poses.cjs folder>. Uses saved meshes, never modifies them.
"""
from pathlib import Path
import json
import math
import struct
import sys
import bpy
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

M=Path(__file__).resolve().parents[1]/'models'
drive=json.loads((Path(sys.argv[sys.argv.index('--')+1])/'emb203.json').read_bytes())['drive']
frames=range(1,182)
cabin=json.loads((M/'interiors/emb203.json').read_bytes())
plane=json.loads((M/'emb203.json').read_bytes())
axes={j['id']:j for j in cabin['rig']+plane['surfaces']}
assert cabin['thrust']['reverse']=='none' and cabin['thrust']['mode']=='manual'
assert len(drive['power'])==181 and max(drive['rpm'])==1
assert drive['rpm'][32]<drive['power'][32] and drive['rpm'][100]>drive['power'][100]
assert not any(drive['rpm'][135:])
assert all(e['iw']==2 for e in cabin['meshes'])


def read_tracks(stem):
    raw=(M/'glb'/(stem+'.glb')).read_bytes()
    magic,version,total,size=struct.unpack_from('<4sIII',raw)
    assert magic==b'glTF' and version==2 and total==len(raw)
    doc=json.loads(raw[20:20+size])
    def arr(index):
        a=doc['accessors'][index]
        v=doc['bufferViews'][a['bufferView']]
        assert a['componentType']==5126
        fmt='<'+{'SCALAR':'f','VEC4':'4f'}[a['type']]
        pos=28+size+v.get('byteOffset',0)+a.get('byteOffset',0)
        return [struct.unpack_from(fmt,raw,pos+i*v.get('byteStride',struct.calcsize(fmt))) for i in range(a['count'])]
    anim=doc['animations'][0]
    for ch in anim['channels']:
        if ch['target']['path']=='rotation':
            sample=anim['samplers'][ch['sampler']]
            yield doc['nodes'][ch['target']['node']]['name'],arr(sample['input']),arr(sample['output'])


def check_clip(stem,values):
    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/(stem+'.blend')),load_ui=False)
    scene=bpy.context.scene
    assert (scene.frame_start,scene.frame_end,scene.render.fps)==(1,181,30)
    glb={n:(t,r) for n,t,r in read_tracks(stem)}
    for name in values:
        times,rotations=glb[name]
        assert len(times)==len(rotations)==181
        assert all(abs(f/30-t[0])<1e-6 for f,t in zip(frames,times))
    for f in frames:
        scene.frame_set(f)
        for name,angles in values.items():
            x,y,z=axes[name]['ax']
            axis=Vector((x,-z,y)).normalized()
            expected=Quaternion(axis,angles[f-1])
            obj=scene.objects[name]
            real=obj.matrix_basis.to_quaternion()
            rx,ry,rz,w=glb[name][1][f-1]
            portable=Quaternion((w,rx,-rz,ry))
            for q in [real,portable]:
                assert min((q-expected).magnitude,(q+expected).magnitude)<.00002,(name,f,list(q),list(expected))
    print('CLIP',stem,len(values),len(frames),flush=True)
    scene.frame_set(1)


def stroke(name):
    j=axes[name]
    return [u*j['angle'] for u in drive[j['channel']]]


# External signed angular velocity is integrated after the cockpit governor step.
phase=0
angles=[]
for rpm in drive['rpm']:
    phase+=math.tau*axes['propeller']['rpm']/1800*rpm
    angles.append(phase)
outer={j['id']:stroke(j['id']) for j in plane['surfaces'] if j['channel'] in ('pitch','crew_door')}
outer['propeller']=angles
outer['oil_access']=[u*axes['oil_access']['angle'] for u in drive['crew_door']]
check_clip('emb203',outer)
handles=['Throttle','Propeller lever','Mixture lever']
check_clip('emb203_interior',{k:stroke(k) for k in handles+['Cockpit latch']})


def geometry(objects):
    xyz,faces,names=[],[],[]
    for ob in objects:
        start=len(xyz)
        xyz.extend(ob.matrix_world@v.co for v in ob.data.vertices)
        for poly in ob.data.polygons:
            faces.append(tuple(i+start for i in poly.vertices))
            names.append(ob.name)
    return xyz,faces,names


def tree(geo,transform=None):
    v,f,n=geo
    return BVHTree.FromPolygons([transform@p for p in v] if transform else v,f),n


def sweep(name,geo,start=0,end=1,count=101):
    axis=axes[name]
    x,y,z=axis['pv']
    p=Matrix.Translation((x,-z,y))
    for t in range(count):
        a=axis['angle']*(start+(end-start)*t/(count-1))
        yield tree(geo,p@Matrix.Rotation(a,4,'X')@p.inverted())


meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
def moving(name):
    return geometry(o for o in meshes if o.parent and o.parent.name==name)


fixed=tree(geometry(o for o in meshes if not o.parent))
trim=list(sweep('Elevator trim wheel',moving('Elevator trim wheel'),-1,1,21))
errors={}
def test(a,b,i):
    for h,k in a[0].overlap(b[0]):
        left,right=a[1][h],b[1][k]
        errors.setdefault((left,right),i)


paths=[]
for handle in handles:
    points=list(sweep(handle,moving(handle)))
    for i,p in enumerate(points):
        test(p,fixed,i)
        for q in trim:
            test(p,q,i)
        for previous in paths:
            for q in previous:
                test(p,q,i)
    paths.append(points)
assert not errors,errors
print('OK 303 fixed, 6363 trim, 30603 lever pairs',flush=True)
