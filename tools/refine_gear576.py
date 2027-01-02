"""Align Denali wheelbase and H160-B track. See docs/gear576.md for evidence.
Blender background, from v575. Preserve animation samplers and wheel spin axes.
"""
from pathlib import Path
import sys
import bpy
import numpy as np
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sync_flight_motion import curves
from refine_gear573 import accessor, ROOT, sync, geometry, correct

W=ROOT/'models_src/gear576'
IDS=('denali','h160')

def fit(k,m,scale):
    edits=[]
    joints={s['id']:s for s in m['surfaces']}
    def change(e,v):
        old=geometry([e])[0]
        correct(e,v)
        edits.append((e['name'],old,geometry([e])[0]))
    def move(s,d):
        s['pv']=(np.array(s['pv'])+d).tolist()
        for e in s['e']:
            change(e,geometry([e])[0]+d)
    assert abs(m['meta']['overall']/12-scale)<.00001
    if k=='denali':
        # Preserve the wing pockets and existing caster. Move the entire nose
        # assembly including its bearing and nested steering pivot as a unit.
        dx=4.60/scale-joints['wheel_N']['pv'][0]+joints['wheel_L']['pv'][0]
        assert abs(dx*scale-.083)<.00001
        d=np.array([dx,0,0])
        for key in ('leg_N','fork','wheel_N'):move(joints[key],d)
        trunnion,=[e for e in m['parts']['gear'] if e['name']=='Trunnion']
        change(trunnion,geometry([trunnion])[0]+d)
        # Textron lists 5.03 m tread. Solve the pivot displacement d such
        # that (I - R)d + R dw = 0 at full stow. The wheel and both fairing
        # panels then keep their original fit relative to the wing skin.
        for side,sign in [('L',-1),('R',1)]:
            leg=joints['leg_'+side]
            wheel=joints['wheel_'+side]
            base=np.array(leg['pv'])
            foot=np.array(wheel['pv'])
            dw=np.array([0.,0.,sign*2.515/scale-foot[2]])
            assert abs(abs(dw[2])*scale-.042)<.00001
            a=leg['angle']
            r=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
            dp=np.r_[0.,np.linalg.solve(np.eye(2)-r,-r@dw[1:])]
            leg['pv']=(base+dp).tolist()
            move(wheel,dw)
            trunnion,=[e for e in m['parts']['gear'] if e['name'].startswith('Trunnion.')
                       and sign*geometry([e])[0][:,2].mean()>1.]
            change(trunnion,geometry([trunnion])[0]+dp)
            for e in leg['e']:
                v=geometry([e])[0]
                t=np.clip((base[1]-v[:,1])/(base[1]-foot[1]),0,1)
                if e['name'].startswith(('Shin fairing','Stub axle')):t[:]=1
                if e['name'] in ('Shin fairing','Shin fairing.002'):
                    # Relieve the top lip next to the outboard wall. Blend
                    # out below the support so that both stays remain attached.
                    v[:,2]-=sign*.023/scale*np.clip((v[:,1]*scale-1.14)/.16,0,1)
                if e['name'].startswith('Panel leg'):
                    t[abs(v[:,2])>abs(base[2])+.05]=1
                change(e,v+dp+t[:,None]*(dw-dp))
        # The stock spar caps and the four vertical well liners were
        # coplanar. Fit 3 mm lining inside the pocket, clear of the tyre.
        for e in m['parts']['gear']:
            if e['name'] in ('Bay wall.002','Bay wall.003','Bay wall.006','Bay wall.007'):
                v=geometry([e])[0]
                assert np.ptp(v[:,0])<1e-5
                v[:,0]+=(-1 if v[0,0]>1 else 1)*.003/scale
                change(e,v)
    elif k=='h160':
        # Scale from the Airbus frontal drawing, not a certified track.
        for side,sign in [('L',-1),('R',1)]:
            leg=joints['leg_'+side]
            wheel=joints['wheel_'+side]
            diff=1.28/scale-abs(wheel['pv'][2])
            assert abs(diff*scale-.129)<.00001
            dw=np.array([0.,0.,sign*diff])
            # Leave room between the trunnion and door rail. The same
            # inward sweep must clear the door track and aft deck.
            dp=np.array([0.,0.,sign*.009/scale])
            leg['angle']=float(sign*np.deg2rad(106.5))
            base=np.array(leg['pv'])
            foot=np.array(wheel['pv'])
            leg['pv']=(base+dp).tolist()
            move(wheel,dw)
            for e in leg['e']:
                v=geometry([e])[0]
                t=np.clip((base[1]-v[:,1])/(base[1]-foot[1]),0,1)
                if e['name'].startswith('Trunnion'):t[:]=0
                if e['name'].startswith('Stub axle'):t[:]=1
                change(e,v+dp+t[:,None]*(dw-dp))
            brackets=[e for e in m['parts']['gear'] if e['name'].startswith(('Socket','Mount'))
                      and sign*geometry([e])[0][:,2].mean()>.6]
            assert len(brackets)==4
            for e in brackets:
                v=geometry([e])[0]
                if e['name'].startswith('Mount'):
                    t=(v[:,1]-v[:,1].min())/np.ptp(v[:,1])
                    change(e,v+(1-t[:,None])*dp)
                else:change(e,v+dp)
    else:raise ValueError(k)
    m['meta']['gear576']=True
    return edits,[],[]

