"""An-14A tapered high wing, articulated leading/trailing edges and twin fins."""
from an14_frame import *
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

ROOT=2.337
BREAK=3.26
TIP=B*.5
ENDCAP=TIP-.184
DIV=6.594
def chord(y):return ROOT-1.482*max(0,y-BREAK)/(TIP-BREAK)
def le(y):return 3.011+.035*max(y-BREAK,0)/(TIP-BREAK)
def height(y):return 3.008+.006*max(0,y-BREAK)
def wing(j,tag):
    def p(y,f,dz=0):
        return P(le(y)+chord(y)*f,j*y,height(y)+.025*chord(y)*(.31-f)+dz)
    def surf(y,f,h,fac=1):
        ch=chord(y)
        return p(y,f,fac*ch*(.067*f*(1-f)+d.naca(f,.145)*h))
    def row(y,b,e):return tabrow(lambda u,z:surf(y,u,z),b,e,28)
    # Different cross sections at nacelle, flap and aileron. No fixed trailing skin over the movable panels.
    loft('Wing centre',[row(y,0,1) for y in span(0,.877,7)],'ivory')
    for a,b,l,r in [(.877,BREAK,0,.664),(BREAK,DIV,.131,.664),(DIV,ENDCAP,.131,.735)]:
        loft('Spar box',[row(y,l,r) for y in span(a,b,26)],'ivory')
    # Slats inboard and outboard of the roll break
    for i,(a,b) in enumerate([(BREAK+.017,DIV-.014),(DIV+.014,ENDCAP-.019)]):
        k='slat_'+tag+str(i)
        q=lambda y:p(y,.127,-.074*chord(y)-.026)
        u=(q(b)-q(a)).normalized()*j
        shoe='shoe_'+tag+str(i)
        delta=.117*X-.048*Z
        slide(shoe,'slats',W,tuple(delta))
        joint(k,q(a),u,rad(21),'slats',W,parent=shoe)
        loft('Leading slat',[row(y,0,.126) for y in span(a,b,22)],'dural',W,k)
        for y in (a+.174,(a+b)*.5,b-.172):
            h=q(y)-Z*(.041*chord(y)+.041)
            pin('Slat support',q(y),h,.007,'steel',shoe,W)
            pin('Slat guide',h,h-delta*1.6,.007,'steel',shoe,W)
            for f in (-.022,.022):
                v=h-delta*1.43+Y*f
                pin('Slat shoe',v,v+Z*.146,.009,'metal',part=W)
            pin('Slat horn',q(y)+Y*.016,p(y+.016*j,.069,-.031*chord(y)),.006,'metal',k,W)
    # Double slot. The short vane trails the spar and the main flap follows a longer path.
    for i,(a,b) in enumerate([(.924,BREAK-.038),(BREAK+.017,DIV-.037)]):
        for main in (False,True):
            k=('flap_' if main else 'vane_')+tag+str(i)
            f=.774 if main else .675
            q=lambda y,f=f:p(y,f,-.082 if main else -.085*chord(y))
            u=(q(b)-q(a)).normalized()*j
            travel=tuple((-.174*X-.103*Z) if main else (-.072*X-.02*Z))
            carriage='runner_'+tag+str(i)
            if not main:carriage='vane_slide_'+tag+str(i)
            slide(carriage,'flaps',W,travel)
            joint(k,q(a),u,rad(-40 if main else -23),'flaps',W,parent=carriage)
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
                # Exposed flat linkages and guides on 81550, no jet-style canoe.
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
    joint(link,q(a),u,rad(-10),'flaps',W)
    joint(k,q(a),u,rad(22),'ailerons',W,parent=link,
          motion=[(-1,1 if j>0 else -.6),(0,0),(1,-.6 if j>0 else 1)])
    def aileron(y):
        def r(t,s):
            f=.758+.242*t
            return p(y,f,chord(y)*(.009*(1-t)+s*.248*d.naca(t,.163)))
        return tabrow(r,0,1,26)
    loft('Drooping aileron',[aileron(y) for y in span(a,b,29)],'ivory',W,k)
    for y in [a+.14,(a+b)/2,b-.14]:
        r=q(y)
        knuckle(r,u,link)
        for z in (-.026,.026):
            pin('Wing socket',r+z*u,r+z*u+.058*X,.006,'metal',part=W)
        pin('Aileron horn',r,r-X*.064+Z*.014,.005,'steel',k,W)
    def tiprow(f):
        y=ENDCAP+.184*math.sin(f)
        c=max(.04,cos(f))
        return tabrow(lambda u,l:surf(y,.418+(u-.418)*c,l,c),0,1,28)
    loft('Tip bow',[tiprow(x) for x in span(0,pi/2,26)],'ivory','wingtip')
    oval('Nav light',p(ENDCAP+.119,.196,.008),(.066,.044,.023),'red' if j>0 else 'green','wingtip')
    # Single lift strut with jury strut connecting to the main spar.
    foot=P(3.879,j*1.748,.979)
    top=p(5.507,.29,-.101)
    rodfoil('Lift strut',foot,top,.117,.043,'lower')
    for f in [.017,.973]:
        oval('Strut cuff',foot.lerp(top,f),(.142,.121,.074),'ivory','wing')
    h=foot.lerp(top,.634)
    rodfoil('Jury strut',h,p(4.15,.302,-.083),.036,.017,'lower')
    pin('Jury pin',h-X*.066,h+X*.066,.021,'steel',part=W)

