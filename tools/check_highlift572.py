"""Run with Blender after highlift_poses572.cjs. See docs/highlift572.md."""
import sys,re,json
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path('tools').resolve()))
from check_engine_access import geometry
def check(m):
    result={'contact':[],'tracks':[],'joints':[]}
    fixed=[]
    for s in [{'id':'fixed','e':m['parts'].get('wing',[])}]+[s for s in m['surfaces'] if s.get('channel')=='flaps']:
        tracks=[];others=[]
        for e in s['e']:
            n=e['name']
            if re.search('fairing|track|canoe|shroud|aft cover',n,re.I) and not re.search('rail|pin|rod|guide|roller|sleeve|root|track end|piston|link|bracket|rib|shaft',n,re.I):
                tracks.append(e)
            elif s['id']!='fixed' and re.search('flap|fowler|vane|leaf|panel|skin',n,re.I):others.append(e)
        for e in tracks:
            v,f=geometry([e])
            result['tracks'].append([s['id'],e['name']])
            if s['id']=='fixed':
                fixed.append((e['name'],v));continue
            if fixed:
                n,w=min(fixed,key=lambda t:abs(t[1][:,2].mean()-v[:,2].mean()))
                if abs(w[:,2].mean()-v[:,2].mean())<.05:
                    a=w[w[:,0]<w[:,0].min()+.004];b=v[v[:,0]>v[:,0].max()-.004]
                    result['joints'].append([e['name'],n,np.round(a.mean(0)-b.mean(0),5).tolist(),round(float(np.ptp(v[:,0])),4)])
            box=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
            for o in others:
                u,t=geometry([o])
                if (u.min(0)>v.max(0)).any() or (u.max(0)<v.min(0)).any():continue
                hits=box.overlap(BVHTree.FromPolygons(u.tolist(),t.tolist(),all_triangles=True))
                if hits:result['contact'].append([s['id'],e['name'],o['name'],len(hits)])
    return result

def validate(k,m):
    import bpy
    from refine_controls571 import glb,accessor,M
    from sync_flight_motion import curves
    from refine_highlift572 import CLASSIC,SEAL
    g,buf=glb(M/'glb'/(k+'.glb'))
    bpy.ops.wm.open_mainfile(filepath=str(M/'blender'/(k+'.blend')),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    ns=g['nodes']
    a,=g['animations']
    assert all(0<=c['target']['node']<len(ns) for c in a['channels'])
    channels={ns[c['target']['node']]['name']:a['samplers'][c['sampler']] for c in a['channels'] if c['target']['path']=='rotation'}
    if k in ('f70','f100'):
        assert all(s.get('channel')!='slats' for s in m['surfaces'])
        assert not any(n['name'].startswith(('slat_','leading_edge_tracks_')) for n in ns)
    if k=='a380':
        assert not any(re.search(r'Slat guide [LR] [01](\.|$)',n['name']) for n in ns)
    if k not in SEAL:return
    seals=[s for s in m['surfaces'] if s['id'].startswith('seal_krueger_')]
    assert len(seals)==2
    for s in seals+[s for s in m['surfaces'] if s['id'].startswith('slat_')]:
        obj=bpy.data.objects[s['id']]
        sm=channels[s['id']]
        q=accessor(g,buf,sm['output'],4)
        angle=2*np.arctan2(q[:,:3]@s['ax'],q[:,3])
        assert np.isclose((angle/s['angle']).max(),1,atol=.00001)
        frames=accessor(g,buf,sm['input'],1).ravel()*scene.render.fps/scene.render.fps_base
        if obj.rotation_mode=='AXIS_ANGLE':
            f=next(c for c in curves(obj) if c.data_path=='rotation_axis_angle' and c.array_index==0)
            assert np.allclose([f.evaluate(t) for t in frames],angle,atol=.0001),obj.name
        else:
            assert obj.rotation_mode=='QUATERNION'
            for c in curves(obj):
                assert np.allclose([c.evaluate(t) for t in frames],q[:,[3,0,2,1][c.array_index]]*[1,1,-1,1][c.array_index],atol=.0001)

if __name__=='__main__':
    import scan_flight_motion
    from refine_highlift572 import IDS,M
    root=Path('models_src/highlift572')
    args=sys.argv[sys.argv.index('--')+1:]
    mode,keys=args[0],args[1:]
    assert mode in ['before','after','verify']
    out=root/mode
    out.mkdir(exist_ok=True,parents=True)
    for k in keys or ([a['id'] for a in json.loads(Path('data/fleet.json').read_bytes())['aircraft']] if mode=='before' else IDS):
        m=json.loads((M/(k+'.json')).read_bytes())
        if mode=='verify':
            validate(k,m)
            print('checked',k,flush=True)
            continue
        p=k+'.json'
        q=json.loads((root/('poses' if mode=='before' else 'verify')/p).read_bytes())['outer']
        res=scan_flight_motion.scan(k,False,q,{'flaps','slats'})
        res['same']=check(m)['contact']
        (out/p).write_text(json.dumps(res))
        if mode=='after':
            prev=json.loads((root/'before'/p).read_bytes())
            old={tuple(a[:4]) for a in prev['contacts']}
            assert not [a for a in res['contacts'] if tuple(a[:4]) not in old],k
            assert all(row[1].startswith('Fairing lug') and k=='an124' for row in res['same']),k
        print(k,res['poses'],len(res['contacts']),flush=True)
