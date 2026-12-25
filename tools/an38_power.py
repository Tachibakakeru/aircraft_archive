"""An-38-100 TPE331-14GR. Sections and clamshell seams from 3810001."""
from an38_frame import *
E='engine'
EY,EZ=2.743,2.637
PROP=4.631
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def turned(name,j,profile,col,k=None):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,70)[:-1]]
          for s,r in profile],col,E,k,True,name!='Gear lip')
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)
def engine(j,t):
    def core(s):return center(j,s)-Z*.195
    def case(s,r):return [core(s)+v*r for v in (radial(a) for a in span(0,tau,56)[:-1])]
    bolt('Fire bulkhead',core(5.887),X,.312,.046,'steel',n=54)
    start=len(d.OBJECTS)
    turned('Output shaft',j,[(4.784,.084),(4.842,.122),(4.92,.132),(4.959,.151),
            (5.031,.17),(5.103,.141)],'steel')
    for s,h in [(4.949,.172),(5.034,.183)]:bolt('Reduction flange',center(j,s),X,h,.012,'alloy',n=42)
    # Integrated single-shaft engine: front reduction gear, two centrifugal
    # compressor scrolls and the annular combustor ahead of the tailpipe.
    oval('Gear housing',core(5.089)+.082*Z,(.125,.213,.262),'metal',E)
    sections=[(5.112,.171,5.201,.237,'dural'),(5.201,.234,5.262,.198,'metal'),
             (5.262,.197,5.344,.238,'steel'),(5.344,.241,5.415,.178,'metal'),
             (5.415,.18,5.492,.23,'exhaust'),(5.492,.23,5.678,.215,'exhaust'),
             (5.678,.216,5.851,.166,'graphite')]
    for a,r,b,w,col in sections:
        strip('Core case',[case(a,r),case(b,w)],col,E,None,True,True)
        bolt('Retainer',core(a),X,r+.008,.016,'steel',n=42)
    for i in range(16):
        v=radial(tau*i/16)
        for s in (5.195,5.341,5.491):
            bolt('Flange stud',core(s)+v*.242,v,.006,.007,'metal',n=6)
        rail('Fuel line',[core(s)+v*r for s,r in [(5.42,.185),(5.46,.246),(5.488,.261),
            (5.573,.258),(5.603,.222)]],.006,'bronze',E)
    for l in (-1,1):
        v=l*Y
        for i in range(3):
            rail('Oil line',[core(s)+v*y+Z*(h-.034*i) for s,y,h in [(5.092,.183,.129),(5.158,.257,.139),
                (5.466,.267,.132),(5.615,.26,.071),(5.836,.239,.058)]],.007,'bronze' if i<2 else 'dural',E)
        for s,r in [(5.24,.079),(5.568,.057)]:
            q=core(s)+v*.131+Z*.298
            bolt('Accessory',q,X,r,.284,'marine',n=32)
            bolt('Endplate',q+X*.137,X,r+.005,.023,'metal',n=29)
        pin('Mount',core(5.321)+v*.212-.117*Z,core(5.847)+v*.234+Z*.188,.014,'steel',part=E)
    for ob in d.OBJECTS[start:]:ob.name='Powerplant '+ob.name
    # Flared, downward-facing exhaust on the lower aft nacelle.
    path=[P(s,EY*j,z) for s,z in [(5.936,2.324),(6.066,2.262),(6.224,2.195),(6.334,2.176),(6.485,2.147)]]
    v=Y.cross((path[-1]-path[-2]).normalized())
    def edge(p,f):return [p+f*(.182*Y*cos(a)+.101*v*sin(a)) for a in span(0,tau,42)[:-1]]
    strip('Outlet',[edge(p,1) for p in path]+[edge(path[-1],.917),edge(path[-2],.917)],'exhaust',E,None,True)
    strip('Tailpipe shadow',[edge(path[-2],.925),edge(path[-3],.811)],'ink',E,None,True,True)

