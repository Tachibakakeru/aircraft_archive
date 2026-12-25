"""Distinct 429 scissor-tail and 412EPX high fin / twin-pack installations."""
from bell_utility import *
from bell_drive import rotor

def tail_rotor(h,T,B):
    # Local Y points outboard. The two 429 yokes are axially separated.
    g=h.light
    R=.825 if g else 1.305
    X=B.cross(U).normalized()
    spin('tailshaft',T,B,-168 if g else 143,'vstab')
    rod('Output shaft',T-.426*B,T-.103*B,.059,'steel','vstab',None,21)
    rod('Tail spindle',T-.119*B,T+.097*B,.084,'graphite','vstab','tailshaft',24)
    rod('Spider',T+B*.075,T+B*.144,.052,'silver','vstab','tailshaft',18)
    for i in range(4 if g else 2):
        a=rad((19 if i<2 else 73)+180*(i%2))
        v=X*sin(a)+U*cos(a)
        chord=B.cross(v)*(1 if g else -1)
        mid=T+((-.044 if i<2 else .045) if g else 0)*B
        def pt(r,b=0,w=0):return mid+r*v+b*chord+w*B
        k='tailshaft_'+str(i)
        joint(k,pt(.128),v,rad(-16 if g else 14),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.043),pt(.164),.029,'steel','vstab','tailshaft')
        rod('Tail root',pt(.131),pt(.242),.026,'silvergrey','vstab',k)
        rod('Tail pitch link',pt(.117,.088),pt(.135,.011),.01,'silver','vstab','tailshaft')
        rod('Pitch rod',pt(.117,.088),T+B*.116+chord*.041,.009,'steel','vstab','tailshaft')
        def section(r):
            sweep=facing(0,1,.723,R,r)**2 if g else 0
            ch=(.118 if g else .209)*facing(.437,1,.173,.304,r)*(1-.183*sweep)
            bend=Matrix.Rotation(rad((-6+3*r/R)*(1 if g else -1)),3,v)
            return [pt(r,.048*sweep)+bend@((x-.252)*chord+B*math.copysign(d.naca(x,.116),sin(t)))*ch
                for t in span(0,tau,20)[:-1] for x in [.5-.5*cos(t)]]
        for lo,hi,n,col in [(.19,.301,5,'steel'),(.301,R-.314,11,'graphite'),(R-.314,R-.206,2,'white'),
                           (R-.206,R-.115,2,'graphite'),(R-.115,R-.01,10,'white')]:
            strip('Blade',[section(u) for u in span(lo,hi,n)],col,'vstab',k,True,True)

