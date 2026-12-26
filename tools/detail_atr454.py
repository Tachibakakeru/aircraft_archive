"""Final ATR 72 and 72F fit pass. Apply after ground openings and powerplant."""
from build_atr42 import ROOT,finish_hold,np,b64encode,b64decode,json
from build_atr72 import entry,quad
from packed_geometry import prune_quantized_faces
L=27.166
S=12/L

def detail(k):
    path=ROOT/f'models/{k}.json'
    m=json.loads(path.read_bytes())
    if m['meta'].get('atrDetail454'):return
    for r in m['surfaces']:
        # Keep the rear leaves outside the taxi lights until the nose
        # leg clears the opening. Retain the donor's closure sequence.
        if r['id'] in ('ngeardr.lr','ngeardr.rr'):
            r['angle']=float(np.copysign(np.deg2rad(89),r['angle']))

        if r['id'].startswith('ngeardr.') and not m['meta'].get('atrDetail454'):
            r['pv'][1]-=.038*S
    seals=[]
    for g in list(m['parts'].values())+[a['e'] for a in m['surfaces']]:
        for e in g:
            pts=(np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'])
            # The donor cutter leaves coincident edges in the flap cove.
            # Keep the trailing edge fixed and trim the buried leading lip.
            name=e.get('name','')
            if name in ('lgeardoor','rgeardoor'):
                for sign in [-1,1]:
                    rim=pts[sign*pts[:,0]>sign*pts[:,0].mean()]/S
                    rim=rim[abs(rim[:,2]).argsort()]
                    # Recess a compliant seal behind the running gap, spanning
                    # the complete section of each main wheel blister.
                    gasket=np.array([0,.012,0.011*np.sign(-rim[0,2])])
                    rows=[p+gasket for p in rim]
                    lip=np.array([-sign*.027,0,0])
                    surface=[quad(a,b,b+lip,a+lip) for a,b in zip(rows,rows[1:])]
                    seals.append(entry(name+' gasket',np.vstack(surface),None,[.12,.146,.164,1],lambda v:v*S))
                pts[:,0]=pts[:,0].mean()+(pts[:,0]-pts[:,0].mean())*.993
            if name.startswith('fuselage/ngeardr.'):
                pts[:,1]-=.038*S
                # Separate the nose bay leaves at their longitudinal and
                # transverse joints. The donor has overlapping end faces.
                front=name.split('.')[1][1]=='f'
                pts[:,0]+=S*(.004 if front else -.004)
                side=np.sign(pts[:,2].mean())
                pts[:,2]=side*np.maximum(pts[:,2]*side,.002*S)
                if front:
                    # Close the triangular gap outboard of the narrower rear leaf.
                    pts[:,0]-=.0057*S*np.clip((abs(pts[:,2])/S-.235)/.043,0,1)*np.clip((12.3-pts[:,0]/S)/.11,0,1)
            if '/flap.inner' in name or '/flap.outer' in name:
                pts[:,0]=(pts[:,0]+(.333-(L-22.67)/2+1.99)*S)*.86-(.333-(L-22.67)/2+1.99)*S
                mid=pts[:,2].mean()
                pts[:,2]=mid+.986*(pts[:,2]-mid)
            # Preserve circular rolling radii despite differing tyre tessellation.
            if name.endswith('.wheels'):
                axis=next(r['pv'] for r in m['surfaces'] if r['e'] is g)
                delta=pts[:,:2]-axis[:2]
                delta[:,0]*=np.ptp(pts[:,1])/np.ptp(pts[:,0])
                pts[:,:2]=axis[:2]+delta
            low=pts.min(0)
            step=np.maximum(1e-8,np.ptp(pts,axis=0))/65535
            packed=np.rint((pts-low)/step).astype('<u2')
            idx=np.frombuffer(b64decode(e['i']),'<u%d'%e['iw']).reshape(-1,3)
            a,b,c=(packed*step)[idx.T]
            idx=idx[np.linalg.norm(np.cross(b-a,c-a),axis=1)>=1e-11]
            assert len(idx)
            e.update(q=b64encode(packed).decode(),qs=step.tolist(),qo=low.tolist(),i=b64encode(idx).decode())
            if 'slide' in e:e['slide']=(np.array(e['slide'])*BASE/L).tolist()
    # Mirrored wing stations in the donor use opposite diagonals across
    # the cove. Match triangulation while retaining the starboard UV layout.
    skins={e['name']:e for e in m['parts']['wing']}
    left,right=skins['wing.inner0/wing'],skins['wing.inner1/wing']
    u,v=[np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'] for e in (left,right)]
    dist=np.linalg.norm(u[:,None,:]*[1,1,-1]-v,axis=2)
    mates=dist.argmin(axis=1)
    assert len(set(mates))==len(u)==len(v) and dist.min(axis=1).max()<.0001
    faces=np.frombuffer(b64decode(left['i']),'<u%d'%left['iw']).reshape(-1,3)
    right['i']=b64encode(mates[faces[:,::-1]].astype('<u%d'%right['iw']).tobytes()).decode()
    m['parts']['gear'].extend(seals)
    finish_hold(m,L,S,k=='atr72f')
    m['meta']['atrDetail454']=True
    path.write_text(json.dumps(m,separators=(',',':')),encoding='utf8')
    prune_quantized_faces(path)

if __name__=='__main__':
    for k in ('atr72','atr72f'):detail(k)
