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

# Rebuild the shortened pressure barrel. The original ATR 72 had windows
# recessed into the mesh and a double skin on the opposite side of its doors.
# Reusing only the ends preserves the radome, windshield and tail interfaces.
PAINT=(.91,.946,.98)
PORTALS={
    'airstair':(-1,-4.741,-3.841,1.606,3.234,.099),
    'access-service':(1,-5.649,-4.919,1.71,2.99,.088),
    'cargo-door':(-1,5.126,7.395,1.454,3.486,.088),
}

def profile(x):
    # Semi-axes follow the donor's intact transverse sections. Blend the
    # aft reduction into the parallel barrel with a tangent runout.
    d=max(0.,-x-2.54)
    t=d*d/.96 if d<.48 else d-.24
    return (1.424+.0013*x-.131*t, 2.169+.117*t,
            .947-.001*x+.212*t, 3.633-.0015*x-.015*t)

def width(x,y):
    w,c,lo,hi=profile(x)
    return w*max(0.,1-((y-c)/(hi-c if y>c else c-lo))**2)**.5

def build_barrel(m):
    body=m['parts']['fuselage']
    donor=next(e for e in body if e['name']=='fuselage/fuselage')
    v=(np.frombuffer(b64decode(donor['q']),'<u2').reshape(-1,3)*donor['qs']+donor['qo'])/scale
    tri=v[np.frombuffer(b64decode(donor['i']),'<u'+str(donor['iw'])).reshape(-1,3)]
    body[:]=[e for e in body if e is not donor and e['name'] not in
             ('fuselage/cylinder','access-service recess','Vestibule deck','Vestibule side',
              'Baggage hold jamb','Baggage hold header','Baggage hold sill')]
    verts=[];faces=[];index={}
    def put(p):
        key=tuple(round(float(a),6) for a in p)
        if key not in index:
            index[key]=len(verts);verts.append(key)
        return index[key]
    def add(a,b,c):
        if len({a,b,c})==3:faces.append((a,b,c))
    start,end=-6.38,7.91
    # Cut original faces at two complete, uninterrupted rings. Join all
    # resulting edge vertices, not a second, overlapping cylinder.
    edge={start:set(),end:set()}
    for x,f in ((start,-1),(end,1)):
        for t in tri[np.max((tri[:,:,0]-x)*f,axis=1)>=0]:
            ids=[]
            for a,b in zip(t[[2,0,1]],t):
                if (a[0]<x)!=(b[0]<x):
                    j=put(a+(b-a)*((x-a[0])/(b[0]-a[0])))
                    edge[x].add(j);ids.append(j)
                if (b[0]-x)*f>=0:ids.append(put(b))
            for j in range(2,len(ids)):add(ids[0],ids[j-1],ids[j])
    ring={start:set(),end:set()}
    def station(x,y,side,off=0):
        return x,y,side*(width(x,y)+off)
    def axis(knots,step):
        out=[knots[0]]
        for a,b in zip(knots,knots[1:]):
            out.extend(np.linspace(a,b,int(np.ceil((b-a)/step))+1)[1:])
        return out
    def sheet(name,grid,color,sign):
        n=len(grid[0]);fs=[]
        for i in range(len(grid)-1):
            for j in range(n-1):
                h=i*n+j;fs.extend([(h,h+1,h+n),(h+1,h+n+1,h+n)])
        if sign<0:fs=[(a,c,b) for a,b,c in fs]
        return mesh(name,np.array(grid).reshape(-1,3)*scale,fs,color)
    for link in m['surfaces']:
        if link['id'] in ('access-service','access-service-arm'):
            link['pv'][2]-=.159*scale
            if link['id']=='access-service-arm':
                for e in link['e']:e['qo'][2]-=.159*scale
    for side in (-1,1):
        doors=[(key,*p[1:]) for key,p in PORTALS.items() if p[0]==side]
        xs=axis(sorted([-6.12,-3.02,-2.54,.325,1.822,7.66]+[x for _,l,r,*_ in doors for x in (l,r)]),.185)
        # Rows on the cylindrical part use absolute heights. Lift the bottom
        # rows at the upswept tail, keeping door thresholds horizontal.
        ys=axis(sorted([1.65 if side==1 else 1.415,2.043,3.52]+[h for _,_,_,a,b,_ in doors for h in (a,b)]),.038)
        def column(x):
            w,c,lo,hi=profile(x)
            base=max(ys[0],lo+.055)
            mid=[h+(base-ys[0])*max(0,1-(h-ys[0])/(2.043-ys[0])) for h in ys]
            # Force the two end rings to meet at a common crown and keel.
            bottom=np.arcsin((base-c)/(c-lo))
            top=np.arcsin((ys[-1]-c)/(hi-c))
            return ([c+(c-lo)*sin(t) for t in np.linspace(-pi/2,bottom,25)[:-1]]+
                    mid+[c+(hi-c)*sin(t) for t in np.linspace(top,pi/2,15)[1:]])
        # The two halves must share identical longitudinal vertices at the poles.
        coords=[]
        for x in xs:
            col=column(x)
            row=[put((x,h,0) if j in (0,len(col)-1) else station(x,h,side)) for j,h in enumerate(col)]
            coords.append(row)
            if x==xs[0]:ring[start].update(row)
            if x==xs[-1]:ring[end].update(row)
        for i,(u,vv) in enumerate(zip(xs,xs[1:])):
            x=(u+vv)/2
            for j in range(len(coords[i])-1):
                y=-1 if j<24 else (ys[j-24]+ys[j-23])*.5 if j<23+len(ys) else 4
                if .325<x<1.822 and y<2.043:continue
                if any(l<x<r and a<y<b for _,l,r,a,b,_ in doors):continue
                a,b=coords[i][j:j+2];c,d=coords[i+1][j:j+2]
                if side>0:add(a,c,b);add(c,d,b)
                else:add(a,b,c);add(c,b,d)
        for key,l,r,a,b,radius in doors:
            s=next(s for s in m['surfaces'] if s['id']==key)
            s['e']=[]
            # A rounded rectangle in the same developed coordinates as the
            # surrounding pressure skin. The gasket stays with the airframe.
            def section(inset):
                rad=radius-inset
                heights=([a+radius-rad*cos(t) for t in np.linspace(0,pi/2,9)[:-1]]+
                         axis([a+radius,b-radius],.028)+
                         [b-radius+rad*sin(t) for t in np.linspace(0,pi/2,9)[1:]])
                result=[]
                for y in heights:
                    dy=max(0,a+radius-y,y-b+radius)
                    dx=radius-max(0,rad**2-dy**2)**.5
                    result.append([station(x,y,side) for x in np.linspace(l+dx,r-dx,19)])
                return result
            def border(grid):
                row=grid[0]+[p[-1] for p in grid[1:]]+grid[-1][-2::-1]+[p[0] for p in grid[-2::-1]]
                return np.array(row)
            outer=border(section(0))
            rim=border(section(.010))
            door=section(.016)
            # Socket corners fill the space between the square grid and
            # the round shoulder, sharing the edges of the door opening.
            for high in (False,True):
                for right in (False,True):
                    top=b if high else a;endx=r if right else l
                    corner=put(station(endx,top,side))
                    prev=None
                    for t in np.linspace(0,pi/2,9):
                        z=put(station(endx+(1 if not right else -1)*radius*(1-sin(t)),
                                      top+(1 if not high else -1)*radius*(1-cos(t)),side))
                        if prev is not None:
                            if (high==right)==(side>0):add(corner,prev,z)
                            else:add(corner,z,prev)
                        prev=z
            body.append(sheet(key+' gasket',[outer,rim],(.155,.203,.25),side))
            depth=.048 if key!='airstair' else .038
            delta=np.array([0,0,-side*depth])
            inner=np.array(door)+delta
            perimeter=border(door)
            s['e']+= [sheet(key+' curved skin',door,PAINT,side),
                      sheet(key+' lining',inner.tolist(),(.59,.65,.71),-side),
                      sheet(key+' return',[perimeter,perimeter+delta],(.38,.44,.48),side)]
            back=rim.copy()
            back[:,2]={'airstair':.70,'access-service':.17,'cargo-door':.25}[key]
            body.append(sheet(key+' reveal',[rim,back],(.44,.51,.59),side))
            if key=='access-service':
                inside=np.array(door);inside[:,:,2]=.17
                body.append(sheet('Service recess back',inside.tolist(),(.32,.39,.44),side))
            if key=='airstair':
                s['pv']=(np.array([(r+l)/2,a-.010,-1.013])*scale).tolist()
                # A tread is horizontal in the fully deployed position.
                # The stair is widest in the middle of the curved door. Trim
                # the rear stringer to stay behind the inboard skin.
                for y in np.linspace(1.693,3.022,6):
                    xs=np.linspace(l+.067,r-.067,15)
                    anchor=max(-width(x,y) for x in xs)+.056
                    below=.135
                    depth=below/np.tan(pi-s['angle'])
                    def step(h,z):
                        return [(x,y+h,z) for x in xs]
                    rows=[step(0,anchor),step(below,anchor+depth)]
                    s['e'].append(sheet('Airstair tread',rows,(.29,.36,.43),side))
                    s['e'].append(sheet('Stair riser',[step(0,anchor),[(x,y,-width(x,y)+.034) for x in xs]],(.62,.67,.73),side))
                    s['e'].append(sheet('Stair nosing',[rows[-1],step(below+.012,anchor+depth-.01)],(.92,.73,.20),side))
            x=(l+r)/2 if key=='cargo-door' else r-.157
            y=1.747 if key=='cargo-door' else 2.294
            for name,rx,ry,off,color in [('Latch socket',.085,.027,.003,(.18,.23,.28)),
                                        ('Flush pull',.069,.012,.005,(.76,.81,.84))]:
                rows=[[station(x+dx,y+dy,side,off) for dx in (-rx,rx)] for dy in (-ry,0,ry)]
                s['e'].append(sheet(name,rows,color,side))
            if key=='cargo-door':
                s['pv']=(np.array([r,b+.009,-.783])*scale).tolist()
    for x in (start,end):
        def order(ids):
            def angle(i):
                _,y,z=verts[i]
                return np.arctan2(z,y-profile(x)[1])%(2*pi)
            seq=sorted((angle(i),i) for i in ids)
            return [(seq[-1][0]-2*pi,seq[-1][1])]+seq
        left,right=order(edge[x]),order(ring[x])
        if x==end:left,right=right,left
        i=j=0
        while i+1<len(left) or j+1<len(right):
            a,b=left[i][1],right[j][1]
            if j+1==len(right) or (i+1<len(left) and left[i+1][0]<right[j+1][0]):
                i+=1;add(a,left[i][1],b)
            else:
                j+=1;add(a,right[j][1],b)
    body.append(mesh('Pressure shell ATR 42',np.asarray(verts)*scale,faces,PAINT))


