"""Build the ATR 42 family from the detailed GPL-3.0 42 shell, before cabin fitting.
Uses a clean, already enhanced 42 (e.g. fbaaced:models/atr42.json).
"""
import json, sys, numpy as np
from math import sin,cos,pi
from base64 import b64encode,b64decode
from pathlib import Path
from copy import deepcopy
root=Path(__file__).resolve().parents[1]
types=dict(atr422=('200','PW120'),atr423=('300','PW120'),atr4232=('320','PW121'),
           atr424=('400','PW121A'),atr42=('500','PW127E'),atr426=('600','PW127M'))
scale=12/22.67

def mesh(name,verts,tris,rgb):
    p=np.array(verts)
    origin=p.min(0)
    size=np.maximum(np.ptp(p,axis=0)/65535,1e-11)
    enc=lambda v:b64encode(np.asarray(v,dtype='<u2').tobytes()).decode()
    return dict(name=name,t=0,c=[*rgb,1],qo=origin.tolist(),qs=size.tolist(),
                q=enc(np.rint((p-origin)/size)),i=enc(tris),iw=2)

# Twisted elliptical airfoil stations. Approximate contour, not a propeller drawing.
def blade(side,j,center):
    a=(j+.32)*pi/2
    r=np.array([0,cos(a),sin(a)])
    t=np.array([0,-sin(a),cos(a)])
    x=np.array([1,0,0])
    def panel(name,stations,col):
        vertices=[];faces=[];n=24
        for i,(d,width,thick,pitch,rake) in enumerate(stations):
            b=np.deg2rad(pitch)
            for h in range(n):
                u=h*2*pi/n
                offset=r*d+t*rake+(cos(b)*t+sin(b)*x)*width*cos(u)+(cos(b)*x-sin(b)*t)*thick*sin(u)
                vertices.append(center+scale*offset)
                if i:
                    v=i*n+h; w=i*n+(h+1)%n
                    faces.extend([(v-n,w-n,w),(v-n,w,v)])
        a=len(vertices)-n
        for h in range(1,n-1):
            faces.extend([(0,h+1,h),(a,a+h,a+h+1)])
        return mesh(name,vertices,faces,col)
    start=(1.85,.103,.012,16,-.009)
    shank=[(.22,.07,.07,48,0),(.348,.085,.069,46,0),(.48,.112,.054,41,.011),
           (.81,.138,.037,32,.018),(1.32,.135,.023,24,.014),(1.66,.12,.017,19,.004),start]
    return dict(id=side+str(j+1)+'-pitch',channel='pitch',part='engine',pv=(center+r*.262*scale).tolist(),
        ax=(-r).tolist(),angle=-65*pi/180,parent=side,
        e=[panel('14SF airfoil',shank,(.063,.077,.094)),
           panel('14SF high visibility tip',[start,(1.951,.093,.011,15,-.017),(1.974,.067,.009,15,-.022),(1.98,.04,.008,15,-.023)],(.89,.88,.82))])

