"""TV3-117VMA-SBM1 installation and six-blade AV-140-100.
Three-view and photos of RA-41252. Section twist, access panel travel and
visible plumbing are illustrative, not installation or performance data.
"""
from regional_gear import *
from regional_wing import loft

STATION=7.208
OFFSET=4.12
HEIGHT=3.36
RADIUS=1.86
PART='engine'

def propeller(y,tag):
    pivot=P(STATION,y,HEIGHT)
    shaft='prop_'+tag
    spin(shaft,pivot,(-1,0,0),240,PART)
    d.RIG[shaft]['parkTurns']=7
    cone=[(-.804,.005),(-.779,.046),(-.656,.144),(-.519,.214),(-.381,.265),
        (-.241,.296),(-.078,.316),(.128,.319),(.178,.313)]
    for a,b,m in [(-.804,-.391,'chrome'),(-.391,-.385,'steel'),(-.385,.178,'milk')]:
        loft('AV spinner',[[P(STATION+s,y+r*cos(q),HEIGHT+r*sin(q)) for q in span(0,tau,56)[:-1]]
             for s in span(a,b,23) for r in c.profile(cone,s)],m,PART,shaft,(a<-.8,b>0))
    rod('Prop drive',P(STATION+.178,y,HEIGHT),P(7.411,y,HEIGHT),.249,'graphite',PART,shaft,48)
    # A fixed collar around the drive shaft fills the gap under the gearbox.
    loft('Reduction casing',[[P(s,y+r*cos(a),HEIGHT+r*sin(a)) for a in span(0,tau,56)[:-1]]
         for s,r in [(7.413,.004),(7.413,.252),(7.401,.256),(7.401,.304),(7.457,.329),(7.642,.361),(7.813,.377)]],'milk',PART,None,(False,False))
    # radial station / chord / tangential centre / local geometric pitch.
    plan=[(.292,.125,0,39),(.352,.156,.006,38),(.478,.217,.006,35),(.756,.282,.009,30),
          (1.107,.308,.014,24),(1.38,.311,.026,19),(1.585,.279,.034,15),
          (1.735,.222,.017,12),(1.819,.151,-.011,10),(1.851,.094,-.029,10),(1.86,.051,-.036,10)]
    for i in range(6):
        theta=tau*i/6+rad(72)
        radvec=Vector((0,cos(theta),sin(theta)))
        chordvec=radvec.cross(Vector(XAX))
        beta='beta_'+shaft+'_'+str(i)
        blade=shaft+'_'+str(i)
        joint(beta,pivot,radvec,rad(33),'reverse',PART,shaft)
        joint(blade,pivot,radvec,rad(-71),'pitch',PART,beta)
        rod('Pitch bearing',pivot+radvec*.282,pivot+radvec*.344,.091,'graphite',PART,beta,28)
        rod('Pitch collar',pivot+radvec*.333,pivot+radvec*.349,.092,'steel',PART,beta,28)
        def section(r):
            w,d0,angle=c.profile(plan,r)
            pitch=rad(angle)
            def vertex(u,face):
                f=(.5-u)*w+d0
                h=face*(w*d.naca(u,.083+.171*(1-clamp(r/1.1))**2)+.0016)
                dx=f*sin(pitch)+h*cos(pitch)
                tangent=f*cos(pitch)-h*sin(pitch)
                return pivot+radvec*min(r,math.sqrt(RADIUS**2-tangent**2))+Vector(XAX)*dx+chordvec*tangent
            return vertex
        # Curved yellow tip and abrasion strip as part of the loft, no decals.
        for a,b,u0,u1,m in [(.34,1.229,0,.196,'rubber'),(.34,1.229,.196,1,'navy'),
                (1.229,1.86,0,.064,'alloy'),(1.229,1.86,.064,None,'gold'),(1.229,1.86,None,1,'navy')]:
            def row(r):
                sep=.1+.9*(1-math.sqrt(max(0,1-clamp((r-1.432)/.306)**2)))
                pts=ease(u0 if u0 is not None else sep,u1 if u1 is not None else sep,9)
                v=section(r)
                return [v(u,1) for u in pts]+[v(u,-1) for u in pts[::-1]]
            # Share the same radial vertices on both sides of each colour
            # boundary. Close the yellow field at the trailing edge.
            grid=ease(a,b,26) if a<1 else ease(a,1.738,27)
            if a>1 and u0 is not None:grid+=ease(1.738,b,10)[1:]
            loft('AV scimitar',[row(r) for r in grid],m,PART,blade,(a==.34,grid[-1]==1.86))

