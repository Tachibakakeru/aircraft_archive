"""Boeing 737-100..500. Run from project root with python -B tools/civil556_boeing.py.
D6-58325-6 Rev E 2.2 / 2.3. Stations in metres measured aft of nose.
Original art based on the archive's 736 shell and rig. Not maintenance geometry.
"""
import os
from build_civil539 import (Path, M, json, math, np, sys, deepcopy, Rotation, tr, mesh,
    strip, box, oval, joint, bounds, transform, P, I, pack, yaw_equipment, allgroups)
from scipy.interpolate import LinearNDInterpolator
profiles=json.loads(Path(__file__).with_suffix('.json').read_bytes())
steel=[.46,.52,.57]
char=[.026,.035,.046]
seal=[.10,.13,.16]
glass=[.018,.065,.104]
ivory=[.85,.87,.84]
ochre=[.96,.51,.105]
def read(path):return json.loads(path.read_bytes())
def put(path,data):
    tmp=path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf-8')
    tmp.replace(path)
def clean(groups):
    # Quantization may collapse microscopic edges in tool-built fillets.
    for g in groups:
        for e in g:
            p=P(e);t=I(e)
            assert np.isfinite(p).all() and t.max()<len(p)
            a,b,c=p[t.T]
            valid=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-11
            if not valid.all():
                assert valid.any(),e['name']
                pack(e,p,t[valid])
def merge(g,tag,parts,c):
    pos=[];faces=[];n=0
    for e in parts:
        p=P(e);pos.append(p);faces.append(I(e).astype(int)+n);n+=len(p)
    mesh(g,tag,np.vstack(pos),np.vstack(faces),c)

# End stations of the straight engine axis, nosewheel setback, gear wheelbase, wingtip LE.
stations=[
 (9.68,16.28,3.96,10.46,16.97),
 (10.60,17.20,3.96,11.38,17.88),
 (11.00,15.95,4.01,12.45,19.37),
 (12.55,17.50,4.01,14.27,21.18),
 (9.35,14.30,4.09,11.07,18.01)]
def arcstrip(dst,name,rings,col):
    # Never close a partial ring across its chord (would cut through the rotor).
    n=len(rings[0]); a=np.arange(n*(len(rings)-1)).reshape(-1,n)[:,:-1].ravel()
    mesh(dst,name,np.vstack(rings),np.vstack([np.stack([a,a+1,a+n+1],1),np.stack([a,a+n+1,a+n],1)]),col)
def target_motion():
    # In the local deflection plane, +x points forward, +y toward the upper
    # door. A is the aft door fitting, B the forward fitting. Each ground
    # pivot lies on the perpendicular bisector of its fitting's two positions.
    # Link stations are illustrative; solve the loop rather than sliding panels.
    a,b,y,s=.17,.548,.148,.071
    setback=.371
    theta=math.radians(60)
    c,t=math.cos(theta),math.sin(theta)
    def piv(x):
        u,v=c*x-t*y-setback,t*x+c*y-.024
        return np.array([(x+u)/2+((y+v)/2-s)*(v-y)/(u-x),s])
    A=np.array([a,y]);B=np.array([b,y]);P0=piv(a);P1=piv(b)
    dist=np.linalg.norm
    def arg(u):return math.atan2(u[1],u[0])
    def unit(v):return np.array([math.cos(v),math.sin(v)])
    base=arg(B-P1)
    drive=arg(np.array([c*b-t*y-setback,t*b+c*y-.024])-P1)-base
    rows=[]
    for f in np.linspace(0,1,101):
        Q=P1+dist(B-P1)*unit(base+drive*f)
        r=dist(A-P0);d=dist(Q-P0)
        link=arg(Q-P0)+math.acos((r*r+d*d-(b-a)**2)/(2*r*d))
        door=arg(Q-P0-r*unit(link))
        rows.append((float(f),link-arg(A-P0),door-drive*f))
    assert abs(rows[-1][2]+drive-theta)<1e-8
    return (P0,A),(P1,B),drive,rows