def fair_root(e):
    # The donor has folded triangles at both ends of the wing glove.
    # Retain the actual wing mating sections only, including the minor
    # port/starboard difference at the lower leading edge.
    xyz=(np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo'])/scale
    verts=[];faces=[];indices={}
    def stitch(rows,reverse):
        prev=None
        for row in rows:
            col=[]
            for p in row:
                key=tuple(np.round(p,6))
                if key not in indices:
                    indices[key]=len(verts)
                    # End the runout just beneath the outer skin. Continuing
                    # down to a fixed baseline at the narrow ends would put
                    # the fairing inside the overhead bins.
                    x,y,z=p
                    w,cy,_,top=profile(x)
                    r=np.hypot(z/w,(y-cy)/(top-cy))
                    a=max(1.,.985/r)
                    verts.append((x,cy+(y-cy)*a,z*a))
                col.append(indices[key])
            if prev is not None:
                for a,b,c,d in zip(prev,prev[1:],col,col[1:]):
                    for face in [(a,b,c),(c,b,d)]:
                        if len(set(face))==3:faces.append(face[::-1] if reverse else face)
            prev=col
    for sign in (-1,1):
        edge=np.unique(xyz[sign*xyz[:,2]>1.54],axis=0)
        assert len(edge)==21
        edge=edge[edge[:,0].argsort()]
        pairs=[(edge[0],edge[0])]
        for a,b in edge[1:].reshape(-1,2,3):
            pairs.append((a,b) if a[1]>b[1] else (b,a))
        # Sections away from the airfoil fade into the pressure shell.
        # Each row holds the crown and the two lips of the wing interface.
        top=[];bottom=[]
        def section(cx,cy,upper,lower,fade=1.):
            ux,uy,uz=upper
            lx,ly,lz=lower
            top.append([(cx+(ux-cx)*t,cy+(uy-cy)*t**2,uz*t)
                        for t in np.linspace(0,1,25)])
            bottom.append([(lx,ly+(2.847-ly)*t,
                lz+(sign*(1.142*fade+.78*(1-fade))-lz)*(.68*t+.32*t*t))
                for t in np.linspace(0,1,17)])
        def runout(x,h,z,y,w):
            q=(x,y,sign*z)
            section(x,h,q,q,w)
        runout(-1.83,3.48,.83,3.072,0)
        runout(-1.61,3.53,1.072,3.161,.21)
        runout(-1.32,3.56,1.239,3.277,.48)
        runout(-1.01,3.589,1.394,3.409,.75)
        runout(-.69,3.613,1.501,3.511,.93)
        runout(-.48,3.63,1.543,3.57,.99)
        for hi,lo in pairs:
            section(round(hi[0],5),round(hi[1],5)+.022,hi,lo)
        runout(2.377,3.678,1.55,3.623,1)
        runout(2.472,3.655,1.519,3.554,.98)
        runout(2.698,3.624,1.442,3.455,.86)
        runout(2.957,3.572,1.303,3.357,.61)
        runout(3.192,3.506,1.166,3.256,.35)
        runout(3.377,3.439,1.012,3.148,.15)
        runout(3.509,3.359,.804,3.052,0)
        stitch(top,sign<0)
        stitch(bottom,sign<0)
        # Close the tiny nose radius where the two boundary rows converge.
        stitch([[pairs[-1][0],pairs[-1][1]],[top[6+len(pairs)][-1]]*2],sign<0)
    return mesh(e['name'],np.asarray(verts)*scale,faces,PAINT)


def cabin_glazing(m):
    body=m['parts']['fuselage']
    build_barrel(m)
    wing=m['parts']['wing']
    for i,e in enumerate(wing):
        if e['name']=='fuselage/wingroot':
            wing[i]=fair_root(e)
    for e in body:
        if e['t'] and e['name']!='fuselage/bellyfairing':
            e.update(t=0,c=[*PAINT,1])
            e.pop('u',None)
    for side in (-1,1):
        def panel(name,x,y,rx,ry,n,color,offset,border=0):
            # Horizontal strips follow convex skin while the perimeter rail
            # seats the glass inside its seal. Coordinates in metres.
            def point(dx,dy):
                h=width(x+dx,y+dy)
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
