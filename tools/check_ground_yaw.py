"""Background Blender: validate the v544 rudders before installing the four tabs."""
from pathlib import Path
import sys, json
import bpy
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from ground_yaw import PHOTO, PREFIX, M
from check_yaw_exports import read
from check_transport_motion import Rig, bound, tree, geometry
from sync_yaw import open_scene, vec

def validate(key,directory):
    model=json.loads((M/(key+'.json')).read_bytes())
    rig=Rig(model)
    rud=rig.s['rudder']
    scene=open_scene(directory/'blender'/(key+'.blend'))
    nodes,tracks,get=read(directory/'glb'/(key+'.glb'))
    times,rot=get('rudder','rotation')
    pivot=bpy.data.objects['rudder']
    fps=scene.render.fps/scene.render.fps_base
    axis=vec(rud['ax']).normalized()
    samples=[]
    for frame in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(frame)
        t=(frame-scene.frame_start)/fps
        v=np.array([np.interp(t,times,c) for c in rot.T])
        q=pivot.matrix_basis.to_quaternion()
        assert abs(np.dot(v,[q.x,q.z,-q.y,q.w]))>.99999,(key,frame)
        samples.append(2*np.arctan2(q.axis.dot(axis)*np.sin(q.angle/2),np.cos(q.angle/2)))
    bias=1 if key=='icona5' else 0
    assert np.isclose(samples[0],np.radians(bias),atol=1e-5)
    assert abs(max(samples)-rud['angle'])<.001
    assert abs(min(samples)+(np.radians(11) if bias else rud['angle']))<.001
    assert 'yaw_trim' not in rig.channels
    print(key,len(samples),'samples',np.round(np.degrees([min(samples),samples[0],max(samples)]),3),flush=True)
    if bias:return
    extra=[e for e in rud['e'] if e['name'].startswith(PREFIX)]
    expected=1+PHOTO[key][3]
    parent=next(n for n in nodes if n['name']=='rudder')
    assert sum(nodes[i]['name'].startswith(PREFIX) for i in parent['children'])==len(extra)==expected
    assert not any(n.startswith(PREFIX) for n,path in tracks)
    scale=pivot.matrix_world.translation.x/rud['pv'][0]
    for e in extra:
        o=bpy.data.objects[e['name']]
        assert o.parent==pivot
        v,f=geometry([e])
        assert min(np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1))>0
        assert np.allclose([o.matrix_local@p.co for p in o.data.vertices],
                           [vec(p-rud['pv'])*scale for p in v],atol=1e-5)
    blade=tree(*geometry(extra[:1]))
    assert blade.overlap(tree(*geometry(rud['e'][:1]))),key+' floating tab'
    for fastener in extra[1:]:
        assert blade.overlap(tree(*geometry([fastener]))),key+' detached fastener'
    # Probe just the fitted hardware against hull and neighbouring moving surfaces.
    from check_transport_motion import decode
    rig.data['rudder']=decode(extra)
    for t in np.linspace(-1,1,101):
        for pitch in (-1,0,1):
            state=dict(rudder=t,elevators=pitch,trim=pitch)
            tab=bound(*rig.at('rudder',state))
            rig.pair('rudder',tab,'hull',rig.hull,t,'yaw')
            for k in rig.data:
                if k!='rudder' and rig.s[k]['part'] in ('hstab','vstab'):
                    rig.pair('rudder',tab,k,bound(*rig.at(k,state)),t,'yaw')
    assert not rig.contacts,(key,rig.contacts)
    print(key,'303 clear positions',flush=True)

if __name__=='__main__':
    stage=Path(sys.argv[sys.argv.index('--')+1]).resolve() if '--' in sys.argv else M
    for k in PHOTO:validate(k,stage)
    validate('icona5',M)
