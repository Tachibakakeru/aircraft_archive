"""Bell single-engine rotor installations. Dimensions in metres from
Bell 505 and 407GXi product specifications, standard / high gear."""
from bell_singles import *

def empennage(h):
    P=h.P
    a=h.small
    s,z,x0,z0,r=(9.705,1.975,4.719,1.515,.295) if a else (9.745,2.108,5.563,1.873,.331)
    T=P(s,.339,z)
    def skin(x,t,d=0):
        u=(x-x0)/(s-x0)
        R=r+(.103-r)*u+d
        return P(x,R*cos(t),z0+(z-z0)*u+R*sin(t))
    strip('Tail boom',[[skin(x,t) for t in span(0,tau,37)[:-1]] for x in span(x0,s,39)],'coat','fuselage',closed=True,caps=True)
    rail('Torque tube cover',[skin(x,pi/2,-.005) for x in span(x0,s-.02,19)],.038,'coat','vstab')
    for x in (x0+.481,s-1.932,s-.236):
        strip('Frame',[[skin(q,t,.003) for t in span(0,tau,32)[:-1]] for q in [x,x+.014]],'graphite','vstab',closed=True)
    for j,tag in SIDES:
        sheet('Stripe',lambda u,v:skin(x0+.123+(s-x0-.371)*u,pi*(j-1)*.5+j*(.034+.123*v-.291*u),.004),'butter','fuselage',nu=26,nv=4)
        q,half,ch=(7.434,1.08,.471) if a else (7.454,1.11,.506)
        def st(u,d=0):return P(q+u*(.032 if a else .083),j*u*half,z-(.351 if a else .234)+d)
        foil('Stabilizer',[(st(u),ch*v) for u,v in [(0,1.03),(.733,1),(.977,.936),(1,.891)]],-F,U,'coat','hstab',tc=.146)
        if not a:
            for direction in (1,-1):
                foil('End plate',[(st(.983,direction*w)-F*b,cw) for w,b,cw in
                  [(0,-.111,.358),(.184,.031,.312),(.423,.131,.319),(.472,.16,.302),(.483,.171,.221)]],
                    -F,Y,'coat','hstab',tc=.071)
            rod('Tip light',st(.983),st(1.025),.042,'red' if j>0 else 'green','hstab')
        else:
            for u in (.74,.873):
                pad('Fence',st(u,.029)-F*.118,F,Y,U,.156,.006,.043,'coat','hstab')
    y=-.124
    top=3.1 if a else 3.3
    for sign in [1,-1]:
        end=top-.074 if sign==1 else (1.004 if a else 1.19)
        off=.235 if a else .309
        if sign<0:off=.316
        foil('Tail fin',[(P(s+off*u-.124,y,z+(end-z)*u),width) for u,width in
            [(0,.368),(.159,.385),(.854,.36),(.969,.334),(1,.227)]],-F,Y,'coat','vstab',tc=.137)
    oval('Beacon',P(s+off-.119,y,top-.037),(.044,.047,.037),'ruby','vstab')
    rail('Stinger',[P(s+.271,y,1.247 if a else 1.437),P(s+.46,y,1.015 if a else 1.17),
                    P(s+.799,y,1.04 if a else 1.179)],.016,'steel','vstab')
    oval('Gear head',P(s,0,z),(.148,.183,.128),'coat','vstab')
    rod('Output shaft',P(s,.048,z),T-.052*Y,.047,'steel','vstab',None,21)
    spin('tailshaft',T,Y,-164,'vstab')
    rod('Tail spindle',T-Y*.077,T+Y*.045,.071,'graphite','vstab','tailshaft',22)
    rod('Spider',T+.04*Y,T+.085*Y,.041,'silver','vstab','tailshaft')
    for i in range(2):
        v=Matrix.Rotation(rad(18+180*i),3,Y)@U
        chord=Y.cross(v)
        k='tailshaft_'+str(i)
        def pt(r,b=0,y=0):return T+r*v+b*chord+y*Y
        joint(k,pt(.128),v,rad(-16),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.034),pt(.145),.028,'steel','vstab','tailshaft')
        rod('Tail pitch link',pt(.018,.021,.067),pt(.144,.015,.007),.009,'silver','vstab','tailshaft')
        rod('Tail root',pt(.116),pt(.224),.021,'silvergrey','vstab',k)
        def section(r):
            ch=(.131 if a else .134)*facing(.439,1,.164,.237,r)
            bend=Matrix.Rotation(rad(-6+4*r),3,v)
            return [pt(r)+bend@((x-.273)*chord+Y*math.copysign(d.naca(x,.126),sin(t)))*ch
                 for t in span(0,tau,21)[:-1] for x in [.5-.5*cos(t)]]
        for lo,hi,n,col in [(.173,.226,4,'steel'),(.226,.594,9,'graphite'),(.594,.667,2,'white'),
                              (.667,.751,2,'ruby'),(.751,.819,2,'white')]:
            strip('Anti-torque blade',[section(u) for u in span(lo,hi,n)],col,'vstab',k,True,True)
    return T,st(.619)

