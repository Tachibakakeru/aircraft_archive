"""N525TY external configuration. Nominal spans are in metres.
The gearbox interiors and inspection fittings are illustrative."""
from relentless_frame import *
from bell_drive import rotor


def empennage(h):
    P=h.P
    for j,tag in SIDES:
        end=P(15.277,j*1.763,1.958)
        foil('Tailplane',[(P(15.218+.059*r,j*r*1.79,1.958),w) for r,w in
                          [(0,.741),(.231,.681),(.873,.623),(.945,.609),(.973,.562),(.992,.453),(1,.336)]],
             -F,U,'coat','hstab',tc=.136)
        rod('Navigation light',end-F*.252,end-F*.323,.027,'ruby' if j>0 else 'green','hstab')
    tilt=rad(15.07)
    B=Matrix.Rotation(-tilt,3,F)@Y
    H=F.cross(B)
    T=P(15.715,.547,5.54-1.525*cos(tilt))
    root=T-.419*B
    foil('Fin',[(P(x,y,z),w) for x,y,z,w in [
        (13.902,0,2.032,1.965),(14.371,.009,2.182,1.456),(14.621,.018,2.317,1.107),
        (14.767,.033,2.583,.922),(15.04,.073,3.344,.831),(15.313,.121,4.065,.794),
        (15.387,.137,4.316,.712),(15.45,.147,4.396,.618),(15.51,.15,4.419,.472)]],
        -F,B,'coat','vstab',tc=.213)
    rail('Drive fairing',[h.skin(1,x,pi/2,.015) for x in span(9.341,14.752,26)],.057,'coat','vstab')
    oval('Beacon',P(15.743,.139,4.433),(.077,.05,.043),'ruby','vstab')
    oval('Transmission',root,(.24,.181,.173),'graphite','vstab')
    rod('Output shaft',root-.26*B,T-.051*B,.082,'steel','vstab',None,22)
    spin('tailshaft',T,B,-157,'vstab')
    rod('Tail spindle',T-B*.073,T+B*.041,.084,'graphite','vstab','tailshaft',22)
    rod('Spider',T+.04*B,T+.112*B,.056,'silver','vstab','tailshaft')
    for i in range(4):
        v=Matrix.Rotation(rad(11+90*i),3,B)@H
        C=B.cross(v)
        def pt(r,b=0,u=0):return T+v*r+b*C+u*B
        key='tailshaft_'+str(i)
        joint(key,pt(.173),v,rad(-14),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.034),pt(.209),.047,'steel','vstab','tailshaft')
        rod('Tail pitch link',pt(.018,.019,.098),pt(.189,.025,.017),.011,'silver','vstab','tailshaft')
        rod('Tail root',pt(.153),pt(.31),.033,'silvergrey','vstab',key)
        rod('Bolt',pt(.269,0,-.041),pt(.269,0,.042),.019,'graphite','vstab',key)
        def section(r):
            ch=.196*facing(.51,1,.254,.368,r)
            bend=Matrix.Rotation(rad(-8+3*r),3,v)
            return [pt(r)+bend@((x-.28)*C+B*math.copysign(d.naca(x,.126),sin(t)))*ch
                 for t in span(0,tau,21)[:-1] for x in [.5-.5*cos(t)]]
        for lo,hi,col in [(.252,.366,'steel'),(.366,.561,'sole'),(.561,.691,'ruby'),
                          (.691,.974,'graphite'),(.974,1.113,'white'),(1.113,1.237,'sole'),
                          (1.237,1.373,'white'),(1.373,1.517,'sole')]:
            strip('Anti-torque blade',[section(r) for r in span(lo,hi,4)],col,'vstab',key,True,True)
    return T,end-F*.2

