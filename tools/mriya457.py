"""Detail the v454 internally articulated An-225. Web coordinates, metres.
Run after refine_an225; re-running replaces just the named hardware.
"""
import json
from math import sin,cos,tau
from pathlib import Path
import numpy as np
from detail_an225 import Kit, bounds

def refit(model):
    joints={r['id']:r for r in model['surfaces']}
    assert model['meta']['detailRevision']==454
    for s in joints.values():
        s['e'][:]=[e for e in s['e'] if not e['name'].startswith('Mriya ')]
    # Close the nose cutout at the visor's return flange. The flexible seals
    # on the main bays sit behind the narrow mechanical joint, not over the paint.
    from refine_an225 import store
    from detail_an225 import verts
    for r in joints.values():
        if r['channel']!='gear':continue
        for e in list(r['e']):
            name=e['name']
            if '-MG-3-' in name and name.endswith('Door'):
                v=verts(e)
                v[v[:,0]<3.944,0]=3.94305
                store(e,v)
            if '-MG-' not in name or not name.endswith('LDoor'):continue
            side=1 if name.startswith('R') else -1
            start,end=bounds(e)
            seal=Kit()
            seal.box('rubber',((start[0]+end[0])/2,1.446,side*2.059),
                     (end[0]-start[0]-.0004,.003,.008))
            # These two-level door joints have a zero angle at full retraction.
            seal.flush(r,'Mriya lip '+name)
    # Split the return between the two forward doors so it clears the nose trucks.
    for side in (-1,1):
        flange=Kit()
        for a,b,h1,h2 in [(0,1.02,2.405,2.501),(1.02,1.768,2.501,2.694)]:
            flange.loft('grey',[[(x,h+delta,side*w) for x,delta in
                [(34.3715,0),(34.51,.008),(34.51,.021),(34.3715,.013)]]
                for w,h in [(a,h1),(b,h2)]])
        flange.flush(joints[f'forward-bay-{side}'],'Mriya visor sill')
    hold=Kit()
    # Two transverse assemblies above the cargo deck. Retain both original girders.
    for x in (18.27,22.76):
        for side in (-1,1):
            for u in (-.224,.224):
                hold.rod('alloy',(x+u,6.989,1.667*side),(x+u,6.989,2.151*side),.091,20)
                hold.rod('chrome',(x+u,6.989,1.649*side),(x+u,6.989,1.682*side),.048,12)
            hold.box('zinc',(x,6.859,1.602*side),(.32,.203,.163))
            hold.line('dark',.027,(x+.094,6.87,side*1.584),(x+.174,6.754,side*1.2),
                      (x+.168,6.749,.436))
        hold.rod('zinc',(x,6.521,.064),(x,6.521,.734),.144,24)
        for z in (.214,.60):
            hold.rod('orange',(x,6.521,z),(x,6.521,z+.038),.181,28)
        for z in np.linspace(.27,.562,12):
            hold.rod('chrome',(x,6.521,z),(x,6.521,z+.016),.153,22)
        for u in (-.093,.093):
            hold.rod('dark',(x+u,6.46,.426),(x+u,6.267,.426),.014,10)
        hold.box('orange',(x,6.288,.426),(.265,.122,.124))
        chain=[(x+.098*cos(t),6.136+.105*sin(t),.426) for t in np.linspace(1.571,6.66,17)]
        hold.line('chrome',.021,*chain)
        hold.rod('dark',chain[-1],chain[0],.009)
    for side in (-1,1):
        for x in np.arange(-9.9,27,1.18):
            if side>0:hold.box('grey',(x,3.19,0),(.018,.009,5.78))
            for z in (1.48,2.12):
                hold.box('dark',(x,3.20,side*z),(.157,.018,.122))
                hold.rod('grey',(x-.064,3.214,side*z),(x+.064,3.214,side*z),.013)
        for x in (-7.5,4.3,16.1,26.72):
            hold.box('zinc',(x,4.965,3.008*side),(.534,.494,.137))
            hold.box('dark',(x,4.965,2.932*side),(.48,.448,.019))
            for col in range(4):
                for row,mat in enumerate(('red','lamp','olive')):
                    pos=(x-.153+.102*col,4.85+row*.118)
                    hold.rod(mat,(*pos,2.925*side),(*pos,2.902*side),.027)
            hold.line('alloy',.023,(x,5.194,3*side),(x,5.67,3*side),(x+.152,5.86,3*side))
        for y in (4.948,5.106):
            hold.rod('alloy',(-10.59,y,2.824*side),(-10.59,y,1.06*side),.045)
    hold.flush(joints['kneel-fuselage'],'Mriya handling')
    glass=Kit()
    for j in (-1,1):
        # Follow the rake of the actual window edges, not the fuselage datum.
        glass.line('rubber',.021,(35.783,8.789,j*.136),(35.605,9.009,j*.143),
                   (35.362,9.26,j*.159),(35.177,9.421,j*.171))
        glass.rod('alloy',(35.797,8.753,j*.329),(35.56,9.10,j*.153),.018)
        glass.rod('dark',(35.724,8.767,j*.329),(35.821,8.767,j*.329),.04)
    glass.flush(joints['kneel-cockpit'],'Mriya wipers')
    eng=joints['kneel-engine']
    cases=[e for e in eng['e'] if e['name'].endswith('-Fan-DuctShadow')]
    assert len(cases)==6
    for e in cases:
        x,y,z=sum(bounds(e))*.5
        kit=Kit()
        for j in (-1,1):
            def at(u,t,r):return (x-u,y+r*sin(t),z+j*r*cos(t))
            for t in (.829,.932):
                kit.line('chrome',.018,*[at(u,t+dt,r) for u,dt,r in [
                      (.19,0,1.193),(.273,0,1.261),(.62,0,1.266),(.966,.042,1.274),
                      (1.98,.042,1.274),(2.088,0,1.204),(2.11,0,1.113)]])
                for u in (1.16,1.71):
                    kit.rod('brass',at(u,t+.042,1.274),at(u+.071,t+.042,1.274),.032,8)
            for u in (.256,.563,1.328,1.583):
                kit.rod('grey',at(u,.726,1.182 if u<1 else 1.137 if u<1.5 else 1.123),at(u,.726,1.233),.047,18)
                kit.rod('dark',at(u,.726,1.23),at(u,.726,1.266),.038,6)
        kit.flush(eng,'Mriya manifold '+e['name'][:9])
    # Stationary brake packs are mounted to the steering fork on the inside of each hub.
    for w in joints.values():
        if w['channel']!='wheels':continue
        tyre=next(e for e in w['e'] if e['name'].endswith('Tyre'))
        if '-MG-' not in tyre['name']:continue
        x,y,z=sum(bounds(tyre))*.5
        direction=np.sign(z)*(1 if '-IS-' in tyre['name'] else -1)
        kit=Kit()
        for i in range(4):
            t=.281+i*.014
            kit.rod(('grey','dark')[i%2],(x,y,z+t*direction),(x,y,z+(t+.011)*direction),.214,28)
        for t in np.arange(8)*tau/8:
            u,v=x+.18*cos(t),y+.18*sin(t)
            kit.rod('chrome',(u,v,z+.327*direction),(u,v,z+.347*direction),.017,6)
        kit.flush(joints[w['parent']],'Mriya brake '+tyre['name'][:-5])
    model['meta']['equipmentRevision']=457

if __name__=='__main__':
    f=Path(__file__).resolve().parents[1]/'models/an225.json'
    m=json.loads(f.read_bytes())
    refit(m)
    f.write_text(json.dumps(m,separators=(',',':'),ensure_ascii=False),'utf8')