def core(y):
    z=3.071
    def ring(name,x,b,r,r2,m):
        loft(name,[[P(s,y+t*cos(a),z+t*sin(a)) for a in span(0,tau,32)[:-1]] for s,t in [(x,r),(b,r2)]],m,PART)
    ring('Powerplant Output gearbox',7.824,8.194,.291,.321,'slate')
    ring('Powerplant Compressor case',8.184,8.675,.246,.274,'graphite')
    ring('Powerplant Free turbine',8.644,8.837,.285,.231,'steel')
    for k in range(7):
        s=8.229+k*.062
        r=mix(.26,.288,k/7)
        ring('Powerplant Band clamp',s,s+.012,r,r,'chrome')
    for v in (-1,1):
        for z1,m,l in [(3.233,'brass',0),(3.162,'alloy',.03),(2.941,'steel',-.032)]:
            rail('Powerplant Oil return',[P(s,y+v*f,z1+h) for s,f,h in [(7.958,.131,.036),(8.074,.331,.036),
                (8.139,.344,l),(8.524,.344,l),(8.612,.231,0)]],.013,m,PART)
        rod('Powerplant Accessory drive',P(8.093,y+v*.193,2.843),P(8.455,y+v*.193,2.843),.066,'dusk',PART,None,24)
        rod('Powerplant Filter',P(8.47,y+v*.204,2.83),P(8.554,y+v*.204,2.83),.058,'brass',PART,None,20)

