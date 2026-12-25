"""An-148-100 high wing, anti-icing panels and T-tail. Metres.
Antonov standard spec. 06-14..16 and sheets 55, 57-01. Hardware and foil
sections approximate. The 25 degree sweep is measured at quarter chord.
"""
from an148_gear import *
from regional_wing import panelset,loft,hinge,rear,rounded

def tail(top=H,cap_paint="red",lift=0):
    from an148_gear import P as at
    def P(s,y,z):return at(s,y,z+lift)
    def foil(le,te,q,s,tc):
        chord=te(q)-le(q)
        return .001+chord*d.naca(clamp((s-le(q))/chord),tc)
    vz,vend=3.962,7.855
    def vle(z):return 20.154+.918*(z-3.85)
    def vte(z):return 25.402+.605*(z-3.85)
    def vax(z):return mix(vle(z),vte(z),.6528)
    def vt(z,s):return foil(vle,vte,z,s,.10+.01*(z-3.85)/4.34)
    # Spec fig. 55-02, RLE fig. 1.1-1. Upper balance slopes down to
    # clear the elevators. Remove the wedge aft of the hinge only.
    def vertical(z,s,h):
        d=clamp((s-vax(z))/(vte(z)-vax(z)))
        relief=(.239*clamp(d/.248)+.049*d)*clamp((z-7.24)/.584)
        return P(s-.605*relief,h,z-relief)
    panelset('Fin','vstab','rudder','yaw',vz,vend,30,vertical,vle,vax,vte,vt,[],'white',folded_end=True)
    def rib(z,a,b,r):
        return [P(mix(a,b,f),j*r*d.naca(f,.2)*10,z)
                for j in [1,-1] for f in ease(0,1,24)[::j][:-1]]
    # Dorsal fillet follows the front spar and fairing ahead of the fin.
    rows=[(3.634,18.26,23.11,.244),(4.014,18.373,23.09,.196),
          (4.134,18.592,22.482,.165),(4.276,19.576,22.148,.159),
          (4.453,20.132,22.073,.145),(4.734,20.646,22.081,.139),
          (5.038,21.027,22.144,.12),(5.337,21.422,22.245,.084),
          (5.592,21.767,22.353,.045)]
    loft('Dorsal fillet',[rib(z,a,b,r) for z,a,b,r in rows],'white','vstab')
    loft('Fin foot',[rib(z,vle(z),vax(z)-.356,.22) for z in (3.536,3.861,4.227)],'white','vstab')
    loft('Rudder heel',[rib(z,a,b,r) for z,a,b,r in [(3.413,23.15,25.122,.127),(3.674,23.079,25.266,.15),(3.953,23.121,25.443,.114)]],'ice','vstab')
    loft('Tip block',[rib(z,s,e,h) for z,s,e,h in [(7.852,23.824,26.183,.143),(7.889,23.821,28.062,.146),
                       (7.967,23.896,28.136,.151),(8.099,24.017,28.173,.131),(8.162,24.235,27.625,.059)]],'white','vstab')
    # Stationary saddle below the tailplane, above the rudder cut.
    def saddle(f):
        x=mix(vax(7.824),vte(7.824),f)
        gap=.239*clamp(f/.248)+.049*f
        r=.006+.093*(1-f)
        def section(u):
            clearance=.018+.060*(1-ease01((f-.225)/.345))
            z=mix(7.824-gap+clearance,7.945,u)
            return P(x+.605*(z-7.824),0,z)
        return [section(u)+Vector((0,y*r,0)) for u,y in
              [(0,.72),(.03,.94),(.07,1),(.82,1),(1,.7),(1,-.7),(.82,-1),(.07,-1),(.03,-.94),(0,-.72)]]
    loft('Tailplane saddle',[saddle(f) for f in [.044,.092,.172,.248,.35,.47,.61,.76,.87,.988]],'ice','vstab')
    hz=top-.142
    def hle(y):return 24.613+.717*y
    def hte(y):return L-.347*(4.7-y)
    def hax(y):return mix(hle(y),hte(y),.68)
    def ht(y,s):return foil(hle,hte,y,s,.098)
    loft('Centre spine',[rib(z,a,b,r) for z,a,b,r in [(7.947,24.674,27.99,.26),(8.034,24.169,28.606,.35),
                   (8.137,24.638,28.124,.276),(top,25.062,26.156,.03)]],'ice','hstab')
    for j,tag in SIDES:
        def plane(y,s,h):return P(s,j*y,hz+h)
        panelset('Stabilizer','hstab','elevators','pitch_'+tag,.319,4.416,j*30,plane,hle,hax,hte,ht,[],
                 'white',[(-1,-2/3),(0,0),(1,1)])
        for a,b,col in [(0,.27,'white'),(4.436,4.583,'white'),(4.583,4.7,cap_paint)]:
            loft('Horizontal cap',[[plane(y,mix(hle(y),hte(y),t),v*ht(y,mix(hle(y),hte(y),t))*(1-.83*ease01((y-4.585)/.115)))
                for v in [1,-1] for t in ease(0,1,33)[::v]] for y in span(a,b,8)],col,'hstab')
        # Metallic leading edge de-icing and inspection lights.
        strip('Fin leading edge',[[P(s,j*(vt(z,s)+.002),z) for s in ease(vle(z),vle(z)+.236,11)]
             for z in span(5.447,7.796,28)],'alloy','vstab')
        for z in (6.24,6.969):
            s=vle(z)+.167
            rod('Fin light',P(s,j*(vt(z,s)-.01),z),P(s+.009,j*(vt(z,s)+.011),z),.044,'lamp','vstab')
        for y in (3.336,3.796,4.217):
            p=plane(y,hte(y)-.013,0)
            rod('Static wick',p,p+Vector((-.138,j*.026,0)),.004,'graphite','hstab','pitch_'+tag)