HT='hstab'
VT='vstab'
TY=2.797
def tail(j,tag):
    slope=math.tan(rad(9))
    # Each elevator has its own inclined hinge. Never rotate this V tail
    # around the aircraft's global pitch axis.
    def st(y,s,r=0):return P(s,j*y,3.038+slope*y+r)
    uv=(Y+j*slope*Z).normalized()
    def box(y):
        def pt(f,l):
            x=9.574+f*1.546
            return st(y,x,l*d.naca(f,.11)*1.546)
        return tabrow(pt,0,.666,36)
    loft('Stabilizer',[box(y) for y in span(.028,TY,26)],'ivory',HT)
    k='elev_'+tag
    joint(k,st(.269,10.633),uv,rad(27),'elevators',HT,motion=[(-1,-.72),(0,0),(1,1)])
    for y in [.378,1.53,2.27]:
        r=st(y,10.633)
        knuckle(r,uv,k,HT)
        pin('Elevator horn',r,r-.079*X,.006,'steel',k,HT)
        for a in [-.025,.025]:pin('Elevator clevis',r+a*uv,r+a*uv+.055*X,.006,'metal',part=HT)
    for a,b,end in [(.255,.531,1),(.531,1.368,.728),(1.368,2.482,1)]:
        def elevator(y):
            return tabrow(lambda f,l:st(y,10.647+.472*f,l*(.038*math.sqrt(max(0,(1-f)**2-(max(0,.15-f)*5)**2))+.003)),0,end)
        loft('Elevator',[elevator(y) for y in span(a,b,14)],'control',HT,k)
    tab='trim_'+tag
    joint(tab,st(.543,11.006),uv,rad(16),'trim',HT,parent=k,motion=[(-1,-1),(0,0),(1,1)])
    loft('Trim tab',[tabrow(lambda f,l:st(y,11.001+.118*f,l*(.01-.007*f)),0,1)
        for y in [.542,.602,1.2,1.361]],'dural',HT,tab)
    # Endplate fins with an overhanging red cap and a rounded lower lobe.
    top=4.487
    lo=2.195
    hp=10.724
    def fin(z,f,l,a=9.826,b=10.71,thick=1):
        return P(a+(b-a)*f,j*TY+l*thick*d.naca(.638*f,.123)*1.414,z)
    loft('Twin fin',[tabrow(lambda f,l:fin(h,f,l),0,1,28) for h in span(lo,top,29)],'ivory',VT)
    for sign,rows in [(1,[(top,9.829,10.711,.99),(4.562,9.89,10.71,.938),
                      (4.617,10.004,10.71,.73),(H,10.166,10.701,.48)]),
            (-1,[(1.896,10.331,10.485,.22),(1.925,10.142,10.653,.407),
                 (2.023,9.975,10.711,.731),(2.128,9.873,10.711,.951),(lo,9.826,10.71,1)])]:
        def bowl(z):
            a,b,w=c.profile(rows,z)
            return tabrow(lambda f,l:fin(z,f,l,a,b,w),0,1,32)
        loft('Fin cap',[bowl(z) for z in span(rows[0][0],rows[-1][0],24)],'lacquer',VT)
    r='rudder_'+tag
    joint(r,P(hp,j*TY,3.27),Z,rad(-26),'rudder',VT)
    for z in [2.246,2.928,3.878,4.375]:
        p=P(hp,j*TY,z)
        knuckle(p,Z,r,VT)
        pin('Rudder arm',p,p-.069*X,.006,'metal',r,VT)
        for f in [-.024,.024]:
            pin('Fin socket',p+Z*f,p+Z*f+.039*X,.006,'metal',part=VT)
    def blade(z):
        fac=c.profile([(1.986,.119),(2.031,.413),(2.117,.895),(2.195,.967),
               (2.514,1.),(3.716,1.),(4.46,.972),(4.596,.956)],z)[0]
        scale=c.profile([(1.986,.35),(2.064,.74),(2.195,1.),(4.487,1.),(4.596,.682)],z)[0]
        def f(t,l):
            width=.059*(1-t)+.004
            if t<.055:width*=math.sqrt(max(0,1-((.055-t)/.055)**2))
            return P(10.738+.622*fac*t,j*TY+l*width*scale,z)
        return tabrow(f,0,1,36)
    for a,b,col in [(1.986,lo,'lacquer'),(lo,top,'control'),(top,4.596,'lacquer')]:
        loft('Rudder',[blade(z) for z in span(a,b,32)],col,VT,r)

def install():
    for j,tag in SIDES:
        wing(j,tag)
        tail(j,tag)
    oval('Tail beacon',P(11.062,0,3.11),(.072,.053,.042),'red','fuselage')
