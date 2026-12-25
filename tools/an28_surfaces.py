"""An-28 braced high wing, two-section inboard interceptors and tip spoilers."""
from an28_frame import *
W='wing'
def loft(name,rows,col,part=W,k=None):
    strip(name,rows,col,part,k,True,True)
def knuckle(p,u,k,part=W):
    boss('Pivot',p,u,.0066,.062,'metal',k,part,14)
    for s in (-1,1):
        boss('Hinge cheek',p+s*.026*u,u,.009,.01,'steel',None,part,14)
def tabrow(fun,a,b,n=16):
    return [fun(x,l) for l in (1,-1) for x in ease(a,b,n)[::l]]
def rodfoil(name,a,b,w,h,col):
    u=(b-a).normalized()
    v=u.cross(X).normalized()
    t=v.cross(u)
    loft(name,[[a.lerp(b,l)+w*cos(x)*t+h*sin(x)*v*(1+.27*cos(x))
                for x in span(0,tau,30)[:-1]] for l in (0,.019,.5,.981,1)],col)


BREAK=3.452
TIP=B*.5
ROOT=39.72/(2*BREAK+1.5*(TIP-BREAK))
ENDCAP=TIP-.142
DIV=6.672
SLAT=7.465
def chord(y):return ROOT*(1-.5*max(0,y-BREAK)/(TIP-BREAK))
def le(y):return 3.946+math.tan(rad(4))*max(y-BREAK,0)
def height(y):return 2.97+math.tan(rad(2))*max(0,y-BREAK)
def wing(j,tag,series38=False):
    # Common An-28 / An-38 high-lift architecture. 38 uses AMM §006 and §027
    # stations, throw stops and strut position, plus striped leading edge boots.
    if series38:
        import an38_frame as airframe
        P=airframe.P
        BREAK,TIP,ROOT=3.25,airframe.B*.5,2.2
        SLAT,DIV=7.27,6.61
        ENDCAP=TIP-.142
        def chord(y):return ROOT*(1-.5*max(0,y-BREAK)/(TIP-BREAK))
        def le(y):return 5.862+math.tan(rad(4))*max(y-BREAK,0)
        def height(y):return 2.972+math.tan(rad(2))*max(0,y-BREAK)
    else:
        import an28_surfaces as base
        P,le,chord,height=base.P,base.le,base.chord,base.height
        BREAK,TIP,ENDCAP,DIV,SLAT=base.BREAK,base.TIP,base.ENDCAP,base.DIV,base.SLAT
    def p(y,f,dz=0):
        return P(le(y)+chord(y)*f,j*y,height(y)+math.tan(rad(4))*chord(y)*(.31-f)+dz)
    def surf(y,f,h,fac=1):
        ch=chord(y)
        return p(y,f,fac*ch*(.067*f*(1-f)+d.naca(f,.145)*h))
    def row(y,b,e):return tabrow(lambda u,z:surf(y,u,z),b,e,28)
    loft('Wing centre',[row(y,0,1) for y in span(0,1.039,8)],'ivory')
    if series38:
        def boot(lo,hi,n,key=None):
            for i in range(n):
                start=mix(lo,hi,i/n)
                end=mix(lo,hi,(i+1)/n)
                strip('Deicer band',[[surf(y,x,t,1.035)+X*.0026 for t in (1,-1)
                       for x in ease(0,.089,14)[::-t]] for y in [start,end]],
                       'graphite' if i%2==0 else 'ivory',W,key)
        boot(1.032,2.427,11)
        boot(3.082,BREAK,2)
    # Do not leave full upper skin beneath a raised spoiler. Cut back to the
    # hinge and span the recessed shelf with ribs and diagonal actuator arms.
    def pocket(a,b,f,g,i):
        key='interceptor_'+tag+str(i)
        q=lambda y:surf(y,f+.008,1)-Z*.008
        u=(q(b)-q(a)).normalized()*j
        joint(key,q(a),u,rad(60 if i==2 else 45),'spoilers',W)
        def support(y):
            return [p(y,x,z) for x,z in [(f,-.014),(g,-.013)]]+[
                surf(y,x,-1) for x in span(g,f,20)]
        loft('Recess floor',[support(y) for y in span(a,b,14)],'metal')
        for y in (a+.014,b-.014,(a+b)/2):
            loft('Spoiler rib',[[p(v,x,z) for x,z in [(f+.015,-.017),(g-.012,-.016),
                (g-.012,-.003),(f+.015,.003)]] for v in (y-.006,y+.006)],'lower')
        for y in (a+.094,b-.094):
            r=q(y)
            knuckle(r,u,key)
            for h in [-.027,.027]:
                pin('Bracket',r+h*u,r+h*u+.057*X-.029*Z,.006,'steel',part=W)
            pin('Spoiler beam',r,r-.067*X,.008,'steel',key,W)
            pin('Hydraulic body',p(y,f+.039,-.008),p(y,g-.047,.012),.011,'steel',part=W)
            pin('Piston cap',p(y,g-.047,.012),p(y,g-.023,.018),.007,'chrome',part=W)
        def upper(y):
            return [surf(y,x,1)-Z*dz for dz in (0,.011)
                for x in span(f+.021,g-.007,14)[::1 if not dz else -1]]
        loft('Interceptor',[upper(y) for y in span(a+.011,b-.011,17)],'control',W,key)
    for a,b,l,r,i in [(1.039,BREAK,0,.664,-1),(BREAK,4.252,.131,.664,-1),(4.252,5.05,.131,.664,0),
            (5.05,5.848,.131,.664,1),(5.848,DIV,.131,.664,-1),(DIV,9.344,.131,.735,-1),
            (9.344,ENDCAP,.131,.735,2)]:
        stop=(.515 if i<2 else .563) if i>=0 else r
        loft('Spar box',[row(y,l,stop) for y in span(a,b,18)],'ivory')
        if i>=0:pocket(a,b,stop,r,i)
    # Slats inboard and outboard of the roll break
    for i,(a,b) in enumerate([(BREAK+.017,SLAT-.014),(SLAT+.014,ENDCAP-.019)]):
        k='slat_'+tag+str(i)
        q=lambda y:p(y,.127,-.074*chord(y)-.026)
        u=(q(b)-q(a)).normalized()*j
        shoe='shoe_'+tag+str(i)
        delta=.117*X-.048*Z
        slide(shoe,'slats',W,tuple(delta))
        joint(k,q(a),u,rad(21),'slats',W,parent=shoe)
        loft('Leading slat',[row(y,0,.126) for y in span(a,b,22)],'dural',W,k)
        if series38:boot(a,b,28 if i==0 else 26,k)
        for y in (a+.174,a+.405*(b-a),b-.172):
            h=q(y)-Z*(.041*chord(y)+.041)
            pin('Slat support',q(y),h,.007,'steel',shoe,W)
            pin('Slat guide',h,h-delta*1.6,.007,'steel',shoe,W)
            for f in (-.022,.022):
                v=h-delta*1.43+Y*f
                pin('Slat shoe',v,v+Z*.146,.009,'metal',part=W)
            pin('Slat horn',q(y)+Y*.016,p(y+.016*j,.069,-.031*chord(y)),.006,'metal',k,W)
    # Double slot. The short vane trails the spar and the main flap follows a longer path.
    for i,(a,b) in enumerate([(1.059,BREAK-.038),(BREAK+.017,DIV-.037)]):
        for main in (False,True):
            k=('flap_' if main else 'vane_')+tag+str(i)
            f=.774 if main else .675
            q=lambda y,f=f:p(y,f,-.082 if main else -.085*chord(y))
            u=(q(b)-q(a)).normalized()*j
            travel=tuple((-.174*X-.103*Z) if main else (-.072*X-.02*Z))
            carriage='runner_'+tag+str(i)
            if not main:carriage='vane_slide_'+tag+str(i)
            slide(carriage,'flaps',W,travel)
            joint(k,q(a),u,rad((-30 if series38 else -40) if main else (-17 if series38 else -23)),'flaps',W,parent=carriage)
            def airfoil(y):
                def pt(x,l):
                    ch=chord(y)
                    r=(.768 if main else .673)+x*(.232 if main else .084)
                    cap=.012*math.sqrt(x)*(1-x)
                    if main:
                        h=.012*(1-x)+l*(d.naca(x,.176)*.232+cap)
                    else:
                        h=.032-.018*x+l*d.naca(x,.347)*.083
                    return p(y,r,ch*h)
                return tabrow(pt,0,1,28)
            loft('Trailing flap' if main else 'Slot vane',[airfoil(y) for y in span(a,b,18)],
                'control' if main else 'dural',W,k)
            if not main:
                for y in (a+.335,b-.335):
                    h=q(y)
                    pin('Vane lever',h,p(y,.704,.067),.008,'lower',k,W)
                    pin('Vane shaft',h,h-1.89*Vector(travel),.007,'steel',carriage,W)
                    for lateral in (-.018,.018):
                        end=h-1.56*Vector(travel)+lateral*Y
                        pin('Vane guide',end,end+Z*.119,.008,'metal',part=W)
                continue
            for y in [a+.19,b-.19]:
                # Exposed flat linkages and guides on the production wing, no jet-style canoe.
                r=chord(y)
                h=p(y,.758,-.155*r)
                v=Vector(travel).normalized()
                # Two open guide cheeks straddle the sliding ram.
                for n in [-1,1]:
                    x=h+n*.022*Y
                    pin('Guide cheek',x-v*.274,x-v*.044,.01,'metal',part=W)
                    shoe=x-v*.249
                    pin('Wing anchor',shoe,shoe+Z*.237,.012,'lower',part=W)
                pin('Ram',h-v*.242,h,.008,'chrome',carriage,W)
                boss('Runner',h,Y,.022,.061,'metal',carriage,W)
                pin('Flap carriage',h,q(y),.014,'lower',carriage,W)
                boss('Trunnion',q(y),Y,.021,.048,'steel',carriage,W)
                pin('Flap bracket',q(y),q(y)-.063*X+Z*.092,.011,'steel',k,W)
    # Frise-like roll surface with collective droop carrier.
    a,b=DIV+.023,ENDCAP-.021
    q=lambda y:p(y,.744,-.009)
    u=(q(b)-q(a)).normalized()*j
    link='droop_'+tag
    k='aileron_'+tag
    if series38:
        drop=17+40/60
        joint(link,q(a),u,rad(-drop),'flaps',W,motion=[(0,0),(.5,10.5/drop),(25/30,15.5/drop),(1,1)])
    else:
        joint(link,q(a),u,rad(-22),'flaps',W,motion=[(0,0),(.375,.5),(.625,15.5/22),(1,1)])
    joint(k,q(a),u,rad(22),'ailerons',W,parent=link,
          motion=[(-1,1 if j>0 else -16/22),(0,0),(1,-16/22 if j>0 else 1)])

    def aileron(y,end):
        def r(t,s):
            f=.758+.242*t
            return p(y,f,chord(y)*(.009*(1-t)+s*.248*d.naca(t,.163)))
        return tabrow(r,0,end,30)
    for lo,hi,e in ([(a,7.227,1),(7.227,8.547,.716),(8.547,b,1)] if j==1 else [(a,b,1)]):
        loft('Drooping aileron',[aileron(y,e) for y in span(lo,hi,18)],'ivory',W,k)
    if j==1:
        top='roll_tab'
        q0=lambda y:p(y,.938,.002)
        joint(top,q0(7.244),q0(8.531)-q0(7.244),rad(14),'roll_trim',W,k,motion=[(-1,-1),(0,0),(1,1)])
        loft('Aileron tab',[tabrow(lambda f,l:p(y,f,l*(.004+.17*(1-f))),.938,1)
             for y in span(7.244,8.531,14)],'dural',W,top)
    for y in [a+.14,(a+b)/2,b-.14]:
        r=q(y)
        knuckle(r,u,link)
        for z in (-.026,.026):
            pin('Wing socket',r+z*u,r+z*u+.058*X,.006,'metal',part=W)
        pin('Aileron horn',r,r-X*.064+Z*.014,.005,'steel',k,W)
    def tiprow(f):
        y=ENDCAP+.142*math.sin(f)
        c=max(.04,cos(f))
        return tabrow(lambda u,l:surf(y,.413+(u-.413)*c,l,c),0,1,28)
    loft('Tip bow',[tiprow(x) for x in span(0,pi/2,26)],'lacquer','wingtip')
    oval('Nav light',p(ENDCAP+.098,.174,.008),(.069,.036,.031),'red' if j>0 else 'green','wingtip')
    foot=P(6.619 if series38 else 4.769,j*1.606,.981)
    top=p(5.62,.261,-.103)
    rodfoil('Lift strut',foot,top,.128,.053,'ivory')
    for f in [.024,.978]:
        oval('Strut cuff',foot.lerp(top,f),(.159,.129,.083),'dural','wing')
    pin('Strut pin',foot-X*.067,foot+X*.079,.027,'steel',part=W)

