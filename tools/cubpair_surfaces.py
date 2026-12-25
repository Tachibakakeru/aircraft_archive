"""CC11 and CC19 wing, empennage and rigging. Measure with the tail raised."""
from cubpair_frame import *
from an28_surfaces import loft,tabrow
W,HT,VT,WT='wing','hstab','vstab','wingtip'

def plan(a):
    # Area of the centre rectangle plus a semi-ellipse at either tip.
    b=a.B/2
    if a.ss:
        c0=63*.0254
        l=(b-179*.09290304/(2*c0))/(1-pi/4)
        return c0,b-l,2.056
    l=.533
    return 174.8*.09290304/(2*(b-l+pi*l/4)),b-l,2.208

def wing(a,j,t):
    chord,last,split=plan(a)
    root=.412
    al=.731 if a.ss else .712
    flap=.763 if a.ss else .739
    slope=math.tan(rad(.75 if a.ss else 1.12))
    def mid(y,x,z=0):
        return P(a.wing+chord*x,j*y,a.roof+.095+slope*y+.043*(.3-x)+z)
    def pt(y,x,k):
        tc=.14 if a.ss else .132
        return mid(y,x,chord*(.109*x*(1-x)+k*(.001+d.naca(x,tc))))
    def row(y,r,s,f=pt):return tabrow(lambda x,k:f(y,x,k),r,s,28)
    for start,end,cut in ((.327,root,1),(root,split,flap),(split,last,al)):
        for r,s,col in ((.00001,.047,a.paint),(.047,cut,'cloth' if a.ss else 'pearl')):
            loft('Spar box',[row(y,r,s) for y in span(start,end,25)],col)
        if end==root:continue
        for y in span(start+.092,end-.127,9 if end==split else 14):
            for l in [-1,1]:
                strip('Rib tape',[[pt(y+o,x,l)+U*l*h for x in ease(.052,cut-.006,28)]
                    for o,h in ((-.013,.0005),(-.006,.002),(.006,.002),(.013,.0005))],'ice',W)
        for y in span(start+.017,end-.02,17 if end==split else 26):
            for sign in (-1,1):
                p=pt(y+sign*.019,.08,1)
                q=pt(y+sign*.011,.103,1)
                d.extrude('Vortex generator',[p-U*.002,q-U*.002,q+U*.014,p+U*.009],.0019*Y,'metal',W)
    # Narrow wrap at the inboard leading edge accommodates both windows.
    loft('Root cuff',[row(y,.0002,.996) for y in (.315,.332,.342)],a.paint)
    def tip(f,x,l):
        factor=math.sqrt(max(.0001,1-f*f))
        return mid(last+f*(a.B/2-last),mix(.5,x,factor),factor*chord*(.109*x*(1-x)+l*(.001+d.naca(x,.137))))
    loft('Tip bow',[row(f,.00001,1,tip) for f in ease(0,1,48)],a.paint,WT)
    v=tip(.511,.009,1)
    pad('Nav socket',v,F,Y,U,.054,.054,.041,'ash',WT)
    pad('Nav lens',v+F*.025,F,Y,U,.056,.042,.035,'maple' if j>0 else 'green',WT)
    p=pt(last-.186,.001,1)
    pad('Landing light',p,F,Y,U,.021,.103,.037,'metal',WT)
    for y in [-.045,.045]:
        boss('Reflector',p+Y*y+F*.02,F,.032,.012,'lamp',part=WT)
        boss('Optic',p+Y*y+F*.026,F,.019,.01,'pearl',part=WT)
    p=pt(.907,.546,1)
    boss('Fuel cap',p,U,.049,.012,'metal',part=W)
    boss('Filler',p+U*.009,U,.033,.008,'dural',part=W)
    # V struts and jury struts.
    anchor=P(a.door-.194,j*.318,.818)
    for i,x in enumerate((.174,.631)):
        q=pt(3.272,x,-1)+U*.022
        col='slate' if not a.ss else 'sun'
        spar('Lift strut',anchor,q,.051,.018,col,W)
        bolt=anchor.lerp(q,.966)
        pad('Strut shoe',q,F,Y,U,.067,.056,.047,col,W)
        p=anchor.lerp(q,.492)
        r=pt(abs(p.y),x,-1)+U*.016
        pin('Jury strut',p,r,.011,'metal',part=W)
        if i:pin('Jury brace',prev,p,.012,'graphite',part=W)
        prev=p
    pad('Lift fitting',anchor,F,Y,U,.081,.064,.054,'ash',W)

    for outer,start,end,cut in ((False,root+.019,split-.011,flap),(True,split+.013,last-.017,al)):
        key=('aileron_' if outer else 'flap_')+t
        gseries=outer and not a.ss
        pivot=cut+(.010 if gseries else .008)
        def hinge(y):return mid(y,pivot,-.009 if gseries else .005 if outer else -.083)
        ax=(hinge(end)-hinge(start)).normalized()*j
        if outer:
            down=1 if a.ss else .7
            joint(key,hinge(start),ax,rad(-j*(18 if a.ss else 20)),'ailerons',W,
                motion=[(-1,-1 if j>0 else -down),(0,0),(1,down if j>0 else 1)])
        else:
            joint(key,hinge(start),ax,rad(-50 if a.ss else -46),'flaps',W)
        def trailing(y,x,l):
            f=clamp((x-cut-.017)/.039)
            return mid(y,x,chord*(.104*x*(1-x)+l*(.0013+d.naca(x,.132 if gseries else .129)*math.sqrt(f*(2-f)))))
        loft('Aileron' if outer else 'Trailing flap',[row(y,cut+.017,1,trailing)
                  for y in span(start,end,39)],a.paint if not a.ss else 'cloth',W,key)
        for y in span(start+.11,end-.093,7 if outer else 5):
            strip('Control rib',[[trailing(y+o,x,1)+U*h for x in span(cut+.049,.993,19)]
                for o,h in ((-.009,.0006),(0,.002),(.009,.0006))],'ice',W,key)
        for y in (start+.06,(start+end)/2,end-.064):
            p=hinge(y)
            boss('Pivot',p,ax,.009,.054,'steel',key,W)
            for o in (-.021,.021):
                q=p+o*ax
                foot=mid(y,cut-.048,-.042)+o*ax
                if outer:
                    elbow=mid(y,cut-.013,-.009)+o*ax
                    pin('Bracket',q,elbow,.004,'steel',part=W)
                    pin('Horn foot',elbow,foot,.005,'steel',part=W)
                else:pin('Bracket',q,foot,.006,'steel',part=W)
            pin('Hinge strap',p,mid(y,cut+.084,-.012),.009,'metal',key,W)
        # Visible bellcrank. CC19 has pushrod ailerons. CC11 has exposed cable horns.
        p=hinge(start+(.434 if outer else .712))
        for sig in ([-1,1] if outer and a.ss else [-1]):
            n=p+sig*.121*U-.089*F
            pin('Control horn',p-.076*F,n,.009,'metal',key,W)
            boss('Control pin',n,Y,.011,.033,'steel',key,W)
            pin('Diagonal',n,p-F*.157,.006,'steel',key,W)

