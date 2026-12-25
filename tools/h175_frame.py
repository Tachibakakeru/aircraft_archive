"""EC175 B. Airbus ground rescue booklet, pages 3, 6, 11 and 12.
The single station datum is the tip of the radome, not the leading
extremity of the rotating blades. 16-seat civil offshore configuration.
"""
from light_twins import *
from h125_frame import loop,outline
from h160_frame import wheels
D,R,M=18.06,7.4,5.02
def P(s,y,z):return Vector((D/2-R+M-s,y,z))
LO,HI=-.704,.801
HULL=[(0,.009,.897,.921,2),(.042,.191,.795,1.016,2.092),
      (.167,.397,.733,1.126,2.215),(.593,.791,.608,1.315,2.471),
      (.97,.944,.551,1.468,2.791),(1.31,1.046,.52,1.649,2.856),
      (1.717,1.092,.509,2.016,3.008),(2.032,1.138,.51,2.318,3.161),
      (2.241,1.16,.519,2.475,3.376),(2.826,1.165,.521,2.665,3.523),
      (3.765,1.172,.525,2.761,3.781),(5.292,1.175,.53,2.824,3.764),
      (6.835,1.139,.558,2.746,3.673),(7.207,1.122,.676,2.691,3.478),
      (8.007,1.042,.972,2.586,3.338),(8.684,.967,1.179,2.539,3.363),
      (9.397,.76,1.378,2.457,2.841),(10.507,.548,1.428,2.373,2.31),
      (11.684,.391,1.516,2.263,2.207),(12.554,.308,1.59,2.211,2.197),
      (13.171,.239,1.63,2.167,2.193),(13.862,.156,1.67,2.139,2.198),
      (14.148,.094,1.754,2.052,2.103)]
@lru_cache(maxsize=8192)
def dims(s):return c.profile(HULL,s)
def skin(j,s,t,d=0):
    w,b,h,n=dims(s)
    a=sin(t)
    q=max(0,1-abs(a)**n)**(1/n) if abs(t)<pi/2-.000001 else 0
    return P(s,j*q*(w+d),(b+h)/2+a*((h-b)/2+d))
def sector(j,l,r,t0=LO,t1=HI):
    def pt(u,v,d=0):
        t=t0+(t1-t0)*v
        a=l(t) if callable(l) else l
        b=r(t) if callable(r) else r
        return skin(j,a+(b-a)*u,t,d)
    return pt

def liner(j):
    def point(s,u):
        w,b,h,n=dims(s)
        ratio=(1-abs(sin(LO))**n)**(1/n)
        return P(s,j*w*u*ratio,h*.5+b*.5-(h-b)*.5*(1-(ratio*u)**n)**(1/n))
    for a,b,f,g in [(0,2.15,0,1),(2.15,3.388,.272,1),(3.388,6.081,0,1),
                     (6.081,7.069,0,.245),(7.069,9.434,0,1),(9.434,14.148,0,1)]:
        strip('Belly',[[point(s,u) for u in span(f,g,19)] for s in span(a,b,26)],
              'saffron' if a<7 else 'marine','fuselage')
        if f==0 and g==1:continue
        # Wheel liners opening below the fuselage. The main leg also has
        # an external shallow fairing, wider than the 2.35 m cabin.
        main=g!=1
        lo=g if main else 0
        hi=1 if main else f
        roof=1.028 if main else 1.153
        def base(s,u):
            if main and u==1:return P(s,1.606*j,.823)
            return point(s,u)
        def high(s,u):
            v=base(s,u)
            v.z=roof if u!=1 else .971
            if main and u==1:v.y=1.366*j
            return v
        strip('Wheelhouse',[[high(s,u) for u in (lo,hi)] for s in span(a,b,12)],'sole','gear')
        for u in ([lo] if main else [hi]):
            strip('Bay liner',[[point(s,u),high(s,u)] for s in span(a,b,17)],'graphite','gear')
        for s in [a,b]:
            strip('Bay liner',[[point(s,u) for u in span(lo,hi,14)],
                                [high(s,lo).lerp(high(s,hi),t) for t in span(0,1,14)]],'graphite','gear')
        for s in span(a+.113,b-.119,5):
            rod('Cross rib',high(s,lo),high(s,hi),.016,'seal','gear')
    def fairing(s,t):
        width=c.profile([(5.681,1.082),(6.173,1.473),(6.536,1.586),
                         (6.93,1.507),(7.37,1.317),(7.85,.977)],s)[0]
        return P(s, j*(.999+(width-.999)*sin(t)), .891+.015*(s-6.56)+.209*cos(t))
    strip('Sponson',[[fairing(s,t) for t in span(0,pi/2,17)]
                 for s in span(5.681,7.85,28)],'saffron','gear')
    for s in [5.681,7.85]:
        strip('Sponson end',[[fairing(s,t) for t in span(0,pi/2,12)],
               [P(s,.99*j,.903) for _ in range(13)]],'saffron','gear')
    rail('Edge strip',[fairing(s,pi/2) for s in span(5.686,7.849,22)],.016,'marine','gear')
    pad('Sill step',P(4.917,1.129*j,.491),F,Y,U,1.135,.193,.041,'silvergrey','gear')
    for s in [4.095,5.751]:
        rod('Support',P(s,.741*j,.703),P(s,1.196*j,.496),.031,'steel','gear')
    for x in (1.149,1.281):rod('Weld',P(3.926,x*j,.537),P(5.971,x*j,.537),.011,'sole','gear')
    rail('Float pack',[skin(j,s,-.878,-.009) for s in span(1.469,3.055,19)],.076,'linen','gear')

