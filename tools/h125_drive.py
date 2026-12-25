"""Open two-bladed tail, Starflex-style head and the single turboshaft bay.
Dimensions refer to the rotor envelopes; installation details illustrative.
"""
from h125_frame import *

BOOM=[(4.968,.349,1.234,.357),(5.372,.337,1.262,.326),(6.211,.295,1.311,.276),
      (8.112,.219,1.437,.194),(9.29,.163,1.517,.132),(9.885,.132,1.573,.109),
      (10.49,.098,1.605,.078),(10.735,.055,1.641,.055)]
TC=P(M+D-R-.93,-.397,1.682)
MC=P(M,0,2.93)

def boom():
    def skin(s,q,h=0):
        b,z,r=c.profile(BOOM,s)
        return P(s,(b+h)*cos(q),z+(r+h)*sin(q))
    ss=span(4.968,10.735,72)
    strip('Tip shell',[[skin(s,q) for q in span(0,tau,44)[:-1]] for s in ss],'flame','fuselage',closed=True,caps=True)
    for s in (5.368,5.487,6.265,7.52,9.12,9.66):
        strip('Boom rivet band',[[skin(s+t,q,e) for q in span(0,tau,44)[:-1]] for t,e in ((-.011,.001),(0,.004),(.011,.001))],'merlot','fuselage',closed=True)
    def cover(s,t,d=0):
        w=facing(.137,.061,5.11,9.93,s)
        return P(s,w*cos(t),1.596+.013*(s-5)+w*(sin(t)+d))
    strip('Tail drive tunnel',[[cover(s,q) for q in span(0,pi,18)] for s in span(4.93,10,33)],'merlot','engine')
    for i in range(5):
        s=5.38+i*1.01
        strip('Drive cover strap',[[cover(s+t,q,d) for q in span(0,pi,18)] for t,d in ((-.014,0),(0,.055),(.014,0))],'steel','engine')
    for j,tag in SIDES:
        def side(s,t,d=0):return skin(s,t if j>0 else pi-t,d)
        for q,col in ((-.296,'sea'),(-.114,'whiteblue')):
            strip('Boom flash',[[side(s,q+h+.031*(s-5),.004) for h in span(0,.158 if col=='sea' else .065,4)] for s in span(5.103,9.61,30)],col,'fuselage')
        boom_text('H125',lambda u,v:side(5.934+.896*(u if j>0 else 1-u),.145+.663*v,.007),'white')
        foil('Fixed horizontal '+tag,[(P(s,j*y,z),b) for s,y,z,b in
                [(8.179,.012,1.464,.412),(8.182,1.188,1.459,.403),(8.184,1.258,1.459,.386),
                 (8.185,1.265,1.459,.324)]],-F,U,'flame','hstab',tc=.143)
        oval('Navigation lens',P(8.163,1.249*j,1.459),(.044,.015,.017),'red' if j>0 else 'green','hstab')
    for name,rows in [('Dorsal',[(1.561,9.498,10.36),(1.893,9.693,10.47),(2.629,10.241,10.773),(2.944,10.491,10.93)]),
                      ('Ventral',[(.754,10.096,10.386),(.819,10.044,10.412),(1.526,9.502,10.357),(1.598,9.491,10.346)])]:
        foil(name,[(P(a+.25*(b-a),0,z),b-a) for z,a,b in rows],-F,Y,'flame','vstab',tc=.132)
    rail('Tail guard',[P(10.218,0,.796),P(10.571,0,.611),P(10.687,0,.603),P(10.801,0,.649)],.014,'steel','vstab')
    rod('Beacon socket',P(10.714,0,2.925),P(10.714,0,2.992),.046,'silvergrey','vstab')
    oval('Upper beacon',P(10.714,0,2.987),(.036,.037,.033),'red','vstab')
    oval('Tail gearbox',P(10,-.106,1.683),(.174,.198,.129),'silvergrey','vstab')
    rod('Output shaft',P(10,-.091,1.682),TC+Y*.03,.048,'steel','vstab')
    for z in (1.615,1.762):
        rail('Tail bearing stay',[P(9.76,-.063,z),P(10,-.219,1.69)],.019,'steel','vstab')

def blade(key,part,centre,v,chordaxis,n,radius,chord,tail):
    # Twist about the quarter chord and round the composite nose. The thin
    # leading edge strip stays on the blade during pitch and parent rotation.
    def xyz(f,q,offset=0):
        twist=rad((5.9 if tail else 10.6)*(1-f)+.78)
        u=.5-.5*cos(q)
        h=math.copysign(d.naca(u,.136 if tail else .118),sin(q))
        scale=facing(.58,1,.154,.282,f)*facing(1,.82,.992,1,f)
        width=chord*scale
        sec=(chordaxis*(u-.25)+n*(h+offset))*width
        p=centre+v*(radius*f)+n*(0 if tail else .063*f**2)
        return p+(Matrix.Rotation(twist,3,v)@sec)
    first=.195 if tail else .128
    for a,b,col in ((first,.234,'silvergrey'),(.234,.859,'flame' if tail else 'fabric'),(.859,.899,'whiteblue'),
                (.899,.954,'flame' if tail else 'fabric'),(.954,1,'whiteblue' if tail else 'stripe')):
        rows=[[xyz(f,t) for t in span(0,tau,32)[:-1]] for f in span(a,b,max(4,int((b-a)*36)))]
        strip('Airfoil '+key,rows,col,part,key,True,True)
    strip('Erosion shield',[[xyz(f,t,.004 if t>0 else -.004) for t in span(-.574,.574,14)] for f in span(.268,.851,27)],'steel',part,key)

