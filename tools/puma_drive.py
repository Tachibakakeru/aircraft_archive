"""H215 / H225: starboard tail rotor, port-only stabilizer, Makila engines.
The rear tricycle seats below the engine deck. The side cowls drop away
to form the service platforms shown in the AS332L1 aircraft definition.
"""
from puma_frame import *

def empennage(h):
    P=h.P
    lp=h.longdeck
    s=h.hub
    z=(4.97 if lp else 4.95)-h.tail
    T=P(s,-.462,z)
    fin=[(P(a+.25*(b-a),0,height),b-a) for height,a,b in [
            (1.679,13.191,14.143),(1.862,13.177,14.293),(2.233,13.139,14.543),
            (2.381,13.361,14.667),(2.551,13.734,14.783),
            (z-.198,s-.436,s+.478),(z+.019,s-.307,s+.431),
            (z+.156,s-.181,s+.277)]]
    foil('Gearbox pylon',fin,-F,Y,'trim','vstab',tc=.238)
    # Asymmetric tailplane on the side opposite the tail rotor.
    foil('Port stabilizer',[(P(s+a,y,z-.208+.042*y),ch) for y,a,ch in
          [(0,-.229,1.031),(.246,-.217,.996),(1.694,-.147,.884),
           (1.972,-.128,.819),(2.084,-.118,.773),(2.123,-.102,.651)]],-F,U,'trim','hstab',tc=.144)
    for y in [.594,1.129,1.655]:
        rod('Stabilizer strip',P(s-.425,y,z-.187+.04*y),P(s-.417,y+.182,z-.187+.04*y),.018,'linen','hstab')
    oval('Nav light',P(s-.221,2.111,z-.128),(.071,.026,.034),'red','hstab')
    foil('Ventral fin',[(P(a+(b-a)/4,0,w),b-a) for w,a,b in [
           (1.101,13.363,13.531),(1.121,13.234,13.721),(1.179,13.088,14.013),
           (1.343,12.923,14.49),(1.568,12.721,14.316),(1.841,12.49,14.201)]],
           -F,Y,'trim' if lp else 'orange','vstab',tc=.092)
    rail('Tail guard',[P(a,0,w) for a,w in [(14.137,1.722),(14.659,1.031),(14.736,.995),(14.832,1)]],
         .029,'trim','vstab')
    rail('Torque tube',[h.skin(1,a,pi/2,-.062) for a in span(8.313,13.721,31)]+[P(s-.197,0,z+.051)],
         .092,'kevlar' if lp else 'trim','vstab')
    oval('Tail gearbox',P(s,.044,z),(.342,.271,.187),'kevlar' if lp else 'trim','vstab')
    rod('Beacon post',P(s+.061,0,z+.152),P(s+.061,0,z+.25),.038,'silver','vstab')
    oval('Anti-collision',P(s+.061,0,z+.251),(.046,.046,.058),'ruby','vstab')
    rod('Output shaft',P(s,-.084,z),T+Y*.068,.066,'steel','vstab',None,21)
    spin('tailshaft',T,-Y,166,'vstab')
    rod('Tail spindle',T+Y*.096,T-Y*.064,.121,'graphite','vstab','tailshaft',23)
    rod('Spider',T-Y*.059,T-Y*.123,.071,'silver','vstab','tailshaft',17)
    n=4 if lp else 5
    for i in range(n):
        t=.479+tau*i/n
        v=F*cos(t)+U*sin(t)
        chord=Y.cross(v)
        k='tailshaft_'+str(i)
        def pt(r,b=0,y=0):return T+r*v+b*chord-y*Y
        joint(k,pt(.228),v,rad(-15),'yaw','vstab','tailshaft')
        rod('Pitch fork',pt(.046),pt(.24),.039,'graphite','vstab','tailshaft',13)
        rod('Tail pitch link',pt(.043,.021,.104),pt(.242,.026,.021),.016,'silver','vstab','tailshaft',11)
        rod('Tail root',pt(.194),pt(.359),.036,'steel','vstab',k,14)
        def section(r):
            ch=(.221 if lp else .186)*facing(.47,1,.267,.424,r)
            bend=Matrix.Rotation(rad(-6+3.336*r),3,v)
            return [pt(r)+bend@((x-.261)*chord-Y*math.copysign(d.naca(x,.119),sin(a)))*ch
               for a in span(0,tau,18)[:-1] for x in [.5-.5*cos(a)]]
        R=h.tail
        for a,b,nr,col in [(.311,.432,4,'steel'),(.432,R-.261,13,'graphite'),(R-.261,R-.165,2,'white'),
                     (R-.165,R-.056,2,'ruby'),(R-.056,R-.007,2,'white')]:
            strip('Anti-torque blade',[section(u) for u in span(a,b,nr)],col,'vstab',k,True,True)
    return T,P(s-.12,1.251,z-.151)

