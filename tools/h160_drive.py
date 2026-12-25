"""H160-B • Arrano 1A, five Blue Edge blades and a canted Fenestron.
Blade planform and cuff detail follow Airbus photographs. Rigid link
display only. Operational evaluation report p.13 for hub orientation.
"""
from h160_frame import *
from fenestron import fenestron
AX=Matrix.Rotation(rad(4),3,Y)@Matrix.Rotation(rad(2),3,F)@U
CENTRE=P(M,0,4.029)
FAN=P(12.486,0,2.078)

def hub(CENTRE=CENTRE,AX=AX,*,straight=False):
    forward=Y.cross(AX).normalized()
    side=AX.cross(forward)
    key='mainshaft'
    spin(key,CENTRE,AX,-43,'wing')
    def turned(name,rows,mat,move=True):
        strip(name,[[CENTRE+h*AX+r*(forward*cos(t)+side*sin(t)) for t in span(0,tau,38)[:-1]]
              for h,r in rows],mat,'wing' if move else 'engine',key if move else None,True,True)
    turned('Gearbox',[(-.831,.347),(-.56,.279),(-.416,.194),(-.353,.131)],'steel',False)
    strip('Deck collar',[[CENTRE+h*AX+r*(forward*cos(t)+side*sin(t)) for t in span(0,tau,38)[:-1]]
          for h,r in [(-.466,.298),(-.416,.295),(-.385,.257),(-.38,.182),(-.38,.156),(-.466,.156),(-.466,.298)]],
          'graphite','engine',closed=True)
    turned('Rotating mast',[(-.399,.089),(-.289,.089),(-.176,.112),(-.116,.105),(0,.196)],'steel')
    turned('Swashplate',[(-.281,.137),(-.268,.245),(-.236,.249),(-.207,.161)],'silvergrey')
    turned('Star plate',[(-.087,.176),(-.059,.278),(.069,.281),(.09,.176)],'silver')
    turned('Fairing',[(.094,.147),(.113,.411),(.146,.492),(.191,.459),(.237,.346),
                      (.268,.239),(.279,.116),(.281,.019)],'marine')
    for a in span(.209,tau+.209,3)[:-1]:
        v=forward*cos(a)+side*sin(a)
        rod('Servo',CENTRE-.686*AX+.34*v,CENTRE-.379*AX+.268*v,.031,'steel','engine')
        rod('Servo shaft',CENTRE-.417*AX+.268*v,CENTRE-.252*AX+.191*v,.015,'silvergrey','engine')
    for i in range(5):
        q=tau*i/5+.309
        v=forward*cos(q)+side*sin(q)
        aft=AX.cross(v)
        def pt(x,y=0,z=0):return CENTRE+v*x+aft*y+AX*z
        k=key+'_'+str(i)
        joint(k,pt(.526),v,rad(-12),'collective','wing',key)
        for sign in [-1,1]:
            rod('Star arm',pt(.158,sign*.048,0),pt(.444,sign*.065,0),.043,'silvergrey','wing',key)
            rod('Clevis',pt(.556,sign*.044,0),pt(.829,sign*.077,0),.031,'steel','wing',k)
        rod('Pitch bearing',pt(.391),pt(.581),.091,'kevlar','wing',key,24)
        for r in (.459,.512):rod('Collar',pt(r),pt(r+.014),.094,'steel','wing',key,20)
        rod('Grip root',pt(.568),pt(.82),.068,'silver','wing',k,20)
        rod('Pitch link',pt(.167,.133,-.25),pt(.501,.18,-.036),.013,'steel','wing',key)
        rod('Horn',pt(.497,.041,-.009),pt(.501,.18,-.036),.019,'seal','wing',key)
        rod('Pin',pt(.797,-.088,-.051),pt(.797,-.088,.055),.023,'steel','wing',k)
        rod('Colour',pt(.716),pt(.762),.088,('ruby','blue','stripe','green','white')[i],'wing',k)
        if straight:
            # EC175: same head architecture but straight blades, tapered
            # cuffs, slight coning and swept cap in place of Blue Edge.
            def station(r):
                sweep=max(0,r-7.17)**2*2.652
                ch=facing(.195,.432,.8,1.56,r)*facing(1,.66,7.266,7.395,r)
                twist=Matrix.Rotation(rad(-10.74+1.399*r),3,v)
                def p(a):
                    f=.5-.5*cos(a)
                    h=math.copysign(d.naca(f,.124),sin(a))
                    return pt(r,sweep,.091*(r/7.4)**2)+twist@((f-.25)*aft+h*AX)*ch
                return [p(t) for t in span(0,tau,26)[:-1]]
            for a,b,n,mat in ((.764,1.512,8,'silvergrey'),(1.512,6.817,25,'fabric'),(6.817,7.165,4,'whiteblue'),(7.165,7.392,9,'stripe')):
                strip('EC175 blade',[station(r) for r in span(a,b,n)],mat,'wing',k,True,True)
            rail('Erosion strip',[station(r)[0] for r in span(1.39,6.786,25)],.004,'seal','wing',k)
            continue
        # S-shaped leading edge in the rotor plane. The outboard transition
        # is a smooth double sweep, measured along the quarter chord.
        sections=[(.769,.017,.18),(.988,.009,.201),(1.328,0,.31),(1.656,0,.367),
            (3.223,0,.378),(4.571,-.033,.374),(5.415,-.199,.369),
            (5.748,-.254,.364),(5.946,-.249,.352),(6.168,-.167,.336),
            (6.423,-.021,.317),(6.603,.116,.294),(6.689,.181,.226)]
        def row(x):
            dy,ch=c.profile(sections,x)
            twist=Matrix.Rotation(rad(10.514*x/R-10.69),3,v)
            def sample(t):
                f=.5-.5*cos(t)
                zk=math.copysign(d.naca(f,.119),sin(t))
                return pt(x,dy,.087*(x/R)**2)+twist@((f-.26)*aft+zk*AX)*ch
            return [sample(t) for t in span(0,tau,24)[:-1]]
        for a,b,n,clr in ((.769,1.322,6,'silvergrey'),(1.322,4.51,9,'kevlar'),
                    (4.51,6.315,27,'kevlar'),(6.315,6.689,8,'stripe')):
            strip('Blue Edge',[row(t) for t in span(a,b,n)],clr,'wing',k,True,True)
        rail('Erosion shield',[row(t)[0] for t in span(1.335,6.305,27)],.004,'steel','wing',k)