def rotors(tail,main=MC):
    key,part,ctr,axis,r,n,rpm=('tailshaft','vstab',TC,Y,.93,2,164) if tail else ('mainshaft','wing',main,U,R,3,-39)
    spin(key,ctr,axis,rpm,part)
    def disk(label,z,h,r,col):
        rod(label,ctr+axis*z,ctr+axis*(z+h),r,col,part,key,32)
    if tail:
        disk('Tail spindle',-.072,.117,.044,'steel')
        disk('Pitch spider',-.046,.021,.078,'silver')
        disk('Retainer',-.084,.016,.021,'silvergrey')
    else:
        disk('Rotating mast',-.27,.304,.069,'steel')
        disk('Hub pillow',-.064,.126,.155,'silvergrey')
        disk('Top plate',.06,.043,.161,'silver')
        disk('Swashplate',-.221,.026,.181,'steel')
        disk('Mast nut',.083,.055,.061,'silvergrey')
        oval('Fairing cap',ctr+U*.142,(.229,.229,.068),'flame',part,key)
        for t in span(0,tau,10)[:-1]:
            off=.124*(F*cos(t)+Y*sin(t))
            rod('Head bolt',ctr+off+.081*U,ctr+off+.115*U,.012,'steel',part,key)
    for i in range(n):
        a=(1.232 if tail else 0)+tau*i/n
        b=F*cos(a)+(U if tail else Y)*sin(a)
        chord=axis.cross(b)*(-1 if tail else 1)
        k=key+'_'+str(i)
        p=ctr+b*(.18 if tail else .674)
        joint(k,p,b,rad(12 if tail else -11),'yaw' if tail else 'collective',part,key)
        if tail:
            rod('Pitch fork',ctr+.021*b,p,.021,'silvergrey',part,key)
            rod('Tail pitch link',ctr-b*.016-.061*axis,p-.033*chord,.007,'steel',part,key)
            rod('Tail root',p-.027*b,p+.046*b,.027,'steel',part,k)
        else:
            # Three separate flex arms, bearings, scissors and pitch links.
            rows=[]
            for x,w,h in [(.106,.172,.045),(.204,.116,.039),(.307,.094,.024),(.422,.075,.019),(.55,.068,.031)]:
                rows.append([ctr+b*x+w*chord*cos(t)+h*U*sin(t) for t in span(0,tau,26)[:-1]])
            strip('Flex arm',rows,'silvergrey',part,key,True,True)
            rod('Pitch bearing',p-b*.165,p-b*.06,.072,'steel',part,key,28)
            rod('Grip root',p-b*.07,p+b*.119,.047,'silver',part,k)
            for m in (-1,1):
                rod('Clevis',p-.061*b+m*.045*U,p+.129*b+m*.024*U,.022,'silvergrey',part,k)
            for r0 in (.017,.11):
                rod('Grip bolt',p+b*r0-.062*U,p+b*r0+.062*U,.017,'steel',part,k,18)
            rod('Pitch horn',p-.096*b,p-.093*b+chord*.13,.017,'silver',part,key)
            rod('Swash link',ctr+b*.157-U*.206,p-.093*b+chord*.13,.011,'silvergrey',part,key)
            rod('Marker',p+.146*b,p+.169*b,.051,('red','blue','stripe')[i],part,k,20)
        blade(k,part,ctr,b,chord,axis,r,.137 if tail else .351,tail)

