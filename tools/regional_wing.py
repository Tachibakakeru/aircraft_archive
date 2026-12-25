"""Regional high-aspect wing and empennage of An-140-100, SI units.
NAU figs 3.1 / 3.7, 4.1 / 4.3 / 4.5, 8.17–21. Positive station aft.
Surface positions and visible hinge hardware inferred from the diagrams.
"""
from regional_gear import *

def loft(name,rows,mat,part,key=None,caps=(True,True)):
    strip(name,rows,mat,part,key,True)
    for i,cap in enumerate(caps):
        if cap:mesh(name+' rib',rows[-1 if i else 0],[tuple(range(len(rows[0])))],mat,part,key,False)

def hinge(key,part,channel,deg,a,b,parent=None,curve=None):
    joint(key,a,(b-a).normalized(),rad(deg),channel,part,parent,motion=curve)

def rounded(fn,u,r,m=1):
    return [fn(u-r*m*cos(t),r*sin(t)) for t in span(pi/2,-pi/2,20)]
def rear(fn,u,v,r,h,m=1):
    # Capped leading edge rotating inside a slightly larger concave seat.
    return (rounded(fn,u,r,m)+[fn(mix(u,v,t),-mix(r,h,t)) for t in span(.125,1,7)]
              +[fn(mix(u,v,t),mix(r,h,t)) for t in span(1,.125,7)])

def panelset(name,part,ch,key,a,b,deg,point,leading,axis,trailing,thick,tabs,paint,curve=None,*,folded_end=False):
    """Tapered airfoil, concave hinge line, hinged trailing tab cut-outs."""
    def v(s):return point(s,axis(s),0)
    def m(f):return (f(b)-f(a))/(b-a)
    k=math.hypot(1,m(axis))
    hinge(key,part,ch,deg,v(a),v(b),curve=curve)
    def first(s):
        fn=lambda x,h:point(s,x,h)
        u=axis(s)
        seq=ease(leading(s),u,54)[:-1]
        return ([fn(x,thick(s,x)) for x in seq]+rounded(fn,u,thick(s,u),k)+
                [fn(x,-thick(s,x)) for x in reversed(seq)])
    if leading:loft(name+' box',[first(y) for y in span(a,b,38)],paint,part)
    def bar(s,end=None):
        fn=lambda x,h:point(s,x,h)
        u=axis(s)
        t=trailing(s)
        r=thick(s,u)-(.017 if part=='vstab' else .008)
        if not end:return rear(fn,u,t,r,.005,k)
        q=end(s)
        return (rounded(fn,u,r,k)+
            [fn(mix(u,q,f),-mix(r,.029,f)) for f in span(.125,.875,6)]+
            list(reversed(rounded(fn,q,.029,math.hypot(1,m(end)))))+
            [fn(mix(u,q,f),mix(r,.029,f)) for f in span(.875,.125,6)])
    start=a+(.054 if part=='vstab' else .009)
    for i,(lo,hi,width,channel,limit) in enumerate(tabs):
        sub=key+'_tab'+str(i)
        tab=lambda s:trailing(s)-width
        centre=lambda s:point(s,tab(s),0)
        hinge(sub,part,channel,limit,centre(lo),centre(hi),key,[(-1,-1),(0,0),(1,1)] if channel!=ch else curve)
        loft(name+' horn',[bar(s) for s in span(start,lo,11)],paint,part,key)
        loft(name+' cut',[bar(s,tab) for s in span(lo,hi,17)],paint,part,key)
        loft(name+' tab',[rear(lambda x,h:point(s,x,h),tab(s),trailing(s),.023,.004,math.hypot(1,m(tab))) for s in span(lo+.009,hi-.009,16)],
             'control' if paint=='white' else paint,part,sub)
        for f in [.11,.89]:
            s=mix(lo,hi,f)
            rod('Tab spindle',centre(s-.025),centre(s+.025),.008,'steel',part,sub)
        start=hi
    rows=[bar(s) for s in span(start,b-(.031 if part=='vstab' else .009),13)]
    loft(name+' trailing edge',rows,paint,part,key,caps=(True,not folded_end))
    if folded_end:
        # A non-planar end must follow the chordwise break. One n-gon
        # would triangulate across the relief underneath a T-tail.
        row=rows[-1]
        n=len(row)-14  # rounded hinge section, then seven pairs of edges
        pairs=[(0,n-1)]+[(len(row)-1-i,n+i) for i in range(7)]
        faces=[tuple(range(n))]+[(a,b,d,c) for (a,b),(c,d) in zip(pairs,pairs[1:])]
        mesh(name+' trailing edge rib',row,faces,paint,part,key,False)
    for f in (.107,.521,.849):
        y=mix(a,b,f)
        rod(name+' hinge',v(y-.043),v(y+.043),min(.011,thick(y,axis(y))*.36),'steel',part,key,18)

