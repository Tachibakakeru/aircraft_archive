"""Rework side-stowing gear on EC175 B and M-22. See docs/gear575.md.
Run in Blender background from the v574 working tree. Fits are visual only.
"""
import sys
from pathlib import Path
import math
import numpy as np
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_gear573 import ROOT, sync, geometry, correct, accessor, packed
from sync_flight_motion import curves

W=ROOT/'models_src/gear575'
IDS=['h175','seamax']

def fit(k,m,scale):
    edits=[];added=[]
    def change(e,v):
        old=geometry([e])[0]
        correct(e,v)
        edits.append((e['name'],old,geometry([e])[0]))
    def skin(name,rows,color,part):
        e=dict(name=name,c=color,t=0)
        v,f=packed(e,np.array(rows))
        m['parts'][part].append(e)
        added.append((name,v,f,color,None))
    joints={s['id']:s for s in m['surfaces']}
    for side,sign in [('L',-1),('R',1)]:
        if k=='h175':
            # An exposed vertical wheel beneath the aft cabin, not a flat wheel
            # inside the belly. Keep the weight-on-wheels position unchanged.
            from h175_frame import D,R,M,LO,dims
            leg=joints['leg_'+side]
            leg.update(ax=[0.,0.,1.],angle=math.radians(-54))
            pivot=np.asarray(leg['pv'])
            pivot_parts=[leg['e'][0]]+[e for e in m['parts']['gear']
                if e['name'].startswith(('Socket.','Mount.'))
                and (sign*geometry([e])[0][:,2]).mean()>.75]
            assert len(pivot_parts)==5
            for e in pivot_parts:
                v=geometry([e])[0]-pivot
                change(e,pivot+v[:,[2,1,0]]*[-sign,1,sign])
            # Re-open the original hull loft across the obsolete inboard wells.
            e=next(e for e in m['parts']['fuselage'] if e['name']==('Belly.003' if sign<0 else 'Belly.009'))
            v=geometry([e])[0]
            assert v.shape==(540,3)
            for row in v.reshape(27,20,3):
                s=D/2-R+M-row[0,0]*D/12
                w,b,h,n=dims(s)
                u=np.abs(row[:,2])/np.max(abs(row[:,2]))
                t=u*(1-abs(math.sin(LO))**n)**(1/n)
                row[:,2]=sign*12/D*w*t
                row[:,1]=12/D*((h+b)*.5-(h-b)*.5*(1-t**n)**(1/n))
            change(e,v)
            # The old cross-frames met the open well at the skin. Recess the
            # lower flange behind the new skin to avoid coincident edges.
            for i in (3,4,5) if sign<0 else (9,10,11):
                liner=next(e for e in m['parts']['gear'] if e['name']==f'Bay liner.{i:03d}')
                v=geometry([liner])[0]
                v[:,1]+=.024*np.clip((.65-v[:,1])/.12,0,1)
                if i%6!=3:
                    # Keep both flanges inside the local superellipse, even at
                    # the upper edge where the old bay spanned the sponson.
                    u=np.abs(v[:,2])
                    v[:,2]=sign*(.955*u-.81*np.maximum(0.,u-.70))
                change(liner,v)
        elif k=='seamax':
            leg=joints['gear_'+side]
            leg.update(pv=[.53,.79,sign*1.079],angle=-sign*math.radians(128))
            for e in leg['e'][:2]:
                v=geometry([e])[0]
                # The stay attaches aft of the wing strut rather than sharing it.
                root=v[:,1]>.8
                v[root,1]-=.27
                if e['name']=='Drag link':v[root,0]-=.23
                change(e,v)
            # Hull-mounted bosses, two per side on the common fore/aft axis.
            paint=m['parts']['fuselage'][0]['c']
            for j,x in enumerate((.412,.854)):
                rings=[]
                for z,w,r in ((.57,.102,.110),(.84,.094,.110),(.955,.042,.085),
                              (1.005,.026,.065),(1.085,.026,.060),(1.124,.024,.039),(1.137,.021,.015)):
                    rings.append([[x+w*math.cos(a),.79+r*math.sin(a),sign*z]
                                  for a in np.arange(16)*(math.pi/8)])
                skin('Side bearing '+side+str(j),rings,paint,'fuselage')
            rings=[[[x,.79+r*math.cos(a),sign*(1.079+r*math.sin(a))]
                    for a in np.arange(16)*(math.pi/8)] for x,r in
                    [(.374,.018),(.381,.026),(.445,.022),(.465,.017),(.812,.017),(.875,.023),(.888,.016)]]
            skin('Pivot shaft '+side,rings,paint,'fuselage')
            # Taper the aft deck up behind the exposed tire. A shallow
            # concave cheek follows the final wheel sweep; its depth is fitted.
            if sign<0:continue
            rows=[]
            for x in np.linspace(-.19,1.34,31):
                u=(x-.53)/.8
                blend=np.exp(-2.65*u**4)
                rings=[]
                for a in np.arange(32)*(math.pi/16):
                    y=1.415+(.08+.633*blend)*math.cos(a)
                    inset=np.exp(-((x-.53)/.363)**6)*np.exp(-((y-1.53)/.29)**4)
                    z=(.93-.233*inset)*math.copysign(abs(math.sin(a))**.56,math.sin(a))*blend
                    rings.append([x,y,z])
                rows.append(rings)
            skin('Wheel recess M22',rows,paint,'fuselage')
        else:raise ValueError(k)
    m['meta']['gear575']=True
    return edits,added,[]

def retarget(k,m,scene,g,buf,scale):
    # Reuse the original key times and normalized deployment progress.
    a,=g['animations']
    for s in m['surfaces']:
        key=s['id']
        if key not in ('leg_L','leg_R','gear_L','gear_R'):continue
        ob=bpy.data.objects[key]
        assert ob.rotation_mode=='AXIS_ANGLE'
        ix,=[i for i,n in enumerate(g['nodes']) if n['name']==key]
        n=g['nodes'][ix]
        pv=np.array(s['pv'])*scale
        delta=pv-n['translation']
        if np.linalg.norm(delta)>1e-6:
            n['translation']=pv.tolist()
            for idx in n['children']:
                child=g['nodes'][idx]
                child['translation']=(child['translation']-delta).tolist()
            d=Vector(delta[[0,2,1]]*[1,-1,1])
            ob.location+=d
            for child in ob.children:child.matrix_parent_inverse.translation-=d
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

if __name__=='__main__':
    names=[x for x in sys.argv[sys.argv.index('--')+1:] if not x.startswith('--')] if '--' in sys.argv else []
    for k in names or IDS:
        assert k in IDS
        sync(k,W=W,shape=fit,version=575,retarget=retarget)
