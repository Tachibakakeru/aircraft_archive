"""Blender -b -P tools/check_classic747.py -- b741 b742 b743 b74s."""
from pathlib import Path
from math import sin, cos, radians
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_boeing_skin import aperture_count, geometry, tree, ROOT, np
from check_md_family import signature, checked_faces

def check_vault(k,cabin):
    # Check the exported upper lining alone. Seats, handrails and the outer
    # fuselage must not hide a missing panel above the stair landing.
    lining = [dict(iw=2) | e for e in cabin
              if e['name'].startswith('Cabin upper 747')
              and e['name'].endswith((' acMilk',' acPearl',' acIvory'))]
    roof = tree(*geometry(lining))
    rays = [(sin(radians(i)),cos(radians(i)),0.) for i in range(-72,73)]
    end={'b741':13.18,'b742':13.29,'b743':19.916,'b74s':13.18}[k]
    for z in np.linspace(3.27,end-.075,round((end-3.27)*24)):
        for ray in rays:
            point,normal,_,_ = roof.ray_cast((0,3.70,z),ray,2.)
            assert point is not None and normal.dot(ray)<0, (k,'upper lining',z,ray)


def check_layout(k,inside):
    from collections import Counter
    seats={'b741':8,'b742':14,'b743':52,'b74s':27}
    expected={'b741':{},'b742':{'L2':3,'R2':4},'b743':{'L2':11,'R3':10},'b74s':{'L3':5,'R2':6}}
    names=[m['name'] for m in inside['meshes']]
    assert len(set(names))==len(names),[a for a,b in Counter(names).items() if b>1]
    rows={}
    edges={}
    for m in inside['meshes']:
        if 'abreast' not in m['name']:continue
        key=m['name'].split()[2]
        verts,_=geometry([m])
        x=verts[:,0]
        edges[key[0]]=max(edges.get('L',-2.),x.max()) if key[0]=='L' else min(edges.get('R',2.),x.min())
        span=m['repeatZ']
        assert rows.setdefault(key,span)==span
        assert np.all(np.diff(span)>.93)
        if k=='b743':
            assert all(abs(z-8.7)>.9 and z<14.69 for z in span)
    assert {key:len(stations) for key,stations in rows.items()}==expected[k]
    count=sum(int(key[1])*len(stations) for key,stations in rows.items()) if rows else 8
    if edges:
        clearance=edges['R']-edges['L']
        assert clearance>.49,(k,clearance)
        print(k,'upper aisle between armrests',round(clearance,4))
    if k=='b741':
        walnut,=[e for e in inside['meshes'] if e['name']=='Cabin upper 747-100 acWalnut']
        verts,_=geometry([walnut])
        top=verts[(verts[:,1]>3.27)&(verts[:,1]<3.31)&(verts[:,2]>8)&(verts[:,2]<10.1)]
        assert top.size and abs(top[:,0]).min()*2>.49
    assert count==seats[k]
    assert inside['seats']==count+3+10*{'b741':7,'b742':8,'b743':9,'b74s':6}[k]
    assert len(inside['rig'])==22
    print(k,'upper deck seats',count,'rows',expected[k])