def target_reverser(m,side,end,yc,z):
    # Later JT8D installation, viewed along engine axis. Direct the upper
    # plume inboard and the lower outboard. Left and right installations mirror.
    (p0,A),(p1,B),drive,rows=target_motion()
    phi=math.radians(35)*(1 if side=='L' else -1)
    X=np.array([1.,0,0]);V=np.array([0,math.cos(phi),math.sin(phi)])
    W=np.cross(X,V);O=np.array([end,yc,z])
    def pt(x,y,w):return O+x*X+y*V+w*W
    def bar(dst,n,a,b,r,col):
        v=b-a;v=v/np.linalg.norm(v)
        u=np.cross(v,X if abs(v[0])<.9 else W);u/=np.linalg.norm(u)
        w=np.cross(v,u)
        t=np.arange(16)*math.tau/16
        ring=np.outer(np.cos(t),u)+np.outer(np.sin(t),w)
        strip(dst,n,[a+r*ring,b+r*ring],col,True)
    g=m['parts']['engine']
    # Two fixed side beams carry both the drive pin and the idler pin.
    for h in (-1,1):
        edge=[(-.202,0),(-.166,-.067),(-.129,-.076),(.58,-.076),(.64,-.048),
              (.78,0),(.64,.048),(.58,.076),(-.129,.076),(-.166,.067)]
        strip(g,'JT8D fixed hinge beam '+side,
              [[pt(x,y,h*w) for x,y in edge[::h]]for w in (.454,.546,.57)],ivory,True)
        for x in (.18,.35,.52):
            bar(g,'Beam fastener',pt(x,0,h*.568),pt(x,0,h*.575),.013,steel)
    for sign in (-1,1):
        suffix=side+'_'+str(sign)
        def point(p,w=0):return pt(p[0],sign*p[1],w)
        def curve(idx):return [[row[0],round(row[idx]/rows[-1][idx],9)] for row in rows]
        name='drive_'+suffix
        front=joint(m,name,'engine','reverse',point(p1),W,sign*drive)
        aft=joint(m,'idler_'+suffix,'engine','reverse',point(p0),W,sign*rows[-1][1],motion=curve(1))
        bucket=joint(m,'bucket_'+suffix,'engine','reverse',point(B),W,sign*rows[-1][2],parent=name,motion=curve(2))
        # Oblique trailing cuts mate across the efflux at full stroke.
        # Close the side edges, keeping a rolled rim and a distinct heat liner.
        def skin(u,depth=0):
            a=np.linspace(-1.39,1.39,65)
            r=.507+.04*u
            # At 60 degrees the return and outside lip must BOTH reach the
            # same mating plane. Account for the liner's radial thickness.
            # Allow 1 mm on each side for the illustrated closing seam.
            x=(1-u)*(.050-(.507-depth)*np.cos(a))/math.sqrt(3)+u*.592
            return O+np.outer(x,X)+np.outer(sign*(r-depth)*np.cos(a),V)+np.outer((r-depth)*np.sin(a),W)
        profiles=[(0,.005),(.008,0),(.044,0),(.49,0),(.975,0),(.997,.002),(1,.006),(1,.02),(.994,.024),(.51,.024),(.008,.024),(0,.019),(0,.005)]
        rings=[skin(*args) for args in profiles]
        arcstrip(bucket,'JT8D deflector shell '+suffix,rings[:8],steel)
        arcstrip(bucket,'JT8D heat shield '+suffix,rings[7:],seal)
        if sign<0:
            for e in bucket[-2:]:pack(e,P(e),I(e)[:,::-1])
        for h in (-1,1):
            # Link planes are staggered across the knuckle, not coincident.
            idx=0 if h<0 else -1
            rib=np.stack([r[idx] for r in rings[:-1]])
            faces=[(i,i+1,j) for i,j in [(0,11),(1,11),(2,10),(3,9),(4,8),(5,7)]]
            faces.extend((i,j-1,j) for i,j in [(2,11),(3,10),(4,9),(5,8)])
            mesh(bucket,'JT8D end rib',rib,faces if sign*h<0 else [p[::-1] for p in faces],steel)
            for groups,p,Q,spacing in ((front,p1,B,.642),(aft,p0,A,.594)):
                bar(g,'Fixed trunnion',point(p,h*.55),point(p,h*(spacing+.023)),.022,seal)
                bar(groups,'Forged link',point(p,h*spacing),point(Q,h*spacing),.017,steel)
                for pos in (p,Q):
                    bar(groups,'Link eye',point(pos,h*(spacing-.02)),point(pos,h*(spacing+.02)),.032,steel)
                root=.506 if groups is front else .48
                bar(bucket,'Deflector pin',point(Q,h*root),point(Q,h*(spacing+.024)),.016,seal)
                bar(bucket,'Door pin cap',point(Q,h*(spacing+.022)),point(Q,h*(spacing+.03)),.02,ivory)
    m['meta']['jt8dTarget']=True

