"""Blender regression check for the tail and its rig, including the runtime trim kit."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_fins570 import *
from check_transport_motion import pose,tree

def body(items):
    v,f=geometry(items)
    labels=np.repeat([e.get('name','') for e in items],[len(geometry([e])[1]) for e in items])
    return v,f,labels

def scan(m,kit,n):
    ss={s['id']:s for s in m['surfaces']}
    if 'replace' in kit:
        name,j,_=kit['replace']
        ss[name]['e'][j:j+1]=kit['fixed']
        ss[kit['tab']['id']]=kit['tab']
    fin=m['parts'].get('vstab',[])+[e for s in ss.values() if s.get('part')=='vstab' and s.get('channel') in ['loading','swingtail'] for e in s['e']]
    fin=fin+m['parts'].get('hstab',[])
    if not fin:return {}
    fv,ff,names=body(fin);ft=tree(fv,ff)
    cross={}
    for s in ss.values():
        if s.get('channel') not in ('rudder','yawtrim','yaw_trim') or not s['e']:continue
        v,f,nn=body(s['e'])
        for j,t in enumerate(np.linspace(-1,1,n)):
            for trim in ([0] if s['channel']=='rudder' else [-1,0,1]):
                a=pose(ss,s['id'],{'rudder':t,'yaw_trim':trim,'yawtrim':trim})
                vv=v@a[:3,:3].T+a[:3,3]
                for i,h in ft.overlap(tree(vv,f)):
                    cross.setdefault(names[i]+'/'+nn[h],set()).add(j)
    return {str(k):len(val) for k,val in cross.items()}

def validate(k,m,kit,d):
    g,b=glb(d/(k+'.glb') if d else M/'glb'/(k+'.glb'))
    bpy.ops.wm.open_mainfile(filepath=str(d/(k+'.blend') if d else M/'blender'/(k+'.blend')),load_ui=False,use_scripts=False)
    bpy.context.scene.frame_set(1)
    ss={s['id']:s for s in m['surfaces']}
    if 'tab' in kit:ss['yaw_tab']=kit['tab']
    pivot=next(s for s in ss.values() if s.get('channel')=='rudder' and s['part']=='vstab')
    scale=node(g,pivot['id'])['translation'][0]/pivot['pv'][0]
    for s in ss.values():
        if s['channel'] not in ('rudder','yaw_trim','yawtrim') or s.get('part')!='vstab':continue
        n=node(g,s['id']);ob=bpy.data.objects[s['id']]
        pv=np.array(s['pv'])*scale
        assert np.allclose(ob.matrix_world.translation,vec(pv),atol=.0001),(k,ob.name,ob.matrix_world.translation,pv)
        for c in ob.children:
            if c.type!='MESH':continue
            assert np.linalg.norm(c.matrix_world.translation)<.0002,(k,c.name,c.matrix_world.translation)
            assert np.allclose(node(g,c.name)['translation'],-pv,atol=.0002),(k,c.name)
        if k in RAKE:
            assert abs(np.dot(ob.rotation_axis_angle[1:],vec(s['ax'])))>.9999,(k,s['id'],ob.rotation_axis_angle[:],s['ax'])
            for anim in g['animations']:
                for channel in anim['channels']:
                    if g['nodes'][channel['target']['node']] is n:
                        ix=anim['samplers'][channel['sampler']]['output']
                        q=accessor(g,b,ix,4)
                        assert np.max(np.abs(np.cross(q[:,:3],s['ax'])))<.0001
    for label in m['meta'].get('fins570',[]):
        obj=bpy.data.objects[label]
        p=g['meshes'][node(g,label)['mesh']]['primitives'][0]
        v=accessor(g,b,p['attributes']['POSITION'],3)
        w=np.array([a.co[:] for a in obj.data.vertices])[:,[0,2,1]]*[1,1,-1]
        assert np.allclose(w,v,atol=.0001),(k,label)
if __name__=='__main__':
    import traceback
    stage='--stage' in sys.argv
    original='--original' in sys.argv
    full='--full' in sys.argv
    ids=[a['id'] for a in load(ROOT/'data/fleet.json')['aircraft']] if full else IDS
    kits=load(M/'yaw-kit.json');failed=[];report={}
    for k in ids:
        try:
            d=W/k if stage and k in IDS else None
            m=load(d/(k+'.json') if d and k in FIXED else M/(k+'.json'))
            kit=load(d/'kit.json') if d else kits.get(k,{})
            if k in IDS and not original:validate(k,m,kit,d)
            report[k]=scan(m,kit,101 if k in IDS else 21)
            if report[k]:print('HITS',k,report[k],flush=True)
        except Exception:
            traceback.print_exc();failed.append(k)
    W.mkdir(exist_ok=True,parents=True)
    put_json(W/('before.json' if original else 'after.json'),report)
    # Report mechanical interfaces, fail when a blade hits a skin.
    joints={'Fin socket','Rudder kingpin','Rudder shaft','Rudder hinge',
            'Rudder pin','Post','Pivot socket','Rudder post','Fin hinge','Clevis',
            'Rudder bearing','Hinge cheek','Pintle','Control shaft'}
    unexpected=[(k,label) for k,hits in report.items() for label in hits
                if label.split('/')[0].split('.')[0] not in joints]
    if not original:assert not unexpected,unexpected
    print('total',len(ids),'failed',failed)
    assert not failed