def rotor(h,relentless=False):
    a=getattr(h,'small',False)
    ep=getattr(h,'light',None) is False
    gr=getattr(h,'light',False)
    O=h.P(h.M,0,3.966 if relentless else 3.493 if gr else 3.518 if ep else 3.115 if a else 3.044)
    A=Matrix.Rotation(rad(3.5 if a else 0 if ep else 5),3,Y)@U
    X=Y.cross(A)
    spin('mainshaft',O,A,44 if relentless else 46,'wing')
    def disc(name,rows,mat,key='mainshaft'):
        strip(name,[[O+z*A+r*(X*cos(t)+Y*sin(t)) for t in span(0,tau,32)[:-1]] for z,r in rows],
             mat,'wing' if key else 'engine',key,True,True)
    disc('Gearbox',[(-.875,.18),(-.652,.131),(-.466,.111),(-.388,.086)],'steel',None)
    disc('Rotating mast',[(-.431,.051),(-.293,.048),(-.121,.056),(-.047,.077),(.048,.069)],'silver')
    disc('Swashplate',[(-.338,.092),(-.315,.17),(-.278,.161),(-.265,.084)],'steel')
    for i in range(3):
        v=X*cos(tau*i/3)+Y*sin(tau*i/3)
        rod('Servo',O-.649*A+v*.194,O-.389*A+v*.166,.026,'graphite','engine')
        rod('Servo shaft',O-.417*A+v*.172,O-.318*A+v*.137,.012,'silver','engine')
    if a:
        # Underslung seesaw, yoke passes underneath the cross pin.
        disc('Hub nut',[(.023,.056),(.106,.05),(.116,.038),(.135,.032)],'steel')
        disc('Pin boss',[(-.039,.088),(.068,.079)],'graphite')
    else:
        disc('Flexbeam plate',[(-.057,.163),(-.034,.27),(.033,.25),(.052,.211)],'graphite')
        disc('Cap bolt',[(.012,.072),(.116,.075)],'silvergrey')
        if relentless:
            disc('Hub fairing',[(.079,.077),(.092,.391),(.126,.509),(.164,.458),(.213,.348),(.242,.113),(.244,.02)],'coat')
        elif ep or gr:
            for i in range(4):
                v=X*cos(i*pi/2)+Y*sin(i*pi/2)
                rod('Plate bolt',O+v*.168+A*.023,O+v*.168+A*.083,.022,'silver','wing','mainshaft')
            disc('Retainer',[(.032,.109),(.126,.099),(.146,.061)],'steel')
        else:disc('Hub fairing',[(.093,.068),(.104,.312),(.118,.347),(.139,.294),(.165,.153),(.177,.041)],'coat')
    count=5 if relentless else 2 if a else 4
    for i in range(count):
        theta=2*pi*i/count+(.122 if a else .314 if relentless else .587)
        v=X*cos(theta)+Y*sin(theta)
        C=-A.cross(v)
        cone=0 if a else rad(1.15 if relentless else 3 if gr else 2.5 if ep else 2)
        direction=cos(cone)*v+sin(cone)*A
        normal=cos(cone)*A-sin(cone)*v
        def pt(r,u=0,z=0):return O+direction*r+C*u+normal*(z-(.051 if a else 0))
        k='mainshaft_'+str(i)
        joint(k,pt(.344),direction,rad(13),'collective','wing','mainshaft')
        for j in (-1,1):
            if a:
                rod('Pin',pt(0,.034*j,.086),pt(0,.122*j,.086),.037,'steel','wing','mainshaft')
                rod('Fork',pt(0,.094*j,.086),pt(.19,.087*j),.033,'steel','wing','mainshaft')
            else:rod('Flexbeam',pt(.147,.102*j),pt(.292,.076*j),.032,'steel','wing','mainshaft')
            rod('Damper',pt(.163,.079*j),pt(.342,.054*j),.028,'graphite','wing','mainshaft')
            rod('Clevis',pt(.449,.036*j),pt(.631,.056*j),.023,'steel','wing',k)
        rod('Pitch bearing',pt(.216),pt(.48),.088,'kevlar','wing','mainshaft',22)
        rod('Grip root',pt(.405),pt(.719),.057,'steel','wing',k,19)
        rod('Pitch link',O+v*.112+C*.078-A*.276,pt(.262,.131,-.012),.012,'silver','wing','mainshaft')
        rod('Horn',pt(.278,.056),pt(.262,.131,-.012),.021,'graphite','wing','mainshaft')
        rod('Cuff',pt(.546),pt(.584),.071,('blue','red','green','gold','white')[i],'wing',k)
        rod('Bolt',pt(.659,0,-.069),pt(.659,0,.072),.021,'silver','wing',k)
        R=h.R
        def section(r):
            turn=Matrix.Rotation(rad((8.61 if a else 9.34)*(1-r/R)),3,direction)
            chord=(.472 if relentless else .358 if ep else .303 if gr else .33 if a else .272)*facing(.443,1,.62,.874,r)
            sweep=facing(0,1,R-.435,R,r)**2 if gr or relentless else 0
            chord*=1-.307*sweep
            return [pt(r,.15*sweep)+turn@((x-.266)*C+normal*math.copysign(d.naca(x,.119),sin(t)))*chord
                    for t in span(0,tau,24)[:-1] for x in [.5-.5*cos(t)]]
        if gr or ep:
            rod('Blade bolt',pt(.785,0,-.048),pt(.785,0,.046),.022,'silver','wing',k)
        if relentless:
            rod('Blade bolt',pt(.829,0,-.054),pt(.829,0,.055),.021,'silver','wing',k)
            regions=[(.611,.934,7,'silvergrey'),(.934,2.214,6,'white'),(2.214,4.981,12,'ruby'),
                     (4.981,6.233,3,'white'),(6.233,7.514,3,'ruby'),(7.514,8.047,8,'white'),
                     (8.047,R-.008,8,'gold')]
        elif gr:
            regions=[(.611,.876,7,'silvergrey'),(.876,2.496,12,'graphite'),(2.496,3.088,3,'white'),
                     (3.088,4.16,3,'ruby'),(4.16,4.743,3,'white'),(4.743,R-.008,14,'ruby')]
        else:regions=[(.611,.876,7,'silvergrey'),(.876,R-.428,22,'graphite'),
                            (R-.428,R-.287,2,'white'),(R-.287,R-.005,2,'gold' if a else 'white')]
        for lo,hi,n,col in regions:
            strip('Main blade',[section(u) for u in span(lo,hi,n)],col,'wing',k,True,True)
    return O