def engines(m,j,L,paint):
    old=j<2;g=m['parts']['engine']
    front,aft,*_=stations[j];x=L/2-front;end=L/2-aft
    yc=1.36 if old else 1.44
    m['anchors']['engine']=[x,yc,-4.83]
    for h,side in [(-1,'L'),(1,'R')]:
        z=4.83*h
        def ring(pos,r,flat=0,t=None):
            if t is None:t=np.arange(64)*math.tau/64
            a=np.cos(t);b=np.sin(t)
            # Smooth transition from circular fan throat to the flattened -3 lip.
            lower=np.maximum(0,-a-.42)
            y=a+flat*lower**2*.61
            # The long JT8D exhaust tapers and drops aft of its fan case.
            drop=.15*np.clip((x-pos-1.57)/4.43,0,1) if old else 0
            return np.stack((np.full_like(t,pos,dtype=float),yc-drop+r*y,z+r*b*(1+flat*(.05+.21*lower))),1)
        def lathe(dst,name,profile,col,flat=0,t=None):
            rings=[ring(x-d,r,flat,t) for d,r in profile]
            if t is None:strip(dst,name+' '+side,rings,col)
            else:arcstrip(dst,name+' '+side,rings,col)
        ff=0 if old else 1
        r=.795 if old else 1.12
        throat=.543 if old else .77
        # Radius decreases along the inside of the rolled lip. The rotor runs in a round duct.
        lathe(g,'Intake lip',[(.26,r),(.128,r*.977),(.052,r*.916),(0,r*.819),(.025,r*.745),(.121,throat)],steel,ff)
        strip(g,'Acoustic liner '+side,[ring(x-.121,throat,ff),ring(x-.35,throat*.999,0),ring(x-.79,throat,0)],seal)
        lathe(g,'Fan stator',[(.757,.002),(.757,throat)],char)
        lathe(g,'Fan barrel',[(1.68,r*.928),(.265,r*.905),(.26,throat)],seal,ff)
        for a in [.32,.58,1.19,1.48]:
            lathe(g,'Fan case strap',[(a+.041,.942*r),(a,.942*r)],steel,ff)
        for u in [-1,1]:
            theta=np.linspace(.225,math.pi-.014,34)*u
            pivot=ring(x-.26,r*1.02,ff,np.array([.225*u]))[0]
            cowl=joint(m,'cowl_'+side+'_'+str(u),'engine','fan_cowl',pivot,[1,0,0],-u*(.80 if old else .435))
            lathe(cowl,'JT8D access panel' if old else 'CFM56-3 fan cowl',
                [(1.56,r),(1.24,1.018*r),(.64,1.013*r),(.266,r),(.266,.988*r),(1.56,.986*r),(1.56,r)],
                ivory,ff,theta)
            for a in [.38,.74,1.29]:
                q=ring(x-a,r*1.012,ff,np.array([u*2.62]))[0]
                oval(cowl,'Flush latch',q,[.068,.019,.03],seal)
        lathe(g,'Upper hinge fairing',[(1.57,r),(.26,r)],ivory,ff,np.linspace(-.222,.222,10))
        # Twisted radial blade strips, one indexed mesh per shaft.
        rotor=joint(m,'fan_'+side,'engine',None,[x-.605,yc,z],[1,0,0],0,rpm=54 if old else 42)
        pts=[];idx=[];n=32 if old else 38
        for a in np.arange(n)*math.tau/n:
            for k,f in enumerate([.23,.41,.67,.86,.977]):
                for w in [-1,1]:
                    angle=a+.17*f*f+w*.88*math.pi/n
                    pts.append([x-.614+w*(.063-.041*f),yc+throat*f*math.cos(angle),z+throat*f*math.sin(angle)])
                if k:
                    b=len(pts)-4;idx.extend([[b,b+2,b+1],[b+1,b+2,b+3]])
        mesh(rotor,'First stage blades '+side,pts,idx,[.245,.29,.33])
        lathe(rotor,'Spinner',[(.725,.26*throat),(.493,.245*throat),(.35,.187*throat),(.30,.075*throat),(.293,.003)],seal)
        oval(rotor,'Rotation mark',[x-.339,yc+.12*throat,z],[.034,.02,.021],ivory)
        if old:
            lathe(g,'JT8D common tailpipe',[(6.00,.546),(4.94,.624),(4.19,.684),(3.25,.737),(2.22,.78),(1.57,.795)],ivory)
            for d,rad in [(1.59,.8),(2.68,.766),(3.85,.715),(4.81,.644),(5.94,.559)]:
                lathe(g,'JT8D band',[(d+.032,rad),(d,rad)],steel)
            lathe(g,'Hot nozzle',[(5.76,.002),(5.76,.403),(6.34,.393),(6.54,.399),(6.54,.419),(6.50,.431),(6.00,.46),(6.00,.546)],char)
            target_reverser(m,side,end,yc-.15,z)
            pylon=[(1.04,.66,.06),(1.74,.79,.14),(3.4,.84,.15),(5.13,.74,.11),(5.47,.68,.012)]
        else:
            lathe(g,'CFM56 core',[(4.66,.48),(4.22,.55),(3.36,.639),(1.59,.67)],seal)
            lathe(g,'CFM56 hot lip',[(4.72,.48),(4.34,.56)],steel)
            lathe(g,'Core plug',[(4.94,.041),(4.6,.258),(4.35,.39)],char)
            lathe(g,'Primary exhaust',[(4.57,.25),(4.57,.475),(4.72,.48)],char)
            lathe(g,'Cascade vanes',[(2.36,.991),(1.56,1.045)],char,1)
            for i in range(7):
                d=1.59+i*.074
                lathe(g,'Cascade grille',[(d+.026,1.062-i*.006),(d,1.062-i*.006)],steel,1)
            sleeve=joint(m,'reverse_'+side,'engine','reverse',[x-1.57,yc,z],[1,0,0],0,travel=[-.49,0,0])
            cut=np.linspace(.837,math.tau-.837,64)
            lathe(sleeve,'Sliding sleeve',[(3.12,.88),(2.78,1.012),(2.24,1.091),(1.57,1.12),(1.57,1.103),(2.24,1.077),(2.78,.991),(3.12,.856),(3.12,.88)],ivory,1,cut)
            lathe(sleeve,'Bypass nozzle lip',[(3.144,.877),(3.042,.922)],steel,1,cut)
            lathe(sleeve,'Sleeve inlay',[(1.97,1.113),(1.86,1.119)],paint,1,cut)
            lathe(g,'Sleeve spine',[(3.14,.87),(2.73,1.02),(1.57,1.122)],ivory,1,np.linspace(-.834,.834,20))
            pylon=[(.99,1.09,.03),(1.78,1.24,.12),(2.87,1.29,.175),(4.03,1.18,.18),(5.08,1.06,.104),(5.75,.98,.015)]
        rings=[]
        for a,top,w in pylon:
            y=yc+top
            low=yc+(.42 if old else .29 if a>3.8 else .83)
            rings.append([[x-a,low,z-w],[x-a,low,z+w],[x-a,y,z+w*.7],[x-a,y+.053,z],[x-a,y,z-w*.7]])
        strip(g,'Wing pylon '+side,rings,steel,True)
    if old:
        next(c for c in m['controls'] if c['id']=='reverse')['label']=tr('尾管反推斗','Bucket reversers','バケット式逆推力装置')

