"""Offline validation of published coordinates, keyframes and side-gear pivots."""
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path('tools').resolve()))
import check_gear573 as rig
from refine_gear575 import IDS, W
from refine_gear573 import glb, accessor, geometry, M, load, locate

def check(k):
    rig.W=W
    rig.validate(k)
    stage='--stage' in sys.argv
    root=W/k if stage else M
    m=load(root/(k+'.json'))
    assert m['meta']['gear575']
    g,buf=glb((root if stage else M/'glb')/(k+'.glb'))
    ns=g['nodes']
    nodes={n['name']:n for n in ns}
    joints={s['id']:s for s in m['surfaces']}
    a,=g['animations']
    scene=bpy.context.scene
    for side in 'LR':
        key=('leg_' if k=='h175' else 'gear_')+side
        child='wheel_'+side
        leg=joints[key]
        ob=bpy.data.objects[key]
        p=np.array(leg['pv'])
        w=np.array(joints[child]['pv'])
        scale=np.dot(p,nodes[key]['translation'])/np.dot(p,p)
        assert scale>0 and bpy.data.objects[child].parent==ob
        assert nodes[child] in [ns[i] for i in nodes[key]['children']]
        assert np.allclose(nodes[child]['translation'],(w-p)*scale,atol=.00001)
        ch,=[c for c in a['channels'] if ns[c['target']['node']]['name']==key and c['target']['path']=='rotation']
        sm=a['samplers'][ch['sampler']]
        frames=accessor(g,buf,sm['input'],1).ravel().astype(float)*scene.render.fps/scene.render.fps_base
        qs=accessor(g,buf,sm['output'],4).astype(float)
        angle=2*np.arctan2(qs[:,:3]@leg['ax'],qs[:,3])
        assert abs(np.max(angle/leg['angle'])-1)<1.e-5 and np.min(angle/leg['angle'])>-.0001
        assert np.allclose(qs[:,:3],np.sin(angle[:,None]*.5)*leg['ax'],atol=.00001)
        for i in sorted(set([0,len(frames)-1,int(np.argmax(abs(angle))),int(np.argmin(abs(angle-leg['angle']*.5)))])):
            scene.frame_set(round(float(frames[i])))
            from mathutils import Quaternion, Vector
            c=np.array(Quaternion(leg['ax'],float(angle[i])) @ Vector(w-p))+p
            mat=bpy.data.objects[child].matrix_world
            actual=np.array(mat.translation)[[0,2,1]]*[1,1,-1]/scale
            assert np.allclose(actual,c,atol=.00005),(k,key,i,actual,c)
        print(k,key,'key samples',len(frames),'travel',round(np.degrees(leg['angle']),2))
    scene.frame_set(1)
    count=0
    for parent,entries in [(None,m['parts']['fuselage']+m['parts'].get('gear',[]))]+[(j['id'],j['e'])for j in joints.values()if j['channel']=='gear' and j['id'].endswith(('_L','_R'))]:
        for e in entries:
            name=e['name']
            if k=='h175':
                if name not in ['Bay liner.%03d'%i for i in (3,4,5,9,10,11)]+['Belly.003','Belly.009','Trunnion.001','Trunnion.002']+['%s.%03d'%(p,i) for p in ('Socket','Mount') for i in range(2,6)]:continue
            elif not name.startswith(('Main leg','Drag link','Side bearing','Pivot shaft','Wheel recess')):continue
            candidates=[ns[i] for i in nodes[parent]['children']] if parent else ns
            matches=[n for n in candidates if n['name'].endswith(name)]
            if not matches and parent:matches=[n for n in candidates if name in n['name']]
            n,=matches
            obj=bpy.data.objects[n['name']]
            v,f=geometry([e])
            orig=np.array([p.co[:] for p in obj.data.vertices])[:,[0,2,1]]*[1,1,-1]/scale
            locate(orig,v)
            for prim in g['meshes'][n['mesh']]['primitives']:
                q=accessor(g,buf,prim['attributes']['POSITION'],3)/scale
                locate(q,v)
            if parent:assert np.allclose(n['translation'],-np.array(joints[parent]['pv'])*scale,atol=.00001)
            count+=1
    assert count==(18 if k=='h175' else 11),count
    print('mesh parity',k,count,flush=True)

if __name__=='__main__':
    for key in IDS:check(key)
