"""DHC-6-400 PT6A-34 and Hartzell HC-B3TN-3D. A9EA pp 14–16."""
from otter_frame import *
E='engine'
EY,EZ=2.845,2.815
PROP=3.705
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def turned(name,j,profile,col,k=None):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,70)[:-1]]
          for s,r in profile],col,E,k,True,name!='Gear lip')
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)
def propeller(j,t):
    p=center(j,PROP)
    key='hc3_'+t
    spin(key,p,X,-719,E)
    turned('Polished cone',j,[(3.253,.008),(3.289,.032),(3.352,.068),(3.499,.14),
         (3.611,.184),(3.699,.209),(3.768,.216),(3.824,.218)],'chrome',key)
    bolt('Spinner backplate',center(j,3.831),X,.218,.012,'metal',key,54)
    for i in range(3):
        u=radial(pi*.5+j*.161+i*tau/3)
        w=u.cross(X)
        k='pitch_'+t+str(i)
        beta='beta_'+t+str(i)
        # Blade stops at the 30-inch reference station. Low take-off is neutral.
        joint(beta,p,u,rad(32),'reverse',E,parent=key)
        joint(k,p,u,rad(-70),'pitch',E,parent=beta)
        bolt('Pitch socket',p+u*.212,u,.053,.04,'metal',key,26)
        bolt('Pitch cuff',p+u*.25,u,.046,.034,'dural',beta,28)
        table=[(.26,.048,.036,45,.0),(.321,.061,.031,41,.003),(.483,.086,.02,29,.003),
               (.632,.094,.016,21,.002),(.762,.096,.013,17,0),(.973,.091,.011,13.1,-.005),
               (1.189,.076,.009,10.5,-.005),(1.276,.062,.007,9.4,-.001),
               (1.295,.003,.002,9,.0)]
        def section_at(r):
            width,h,a,sweep=c.profile(table,r)
            a=rad(a)
            v=w*cos(a)+X*sin(a)
            n=X*cos(a)-w*sin(a)
            return [p+u*r+v*(width*cos(x)+sweep)+n*h*(1-.36*cos(x))*sin(x) for x in span(0,tau,32)[:-1]]
        for a,b,col in [(.26,1.206,'prop'),(1.206,1.229,'pearl'),(1.229,1.256,'prop'),(1.256,1.295,'pearl')]:
            xs=span(a,b,41 if a<1 else 14)
            if a<1:xs=sorted(xs+[.762])
            strip('Hartzell blade',[section_at(r) for r in xs],col,E,k,True,True)
        rail('Erosion strip',[section_at(r)[0] for r in span(.355,1.192,39)],.003,'dural',E,k)
def axis(j,s):return center(j,s)-Z*.061
def engine(j,t):
    core=lambda s:axis(j,s)-Z*.037
    first=len(d.OBJECTS)
    turned('Driveshaft',j,[(3.852,.096),(3.947,.109),(4.064,.153),(4.123,.166)],'metal')
    # Gearbox, paired exhaust ring, free turbine, reverse-flow gas generator,
    # intake screen and rear accessory mounts in that order.
    for a,r,b,w,col in [(4.041,.149,4.172,.196,'dural'),(4.172,.197,4.273,.222,'metal'),
            (4.273,.203,4.448,.237,'bronze'),(4.448,.231,4.551,.188,'graphite'),
            (4.551,.19,4.62,.234,'metal'),(4.62,.233,4.858,.228,'steel'),
            (4.858,.216,5.121,.167,'metal'),(5.121,.157,5.224,.182,'graphite'),
            (5.224,.15,5.37,.148,'metal')]:
        def ring(s,y):return [core(s)+y*radial(x) for x in span(0,tau,48)[:-1]]
        strip('Power section',[ring(a,r),ring(b,w)],col,E,None,True,True)
        bolt('Flange',core(a),X,r+.009,.012,'chrome',n=42)
    for l in (-1,1):
        for i in range(3):
            rail('Oil tube',[core(s)+l*y*Y+Z*(z+.039*i) for s,y,z in [
                (4.099,.177,-.044),(4.242,.248,-.092),(4.436,.272,-.111),
                (4.883,.255,-.119),(5.062,.229,-.05),(5.307,.171,-.02)]],.007,'bronze',E)
        for s in (4.98,5.214):
            pin('Engine support',core(s)+l*Y*.202-Z*.192,core(5.341)+l*.198*Y+Z*.141,.017,'dural',part=E)
        bolt('Accessory',core(5.245)+Y*l*.171+Z*.106,X,.067,.233,'teal',n=30)
    for i in range(16):
        v=radial(tau*i/16)
        for s in (4.272,4.625,4.851):
            bolt('Flange stud',core(s)+v*.21,X,.008,.029,'metal',n=6)
        rail('Injector',[core(s)+v*r for s,r in [(4.583,.215),(4.606,.252),(4.701,.263),
                (4.743,.253),(4.761,.221)]],.006,'bronze',E)
    for ob in d.OBJECTS[first:]:ob.name='Powerplant '+ob.name