def tail429(h):
    P=h.P
    s,z=h.D-h.R+h.M-.825,2.249
    B=Matrix.Rotation(rad(-6.1),3,U)@Y
    T=P(s,.382,z)
    def skin(x,t,d=0):
        y,b,w=c.profile([(5.54,.543,1.941,2.29),(6.194,.486,1.932,2.369),
                        (6.746,.382,1.929,2.386),(7.39,.271,1.747,2.38),
                        (9.461,.151,1.866,2.368),(s,.121,1.966,2.344)],x)
        return P(x,(y+d)*cos(t),.5*(w+b)+(.5*(w-b)+d)*sin(t))
    strip('Fairing',[[skin(x,t) for t in span(0,tau,34)[:-1]] for x in span(5.55,s,42)],'trim','vstab',closed=True,caps=True)
    rail('Drive housing',[skin(x,pi/2,-.018) for x in span(6.332,s-.111,21)],.063,'trim','vstab')
    for j,tag in SIDES:
        for x1,x2,mat in [(5.865,6.248,'coat'),(6.272,6.366,'pearl')]:
            def band(u,v):
                t=(v-.5)*pi
                return skin(x1+(x2-x1)*u+.447*(1-v),t+(0 if j>0 else pi-2*t),.007)
            sheet('Stripe',band,mat,'vstab',nu=5,nv=21)
        for x in (8.392,10.194):
            rod('Aerial',skin(x,-pi/2),skin(x,-pi/2)-U*.216-F*.137,.015,'ink','vstab')
        def st(v,b=0):return P(9.443+v*.092,j*1.501*v,2.021-.023*v+b)
        foil('Stabilizer',[(st(v),w) for v,w in [(0,.68),(.71,.623),(.974,.579),(1,.531)]],
             -F,U,'trim','hstab',tc=.132)
        for k in [-1,1]:
            foil('Finlet',[(st(.983,b*k)-F*d,w) for b,d,w in [(0,-.207,.611),(.243,-.033,.523),
                 (.466,.076,.435),(.491,.092,.38)]],-F,Y,'trim','hstab',tc=.083)
        oval('Light',st(.989),(.062,.023,.04),'ruby' if j>0 else 'green','hstab')
    y=-.187
    for k in (-1,1):
        foil('Fin',[(P(s+dx,y,w),ch) for w,dx,ch in ([(2.074,-.118,.486),(2.462,-.026,.536),
              (3.072,.177,.511),(3.14,.196,.649),(3.766,.489,.456),(3.942,.556,.364),
              (3.972,.571,.331)] if k>0 else [(1.194,.241,.374),(1.228,.209,.422),
              (1.711,-.056,.585),(2.104,-.118,.491)])],-F,Y,'trim','vstab',tc=.149)
    for b in [2.839,3.061]:
        foil('Flash',[(P(s+.141+.43*(t-2.98),y,t),.665) for t in (b,b+.072)],-F,Y,'coat','vstab',tc=.136)
    oval('Beacon',P(s+.621,y,4.003),(.048,.037,.037),'ruby','vstab')
    rail('Guard',[P(s+.316,y,1.227),P(s+.533,y,1.084),P(s+.872,y,1.071)],.018,'seal','vstab')
    oval('Transmission',T-B*.368,(.196,.217,.166),'trim','vstab')
    tail_rotor(h,T,B)
    return T,st(.686)

def tail412(h):
    P=h.P
    s=h.D-h.R+h.M-1.305
    T=P(s,-.528,3.235)
    def skin(x,t,d=0):
        q=(x-6.62)/6.281
        r=.589-.407*q+d
        return P(x,r*cos(t),1.401+q*.384+(r+.055)*sin(t))
    strip('Rear plug',[[skin(12.901,t).lerp(P(13.011,0,1.785),u) for t in span(0,tau,41)[:-1]]
            for u in (0,.129,.351,.681,.931)],'marine','fuselage',closed=True,caps=True)
    # Separate panels around an actual luggage well in the starboard skin.
    a,b=7.296,8.64
    def frame(u,v,d=0):return skin(a+(b-a)*u,pi+.653-1.254*v,d)
    for l,r,lo,hi in [(6.62,a,0,tau),(a,b,0,pi-.601),(a,b,pi+.653,tau),(b,12.901,0,tau)]:
        strip('Tail cone',[[skin(x,t) for t in span(lo,hi,41 if hi-lo>4 else 23)]
            for x in span(l,r,21 if l==b else 11)],'marine','fuselage')
    leaf=quad(frame,.016,.984,.031,.971)
    k='hold_R'
    hinge=leaf(0,1,.081)
    joint(k,hinge,hinge-leaf(1,1,.081),rad(-91),'cargo_aft','fuselage')
    sheet('Baggage hatch',leaf,'marine','fuselage',k,19,19)
    sheet('Liner',lambda u,v:leaf(u,v,-.026),'seal','fuselage',k,13,12)
    sill(leaf,'Lip','fuselage',k,'ink')
    sill(frame,'Sill','fuselage',None,'seal')
    latch(leaf,.354,.127,'fuselage',k)
    def inside(u,v,d=0):
        q=frame(u,v)
        q.y=.306
        return q
    strip('Recess',[loop(frame,-.018),loop(inside)],'linen','fuselage',closed=True)
    sheet('Hold back',inside,'seal')
    for t in (.097,.882):
        rod('Stay',leaf(t,.912),leaf(t,1,.082),.019,'silvergrey','fuselage',k)
        rod('Locker rail',frame(t,.028,-.041),inside(t,.028),.017,'steel','fuselage')
    for x in [7.692,8.244]:
        pad('Duffel',P(x,-.088,1.369),F,Y,U,.233,.193,.141,'calf')
        pad('Strap',P(x,-.088,1.369),F,Y,U,.023,.194,.142,'seal')
    for j in [-1,1]:
        def band(u,v,d=0):
            return skin(6.684+6.041*u,(0 if j>0 else pi)+j*(-.661+.836*u+.23*v),.005)
        if j>0:
            for t in (.534,.812):
                rail('Strake',[skin(x,t,.009) for x in span(6.739,12.078,23)],.029,'marine','fuselage')
        sheet('Swoop',quad(band,.341 if j<0 else 0,1,0,1),'pearl',nu=37,nv=5)
        sheet('Stripe',quad(band,.341 if j<0 else 0,1,1.12,1.249),'white',nu=36,nv=3)
    # Elevator shafts have a clearance collar on either side of the boom.
    for j,tag in SIDES:
        q=P(10.474,.411*j,1.608)
        axle='elevator_'+tag
        joint(axle,q,Y,rad(11),'elevators','hstab')
        rod('Elevator shaft',q-Y*j*.198,q+Y*j*.011,.045,'steel','hstab')
        foil('Elevator',[(q+Y*j*u,ch) for u,ch in [(.017,.852),(.924,.839),(1.347,.836),(1.404,.791)]],
             -F,U,'marine','hstab',axle,.127)
        rod('End cap',q+Y*j*1.372+F*.137,q+Y*j*1.379-F*.39,.022,'pearl','hstab',axle)
    rail('Torque tube',[skin(x,pi/2,-.039) for x in span(6.677,11.879,28)]+[P(s,0,3.226)],.097,'marine','vstab')
    foil('FastFin',[(P(x,0,z),w) for x,z,w in [(11.89,1.662,1.148),(11.959,1.899,1.158),
        (12.092,2.189,1.013),(12.714,2.961,.66),(12.797,3.167,.386),(12.815,3.281,.238)]],-F,Y,'marine','vstab',tc=.208)
    oval('Angle drive',P(s,0,3.198),(.238,.196,.136),'marine','vstab')
    oval('Light',P(s+.171,0,3.294),(.052,.058,.055),'ruby','vstab')
    rail('Skid',[P(11.239,0,1.581),P(12.788,0,1.493),P(12.946,0,1.498)],.022,'graphite','vstab')
    tail_rotor(h,T,-Y)
    return T,P(10.58,1.191,1.594)