# The fin is set slightly off-axis for the swirl of the propellers.
VA=3.794
VB=8.038
def vs(z,s,h):
    return P(s,-(s-19.57)*math.tan(rad(1.5))+h,z)
def vle(z):
    return c.profile([(3.53,15.946),(3.784,16.916),(4.618,18.89),(7.902,20.94),
                    (8.056,21.109),(8.168,21.29),(H,21.426)],z)[0]
def vax(z):return 20.232+.322*(z-VA)
def vte(z):return L-.264*(H-z)
def vt(z,s):
    y=(s-vle(z))/(vte(z)-vle(z))
    return .002+(vte(z)-vle(z))*d.naca(clamp(y),.128)
def hax(y):return 20.304+.041*y
def hte(y):return 21.179+.002*y
def hle(y):return 18.127+.334*y
def ht(y,s):return .001+(hte(y)-hle(y))*d.naca(clamp((s-hle(y))/(hte(y)-hle(y))),.113)
def tail():
    # Swept fillet from antenna spine to the fixed fin.
    def extension(z):
        u=vle(z)
        v=vte(z)
        return [vs(z,s,j*vt(z,s)) for j in (1,-1) for s in ease(u,v,48)[::j]]
    loft('Fin saddle',[extension(z) for z in span(3.254,VA,26)],'sky','vstab')
    loft('White antenna cap',[extension(z) for z in span(VB,H,13)],'white','vstab')
    panelset('Fin','vstab','rudder','rudder',VA,VB,26,vs,vle,vax,vte,vt,
             [(3.965,6.59,.192,'yaw_trim',-16)],'sky')
    for j,t in SIDES:
        def point(y,s,h):return P(s,j*y,3.101+y*.021+h)
        def fair(y):
            return [point(y,s,jj*ht(y,s)) for jj in (1,-1) for s in ease(hle(y),20.559,51)[::jj]]
        loft('Tailplane root',[fair(y) for y in span(0,.811,13)],'white','hstab')
        panelset('Tailplane','hstab','elevators','elevator_'+t,.811,4.369,j*25,point,hle,hax,hte,ht,
                 [(1.002,1.834,.156,'trim',-j*16),(1.878,2.852,.156,'elevators',-j*13)],'white',
                 [(-1,-.7),(0,0),(1,1)])
        def tip(y):
            t=(y-4.369)/.194
            u=hle(y)+.219*(1-math.sqrt(max(0,1-t*t)))
            return [point(y,s,h*(.002+(1-t*.73)*d.naca((s-u)/(21.181-u),.147))) for h in (1,-1)
                  for s in ease(u,21.181,43)[::h]]
        loft('Fixed stabilizer tip',[tip(y) for y in ease(4.369,4.563,18)],'control','hstab')
        # Dorsal panel fairing broadens into the base of the fin.
        def fillet(s):
            v=clamp((s-12.608)/6.34)
            w=.047+.225*v
            h=.089+.99*v**1.56
            return [P(s,j*w*sin(t),3.702+h*cos(t)) for t in span(0,pi/2,29)]
        strip('Dorsal fillet',[fillet(s) for s in span(12.608,18.948,45)],'sky','vstab')
        for s,z in ((20.462,7.019),(20.601,7.247),(20.729,7.489)):
            strip('Fin service door',[[vs(z+.083*sin(t),s+.044*cos(t),j*(vt(z+.083*sin(t),s+.044*cos(t))+.004)) for t in span(0,tau,24)[:-1]],
                       [vs(z+.076*sin(t),s+.039*cos(t),j*(vt(z+.076*sin(t),s+.039*cos(t))+.004)) for t in span(0,tau,24)[:-1]]],
                       'ocean','vstab',None,True)