HALF=B/2
ROOT=.108*HALF
AIL=.75*HALF
END=.94*HALF
TIP=.968*HALF
DROOP=(.121*HALF,.28*HALF)
SLAT=(.30*HALF,7.597,10.856,TIP)
SECTIONS=[(ROOT,.155),(3.688,.13),(5.667,.116),(8.146,.113),(10.169,.112),(12.486,.111),(TIP,.11)]
# Use the straight quarter chord outside rib 3. Chord extrapolation
# inboard gives the original 4.05 reference taper.
VIRTUAL=87.32/(HALF*(1+1/4.05))
TAPER=(VIRTUAL-VIRTUAL/4.05)/HALF
SWEEP=math.tan(rad(25))+.25*TAPER
ANH=math.tan(rad(-5))
def C(y):return VIRTUAL-max(ROOT,y)*TAPER
def le(y):return 8.837+max(y-ROOT,0)*SWEEP
def station(y,f):return le(y)+f*C(y)
ROOT_Z=4.047
def zref(y):return ROOT_Z+max(y-ROOT,0)*ANH
def shape(y,f):
    # Incidence at root blends to the thinner outboard local section.
    return (.25-f)*math.tan(rad(3))+.013*sin(pi*f)
def pt(j,y,f,h=0):return P(station(y,f),j*y,zref(y)+C(y)*(shape(y,f)+h))
def skin(j,y,f,sign,h=0):
    tc=c.profile(SECTIONS,min(TIP,max(y,ROOT)))[0]
    return pt(j,y,f,h+sign*(d.naca(clamp(f),tc)+.001))
def axis(j,y):return pt(j,y,.7)
def thick(y):return skin(1,y,.7,1).z-axis(1,y).z

def fore(y):
    if DROOP[0]<=y<=DROOP[1]:return mix(.096,.108,(y-DROOP[0])/(DROOP[1]-DROOP[0]))
    return mix(.133,.1674,clamp((y-SLAT[0])/(TIP-SLAT[0])))

