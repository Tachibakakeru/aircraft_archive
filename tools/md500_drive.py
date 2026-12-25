"""MD 369E/FF rotating group, tail and M250 installation.
Reference stations per MDHI §3 (2023) and drive section per CSP-FF.
The swashplate and push links illustrate packaging, not load transmission.
"""
from md500_frame import *

def engine(h):
    P=lambda s,y,z:h.P(s,y,z+h.lift)
    part='engine'
    # Concentric rings turn back inside the outlet. Keep the annular void.
    for i,(rows,col) in enumerate([
      ([(2.967,.086),(3.018,.197),(3.138,.194),(3.242,.159)],'silvergrey'),
      ([(3.221,.152),(3.391,.15),(3.456,.121),(3.525,.143)],'steel'),
      ([(3.509,.152),(3.549,.17),(3.696,.159),(3.733,.121)],'bronze'),
      ([(3.715,.119),(3.766,.113),(3.967,.121),(4.035,.128),(4.038,.119),(4.016,.113)],'seal'),
      ([(4.017,.113),(3.942,.106),(3.744,.097),(3.74,.001)],'dark')]):
        strip('M250 module',[[P(s,r*cos(t),1.338+r*sin(t)) for t in span(0,tau,35)[:-1]]
                   for s,r in rows],col,part,closed=True,caps=i<3)
    for s,r in [(3.031,.198),(3.18,.193),(3.258,.164),(3.413,.154),(3.545,.174),(3.665,.169)]:
        rod('Flange',P(s,0,1.338),P(s+.014,0,1.338),r,'silver',part,None,33)
    for j,_ in SIDES:
        for z in (1.079,1.543):
            rod('Engine stay',P(2.88,.297*j,z),P(3.431,.128*j,1.327),.024,'silvergrey',part)
        rail('Air pipe',[P(3.109,j*.155,1.394),P(3.244,j*.212,1.426),P(3.54,j*.166,1.403),P(3.707,j*.087,1.37)],
              .039 if h.hot else .029,'steel',part)
        for i in range(3):
            rail('Oil tubing',[P(3.061,j*.193,1.34-i*.044),P(3.193,j*.218,1.336-i*.042),P(3.424,j*.176,1.275-i*.021),P(3.543,j*.131,1.281-i*.01)],.008,'bronze',part)
        rod('Fuel control',P(3.151,.096*j,1.138),P(3.378,.096*j,1.163),.063,'ink',part)
    # The aft-facing inlet has a dark, recessed screen.
    def ring(s,w,b,t):
        return [P(s+.061*sin(q),w*math.copysign(abs(cos(q))**.55,cos(q)),
                  .5*(t+b)+.5*(t-b)*math.copysign(abs(sin(q))**.55,sin(q))) for q in span(0,tau,41)[:-1]]
    bands=[(1.936,.026,2.145,2.239),(1.987,.159,2.123,2.344),(2.146,.231,2.082,2.444),
           (2.307,.253,2.053,2.462),(3.346,.255,1.799,2.424),(3.564,.242,1.782,2.409),
           (3.571,.236,1.786,2.396),(3.545,.227,1.804,2.376)]
    strip('Inlet',[ring(*row) for row in bands],'coat',part,closed=True)
    strip('Filter',[ring(*row) for row in (bands[-1],(3.47,.221,1.849,2.367))],'dark',part,closed=True,caps=True)
    for j,_ in SIDES:
        stencil('530F' if h.hot else '500E',lambda u,v:P(2.887+.663*j*(u-.5),.258*j,2.216+.134*v),
                'emerald' if h.hot else 'platinum',part)
        for s in span(2.525,3.235,7):
            p=P(s,j*.251,2.083)
            rod('Intake latch',p,p+Y*j*.01,.012,'steel',part,None,10)
    return P(3.459,.379,1.264)