def aft():
    fenestron(FAN,[(0,1.512),(11,1.306),(33,.947),(75,.826),(99,.853),
                   (151,.963),(172,1.153),(185,1.18),(227,.983),(250,1.031),
                   (272,1.099),(303,.906),(324,1.061),(347,1.39),(360,1.512)],
               'marine','enamel',(0,28,65,106,144,180,208,245,286,324),11,1.20,12)
    # Root transition. Vertical fin departs from the axis of the duct.
    stations=[(2.752,11.771,12.975,-.126),(2.855,11.823,13.011,-.132),
              (3.081,11.961,13.067,-.146),(3.37,12.138,13.193,-.167),
              (4.233,12.632,13.579,-.231),(4.619,12.856,13.778,-.27),
              (4.774,12.946,13.935,-.283),(4.803,12.989,13.96,-.286)]
    def point(z,t,j,eps=0):
        start,end,y=c.profile(stations,z)
        return P(start+t*(end-start),y+j*(eps+(end-start)*d.naca(t,.172)),z)
    def profile(z):return [point(z,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,48)[:-1]]
    for lo,hi,k in [(2.752,4.613,'marine'),(4.613,4.803,'enamel')]:
        strip('Swept fin',[profile(z) for z in span(lo,hi,23)],k,'vstab',closed=True,caps=True)
    for j,_ in SIDES:
        sheet('Leading edge',lambda u,v:point(2.783+1.832*v,.168*u,j,.006),'enamel','vstab',nu=8,nv=16)
        sheet('Trailing edge',lambda u,v:point(2.831+1.785*v,.844+.155*u,j,.006),'enamel','vstab',nu=8,nv=15)
        boom_text('H160',lambda u,v:point(3.161+1.274*u,.308+.339*(1-v if j>0 else v),j,.011),'enamel')
    oval('Beacon foot',P(13.357,-.284,4.819),(.174,.071,.041),'graphite','vstab')
    oval('Beacon',P(13.337,-.284,4.868),(.044,.046,.052),'ruby','vstab')
    rod('Tail whip',P(13.513,-.267,4.792),P(13.616,-.27,4.916),.008,'sole','vstab')
    rail('Dorsal fairing',[skin(1,s,pi/2,-.046) for s in span(8.171,11.69,24)],.072,'enamel','vstab')
    # Continuous joined box plane. Two cambered levels and curved tip plates.
    for j,_ in SIDES:
        def bp(y,z,a,b):
            return [P(a+(b-a)*t,j*y,z+(b-a)*math.copysign(d.naca(t,.12),sin(angle)))
                    for angle in span(0,tau,32)[:-1] for t in [.5-.5*cos(angle)]]
        upper=[(.046,2.036,10.539,11.08),(.367,2.031,10.529,11.084),
               (1.121,2.032,10.732,11.227),(1.541,2.017,10.866,11.353),
               (1.672,1.981,10.933,11.41),(1.738,1.926,10.996,11.472)]
        lower=[(.089,1.477,10.853,11.464),(.346,1.477,10.853,11.462),(.739,1.484,10.958,11.552),
               (1.379,1.504,11.158,11.687),(1.631,1.519,11.253,11.729),(1.736,1.557,11.297,11.762)]
        for group in [upper,lower]:
            strip('Box stabiliser '+('top' if group==upper else 'bottom'),[bp(*line) for line in group],
                  'enamel','hstab',closed=True,caps=True)
        foil('Endplate',[(P(s,j*y,z),w) for y,z,s,w in
             [(1.673,1.536,11.38,.403),(1.732,1.577,11.357,.531),(1.7518,1.642,11.279,.556),
              (1.7518,1.845,11.159,.551),(1.741,1.933,11.128,.506),(1.666,1.99,11.085,.472)]],
             -F,Y,'enamel','hstab',tc=.083)
        oval('Nav light',P(11.447,j*1.744,1.691),(.076,.031,.039),'red' if j>0 else 'green','hstab')
        rod('Cradle',P(11.099,j*.174,1.836),P(11.147,j*.178,1.471),.045,'steel','hstab')
        rod('Strut',P(10.834,j*.179,1.757),P(11.147,j*.178,1.471),.024,'steel','hstab')
    pad('Box mount',P(11.183,0,1.471),F,Y,U,.289,.265,.057,'seal','hstab')