# Fig. 3.1: rectangular central panel, +1 degree outboard dihedral.
HALF=B/2
SIDE=1.311
ROOT=3.042
TIP=(56.36-2*SIDE*ROOT)/(HALF-SIDE)-ROOT
SPLIT=5.861
OUTER=9.482
END=12.482
SPOIL=(7.251,8.236)
def chord(y):return mix(ROOT,TIP,max(0,y-SIDE)/(HALF-SIDE))
def front(y):return 8.129+.0245*max(y-SIDE,0)
def line(y,f):return front(y)+f*chord(y)
def wing_z(y):return 3.792+max(0,y-SIDE)*math.tan(rad(1))
def wpt(j,y,f,h):
    return P(line(y,f),j*y,wing_z(y)+chord(y)*h)
def wskin(y,f,j,v=1,h=0):
    return wpt(j,y,f,.013*sin(pi*f)-.023*f+v*(d.naca(f,.142-.034*y/HALF)+.001)+h)
def hingept(j,y):return wpt(j,y,.772,-.169)

def core(j,t):
    part='wing'
    # The top skin ends before the interceptor. The floor of this small
    # recess is a spar, the aft edge is open onto the blown flap slot.
    def box(y,out=False,cut=False):
        if not out:
            path=[wskin(y,f,j) for f in ease(.607 if cut else .718,0,45)]+[wskin(y,f,j,-1) for f in ease(0,.636,45)]
            path+=[wpt(j,y,.648,-.062),wpt(j,y,.652,.008)]
            if cut:path+=[wpt(j,y,.633,.014),wpt(j,y,.607,.014)]
            else:path+=[wpt(j,y,.674,.0415),wpt(j,y,.737,.0395),wpt(j,y,.747,.041),wpt(j,y,.741,.045)]
            return path
        k=.732
        s=line(y,k)
        m=(line(END,k)-line(OUTER,k))/(END-OUTER)
        z=wing_z(y)-.009*chord(y)
        def fn(u,h):return P(s+u,j*y,z+h)
        r=thick(y,s)
        return ([wskin(y,f,j) for f in ease(0,k-.018,46)] + rounded(fn,0,r,math.hypot(1,m))+
                [wskin(y,f,j,-1) for f in ease(k-.018,0,46)])
    def thick(y,s):return chord(y)*.037
    for a,b in [(0,SIDE),(SIDE,SPOIL[0]),SPOIL,(SPOIL[1],OUTER),(OUTER,END)]:
        loft('Main wing box',[box(y,a==OUTER,a==SPOIL[0]) for y in span(a,b,24)],'white',part)
    # Solid high wing centre fairing, tapering into the crown and dorsal.
    sections=[(6.784,.449,3.781),(7.617,.835,3.831),(8.135,1.16,3.889),
       (9.175,1.33,4.062),(10.616,1.162,3.999),(12.115,.918,3.863),(13.773,.417,3.759)]
    def ridge(s):
        w,z=c.profile(sections,s)
        return [P(s,j*w*sin(a),3.364+(z-3.364)*cos(a)) for a in span(0,pi/2,36)]
    strip('Centre fillet',[ridge(s) for s in span(6.784,13.773,85)],'white',part)
    # Heater panels at the leading edge and a red/or green position light.
    for a,b in [(SIDE,3.433),(4.778,END)]:
        strip('Leading edge strip',[[wskin(y,.057,j,1,.0018),wskin(y,.061,j,1,.0018)] for y in span(a,b,22)],'ice',part)
    def tip(y):
        v=clamp((y-END)/(HALF-END))
        u=math.sqrt(max(.001,1-v**2))
        def point(f,vv):return P(line(y,f)+.106*(1-u)*(1-2*f),j*y,wing_z(y)+chord(y)*(.013*sin(pi*f)-.023*f+vv*(d.naca(f,.11)+.002)*(.12+.88*u)))
        return [point(f,vv) for vv in (1,-1) for f in ease(0,1,48)[::vv]]
    loft('Navigation cap',[tip(y) for y in ease(END,HALF,17)],'coral','wingtip')
    oval('Position light',wpt(j,HALF-.066,.323,.034),(.085,.059,.046),'red' if j>0 else 'green','wingtip')
    # Servo tab both sides, additional powered trim only on the right.
    def point(y,s,h):return P(s,j*y,wing_z(y)-.009*chord(y)+h)
    tabs=[(10.999,11.814,.109,'ailerons',-13)]
    if j<0:tabs.insert(0,(9.763,10.948,.113,'ail_trim',-14))
    mov=[(-1,-.575),(0,0),(1,1)] if j>0 else [(-1,-1),(0,0),(1,.575)]
    panelset('Aileron',part,'ailerons','aileron_'+t,OUTER+.014,END-.011,24,point,None,
            lambda y:line(y,.732),lambda y:line(y,1),thick,tabs,'white',mov)
    for y in (9.758,10.955,12.271):
        p=point(y,line(y,.674),-.064)
        oval('Aileron pivot cover',p,(.041,.024,.029),'alloy',part)

