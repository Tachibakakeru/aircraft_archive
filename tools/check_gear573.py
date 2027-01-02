"""Blender background check for v573. Compare the site bind pose to re-opened files."""
import sys, json
from pathlib import Path
import bpy, numpy as np
sys.path.insert(0,str(Path('tools').resolve()))
from refine_gear573 import IDS,W,M,accessor,glb,geometry
from sync_flight_motion import curves

def validate(k):
    local='--stage' in sys.argv
    folder=W/k if local else M
    m=json.loads((folder/(k+'.json')).read_bytes())
    g,buf=glb((folder if local else M/'glb')/(k+'.glb'))
    bpy.ops.wm.open_mainfile(filepath=str((folder if local else M/'blender')/(k+'.blend')),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    a,=g['animations']
    ns=g['nodes']
    nodes={n['name']:n for n in ns}
    rot={ns[c['target']['node']]['name']:a['samplers'][c['sampler']] for c in a['channels'] if c['target']['path']=='rotation'}
    scale=np.median([np.dot(s['pv'],nodes[s['id']]['translation'])/np.dot(s['pv'],s['pv']) for s in m['surfaces'] if not s.get('parent') and 'translation' in nodes.get(s['id'],{}) and np.linalg.norm(s['pv'])>.3])
    assert scale>0
    count=0
    for s in m['surfaces']:
        name=s['id']
        if s.get('channel')!='gear' or (s.get('parent') and name!='nose_swivel'):continue
        ob=bpy.data.objects[name]
        pv=np.array(s['pv'])*scale
        if name=='nose_swivel':
            assert ob.parent.name=='leg_N' and bpy.data.objects['steer'].parent==ob
            assert ns[nodes[name]['children'][0]]['name']=='steer'
            pv=np.zeros(3)
        at_start=pv+np.array(s.get('travel',[0,0,0]))*scale*s.get('motion',[[0,0]])[0][1]
        assert np.allclose(ob.location,at_start[[0,2,1]]*[1,-1,1],atol=.00001),name
        assert np.allclose(nodes[name].get('translation',[0,0,0]),at_start,atol=.00001),name
        if 'travel' not in s and name.startswith(('main_door_hinge_', 'main_door_leg_','inner_main_','aft_main_','fuselage_main_')):
            for child in ob.children:
                offset=(child.matrix_parent_inverse@child.matrix_basis).translation
                assert (offset+ob.location).length<.0001,(name,child.name,offset,ob.location)
                assert np.allclose(nodes[child.name]['translation'],-pv,atol=.00001)
        if not s.get('angle'):continue
        sm=rot[name]
        times=accessor(g,buf,sm['input'],1).ravel().astype(float)*scene.render.fps/scene.render.fps_base
        q=accessor(g,buf,sm['output'],4).astype(float)
        assert np.max(abs(np.linalg.norm(q,axis=1)-1))<.0001
        if ob.rotation_mode=='AXIS_ANGLE':
            fc=next(c for c in curves(ob) if c.data_path=='rotation_axis_angle' and c.array_index==0)
            radians=np.array([fc.evaluate(round(t,3)) for t in times])
            assert np.allclose(np.sin(radians*.5)[:,None]*s['ax'],q[:,:3],atol=.0001),(name,max(abs(radians)),q[0])
            assert np.allclose(np.cos(radians*.5),q[:,3],atol=.0001)
        else:
            assert ob.rotation_mode=='QUATERNION'
            fc=sorted([c for c in curves(ob) if c.data_path=='rotation_quaternion'],key=lambda x:x.array_index)
            values=np.array([[c.evaluate(round(t,3)) for c in fc] for t in times])
            assert np.allclose(values[:,[1,3,2,0]]*[1,1,-1,1],q,atol=.0001)
        if name.startswith(('door_L','door_R')) and k=='stemmes12':
            assert abs(q[0,0])>.3 and abs(q[-1,0])>.3 and abs(q[40,0])<.001
        if name=='nose_swivel':
            assert np.isclose(radians.max(),np.pi/2,atol=.00001)
            assert np.isclose(radians[-1],0,atol=.00001)
        count+=1
    assert count
    if k in ('sb20','sf34'):
        for side in 'LR':
            e=next(e for e in m['parts']['wing'] if e['name']=='Wing torsion box '+side)
            obj,=[o for o in bpy.data.objects if o.name.endswith(e['name'])]
            v,f=geometry([e])
            assert len(obj.data.vertices)==len(v)
            p=g['meshes'][nodes[obj.name]['mesh']]['primitives'][0]
            assert np.allclose(accessor(g,buf,p['attributes']['POSITION'],3)/scale,v,atol=.00001)
    print('PASS',k,count,flush=True)

if __name__=='__main__':
    keys=[q for q in sys.argv[sys.argv.index('--')+1:] if not q.startswith('--')] if '--' in sys.argv else []
    errors=[]
    import traceback
    for k in keys or IDS:
        try:validate(k)
        except Exception:
            errors.append(k)
            traceback.print_exc()
    assert not errors,errors
