"""Extra NG. AEIO-580-B1A installation, three-blade C198-25.
D-EXNG nose bowl, cooling lips, chin screen, six headers into one collector.
"""
from extrang_frame import *
E='engine'
def bolt(n,p,f,r,w,col,k=None,nside=24):boss(n,p,f,r,w,col,k,E,nside)
def radial(v):return Y*cos(v)+U*sin(v)
def nose(s):return P(s,0,a.hub)
def ring(name,profile,col,k=None):
    strip(name,[[nose(s)+radial(u)*r for u in span(0,tau,64)[:-1]] for s,r in profile],col,E,k,True,True)

def airscrew():
    key='prop'
    p=nose(ps)
    spin(key,p,F,697,E)
    ring('Spinner',[(f*(ps+.099),.178*sin(f**.934*pi/2)+.001) for f in span(0,1,48)],'ruby',key)
    bolt('Back plate',p-F*.105,F,.18,.009,'ash',key,60)
    bolt('Prop shaft',nose(ps+.16),F,.057,.106,'metal',key)
    for i in range(9):
        u=radial(tau*i/9+.17)
        bolt('Cap screw',p-F*.082+u*.178,u,.004,.01,'dural',key,8)
    # Slightly raked, nearly square red tips. Longitudinal blade twist.
    profile=[(.18,.035,.032,0),(.28,.047,.024,0),(.469,.086,.014,.004),
        (.683,.105,.014,.009),(.812,.094,.012,.003),(.977,.075,.008,-.009),(1,.072,.006,-.009)]
    for i in range(3):
        v=radial(pi/2+i*tau/3)
        w=F.cross(v)
        k='pitch_'+str(i)
        joint(k,p,v,rad(21),'pitch',E,parent=key)
        bolt('Pitch socket',p+v*.183,v,.044,.039,'metal',key)
        bolt('Pitch cuff',p+v*.207,v,.035,.026,'prop',k)
        def at(f,x):
            h,r,dz=c.profile(profile,f)
            dst=.213+(f-.18)/.82*(a.prop/2-.213-.00322)
            angle=rad(13+48*(.76-f)**3+22*(.76-f))
            return p+v*dst+(w*cos(angle)+F*sin(angle))*(h*cos(x)+dz)+(F*cos(angle)-w*sin(angle))*(r*sin(x)*(1-.24*cos(x)))
        for l,h,m in ((.18,.88,'prop'),(.88,.895,'ruby'),(.895,.921,'prop'),(.921,1,'ruby')):
            strip('Prop blade',[[at(f+.008*cos(t)*math.sin(pi*f)**.6,t) for t in span(0,tau,36)[:-1]]
                for f in span(l,h,61 if l<.2 else 8)],m,E,k,True,True)
        rail('Erosion strip',[at(f,0) for f in span(.27,.998,41)],.001,'dural',E,k)

def boxer():
    mark=len(d.OBJECTS)
    mid=1.068
    core=nose(mid)
    end=a.cow-.038
    bolt('Drive',nose(ps+.291),F,.074,.154,'alloy')
    pad('Crankcase',core,F,Y,U,.311,.104,.093,'metal',E)
    pad('Oil pan',core-U*.113,F,Y,U,.266,.118,.062,'ash',E)
    bolt('Starter',nose(mid+.324)-U*.07,F,.051,.164,'slate')
    for j,t in SIDES:
        bolt('Accessory',nose(mid+.341)+Y*j*.127,F,.055,.116,'ash')
        for i in range(3):
            p=core+F*(.202-i*.202+j*.021)
            bolt('Cylinder',p+Y*.185*j,Y,.078,.183,'steel')
            for q in span(.115,.281,15):
                bolt('Cooling fin',p+Y*q*j,Y,.087,.005,'metal',None,32)
            pad('Rocker cover',p+Y*j*.304,F,Y,U,.082,.028,.067,'ruby',E)
            pad('Valve stamp',p+Y*j*.332,F,Y,U,.046,.005,.019,'graphite',E)
            for l in [-1,1]:
                for r in [-1,1]:
                    bolt('Rocker screw',p+Y*.333*j+F*.058*l+U*.048*r,Y,.006,.009,'dural',None,6)
                pin('Push rod',p+F*.046*l-Y*(-j*.082)-U*.102,p+F*.049*l+Y*.266*j-U*.046,.009,'chrome',part=E)
            rail('Header',[p+Y*y*j-U*z for y,z in ((.247,.044),(.234,.135),(.204,.192),(.141,.236))],.022,'bronze',E)
            rail('Ignition lead',[p+Y*y*j+U*z for y,z in ((.086,.087),(.164,.114),(.261,.092),(.289,.042))],.005,'black',E)
        pad('Cooling plenum',core+U*.093+Y*.206*j,F,Y,U,.306,.131,.032,'slate',E)
        for x in span(-.27,.27,6):
            bolt('Screw',core+U*.13+Y*.257*j+F*x,U,.008,.008,'steel')
        for k in (-1,1):
            pin('Bearer',nose(end)+Y*j*.211+U*(.15*k-.072),core-F*.263+Y*j*.084-U*.06,.012,'metal',part=E)
        bolt('Exhaust collector',core+Y*j*.143-U*.236,F,.032,.612,'bronze')
        rail('Secondary header',[core+Y*.143*j-U*.236-F*.234,nose(1.414)+Y*.092*j-U*.321,nose(1.468)-U*.389],.029,'bronze',E)
    bolt('Exhaust manifold',nose(1.458)-U*.386,F,.06,.097,'ash')
    for ob in d.OBJECTS[mark:]:ob.name='Powerplant '+ob.name


