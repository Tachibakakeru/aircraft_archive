"""Leonardo AW169 short-nose and AW189 offshore drive assemblies.
The two aircraft have different fin cutouts, tail rotor hubs, engines,
gearbox stations, blade plans and deck profiles. Positive Y is port.
"""
from leonardo_medium import *

def empennage(h):
    b,P=h.big,h.P
    station,z,width=(12.769,2.245,2.0) if b else (11.057,1.971,1.605)
    # Yaw clearance at the disc is provided by the inset trailing edge.
    sections=([(12.262,2.385,1.644),(12.572,2.529,1.497),(12.898,2.748,1.106),
               (13.482,3.372,.737),(13.814,3.745,.638),(13.952,3.875,.672),
               (14.102,3.977,.664)] if b else
              [(10.55,1.969,1.101),(10.581,2.226,1.042),(10.986,2.524,.851),
               (11.314,2.964,.636),(11.587,3.507,.531),(11.738,3.72,.462),(11.827,3.818,.484)])
    if h.aw139:
        station,z,width=11.739,2.136,2.11
        sections=[(11.533,2.29,1.508),(11.761,2.487,1.319),(12.14,2.783,1.008),
                  (12.728,3.363,.709),(13.09,3.676,.685),(13.235,3.843,.660)]
    foil('Pylon',[(P(x,0,u),ch) for x,u,ch in sections],-F,Y,'upper','vstab',tc=.198)
    chin=[(12.36,2.391,1.566),(12.568,2.008,1.066),(12.776,1.902,.615)] if b else [
           (10.706,1.996,1.224),(10.888,1.736,.974),(11.088,1.654,.39)]
    if h.aw139:chin=[(11.594,2.237,1.448),(11.867,1.883,.948),(12.155,1.756,.514)]
    foil('Skeg',[(P(x,0,u),ch) for x,u,ch in chin],-F,Y,'lower','vstab',tc=.163)
    for j,_ in SIDES:
        def p(t,dz=0,dx=0):return P(station+dx,j*t,z+dz)
        end=width-(.262 if b else .197)
        tip=.165 if b else .204
        rows=[(p(.01),.731 if b else .663),(p(.619),.717 if b else .659),(p(end-.094),.659 if b else .623)]
        foil('Tailplane',rows,-F,U,'upper','hstab',tc=.148)
        foil('Swept tip',[(p(end-.094+(width-end+.094)*u,tip*u**2.07,.143*u**1.831),
             (.659 if b else .623)*(1-.458*u**1.6)) for u in span(0,1,12)],-F,U,
             'band' if b else 'accent','hstab',tc=.148)
        rod('Tip light',p(width-.026,tip-.019,.164),p(width-.026,tip-.019,.211),.016,
            'ruby' if j>0 else 'green','hstab')
    rail('Tail drive cover',[h.skin(1,x,pi/2,.003) for x in span(h.back-.769,sections[2][0],36)],.053,'upper','vstab')
    zt=3.63 if h.aw139 else 3.62 if b else 3.30
    T=P(h.T,-.52 if b else -.419,zt)
    oval('Tail gearbox',P(h.T,0,zt),(.224,.162,.176),'upper','vstab')
    rod('Output shaft',P(h.T,-.097,zt),T+.048*Y,.064,'steel','vstab',None,21)
    oval('Beacon',P(sections[-1][0]+.065,0,sections[-1][1]+.02),(.067,.042,.042),'ruby','vstab')
    # Looking from the right, negative Y is toward the observer.
    spin('tailshaft',T,-Y,228 if b else 257,'vstab')
    rod('Tail spindle',T+.083*Y,T-.081*Y,.083,'silvergrey','vstab','tailshaft',22)
    rod('Spider',T-.061*Y,T-.121*Y,.051,'silver','vstab','tailshaft')
    n=4 if b else 3
    for i in range(n):
        blade='tailshaft_'+str(i)
        v=Matrix.Rotation(rad(36 if b else 15)+i*tau/n,3,Y)@U
        C=Y.cross(v)
        def pt(r,u=0,z=0):return T+r*v+C*u-Y*z
        joint(blade,pt(.173),v,rad(-17),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.068),pt(.18),.033,'steel','vstab','tailshaft')
        rod('Tail pitch link',pt(.034,.013,.101),pt(.166,.015,.009),.01,'silver','vstab','tailshaft')
        rod('Tail root',pt(.153),pt(.297),.031,'silvergrey','vstab',blade)
        rod('Blade bolt',pt(.245,0,-.039),pt(.245,0,.039),.015,'silver','vstab',blade)
        def section(r):
            ch=facing(.058,.216 if b else .178,.207,.342,r)
            turn=Matrix.Rotation(rad(-6+3*r),3,v)
            return [pt(r)+turn@((u-.287)*C+Y*math.copysign(d.naca(u,.113),sin(t)))*ch
                    for t in span(0,tau,21)[:-1] for u in [.5-.5*cos(t)]]
        start=.205
        for ratio,col in [(.258,'steel'),(.463,'white'),(.583,'ruby'),(.707,'white'),(.832,'ruby'),
                          (.963,'white'),(1,'saffron')]:
            stop=(h.tr-.006)*ratio
            strip('Tail blade',[section(r) for r in span(start,stop,4)],col,'vstab',blade,True,True)
            start=stop
    return T,p(width*.72)

