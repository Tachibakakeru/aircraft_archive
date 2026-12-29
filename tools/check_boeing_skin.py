"""Blender background test of classic Boeing and Douglas v2 skin, windows and cargo apertures."""
import json,sys
from pathlib import Path
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_engine_access import geometry,tree,ROOT

KEYS='b701 b701b b702 b703 b707 b703c b704 b721 b721c b721qc b727 b722a b722f dc91 dc92 dc9 dc94 dc95 md81 md80 md83 md87 md88 md90 dc1010 dc1040'.split()

def aperture_count(edges):
    # The two halves meet at crown and keel. Open edges must trace exactly
    # one closed curve at each physical cut-out, with no stray seam vertices.
    from collections import defaultdict
    pairs,n=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert n.max()==2, 'non-manifold shell'
    adj=defaultdict(list)
    for i,j in pairs[n==1]:
        adj[i].append(j)
        adj[j].append(i)
    assert all(len(a)==2 for a in adj.values()),'branched seam'
    count=0
    while adj:
        todo=[next(iter(adj))]
        while todo:todo.extend(adj.pop(todo.pop(),[]))
        count+=1
    return count


def check_dc9_root(k,m):
    # A closed gear door does not prove that the upper shoulder of the
    # wheel well is hidden. Trace the exterior without the well liner.
    length=dict(dc91=31.82,dc92=31.82,dc9=36.37,dc94=38.28,dc95=40.72,md81=45.06,md80=45.06,md83=45.06,md87=39.75,md88=45.06,md90=46.50)[k]
    scale=length/12
    centre=next(s for s in m['surfaces'] if s['id']=='wheel_L')['pv'][0]*scale
    fixed=m['parts']['fuselage']+m['parts']['wing']
    skin=tree(*geometry([e for e in fixed if e['name'].startswith(
        ('Belly fillet','Pressure shell','Curved wing glove','Wing torsion box','Root trailing edge'))]))
    count=0
    for side in (-1,1):
        for station in np.linspace(centre-.638,centre+.638,65):
            # Look through the lateral seam and down through the wing.
            for height in np.linspace(1.925,2.38,35):
                start=Vector((station,height,side*4))/scale
                hit=skin.ray_cast(start,Vector((0,0,-side)))[0]
                assert hit and hit.z*side*scale>1.495,(k,'side gap',station,height,side)
                count+=1
            for y in np.linspace(1.55,3.21 if k!='dc95' else 3.15,85):
                start=Vector((station,3.1,side*y))/scale
                hit=skin.ray_cast(start,Vector((0,-1,0)))[0]
                assert hit and hit.y*scale>1.829,(k,'top gap',station,y,side)
                count+=1
    # Exactly one stang and one pivot per side of each engine.
    engine=m['parts']['engine']
    if k=='md90':
        sleeves=[s for s in m['surfaces'] if s['id'].startswith('sleeve_')]
        assert len(sleeves)==2 and all(s['channel']=='reverse' for s in sleeves)
        counts=(('Cascade vane',44),('Cascade rib',52),('Flange nut',36))
    else:counts=(('Bucket hinge',4),('Reverser stang',4),('Flange nut',36))
    for label,expected in counts:
        pieces=[e for e in engine if e['name'].startswith(label)]
        assert len(pieces)==len({tuple(e['qo']) for e in pieces})==expected,(k,label)
    print('DC9 WING ROOT',k,count,'rays',flush=True)


def check_glass(k,m,body):
    """Check each separate window, not just for skin intersections.
    A glass can be in front of the shell but folded into another pane.
    """
    frames=[]
    names=('Front windshield','Sliding side window','Aft quarter window','Eyebrow pane')
    for e in m['parts']['windshield']+m['parts']['cockpit']:
        label=e['name'].split('.')[0]
        if not any(label in (n,n+' frame',n+' seal') for n in names):continue
        v,f=geometry([e])
        obj=tree(v,f)
        assert not body.overlap(obj),(k,'cockpit striking shell',e['name'])
        if not label.endswith(' frame'):continue
        # 0.003 model units is about one centimetre at 707/727 scale.
        for other,tag in frames:
            assert not obj.overlap(other),(k,'crossing frames',e['name'],tag)
            assert min(other.find_nearest(p)[3] for p in v)>.003,(k,'post gap',e['name'],tag)
        frames.append((obj,e['name']))
    assert len(frames)==(8 if k.startswith(('dc9','md8','md90')) else 10),(k,'frame count',len(frames))


