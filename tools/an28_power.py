"""TVD-10B nacelles and three-bladed AV-24AN, An-28. Front gearbox above the intake."""
from an28_frame import *
E='engine'
EY,EZ=2.67,2.64
PROP=2.841
def center(j,s):return P(s,j*EY,EZ)
def radial(a):return Y*cos(a)+Z*sin(a)
def round_part(name,j,profile,col,k=None,n=64):
    strip(name,[[center(j,s)+radial(a)*r for a in span(0,tau,n)[:-1]]
          for s,r in profile],col,E,k,True,profile[0]!=profile[-1])
def bolt(name,p,v,r,h,col,k=None,n=16):
    boss(name,p,v,r,h,col,k,E,n)


def engine(j,t):
    round_part('Firewall',j,[(3.97,.053),(3.973,.319),(4.003,.319),(4.011,.053)],'metal')
    start=len(d.OBJECTS)
    round_part('Gearbox',j,[(2.971,.076),(3.065,.137),(3.131,.149),
        (3.206,.145),(3.248,.114),(3.292,.113)],'metal')
    for s,r in ((3.103,.152),(3.174,.162),(3.288,.126)):
        bolt('Flange',center(j,s),X,r,.012,'alloy',n=40)
    # Gear casing and angled accessory drive.
    oval('Step casing',center(j,3.267)-Z*.165,(.098,.169,.242),'marine',E)
    def p(s):return center(j,s)-Z*.227
    for a,b,r,col in [(3.166,3.264,.169,'metal'),(3.264,3.436,.206,'marine'),
            (3.436,3.552,.193,'metal'),(3.552,3.753,.211,'exhaust'),(3.753,3.941,.184,'graphite')]:
        bolt('Gas path',p((a+b)*.5),X,r,b-a,col,n=54)
        for s in [a+.01,b-.008]:
            bolt('Case band',p(s),X,r+.008,.012,'steel',n=44)
        for i in range(16):
            v=radial(tau*i/16)
            bolt('Stud',p(b-.01)+v*(r+.008),v,.005,.008,'alloy',n=6)
    for i in range(12):
        v=radial(tau*i/12)
        rail('Injector',[p(3.537)+v*.193,p(3.548)+v*.229,p(3.594)+v*.23,p(3.608)+v*.212],.007,'bronze',E)
    for side in (-1,1):
        w=side*Y
        for i in range(3):
            rail('Oil line',[p(s)+w*y+Z*(h-.019*i) for s,y,h in
                [(3.225,.136,.169),(3.302,.215,.174),(3.383,.24,.11),(3.74,.237,.092),
                 (3.844,.231,.139),(3.901,.162,.15)]],.006,'bronze' if i==0 else 'metal',E)
        for i in (0,1):
            bolt('Pump',p(3.723)+w*.132+Z*(.271+.104*i),X,.056,.269,'steel' if i else 'marine',n=23)
        for s,h in [(3.286,.158),(3.832,-.165)]:
            pin('Tie bar',p(s)+w*.206+Z*h,p(3.947)+w*.222+Z*.169,.011,'metal',part=E)
    for ob in d.OBJECTS[start:]:ob.name='Powerplant '+ob.name
    # Oblique turbine exhaust aft of the side covers.
    path=[P(s,j*(EY+y),z) for s,y,z in [(4.028,.204,2.355),(4.066,.242,2.312),
        (4.138,.29,2.221),(4.24,.338,2.197),(4.326,.36,2.186)]]
    axis=(path[-1]-path[-2]).normalized()
    w=axis.cross(Z).normalized()
    u=w.cross(axis)
    def rim(p,f):return [p+f*(.096*w*cos(a)+.072*u*sin(a)) for a in span(0,tau,42)[:-1]]
    strip('Turbine exit',[rim(b,1) for b in path]+[rim(path[-1],.89),rim(path[-2],.89)],'exhaust',E,None,True)
    strip('Tailpipe shadow',[rim(path[-2],.895),rim(path[-3],.812)],'ink',E,None,True,True)