def skin_sampler(entries):
    # Project the trim onto the actual faces, including the tapered aft barrel.
    triangles=[]
    for e in entries:
        v=(np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'])/scale
        i=np.frombuffer(b64decode(e['i']),'<u'+str(e['iw'])).reshape(-1,3)
        triangles.extend(v[i])
    a,b,c=np.array(triangles).transpose(1,0,2)
    u,v=b-a,c-a
    area=u[:,0]*v[:,1]-v[:,0]*u[:,1]
    keep=abs(area)>1e-9
    a,u,v,area=[s[keep] for s in (a,u,v,area)]
    def sample(x,y,side):
        dx=x-a[:,0];dy=y-a[:,1]
        t=(dx*v[:,1]-dy*v[:,0])/area
        r=(dy*u[:,0]-dx*u[:,1])/area
        hit=(t>=-1e-5)&(r>=-1e-5)&(t+r<=1.00001)
        if not hit.any():return 0.
        return (side*(a[hit,2]+t[hit]*u[hit,2]+r[hit]*v[hit,2])).max()
    return sample

def cabin_glazing(m):
    # The donor's painted ATR 72 windows do not survive shortening the barrel.
    body=m['parts']['fuselage']
    shell=[e for e in body if e['t'] and e['name']!='fuselage/bellyfairing']
    # The ATR 72 donor has shallow dimples at its old window pitch. Recover
    # the envelope from several intact stations before laying out shorter rows.
    sample=skin_sampler(shell)
    heights=np.linspace(2.23,2.79,64)
    def taper(x):
        return .00094*x + np.interp(x,[-3.75,-3.38,-3.18,-2.94],[-.095,-.071,-.045,0])
    profile=[max(sample(x,y,1)-taper(x) for x in (-1.32,-.2,.9,1.93,3.28,4.12)) for y in heights]
    def envelope(x,y):
        return np.interp(y,heights,profile)+taper(x)
    for e in shell:
        q=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3).copy()
        x,y,z=((q*e['qs']+e['qo'])/scale).T
        r=envelope(x,y)
        fade=np.clip(np.minimum(y-2.23,2.79-y)/.05,0,1)
        band=(x>-3.76)&(x<np.where(z>0,6.05,4.99))&(abs(r-abs(z))<.038)&(fade>0)
        z[band]+=np.sign(z[band])*(r[band]-abs(z[band]))*fade[band]
        q[:,2]=np.rint((z*scale-e['qo'][2])/e['qs'][2]).clip(0,65535)
        e['q']=b64encode(q.tobytes()).decode()
    z_at=skin_sampler(shell)
    for e in shell + [e for s in m['surfaces'] if s['id'] in ('cargo-door','airstair','access-service') for e in s['e'] if e['t']]:
        e.update(t=0,c=[.91,.946,.98,1])
        e.pop('u',None)
    for side in (-1,1):
        def panel(name,x,y,rx,ry,n,color,offset,border=0):
            # Horizontal strips follow convex skin while the perimeter rail
            # seats the glass inside its seal. Coordinates in metres.
            def point(dx,dy):
                h=z_at(x+dx,y+dy,side)
                if name.startswith("Cabin window"):
                    h=max(h,envelope(x+dx,y+dy))
                assert 0.85<h<1.51,(side,x+dx,y+dy,h)
                return np.array([x+dx,y+dy,side*(h+offset)])*scale
            vs=[];fs=[]
            # Sample by angle to retain the top/bottom shoulder curvature.
            def curve(t):return np.sign(t)*abs(t)**(2/n)
            divisions=6 if x<-2.2 else 1
            for j in range(41):
                a=(j-20)*pi/40
                dx=curve(cos(a))*rx
                dy=curve(sin(a))*ry
                # Alternate left / right boundary vertices across the pane.
                if j in (0,40):dx=0
                if border:
                    vs.extend([point(-dx,dy),point(dx,dy)])
                    for sign in (-1,1):
                        vs.append(point(sign*dx*(1-border/rx),dy*(1-border/ry)))
                else:
                    vs.extend(point(dx*(2*t/divisions-1),dy) for t in range(divisions+1))
                if j:
                    idx=len(vs)
                    if border:
                        for p in (idx-4,idx-3):
                            fs.extend([(p-4,p-2,p),(p-2,p+2,p)])
                    else:
                        for t in range(divisions):
                            p=idx-divisions-1+t
                            a=p-divisions-1
                            if j>1:fs.append((a,a+1,p))
                            if j<40:fs.append((a+1,p+1,p))
            if side<0:fs=[(a,c,b) for a,b,c in fs]
            if border:fs[2::4]=[(a,c,b) for a,b,c in fs[2::4]];fs[3::4]=[(a,c,b) for a,b,c in fs[3::4]]
            body.append(mesh(name,vs,fs,color))
        # Representative passenger layout. Port forward freight door displaces
        # two stations. Operator options include blanked panes.
        for i in range(2 if side<0 else 0,18):
            x=5.82-.545*i
            panel('Cabin window seal',x,2.50,.145,.192,3.1,(.12,.163,.204),.011,.018)
            panel('Cabin window pane',x,2.50,.128,.176,3.1,(.059,.113,.164),.0115)
        panel('Forward escape hatch seam',4.73 if side<0 else 5.275,2.436,.237,.501,6,(.24,.31,.38),.009,.012)