def empennage(h):
    hot=h.hot
    P=h.P
    tr=h.tail
    z=1.703 if hot else 1.817
    top=h.T
    # The tailcone flares out into the upper rear cabin. Its keel never
    # continues down through the clamshell doors beneath the tail.
    rows=[(2.961,.344,1.932+h.lift,.301),(3.142,.36,1.928+h.lift,.305),
          (3.489,.349,1.886+h.lift,.308),(3.857,.308,1.842+h.lift,.287),
          (4.067,.269,1.82+h.lift,.263),(4.284,.23,1.816+h.lift,.219),
          (4.527,.193,1.831+h.lift,.18),(4.701,.173,1.832+h.lift,.16),
          (5.011,.154,1.819+h.lift,.145),(tr-.16,.093,z,.09),(tr,.089,z,.083)]
    def point(s,t,d=0):
        w,b,r=c.profile(rows,s)
        return P(s,(w+d)*cos(t),b+(r+d)*sin(t))
    for a,b,col in [(.34,1.58,h.c),(1.58,2.81,h.c),(2.81,3.45,h.trim),(3.45,5.98,h.c),(5.98,tau+.34,h.trim)]:
        patch('Tail cone',point,2.961,tr,a,b,col,'fuselage',ns=57,nt=12)
    for s in (4.692,tr-.18):
        patch('Station ring',point,s,s+.018,0,tau,'steel','fuselage',off=.003,ns=2,nt=31)
    rod('Shaft fairing',point(3.857,pi/2),point(tr,pi/2),.026,h.c,'fuselage',None,17)
    # Swept asymmetric fin, ventral fin, tail skid, T-plane and tip plates.
    f='vstab'
    low=z-.731
    for stations,col in [([(0,-.18,.407),(.261,-.079,.401),(.824,.132,.302),(.986,.224,.289),(1,.246,.233)],h.trim if not hot else h.c),
                        ([(0,-.236,.358),(-.202,-.173,.304),(-.812,-.031,.186),(-1,-.007,.143)],h.trim if not hot else h.c)]:
        def st(t,s,ch):
            return P(tr+s,0,z+t*((top-z-.064) if t>0 else z-low)),ch
        foil('Fin',[st(*row) for row in stations],-F,Y,col,f,tc=.172)
    rail('Tail bumper',[P(tr+.021,0,low+.054),P(tr+.032,0,low-.091),P(tr+.063,0,low-.126),P(tr+.167,0,low-.12)],.014,'sole',f)
    oval('Beacon',P(tr+.11,0,z+.148),(.039,.036,.065),'ruby',f)
    for j,side in SIDES:
        foil('T plane',[(P(tr+s,j*y,top-.167),ch) for y,s,ch in
                         [(0,.168,.535),(.123,.173,.511),(.611,.243,.39),(.818,.258,.36)]],
             -F,U,h.c,'hstab',tc=.146)
        foil('End plate',[(P(tr+s,.82*j,top-y),ch) for y,s,ch in
                         [(.369,.163,.143),(.337,.159,.263),(.26,.173,.319),(.102,.242,.353),(.032,.277,.338),(0,.312,.252)]],
             -F,Y,h.c,'hstab',tc=.053)
        stencil('530F' if hot else '500E',lambda u,v:P(tr+.289+j*.251*(u-.5),j*.831,top-.238+.083*v),'enamel','hstab')
    T=P(tr,.249,z)
    oval('Tail gearcase',P(tr,0,z),(.123,.146,.098),'silvergrey',f)
    rod('Output shaft',P(tr,.079,z),T-.049*Y,.044,'steel',f,None,22)
    spin('tailshaft',T,Y,-204,f)
    rod('Tail spindle',T-Y*.071,T+.042*Y,.052,'graphite',f,'tailshaft',21)
    rod('Pitch spider',T+Y*.036,T+Y*.092,.027,'silver',f,'tailshaft')
    for i in range(2):
        v=Matrix.Rotation(rad(-32+180*i),3,Y)@U
        C=Y.cross(v)
        def pt(r,u=0,w=0):return T+v*r+C*u+Y*w
        k='tailshaft_'+str(i)
        joint(k,pt(.09),v,rad(-16),'yaw',f,'tailshaft')
        rod('Pitch fork',pt(.026),pt(.116),.025,'steel',f,'tailshaft')
        rod('Tail pitch link',pt(.009,.008,.078),pt(.115,.019),.009,'silver',f,'tailshaft')
        rod('Tail root',pt(.086),pt(.181),.021,'silvergrey',f,k)
        r=h.TR
        for a,b,col in [(.141,.194,'steel'),(.194,r-.356,'white'),(r-.356,r-.254,'ruby'),(r-.254,r-.152,'white'),(r-.152,r-.075,'ruby'),(r-.075,r-.004,'white')]:
            foil('Tail blade',[(pt(u),.116*facing(.516,1,.139,.214,u)) for u in span(a,b,3)],C,Y,col,f,k)
    return T,P(tr+.291,.533,top-.121)