HT,VT='hstab','vstab'
TY=2.57
def tail(j,tag):
    # Non-dihedral stabilizer, two degrees incidence. Clear the horns at each end.
    def st(y,s,r=0):return P(s,j*y,3.157+math.tan(rad(2))*(11.684-s)+r)
    def box(y):
        a=11.209-.072*y
        length=(12.128-a)/.665
        return tabrow(lambda f,l:st(y,a+f*length,l*d.naca(f,.108)*length),0,.665,36)
    loft('Stabilizer',[box(y) for y in span(0,TY,29)],'ivory',HT)
    k='elev_'+tag
    joint(k,st(.264,12.156),Y,rad(30),'elevators',HT,motion=[(-1,-.5),(0,0),(1,1)])
    for y in [.372,1.36,2.224]:
        r=st(y,12.156)
        knuckle(r,Y,k,HT)
        pin('Elevator horn',r,r-.082*X,.007,'steel',k,HT)
        for a in [-.026,.026]:pin('Elevator clevis',r+a*Y,r+a*Y+.059*X,.006,'metal',part=HT)
    for a,b,end in [(.231,.479,1),(.479,1.596,.691),(1.596,2.183,1)]:
        def elevator(y):
            return tabrow(lambda f,l:st(y,12.181+.5*f,l*(.046*math.sqrt(max(0,(1-f)**2-(max(0,.15-f)*5)**2))+.003)),0,end)
        loft('Elevator',[elevator(y) for y in span(a,b,15)],'control',HT,k)
    tab='trim_'+tag
    joint(tab,st(.497,12.537),Y,rad(20),'trim',HT,parent=k,motion=[(-1,-1),(0,0),(1,1)])
    loft('Trim tab',[tabrow(lambda f,l:st(y,12.537+.144*f,l*(.015-.012*f)),0,1)
        for y in [.494,.691,1.2,1.582]],'dural',HT,tab)
    # Wide, swept fin with a shallow heel. The rudder's top horn
    # projects above the post rather than intersecting the upper cap.
    rows=[(2.046,11.545,12.195,.471),(2.086,11.372,12.344,.72),
          (2.183,11.252,12.371,.902),(2.336,11.191,12.371,.958),
          (3.118,10.996,12.371,1.09),(3.304,11.013,12.371,1.08),
          (3.645,11.151,12.371,1.04),(4.572,11.612,12.371,.928),
          (4.732,11.703,12.371,.88),(4.783,11.757,12.306,.848),
          (4.854,11.869,12.288,.782),(4.897,12.095,12.274,.547)]
    def fin(z):
        a,b,w=c.profile(rows,z)
        return tabrow(lambda f,l:P(a+(b-a)*f,j*TY+w*l*d.naca(.637*f,.122)*1.51,z),0,1,39)
    loft('Twin fin',[fin(h) for h in span(2.046,4.897,86)],'ivory',VT)
    strip('Fin boot',[[P(a+(b-a)*f,j*TY+w*l*(d.naca(.637*f,.122)*1.51+.0023),z)
         for l in [1,-1] for f in span(0,.119,9)[::-l]] for z in span(2.178,4.654,38)
         for a,b,w in [c.profile(rows,z)]],'dural',VT)
    r='rudder_'+tag
    hp=12.388
    joint(r,P(hp,j*TY,3.238),Z,rad(-22),'rudder',VT,
          motion=[(-1,-1 if j<0 else -16/22),(0,0),(1,1 if j>0 else 16/22)])
    for z in [2.424,3.119,4.565]:
        p=P(hp,j*TY,z)
        knuckle(p,Z,r,VT)
        pin('Rudder arm',p,p-.069*X,.006,'metal',r,VT)
        for f in [-.024,.024]:pin('Fin socket',p+Z*f,p+Z*f+.045*X,.006,'metal',part=VT)
    def blade(z,end):
        # Piecewise trailing radius from the side elevation.
        a,b,w=c.profile([(2.102,12.409,12.448,.604),(2.179,12.41,12.701,.719),
                (2.318,12.41,13.011,.882),(2.413,12.41,13.059,.998),
                (3.136,12.41,L,1),(4.452,12.41,13.094,.961),
                (4.743,12.407,13.084,.889),(4.803,12.377,13.078,.87),
                (4.883,12.352,12.686,.634),(H,12.343,12.498,.487)],z)
        def pt(t,l):
            width=.056*(1-t)+.004
            if t<.068:width*=math.sqrt(max(0,1-((.068-t)/.068)**2))
            return P(a+(b-a)*t,j*TY+l*w*width,z)
        return tabrow(pt,0,end,31)
    for a,b,ratio in [(2.102,2.971,1),(2.971,3.758,.744),(3.758,H,1)]:
        loft('Rudder',[blade(z,ratio) for z in span(a,b,46)],'control',VT,r)
    trim='yaw_tab_'+tag
    joint(trim,P(12.942,j*TY,3.147),Z,rad(14),'yaw_trim',VT,parent=r,motion=[(-1,-1),(0,0),(1,1)])
    loft('Rudder tab',[tabrow(lambda f,l:P(12.942+.158*f,j*TY+l*(.017-.014*f),z),0,1)
        for z in [2.988,3.121,3.608,3.736]],'dural',VT,trim)
def install():
    for j,tag in SIDES:
        wing(j,tag)
        tail(j,tag)
    oval('Tail beacon',P(12.559,0,2.99),(.069,.051,.04),'red','fuselage')
