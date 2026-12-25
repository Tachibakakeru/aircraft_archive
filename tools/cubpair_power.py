"""CubCrafters: CC340 with Catto vs O-360 and Hartzell composite.
The top panel lifts clear for inspection (removed part, no invented piano hinge).
"""
from cubpair_frame import *
E='engine'
def bolt(n,p,f,r,w,col,k=None,nside=24):boss(n,p,f,r,w,col,k,E,nside)
def radial(v):return Y*cos(v)+U*sin(v)
def nose(s):return P(s,0,a.hub)
def ring(name,profile,col,k=None):
    strip(name,[[nose(s)+radial(u)*r for u in span(0,tau,64)[:-1]] for s,r in profile],col,E,k,True,True)

def airscrew():
    key='prop'
    p=nose(ps)
    spin(key,p,F,673 if a.ss else 708,E)
    ring('Spinner',[(f*(ps+.069),.138*sin(f**.776*pi/2)+.001) for f in span(0,1,46)],
         'black' if a.ss else 'pearl',key)
    bolt('Back plate',p-F*.072,F,.141,.008,'metal',key,60)
    for i in range(8):
        u=radial(tau*i/8+.17)
        bolt('Cap screw',p-F*.054+u*.135,u,.004,.009,'steel',key,8)
    bolt('Prop shaft',nose(ps+.108),F,.056,.055,'metal')
    if a.ss:
        # 80 x 50 fixed pitch. Helix angle varies with radius.
        profile=[(.128,.05,.026,0),(.257,.064,.017,.001),(.508,.071,.013,.005),
            (.753,.058,.01,.013),(.962,.029,.006,.023),(.995,.014,.004,.03),(1,.002,.002,.033)]
    else:
        profile=[(.128,.04,.032,0),(.245,.051,.018,0),(.488,.071,.014,.007),
            (.722,.08,.011,.008),(.851,.068,.009,-.007),(.954,.047,.007,-.037),(.994,.021,.004,-.064),(1,.002,.002,-.072)]
    for i in range(2):
        v=radial((.509 if a.ss else 1.16)+i*pi)
        w=F.cross(v)
        k=key
        if not a.ss:
            k='pitch_'+str(i)
            joint(k,p,v,rad(20),'pitch',E,parent=key)
            bolt('Pitch socket',p+v*.143,v,.047,.043,'metal',key)
            bolt('Pitch cuff',p+v*.164,v,.039,.019,'prop',k)
        def at(f,x):
            h,r,dz=c.profile(profile,f)
            r0=(.129 if a.ss else .17)
            dst=r0+(f-.128)/.872*(a.prop/2-r0-(.000581 if a.ss else .0026))
            angle=math.atan(.5*.0254*100/(tau*dst)) if a.ss else rad(10+24*(.76-f)**3+11*(.76-f))
            return p+v*dst+(w*cos(angle)+F*sin(angle))*(h*cos(x)+dz)+(F*cos(angle)-w*sin(angle))*(r*sin(x)*(1-.38*cos(x)))
        for l,h,m in ((.128,.873,'black'),(.873,.897,'gold' if a.ss else 'pearl'),(.897,.924,'black'),(.924,1,'gold' if a.ss else 'ash')):
            strip('Catto' if a.ss else 'Hartzell',[[at(f,t) for t in span(0,tau,34)[:-1]]
                for f in span(l,h,54 if l<.2 else 11)],m,E,k,True,True)
        rail('Erosion strip',[at(f,0) for f in span(.331,.973,51)],.0015,'dural',E,k)

def boxer():
    mark=len(d.OBJECTS)
    mid=(a.cow+ps)*.5
    core=nose(mid)
    end=a.cow-.038
    bolt('Drive',nose(ps+.21),F,.07,.143,'alloy')
    pad('Crankcase',core,F,Y,U,.228,.098,.093,'metal',E)
    pad('Oil pan',core-U*.113,F,Y,U,.181,.117,.062,'ash',E)
    bolt('Starter',nose(mid+.211)-U*.07,F,.051,.164,'slate')
    for j,t in SIDES:
        bolt('Accessory',nose(mid+.23)+Y*j*.127,F,.055,.116,'ash')
        for i in range(2):
            p=core+F*(.106-i*.195+j*.021)
            bolt('Cylinder',p+Y*.185*j,Y,.078,.183,'steel')
            for q in span(.115,.281,15):
                bolt('Cooling fin',p+Y*q*j,Y,.087,.005,'metal',None,32)
            pad('Rocker cover',p+Y*j*.304,F,Y,U,.082,.028,.067,'chrome' if a.ss else 'claret',E)
            pad('Valve stamp',p+Y*j*.332,F,Y,U,.046,.005,.019,'graphite',E)
            for l in [-1,1]:
                for r in [-1,1]:
                    bolt('Rocker screw',p+Y*.333*j+F*.058*l+U*.048*r,Y,.006,.009,'dural',None,6)
                pin('Push rod',p+F*.046*l-Y*(-j*.082)-U*.102,p+F*.049*l+Y*.266*j-U*.046,.009,'chrome',part=E)
            rail('Header',[p+Y*y*j-U*z for y,z in ((.247,.044),(.234,.135),(.204,.192),(.141,.236))],.022,'bronze',E)
            rail('Ignition lead',[p+Y*y*j+U*z for y,z in ((.086,.087),(.164,.114),(.261,.092),(.289,.042))],.005,'black',E)
        pad('Cooling plenum',core+U*.093+Y*.206*j,F,Y,U,.207,.131,.035,'black' if a.ss else 'slate',E)
        for x in span(-.17,.17,5):
            bolt('Screw',core+U*.13+Y*.257*j+F*x,U,.008,.008,'steel')
        for k in (-1,1):
            pin('Bearer',nose(end)+Y*j*.211+U*(.15*k-.072),core-F*.169+Y*j*.084-U*.06,.012,'metal',part=E)
        bolt('Exhaust collector',core+Y*j*.143-U*.236,F,.029,.438,'bronze')
    for ob in d.OBJECTS[mark:]:ob.name='Powerplant '+ob.name