def nacelle(j,tag):
    y=j*OFFSET
    shape=[(7.432,.329,3.354,.331),(7.498,.385,3.248,.453),(7.611,.436,3.161,.578),
           (7.813,.484,3.136,.61),(7.963,.507,3.145,.614),(8.768,.507,3.145,.614),
           (9.08,.439,3.25,.493),(9.28,.385,3.33,.412),(9.413,.317,3.367,.362),(9.861,.125,3.541,.195)]
    def point(s,a,h=0):
        w,z,r=c.profile(shape,s)
        return P(s,y+(w+h)*cos(a),z+(r+h)*sin(a))
    def band(name,a,b,m,u=0,v=tau,key=None,h=0,n=14):
        strip(name,[[point(s,t,h) for t in span(u,v,max(10,round(64*(v-u)/tau)))]
                   for s in span(a,b,n)],m,PART,key)
    # Fold a continuous ring back into a deep lower inlet, below the shaft.
    def mouth(u):
        row=[]
        for t in span(0,tau,64)[:-1]:
            p=P(7.466,y+.163*cos(t),2.832+.167*sin(t))
            a=point(7.781,t)
            # The spinner seat is advanced well ahead of the lower inlet.
            x=.161+.017*sin(t)
            row.append(p.lerp(a,u)+Vector((x*sin(pi*u),0,0)))
        return row
    strip('Chin return',[mouth(u) for u in ease(0,1,27)],'white',PART,None,True)
    def throat(s,r,z):
        return [P(s,y+r*cos(t),z+(r+.004)*sin(t)) for t in span(0,tau,48)[:-1]]
    for a,b,m in [((7.466,.163,2.832),(7.439,.148,2.832),'chrome'),
                   ((7.439,.148,2.832),(7.487,.132,2.832),'steel'),
                   ((7.487,.132,2.832),(7.812,.124,2.83),'gasket')]:
        loft('Intake lip',[throat(*a),throat(*b)],m,PART,None,(False,b[0]>7.8))
    # Offset oil-cooler mouth with a rolled lip and a recessed dark throat.
    # Follow the outer cheek of each nacelle beneath the reduction gear.
    def scoop(s,r,h,l):
        pts=[]
        for a in span(0,tau,40)[:-1]:
            v=cos(a)
            u=sin(a)
            pts.append(P(s+.041*v,y+j*(l+r*v),2.914+h*u*(1+.36*v)))
        return pts
    rims=[(7.573,.092,.137,.491),(7.59,.103,.148,.495),
          (7.759,.102,.135,.487),(7.878,.083,.117,.456),(7.912,.036,.076,.432)]
    loft('Cooler fairing',[scoop(*r) for r in rims],'milk',PART,None,(False,True))
    throat=(7.575,.078,.12,.491)
    loft('Cooler rim',[scoop(*r) for r in [rims[0],throat]],'chrome',PART,None,(False,False))
    loft('Oil cooler',[scoop(*r) for r in [throat,(7.63,.065,.105,.5)]],'gasket',PART,None,(False,True))
    core(y)
    band('Intake cowling',7.781,7.963,'white')
    # Longitudinal hinges move each side cover away from the wing.
    for v in (1,-1):
        side='inner' if v*j<0 else 'outer'
        t='cover_'+tag+'_'+side
        def local(a):return a if v>0 else pi-a
        a,b=sorted([local(-1.107),local(.416)])
        pivot=point(7.963,local(.416),.009)
        joint(t,pivot,XAX,rad(69*v),'engine_access',PART)
        band('Service cowl',7.971,8.759,'milk',a+.012,b-.012,t)
        for alpha in (a+.012,b-.012):
            strip('Cowl edge',[[point(s,alpha,h) for h in (0,-.019)] for s in (7.971,8.759)],'alloy',PART,t)
        for s in (7.971,8.759):
            strip('Cowl rim',[[point(s,alpha,h) for h in (0,-.019)] for alpha in span(a+.012,b-.012,23)],'alloy',PART,t)
        for s in [8.092,8.552]:
            rod('Hinge knuckle',point(s,local(.416),.009),point(s+.123,local(.416),.009),.008,'steel',PART)
            rod('Flush latch',point(s,local(-.956),.007),point(s+.084,local(-.956),.007),.012,'steel',PART,t)
        for s in (7.957,8.774):
            band('Fire ring',s-.009,s+.009,'steel',a,b,None,-.028,1)
    band('Nacelle crown',7.963,8.768,'white',.416,pi-.416)
    band('Nacelle keel',7.963,8.768,'white',pi+1.107,tau-1.107)
    band('Aft case',8.768,9.861,'ice',n=28)
    # Close the underside of the rear body behind the pylon.
    row=[point(9.861,a) for a in span(0,tau,64)[:-1]]
    mesh('Aft endplate',row,[tuple(range(len(row)))],'ice',PART,None,False)
    for a,b,m in [(7.826,7.938,'graphite'),(8.382,8.464,'steel')]:
        v=0 if j>0 else pi
        # Inspection ports, the aft one travels with the panel.
        band('Case vent',a,b,m,v+.104*j-.066,v+.104*j+.066,None if a<8 else 'cover_'+tag+'_outer',.004,3)
    # Flared pylon chord merges into the high wing.
    loft('Nacelle saddle',[[P(s,y+w*cos(a),z+h*sin(a)) for a in span(0,tau,32)[:-1]]
       for s,w,z,h in [(8.193,.32,3.684,.143),(8.487,.447,3.647,.168),(9.121,.363,3.604,.172),(9.768,.157,3.614,.119)]],'ice',PART)
    # Lower aft outlet. Form the lip around a separate black return.
    def jet(s,z,a,b):
        return [P(s+.45*b*sin(t),y+a*cos(t),z+b*sin(t)) for t in span(0,tau,38)[:-1]]
    for a,b,m in [((8.855,2.853,.246,.181),(9.124,2.701,.227,.143),'steel'),
            ((9.124,2.701,.227,.143),(9.281,2.66,.211,.132),'graphite'),
            ((9.281,2.66,.211,.132),(9.277,2.659,.193,.114),'chrome'),
            ((9.277,2.659,.193,.114),(9.16,2.691,.159,.076),'gasket')]:
        loft('Lower exhaust',[jet(*a),jet(*b)],m,PART,None,(False,m=='gasket'))

def geometry():
    for j,tag in SIDES:
        propeller(j*OFFSET,tag)
        nacelle(j,tag)