def window(name,fn,pts,part='windshield',key=None):
    glazed(name,fn,pts,'carbon',part,key,.187)
    mid=sum((Vector(x) for x in pts),Vector((0,0)))/4
    def ring(f):return outline(lambda u,v:fn(u,v,.006),[tuple(mid.lerp(Vector(a),f)) for a in pts],.187,9)
    strip('Window surround',[ring(1.018),ring(1.104)],'saffron',part,key,True)

def bow(j):
    radar=lambda t:facing(.69,1.067,LO,-.054,t)
    post=lambda t:facing(1.946,2.262,LO,HI,t)
    seam=-.036
    sheet('Nose',sector(j,0,radar,LO,pi/2),'saffron',nu=34,nv=37)
    sheet('Chin',sector(j,radar,post,LO,seam),'saffron',nu=18,nv=19)
    def line(t):return post(t)+.241*facing(0,1,HI,pi/2,t)
    def glass(u,v,d=0):
        t=seam+(pi/2-seam)*v
        if t>HI:
            z=(t-HI)/(pi/2-HI)
            t=HI+(pi/2-HI)*(1-(1-z)**1.46*(1+.46*z))
        return skin(j,radar(t)+(line(t)-radar(t))*u,t,d)
    glazed('Windscreen',glass,[(.106,.073),(.947,.048),(.911,.979),(.147,.978)],'carbon',r=.113)
    rail('Wiper',edge(glass,.17,.193,.688,.115,17,.023),.012,'kevlar','windshield')
    rail('Arm',edge(glass,.426,.15,.108,.69,21,.032),.009,'seal','windshield')
    sheet('Mask',lambda u,v:skin(j,.589+.769*u+.098*v,-.588+.398*v,.005),'carbon',nu=12,nv=8)
    for s in (.856,1.182):
        normal=Vector((.55,j,-.16)).normalized()
        pt=skin(j,s,-.354,.011)
        rod('Landing beam',pt-.028*normal,pt+.041*normal,.104,'sole','cockpit',None,24)
        rod('Lamp',pt+.041*normal,pt+.052*normal,.078,'ice','cockpit',None,24)
    sheet('Crown',sector(j,line,6.029,HI,pi/2),'saffron',nu=28,nv=25)
    sheet('Roof',sector(j,6.029,9.425,HI,pi/2),'saffron',nu=23,nv=22)
    sheet('Dorsal',sector(j,9.425,14.148,HI,pi/2),'marine',nu=24,nv=21)
    return post