def main(h):
    P=h.P
    lp=h.longdeck
    n=5 if lp else 4
    O=P(h.M,0,4.238)
    A=Matrix.Rotation(rad(4),3,Y)@U
    X=Y.cross(A)
    spin('mainshaft',O,A,-44,'wing')
    def disc(name,rings,mat,k='mainshaft'):
        strip(name,[[O+z*A+r*(X*cos(t)+Y*sin(t)) for t in span(0,tau,32)[:-1]]
              for z,r in rings],mat,'wing' if k else 'engine',k,True,True)
    disc('Gearbox',[(-.666,.343),(-.461,.32),(-.421,.145),(-.383,.128)],'steel',None)
    disc('Rotating mast',[(-.437,.084),(-.312,.113),(-.108,.119),(0,.196)],'graphite')
    disc('Swashplate',[(-.314,.13),(-.289,.264),(-.251,.253),(-.231,.148)],'steel')
    disc('Hub plate',[(-.06,.249),(-.044,.326),(.037,.328),(.061,.246)],'graphite')
    disc('Cap bolt',[(.051,.131),(.186,.133)],'silvergrey')
    disc('Mast cap',[(.152,.157),(.172,.473),(.192,.548),(.221,.538),(.277,.424),(.336,.241),(.35,.043)],
          'trim' if lp else 'enamel')
    for i in range(3):
        v=X*cos(tau*i/3)+Y*sin(tau*i/3)
        rod('Servo',O-.564*A+v*.32,O-.395*A+v*.272,.037,'seal','engine')
        rod('Servo shaft',O-.419*A+v*.285,O-.298*A+v*.177,.016,'silver','engine')
    for i in range(n):
        theta=tau*i/n+.394
        v=X*cos(theta)+Y*sin(theta)
        C=A.cross(v)
        def pt(r,u=0,z=0):return O+r*v+u*C+z*A
        k='mainshaft_'+str(i)
        joint(k,pt(.586),v,rad(-13),'collective','wing','mainshaft')
        for sign in [-1,1]:
            rod('Star arm',pt(.256,sign*.131),pt(.535,sign*.062),.046,'steel','wing','mainshaft')
            rod('Clevis',pt(.635,sign*.06),pt(.93,sign*.079),.037,'steel','wing',k)
        rod('Pitch bearing',pt(.456),pt(.669),.119,'kevlar','wing','mainshaft',22)
        rod('Grip root',pt(.646),pt(.994),.073,'silvergrey','wing',k,17)
        rod('Pitch link',pt(.183,.118,-.252),pt(.563,.181,-.047),.019,'silver','wing','mainshaft')
        rod('Horn',pt(.509,.064),pt(.563,.181,-.047),.023,'graphite','wing','mainshaft')
        rod('Cuff',pt(.782),pt(.846),.099,('blue','flame','gold','green','enamel')[i],'wing',k,18)
        for u in [-.083,.083]:
            rod('Grip bolt',pt(.919,u,-.048),pt(.919,u,.051),.019,'steel','wing',k,11)
        R=h.R
        def blade(r):
            # EC225 LP uses swept tips; earlier four-blade installation
            # retains the wider rectangular outer section.
            turn=Matrix.Rotation(rad(-10.71+10.26*r/R),3,v)
            outer=facing(0,1,R-.45,R,r)
            sweep=.132*outer**1.68 if lp else .016*outer
            w=(.511 if lp else .587)*facing(.38,1,.902,1.652,r)*(1-(.398 if lp else .076)*outer**2)
            return [pt(r,sweep,-.128*(r/R)**2)+turn@((x-.259)*C+math.copysign(d.naca(x,.119),sin(a))*A)*w
               for a in span(0,tau,22)[:-1] for x in [.5-.5*cos(a)]]
        for a,b,m,col in [(.881,1.699,7,'seal'),(1.699,R-.589,18,'fabric'),(R-.589,R-.395,3,'whiteblue'),
                            (R-.395,R-.015,7,'stripe')]:
            strip('Main blade',[blade(r) for r in span(a,b,m)],col,'wing',k,True,True)
        rail('Erosion strip',[blade(r)[0] for r in span(1.635,R-.444,16)],.006,'silvergrey','wing',k)
    return O

