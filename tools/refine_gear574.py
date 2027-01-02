"""v574 main gear. Blender --background --factory-startup -P tools/refine_gear574.py
Run at repository root on v573 web, Blender and GLB files. Keep existing rig
axes and times. All clearances and arcs are visual fits, not rigging data.
"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from refine_gear573 import ROOT, sync, geometry, packed, correct

W=ROOT/'models_src/gear574'
EXPOSED='m350 m500 citation citationm2 cj1 cj2 cj4 citationcj4 citationxls ascend'.split()
IDS=EXPOSED+['arrow3','vl3']
def strip(xs,bounds,height,sign,thickness):
    rows=[]
    for x in xs:
        start,end=bounds(x)
        assert end>start,(start,end)
        t=np.array([0,.035,.965,1])
        z=start+t*(end-start)
        row=np.array([[x,height(x,u),sign*u]for u in z])
        rows.append(np.vstack((row,row[::-1]+[0,thickness,0])))
    return np.array(rows)

def fit(k,m,scale):
    add=[];replace=[];edits=[]
    joints={s['id']:s for s in m['surfaces']}
    def panel(e,rows):
        v,f=packed(e,rows)
        replace.append((e['name'],v,f))
    def skin(name,rows,color):
        e=dict(name=name,c=color,t=0)
        v,f=packed(e,rows)
        m['parts']['gear' if k in EXPOSED else 'wing'].append(e)
        add.append((name,v,f,color,None))
    for side,sign in [('L',-1),('R',1)]:
        tyre=geometry([joints['wheel_'+side]['e'][0]])[0]
        if k in EXPOSED:
            door=joints['outer_shield_'+side]
            x,y,z=door['pv'];end=abs(z)
            e,=door['e']
            v=geometry([e])[0]
            b=np.ptp(v[:,0])/2
            arch=next(q for q in m['parts']['gear'] if q['name']=='Wheel arch'+('' if sign==-1 else '.001'))
            av=geometry([arch])[0]
            a=np.ptp(av[:,0])/2
            hub=abs(av[:,2]).max()
            r=np.ptp(tyre[:,0])/2
            pocket=next(q for q in m['parts']['gear'] if q['name']=='Main wheel pocket'+('' if sign==-1 else '.001'))
            p=geometry([pocket])[0]
            outer=abs(p[abs(p[:,0]-x)>a*.99,2]).max()
            # The wheel itself closes the round opening. The linked leg panel
            # ends short of the sidewall. Keep the CJ's swept hinge line.
            rake=k in ('cj1','cj2','cj4')
            span=end-hub
            def arc(dx):return np.sqrt(max(0,(r+.034/scale)**2-dx*dx))
            def bounds(u):
                dx=u-x
                reach=arc(dx)+.009*r
                if k in ('m350','m500'):
                    # Root-wide PA-46 panel steps down to a narrower forward
                    # tongue over the outboard fork (not a second wheel door).
                    reach=min(reach,r*np.interp(dx/b,[-1,-.2,.02,.16,.84,1],
                                      [1.20,1.08,.84,.70,.70,.78]))
                return hub+reach,end-.023*r
            def height(u,z):return y-r*(.017+.016*(1-((u-x)/b)**2))
            rows=strip(np.linspace(x-b,x+b,31),bounds,height,sign,.033*r)
            if rake:
                f=(abs(rows[:,:,2])-hub-r)/(span-r)
                rows[:,:,0]+=(.09*r)*np.clip(f,0,1)*(1-(rows[:,:,0]-x)/b)*.5
            # Transform from the gear-up surface into the existing open hinge.
            rows[:,:,1],rows[:,:,2]=y+abs(rows[:,:,2])-end,sign*(end+y-rows[:,:,1])
            panel(e,rows)
            for dx in [-1,1]:
                # Rounded shoulders close the square corners of the recess.
                spacing=.018*r
                us=np.unique(np.r_[np.linspace(b+spacing,a-.005*r,17),r+.034/scale])
                skin('Wheel lip '+side+(' aft' if dx<0 else ' fwd'),
                     strip(x+dx*us,lambda u:(hub+max(.004*r,arc(u-x)),outer-.003*r),
                           lambda u,z:y+.003*r,sign,r*.032),arch['c'])
        else:
            leg=joints['strut_'+side]
            cx,cy,cz=leg['pv'];edge=abs(cz)
            radius=np.ptp(tyre[:,0])/2
            hub=edge-cy+radius
            # The Arrow leaves the round face exposed. VL3 has a single
            # composite wheel/leg door. Keep the lower edge clear at touchdown.
            vl=k=='vl3'
            def lower(u):
                dx=u-cx
                if vl:return hub-.30+.042*(dx/.336)**6
                return hub+np.sqrt(max(.0004,.348**2-dx**2))
            for i,e in enumerate(leg['e'][:2]):
                rows=strip(np.linspace(cx-.336,cx+.336,23 if vl else 33),
                           lambda u:(lower(u),2.757-.012*((u-cx)/.34)**4),
                           lambda u,z:.932+.062*(z-hub)+.016*((u-cx)/.34)**2+.014*i,
                           sign,.013 if not i else .006)
                rows[:,:,1],rows[:,:,2]=cy+abs(rows[:,:,2])-edge,sign*(edge+cy-rows[:,:,1])
                panel(e,rows)
            # Support rods follow the skin rather than piercing it.
            for link in leg['e'][2:4]:
                q=geometry([link])[0]
                outside=abs(q[:,2])>2.64
                q[outside,2]=sign*(edge+cy-(.932+.062*(edge+q[outside,1]-cy-hub)+.018))
                old=geometry([link])[0]
                correct(link,q)
                edits.append((link['name'],old,geometry([link])[0]))
            skin('Well forward sill '+side,strip([1.202,1.352],
                lambda u:(1.951,2.826),lambda u,z:1.068+.071*(z-1.951),sign,.012),leg['e'][0]['c'])
            skin('Well seam '+side,strip([1.200,1.204,1.210],
                lambda u:(1.24,1.95),lambda u,z:1.009+.06*(z-1.24),
                sign,.009),leg['e'][0]['c'])
            skin('Outer return '+side,strip(np.linspace(cx-.343,cx+.343,8),
                lambda u:(2.823,2.836),lambda u,z:.986+.01*((u-cx)/.34)**2,
                sign,.292),leg['e'][0]['c'])
            skin('Hinge sill '+side,strip(np.linspace(cx-.343,cx+.343,8),
                lambda u:(2.768,2.824),lambda u,z:.975+.010*((u-cx)/.34)**2,
                sign,.010),leg['e'][0]['c'])
            # Blend the inboard edge of the opening into the lower wing.
            skin('Root lip '+side,strip(np.linspace(cx-.341,cx+.341,19 if vl else 33),
                lambda u:(1.239,lower(u)-.008 if vl else hub-np.sqrt(max(.0002,.348**2-(u-cx)**2))),
                lambda u,z:1.018-min(.106,(z-1.239)*.722) if vl else 1.018-(z-1.239)*.12,sign,.015),leg['e'][0]['c'])
    m['meta']['gear574']=True
    return edits,add,replace

if __name__=='__main__':
    import traceback
    failures=[]
    keys=[k for k in sys.argv[sys.argv.index('--')+1:] if not k.startswith('--')] if '--' in sys.argv else []
    for k in keys or IDS:
        assert k in IDS
        try:sync(k,W=W,shape=fit,version=574)
        except Exception:
            traceback.print_exc()
            failures.append(k)
    assert not failures,failures