def tail(a,j,t):
    # The trim screw changes stabilizer incidence about its rear tube.
    x=a.tail-.05
    hz=1.54
    b=1.4986 if a.ss else 1.584
    chord=.686 if a.ss else .756
    mid=x+.011
    def hp(s,y,z=0):return P(s,j*y,hz+.04366*(s-x)+z)
    g='trim_'+t
    k='elev_'+t
    up,dn=(2.5,4) if a.ss else (4.9,2.5)
    joint(g,hp(x,.144),Y,rad(-up),'trim',HT,motion=[(-1,-dn/up),(0,0),(1,1)])
    joint(k,hp(x+.02,.144),Y,rad(25),'elevators',HT,g,motion=[(-1,-.6),(0,0),(1,1)])
    def root(y):return x-chord*math.sqrt(max(.001,1-(y/(b+.025))**2))
    def edge(y):return x+.499*math.sqrt(max(.001,1-(y/b)**2))-.31*max(0,1-y/.329)
    def section(y,back):
        l,r=(x+.036,edge(y)) if back else (root(y),x+.001)
        return tabrow(lambda s,q:hp(s,y,q*(.0043+.018*sin(pi*((s-l)/(r-l)))**.44)),l,r,23)
    for back,key in [(False,g),(True,k)]:
        start,end=(.169,b-.006) if back else (.142,b)
        loft('Elevator' if back else 'Stabilizer',[section(y,back) for y in ease(start,end,54)],'cloth' if a.ss else 'pearl',HT,key)
        for y in span(.32,b-.14,5):
            line=section(y,back)[:24]
            rail('Tail rib',[v+U*.0004 for v in line],.0022,'ice',HT,key)
    for y in (.278,.803,b-.267):
        p=hp(x+.02,y)
        boss('Tube pivot',p,Y,.011,.062,'metal',k,HT)
        pin('Elevator ferrule',p,p-F*.064,.007,'metal',k,HT)
        for o in [-.022,.022]:
            pin('Stabilizer clip',p+Y*o,p+Y*o+F*.063,.005,'steel',g,HT)
    p=hp(x,.15)
    pin('Trim pin',p,p-Y*j*.106,.014,'metal',g,HT)
    boss('Tail beam',p-Y*j*.088,Y,.024,.102,'metal',part=HT)
    for z0 in (.188,.86):
        # Bracing wires attach to the rear torque tube. Leave the central
        # fuselage boot fixed while the outer anchor rotates about this tube.
        q=P(x-.073,0,1.133+z0 if z0<.2 else 1.31+z0)
        p=hp(x,.964)
        out=p+U*(.032 if z0>.5 else -.032)
        pin('Stay',out,q,.0044,'metal',part=HT)
        pin('Adjuster',out.lerp(q,.039),out.lerp(q,.136),.009,'metal',part=HT)
        pin('Stay lug',p,out,.011,'metal',g,HT)
    # Tailplane trim jack shroud.
    pad('Trim boot',P(x-.481,j*.081,1.529),F,Y,U,.065,.046,.103,'ash',HT)

