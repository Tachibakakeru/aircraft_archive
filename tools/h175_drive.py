"""H175. Port three-bladed exposed tail drive, high two-point tail bumper
and braced stabilizer. 14.8 m clockwise rotor with straight blades.
"""
from h175_frame import *
from h160_drive import hub
AX=Matrix.Rotation(rad(4),3,Y)@U
TOP=P(M,0,4.558)
TAIL=P(14.08,.523,3.74)

def rotor():
    spin('tailshaft',TAIL,Y,158,'vstab')
    rod('Output shaft',TAIL-Y*.507,TAIL-Y*.032,.069,'steel','vstab',None,24)
    rod('Tail spindle',TAIL-Y*.093,TAIL+Y*.106,.111,'seal','vstab','tailshaft',26)
    rod('Pitch spider',TAIL+Y*.074,TAIL+Y*.101,.124,'steel','vstab','tailshaft',20)
    for i in range(3):
        v=F*cos(t:=tau*i/3+.246)+U*sin(t)
        aft=-Y.cross(v)
        key='tailshaft_'+str(i)
        def local(r,u=0,h=0):return TAIL+v*r+aft*u+Y*h
        joint(key,local(.253),v,rad(15),'yaw','vstab','tailshaft')
        rod('Pitch fork',local(.093),local(.251),.042,'graphite','vstab','tailshaft',19)
        rod('Tail pitch link',local(.089,0,.083),local(.244,.046,.009),.012,'silver','vstab','tailshaft')
        rod('Tail root',local(.217),local(.386),.034,'steel','vstab',key)
        def section(r):
            ch=facing(.103,.217,.346,.511,r)*facing(1,.81,1.548,1.595,r)
            mat=Matrix.Rotation(rad(7.4-4.31*r),3,v)
            return [local(r,.013*(r/1.6)**3)+mat@((x-.25)*aft+Y*math.copysign(d.naca(x,.133),sin(t)))*ch
                    for t in span(0,tau,24)[:-1] for x in [.5-.5*cos(t)]]
        for a,b,n,k in [(.343,.469,5,'silvergrey'),(.469,1.419,17,'graphite'),(1.419,1.56,3,'saffron'),(1.56,1.594,3,'sole')]:
            strip('Tail blade',[section(r) for r in span(a,b,n)],k,'vstab',key,True,True)

def tail():
    foil('Swept fin',[(P(s+.25*(b-s),0,z),b-s) for z,s,b in
        [(1.719,12.389,13.904),(1.955,12.219,14.085),(2.184,12.438,14.102),
         (2.366,12.919,14.078),(2.635,13.194,14.117),(3.289,13.74,14.258),
         (3.776,13.962,14.398),(3.919,14.011,14.435),(3.984,14.082,14.435)]],-F,Y,'marine','vstab',tc=.212)
    oval('Angle drive',P(14.046,0,3.746),(.279,.241,.246),'marine','vstab')
    oval('Anti-collision',P(14.228,0,4.027),(.071,.061,.071),'ruby','vstab')
    # Tube guard under the tail gearbox protects the lower tip path.
    for z,s in ((2.041,14.016),(2.542,14.021),(3.184,14.102)):
        rod('Tail guard',P(s,0,z),P(14.384,0,z),.014,'silvergrey','vstab')
    rail('Guard bow',[P(s,0,z) for s,z in [(13.461,1.724),(14.229,1.579),(14.373,1.64),
                                           (14.384,3.19),(14.219,3.636)]],.018,'steel','vstab')
    for j,tag in SIDES:
        foil('Braced stabilizer',[(P(s,j*y,z-.274),w) for s,y,z,w in [
            (13.471,0,2.276,.799),(13.541,.228,2.283,.738),(13.668,1.418,2.296,.569),
            (13.702,1.632,2.296,.521),(13.718,1.661,2.29,.486)]],-F,U,'marine','hstab',tc=.142)
        foil('End rib',[(P(s,j*1.651,z-.274),w) for z,s,w in [
             (1.979,13.949,.096),(2.031,13.861,.255),(2.165,13.739,.441),(2.302,13.671,.572),
             (2.497,13.629,.503),(2.556,13.601,.348)]],-F,Y,'marine','hstab',tc=.088)
        oval('Tip lamp',P(13.734,j*1.647,2.024),(.078,.028,.037),'red' if j>0 else 'green','hstab')
        rod('Tie rod',P(13.621,.088*j,1.604),P(13.781,1.313*j,1.994),.016,'silver','hstab')
    rail('Drive tunnel',[skin(1,s,pi/2,-.046) for s in span(9.268,13.301,35)],.081,'marine','vstab')
    rotor()

def fit(anchors):
    hub(TOP,AX,straight=True)
    tail()
    power()
    anchors.update(wing=TOP,vstab=TAIL,hstab=P(13.806,1.404,2.037),engine=P(5.969,.954,3.51))