def powerhouse(P=P,coat='flame',ridge='merlot',sill_rise=0):
    # Enclose the fixed transmission ahead of a separately opened aft bay.
    stations=[(2.469,.11,2.118,.041),(2.661,.252,2.236,.165),(2.766,.335,2.239,.207),
              (3.335,.403,2.195,.248),(3.652,.435,2.152,.287)]
    def pod(s,t):
        w,z,h=c.profile(stations,s)
        def p(x):return math.copysign(abs(x)**.631,x)
        return P(s,w*p(cos(t)),z+h*p(sin(t)))
    strip('Transmission fairing',[[pod(s,q) for q in span(0,tau,48)[:-1]] for s in span(2.469,3.652,31)],coat,'engine',closed=True,caps=True)
    # Air inlet screen, combing and the transmission mast.
    face=P(2.608,0,2.273)
    tilt=Matrix.Rotation(rad(-34),3,Y)
    pad('Air scoop',face,tilt@F,Y,tilt@U,.04,.184,.092,ridge,'engine')
    pad('Air inlet',face+.021*(tilt@F),tilt@F,Y,tilt@U,.032,.164,.079,'sole','engine')
    for y in span(-.144,.144,15):
        p=face+Y*y+.052*(tilt@F)
        rod('Intake screen',p-.059*(tilt@U),p+.059*(tilt@U),.003,'steel','engine')
    for z,h,r in ((2.379,.065,.224),(2.42,.152,.181),(2.569,.064,.141),(2.597,.028,.154),(2.62,.059,.11)):
        rod('Gearbox',P(M,0,z),P(M,0,z+h),r,'silvergrey' if r==.181 else 'steel','engine',None,32)
    for a in span(.6,tau+.6,3)[:-1]:
        b=cos(a)*F+sin(a)*Y
        rod('Servo',P(M,0,2.355)+b*.239,P(M,0,2.631)+b*.144,.022,'silver','engine')
        rod('Servo shaft',P(M,0,2.625)+b*.144,P(M,0,2.714)+b*.145,.011,'silvergrey','engine')
    pad('Fireproof deck',P(4.08,0,1.884),F,Y,U,.4945,.269,.0215,'steel','engine')
    # Suggest the Arriel modules without claiming maintenance geometry.
    for s,e,b,col in ((3.607,3.831,.157,'steel'),(3.837,4.122,.186,'silvergrey'),(4.117,4.344,.169,'steel'),(4.34,4.653,.127,'silvergrey')):
        rod('Gas generator',P(s,0,2.143),P(e,0,2.143),b,col,'engine',None,40)
        for t in (s,s+.034,e-.027):
            rod('Clamp',P(t,0,2.143),P(t+.014,0,2.143),b+.014,'silver','engine',None,32)
    # An open exhaust rather than a closed cylinder.
    strip('Exhaust',[[P(s,r*cos(q),2.143+.082*(s-4.474)+r*sin(q)) for q in span(0,tau,48)[:-1]]
        for s,r in ((4.479,.127),(4.677,.128),(5.153,.115),(5.154,.109),(4.602,.114))],'steel','engine',closed=True)
    rod('Exhaust core',P(4.66,0,2.161),P(4.715,0,2.161),.113,'sole','engine',None,38)
    for j,tag in SIDES:
        for i in range(4):
            s=3.739+i*.094
            rail('Arriel piping',[P(s,j*.102,2.21),P(s+.073,j*.216,2.211),P(s+.123,j*.224,2.159),
                    P(s+.194,j*.219,2.061),P(s+.258,j*.151,2.011)],.012,'steel' if i%2 else 'ink','engine')
        rod('Accessory',P(3.775,j*.211,2.042),P(4.049,j*.212,2.042),.061,ridge,'engine',None,27)
        key='inspection_'+tag
        # Split the hatch at the upper spine, clear of the raised rotor hub.
        joint(key,P(4.074,.103*j,2.451),F,rad(j*72),'engine_access','engine')
        def cover(u,v,o=0):
            s=3.668+.992*u
            y,z=c.profile([(0,.329,1.965),(.14,.397,2.012),(.439,.419,2.211),
                    (.671,.369,2.368),(.83,.262,2.421),(1,.103,2.427)],v)
            return P(s,j*(y+o-.061*u**2),z-.041*u+sill_rise*(1-u)**2*max(0,1-v*1.9))
        sheet('Engine cover '+tag,cover,coat,'engine',key,22,28)
        sill(cover,'Hatch seam','engine',key)
        for x in (.214,.792):
            a=cover(x,.099,.002)
            rod('Buckle',a,a+Y*.017*j,.022,'silvergrey','engine',key)
            a=cover(x,.964)+.009*U
            rod('Fastener',a-F*.064,a+F*.064,.011,'silver','engine',key)
        for i in range(6):
            rail('Louvre',edge(cover,.723+i*.038,.29,.756+i*.038,.573,d=.007),.007,ridge,'engine',key)
        sheet('Spine',lambda u,v:P(3.652+1.008*u,j*v*(.101-.062*u*u),2.433-.041*u-.004*v),coat,'engine')
        sheet('Rear deck',lambda u,v:P(3.634+1.039*u,j*v*(.344-.079*u*u),1.966-.046*u-.178*(1-v)+sill_rise*(1-u)**2),coat,'engine')
        sheet('Rear collar',lambda u,v:P(4.672+.213*u,j*((.267-.08*u)*sin(v*pi)),2.143+(.233-.047*u)*cos(v*pi)),coat,'engine')
    rod('Rear bulkhead',P(4.667,0,2.143),P(4.683,0,2.143),.207,'silvergrey','engine',None,48)
    oval('Rear saddle',P(4.546,0,1.763),(.51,.311,.196),coat,'engine')
def fit(anchors):
    boom()
    rotors(False)
    rotors(True)
    powerhouse()
    anchors.update(wing=MC,engine=P(4.256,.397,2.22),hstab=P(8.23,.838,1.455),vstab=P(10.397,.029,2.43))