def retarget(k,m,scene,g,buf,scale):
    # Update local pivot offsets in parent-first order. Mesh positions in
    # the source files are bind-world coordinates, just like the web asset.
    nodes={n['name']:n for n in g['nodes']}
    joints={s['id']:s for s in m['surfaces']}
    keys=('leg_N','fork','wheel_N','leg_L','leg_R','wheel_L','wheel_R') if k=='denali' else ('leg_L','leg_R','wheel_L','wheel_R')
    for key in keys:
        s=joints[key]
        p=np.array(s['pv'])*scale
        parent=joints.get(s.get('parent'))
        n=nodes[key]
        ob=bpy.data.objects[key]
        relative=p-np.array(parent['pv'])*scale if parent else p
        n['translation']=relative.tolist()
        target=Vector(p[[0,2,1]]*[1,-1,1])
        delta=target-ob.location
        assert delta.length<.16,(key,delta)
        ob.location=target
        for ch in ob.children:
            ch.matrix_parent_inverse.translation-=delta
        for idx in n['children']:
            ch=g['nodes'][idx]
            if ch['name'] not in keys:
                assert 'mesh' in ch
                ch['translation']=(-p).tolist()
        if k=='h160' and key.startswith('leg_'):
            assert ob.rotation_mode=='AXIS_ANGLE'
            a,=g['animations']
            ix=g['nodes'].index(n)
            axis=np.array(s['ax'])
            fc={c.array_index:c for c in curves(ob) if c.data_path=='rotation_axis_angle'}
            amplitude=max((p.co.y for p in fc[0].keyframe_points),key=abs)
            for i,c in fc.items():
                for p in c.keyframe_points:
                    p.co.y=p.co.y*s['angle']/amplitude if i==0 else [axis[0],-axis[2],axis[1]][i-1]
                    p.interpolation='LINEAR'
                c.update()
            ch,=[x for x in a['channels'] if x['target']==dict(node=ix,path='rotation')]
            sm=a['samplers'][ch['sampler']]
            assert sum(z['output']==sm['output'] for z in a['samplers'])==1
            q=accessor(g,buf,sm['output'],4)
            frames=accessor(g,buf,sm['input'],1).ravel().astype(float)*scene.render.fps/scene.render.fps_base
            angle=np.array([fc[0].evaluate(round(t,3)) for t in frames])
            assert abs(np.max(abs(angle))-abs(s['angle']))<1e-5
            q[:,:3]=np.sin(.5*angle[:,None])*axis
            q[:,3]=np.cos(angle*.5)
            if 'rotation' in n:n['rotation']=q[0].tolist()
    scene.frame_set(1)

if __name__=='__main__':
    for k in IDS:
        sync(k,W=W,shape=fit,version=576,retarget=retarget)