def blade(v,h,pt,axis,C,N,key):
    def section(r):
        tip=facing(0,1,h.R-.318,h.R,r)**1.611
        chord=facing(.133,.414 if h.big else .354,.504,.904,r)*(1-.312*tip)
        turn=Matrix.Rotation(rad(10*(1-r/h.R)),3,axis)
        return [pt(r,tip*(.087 if h.big else .11),-.049*tip)+turn@(
                 (u-.27)*C+N*math.copysign(d.naca(u,.115),sin(t)))*chord
                 for t in span(0,tau,25)[:-1] for u in [.5-.5*cos(t)]]
    start=.491
    for ratio,col,n in [(.152,'steel',9),(.376,'graphite',7),(.512,'white',6),(.611,'ruby',4),
                        (.745,'white',4),(.849,'ruby',4),(.94,'white',5),(1,'saffron',11)]:
        stop=(h.R-.007)*ratio
        strip('Composite blade',[section(r) for r in span(start,stop,n)],col if h.big or col!='ruby' else 'white',
             'wing',key,True,True)
        start=stop

def engines(h):
    b,P=h.big,h.P
    if b:
        l,r,z,y=(5.899,7.761,2.871,.395)
        rows=[(2.733,.152,2.181,2.616),(3.238,.561,2.194,2.821),(4.196,.851,2.313,3.097),
              (4.791,.881,2.295,3.227),(5.583,.974,2.264,3.307),(6.631,.971,2.304,3.282),
              (7.792,.891,2.281,3.119),(8.671,.683,2.183,2.804),(9.152,.46,2.135,2.617),(9.821,.32,2.138,2.539),(10.064,.219,2.124,2.472)]
    else:
        l,r,z,y=(4.792,6.333,2.61,.313)
        rows=[(2.447,.204,1.819,2.395),(2.833,.449,1.971,2.579),(3.319,.567,2.014,2.791),
              (3.982,.683,2.036,2.914),(4.438,.761,2.045,2.923),(5.269,.819,2.003,2.924),
              (6.241,.774,2.082,2.887),(6.761,.695,2.041,2.779),(7.642,.491,1.997,2.406),
              (8.228,.324,1.961,2.303),(8.796,.241,1.931,2.166)]
    if h.aw139:
        l,r,z,y=5.412,7.074,2.749,.366
        rows=[(2.629,.132,2.111,2.515),(3.094,.461,2.156,2.7),(3.69,.712,2.211,2.927),
              (4.456,.813,2.219,3.083),(5.307,.897,2.212,3.15),(6.134,.92,2.209,3.132),
              (7.012,.807,2.217,3.018),(7.91,.655,2.116,2.701),(8.614,.434,2.079,2.467),(9.31,.184,2.104,2.291)]
    for j,tag in SIDES:
        def skin(x,t,d=0):
            w,bot,top=c.profile(rows,x)
            return P(x,j*(w+d)*abs(cos(t))**.637,.5*(bot+top)+(.5*(top-bot)+d)*math.copysign(abs(sin(t))**.66,t))
        for a,q,t,u in [(rows[0][0],l,-pi/2,pi/2),(l,r,-pi/2,.054),
                        (l,r,.993,pi/2),(r,rows[-1][0],-pi/2,pi/2)]:
            strip('Engine cover',[[skin(x,k) for k in span(t,u,29 if u-t>2 else 12)] for x in span(a,q,23)],'coat','engine')
        def panel(u,v,d=0):return skin(l+.012+(r-l-.024)*u,.073+.892*v,d)
        k='access_'+tag
        p,q=panel(0,1,.087),panel(1,1,.087)
        joint(k,p,p-q,rad(j*71),'engine_access','engine')
        sheet('Inspection',panel,'coat','engine',k,24,17)
        sheet('Liner',lambda u,v:panel(.021+.957*u,.031+.918*v,-.016),'pewter','engine',k,15,10)
        sill(panel,'Seal','engine',k)
        for x in (.062,.882):
            rod('Hinge arm',panel(x,.935),p.lerp(q,x),.014,'steel','engine',k)
            rail('Fastener',edge(panel,x,.133,x+.081,.133,3,.009),.009,'steel','engine',k)
        # Roll the intake lip around the forward edge of each cowling.
        def intake(t,k,dx):
            def f(a):return math.copysign(abs(a)**.594,a)
            x=l-.377+(.349 if b else .286)*f(cos(t))*k
            return skin(x,.342+.356*k*f(sin(t)),dx)
        strip('Inlet lip',[[intake(t,k,d) for t in span(0,tau,33)[:-1]] for k,d in
            [(1,-.029),(.953,.032),(.863,.054),(.798,.049),(.766,.026)]],'kevlar','engine',closed=True)
        strip('Inlet',[[intake(t,k,.021) for t in span(0,tau,33)[:-1]] for k in [.01,.232,.535,.815]],
              'sole','engine',closed=True)
        for x in (.763,.821,.879):
            rail('Cooling slot',[panel(x+t*.028,.364+t*.407,.009) for t in span(0,1,7)],.011,'steel','engine',k)
        def point(t):return P(l+t*(r-l),j*y,z)
        for a,q,w,col in [(-.137,.123,.181,'steel'),(.113,.298,.224,'pewter'),(.282,.432,.189,'graphite'),
                          (.415,.773,.208,'silvergrey'),(.76,1.008,.177,'steel')]:
            rod('PT6C-67C' if h.aw139 else 'CT7-2E1' if b else 'PW210',point(a),point(q),w,col,'engine',None,26)
        for t in [.127,.267,.439,.749]:
            rod('Split clamp',point(t),point(t+.016),.229,'silver','engine',None,29)
        for t in [.091,.826]:
            pad('Mount',point(t)-.173*U,F,Y,U,.039,.157,.075,'ink','engine')
            rail('Pipe',[point(t)-F*.04*u+Y*j*.236*sin(u)+U*.231*cos(u) for u in span(.686,2.813,18)],.012,'saffron','engine')
        rod('Accessory',point(.426)+j*.188*Y,point(.569)+j*.188*Y,.061,'ruby','engine',None,18)
        rail('Hydraulic feed',[point(x)+j*Y*u+U*v for x,u,v in [(.52,.211,.041),(.59,.24,.104),
             (.64,.231,.124),(.711,.197,.134),(.818,.174,.098)]],.016,'graphite','engine')
        if h.aw139:
            for t in (.32,.6):
                rail('Scavenge line',[point(t+x)+j*y*Y+U*u for x,y,u in
                     [(-.121,.174,-.118),(-.07,.237,-.073),(.021,.241,.051),(.074,.212,.099)]],.009,'silver','engine')
            for t in (.44,.684):
                rod('Igniter',point(t)+j*Y*.171,point(t)+j*Y*.238,.023,'saffron','engine')
        mid=P(7.615,.878*j,2.743) if h.aw139 else P(8.347,.924*j,2.851) if b else P(6.979,.828*j,2.611)
        axis=(-F*.602+Y*j*.866+U*.312).normalized()
        B=U.cross(axis).normalized()
        C=axis.cross(B)
        w=.213 if b else .192
        strip('Exhaust',[[mid+axis*(x-.017*cos(t))+(B*cos(t)+C*sin(t))*w*scale
              for t in span(0,tau,32)[:-1]] for x,scale in [(-.812,.714),(-.418,.776),(-.16,.957),
               (-.071,.98),(-.011,1),(.008,.979),(.007,.914),(-.093,.893),(-.266,.828)]],
              'silvergrey','engine',closed=True)
        rod('Throat',mid-axis*.241,mid-axis*.106,w*.877,'sole','engine',None,29)
    for t in (l-.031,r+.023):
        pad('Baffle',P(t,0,z-.061),F,Y,U,.018,.741 if b else .57,.197,'kevlar','engine')
    return P((l+r)/2,c.profile(rows,l)[0],z)

def fit(h,anchors):
    from agusta_drive import main
    t,s=empennage(h)
    anchors.update(wing=main(h,blade,mast=3.563 if h.aw139 else None),engine=engines(h),vstab=t,hstab=s)
