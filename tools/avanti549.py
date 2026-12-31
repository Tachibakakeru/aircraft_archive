"""P.180 Avanti EVO pusher propellers. EASA.A.059 §6.2, ground demonstration."""
import math
from pathlib import Path
import json
import numpy as np
from detail_an225 import pack
import executive_interiors  # register seat and instrument colours

ROOT=Path(__file__).resolve().parents[1]
SIDE=(-1,1)


def blade(j,side,lo,hi,mat):
    # Section at 30 inches is our pitch datum. Sweep and airfoil are illustrative.
    u=np.array(j['ax'])
    v=np.cross([1.,0,0],u)
    scale=12/14.41
    pts=[]
    faces=[]
    n=20
    for i,r in enumerate(np.linspace(lo,hi,17)):
        st=r/1.0985
        pitch=math.radians(14+30*(.762-r))
        half=np.interp(st,[0,.17,.28,.67,.88,.97,1],[.034,.044,.093,.102,.077,.042,.012])
        for p in range(n):
            theta=2*math.pi*p/n
            dz=half*math.cos(theta)
            dx=(.021-.016*st)*math.sin(theta)
            axial=dx*math.cos(pitch)+dz*math.sin(pitch)
            chord=-side*(dz*math.cos(pitch)-dx*math.sin(pitch)-.106*st**4)
            # Keep the whole swept tip (including rake and section thickness)
            # inside the permitted radius at every blade pitch.
            radial=math.sqrt(r*r-(chord*chord+axial*axial)*st*st)
            pts.append(np.array(j['pv'])+scale*(u*radial+v*chord+[axial,0,0]))
            if i:
                a=(i-1)*n+p
                b=(i-1)*n+(p+1)%n
                faces.extend([[a,b,b+n],[a,b+n,a+n]])
    for i in range(1,n-1):
        faces.extend([[0,i+1,i],[16*n,16*n+i,16*n+i+1]])
    p=np.asarray(pts)
    f=np.array(faces)
    a,b,c=p[f].transpose(1,0,2)
    if (np.cross(a,b)*c).sum()<0:f=f[:,::-1]
    return pack('Scimitar' if mat=='ink' else 'Tip band',mat,p*7,f)


def install(m):
    m['meta'].update(betaProp=True,revision=549)
    if not any(c['id']=='reverse' for c in m['controls']):
        m['controls'].append(dict(id='reverse',min=0,max=1,step=.01,
            label=dict(zh='反槳',en='Reverse pitch',ja='リバースピッチ')))
    out=[]
    for j in m['surfaces']:
        if j['id'].startswith('beta-pusher'):continue
        if j['id'] in ('pusher1','pusher-1'):
            j['ax']=[1 if j['pv'][2]<0 else -1,0,0]
        if j.get('channel')=='pitch':
            side=1 if j['pv'][2]>0 else -1
            parent='pusher'+str(side)
            name='beta-'+j['id']
            out.append(dict(id=name,channel='reverse',part='engine',parent=parent,
                pv=j['pv'],ax=j['ax'],angle=side*math.radians(22),e=[]))
            j.update(parent=name,angle=-side*math.radians(87.6-14),
                e=[blade(j,side,.105,1.03,'ink'),blade(j,side,1.03005,1.0975,'ivory')])
        out.append(j)
    assert sum(j.get('channel')=='reverse' for j in out)==10
    m['surfaces']=out


if __name__=='__main__':
    path=ROOT/'models/p180.json'
    model=json.loads(path.read_bytes())
    install(model)
    path.write_bytes(json.dumps(model,separators=(',',':')).encode())