def cowling(j,t):
    turned('Gear lip',j,[(4.792,.204),(4.821,.224),(4.85,.231),(4.859,.22),
        (4.857,.168),(4.796,.168),(4.792,.204)],'dural')
    # One broad chin inlet with a recessed grille.
    def lip(s,r):
        return [P(s-.144,j*EY+.243*r*signpow(cos(a),.779),2.242+.161*r*signpow(sin(a),.815))
                for a in span(0,tau,69)[:-1]]
    strip('Intake lip',[lip(x,y) for x,y in [(4.95,1),(4.912,.98),(4.879,.912),
        (4.876,.854),(4.899,.802),(4.966,.78)]],'metal',E,None,True)
    strip('Inlet',[lip(4.966,.79),lip(4.967,.09)],'ink',E,None,True,True)
    for i in range(-5,6):
        p=P(4.81,j*EY+.032*i,2.242)
        dz=.121*math.sqrt(1-(i/5.87)**2)
        pin('Grille',p-Z*dz,p+Z*dz,.004,'metal',part=E)
    table=[(4.848,.283,.373,2.533),(4.99,.329,.499,2.474),(5.223,.366,.571,2.444),
           (5.564,.389,.598,2.457),(5.843,.392,.602,2.496),(6.1,.377,.569,2.582),
           (6.342,.339,.461,2.691),(6.677,.286,.287,2.802),(7.083,.194,.157,2.869),(7.356,.09,.067,2.887)]
    def pt(s,l,a,dz=0):
        w,h,z=c.profile(table,s)
        return P(s,j*EY+l*(w+dz)*signpow(cos(rad(a)),.846),z+(h+dz)*signpow(sin(rad(a)),.853))
    for l,name in SIDES:
        k='access_'+t+name
        slide(k,'engine_access',E,tuple(.515*l*Y))
        for a,b,key in [(-90,-56,None),(-55,46,k),(47,90,None)]:
            def row(phi):
                return [pt(s,l,phi,r) for r in (0,-.012) for s in span(4.998,5.836,21)[::1 if not r else -1]]
            strip('Access' if key else 'Fixed cowling',[row(x) for x in span(a,b,int(b-a)+2)],'ivory',E,key,True,True)
        for s in [5.033,5.798]:
            for a in (-48,-23,12,41):
                bolt('Cam lock',pt(s,l,a),l*Y*cos(rad(a))+Z*sin(rad(a)),.01,.011,'steel',k,10)
        for a,b in [(4.848,4.991),(5.842,7.356)]:
            strip('Nacelle shoulder',[[pt(s,l,u) for u in span(-90,90,79)] for s in span(a,b,33)],'ivory',E)
        strip('Front cowl',[[pt(4.848,l,a).lerp(center(j,4.851)+.182*(l*Y*cos(rad(a))+Z*sin(rad(a))),t)
                for a in span(-90,90,71)] for t in (0,1)],'ivory',E)
        for name,v,w,col in [('Access ribbon',0,.112,'lacquer'),('Border',.138,.157,'metal')]:
            strip(name,[[pt(5.46+.288*math.sin(rad(a))+u,l,a,.006) for u in span(v,w,6)]
                for a in span(-55,46,77)],col,E,k)
        for a in range(7):
            s=6.253+a*.046
            pin('Cowl louvre',pt(s,l,-26,.003),pt(s+.03,l,-18,.004),.008,'metal',part=E)

def propeller(j,t):
    p=center(j,PROP)
    key='hc5_'+t
    spin(key,p,X,-790,E)
    turned('Polished cone',j,[(4.128,.006),(4.141,.017),(4.194,.044),(4.313,.101),
         (4.45,.161),(4.558,.189),(4.629,.2),(4.748,.203),(4.771,.201)],'lower',key)
    bolt('Spinner backplate',center(j,4.774),X,.203,.012,'metal',key,54)
    for i in range(5):
        u=radial(pi*.5+j*.287+i*tau/5)
        w=u.cross(X)
        k='pitch_'+t+str(i)
        beta='beta_'+t+str(i)
        # Hartzell 159, IDS 1064: -15° and +82° at 42 in.
        # No low pitch stop quoted. Nominal display starts at +7°.
        joint(beta,p,u,rad(22),'reverse',E,parent=key)
        joint(k,p,u,rad(-75),'pitch',E,parent=beta)
        bolt('Pitch socket',p+u*.189,u,.065,.059,'metal',key,26)
        bolt('Pitch cuff',p+u*.239,u,.047,.037,'dural',beta,28)
        table=[(.245,.048,.037,36,.003),(.331,.067,.03,32,.004),(.526,.089,.023,22,0),
               (.761,.093,.016,15,-.008),(1.0668,.088,.012,7,-.014),
               (1.282,.077,.01,4.2,-.025),(1.385,.063,.008,3,-.037),
               (1.418,.052,.007,2.9,-.043),(1.425,.002,.002,2.9,-.043)]
        def section_at(r):
            width,h,a,sweep=c.profile(table,r)
            a=rad(a)
            v=w*cos(a)+X*sin(a)
            n=X*cos(a)-w*sin(a)
            return [p+u*r+v*(width*cos(x)+sweep)+n*h*(1-.36*cos(x))*sin(x) for x in span(0,tau,32)[:-1]]
        for a,b,col in [(.245,1.287,'graphite'),(1.287,1.329,'ivory'),(1.329,1.425,'graphite')]:
            xs=span(a,b,41 if a<1 else 14)
            if a<1:xs=sorted(xs+[1.0668])
            strip('Hartzell blade',[section_at(r) for r in xs],col,E,k,True,True)
        rail('Erosion strip',[section_at(r)[0] for r in span(.355,1.281,39)],.003,'dural',E,k)
def install():
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)
