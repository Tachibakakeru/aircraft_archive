"""ASh-62IR radial and AV-2 variable pitch propeller. An-2 text §8."""
from an2_frame import *
E='engine'
def radial(a):return cos(a)*Y+sin(a)*U
def section(s,r,a):return P(s,0,ZP)+r*radial(a)
def spindle(name,rows,col,key=None,n=60):
    strip(name,[[section(s,r,t) for t in span(0,tau,n)[:-1]] for s,r in rows],col,E,key,True,rows[0]!=rows[-1])
def bolt(name,p,v,r,h,col,key=None,n=14):
    boss(name,p,v,r,h,col,key,E,n)
def motor():
    spindle('Backplate',[(1.431,.02),(1.429,.795),(1.406,.788),(1.401,.019)],'dusk')
    first=len(d.OBJECTS)
    spindle('Reduction gear',[(.416,.085),(.497,.136),(.527,.184),(.564,.219),
        (.61,.254),(.661,.255),(.682,.219),(.724,.217),(.753,.269),(.922,.279),(1.027,.247),(1.32,.188)],'case')
    for s,r,l in ((.716,.214,.017),(.68,.236,.015),(.802,.275,.025),(.587,.255,.016)):
        bolt('Gearcase flange',P(s,0,ZP),F,r,l,'chrome',n=48)
    spindle('Collector ring',[(1.144+.058*cos(a),.544+.058*sin(a)) for a in span(0,tau,18)],'exhaust')
    for i in range(9):
        a=pi/2+i*tau/9
        u=radial(a)
        v=radial(a+pi/2)
        def cyl(r,s=.863,o=0):return P(s,0,ZP)+u*r+v*o
        bolt('Cylinder barrel',cyl(.411),u,.132,.321,'graphite',n=24)
        bolt('Cylinder head',cyl(.616),u,.149,.176,'steel',n=24)
        for k,r in enumerate(span(.319,.689,20)):
            bolt('Cooling fin',cyl(r),u,.141+.022*clamp((r-.486)/.083),.007,'lead' if k%2 else 'steel',n=24)
        bolt('Combustion dome',cyl(.714),u,.132,.05,'lead')
        for sign in (-1,1):
            # Exposed pushrod tubes, rocker covers, plugs and ignition harness.
            pad('Rocker box',cyl(.724,.846,.084*sign),F,v,u,.102,.049,.041,'case',E)
            p=cyl(.23,.654,.046*sign)
            q=cyl(.684,.702,.099*sign)
            for lo,hi,r,col in [(0,.19,.024,'case'),(.19,.907,.012,'alloy'),(.907,1,.021,'steel')]:
                pin('Pushrod tube',p.lerp(q,lo),p.lerp(q,hi),r,col,part=E)
            bolt('Barrel nut',cyl(.223,.567,.031*sign),F,.011,.047,'chrome',n=6)
        rail('Ignition lead',[cyl(.111,.479),cyl(.326,.601),cyl(.507,.653),cyl(.613,.68)],.007,'rubber',E)
        bolt('Spark plug',cyl(.615,.697),F,.016,.071,'pearl')
        rail('Header',[cyl(.637,.998),cyl(.654,1.073),cyl(.637,1.121),cyl(.542,1.142)],.045,'exhaust',E)
        rail('Induction pipe',[cyl(.632,1.003,.082),cyl(.586,1.081,.092),cyl(.525,1.2,.091),cyl(.197,1.252)],.033,'case',E)
    for ob in d.OBJECTS[first:]:ob.name='Powerplant '+ob.name
    # Right-hand collector outlet is aft of the removable side panel.
    path=[section(s,r,rad(190)) for s,r in [(1.236,.678),(1.25,.704),(1.319,.804),(1.427,.932),(1.586,.997),(1.674,1.009)]]
    pin('Powerplant exhaust spigot',path[0]-(path[1]-path[0]).normalized()*.16,path[0]-(path[1]-path[0]).normalized()*.0002,.051,'exhaust',part=E)
    rail('Exhaust',path,.073,'exhaust',E)
    v=(path[-1]-path[-2]).normalized()
    bolt('Exhaust mouth',path[-1]+.008*v,v,.065,.018,'dark',n=24)
    for k in [-1,1]:
        a,b=section(1.289,.158,k*.4),section(1.411,.468,k*.96)
        pin('Powerplant mounting lug',a,a.lerp(b,.293),.039,'case',part=E)
        pin('Engine bearer',a.lerp(b,.294),b,.024,'steel',part=E)

