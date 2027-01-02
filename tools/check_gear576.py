"""Validate wheelbase, track, animation and bind geometry in all three v576 files."""
from pathlib import Path
import sys
import bpy
import numpy as np
sys.path.insert(0,str(Path('tools').resolve()))
import check_gear573 as rig
from refine_gear576 import IDS, W
from refine_gear573 import glb, accessor, geometry, M, load, locate

def check(k):
    rig.W=W
    rig.validate(k)
    stage='--stage' in sys.argv
    root=W/k if stage else M
    m=load(root/(k+'.json'))
    assert m['meta']['gear576']
    g,buf=glb((root if stage else M/'glb')/(k+'.glb'))
    ns=g['nodes']
    nodes={n['name']:n for n in ns}
    joints={s['id']:s for s in m['surfaces']}
    a,=g['animations']
    scene=bpy.context.scene
    if k=='denali':
        assert abs((joints['wheel_N']['pv'][0]-joints['wheel_L']['pv'][0])*14.86/12-4.60)<.00001
        assert abs((joints['wheel_R']['pv'][2]-joints['wheel_L']['pv'][2])*14.86/12-5.03)<.00001
        keys=['leg_N','fork','wheel_N','leg_L','leg_R','wheel_L','wheel_R']
    else:
        assert abs((joints['wheel_R']['pv'][2]-joints['wheel_L']['pv'][2])*15.7/12-2.56)<.00001
        keys=['leg_L','leg_R','wheel_L','wheel_R']
    scale=m['meta']['overall']/12
    for key in keys:
        joint=joints[key]
        parent=joint.get('parent')
        relative=np.array(joint['pv'])-np.array(joints[parent]['pv'] if parent else [0,0,0])
        assert np.allclose(nodes[key].get('translation',[0,0,0]),relative*scale,atol=.00001),key
        if parent:
            assert bpy.data.objects[key].parent.name==parent
            assert nodes[key] in [ns[i] for i in nodes[parent]['children']]
    for key in keys:
        if not key.startswith('leg_'):continue
        child=key.replace('leg_','wheel_')
        leg=joints[key]
        p=np.array(leg['pv'])
        w=np.array(joints[child]['pv'])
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
            if k=='denali' and key!='leg_N' and abs(angle[i]-leg['angle'])<.00001:
                # Moving the wheel out at ground level must not move the
                # folded axle relative to the wing aperture.
                assert np.allclose(abs(c)*scale,[.846,1.20357,1.47744],atol=.00002)
            mat=bpy.data.objects[child].matrix_world
            actual=np.array(mat.translation)[[0,2,1]]*[1,1,-1]/scale
            assert np.allclose(actual,c,atol=.00005),(k,key,i,actual,c)
        print(k,key,'key samples',len(frames),'travel',round(np.degrees(leg['angle']),2))
    scene.frame_set(1)
    count=0
    for parent,entries in [(None,m['parts']['gear'])]+[(j,joints[j]['e']) for j in keys]:
        for e in entries:
            name=e['name']
            if not parent:
                if k=='denali' and name not in ('Trunnion','Trunnion.001','Trunnion.002','Bay wall.002','Bay wall.003','Bay wall.006','Bay wall.007'):continue
                if k=='h160' and name not in [f'{p}.{i:03d}' for p in ('Socket','Mount') for i in range(2,6)]:continue
            candidates=[ns[i] for i in nodes[parent]['children']] if parent else ns
            matches=[n for n in candidates if n['name']==name]
            if not matches and parent:matches=[n for n in candidates if name in n['name']]
            n,=matches
            obj=bpy.data.objects[n['name']]
            v,f=geometry([e])
            orig=np.array([p.co[:] for p in obj.data.vertices])[:,[0,2,1]]*[1,1,-1]/scale
            locate(orig,v)
            for prim in g['meshes'][n['mesh']]['primitives']:
                q=accessor(g,buf,prim['attributes']['POSITION'],3)/scale
                locate(q,v)
            if parent:
                assert np.allclose(n['translation'],-np.array(joints[parent]['pv'])*scale,atol=.00001)
                t=(obj.matrix_parent_inverse@obj.matrix_basis).translation
                assert np.allclose(np.array(t)[[0,2,1]]*[1,1,-1],n['translation'],atol=.00001),name
            count+=1
    assert count==(93 if k=='denali' else 48),count
    print('mesh parity',k,count,flush=True)

if __name__=='__main__':
    for key in IDS:check(key)