def install():
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)

def cowling(j,t):
    # Height and waist stations follow the wing intersection in Viking fig. 3.
    table=[(3.866,.237,.384,2.669),(3.956,.279,.426,2.665),(4.136,.318,.455,2.671),
        (4.43,.342,.475,2.686),(4.87,.349,.479,2.702),(5.244,.351,.45,2.724),
        (5.451,.351,.417,2.76),(5.653,.348,.371,2.82),
        (6.241,.314,.21,2.956),(6.467,.238,.112,2.976),(6.593,.039,.05,2.974)]
    def pt(s,a,e=0):
        w,h,z=c.profile(table,s)
        return P(s,j*EY+(w+e)*signed(cos(rad(a)),.897),z+(h+e)*signed(sin(rad(a)),.93))
    def shell(a,b,lo,hi,col,k=None):
        def row(x):
            return [pt(s,x,r) for r in (0,-.009) for s in span(a,b,22)[::1 if not r else -1]]
        strip('Access' if k else 'Nacelle', [row(x) for x in span(lo,hi,int((hi-lo)*.48)+2)],col,E,k,True,True)
    for a,b in [(3.866,4.042),(5.165,6.593)]:
        for start,end,mat in [(205,335,'pearl'),(-25,15,'navy'),(15,165,'royal'),(165,205,'navy')]:
            shell(a,b,start,end,mat)
    for start,end in [(-25,30),(150,205)]:shell(4.042,5.165,start,end,'navy')
    k='access_upper_'+t
    slide(k,'engine_access',E,(0,0,.476))
    shell(4.05,5.157,31,149,'royal',k)
    bottom='access_lower_'+t
    joint(bottom,P(4.45,j*(EY+.359),2.49),X,rad(j*78),'engine_access',E)
    shell(4.05,5.157,206,334,'pearl',bottom)
    for s in [4.106,4.591,5.089]:
        for a in [36,144,212,328]:
            bolt('Cam lock',pt(s,a),radial(rad(a)),.011,.012,'dural',k if a<180 else bottom,10)
        p=P(s,j*(EY+.359),2.49)
        bolt('Cowl pivot',p,X,.012,.11,'steel',bottom)
        pin('Cowl lug',p,pt(s,332 if j==1 else 208),.009,'metal',bottom,E)
        pin('Cowl bracket',p+X*.04,pt(s-.04,-17 if j==1 else 197),.01,'metal',part=E)
    # Twin exhaust stubs, flat black recess and rolled lips.
    for l in [-1,1]:
        def edge(s,w,z,y,f=1):
            return [P(s-.05*f*cos(x),j*EY+l*(y+w*f*cos(x)),z+.103*f*sin(x))
                    for x in span(0,tau,40)[:-1]]
        p=[edge(4.312,.021,2.736,.315),edge(4.396,.059,2.753,.379),
           edge(4.497,.059,2.761,.431),edge(4.612,.076,2.76,.452)]
        strip('Exhaust lip',p+[edge(4.612,.076,2.76,.452,.924),edge(4.562,.067,2.757,.441,.915)],
              'metal',E,None,True)
        strip('Exhaust bore',[edge(4.567,.067,2.757,.441,.917),edge(4.49,.053,2.754,.42,.75)],'prop',E,None,True,True)
        for u in range(6):
            a=9 if l==1 else 171
            s=5.229+u*.035
            pin('Grille',pt(s,a,.002),pt(s+.034,a-17*l,.002),.006,'metal',part=E)
    strip('Forward lip',[[pt(3.866,a).lerp(center(j,3.864)+.178*radial(rad(a)),f)
            for a in span(0,360,86)[:-1]] for f in [0,.127,1]],'royal',E,None,True)
    def mouth(s,f):
        return [P(s,j*EY+.198*f*signed(cos(a),.835),2.452+.135*f*signed(sin(a),.841)) for a in span(0,tau,48)[:-1]]
    strip('Scoop',[mouth(x,f) for x,f in [(3.88,1.095),(3.851,1.067),(3.847,1.032),(3.849,.982),(3.86,.946)]],
        'pearl',E,None,True)
    strip('Intake throat',[mouth(3.86,.948),mouth(3.863,.43)],'prop',E,None,True,True)
    for q in range(-5,6):
        y=q*.029
        h=.09*math.sqrt(1-(y/.169)**2)
        a=P(3.858,j*EY+y,2.451)
        pin('Screen',a-Z*h,a+Z*h,.002,'ash',part=E)