def flap(j,t):
    part='wing'
    # Sketch 8.19. Two separately supported sections, with a rigid auxiliary
    # airfoil ahead of the main nose. Both roll around the external axis.
    for tag,a,b in [('inner',SIDE+.066,SPLIT-.021),('outer',SPLIT+.021,OUTER-.053)]:
        key='flap_'+tag+'_'+t
        hinge(key,part,'flaps',-j*40,hingept(j,a),hingept(j,b))
        def body(y):
            return [wpt(j,y,.748+.252*f,mix(-.001,-.035,f)+v*(d.naca(f,.214)*.252+.0015))
                for v in (1,-1) for f in ease(0,1,32)[::v]]
        def fore(y):
            return [wpt(j,y,.68+.109*f,.002+.018*sin(.84*pi*f)+v*(d.naca(f,.161)*.109+.0013))
                for v in (1,-1) for f in ease(0,1,24)[::v]]
        loft('Double slot main',[body(y) for y in span(a,b,23)],'white',part,key)
        loft('Fixed deflector',[fore(y) for y in span(a,b,23)],'control',part,key)
        for y in span(a+.071,b-.071,6):
            rod('Deflector rib',wpt(j,y,.714,.016),wpt(j,y,.766,-.005),.009,'steel',part,key)
        for y,act in ([(1.814,0),(2.398,1),(5.007,0)] if tag=='inner' else [(6.826,0),(7.009,1),(8.377,0)]):
            # Four hinges and two drive rods per side. The fixed half
            # stops in front of the spindle. The rear boot moves with the flap.
            def boot(f,z,w,h):
                return [wpt(j,y,f,z)+Vector((0,chord(y)*w*sin(u),chord(y)*h*cos(u))) for u in span(0,tau,26)[:-1]]
            w=.017 if act else .022
            z=.016 if act else 0.
            rows=[(.427,-.058,.29,.011),(.515,-.078,.78,.04),(.661,-.128,.992,.059),
                  (.726,-.138,1.,.056),(.738,-.143,.941,.053)]
            aft=[(.79,-.141,.955,.055),(.807,-.136,.944,.06),(.862,-.097,.787,.051),
                  (.94,-.065,.51,.032),(1.026,-.051,.056,.003)]
            def fair(name,seq,k):
                x0,x1=seq[0][0],seq[-1][0]
                def cut(u):
                    q,r,h=c.profile(seq,u)
                    return boot(u,q+z,r*w,h*.92)
                loft(name,[cut(u) for u in ease(x0,x1,24)],'ice',part,k)
            fair('Fixed jack boot' if act else 'Fairing nose',rows,None)
            fair('Moving jack boot' if act else 'Fairing tail',aft,key)
            p=hingept(j,y)
            rod('Support',wpt(j,y,.59,-.037),p,.018,'steel',part)
            rod('Flap horn',wpt(j,y,.856,-.013),p,.014,'alloy',part,key)
            rod('Flap spindle',p-Vector((0,.045,0)),p+Vector((0,.045,0)),.021,'chrome',part)
            if act:
                # Telescoping pushrod across the joint in the split cover.
                rod('Actuator case',wpt(j,y,.507,-.079),wpt(j,y,.713,-.138),.016,'chrome',part)