def power(h):
    P=h.P
    a=h.small
    shape=([(1.901,.201,1.912,2.018),(2.041,.254,1.909,2.083),(2.538,.314,1.92,2.42),
            (2.785,.352,1.898,2.501),(3.221,.418,1.934,2.456),(3.557,.463,1.893,2.502),
            (3.768,.49,1.853,2.521),(4.301,.475,1.741,2.503),(4.523,.392,1.632,2.37),
            (4.976,.295,1.605,2.039),(5.448,.159,1.579,1.824)]
        if a else [(1.733,.241,2.037,2.187),(2.015,.372,2.01,2.33),(2.204,.431,2.01,2.47),
               (2.552,.465,2.041,2.49),(2.779,.511,2.066,2.566),(3.084,.526,2.056,2.596),
               (3.698,.505,2.029,2.567),(4.438,.5,2.009,2.521),(5.037,.472,1.966,2.456),
               (5.747,.321,1.923,2.33),(6.038,.168,1.902,2.067)])
    lo,hi=(3.596,4.471) if a else (3.967,5.186)
    base,top=(-.194,1.046) if a else (.125,1.152)
    for j,tag in SIDES:
        def skin(s,t,d=0):
            w,b,u=c.profile(shape,s)
            return P(s,j*(w+d)*abs(cos(t))**.669,.5*(b+u)+(.5*(u-b)+d)*math.copysign(abs(sin(t))**.717,t))
        for l,r,b,u in [(shape[0][0],lo,-pi/2,pi/2),(lo,hi,-pi/2,base),(lo,hi,top,pi/2),(hi,shape[-1][0],-pi/2,pi/2)]:
            strip('Doghouse',[[skin(x,t) for t in span(b,u,23 if u-b>2 else 9)] for x in span(l,r,19)],'coat','engine')
        def panel(u,v,d=0):return skin(lo+.017+(hi-lo-.034)*u,base+.037+(top-base-.068)*v,d)
        k='inspection_'+tag
        p,q=panel(0,1,.074),panel(1,1,.074)
        joint(k,p,p-q,rad(j*74),'engine_access','engine')
        sheet('Service panel',panel,'coat','engine',k,16,18)
        sill(panel,'Seal','engine',k)
        for n in (.061,.932):
            rail('Lock',edge(panel,n-.024,.106,n+.023,.106,5,.009),.011,'silver','engine',k)
            rod('Hinge arm',panel(n,.927),q.lerp(p,1-n),.01,'steel','engine',k)
        for x in span(.115,.819,2 if a else 4):
            sheet('Inlet',lambda u,v:panel(x+.114*u-.036*v,.28+.587*v,.006),'sole','engine',k,7,7)
            for y in (.367,.486,.601,.712):
                rail('Mesh',edge(panel,x+.001-.033*y,y,x+.101-.033*y,y,4,.009),.005,'steel','engine',k)
        if not a:
            sheet('Filter',lambda u,v:skin(3.684+u*.238,.06+.896*v,.009),'graphite','engine',nu=9,nv=9)
            for i in range(3):
                rail('Cooling vent',[skin(5.32+.116*i-.074*t,.069+t*.437,.014) for t in span(0,1,8)],.015,'steel','engine')
        else:
            sheet('Inlet lip',lambda u,v:skin(2.826+u*.675,.248+.33*v,.007),'ink','engine',nu=13,nv=5)
        z=2.162 if a else 2.316
        for i in range(3):
            x=lo+.262+.188*i
            rail('Supply',[P(x+.069*t,j*.23*sin(t),z+.141*cos(t)) for t in span(.063,2.73,11)],.012,'gold' if i==0 else 'silver','engine')
        rod('Accessory',P(lo+.204,j*.284,z+.022),P(lo+.439,j*.284,z+.022),.048,'ruby','engine',None,16)
        # Fasten the accessory to a bracket and add fire seals and pipes
        # inside the removable panels, not on the inspection cover itself.
        for y in (.252,.383):
            rod('Bracket',P(lo+y,j*.117,z),P(lo+y,j*.278,z+.026),.021,'steel','engine')
        for u in ((.016,.985) if a else (-.021,1.019)):
            x=lo+(hi-lo)*u
            pad('Engine rail',P(x,j*.184,z-.013 if a else z-.058),F,Y,U,.014,.146 if a else .113,.145 if a else .121,'graphite','engine')
        rail('Hose',[P(lo+t,j*r,z+b) for t,r,b in [(.204,.282,.026),(.121,.27,.022),
            (.117,.216,.068),(.164,.175,.113),(.567,.136,.122),(.59,.107,.061)]],.011,'steel','engine')
        for t in (.311,.629):
            rod('Harness',P(lo+t,j*.139,z-.03),P(lo+t+.07,j*.25,z-.138),.018,'kevlar','engine')
    def center(u):return P(lo+(hi-lo)*u,0,z)
    for l,r,w,col in [(-.063,.202,.135,'steel'),(.194,.461,.166,'graphite'),(.449,.752,.148,'steel'),
                     (.749,.969,.158,'seal'),(.954,1.099,.12,'silvergrey')]:
        rod('Arrius 2R' if a else '250-C47E',center(l),center(r),w,col,'engine',None,24)
    for x in (.231,.441,.75,.918):
        rod('Band',center(x),center(x+.026),.171,'silver','engine',None,24)
    # A single upturned, hollow stack on each installation.
    mid=P(4.993,0,2.209) if a else P(4.63,0,2.692)
    axis=(-F+.389*U).normalized() if a else (-F+.67*U).normalized()
    up=Y.cross(axis)
    strip('Stack',[[mid+axis*u+(up*cos(t)+Y*sin(t))*w for t in span(0,tau,32)[:-1]] for u,w in
                   [(-.672,.11),(-.343,.131),(-.026,.14),(.002,.148),(.009,.132),(-.24,.119)]],
          'steel','engine',closed=True)
    rod('Inner stack',mid-.23*axis,mid-.125*axis,.129,'sole','engine',None,27)
    return P(lo+.324,.452,z)

def fit(h,hooks):
    T,S=empennage(h)
    hooks.update(wing=rotor(h),engine=power(h),hstab=S,vstab=T)