def spar(j,tag,tip_factory=None):
    # Tiered spoiler recess. Under the aft lip are openings above the
    # retracted flap, with ribs and a hydraulic jack in each bay.
    def row(y,lid,tip):
        st=fore(y)
        if lid:
            path=[skin(j,y,f,1) for f in ease(st,.581,25)]
            path.extend(pt(j,y,f,h) for f,h in [(.581,.007),(.671,.002),(.705,-.012)])
            path.extend(skin(j,y,f,-1) for f in ease(.705,st,28))
        elif tip:
            path=[skin(j,y,f,u) for u in [1,-1] for f in ease(st,1,36)[::u]]
        else:
            path=[skin(j,y,f,1) for f in ease(st,.70,34)[:-1]]
            path.extend(rounded(lambda x,h:P(x,j*y,axis(j,y).z+h),station(y,.7),thick(y)+.001,1.06))
            path.extend(skin(j,y,f,-1) for f in ease(.7,st,36)[1:])
        return path
    cuts=[(0,ROOT,False,True),(ROOT,AIL,True,False),(AIL,END,False,False),(END,TIP,False,True)]
    for a,b,lid,tip in cuts:
        # Break at changes of leading device to keep the recess square.
        for low,high in zip([0,*DROOP,SLAT[0]],[*DROOP,SLAT[0],TIP]):
            x,y=max(a,low),min(b,high)
            if x>=y:continue
            vals=span(x+.00001,y-.00001,max(5,round((y-x)*7)))
            if low!=SLAT[0]:
                loft('Wing box',[row(v,lid,tip) for v in vals],'white','wing')
            else:
                # Leave the monorail pockets open in the front spar.
                ribs=[row(v,lid,tip) for v in vals]
                strip('Wing box',ribs,'white','wing')
                for v in [ribs[0],ribs[-1]]:mesh('Closure',v,[tuple(range(len(v)))],'white','wing',None,False)
                start=x
                for z in sorted(u+(v-u)*t for u,v in zip(SLAT,SLAT[1:]) for t in [.20,.77] if x<u+(v-u)*t<y)+[y+.032]:
                    end=z-.032
                    if start<end:
                        strip('Front spar',[[skin(j,s,fore(s),sig) for sig in [1,-1]] for s in span(start,end,11)],'steel','wing')
                    start=z+.032
    for a,b in [(0,DROOP[0]),(DROOP[1],SLAT[0])]:
        for x,y in [(a,min(b,ROOT)),(max(a,ROOT),b)]:
            if x>=y:continue
            loft('Fixed nose',[[skin(j,v,f,u) for u in [1,-1] for f in ease(.00001,fore(v),22)[::-u]]
                 for v in span(x+.00002,y-.00002,16)],'white','wing')
    for y in [mix(a,b,q) for a,b in zip(SPOILER,SPOILER[1:]) for q in (.025,.231,.718,.956)]:
        loft('Rib',[[pt(j,v,f,h) for f,h in [(.59,.005),(.60,.027),(.698,.012),(.699,-.013)]]
                 for v in [y-.006,y+.006]],'alloy','wing')
    (tip_factory or rounded_tip)(j)
    # Plain outboard aileron on the swept 70% line.
    k='aileron_'+tag
    hinge(k,'wing','ailerons',20,axis(j,AIL),axis(j,END))
    def side(y):
        return rear(lambda s,h:P(s,j*y,axis(j,y).z+h+(shape(y,clamp((s-le(y))/C(y)))-shape(y,.7))*C(y)*clamp((s-station(y,.70))/.144)),
                   station(y,.7),station(y,1),thick(y)-.007,.003,1.055)
    loft('Aileron',[side(v) for v in span(AIL+.032,END-.017,27)],'control','wing',k)
    for y in (AIL+.156,AIL+1.229,END-.13):
        rod('Aileron pivot',axis(j,y-.068),axis(j,y+.068),.014,'steel','wing',k)
    for y in (END-.143,END-.378):
        p=pt(j,y,.994)
        rod('Static wick',p,p+Vector((-.147,.031*j,0)),.004,'graphite','wing',k)