def refine(m):
    for s in m['surfaces']:
        if s['channel'] in ('ailerons','elevators','rudder'):s['angle']*=-1
        if s['channel']=='ailerons':
            for e in s['e']:pack(e,P(e)-[.033,0,0])
            s['pv'][0]-=.033
        if s['channel']=='spoilers':
            for e in s['e']:pack(e,P(e)+[-.017,.016,0])
            s['pv'][0]-=.017;s['pv'][1]+=.016
        if s['id'] in ('flap_L_0','flap_R_0'):
            for e in s['e'][1:]:
                p=P(e);p[:,0]-=.037;p[:,1]-=.037;pack(e,p)
    # Original and Classic have three slat drives and five spoiler drives
    # per wing. Couple adjacent inboard skins while retaining their ribs.
    for side in 'LR':
        for label in ('slat','spoiler'):
            root=label+'_'+side+'_'
            surfaces=[next(v for v in m['surfaces'] if v['id']==root+str(i)) for i in range(2)]
            fixed,other=surfaces
            # The V2 loader turns child geometry in shaft coordinates.
            if label=='spoiler':
                fixed['pv'][0]+=.064
            if label=='slat':
                for e in other['e']:e['slide']=fixed['e'][0]['slide']
            fixed['e'].extend(other['e']);m['surfaces'].remove(other)
            if label=='spoiler':
                # Distinct ground panels and flight spoilers. Inboard panel on
                # either side and outer two are the ground-only group.
                for s in m['surfaces']:
                    if not s['id'].startswith(root):continue
                    idx=int(s['id'][-1])
                    s['angle']=math.copysign(math.radians(40 if idx in (2,3) else 42),s['angle'])
                    s['e'][0]['name']=('Flight spoiler ' if idx in (2,3) else 'Ground spoiler ')+side+str(idx)
        for seg in (0,1):
            # Intermediate vane of the triple-slot flap, sharing the rear link.
            aft=next(s for s in m['surfaces'] if s['id']==f'flap_{side}_{seg}_aft')
            p=P(aft['e'][0]);z=np.abs(p[:,2])
            # Airfoil cross-sections at both end ribs. Small slot under
            # the vane, clear of the rail's top and the main flap shoulder.
            rings=[]
            for a in (z.min()+.045,z.max()-.045):
                w=(a-z.min())/np.ptp(z)
                q0=p[z==z.min()];q1=p[z==z.max()]
                x=(1-w)*q0[:,0].max()+w*q1[:,0].max()
                y=(1-w)*q0[:,1].max()+w*q1[:,1].max()
                rings.append([[x+dx,y+dy,a*(-1 if side=='L' else 1)]
                    for dx,dy in [(-.059,.009),(-.018,.008),(.016,.013),(.018,.018),(-.004,.022),(-.06,.012)]])
            strip(aft['e'],'Flap vane '+side+str(seg),rings,steel,True)
            if 'slide' in aft['e'][0]:aft['e'][-1]['slide']=aft['e'][0]['slide']