def engines(h):
    g=h.light
    P=h.P
    # PT6T-9 Twin-Pac exhausts are close to the centreline and face aft.
    # The PW207 pair has lateral outlets and a shorter dorsal housing.
    shape=([(1.994,.211,2.108,2.205),(2.256,.389,2.086,2.393),(2.714,.529,1.999,2.701),
          (3.143,.632,1.982,2.863),(3.731,.707,1.991,2.972),(4.446,.719,2.008,2.989),
          (5.389,.689,1.922,2.962),(5.772,.586,1.841,2.88),(6.256,.451,1.921,2.628),
          (6.98,.317,1.971,2.411),(7.466,.219,1.982,2.303)]
         if g else [(1.917,.491,2.118,2.306),(2.287,.656,2.064,2.371),(2.969,.737,2.037,2.547),
          (3.381,.713,2.034,2.979),(3.643,.664,2.006,3.078),(4.561,.817,1.944,3.064),
          (5.197,.866,1.945,2.925),(5.877,.828,1.913,2.711),(6.292,.741,1.846,2.626),
          (6.596,.587,1.863,2.464),(6.728,.518,1.876,2.041)])
    x0,x1,y,z=(4.561,5.312,.344,2.514) if g else (4.501,5.868,.479,2.414)
    for j,tag in SIDES:
        def skin(x,t,d=0):
            w,b,u=c.profile(shape,x)
            return P(x,j*(w+d)*abs(cos(t))**.644,.5*(b+u)+(.5*(u-b)+d)*math.copysign(abs(sin(t))**.712,t))
        for l,r,lo,hi in [(shape[0][0],x0,-pi/2,pi/2),(x0,x1,-pi/2,-.363),(x0,x1,1.028,pi/2),(x1,shape[-1][0],-pi/2,pi/2)]:
            strip('Doghouse',[[skin(x,t) for t in span(lo,hi,24 if hi-lo>2 else 9)]
              for x in span(l,r,23 if hi-lo>2 else 11)],'coat','engine',closed=False)
        if g:
            sheet('Crown paint',lambda u,v:skin(2.206+1.671*u-.343*v,.676+.877*v,.007),'trim','engine',nu=19,nv=11)
            sheet('Vent',lambda u,v:skin(3.176+.418*u,.038+.361*v,.012),'sole','engine',nu=16,nv=8)
            for t in span(.097,.348,3):
                rail('Filter lattice',[skin(r,t,.019) for r in span(3.193,3.576,7)],.008,'steel','engine')
        else:
            sheet('Belt',lambda u,v:skin(2.461+1.772*u,-.085+.257*v,.007),'pearl','engine',nu=15,nv=7)
            sheet('Grille',lambda u,v:skin(6.016+.536*u,-.241+.503*v,.011),'ink','engine',nu=12,nv=7)
            for x in span(6.054,6.48,6):
                rail('Grid',[skin(x,t,.016) for t in span(-.193,.231,7)],.011,'silvergrey','engine')
        k='inspection_'+tag
        def panel(u,v,d=0):return skin(x0+.021+(x1-x0-.042)*u,-.316+1.295*v,d)
        p,q=panel(0,1,.056),panel(1,1,.056)
        joint(k,p,p-q,rad(j*67),'engine_access','engine')
        sheet('Engine cover',panel,'coat','engine',k,17,18)
        sill(panel,'Weather seal','engine',k)
        for u in [.113,.865]:
            rod('Hinge',panel(u,.923),p.lerp(q,u),.017,'steel','engine',k)
            rail('Catch',edge(panel,u-.051,.078,u+.021,.078,6,.013),.012,'silvergrey','engine',k)
        for i in range(2 if g else 3):
            a=.177+i*(.41 if g else .25)
            sheet('Intake',lambda u,v:panel(a+.179*u-.026*v,.363+.518*v,.008),'seal','engine',k,8,9)
            for t in (.459,.556,.657,.774):
                rail('Channel',edge(panel,a+.015,t,a+.133,t,4,.019),.009,'slate' if 'slate' in d.M else 'ink','engine',k)
        def ctr(u):return P(x0+u*(x1-x0),y*j,z+.035-.097*u)
        for a,b,r,m in [(-.189,.141,.178,'steel'),(.104,.392,.162,'ink'),(.37,.684,.191,'silvergrey'),
                      (.631,.963,.169,'steel'),(.937,1.339,.154,'seal')]:
            rod('PW207D1' if g else 'PT6T power section',ctr(a),ctr(b),r,m,'engine',None,21)
        for u in [.119,.373,.652,.928]:
            rod('Coupling',ctr(u),ctr(u+.024),.197,'silver','engine',None,19)
            rail('Fuel line',[ctr(u+.081*t)+.212*(U*cos(t)+Y*j*sin(t)) for t in span(.31,2.622,12)],
                 .012,'gold' if u==.373 else 'steel','engine')
        rod('Pump',ctr(.137)+j*Y*.196,ctr(.393)+j*Y*.196,.047,'ruby','engine',None,19)
        pad('Heat shield',ctr(.446)-.255*U,F,Y,U,(x1-x0)*.514,.239,.016,'seal','engine')
        mid=P(6.034,j*.801,2.585) if g else P(6.81,j*.431,2.561)
        axial=(-F+Y*j*.494+U*.128).normalized() if g else (-F+U*.143).normalized()
        across=axial.cross(U).normalized()
        up=across.cross(axial)
        strip('Exhaust',[[mid+axial*u+r*(across*cos(t)+up*sin(t)) for t in span(0,tau,31)[:-1]]
                 for u,r in [(-.781,.141),(-.432,.172),(-.163,.193),(-.042,.197),(.015,.206),
                             (.031,.191),(-.168,.164)]],'steel','engine',closed=True)
        rod('Throat',mid-.172*axial,mid-.111*axial,.181,'sole','engine',None,23)
    return P(x0+.302,.681,z)

def fit(h,hooks):
    T,S=tail429(h) if h.light else tail412(h)
    hooks.update(wing=rotor(h),engine=engines(h),vstab=T,hstab=S)