def cowling(j,t):
    # Rounded upper gearbox, recessed circular intake and separate chin cooler.
    round_part('Reduction cowl',j,[(2.975,.162),(2.993,.177),(3.044,.19),(3.113,.212),
        (3.129,.214),(3.129,.181),(3.051,.162),(2.975,.15),(2.975,.162)],'ivory')
    for i in range(21):
        v=radial(i*tau/21)
        bolt('Spinner stud',center(j,3.096)+v*.209,v,.005,.005,'metal',n=8)
    def intake(s,z,w,h,depth):
        def loop(x,y):
            return [P(s+x,EY*j+w*y*cos(t),z+h*y*sin(t)) for t in span(0,tau,52)[:-1]]
        strip('Intake lip',[loop(x,y) for x,y in [(.026,1),(-.008,.973),(-.024,.89),
            (-.02,.812),(0,.779),(depth,.75)]],'lower',E,None,True)
        strip('Intake shadow',[loop(depth,.753),loop(depth+.003,.17)],'graphite',E,None,True,True)
        for x in range(-4,5):
            y=.14*x
            dz=h*math.sqrt(.71**2-y*y)
            q=P(s+depth-.007,EY*j+w*y,z)
            pin('Inlet vane',q-Z*dz,q+Z*dz,.004,'steel',part=E)
    intake(3.024,2.284,.207,.145,.066)
    intake(3.081,2.066,.172,.082,.036)
    # Each section is a rounded rectangle with a high prop axis and a low chin.
    table=[(3.131,.281,.424,2.419),(3.222,.311,.464,2.427),(3.48,.33,.491,2.451),
           (3.773,.342,.506,2.488),(3.962,.344,.508,2.517),(4.19,.324,.467,2.606),
           (4.476,.29,.343,2.732),(4.876,.24,.17,2.891),(5.33,.108,.067,2.923)]
    def pt(s,l,a,u=0):
        w,h,z=c.profile(table,s)
        y=signpow(cos(rad(a)),.751)
        return P(s,EY*j+l*(w+u)*y,z+(h+u)*signpow(sin(rad(a)),.751))
    for l,name in SIDES:
        key='access_'+t+name
        slide(key,'engine_access',E,tuple(l*.543*Y))
        for a,b,col,owner in [(-90,-57,'ivory',None),(-56,-7,'ivory',key),(-7,-3,'gold',key),
                 (-3,1,'azure',key),(1,54,'ivory',key),(55,90,'ivory',None)]:
            def row(phi):
                return [pt(s,l,phi,u) for u in (0,-.011) for s in span(3.131,3.958,15)[::1 if not u else -1]]
            strip('Access' if owner else 'Fixed cowling',[row(a0) for a0 in span(a,b,int(b-a)+3)],col,E,owner,True,True)
        for s in [3.163,3.919]:
            for a in [-51,-21,15,49]:
                v=Y*l*cos(rad(a))+Z*sin(rad(a))
                bolt('Fastener',pt(s,l,a),v,.008,.011,'steel',key,n=10)
        for a,b,col in [(-90,-7,'ivory'),(-7,-3,'gold'),(-3,1,'azure'),(1,90,'ivory')]:
            strip('Nacelle fillet',[[pt(s,l,theta) for theta in span(a,b,int((b-a)*.584)+3)]
                for s in span(3.965,5.33,35)],col,E)
        strip('Front cowl',[[pt(3.127,l,a).lerp(center(j,3.126)+.173*(l*Y*cos(rad(a))+Z*sin(rad(a))),t) for a in span(-90,90,76)]
            for t in [0,1]],'ivory',E)

def propeller(j,t):
    p=center(j,PROP)
    key='av24_'+t
    spin(key,p,X,-790,E)
    round_part('Spinner shoulder',j,[(2.596,.008),(2.627,.048),(2.681,.093),(2.758,.128),
          (2.818,.144),(2.846,.149),(2.94,.158),(2.961,.158)],'ivory',key)
    round_part('Spinner tip',j,[(2.591,.006),(2.61,.034),(2.652,.076),(2.706,.109),(2.75,.13)],'dural',key)
    bolt('Backplate',center(j,2.959),X,.16,.009,'steel',key,40)
    for i in range(3):
        u=radial(pi*.5+.318*j+i*tau/3)
        w=u.cross(X)
        k='pitch_'+t+str(i)
        reverse='beta_'+t+str(i)
        # EASA SAS A.091 p.4. At r=1 metre the blade starts at 8°.
        # Positive local rotation reduces pitch, so +24° reaches -16°.
        joint(reverse,p,u,rad(24),'reverse',E,parent=key)
        joint(k,p,u,rad(-75),'pitch',E,parent=reverse)
        bolt('Root fairing',p+u*.155,u,.056,.076,'ivory',key,28)
        bolt('Pitch cuff',p+u*.211,u,.043,.034,'dural',reverse,22)
        table=[(.221,.041,.034,36),(.328,.057,.028,31),(.492,.076,.022,22),
               (.74,.092,.017,13),(1.,.091,.014,8),(1.202,.081,.01,5),
               (1.352,.073,.008,3),(1.392,.068,.007,2.5),(1.399,.063,.006,2.5)]
        def form(r):
            width,h,a=c.profile(table,r)
            a=rad(a)
            v=w*cos(a)+X*sin(a)
            n=X*cos(a)-w*sin(a)
            return [p+u*r+v*width*cos(t)+n*h*(1-.2*cos(t))*sin(t) for t in span(0,tau,32)[:-1]]
        for lo,hi,col in [(.221,1.32,'lower'),(1.32,1.399,'lacquer')]:
            strip('AV24 blade',[form(r) for r in sorted(set(span(lo,hi,35 if lo<1 else 9))|({1.} if lo<1 else set()))],col,E,k,True,True)
        rail('Erosion strip',[form(r)[0] for r in span(.357,1.319,36)],.003,'metal',E,k)
def install():
    for j,t in SIDES:
        engine(j,t)
        cowling(j,t)
        propeller(j,t)