def rounded_tip(j):
    for a,b,col in [(TIP,HALF-.122,'white'),(HALF-.122,HALF,'red')]:
        def tiprow(y):
            r=(y-TIP)/(HALF-TIP)
            def one(f,u):
                v=skin(j,y,f,u)
                v.x-=(1-f)*(.33*(1-math.sqrt(max(0,1-r*r))))+.013*r
                v.z=mix(pt(j,y,f).z,v.z,1-.866*r**4)
                return v
            return [one(f,u) for u in [1,-1] for f in ease(0,1,37)[::u]]
        loft('Rounded wingtip',[tiprow(y) for y in ease(a,b,23)],col,'wingtip')
    v=pt(j,HALF-.047,.32)
    oval('Position lens',v,(.109,.046,.034),'red' if j==1 else 'green','wingtip')
    for u in (.49,.74,.928):
        p=pt(j,HALF-.049,u)
        rod('Tip wick',p,p+Vector((-.123,j*.043,0)),.004,'slate','wingtip')

def leading(j,tag):
    # Drooping inboard nose is sealed by a radiused cuff behind it.
    a,b=DROOP
    k='nose_'+tag
    def loc(y):return pt(j,y,fore(y)-.037)
    hinge(k,'wing','slats',j*17,loc(a),loc(b))
    def rib(y):
        def curve(t):
            u=fore(y)-.037
            if t>0:return skin(j,y,u,1)
            return skin(j,y,u,-1)
        return ([skin(j,y,f,1) for f in ease(fore(y)-.037,0,22)]
                +[skin(j,y,f,-1) for f in ease(0,fore(y)-.037,22)]
                +[loc(y)+Vector((-.033*C(y)*cos(t),0,(curve(t)-loc(y)).length*sin(t))) for t in span(-pi/2,pi/2,33)[1:-1]])
    loft('Droop nose',[rib(y) for y in span(a+.032,b-.044,23)],'alloy','wing',k)
    for sig in [1,-1]:
        strip('Cuff',[[skin(j,y,fore(y)+t,sig,sig*(.009-.286*t)) for t in span(-.037,.001,14)] for y in span(a,b,28)],'control','wing')
    def outboard(y,t,u):
        # Scarf cut along the path swept by the outboard leading edge.
        y+=.098*(.56-t)*clamp(1-abs(y-(TIP-.16))/.144)
        return skin(j,y,mix(.00001,fore(y)-.004,t),u)
    loft('Stationary slat tip',[[outboard(y,t,u) for u in [1,-1] for t in ease(0,1,31)[::-u]]
              for y in span(TIP-.143,TIP,12)],'alloy','wingtip')
    # Three outer sections follow a single circular-rail axis on each side.
    def line(y):return pt(j,y,.147,-.005)+Vector((0,0,-.628))
    base=line(SLAT[0])
    u=(line(TIP)-base).normalized()
    angle=j*rad(22)
    for n,(a,b) in enumerate(zip(SLAT,SLAT[1:])):
        k='slat_'+tag+str(n)
        joint(k,base,u,angle,'slats','wing')
        loft('Slat',[[outboard(y,t,v) for v in [1,-1] for t in ease(0,1,31)[::-v]]
             for y in span(a+.015,b-(.173 if n==2 else .015),34)],'alloy','wing',k)
        for y in (a+.20*(b-a),a+.77*(b-a)):
            p=pt(j,y,fore(y)-.012,.011)
            def at(t):return base+Matrix.Rotation(-angle*t,3,u)@(p-base)
            rail('Slat monorail',[at(t) for t in span(0,1.205,20)],.012,'steel','wing',k)
            rod('Roller guide',at(.168),at(.213),.024,'dusk','wing')