def power():
    # PT6C-67E intakes high on the doghouse, exhausts immediately above
    # the aft side window. The moving access ports leave an open rim.
    shape=[(2.103,.176,2.186,2.386),(2.632,.554,2.279,2.749),
           (3.224,.806,2.494,3.003),(4.066,.953,2.461,3.493),
           (4.701,1.013,2.374,3.774),(5.429,1.065,2.39,3.819),
           (5.958,1.064,2.32,3.73),(6.699,1.036,2.216,3.579),
           (7.749,.947,2.236,3.301),(8.881,.772,2.137,2.811),
           (9.392,.694,1.982,2.591),(9.913,.553,1.918,2.229)]
    for j,tag in SIDES:
        def side(s,t,d=0):
            w,b,h=c.profile(shape,s)
            a=sin(t)
            return P(s,j*(w+d)*abs(cos(t))**.827,(b+h)*.5+((h-b)*.5+d)*math.copysign(abs(a)**.875,a))
        for a,b,l,h,mat in [(2.103,4.832,-pi/2,pi/2,'saffron'),(4.832,5.981,-pi/2,-.256,'saffron'),
                            (4.832,5.981,1.022,pi/2,'saffron'),(5.981,8.538,-pi/2,pi/2,'saffron'),
                            (8.538,9.913,-pi/2,pi/2,'marine')]:
            strip('Turtle deck',[[side(s,t) for t in span(l,h,28 if h-l>2 else 9)] for s in span(a,b,23)],
                  mat,'engine')
        k='inspection_'+tag
        hinge=side(4.842,1.038,.036)
        joint(k,hinge,hinge-side(5.963,1.038,.036),rad(67*j),'engine_access','engine')
        def hatch(u,v,e=0):return side(4.846+1.119*u,-.224+1.214*v,e)
        sheet('Engine cover',hatch,'saffron','engine',k,19,21)
        sill(hatch,'Hatch frame','engine',k)
        for u in (.144,.828):
            rail('Catch',edge(hatch,u-.044,.233,u+.054,.233,9,.01),.014,'seal','engine',k)
            rod('Latch',hatch(u,.876,.006),hatch(u,.876,.022),.017,'steel','engine',k)
        for u in span(.667,.936,5):
            rail('Vent',edge(hatch,u,.454,u-.049,.784,7,.006),.011,'graphite','engine',k)
        def point(a,y,z):return P(4.866+a,j*y,3.173+z-.061*a)
        pad('Firewall',point(.597,.259,0),F,Y,U,.648,.018,.369,'silvergrey','engine')
        pad('Bay floor',point(.576,.61,-.263),F,Y,U,.596,.303,.019,'graphite','engine')
        for a,b,rr,col in [(-.114,.116,.196,'seal'),(.108,.323,.173,'graphite'),(.279,.636,.214,'steel'),
                 (.617,.822,.179,'silvergrey'),(.811,1.26,.243,'silvergrey'),(1.226,1.669,.174,'seal')]:
            rod('PT6C-67E',point(a,.643,0),point(b,.643,0),rr,col,'engine',None,26)
        for a,r in [(.063,.206),(.305,.226),(.599,.229),(.858,.254),(1.175,.253)]:
            rod('Flange',point(a,.643,0),point(a+.019,.643,0),r,'silver','engine',None,24)
        for a in (.058,.239,.673):
            rail('Line',[point(a+t*.083,.636+.241*sin(t),.246*cos(t))
                               for t in span(.04,2.411,14)],.011,'gold' if a==.239 else 'steel','engine')
        rod('Filter',point(.357,.82,-.098),point(.56,.82,-.098),.057,'ruby','engine',None,18)
        axis=(-F+j*Y*.57+U*.109).normalized()
        across=axis.cross(U).normalized()
        up=across.cross(axis)
        mouth=P(6.717,j*1.213,3.186)
        for rows,col in [([(-.697,.211),(-.539,.287),(-.262,.289),(-.124,.249)],'saffron'),
                    ([(-.184,.233),(-.033,.223),(0,.216),(-.003,.202),(-.347,.192)],'steel')]:
            strip('Exit',[[mouth+z*axis+r*(cos(t)*across+sin(t)*up) for t in span(0,tau,34)[:-1]]
                    for z,r in rows],col,'engine',closed=True)
        rod('Dark core',mouth-.247*axis,mouth-.212*axis,.205,'sole','engine',None,31)
        def grille(u,v,e=0):
            s0=3.646+.584*v**1.67
            return side(s0+(4.786-.114*v*v-s0)*u,.409+.881*v,.034+e+.043*sin(pi*u)*sin(pi*v))
        sheet('Intake screen',grille,'graphite','engine',nu=18,nv=16)
        rail('Inlet lip',loop(grille,.006),.016,'steel','engine')
        for u in span(.047,.961,10):
            rail('Grille',edge(grille,u,.013,u,.979,13,.008),.006,'silvergrey','engine')
        for v in (.116,.361,.621,.869):
            rail('Air guard',edge(grille,.017,v,.982,v,12,.009),.007,'steel','engine')
        for s in (4.136,7.419):
            c1=side(s,.174)
            rod('Intake',c1-Y*j*.026,c1+Y*j*.018,.081,'sole','engine',None,25)
    strip('Mast collar',[[TOP+AX*z+r*(F*cos(t)+Y*sin(t)) for t in span(0,tau,39)[:-1]]
          for z,r in [(-.962,.489),(-.814,.438),(-.676,.396),(-.499,.384),
                      (-.462,.487),(-.437,.485),(-.442,.293)]],'saffron','engine',closed=True)