def vertical(a):
    x=a.tail
    peak=a.H
    leading=[(1.525,4.801 if a.ss else 4.811),(1.699,5.265),(1.919,x-.673),
        (2.217,x-.459),(2.388,x-.302),(peak-.079,x-.153),(peak-.066,x-.061)]
    def hinge(z):return x+.023-.028*(z-1.504)
    def start(z):return min(c.profile(leading,z)[0],hinge(z)-.069)
    def foilrow(z,l,r,thick):
        return tabrow(lambda s,k:P(s,k*(.003+thick*math.sqrt(max(0,sin(pi*(s-l)/(r-l))))),z),l,r,25)
    def fin(z):return foilrow(z,start(z),hinge(z)-.022,.026)
    def panel(z):
        v=(z-1.505)/(peak-1.505)
        h=hinge(z)+.017
        aft=[(1.348,x+.122),(1.421,x+.56),(1.512,a.L-.067),
             (1.73,a.L),(1.94,a.L-.051),(2.207,a.L-.188),
             (peak-.14,a.L-.416),(peak-.04,a.L-.623),(peak-.008,x+.106),(peak,x+.064)]
        return foilrow(z,h,c.profile(aft,z)[0],.019*min(1,(1.007-v)**.358*2.51))
    primary='slate' if a.ss else 'pearl'
    loft('Fin',[fin(z) for z in ease(1.552,peak-.066,69)],a.paint,VT)
    q=P(hinge(1.501),0,1.501)
    axis=(P(hinge(2.201),0,2.201)-q).normalized()
    joint('rudder',q,axis,rad(25),'rudder',VT,motion=[(-1,-1 if a.ss else -.9),(0,0),(1,1)])
    loft('Rudder',[panel(z) for z in ease(1.348,peak,87)],primary,VT,'rudder')
    for z in [1.781,2.034,2.346]:
        rail('Rudder rib',[p for p in panel(z)[:26]],.0023,'metal' if a.ss else 'ice',VT,'rudder')
        p=P(hinge(z),0,z)
        boss('Rudder pivot',p,axis,.012,.064,'steel','rudder',VT)
        pin('Hinge ear',p,p-F*.064,.006,'metal','rudder',VT)
        pin('Pivot socket',p,p+F*.063,.007,'metal',part=VT)
    for j,t in SIDES:
        # Keep the rudder marking on the moving skin.
        stencil('SS' if a.ss else 'XCub',lambda u,v:P(x+.238+j*(u-.5)*.316,.026*j,1.926+.121*v),
            'sun' if a.ss else 'ash',VT,'rudder')
        stencil('CARBON CUB' if a.ss else 'N200XC',lambda u,v:side(j,4.613+j*(u-.5)*1.108,1.254+v*.119+.031*j*(u-.5),.008),
            'ash' if a.ss else 'black')
    pad('Tail lamp',P(a.L-.023,0,1.729),F,Y,U,.023,.023,.021,'lamp',VT,'rudder')

def install(a):
    for j,t in SIDES:
        wing(a,j,t)
        tail(a,j,t)
    vertical(a)