def doors(j,tag):
    a=bow(j)
    b=lambda t:facing(2.868,3.046,LO,HI,t)
    sections=[a,b,4.342,5.874,7.552,8.605,9.425,11.924,14.148]
    for i,(l,r) in enumerate(zip(sections,sections[1:])):
        if i>=5:
            sheet('Tailcone',sector(j,l,r),'marine' if i>5 else 'saffron',nu=17,nv=20)
            continue
        hold=i==4
        lo,hi=(-.237,.637) if hold else (LO,HI)
        if i==2:
            lo=-.496
            sheet('Slide base',sector(j,l,r,LO,lo),'saffron')
        if hold:
            for low,high in [(LO,lo),(hi,HI)]:sheet('Hatch rim',sector(j,l,r,low,high),'saffron')
        fn=sector(j,l,r,lo,hi)
        part='cockpit' if not i else 'fuselage'
        key=None
        if i in [0,2,4]:
            key=('pilot_' if not i else 'passenger_' if i==2 else 'hold_')+tag
            def panel(u,v,d=0):
                bevel=.109*max(0,1-u/.32)**2*max(0,1-v/.226)**2 if not i else 0
                return fn(.015+.968*u,.017+.966*v+bevel,d)
            sill(fn,'Door sill',part,None)
            if not i:
                hang(panel,key,j,'crew_door',angle=71)
                sheet('Corner',lambda u,v:fn(.015+.272*u,.01+.083*v*(1-u)**2,-.027),
                      'saffron',part,nu=12,nv=7)
            elif i==2:
                k='runner_'+tag
                slide(k,'cabin_doors',part,(0,j*.191,0),motion=[(0,0),(.178,1),(1,1)])
                rod('Runner',panel(.741,.218,-.059),panel(.886,.218,-.059),.014,'steel',part,k)
                slide(key,'cabin_doors',part,(-1.482,0,0),k,motion=[(0,0),(.181,0),(1,1)])
                for t in [-.455,HI+.033]:
                    rail('Rail',[skin(j,s,t,.015) for s in span(5.881,7.386,23)],.013,'silvergrey',part)
            else:hang(panel,key,j,'cargo_aft',aft=True,angle=73,part=part)
            sill(panel,'Door seal',part,key,'sole')
            latch(panel,.211 if hold else .733,.181 if i==2 else .29,part,key)
        else:panel=fn
        if hold:
            sheet('Hatch',panel,'saffron',part,key,18,19)
            sheet('Hatch liner',lambda u,v:panel(u,v,-.026),'graphite',part,key,12,11)
            for v in (.091,.865):rail('Flange',edge(panel,.088,v,.912,v,14,-.029),.024,'seal',part,key)
            continue
        h=.279 if i==0 else .238 if i==2 else .341
        if i:sheet('Door skirt',quad(panel,0,1,0,h),'saffron',part,key,13,9)
        if not i:
            glazed('Lower light',quad(panel,0,1,0,h),[(.244,.267),(.636,.236),(.658,.794),(.183,.762)],
                   'saffron',part,key,r=.194)
            window('Storm window',quad(panel,0,.689,h,1),[(.165,.098),(.913,.125),(.933,.917),(.111,.895)],part,key)
            glazed('Rear vent',quad(panel,.689,1,h,1),[(.097,.162),(.787,.145),(.736,.891),(.139,.91)],'carbon',part,key,r=.24)
            rail('Armrest',edge(panel,.127,.357,.913,.364,d=-.065),.024,'sole',part,key)
        elif i==2:
            for x in (0,.5):
                window('Exit',quad(panel,x,x+.5,h,1),[(.139,.099),(.899,.093),(.913,.914),(.093,.922)],part,key)
        else:
            start,end=(.214,.839) if i==1 else (.069,.568)
            window('Cabin pane',quad(panel,0,1,h,1),[(start,.127),(end-.046,.133),(end,.914),(start+.022,.915)])
        if i>=1:
            sheet('Dark sweep',lambda u,v:panel(u,h-.077+.076*v,.005),
                  'marine',part,key,13,4)
    for s in (9.46,10.218,11.934,12.788):
        rail('Join',[skin(j,s,u,.005) for u in span(LO,pi/2,26)],.006,'seal','fuselage')
    boom_text('H175',lambda u,v:skin(j,10.783+.892*(u if j>0 else 1-u),-.221+.543*v,.009),'enamel')
    for s in [6.216,7.412]:
        rod('Tiedown',skin(j,s,-.541,.007),skin(j,s,-.552,.028),.043,'sole','fuselage',None,19)