SPOILER=[ROOT,3.596,5.376,7.2,9.077,AIL]
def actuator(tag,unit,base,end,size):
    # Stroke and bearing angle are solved from pin centres on every rig.
    key,slider='ram_'+tag,'piston_'+tag
    p=end(0)
    aft=(p-base).normalized()
    normal=unit.cross(aft).normalized()
    path=[(t,end(t)-base) for t in span(0,1,50)]
    angles=[(t,math.atan2(v.dot(normal),v.dot(aft))) for t,v in path]
    lengths=[(t,v.length-(p-base).length) for t,v in path]
    joint(key,base,unit,1,'spoilers','wing',motion=angles)
    joint(slider,base,unit,0,'spoilers','wing',key,motion=lengths)
    d.RIG[slider]['travel']=tuple(aft)
    r=.004*size
    stop=.853*min(v.length for _,v in path)
    buf=max(v.length for _,v in path)-stop+.008
    assert buf<stop,(tag,buf,stop)
    def section(x,h):
        return [base+x*aft+r*h*(unit*cos(t)+normal*sin(t)) for t in span(0,tau,18)[:-1]]
    strip('Ram', [section(x,h) for x,h in [(r,.792),(2*r,1),(stop-r,1),(stop-r*.94,1.18),
           (stop,1.18),(stop,.595),(r,.595)]],'steel','wing',key,True)
    rod('Ram rod',p-aft*buf,p-aft*.009,.51*r,'chrome','wing',slider)
    for a,k in ((p,slider),(base,key)):
        rod('Actuator pin',a-.034*unit,a+.034*unit,r,'alloy','wing',k)

def spoilers(j,tag):
    for i,(a,b) in enumerate(zip(SPOILER,SPOILER[1:])):
        name=tag+str(i)
        key='spoiler_'+name
        deg=50 if i<2 else 40
        def axis_at(y):return skin(j,y,.595,1,-.009)
        l=axis_at(a)
        u=(axis_at(b)-l).normalized()
        hinge(key,'wing','spoilers',j*deg,l,axis_at(b))
        def rib(y):
            return [skin(j,y,f,1,h) for h,v in ((0,1),(-.0054,-1)) for f in span(.595,.743,15)[::v]]
        loft('Interceptor',[rib(y) for y in span(a+.029,b-.024,18)],'control','wing',key)
        for y in (a+.122,b-.122):
            v=l+u*((axis_at(y).y-l.y)/u.y)
            rod('Plate hinge',v-.041*u,v+.041*u,.012,'graphite','wing',key)
            rod('Spar lug',v-Vector((0,0,.009)),pt(j,y,.584,.009),.007,'alloy','wing')
        # Two ground-only inner panels, three dual-purpose outer panels.
        y=mix(a,b,.477)
        q=skin(j,y,.68,1,-.012)
        p=pt(j,y,.596,.017)
        p+=u*(q-p).dot(u)
        rod('Upper fork',q,skin(j,y,.68,1,-.003),.006,'graphite','wing',key)
        rod('Lower fork',p,p-Vector((0,0,C(y)*.016)),.008,'alloy','wing')
        actuator(name,u,p,lambda t:l+Matrix.Rotation(rad(j*deg*t),3,u)@(q-l),C(y))