def spoiler(j,t):
    key='spoiler_'+t
    a,b=SPOIL
    part='wing'
    def surface(y,f,h=0):return wpt(j,y,f,.0558-.038*(f-.624)+h)
    def axis(y):return surface(y,.624)
    curve=[(-1,0),(0,0),(1,1)] if j>0 else [(-1,1),(0,0),(1,0)]
    hinge(key,part,'spoilers',j*30,axis(a),axis(b),curve=curve)
    def rib(y):
        return [surface(y,f,h) for h in [0,-.006] for f in span(.618,.744,18)[::(1 if h==0 else -1)]]
    loft('Interceptor',[rib(y) for y in span(a+.02,b-.02,15)],'control',part,key)
    for y in [a+.081,b-.081]:
        rod('Interceptor pivot',axis(y-.054),axis(y+.054),.009,'steel',part,key)
        rod('Lug',wpt(j,y,.61,.016),wpt(j,y,.623,.051),.011,'steel',part)
    # Hinged hydraulic cylinder, continuous eye-to-eye length.
    y=(a+b)/2
    p=wpt(j,y,.626,.024)
    q=surface(y,.683,-.014)
    u=(axis(b)-axis(a)).normalized()
    p+=u*(q-p).dot(u)
    rod('Actuator mount',wpt(j,y,.596,.018),p,.012,'steel',part)
    rod('Interceptor bracket',q,surface(y,.683,-.002),.01,'alloy',part,key)
    rod('Servo pin',q-Vector((0,.025,0)),q+Vector((0,.025,0)),.014,'steel',part,key)
    end=lambda f:axis(a)+Matrix.Rotation(j*rad(30)*f,3,u)@(q-axis(a))
    v0=(q-p).normalized()
    def hinge_angle(f):
        v=(end(f)-p).normalized()
        return math.atan2(v0.cross(v).dot(u),v0.dot(v))
    rot='interceptor_cylinder_'+t
    slide='interceptor_rod_'+t
    curve=sorted([(j*f,f) for f in span(0,1,60)]+[(-j,0)])
    joint(rot,p,u,1,'spoilers',part,motion=[(x,hinge_angle(f)) for x,f in curve])
    initial=(q-p).length
    joint(slide,p,u,0,'spoilers',part,rot,motion=[(x,(end(f)-p).length-initial) for x,f in curve])
    d.RIG[slide]['travel']=tuple(v0)
    rod('Interceptor ram',p,p+v0*.073,.012,'steel',part,rot)
    rod('Moving piston',p+v0*.046,q,.007,'chrome',part,slide)

def wing():
    for j,t in SIDES:
        core(j,t)
        flap(j,t)
        spoiler(j,t)

LABEL_WING=dict(flaps=('兩段雙縫襟翼','Two-section double-slotted flaps','二分割ダブルスロッテッドフラップ'),
        spoilers=('左右單側擾流板','Left / right interceptor','左右のインターセプター'),
        ailerons=('差動副翼','Differential ailerons','差動補助翼'),
        ail_trim=('右副翼配平','Right aileron trim','右補助翼トリム'))