def frame(stage,pod):
    setup(stage,D)
    for k,v in dict(marine=(.015,.022,.049),carbon=(.009,.013,.026),polar=(.217,.673,.89),
                    pewter=(.274,.341,.426),graphite=(.084,.121,.167),saffron=(1,.52,.004)).items():
        d.M[k]=c.material(k,v,.18)
    for j,tag in SIDES:
        liner(j)
        doors(j,tag)
    cabin()
    wheels(P,main_pin=(6.523,1.249,.872),nose_pin=(2.369,0,.771),front=(2.523,.211),
           rear=(6.523,1.425,.306),lug=.174,widths=(.183,.114))
    anchors=dict(fuselage=P(4.806,1.167,1.395),cockpit=P(2.572,1.135,1.782),
                 windshield=P(1.827,.68,2.033),gear=P(6.523,1.506,.306))
    if not pod:
        from h175_drive import fit
        fit(anchors)
    return anchors

def cabin():
    def chair(pos,y,bottom,k,face):
        mid=P(pos,y,bottom+.397)
        axis=Matrix.Rotation(rad(-8*face),3,Y)
        def block(name,c,rx,ry,rz,mat):
            def g(t):return math.copysign(abs(t)**.48,t)
            strip(name,[[c+axis@Vector((rx*s*g(cos(u)),ry*s*g(sin(u)),rz*z))
                  for u in span(0,tau,15)[:-1]] for z,s in [(-1,.856),(-.66,.96),(.27,1),(.78,.978),(1,.773)]],
                  mat,k,closed=True,caps=True)
        block('Cushion',mid,.206,.21,.061,'kevlar')
        block('Backrest',mid-.213*F*face+U*.284,.051,.212,.268,'calf')
        block('Neck rest',mid-.251*F*face+U*.623,.067,.137,.098,'graphite')
        for j in (-1,1):
            y0=mid+Y*j*.113
            rod('Harness',y0-F*.177*face+U*.528,mid-F*.061*face+U*.064,.017,'saffron',k,None,8)
            rod('Leg',y0-U*.37,y0-U*.048,.026,'steel',k,None,8)
    # GRB p11 four rows. Aft-facing first row faces row two.
    pad('Deck',P(5.358,0,1.067),F,Y,U,2.014,.952,.028,'seal')
    for y in [-.726,-.242,.242,.726]:
        for s in [3.496,4.946,5.934,6.872]:
            chair(s,y,1.098,'fuselage',-1 if s<4 else 1)
        rod('Seat rail',P(3.137,y,1.097),P(7.298,y,1.097),.012,'silvergrey','fuselage')
    pad('Cabin wall',P(7.341,0,1.818),F,Y,U,.041,.921,.731,'linen')
    pad('Luggage deck',P(8.122,0,1.532),F,Y,U,.718,.863,.024,'graphite')
    pad('Luggage wall',P(8.83,0,1.963),F,Y,U,.043,.73,.382,'graphite')
    for i in [-.516,0,.516]:
        pad('Drybag',P(8.131,i,1.721),F,Y,U,.319,.223,.163,'hems')
        for s in [8.,8.275]:pad('Strap',P(s,i,1.729),F,Y,U,.022,.23,.165,'seal')
    pad('Crew deck',P(2.547,0,1.194),F,Y,U,.857,.833,.022,'graphite')
    for j in (-1,1):
        y=j*.487
        chair(2.663,y,1.218,'cockpit',1)
        rail('Cyclic',[P(2.337,y,1.201),P(2.226,y,1.552),P(2.335,y,1.717)],.018,'sole','cockpit')
        rod('Collective',P(2.741,y+.241,1.337),P(2.309,y+.241,1.603),.019,'graphite','cockpit')
        for yy in [-.099,.099]:
            rod('Pedal',P(2.014,y+yy,1.229),P(1.968,y+yy,1.345),.021,'steel','cockpit')
    pad('Helionix console',P(2.43,0,1.373),F,Y,U,.483,.171,.172,'sole','cockpit')
    pad('Glareshield',P(1.952,0,1.641),F,Y,U,.148,.816,.182,'kevlar','cockpit')
    for i in range(5):
        mid=P(2.112,(i-2)*.315,1.646)
        pad('Bezel',mid,F,Y,U,.027,.153,.129,'sole','cockpit')
        pad('LCD',mid-F*.027,F,Y,U,.004,.13,.107,'screen' if i%2 else 'blue','cockpit')
        for q in [-.056,0,.056]:
            rod('Tape',mid-F*.034-.097*Y+U*q,mid-F*.034-.029*Y+U*q,.006,'ice','cockpit',None,7)