def check_dc10_glass(k, m, body):
    cabin = m['parts']['fuselage']
    cockpit = m['parts']['windshield'] + m['parts']['cockpit']
    window = [e for e in cabin if e['name'].startswith('Cabin window')]
    panes = [e for e in cockpit if e['name'].startswith(
        ('Front windshield', 'Sliding side window', 'Aft quarter window', 'Rear side glass'))]
    bands = [e for group in [cabin] + [s['e'] for s in m['surfaces']]
             for e in group if e['name'].startswith('Cheatline')]
    assert len(window) == (220 if k == 'dc1010' else 216)
    assert len(panes) == 16 and len(bands) == 54
    frames = []
    for e in window + panes + bands:
        obj = tree(*geometry([e]))
        assert not body.overlap(obj), (k, 'skin', e['name'])
        if e['name'].split('.')[0].endswith(('rim', 'seal')):
            for other, name in frames:
                assert not obj.overlap(other), (k, 'frame overlap', e['name'], name)
            frames.append((obj, e['name']))
    assert len(frames) == len(window)//2 + 8
    all_meshes = [e for group in [*m['parts'].values(), *(s['e'] for s in m['surfaces'])] for e in group]
    def layer(*prefix):
        meshes = [e for e in all_meshes if e['name'].startswith(prefix)]
        assert meshes, (k, prefix)
        return tree(*geometry(meshes))
    assert not layer('Cheatline').overlap(layer('Porthole', 'Door outline', 'Front windshield',
        'Rear side glass', 'Sliding side', 'Aft quarter', 'Pull handle', 'Cabin window',
        'Exit release', 'Door skin', 'Entry skin')), (k, 'stripe clipping')
    assert not layer('Radome').overlap(layer('Front windshield', 'Sliding side', 'Aft quarter',
        'Rear side glass')), (k, 'radome seam')
    assert not layer('Fin duct').overlap(body), (k, 'tail inlet inside fuselage')
    assert not layer('Porthole', 'Door outline', 'Hold latch', 'Pull handle').overlap(
        layer('Door skin', 'Entry skin', 'Entry seal', 'Door seal')), (k, 'door furniture')
    print(k, 'cabin windows', len(window)//2, 'cockpit panes', len(panes)//2, 'bands', len(bands))


def check_skin(k):
    m=json.loads((ROOT/(k+'.json')).read_bytes())
    hull=m['parts']['fuselage']
    shells=[e for e in hull if e['name'].startswith('Pressure shell')]
    assert len(shells)==1,k
    tri=k.startswith('b72')
    short=k in ('b721','b721c','b721qc','b722f')
    doors=2 if short or k.startswith(('dc9','md8','md90')) else 4
    freight=k in ('b721c','b721qc','b703c','b722f')
    # 3 lower hold doors + 2 gear wells, or 2 doors + 2 wells + 727 stairs.
    md=k.startswith(('md8','md90'))
    if md:doors=2 if k=='md87' else 3
    dc10 = k in ('dc1010','dc1040')
    # On the -40 the central and wing gear cutouts share one opening.
    expected=13 if dc10 else doors+5+int(freight)+int(md)
    worst=1
    for strip in shells:
        v,f=geometry([strip])
        a,b,c=v[f].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        length=np.linalg.norm(normals,axis=1)
        assert length.min()>0,(k,strip['name'],'collapsed triangles')
        normals/=length[:,None]
        edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
        openings=aperture_count(edges)
        assert openings==expected,(k,openings,expected)
        i,j=edges.T
        code=np.minimum(i,j).astype(np.int64)*len(v)+np.maximum(i,j)
        order=code.argsort()
        rows=np.flatnonzero(np.diff(code[order])==0)
        p,q=order[rows],order[rows+1]
        assert np.all(i[p]==j[q]),(k,strip['name'],'inconsistent winding')
        dots=(normals[p%len(f)]*normals[q%len(f)]).sum(axis=1)
        if len(dots):worst=min(worst,dots.min())
    assert worst>0,(k,'fold',worst)
    body=tree(*geometry(shells))
    if dc10:
        check_dc10_glass(k,m,body)
        print(k,'openings',openings,'lowest cosine',round(float(worst),3))
        return True
    check_glass(k,m,body)
    fixed=shells+[e for e in hull if e['name'].startswith(('Exit edge','Door jamb','Deck jamb','Deck sill','Window belt'))]
    fixed.extend(e for s in m['surfaces'] for e in s['e'] if e['name'].startswith('Window belt'))
    wing=m['parts']['wing']
    spar=tree(*geometry([e for e in wing if e['name'].startswith(
        ('Wing torsion box','Rear spar','Root trailing','Root nose','Fixed leading edge'))]))
    for e in wing:
        if e['name'].startswith(('Walk boundary','Tank break','Escape arrow')):
            assert not spar.overlap(tree(*geometry([e]))),(k,'wing paint',e['name'])
    for group in m['parts'].values():
        for e in group:
            if e['name'].startswith(('Lift','Window belt','Cabin window','Loading header','Liner frame','Side rail','Threshold light')):
                assert not body.overlap(tree(*geometry([e]))),(k,'skin strike',e['name'])
    moving_trim=[s for s in m['surfaces'] if s['channel']=='cargo_main' or
                 (s['channel']=='cabin_doors' and s.get('parent'))]
    assert len(moving_trim)==doors+int(freight),(k,len(moving_trim))
    # Match the two ends of each stripe to adjacent fixed ribbons in
    # station and elevation. A layer can follow a door yet still be offset.
    ribbons=[]
    for e in hull:
        if not e['name'].startswith('Window belt'):continue
        pts,_=geometry([e])
        ribbons.append((np.sign(pts[:,2].mean()),pts[:,0].min(),pts[:,0].max(),
                        pts[:,1].min(),pts[:,1].max()))
    for s in moving_trim:
        bands=[e for e in s['e'] if e['name'].startswith('Window belt')]
        assert len(bands)==(3 if k=='b722f' or md else 4),(k,s['id'],len(bands))
        for e in bands:
            pts,faces=geometry([e])
            assert not body.overlap(tree(pts,faces)),(k,'door stripe',s['id'])
            side=np.sign(pts[:,2].mean())
            bottom,top=pts[:,1].min(),pts[:,1].max()
            for x in (pts[:,0].min(),pts[:,0].max()):
                assert any(side==sign and min(abs(x-a),abs(x-b))<.021 and
                           max(abs(lo-bottom),abs(hi-top))<.0002
                           for sign,a,b,lo,hi in ribbons),(k,'stripe break',s['id'],e['name'])
    cowls=[s for s in m['surfaces'] if s['id'].startswith('fan_cowl_')]
    assert len(cowls)==(4 if tri or k.startswith(('dc9','md8','md90')) else 8),k
    for s in cowls:
        assert sum(e['name'].startswith('Cowl stencil') for e in s['e'])==3,(k,s['id'])
    skin=tree(*geometry(fixed))
    panes=[e for e in hull if e['name'].startswith('Cabin window pane')]
    assert bool(panes)==(k!='b722f'),k
    moving=[s for s in m['surfaces'] if s['channel']=='cargo_main']
    assert len(moving)==int(k in ('b721c','b721qc','b703c','b722f')),k
    exits=[e for e in hull if e['name'].startswith('Exit edge')]
    assert len(exits)==(0 if k=='b722f' else 6 if k=='b703c' else 2 if k in ('dc91','dc92') else 4),k
    if k.startswith(('dc9','md8','md90')):
        check_dc9_root(k,m)
        assert len(panes)==2*dict(dc91=26,dc92=26,dc9=33,dc94=37,dc95=41,md81=49,md80=49,md83=49,md87=36,md88=49,md90=52)[k]
        assert any(s['channel']=='slats' for s in m['surfaces'])==(k!='dc91')
        assert sum(e['name'].startswith('Nose strake') for e in hull)==(2 if k=='dc95' or md else 0)
    def centre(e):
        v,_=geometry([e])
        return (v.min(axis=0)+v.max(axis=0))/2
    centres=list(map(centre,panes))
    for e in exits:
        x,_,z=centre(e)
        offset=min(abs(a-x) for a,_,side in centres if side*z>0)
        assert offset<.0005,(k,'exit off centre',offset)
    windows=[]
    for s in moving:
        leaf=[e for e in s['e'] if e['name'].startswith('Deck leaf')]
        assert len(leaf)==2
        # Interior and exterior glass on the same upper hinge.
        ports=[e for e in s['e'] if e['name'].startswith('Deck window pane')]
        assert len(ports)==(0 if k=='b722f' else 12)
        windows.extend(ports[::2])
        # Exclude the moving door's own decorative bands when testing its shell.
        surround=tree(*geometry([e for e in fixed if not any(e is p for p in s['e'])]))
        v,f=geometry(leaf)
        for step in range(101):
            r=Matrix.Rotation(s['angle']*step/100,3,Vector(s['ax']))
            moved=(v-s['pv'])@np.array(r).T+s['pv']
            assert not surround.overlap(tree(moved,f)),(k,s['id'],step)
    clipped=[]
    for e in panes+windows:
        v,f=geometry([e])
        side=1 if v[:,2].mean()>0 else -1
        for x,y,z in np.vstack((v,v[f].mean(axis=1))):
            if skin.ray_cast((x,y,z+side*1e-5),(0,0,side))[0] is not None:
                clipped.append((e['name'],round(float(x),4)))
                break
    print(k,'holes',openings,'exits',len(exits),'shells',len(shells),'lowest cosine',round(float(worst),3),
          'windows',len(panes)+len(windows),'clipped',clipped,flush=True)
    return not clipped

if __name__=='__main__':
    keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else KEYS
    assert all([check_skin(k) for k in keys])