def power(h):
    P=h.P
    def engine(s,j,z=2.593):
        return P(s,.514*j,z)
    profile=[(2.271,.156,2.044,2.252),(2.829,.551,2.112,2.514),(3.636,.69,2.114,2.719),
             (4.161,.852,2.084,2.841),(5.229,.94,2.082,2.99),(6.108,.962,2.081,3.054),
             (7.253,.96,2.092,3.077),(8.328,.929,2.037,3.035),(8.901,.861,2.032,2.97),
             (9.569,.655,2.069,2.625),(10.272,.433,2.091,2.37),(10.817,.128,2.118,2.165)]
    mast=[(3.981,.131,2.573,2.786),(4.295,.49,2.739,3.224),(4.583,.536,2.733,3.446),
          (5.063,.574,2.774,3.474),(6.596,.534,2.841,3.483),(7.104,.491,2.859,3.489),
          (7.263,.458,2.89,3.486),(7.432,.384,2.896,3.084)]
    lo,hi=6.367,8.207
    for j,tag in SIDES:
        def nacelle(s,t,d=0,rows=profile):
            w,bot,top=c.profile(rows,s)
            return P(s,j*(w+d)*abs(cos(t))**.688,.5*(bot+top)+(.5*(top-bot)+d)*math.copysign(abs(sin(t))**.646,t))
        for l,r,b,u in [(2.271,lo,-pi/2,pi/2),(lo,hi,-pi/2,-.613),(lo,hi,.951,pi/2),(hi,10.817,-pi/2,pi/2)]:
            strip('Engine cover',[[nacelle(x,t) for t in span(b,u,27 if u-b>2 else 10)] for x in span(l,r,21)],'coat','engine')
        strip('Mast fairing',[[nacelle(x,t,0,mast) for t in span(-pi/2,pi/2,17)] for x in span(3.981,7.432,29)],'coat','engine')
        def panel(u,v,d=0):return nacelle(lo+.018+(hi-lo-.036)*u,-.579+1.491*v,d)
        k='inspection_'+tag
        p,q=panel(0,1,.083),panel(1,1,.083)
        joint(k,p,p-q,rad(j*81),'engine_access','engine')
        sheet('Service panel',panel,'coat','engine',k,16,19)
        sill(panel,'Seal','engine',k)
        for n in (.087,.861):
            rod('Hinge arm',panel(n,.926),p.lerp(q,n),.018,'steel','engine',k)
            rail('Lock',edge(panel,n-.027,.097,n+.026,.097,5,.011),.012,'silver','engine',k)
        for n in (.131,.829):
            sheet('Cooling slots',lambda u,v:panel(n+.07*u,.195+.386*v,.005),'sole','engine',k,5,9)
            for t in (.238,.344,.45,.54):
                rail('Louver',edge(panel,n,t,n+.07,t,3,.011),.009,'graphite','engine',k)
        sheet('Filter',lambda u,v:nacelle(5.973+u*.374,-.219+1.22*v,.011),'ink','engine',nu=8,nv=10)
        for x in span(6.024,6.32,9):
            rail('Screen',[nacelle(x,t,.013) for t in span(-.173,.966,9)],.005,'pewter','engine')
        sheet('Mast vent',lambda u,v:nacelle(4.361+u*.651,.042+v*.526,.009,mast),'sole','engine',nu=12,nv=6)
        for x in (6.326,8.249):
            pad('Fire seal',engine(x,j,2.531),F,Y,U,.028,.314,.355,'graphite','engine')
        for l,r,w,mat in [(6.21,6.691,.185,'steel'),(6.657,7.071,.227,'silvergrey'),(7.068,7.582,.269,'steel'),
                          (7.57,7.993,.255,'graphite'),(7.987,8.579,.212,'silver')]:
            rod('CT7',engine(l,j),engine(r,j),w,mat,'engine',None,26)
        for x in (6.773,7.011,7.224,7.648,7.863):
            rod('Clamp',engine(x,j),engine(x+.024,j),.273 if x>7.1 else .239,'silver','engine',None,24)
        for x in (6.921,7.514):
            rail('Oil line',[engine(x+.123*t,j)+.294*(j*Y*sin(t)+U*cos(t)) for t in span(.2,2.373,11)],.013,'gold','engine')
        rail('Feed pipe',[engine(s,j,z)+j*Y*y for s,y,z in
             [(6.533,.151,2.557),(6.655,.293,2.709),(7.419,.307,2.699),(7.56,.297,2.501),(7.984,.226,2.486)]],
             .018,'steel','engine')
        rod('Starter',engine(6.831,j,2.499)+Y*j*.236,engine(7.184,j,2.499)+Y*j*.236,.069,'ruby','engine')
        # Aft-facing oblique outlets with a double-lipped rim.
        mid=P(9.106,j*1.003,2.749)
        axis=(-F+Y*j*.819+U*.18).normalized()
        W=axis.cross(U).normalized()
        V=W.cross(axis)
        strip('Stack',[[mid+axis*u+(V*cos(t)+W*sin(t))*w for t in span(0,tau,34)[:-1]] for u,w in
              [(-.779,.172),(-.418,.244),(-.076,.259),(-.021,.262),(.007,.248),(.007,.231),(-.343,.208)]],
              'steel','engine',closed=True)
        rod('Inner stack',mid-.318*axis,mid-.082*axis,.229,'sole','engine',None,33)
    rod('APU outlet',P(8.524,0,2.849),P(9.371,0,2.825),.103,'steel','engine',None,23)
    rod('Throat',P(9.364,0,2.825),P(9.379,0,2.825),.092,'sole','engine',None,23)
    return P(6.993,.936,2.601)

def fit(h,anchors):
    T,S=empennage(h)
    anchors.update(wing=rotor(h,relentless=True),engine=power(h),hstab=S,vstab=T)