def head(h):
    O=h.P(h.M,0,h.H)
    A=Matrix.Rotation(rad(2.85),3,Y)@U
    X=Y.cross(A)
    spin('mainshaft',O,A,51,'wing')
    def spun(name,rows,col,k='mainshaft'):
        strip(name,[[O+z*A+r*(X*cos(t)+Y*sin(t)) for t in span(0,tau,29)[:-1]]
                       for z,r in rows],col,'wing',k,True,True)
    spun('Gearbox',[(-.341,.134),(-.232,.11),(-.197,.077),(-.169,.062)],'steel',None)
    spun('Rotating mast',[(-.184,.051),(-.125,.064),(-.088,.074),(.044,.084)],'graphite')
    spun('Swashplate',[(-.146,.107),(-.139,.146),(-.112,.146),(-.103,.101)],'steel')
    for i in range(3):
        v=X*cos(tau*i/3)+Y*sin(tau*i/3)
        rod('Servo shaft',O+v*.137-.303*A,O+v*.104-.136*A,.01,'silver','wing')
    spun('Star',[(-.052,.101),(-.035,.175),(.025,.177),(.06,.134)],'graphite')
    spun('Hub cover',[(.057,.097),(.063,.238),(.074,.274),(.101,.211),(.139,.123),(.15,.039)],'sole')
    for i in range(5):
        k='mainshaft_'+str(i)
        v=X*cos(.28+tau*i/5)+Y*sin(.28+tau*i/5)
        C=-A.cross(v)
        def pt(r,q=0,z=0):return O+r*v+q*C+z*A
        joint(k,pt(.342),v,rad(14),'collective','wing','mainshaft')
        rod('Link',pt(.087),pt(.272),.049,'graphite','wing','mainshaft')
        rod('Hinge',pt(.222,0,-.046),pt(.222,0,.051),.029,'steel','wing','mainshaft',21)
        rod('Pitch bearing',pt(.234),pt(.396),.047,'sole','wing','mainshaft',21)
        rod('Pitch link',pt(.116,.083,-.117),pt(.309,.097,-.02),.01,'steel','wing','mainshaft')
        rod('Bellcrank',pt(.306,.037),pt(.309,.097,-.02),.019,'silvergrey','wing','mainshaft')
        rod('Grip root',pt(.351),pt(.543),.036,'steel','wing',k)
        rod('Damper',pt(.163,-.046),pt(.287,-.072,.006),.019,'silvergrey','wing','mainshaft')
        for j in (-1,1):
            rod('Clevis',pt(.384,0,j*.022),pt(.56,0,j*.016),.016,'graphite','wing',k)
        rod('Sleeve',pt(.421),pt(.454),.046,('blue','ruby','green','saffron','enamel')[i],'wing',k)
        rod('Lock pin',pt(.54,0,-.042),pt(.54,0,.042),.013,'silver','wing',k)
        R=h.R
        def section(r):
            twist=Matrix.Rotation(rad(8.1*(1-r/R)),3,v)
            chord=.18*facing(.31,1,.493,.659,r)
            return [pt(r)+twist@((x-.278)*C+A*math.copysign(d.naca(x,.123),sin(t)))*chord
                    for t in span(0,tau,26)[:-1] for x in [.5-.5*cos(t)]]
        for lo,hi,n,col in [(.491,.658,4,'silvergrey'),(.658,R-.264,22,'graphite'),
                            (R-.264,R-.138,2,'enamel'),(R-.138,R-.003,2,'saffron' if h.hot else 'ruby')]:
            strip('Main blade',[section(r) for r in span(lo,hi,n)],col,'wing',k,True,True)
    return O

def fit(h,a):
    d.M['graphite']=c.material('graphite',(.041,.052,.064),.217)
    a['engine']=engine(h)
    a['vstab'],a['hstab']=empennage(h)
    a['wing']=head(h)