def bonnet():
    front=.586
    last=a.cow
    rim=.71
    back=last-.029
    shape=[(front,.352,.178,.292),(.646,.401,.202,.356),(.79,.429,.236,.421),
           (1.112,.445,.272,.504),(1.368,.426,.286,.53),(last,.408,.295,.54)]
    def skin(x,u,e=0):
        w,h,b=c.profile(shape,x)
        z=lam(sin(u),.787 if sin(u)>0 else .805)
        t=lam(cos(u),.796)
        # Wide shoulders, narrowing under the air-cooled flat six.
        return nose(x)+Y*(t*(w+e)*(1+min(0,z)*(.172+.05*(last-x))))+U*z*((h if z>=0 else b)+e)
    key='top_cover'
    slide(key,'engine_access',E,U*.621)
    def cover(n,x,y,u,v,k=None):
        strip(n,[[skin(s,t) for s in span(x,y,48)]+[skin(s,t,-.006) for s in span(y,x,48)]
            for t in span(u,v,53)],'alu',E,k,True,True)
    cover('Lower bowl',front,last,pi,tau)
    cover('Fixed rim',front,rim,0,pi)
    cover('Firewall lip',back,last,0,pi)
    cover('Upper cowl',rim+.005,back-.005,.012,pi-.012,key)
    for j,t in SIDES:
        def flip(v):return v if j==1 else pi-v
        for s in span(rim+.049,back-.041,7):
            bolt('Fastener',skin(s,flip(.051)),Y,.005,.008,'dural',key)
        def rimpt(u,x,m):
            h=lam(sin(u),.417)*m
            return nose(x)+Y*j*(.254+.081*lam(cos(u),.461)*m+.014*h)+U*(.042+.055*h)
        def annulus(f):
            out=[]
            for angle in span(-180,180,96)[:-1]:
                v=abs(angle)
                if v<=120:k=skin(front,flip(rad(angle*.75)))
                elif v<=150:
                    k=skin(front,flip(math.copysign(pi/2,angle))).lerp(nose(front)+U*math.copysign(.081,angle),(v-120)/30)
                else:k=nose(front)+.081*radial(flip(math.copysign((180-v)*pi/60,angle)))
                out.append(k.lerp(rimpt(rad(angle),front-.011,1.112),f)+F*.009*sin(f*pi))
            return out
        strip('Cheek',[annulus(f) for f in span(0,1,16)],'alu',E,None,True)
        def edge(x,m):return [rimpt(t,front+x,m) for t in span(-pi,pi,96)[:-1]]
        strip('Upper inlet lip',[edge(x,m) for x,m in [(-.011,1.112),(-.017,1.059),(-.018,1.026),(-.015,1),(-.006,.98)]],'alu',E,None,True)
        strip('Cooling throat',[edge(-.006,.98),edge(.044,.9),edge(.096,.7),edge(.099,.007)],'black',E,None,True)
        pad('Divider',nose(front+.015)+Y*j*.215+U*.038,F,Y,U,.024,.055,.006,'ruby',E)
        for l,h,k in ((front,rim,None),(rim+.005,back-.005,key),(back,last,None)):
            strip('Scarlet deck',[[skin(s,pi/2+j*t,.002) for t in span(0,mix(.526,.25,(s-front)/(last-front)),19)]
                for s in span(l,h,32)],'ruby',E,k)
        for f0,f1,col in ((0,1,'shade'),(.07,.52,'prop')):
            strip('Cheek decal',[[skin(s,flip(-(.01+(.082+.382*sin(pi*f))*(1.03-f)*u)),.003 if f0 else .002)
                    for u in span(f0,f1,16)] for f in span(.001,.995,34) for s in (mix(.609,1.543,f),)],col,E)
        def join(u):
            if u<0:return bottom(last,flip(-u))
            return crown(last,flip(u))
        strip('Boot transition',[[skin(last,flip(u)).lerp(join(u),v)+F*(.002*cos(pi*v))
               for u in span(-pi*.5,pi*.5,80)] for v in span(0,1,7)],'alu',E)
        # Rising belly colour line.
        for l,h,mat,r in ((0,1,'ruby',.003),(-.026,0,'prop',.004)):
            strip('Chin band',[[skin(s,flip(-mix(u,pi*.5,t)),r)
                     for t in span(l,h,35)] for f in span(.004,1,34)
                     for s,u in [(mix(.744,last,f),1.56-1.407*(f**.72))]],mat,E)
    base=nose(front+.045)-U*.247
    for n,col,r,x in [('Chin','alu',.104,.026),('Scoop','metal',.084,.057),('Intake','black',.079,.064)]:
        pad(n,base+F*x,F,Y,U,.037,r,r*.591,col,E)
    for i in range(-4,5):
        for j in range(-2,3):
            origin=base+F*.102+Y*.016*i+U*(j+.5*(i%2))*.016
            if abs((j+.5*(i%2))*.016)>.038:continue
            rail('Inlet screen',[origin+.0093*radial(t+pi/6) for t in span(0,tau,6)],.00053,'steel',E)
    p=skin(back-.064,-1.57)+U*.009
    u=(-.51*F-U).normalized()
    strip('Exhaust',[[p+u*z+r*(Y*sin(t)+u.cross(Y)*cos(t)) for t in span(0,tau,38)[:-1]]
          for z,r in [(0,.058),(.125,.06),(.125,.056),(.052,.056)]],'bronze',E,None,True)
    bolt('Outlet',p+u*.051,u,.057,.01,'black')

def install(cfg):
    global ps
    ps=.401
    airscrew()
    boxer()
    bonnet()