def tail_hinges(m):
    # Cover the two actuator cutouts left open on the imported rudder.
    # Height, chordwise leading edge relative to the yaw axis, half thickness.
    rudder=next(s for s in m['surfaces'] if s['id']=='rudder')
    x0,y0,_=np.asarray(rudder['pv'])/scale
    slope=rudder['ax'][0]/rudder['ax'][1]
    for stations in (
        [(3.858,-.060,.044),(3.938,-.025,.066),(4.022,.005,.071),(4.115,-.018,.071),
         (4.216,-.068,.065),(4.28,-.081,.06),(4.345,-.07,.042)],
        [(6.55,-.026,.036),(6.621,-.026,.046),(6.741,-.071,.047),
         (6.83,-.116,.043),(6.89,-.148,.025)]):
        n=24
        vs=[];fs=[]
        for i,(y,dx,half) in enumerate(stations):
            for j in range(n):
                t=2*pi*j/n
                def profile(c):return np.sign(c)*abs(c)**.38
                x=x0+slope*(y-y0)+dx-(.425+dx)*.5*(1-profile(cos(t)))
                vs.append(np.array([x,y,half*profile(sin(t))])*scale)
                if i:
                    a=i*n+j;b=i*n+(j+1)%n
                    fs.extend([(a-n,a,b),(a-n,b,b-n)])
        a=len(vs)-n
        for j in range(1,n-1):fs.extend([(0,j,j+1),(a,a+j+1,a+j)])
        rudder['e'].append(mesh('Rudder hinge shroud',vs,fs,(.48,.57,.67)))

def build(k,m):
    series,engine=types[k];early=int(series)<400
    for field in ['equipmentViews','cabinSection']:m['meta'].pop(field,None)
    m['meta'].update(model=k,betaProp=True,propellerBlades=4 if early else 6,
        source='FlightGear ATR72 (GPL-3.0) / SKY ARCHIVE ATR 42-'+series+' / '+engine)
    for a in m['parts'].values():a[:]=[e for e in a if not e['name'].startswith('Lift')]
    m['controls']=[c for c in m['controls'] if c['id'] not in ('tray','overhead_bin','reverse')]
    m['controls'].append(dict(id='reverse',min=0,max=1,step=.01,label=dict(zh='反槳',en='Reverse pitch',ja='リバースピッチ')))
    out=[]
    def pitch(j):
        key='beta-'+j['id']
        out.append(dict(id=key,channel='reverse',part='engine',parent=j['parent'],ax=j['ax'],pv=j['pv'],angle=pi/6,e=[]))
        j['parent']=key
        out.append(j)
    for s in m['surfaces']:
        if s['id'].startswith(('lift_','beta-')):continue
        if s['channel']=='pitch':
            if not early:
                s['parent']=s['id'][:5]
                pitch(s)
        else:
            out.append(s)
            if early and s['id'] in ('lprop','rprop'):
                for i in range(4):pitch(blade(s['id'],i,np.array(s['pv'])))
    m['surfaces']=out
    (root/'models'/f'{k}.json').write_bytes(json.dumps(m,separators=(',',':')).encode())

if __name__=='__main__':
    source=json.loads(Path(sys.argv[1]).read_bytes())
    assert source['meta']['propellerBlades']==6
    cabin_glazing(source)
    tail_hinges(source)
    # Outward-swept main gear leaves. Set the deployed silhouette against
    # the front-view reference, retaining the seated zero-angle position.
    for s in source['surfaces']:
        if s['id'] in ('lgeardoor','rgeardoor'):
            s['angle']=float(np.copysign(np.deg2rad(130),s['angle']))
    for key in sys.argv[2:] or types:build(key,deepcopy(source))