FLAPS=[ROOT,5.392,AIL]
PODS=[(2.871,4.502),(7.059,9.71)]
def flaps(j,tag):
    for n,(a,b) in enumerate(zip(FLAPS,FLAPS[1:])):
        key='flap_'+tag+str(n)
        def pivot(y):return pt(j,y,.738,-.177)
        hinge(key,'wing','flaps',-j*40,pivot(a),pivot(b))
        def section(y,profile):return [pt(j,y,f,h) for f,h in profile]
        # Two open slots: fixed deflector on the moving flap assembly,
        # then the fully rounded main nose. No intact wing underneath.
        def foil(y,start,end,r,rise,slope):
            def point(f,sig):
                return pt(j,y,mix(start,end,f),rise+slope*f+sig*(d.naca(f,.17)*r+.00084))
            # On retraction the inner root stops outside the pressure
            # barrel. Scarf it to leave room for the swept hinge's
            # inboard component as the main element passes the windows.
            old=y
            out=[]
            for v in (1,-1):
                for f in ease(0,1,29)[::v]:
                    y=old+(.201+.089*f if start>.75 else .222+.025*f)*clamp(1-(old-ROOT-.029)/.66)
                    out.append(point(f,v))
            return out
        vals=span(a+(.062 if n else .029),b-.038,31)
        loft('Fixed deflector',[foil(y,.713,.797,.151,.013,-.01) for y in vals],'ice','wing',key)
        loft('Double slot main',[foil(y,.769,1,.293,-.027,.027) for y in vals],'white','wing',key)
        for y in [a+.354,*PODS[n],b-.136]:
            loft('Deflector web',[section(v,[(.737,.012),(.747,.012),(.818,-.026),(.806,-.028)])
                for v in (y-.012,y+.012)],'steel','wing',key)
        # The fairing is split at the frame bearing. Its afterbody is
        # driven with the per-panel hinge rather than left on the pylon.
        for y in PODS[n]:
            r=.082+.008*C(y)
            def ring(f,h,ratio):
                v=pt(j,y,f,h)
                return [v+r*ratio*Vector((0,cos(t),sin(t)*1.24)) for t in span(0,tau,28)[:-1]]
            loft('Fixed track fairing',[ring(*row) for row in [
                 (.406,-.052,.05),(.435,-.056,.495),(.495,-.074,.77),(.552,-.09,.934),
                 (.606,-.108,1),(.654,-.132,1),(.684,-.152,.91),(.738-.084/C(y),-.17,.846),(.738-.072/C(y),-.171,.839)]],'ice','wing')
            loft('Track pylon',[section(u,[(.491,-.019),(.687,-.029),(.688,-.163),(.562,-.094)])
                 for u in (y-.048,y+.048)],'white','wing')
            loft('Mobile track fairing',[ring(*row) for row in [
                 (.738+.098/C(y),-.174,.86),(.806,-.174,.906),(.866,-.167,.85),(.934,-.16,.69),
                 (.988,-.156,.511),(1.038,-.152,.273),(1.061,-.151,.12),(1.066,-.15,.029)]],'ice','wing',key)
            v=pivot(y)
            axis=(pivot(b)-pivot(a)).normalized()
            rod('Fairing pin',v-.08*axis,v+.08*axis,.032,'steel','wing',key,24)
            for side in (1,-1):
                u=v+axis*side*.069
                rod('Fairing rod',pt(j,y,.675,-.157)+axis*side*.069,u,.019,'steel','wing')
            # The upper beavertail encloses the moving support links
            # when retracted. A radial socket hides the pin in side view.
            for cheek in (-1,1):
                shift=cheek*.09*axis
                rod('Bearing cheek',pivot(y)+shift-axis*.009,pivot(y)+shift+axis*.009,.042,'steel','wing')
            loft('Fairing dorsal shell',[section(u,[(.738+.119/C(y),-.167),(.799,-.04),(.848,-.039),(.973,-.016),(.96,-.161)])
                 for u in (y-.041,y+.041)],'ice','wing',key)
            rod('Boat yoke',v,pt(j,y,.811,-.173),.025,'slate','wing',key)
            for f,h in [(.803,-.032),(.926,-.019)]:
                rod('Track linkage',pt(j,y,f-.033,-.172),pt(j,y,f,h),.023,'steel','wing',key)
            rod('Rocker',pt(j,y,.84,-.173),pt(j,y,.785,-.024),.013,'alloy','wing',key)