def verify(k):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    parts=m['parts']
    hull=parts['fuselage']
    name=lambda e:e['name'].split('.')[0]
    glass=[e for e in hull if name(e) in ('Cabin window rim','Cabin window pane')]
    masks=[e for e in parts['windshield']+parts['cockpit'] if 'window' in name(e) or 'windshield' in name(e)]
    shell,=[e for e in hull if name(e)=='Pressure shell']
    v,f=geometry([shell])
    body=tree(v,f)
    edges=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    holes=aperture_count(edges)
    i,j=edges.T
    code=np.minimum(i,j).astype(np.int64)*len(v)+np.maximum(i,j)
    order=code.argsort()
    rows=np.flatnonzero(np.diff(code[order])==0)
    p,q=order[rows],order[rows+1]
    assert np.all(i[p]==j[q]),(k,'winding')
    a,b,c=v[f].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.linalg.norm(n,axis=1)[:,None]
    worst=(n[p%len(f)]*n[q%len(f)]).sum(axis=1).min()
    hits=[]
    framed=[]
    for e in glass+masks+[e for e in hull if name(e).startswith('Cheatline')]:
        obj=tree(*geometry([e]))
        if body.overlap(obj):hits.append(e['name'])
        if name(e).endswith(('rim','seal')):
            for prev,s in framed:
                if obj.overlap(prev):hits.append((s,e['name']))
            framed.append((obj,e['name']))
    print(k,'openings',holes,'min dot',round(worst,4),'glass',len(glass)//2,'issues',len(hits),hits[:9],flush=True)
    sp=k=='b74s'
    assert not hits and worst>0 and holes=={'b741':16,'b742':16,'b743':18,'b74s':14}[k]
    assert len(masks)==12
    assert len(glass)//2=={'b741':174,'b742':188,'b743':208,'b74s':126}[k]
    surfaces=m['surfaces']
    def count(c):return sum(s.get('channel')==c for s in surfaces)
    assert count('elevators')==4 and count('rudder')==2
    rotors=[s for s in surfaces if s['id'].startswith('fan_')]
    assert len(rotors)==4
    for r in rotors:
        blades,=[e for e in r['e'] if name(e).startswith('JT9D twisted fan')]
        assert sum(name(e).startswith('Part span damper') for e in r['e'])==2
        v,_=geometry([blades])
        relative=(v-r['pv'])*((56.31 if sp else 70.66)/12)
        radius=np.linalg.norm(relative[:,1:],axis=1)
        assert abs(radius.max()-1.194)<.001
        # Each station fits inside a single sector after twist. Adjacent
        # blades cannot occupy the same point, including between stations.
        phase=np.arctan2(relative[:,2],relative[:,1])
        period=2*np.pi/46
        assert len(set(np.rint(phase/period).astype(int)%46))==46
        for rad in np.linspace(.333,1.194,8):
            sector=np.sort(np.mod(phase[abs(radius-rad)<.001],period))
            assert len(sector) and np.diff(np.r_[sector,sector[0]+period]).max()>.012
    assert count('wheels')==9 and count('reverse')==4 and count('fan_cowl')==8
    assert count('flaps')==(4 if sp else 12)
    assert sum(name(e)=='Fixed flap track fairing' for e in parts['wing'])==(0 if sp else 8)
    for surf in surfaces:
        if not surf['id'].startswith('entry') or not surf.get('parent'):continue
        assert sum(name(e).startswith('Cheatline')for e in surf['e'])==(2 if k in ('b741','b743') else 3)
    inside=json.loads((ROOT/'interiors'/(k+'.json')).read_bytes())
    static=[e for group in parts.values() for e in group]
    moving=[e for s in surfaces for e in s['e']]
    cabin=[m for m in inside['meshes'] if m['name'].startswith('Cabin ')]
    deck=[m for m in inside['meshes'] if not m['name'].startswith('Cabin ')]
    insert=m['meta']['cabinSection']['upper']
    expected={'b741':'lounge','b742':'22','b743':'23','b74s':'32'}[k]
    assert insert['layout']==expected,(k,insert)
    assert any(('lounge' if k=='b741' else 'upper seating') in e['name'] for e in hull)
    check_layout(k,inside)
    check_vault(k,cabin)
    print('faces',k,checked_faces(k,static+moving),checked_faces(k,inside['meshes']),flush=True)
    # Require different uninstanced seats even after removing pigments,
    # labels, number of rows, and the longitudinal stair offset.
    seat=[]
    for m in cabin:
        if not m['name'].startswith('Cabin economy '):continue
        seat.append(dict(m,repeatZ=None,qo=None))
    return tuple(map(signature,(static+moving,deck,cabin,seat)))

if __name__=='__main__':
    results=[verify(k) for k in sys.argv[sys.argv.index('--')+1:]]
    for key,sigs in zip(('airframe','flight deck','cabins','seat sections'),zip(*results)):
        assert len(set(sigs))==len(results),key
        print(key, len(results),'distinct')