def fit(anchors):
    aft()
    hub()
    nacelles()
    anchors.update(wing=CENTRE,engine=P(6.331,1.,3.2),hstab=P(11.117,1.48,1.997),vstab=FAN)

def nacelles():
    fair=[(2.059,.162,2.083,2.317),(2.556,.507,2.448,2.793),
          (3.19,.713,2.548,3.239),(3.964,.858,2.661,3.591),
          (4.46,.969,2.568,3.712),(4.92,1.012,2.547,3.763),
          (5.497,1.035,2.572,3.711),(6.361,1.028,2.471,3.557),
          (6.928,.991,2.462,3.426),(7.512,.834,2.422,3.157),
          (7.913,.704,2.253,2.88),(8.557,.351,2.012,2.465)]
    s0,s1=5.547,6.99
    for j,tag in SIDES:
        def half(s,t,d=0):
            w,b,h=c.profile(fair,s)
            v=P(s,j*(w+d)*max(0,cos(t))**.761,(b+h)/2+(.5*(h-b)+d)*math.copysign(abs(sin(t))**.81,t))
            # Recess the non-rotating transmission deck under the swashplate.
            if t>0:
                r=math.hypot(s-M,v.y)
                v.z-=.165*(1-facing(0,1,.324,.526,r))
            return v
        for l,r,lo,hi,col in [(2.059,4.708,-1.57,pi/2,'enamel'),(4.708,s0,-1.57,pi/2,'enamel'),
                 (s1,8.557,-1.57,pi/2,'graphite'),(s0,s1,1.053,pi/2,'enamel'),
                 (s0,s1,-1.57,-.23,'enamel')]:
            strip('Engine spine',[[half(s,t) for t in span(lo,hi,24 if hi-lo>2 else 9)]
                    for s in span(l,r,29 if l==2.059 else 18)],col,'engine')
        k='inspection_'+tag
        topA,topB=[half(s,1.057,.058) for s in [s0,s1]]
        joint(k,topA,topA-topB,rad(77*j),'engine_access','engine')
        def cover(u,v,o=0):return half(s0+.021+1.404*u,-.191+1.208*v,o)
        sheet('Engine cover',cover,'enamel','engine',k,21,17)
        sill(cover,'Frame','engine',k)
        for u in (.116,.596,.876):
            rod('Latch',cover(u,.113,.006),cover(u,.113,.022),.023,'graphite','engine',k)
            rail('Fastener',edge(cover,u-.029,.92,u+.029,.92,7,.012),.011,'seal','engine',k)
        rail('Service handle',edge(cover,.172,.614,.301,.614,9,.018),.012,'sole','engine',k)
        # Two separate Arrano power sections behind the removable cowls.
        mid=P(5.479,.591*j,3.183)
        vec=(-F-.121*U).normalized()
        pad('Firewall',P(6.26,.294*j,3.153),F,Y,U,.753,.018,.338,'seal','engine')
        pad('Bay floor',P(6.26,.628*j,2.941),F,Y,U,.703,.328,.016,'silvergrey','engine')
        for t,r,w,mat in ((0,.174,.233,'graphite'),(.216,.151,.191,'silvergrey'),(.4,.216,.321,'steel'),
                         (.713,.157,.254,'seal'),(.963,.171,.229,'steel'),(1.184,.15,.413,'graphite')):
            rod('Arrano 1A',mid+t*vec,mid+(t+w)*vec,r,mat,'engine',None,28)
        for t,r in ((.026,.187),(.234,.177),(.439,.225),(.676,.228),(.957,.199),(1.201,.2)):
            rod('Section rim',mid+t*vec,mid+(t+.026)*vec,r,'silver','engine',None,30)
        rod('Oil filter',mid+.159*vec+Y*j*.217,mid+.367*vec+Y*j*.217,.046,'ruby','engine',None,20)
        for a,col in ((.168,'silver'),(.523,'gold'),(.854,'steel'),(1.134,'seal')):
            rail('Supply pipe',[mid+(a+t*.173)*vec+Y*j*.252*sin(t*2.1)+U*.251*cos(t*2.1)
                                   for t in span(0,1,11)],.012,col,'engine')
        # Raised rectangular filter with curved ribs following the outer skin.
        def intake(u,v,o=0):
            left=4.563+.281*(v-.415)**2+.328*v
            return half(left+(5.494-left)*u,-.061+.956*v,.053+o)
        sheet('Filter',intake,'silvergrey','engine',nu=13,nv=13)
        for u in span(.032,.972,7):
            rail('Ribs',edge(intake,u,.031,u,.991,10,.012),.008,'steel','engine')
        for v in span(.033,.978,5):
            rail('Guard',edge(intake,.031,v,.991,v,10,.012),.008,'seal','engine')
        rail('Filter seal',loop(intake,.008),.017,'graphite','engine')
        outlet=P(7.686,1.096*j,3.054)
        axis=(-F+Y*j*.819+U*.071).normalized()
        vec=axis.cross(U).normalized()
        z=vec.cross(axis)
        strip('Exhaust',[[outlet+t*axis+r*(cos(a)*vec+sin(a)*z) for a in span(0,tau,38)[:-1]]
                  for t,r in ((-.697,.195),(-.312,.229),(-.167,.224),(-.018,.208),
                           (0,.204),(-.003,.194),(-.387,.197))],'steel','engine',closed=True)
        rod('Exit core',outlet-.261*axis,outlet-.239*axis,.199,'sole','engine',None,36)
        for s in span(4.176,4.394,6):
            rail('Louvre',[half(s,t,.009) for t in span(.294,.46,5)],.009,'sole','engine')
        for s in (4.489,5.473,7.983):
            rail('Joint',[half(s,t,.003) for t in span(.018,pi/2,19)],.005,'silvergrey','engine')