def original_tracks(m):
    # Offset the entire inboard carriage along the flap hinge line. The
    # donor NG track sat in the sweep of the Original's upper deflector.
    for side,h in [('L',-1),('R',1)]:
        flap=next(s for s in m['surfaces'] if s['id']==f'flap_{side}_0')
        rail,=[s for s in m['surfaces'] if s['id'].startswith(f'rail_flap_{side}_0_')]
        offset=np.array(flap['ax'])*(-h*.46/flap['ax'][2])
        fixed=[e for e in m['parts']['wing'] if e['name'].split('.')[0] in
               ('Fixed flap track fairing','Guide bush') and 4<h*P(e)[:,2].mean()<4.5]
        tail=[e for e in flap['e'] if e['name'].startswith('Moving flap track fairing tail')]
        assert len(fixed)==2 and len(tail)==1
        for e in fixed+tail+rail['e']:pack(e,P(e)+offset)
        rail['pv']=(np.array(rail['pv'])+offset).tolist()

def fuselage(m,j,L,paint):
    g=m['parts']['fuselage']
    shell=g[0];v=P(shell)
    # Evaluate surface patches in the plane of the side view. Use only
    # the near shell, and keep paint clear of door cutouts and joints.
    q=v[v[:,2]>.04]
    skin=LinearNDInterpolator(q[:,:2],q[:,2])
    def patch(part,name,px,py,col,eps=.019):
        px,py=np.broadcast_arrays(px,py)
        h,w=px.shape
        z=skin(px,py)
        assert np.isfinite(z).all(),(name,px.min(),py.min())
        a=np.arange(w*h).reshape(h,w)[:-1,:-1].ravel()
        t=np.vstack([np.stack([a,a+1,a+w],1),np.stack([a+1,a+w+1,a+w],1)])
        for side in [-1,1]:
            mesh(part,name,np.stack([px,py,side*(z+eps)],2).reshape(-1,3),t if side>0 else t[:,::-1],col)
    # Four eyebrow lights above the primary windshield, on the curved roof.
    for x1,x2,yl,yr in [(2.67,3.14,.04,.18),(3.19,3.85,.18,.19)]:
        f=np.linspace(0,1,7)[None,:];r=np.linspace(0,1,4)[:,None]
        px=L/2-(x2+(x1-x2)*f+.10*r)
        y=4.15+(.14 if j>1 else 0)+.025*f+r*(yr+(yl-yr)*f)
        patch(m['parts']['cockpit'],'Eyebrow light frame',px,y,steel,.025)
        patch(m['parts']['cockpit'],'Eyebrow glazing',px.mean()+(px-px.mean())*.84,y.mean()+(y-y.mean())*.76,glass,.043)
    template=[e for e in g if e['name'].startswith('Passenger window')]
    seals=[e for e in g if e['name'].startswith('Exit seal')]
    g[:]=[e for e in g if not e['name'].startswith(('Passenger window','Exit seal'))]
    # One exit per side except for the stretched -400. Restore the two lost
    # toilet/kitchen bays as blank sections rather than glazed door inserts.
    exit0=stations[j][2]+stations[j][3]-2.14
    count=[29,32,36,42,32][j]
    pitch=.508
    before=round((exit0-5.99)/pitch)
    xx=L/2-exit0+(before-np.arange(count))*pitch
    for side in (-1,1):
        ref=[e for e in template if P(e)[:,2].mean()*side>0]
        for i,x in enumerate(xx):
            e=deepcopy(min(ref,key=lambda e:abs(P(e)[:,0].mean()-x)))
            p=P(e);p[:,0]+=x-p[:,0].mean()
            e['name']=f'Passenger window {side} {i+1}'
            p[:,2]+=side*.006
            e['c']=glass+[1];g.append(pack(e,p))
        for off in ([0,2] if j==3 else [0]):
            for e in seals:
                p=P(e)
                if p[:,2].mean()*side<0:continue
                p[:,0]+=xx[before+off]-np.mean([P(u)[:,0].mean() for u in seals])
                g.append(pack(deepcopy(e),p))
    x=np.linspace(-L/2+8.92,L/2-5.92,133)[None,:]
    ly=(3.02 if j<2 else 3.14)
    for k,(w,y,c) in enumerate([(.115,ly,paint),(.033,ly-.082,ochre if j<2 else steel)]):
        patch(g,'Cabin sill stripe',x,np.linspace(y,y+w,4)[:,None],c)
    if j==3:
        oval(g,'Tail skid damper',[-L/2+6.16,1.418,0],[.64,.252,.116],steel)
        oval(g,'Tail skid shoe',[-L/2+6.18,1.247,0],[.40,.089,.129],seal)
    # Different terminal navigation lamps on the horizontal tip caps.
    for h in (-1,1):
        outer=next(e for e in m['parts']['wingtip'] if P(e)[:,2].mean()*h>0)
        pts=P(outer);tip=pts[np.argmax(pts[:,0])].copy();tip[2]=h*(np.max(abs(pts[:,2]))-.067);tip[0]-=.083
        oval(m['parts']['wingtip'],'Position lamp',tip,[.087,.046,.054],[.95,.03,.01] if h<0 else [.018,.88,.27])