def bonnet():
    front=ps+.11
    last=a.cow
    aft=last-.027
    top=a.sill+.066-a.hub
    shape=[(0,.343,.151,.252),(.068,.399,.172,.339),
        (.237,.433 if a.ss else .418,.197,.423),(.442,.435,.205,.468 if a.ss else .514),
        (.757,.406,.19,.532 if a.ss else .574),(1,.375,top,a.hub-.837)]
    def skin(x,y,e=0):
        w,h,b=c.profile(shape,(x-front)/(last-front))
        z=lam(sin(y),.814 if sin(y)>0 else .799)
        m=cos(y)
        return nose(x)+Y*(lam(m,.94 if a.ss else .871)*(w+e)*(1+min(0,z)*.24))+U*(z*((h if z>=0 else b)+e))
    def cover(name,start,end,l,h,k=None,col=None):
        strip(name,[[skin(x,u) for x in span(start,end,53)]+[skin(x,u,-.005) for x in span(end,start,53)]
                    for u in span(l,h,64)],col or a.paint,E,k,True,True)
    rim=front+.096
    cover('Nose bowl',front,last,pi,tau)
    cover('Fixed rim',front,rim,0,pi)
    cover('Firewall lip',aft,last,0,pi)
    key='top_cover'
    slide(key,'engine_access',E,U*.476)
    cover('Top cowl',rim+.006,aft-.006,.009,pi-.009,key)
    for j,t in SIDES:
        def flip(v):return v if j==1 else pi-v
        for q in span(rim+.034,aft-.043,8):
            bolt('Quarter turn',skin(q,flip(.069)),Y,.005,.008,'steel',key)
        def gap(u,x,m):
            return nose(x)+Y*j*(.242+.086*lam(cos(u),.925 if a.ss else .728)*m)+U*(.008+.081*lam(sin(u),.922 if a.ss else .764)*m)
        def annulus(f):
            out=[]
            for angle in span(-180,180,92)[:-1]:
                v=abs(angle)
                if v<=120:k=skin(front,flip(rad(angle*.75)))
                else:k=skin(front,flip(math.copysign(pi/2,angle))).lerp(nose(front),(v-120)/60)
                out.append(k.lerp(gap(rad(angle),front-.011,1.104),f)+F*.011*sin(f*pi))
            return out
        strip('Cheek',[annulus(f) for f in span(0,1,11)],a.paint,E,None,True)
        def edge(x,m):return [gap(t,front+x,m) for t in span(-pi,pi,92)[:-1]]
        strip('Inlet lip',[edge(x,m) for x,m in [(-.011,1.104),(-.017,1.056),(-.018,1.028),(-.016,1),(-.005,.978)]],a.paint,E,None,True)
        strip('Cooling throat',[edge(-.005,.978),edge(.045,.9),edge(.09,.8),edge(.093,.002)],'black',E,None,True)
        if a.ss:
            # Twin raised induction ducts on the removable cover (IPC 71-10).
            def duct(t,f):
                return skin(mix(rim+.052,aft-.017,f),flip(1.083+.155*cos(t)*(.96-.33*f)),.004+(.004+.034*(1+sin(t)))*(1-f))
            strip('Duct',[[duct(u,f) for u in span(0,tau,34)[:-1]] for f in span(0,1,21)],'sun',E,key,True)
            strip('Snorkel throat',[[duct(t,f) for t in span(0,tau,34)[:-1]] for f in (.002,.063)],'black',E,key,True,True)
        else:
            for x in span(front+.222,front+.482,7):
                for col,e,dt in [('pearl',.016,.019),('ash',.017,.004)]:
                    rail('Cowl outlet',[skin(x+.116*(q-.292)+dt,flip(-q),e) for q in span(.285,.605,13)],.008,col,E)
        def join(q):
            if q>=0:
                return P(last,j*.375*cos(q),a.sill+.066*sin(q))
            z=a.sill+(a.sill-.837)*sin(q)
            return side(j,last,z)
        strip('Boot transition',[[skin(last,flip(u)).lerp(join(u),v)+F*(.0015*cos(pi*v))
            for u in span(-pi*.5,pi*.5,68)] for v in span(0,1,6)],a.paint,E)
    base=nose(front+.041)-U*.205
    for col,r,x in [(a.paint,.098,.042),('graphite',.084,.044),('black',.079,.045)]:
        pad('Air box',base+F*x,F,Y,U,.029,r,r*.756,col,E)
    if not a.ss:
        pad('Chin',nose(front+.366)-U*.407,F,Y,U,.252,.115,.144,'pearl',E)
    p=skin(aft-.132,-1.215)+U*.053
    u=(-.68*F-U).normalized()
    strip('Exhaust',[[p+u*z+r*(Y*sin(t)+u.cross(Y)*cos(t)) for t in span(0,tau,34)[:-1]]
        for z,r in [(0,.039),(.218,.039),(.218,.033),(.145,.033)]],'steel',E,None,True)
    bolt('Outlet',p+u*.143,u,.035,.009,'black')
    pad('Firewall',nose(a.cow)-U*.158,F,Y,U,.012,.277,.29,'metal',E)

def install(cfg):
    global a,ps
    a=cfg
    ps=.191 if a.ss else .235
    airscrew()
    boxer()
    bonnet()
