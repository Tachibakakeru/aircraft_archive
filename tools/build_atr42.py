"""ATR 42-600. Derived from the project's GPL-3.0 FlightGear ATR 72-600.
Keep door and engine stations rigid. Remove barrel length only in the
straight cabin sections. Span reduction is outboard of the nacelle."""
from pathlib import Path
from base64 import b64decode,b64encode
import json
import numpy as np
from build_atr72 import entry,quad,ROOT

L=22.67
S=12/L
BASE=27.166
FWD=10.77-8.78

def transform(v):
    p=np.asarray(v,dtype=float)*BASE/12
    x=BASE/2-p[...,0]
    station=x-np.interp(x,[6.315,8.495,15.754,19.07],[0,FWD,FWD,BASE-L])
    p[...,0]=L/2-station
    z=p[...,2]
    p[...,2]=np.sign(z)*np.interp(abs(z),[0,5.41,13.525],[0,5.41,12.285])
    p[...,1]-=np.clip((p[...,1]-4.8)/2.85,0,1)*.06
    return p*S

def build():
    m=json.loads((ROOT/'models/atr72.json').read_bytes())
    m['meta'].update(model='atr42',source='FlightGear ATR72 (GPL-3.0) / SKY ARCHIVE ATR 42-600 / PW127M',
                     viewExtent=7.13,propellerBlades=6)
    m['meta']['wheelRadius']*=BASE/L
    for r in m['surfaces']:
        # Keep the rear leaves outside the taxi lights until the nose
        # leg clears the opening. Retain the donor's closure sequence.
        if r['id'] in ('ngeardr.lr','ngeardr.rr'):
            r['angle']=float(np.copysign(np.deg2rad(89),r['angle']))
        r['pv']=transform(r['pv']).tolist()
        if r['id'].startswith('ngeardr.') and not m['meta'].get('atrDetail454'):
            r['pv'][1]-=.038*S
        if 'travel' in r:r['travel']=(np.array(r['travel'])*BASE/L).tolist()
    for g in list(m['parts'].values())+[a['e'] for a in m['surfaces']]:
        for e in g:
            pts=transform(np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'])
            # The donor cutter leaves coincident edges in the flap cove.
            # Keep the trailing edge fixed and trim the buried leading lip.
            name='' if m['meta'].get('atrDetail454') else e.get('name','')
            if name in ('lgeardoor','rgeardoor'):
                pts[:,0]=pts[:,0].mean()+(pts[:,0]-pts[:,0].mean())*.993
            if name.endswith('gear fixed keel'):
                pts[:,2]*=.973
            if name.startswith('fuselage/ngeardr.'):
                pts[:,1]-=.038*S
                # Separate the nose bay leaves at their longitudinal and
                # transverse joints. The donor has overlapping end faces.
                front=name.split('.')[1][1]=='f'
                pts[:,0]+=S*(.004 if front else -.004)
                side=np.sign(pts[:,2].mean())
                pts[:,2]=side*np.maximum(pts[:,2]*side,.002*S)
            if '/flap.inner' in name or '/flap.outer' in name:
                pts[:,0]=(pts[:,0]+.333*S)*.86-.333*S
                mid=pts[:,2].mean()
                pts[:,2]=mid+.986*(pts[:,2]-mid)
            if name.startswith('wing.inner') and ('/cylinder' in name or '/engine' in name):
                # Relieve the upper rear of each nacelle above the exhaust.
                x,y,z=pts.T/S
                pts[:,0]+=S*np.maximum(.98-x,0)*np.clip((y-3.25)/.19,0,1)*.94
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
    for k,xyz in m['anchors'].items():m['anchors'][k]=transform(xyz).tolist()
    if not m['meta'].get('atrDetail454'):
        finish_hold(m,L,S)
    (ROOT/'models/atr42.json').write_text(json.dumps(m,separators=(',',':')),'utf8')

def finish_hold(m,L,S,freighter=False):
    # Rails, hold restraints and latches behind the port baggage hatch.
    def add(name,x0,x1,y0,y1,z,color):
        def p(x,y):return (L/2-x,y,z)
        m['parts']['fuselage'].append(entry(name,quad(p(x0,y0),p(x0,y1),p(x1,y1),p(x1,y0)),None,color,lambda v:v*S))
    for t in ([] if freighter else np.linspace(4.04,6.08,12)):
        add('Baggage restraint',t,t+.022,1.62,3.02,-.476,[.55,.61,.66,1])
    for h in ([] if freighter else (1.98,2.34,2.7)):
        add('Hold strap',4.01,6.11,h,h+.019,-.487,[.78,.51,.16,1])
    # Port cargo floor anti-slip runners and two tiedown tracks. The
    # entry is on the left (-Z) and the liner is on the opposite side.
    metal=[.47,.52,.58,1]
    web=[.185,.245,.30,1]
    def fixture(name,faces,color):
        m['parts']['fuselage'].append(entry(name,np.vstack(faces),None,color,lambda v:v*S))
    def post(name,x,y1,y2,z,r,color):
        circle=[(x+r*np.cos(t),z+r*np.sin(t)) for t in np.linspace(0,np.pi*2,25)]
        fixture(name,[quad((a,y1,b),(a,y2,b),(c,y2,d),(c,y1,d))
                      for (a,b),(c,d) in zip(circle,circle[1:])],color)
    # A separate roof below the glare shield stops the view through the
    # nose wheel well into the flight deck. Reinforcing ribs and pipes
    # stay above the retracted tyre envelope (top 1.95 m).
    def bay(name,faces,color):
        faces=[np.asarray(f)+[(L-22.67)/2,0,0,0,0] for f in faces]
        m['parts']['gear'].append(entry(name,np.vstack(faces),None,color,lambda v:v*S))
    def panel(name,x0,x1,z0,z1,h,col):
        bay(name,[quad((x0,h,z0),(x1,h,z0),(x1,h,z1),(x0,h,z1))],col)
    panel('Nose bay ceiling',9.03,10.69,-.366,.366,2.068,web)
    for sign in (-1,1):
        z=.366*sign
        bay('Nose well liner',[quad((9.03,1.105,z),(10.69,1.236,z),
            (10.69,2.068,z),(9.03,2.068,z))],metal)
        for dz in (.195,.248):
            tube=[(2.011+.012*np.cos(t),sign*dz+.012*np.sin(t)) for t in np.linspace(0,np.pi*2,17)]
            bay('Hydraulic tube',[quad((9.06,a,b),(10.66,a,b),(10.66,c,d),(9.06,c,d))
                for (a,b),(c,d) in zip(tube,tube[1:])],metal)
        for x in np.linspace(9.135,10.546,8):
            panel('Bay rib',x,x+.025,0,z,2.033,metal)
            bay('Bay frame',[quad((x,1.24,z*.955),(x+.025,1.24,z*.955),
                (x+.025,2.033,z*.955),(x,2.033,z*.955))],web)
    for x in (9.03,10.69):
        bay('Nose well bulkhead',[quad((x,1.28,-.366),(x,1.28,.366),
            (x,2.068,.366),(x,2.068,-.366))],web)
    for i,x in enumerate([] if freighter else np.linspace(L/2-6.08,L/2-4.04,12)):
        fixture('Hold runner '+str(i),[quad((x-.018,1.551,-.93),(x+.018,1.551,-.93),
                (x+.018,1.551,.17),(x-.018,1.551,.17))],metal)
        for h in (1.96,2.32,2.68):
            fixture('Web buckle',[quad((a,b,-.499),(a+.041,b,-.499),
                    (a+.041,b+.05,-.499),(a,b+.05,-.499))
                    for a,b in [(x-.02,h)]],metal)
    delta=(22.67-L)/2
    for x in (-4.61+delta,-3.97+delta):
        post('Vestibule handhold',x,1.79,3.07,.49,.019,metal)
        for h in (1.79,3.07):
            fixture('Handhold socket',[quad((x-.016,h,.49),(x+.016,h,.49),
                    (x+.016,h,.70),(x-.016,h,.70))],web)
    for x in (-4.555+delta,-4.273+delta):
        for h in (1.73,2.17,2.61):
            fixture('Service locker',[quad((x,h,.677),(x+.25,h,.677),
                    (x+.25,h+.41,.677),(x,h+.41,.677))],metal)
            fixture('Recessed pull',[quad((x+.05,h+.32,.667),(x+.20,h+.32,.667),
                    (x+.20,h+.36,.667),(x+.05,h+.36,.667))],web)

if __name__=='__main__':build()