def exterior(d,j):
    m=read(M/(d['base']+'.json'));g=m['parts'];L=d['L'];S=d['S'];H=d['H']
    old=j<2;paint=[(a/255)**1.93 for a in bytes.fromhex(d['color'])]
    c=m['meta']
    c.update(model=d['id'],source='SKY ARCHIVE / Boeing '+d['type'],length=L,civilRevision=556,viewExtent=max(6.8,6.9*S/L))
    c.pop('cabinSection',None)
    g['engine']=[]
    g['fuselage'][:]=[e for e in g['fuselage'] if not e['name'].startswith('Lift')]
    m['controls']=[u for u in m['controls'] if u['id']!='tray']
    m['surfaces']=[s for s in m['surfaces'] if s['part']!='engine' and not s['id'].startswith('lift_')]
    for e in g['vstab']:
        e['c']=paint+[1]
        if old and e['name']=='Dorsal fillet':
            p=P(e);p[:,0]=-3.65+(p[:,0]+3.65)*.59;pack(e,p)
    for e in g['wingtip']:
        e['name']=e['name'].replace('Upper winglet','Straight tip')
        e['c']=paint+[1]
    for s in m['surfaces']:
        if s['id']=='rudder':
            s['e'][0]['c']=[min(1,a*1.23+.02) for a in paint]+[1]
    # Recut positions in the cylindrical fuselage between fixed nose / tail and centre box.
    # Both donor door surrounds and plug doors share this transform.
    _,_,nose,base,tipLE=stations[j]; main=L/2-nose-base
    ref=31.24/12; half=L/2;delta=half-15.62
    dy=(5.10 if old else 5.24)-5.30
    def convert(part,p,s=None):
        q=p*ref;x,y,z=q.T
        if part=='gear':
            nosegear=x>6.0
            x[nosegear]+=half-nose-11.53
            x[~nosegear]=main+(x[~nosegear]-.28)*2.615/2.86
            y[nosegear]*=1+dy/2.12
            y[~nosegear]*=2.615/2.86
            z[~nosegear]*=2.615/2.86
        elif part in ('wing','wingtip'):
            a=abs(z)
            # Hold the wing-box jambs square to the tyre, preserve the inboard
            # leading edge to the pylon, then taper and sweep the outer panel.
            frac=np.maximum(a-5.72,0)/(6.59*ref-5.72)
            z[:]=np.sign(z)*np.interp(a,[0,2.09,3.36,5.72,6.59*ref,19],[0,2.12,3.32,5.74,S/2,S/2+1.41])
            x[:]=main+(x-.28)*(.955-.257*frac)+frac*((half-tipLE)-main+1.71*.698)
            y[:]=y*.961+np.clip((a-3.36)/1.28,0,1)*.138-1.01*frac
        elif part in ('hstab','vstab'):
            x-=delta
            if part=='hstab':
                z*= (.5*(10.97 if old else 12.7))/(2.756*ref);y+=dy
            else:
                y[:]=y+dy+(H-dy-4.828*ref)*np.maximum(0,y-5.15)/(4.828*ref-5.15)
        else:
            x+=np.interp(x,[-7.12,-1.3,1.76,9.61],[-delta,main-.28,main-.28,delta])
            y+=dy
            # Sharper nose cap and crown blend forward of station 3.8.
            a=np.clip((x-half+3.8)/3.8,0,1)
            z*=1-.059*a
            y+=a*(.031 if old else .014)-.042*a*(y-3.2)
        return q
    transform(m,convert)
    # Quantized donor outer dimensions have small rounding differences.
    refine(m)
    if old:original_tracks(m)
    fuselage(m,j,L,paint)
    engines(m,j,L,paint)
    lo,hi=bounds(m)
    factor=np.array([12,H*12/L,S*12/L])/(hi-lo)
    shift=[-(lo[0]+hi[0])/2,-lo[1],0.]
    transform(m,lambda part,p,s:(p+shift)*factor)
    yaw_equipment(m,d['id'])
    clean(g for _,g,_ in allgroups(m))
    return m

