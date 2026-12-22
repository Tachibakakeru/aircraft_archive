'''Fit spoiler hardware to converted rigs after ground-access modifications.
Blender -b -P tools/fit_spoiler_bays.py -- a321 a359 atr72 atr72f an225
The paired original blend and JSON are required. Already fitted files are skipped.
'''
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from add_ground_access import Retrofit, decode, encode, partition
from export_blender_glb import export


def section(tris,z):
    '''Find the front and rear limits on the actual swept panel, in metres.'''
    a=tris.reshape(-1,5)
    b=np.roll(tris,1,axis=1).reshape(-1,5)
    mask=(a[:,2]<z)!=(b[:,2]<z)
    a,b=a[mask,:3],b[mask,:3]
    line=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
    return line[line[:,0].argmax()],line[line[:,0].argmin()]


def panels(tris,split):
    lo,hi=tris[:,:,2].min(),tris[:,:,2].max()
    if not split:
        yield lo,hi
        return
    # The two An-225 hinges per side each carry several physically separate plates.
    intervals=sorted((z.min(),z.max()) for z in tris[:,:,2] if np.ptp(z)>1.)
    start,end=intervals[0]
    for a,b in intervals[1:]:
        if a>end+.02:
            yield start,end
            start=a
        end=max(end,b)
    yield start,end


def recess(skin,front,rear,depth):
    '''Clip only the An-225 top skin. Preserve the UVs and the entire lower skin.'''
    z0,z1=front[:,2]
    slope=(front[1,0]-front[0,0])/(z1-z0)
    skin[:,:,0]-=slope*(skin[:,:,2]-z0)
    low=max(rear[:,0]-slope*(rear[:,2]-z0))+.06
    high=front[0,0]-.05
    cut,keep=partition(skin,[(2,1,z0),(2,-1,z1),(0,1,low),(0,-1,high)])
    assert len(cut) and high>low
    # Connect the lowered floor only around the perimeter, never around
    # internal triangle edges. Original texture is retained on the side walls.
    walls=[]
    for dim,limit in ((2,z0),(2,z1),(0,low),(0,high)):
        for a,b in zip(cut.reshape(-1,5),np.roll(cut,1,axis=1).reshape(-1,5)):
            if max(abs(a[dim]-limit),abs(b[dim]-limit))<1e-6:
                off=np.array((0,depth,0,0,0))
                walls.extend(((a,b,b-off),(a,b-off,a-off)))
    cut[:,:,1]-=depth
    out=np.concatenate((keep,cut,np.array(walls)))
    out[:,:,0]+=slope*(out[:,:,2]-z0)
    return out


def tube(a,b,r):
    axis=b-a
    axis/=np.linalg.norm(axis)
    u=np.cross(axis,[0,1,0])
    u/=np.linalg.norm(u)
    v=np.cross(axis,u)
    rings=[p+r*(u*np.cos(t)+v*np.sin(t)) for p in (a,b) for t in np.arange(10)*np.pi/5]
    faces=[]
    for i in range(10):
        j=(i+1)%10
        faces.extend(((i,j,j+10),(i,j+10,i+10)))
    for i in range(1,9):
        faces.extend(((0,i+1,i),(10,10+i,11+i)))
    return np.pad(np.asarray(rings)[faces],((0,0),(0,0),(0,2)))


def fit(model_id):
    r=Retrofit(model_id)
    if r.model['meta'].get('spoilerBays'):
        print('Already fitted',model_id)
        return
    bpy.ops.wm.open_mainfile(filepath=str(r.blend))
    r.scene=bpy.context.scene
    r.scene.frame_set(1)
    r.units=1.  # A321's final blend has a world-space scale parent.
    an=model_id=='an225'
    parent=r.scene.objects['kneel-wing'] if an else None
    holder=(next(s for s in r.model['surfaces'] if s['id']=='kneel-wing')['e']
            if an else r.model['parts']['wing'])
    skins={e['name']:decode(e,r.scale) for e in holder if e.get('name','').endswith('-Wing-T')}
    hardware=[[],[],[]]
    count=0
    for s in r.model['surfaces']:
        if not (s['channel']=='spoilers' or s['id'].startswith('spoiler-')):
            continue
        tris=decode(s['e'][0],r.scale)
        for z0,z1 in panels(tris,an):
            z0+=.04
            z1-=.04
            if an:
                key=('L' if z0<0 else 'R')+'-Wing-T'
                front,rear=np.array([section(tris,z) for z in (z0,z1)]).transpose(1,0,2)
                skins[key]=recess(skins[key],front,rear,.16)
            # Open lower gaps of the FR24 and ATR wings remain open.
            def pos(span,chord,drop):
                a,b=section(tris,z0+span*(z1-z0))
                return a+chord*(b-a)-np.array([0.,drop,0.])
            radius=.018 if model_id.startswith('atr') else .025
            for u in (.16,.84):
                hardware[0].append(tube(pos(u,.028,.055),pos(u,.72,.086),radius*.72))
                hardware[2].append(tube(pos(u-.046,.115,.055),pos(u+.046,.115,.055),radius))
            hardware[1].append(tube(pos(.5,.345,.078),pos(.5,.71,.08),radius*1.28))
            hardware[2].append(tube(pos(.5,.085,.053),pos(.5,.365,.078),radius*.68))
            hardware[0].append(tube(pos(.10,.105,.062),pos(.90,.105,.062),radius*.72))
            count+=1
    assert count == {'a321':10,'a359':14,'an225':30,'atr72':2,'atr72f':2}[model_id],count
    for name,tri in skins.items():
        ob=r.scene.objects[name]
        e=next(e for e in holder if e.get('name')==name)
        mesh=r.geometry(name,tri,ob.data.materials[0],bool(e.get('u')))
        mesh.transform(ob.matrix_world.inverted())
        ob.data=mesh
        e.update(encode(tri,e,r.scale))
    for geometry,name,rgb in zip(hardware,['Spoiler ribs','Hydraulic barrels','Hinge pins'],
                                  [(.19,.23,.27),(.34,.4,.3),(.61,.65,.68)]):
        mat=bpy.data.materials.new(name)
        mat.diffuse_color=(*rgb,1.)
        r.piece(name,np.concatenate(geometry),dict(c=[*rgb,1],t=0),mat,'wing',holder,parent)
    r.model['meta']['spoilerBays']=count
    # UV seams and clipped polygon fans can contain duplicate triangles.
    for ob in r.scene.objects:
        if ob.type=='MESH' and ob.data.validate():
            ob.data.update()
            assert ob.data.polygons,ob.name
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(r.blend),compress=True)
    export()
    r.path.write_text(json.dumps(r.model,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    print('Fitted',model_id,count,flush=True)


if __name__=='__main__':
    for model in sys.argv[sys.argv.index('--')+1:]:
        fit(model)