def propeller():
    p=P(.318,0,ZP)
    spin('av2',p,F,-600,E)
    spindle('Prop hub',[(0,.018),(.01,.058),(.034,.089),(.074,.105),(.127,.105),
        (.161,.144),(.385,.144),(.397,.121),(.411,.098)],'steel','av2')
    spindle('Hub cap',[(0,.018),(.007,.048),(.023,.077),(.045,.093),(.091,.105),(.131,.109)],'enamel','av2')
    for i in range(4):
        u=radial(pi*.25+i*pi*.5)
        v=u.cross(F)
        key='pitch'+str(i)
        joint(key,p,u,rad(-15),'pitch',E,parent='av2')
        for r,w,h,col in [(.147,.079,.103,'alloy'),(.207,.091,.028,'chrome'),(.24,.076,.051,'steel')]:
            bolt('Blade socket',p+r*u,u,w,h,col,'av2',24)
        bolt('Pitch bearing',p+.285*u,u,.064,.036,'chrome',key,24)
        # Twist measured at the 1 m pitch datum, 17 to 32 degrees.
        table=[(.294,.061,.057,45),(.384,.068,.044,42),(.567,.096,.031,33),
           (.82,.117,.021,22),(1,.124,.018,17),(1.29,.127,.015,14),(1.57,.115,.012,11),
           (1.742,.086,.008,9),(1.791,.046,.006,8),(1.8,.006,.003,8)]
        def airfoil(r):
            w,h,a=c.profile(table,r)
            a=rad(a)
            wide=v*cos(a)+F*sin(a)
            high=F*cos(a)-v*sin(a)
            return [p+r*u+wide*w*cos(t)+high*h*sin(t)*(1-.21*cos(t)) for t in span(0,tau,28)[:-1]]
        for a,b,col,n in [(.294,1.675,'enamel',36),(1.675,1.80,'gold',19)]:
            strip('AV2 blade',[airfoil(r) for r in span(a,b,n)],col,E,key,True,True)
            if col=='enamel':
                rail('Wear strip',[airfoil(r)[0] for r in span(.53,1.672,32)],.004,'alloy',E,key)
def cowl():
    # Continuous rolled front ring, removable side panels and fixed upper
    # and lower covers. Cooling flaps rotate at the aft lip, not the prop disc.
    spindle('Front ring',[(.701,.816),(.619,.813),(.552,.791),(.523,.75),(.513,.69),
         (.526,.648),(.566,.635),(.593,.63),(.617,.631),(.617,.654),(.589,.658),(.565,.689),
         (.571,.731),(.605,.764),(.702,.794),(.701,.816)],'alloy')
    def piece(name,s,e,a,b,col,k=None,start=.82,end=.82,depth=.014):
        def row(t):
            return [section(x,r,t) for x,r in [(s,start),(e,end),(e,end-depth),(s,start-depth)]]
        strip(name,[row(t) for t in span(a,b,2+int((b-a)*23))],col,E,k,True,True)
    for j,t in SIDES:
        k='access_'+t
        slide(k,'engine_access',E,tuple(Y*j*.775))
        def arc(a,b):return (rad(a),rad(b)) if j>0 else (pi-rad(b),pi-rad(a))
        for a,b,col in [(-47,12,'pearl'),(12,15,'band'),(15,18,'white'),(18,43,'band'),(43,54,'enamel')]:
            piece('Cowling side',.712,1.187,*arc(a,b),col,k)
        for a in [-43,-27,-10,8,24,46]:
            phi=arc(a,a)[0]
            for s in [.758,1.138]:
                bolt('Dzus',section(s,.821,phi),radial(phi),.011,.005,'alloy',k)
        for lo,hi,col in [(-89.997,-47.4,'pearl'),(54.4,89.997,'enamel')]:
            piece('Cowling crown',.712,1.187,*arc(lo,hi),col)
        edges=[(-90,-78,'pearl'),(-34,12,'pearl'),(12,15,'band'),(15,18,'white'),(18,25,'band'),(57,90,'enamel')]
        for a,b,col in edges:piece('Aft cowling',1.195,1.411,*arc(a,b),col,end=.81)
        for start,stop,nm,col in [(-78,-34,'low','pearl'),(25,57,'up','enamel')]:
            piece('Exit tunnel',1.195,1.409,*arc(start,stop),'graphite',start=.775,end=.758)
            for i in range(3):
                a,b=arc(mix(start,stop,i/3)+.33,mix(start,stop,(i+1)/3)-.33)
                x='gill_'+nm+t+str(i)
                joint(x,section(1.202,.816,(a+b)*.5),radial((a+b)*.5+pi/2),rad(-31),'cooling_L',E)
                piece('Exit flap',1.201,1.417,a,b,col,x,end=.816)
    # Chin-mounted oil cooler and the long dorsal intake with louvres.
    strip('Oil cooler fairing',[[P(s,r*cos(t),h+w*sin(t)) for t in span(0,tau,40)[:-1]]
          for s,h,r,w in [(1.19,1.538,.18,.166),(1.233,1.535,.203,.19),(1.698,1.514,.212,.192),
            (1.899,1.517,.204,.169),(1.981,1.548,.178,.129)]],'dove',E,None,True,True)
    for s in (1.184,1.987):
        bolt('Oil matrix',P(s,0,1.542),F,.151 if s<1.5 else .118,.016,'graphite',n=40)
    for r in span(-.13,.13,12):
        h=math.sqrt(.148**2-r*r)
        pin('Oil fins',P(1.169,r,1.542-h),P(1.169,r,1.542+h),.004,'alloy',part=E)
    pad('Top air intake',P(1.166,0,3.348),F,Y,U,.456,.159,.092,'ink',E)
    pad('Dust filter',P(.71,0,3.357),Y,U,F,.119,.043,.013,'graphite',E)
    for s in span(.95,1.438,10):
        pin('Filter louvre',P(s,-.085,3.44),P(s,.085,3.44),.006,'steel',part=E)

def install():
    motor()
    propeller()
    cowl()