def cabin(d,j):
    u=read(M/'interiors'/(d['ibase']+'.json'))
    old=j<2;g=u['meshes']
    u.update(id=d['id'],suite=d['suite'],deck='737 Original' if old else '737 Classic')
    # Remove the NG main displays and lower display. Keep both pilots' controls,
    # the tiller, trim wheels, pedestal, glareshield switches and pedal linkages.
    u['displays']=[e for e in u['displays'] if not old and e['kind'] in ('mcp','keys')]
    col=[(a/255)**1.72 for a in bytes.fromhex(d['color'])]
    for e in g:
        e['name']=e['name'].replace('NG OFF','737 OFF')
        if e['name'].startswith('Seat row ') and e['name'].split()[-1] in ('navyseat','atlantic','sea','skytrim','azure'):
            e.update(name=e['name']+' fabric556',c=col)
        if 'b73panel' in e['name']:e['c']=[.144,.162,.165] if old else [.188,.215,.235]
    # Blank lower central display and substitute VHF tuning racks on early ships.
    for x in ([-.19,0,.19] if old else [0]):
        z=-.551 if x else -.512
        box(g,'Radio rack rack556',[x,.566,z],[.126 if x else .199,.16,.018],seal)
        for l in range(3):
            y=.51+.052*l
            box(g,'Frequency window black556',[x,y,z+.011],[.073,.025,.007],char)
            for f in [-1,1]:
                oval(g,'Tuning knob knurl556',[x+f*.049,y,z+.018],[.011,.011,.017],steel,2)
            for i in range(5):
                box(g,'Tuning drum amber',[x+.012*(i-2),y,z+.016],[.005,.012,.002],ochre)
    ticks=[];faces=[];rims=[];hubs=[];hands=[]
    def disc(dst,x,y,z,r,colour,a=0,b=math.tau):
        ts=np.linspace(a,b,37)
        p=[[x,y,z]]+[[x+r*math.cos(t),y+r*math.sin(t),z] for t in ts]
        mesh(dst,'disc',p,[[0,i,i+1] for i in range(1,len(ts))],colour)
    def mark(dst,x,y,z,a,lo,hi,w):
        s=math.sin(a);c=math.cos(a)
        mesh(dst,'Graduation',[[x+t*c-u*s,y+t*s+u*c,z] for t,u in [(lo,-w),(hi,-w),(hi,w),(lo,w)]],[[0,1,2],[0,2,3]],ivory)
    def dial(x,y,r,k,drive=None):
        z=-.654
        disc(rims,x,y,z,r,steel)
        disc(faces,x,y,z+.001,r*.911,char)
        if k=='ADI':
            disc(g,x,y,z+.002,r*.746,[.052,.265,.511],0,math.pi)
            g[-1]['name']='Attitude sky blue556'
            disc(g,x,y,z+.002,r*.746,[.37,.164,.055],math.pi,math.tau)
            g[-1]['name']='Attitude ground dirt556'
            mark(ticks,x,y,z+.003,0,-r*.76,r*.76,.0011)
        for t in range(24):
            mark(ticks,x,y,z+.004,t*math.tau/24,r*(.687 if t%3==0 else .786),r*.875,r*.019)
        a=2.53 if drive=='power' else .93+x*6+y*9
        if k=='ADI':a=0
        mark(hands,x,y,z+.005,a,-r*(.63 if k=='ADI' else .1),r*.706,r*.035)
        if drive:
            name=k+' needle '+str(len(u['rig']))
            u['rig'].append(dict(id=name,channel=drive,pv=[x,y,z],ax=[0,0,1],angle={'power':-3.94,'rudder':.84,'ailerons':-.43,'flaps':-2.6}[drive],slide=None))
            e=hands.pop();e.update(name=name+' straw556',joint=name,c=ochre);g.append(e)
        disc(hubs,x,y,z+.006,r*.086,steel)
    for side in (-1,1):
        x=side*.538
        box(g,'Flight group fascia556',[x,.816,-.675],[.517,.272,.023],[.147,.169,.175])
        for y in [.751,.881]:
            for delta in [-.146,.146]:
                dial(x+delta,y,.052,'Air data')
        if old:
            dial(x,.882,.062,'ADI','ailerons')
            dial(x,.75,.061,'HSI','rudder')
            for y in [.753,.839,.915]:dial(side*.289,y,.034,'Auxiliary')
        else:
            for kind,y in [('pfd',.882),('nav',.75)]:
                box(g,'CRT case black556',[x,y,-.657],[.159,.129,.015],char)
                u['displays'].append(dict(kind=kind,centre=[x,y,-.648],w=.136,h=.114))
            for y in [.77,.88]:dial(side*.289,y,.044,'Standby')
    box(g,'Engine cluster fascia556',[0,.816,-.675],[.224,.287,.022],seal)
    for side in [-1,1]:
        for i,label in enumerate(['EPR' if old else 'N1','EGT','N2','FF']):
            dial(side*.051,.917-.068*i,.032,label,'power')
    dial(-.156,.775,.039,'Flap position','flaps')
    for dst,mat,c in [(ticks,'scale556',ivory),(rims,'rim556',steel),(faces,'black556',char),(hubs,'hub556',steel),(hands,'hand556',ivory)]:
        merge(g,'Instrument '+mat,dst,c)
    u['views'][-1].update(eye=[-.076,.887,.093],target=[-.088,.818,-.65],fov=72)
    # A woven headrest cover and period aisle markers on the repeated 3+3 rows.
    seat=next(e for e in g if e['name'].startswith('Seat row ') and 'repeatZ'in e)
    rows=seat['repeatZ']
    seatTop=max(P(e)[:,1].max()for e in g if e['name'].startswith('Seat row '))
    for h in [-1,1]:
        for i in range(3):
            box(g,'Antimacassar linen556',[h*(.485+.477*i),seatTop+.002,.019],[.269,.012,.108],ivory if old else steel)
            g[-1]['repeatZ']=rows
        box(g,'Aisle trim strip weave556',[h*.18,.003,(rows[0]+rows[-1])/2],[.018,.005,rows[-1]-rows[0]+.56],ochre if old else col)
    clean([g])
    assert all(e['iw']==2 for e in g)
    return u

def build():
    for j,d in enumerate(profiles):
        k=d['id']
        if sys.argv[1:] and k not in sys.argv[1:]:continue
        m=exterior(d,j);u=cabin(d,j)
        low,high=bounds(m);dims=(high-low)*d['L']/12
        assert np.allclose(dims,[d['L'],d['H'],d['S']],atol=.001)
        assert all(s['e'] for s in m['surfaces'])
        assert len({s['id'] for s in m['surfaces']})==len(m['surfaces'])
        assert all(e.get('joint') in {None,*[r['id'] for r in u['rig']]} for e in u['meshes'])
        put(M/(k+'.json'),m);put(M/'interiors'/(k+'.json'),u)
        print(k,dims,len(m['surfaces']),len(u['rig']),u['rows'],flush=True)
if __name__=='__main__':build()