def fit(h,hooks):
    hooks['vstab'],hooks['hstab']=empennage(h)
    hooks['wing']=main(h)
    hooks['engine']=h.P(4.073,.856,3.239)
    power(h)

def power(h):
    P=h.P
    lp=h.longdeck
    # Side access platforms fold DOWN from the transmission deck.
    shape=[(1.937,.416,2.285,2.714),(2.478,.702,2.35,2.964),
           (2.71,.814,2.464,3.073),(3.01,.911,2.48,3.607),
           (3.27,.954,2.481,3.654),(4.74,.955,2.464,3.668),
           (5.82,.936,2.58,3.629),(6.796,.799,2.548,3.433),
           (7.55,.666,2.526,3.16),(8.152,.627,2.597,2.86),
           (8.88,.491,2.627,2.772)]
    for j,tag in SIDES:
        def surface(s,t,d=0):
            w,b,a=c.profile(shape,s)
            return P(s,j*(w+d)*abs(cos(t))**.609,(a+b)/2+((a-b)/2+d)*math.copysign(abs(sin(t))**.704,t))
        for s,t,b,a,m in [(1.937,3.202,-pi/2,pi/2,'paint'),(3.202,4.83,-pi/2,-.499,'paint'),
                       (3.202,4.83,1.021,pi/2,'paint'),(4.83,7.484,-pi/2,pi/2,'kevlar'),
                       (7.484,8.88,-pi/2,pi/2,'paint')]:
            strip('Doghouse',[[surface(x,y) for y in span(b,a,20 if a-b>2 else 8)] for x in span(s,t,15)],m,'engine')
        k='inspection_'+tag
        def hatch(u,v,d=0):return surface(3.22+1.592*u,-.479+1.482*v,d)
        joint(k,P(3.223,j*.923,2.756),F,rad(-j*98),'engine_access','engine')
        sheet('Engine cover',hatch,'paint','engine',k,17,16)
        sill(hatch,'Gasket','engine',k)
        sheet('Footplate',lambda u,v:hatch(.043+.914*u,.061+.731*v,-.027),'seal','engine',k,12,9)
        for pos in (.084,.382,.703,.912):
            rail('Tread',edge(hatch,pos,.103,pos,.757,8,-.036),.008,'steel','engine',k)
        for u in (.12,.86):
            rail('Lock',edge(hatch,u-.029,.717,u+.059,.717,7,.005),.017,'silvergrey','engine',k)
            rod('Catch',hatch(u,.816),hatch(u,.816,.031),.023,'steel','engine',k)
        for u in span(.577,.788,5):
            rail('Louvre',edge(hatch,u,.165,u-.035,.451,6,.008),.012,'seal','engine',k)
        # Twin circular front inlets and a central particle separator.
        s0=2.571 if lp else 2.647
        center=P(s0,.412*j,3.291)
        for rings,col in [([(-.481,.362),(-.398,.361),(-.171,.319),(-.096,.303)],'paint'),
                          ([(-.11,.309),(-.049,.313),(-.017,.3),(0,.281),(-.023,.262),(-.294,.246)],'silvergrey')]:
            strip('Makila inlet',[[center+F*x+(U*cos(t)+Y*sin(t))*r for t in span(0,tau,31)[:-1]] for x,r in rings],
                 col,'engine',closed=True)
        rod('Inlet throat',center-.277*F,center-.242*F,.274,'sole','engine',None,26)
        rod('Separator',center-.232*F,center+F*.176,.156,'steel','engine',None,24)
        rod('Filter screen',center+F*.174,center+F*.193,.143,'seal','engine',None,22)
        for x in span(0,tau,6)[:-1]:
            s=U*cos(x)+Y*sin(x)
            rod('Grid',center-F*.035+s*.131,center-F*.035+s*.261,.009,'silver','engine',None,7)
        for x in [-.091,0,.091]:
            rod('Strainer',center+F*.194+Y*x-U*.109,center+F*.194+Y*x+U*.109,.009,'steel','engine',None,7)
        def shaft(s,r=0,t=0):return P(s,j*(.537+r*sin(t)),3.16+.029*(s-3)+r*cos(t))
        pad('Firewall',P(4.052,.219*j,3.143),F,Y,U,.902,.018,.347,'silvergrey','engine')
        pad('Deck',P(4.044,.531*j,2.817),F,Y,U,.831,.317,.027,'graphite','engine')
        for x,y,r,mat in [(3.081,3.424,.248,'silvergrey'),(3.395,3.798,.188,'seal'),(3.781,4.324,.268,'steel'),
                  (4.286,4.654,.224,'silvergrey'),(4.629,5.156,.256,'seal')]:
            rod('Makila 2A1' if lp else 'Makila 1A1',shaft(x),shaft(y),r,mat,'engine',None,22)
        for s,r in [(3.29,.259),(3.727,.204),(3.786,.279),(4.321,.281),(4.647,.272)]:
            rod('Mount ring',shaft(s),shaft(s+.027),r,'silver','engine',None,23)
        for s in [3.65,3.886,4.038]:
            rail('Line',[shaft(s+.067*t,.301,t) for t in span(.176,2.639,13)],.013,'gold' if s==3.65 else 'silver','engine')
        rod('Filter',shaft(3.432,.245,1.736),shaft(3.731,.245,1.736),.061,'ruby','engine',None,16)
        axis=(j*Y-.548*F+.085*U).normalized()
        across=axis.cross(U).normalized()
        up=across.cross(axis)
        mouth=P(5.35,j*1.123,3.193)
        strip('Exhaust',[[mouth+axis*a+(across*cos(t)+up*sin(t))*r for t in span(0,tau,32)[:-1]] for a,r in [
             (-.664,.316),(-.261,.327),(-.094,.316),(0,.338),(.015,.327),(.009,.303),(-.312,.267)]],
             'steel','engine',closed=True)
        rod('Pipe',mouth-axis*.284,mouth-axis*.191,.283,'sole','engine',None,26)
        for n in range(4):
            rail('Rear vent',[surface(6.03+n*.114-.076*t,.049+.584*t,.009) for t in span(0,1,7)],.013,'steel','engine')
    # SAR hoist over the right door. Backpack and drum sit outside the
    # door rail. The hook remains latched to its bumper.
    if lp:
        for s in (5.041,5.481):
            rod('Boom',P(s,-.684,2.929),P(s,-1.319,2.859),.058,'graphite','fuselage')
        rod('Winch',P(4.941,-1.346,2.854),P(5.61,-1.346,2.854),.171,'kevlar','fuselage',None,23)
        for s in (4.949,5.491):
            rod('Hoist casing',P(s,-1.346,2.854),P(s+.087,-1.346,2.854),.182,'silvergrey','fuselage',None,21)
        rod('Cable',P(5.384,-1.361,2.793),P(5.384,-1.361,2.413),.015,'silver','fuselage')
        rod('Hook stop',P(5.384,-1.361,2.539),P(5.384,-1.361,2.414),.055,'stripe','fuselage')
        rail('Hook',[P(5.384+.069*cos(t),-1.361,2.357+.078*sin(t)) for t in span(-.49,4.632,15)],.013,'steel','fuselage')
