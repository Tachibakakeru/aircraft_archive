"""Airbus H160-B. Stations from Airbus GRB issue 1 pp 3/12/21.
Offshore passenger configuration with side holds and two steps per side.
Dimensions in metres, measured aft from the nose. The relief of the belly,
bay internals and jack linkage are illustrative, not maintenance drawings.
"""
from light_twins import *
from h125_frame import loop,outline
from light_twins import glazed as pane_in_skin

def glazed(name,fn,points,mat,part='windshield',key=None,r=.18):
    pane_in_skin(name,fn,points,mat,part,key,r)
    if name in ('Cabin slider','Quarter light','Pilot upper'):
        mid=sum((Vector(a) for a in points),Vector((0,0)))/4
        def ring(f):
            return outline(lambda u,v:fn(u,v,.005),
                           [tuple(mid.lerp(Vector(a),f)) for a in points],r,10)
        strip('Pinstripe',[ring(1.012),ring(1.066)],'linen',part,key,True)

D,R,M=15.70,6.70,4.96
LO,HI=-.783,.754
HULL=[(0,.001,.998,1.001,2),(.052,.267,.895,1.097,2.06),
 (.226,.523,.774,1.183,2.153),(.612,.752,.618,1.299,2.352),
 (.906,.874,.54,1.454,2.621),(1.232,.953,.471,1.66,2.88),
 (1.629,1.021,.443,1.976,3.15),(1.975,1.072,.44,2.271,3.49),
 (2.49,1.111,.442,2.628,3.749),(3.091,1.129,.444,2.831,4.109),
 (3.814,1.142,.449,2.949,4.33),(4.97,1.158,.458,2.992,4.495),
 (5.657,1.153,.484,2.972,4.326),(6.09,1.142,.533,2.921,4.201),
 (6.54,1.11,.647,2.872,3.924),(7.207,.994,.934,2.776,3.412),
 (7.91,.785,1.323,2.665,2.83),(8.36,.539,1.529,2.529,2.35),
 (8.881,.437,1.561,2.479,2.077),(9.826,.368,1.622,2.427,2.011),
 (10.981,.316,1.69,2.39,2),(11.676,.282,1.74,2.396,2),(12.032,.259,1.841,2.491,2)]
@lru_cache(maxsize=8192)
def dims(s):return c.profile(HULL,s)
def P(s,y,z):return Vector((D/2-R+M-s,y,z))
def skin(j,s,t,d=0):
    w,b,h,n=dims(s)
    a=sin(t)
    q=max(0,1-abs(a)**n)**(1/n) if abs(t)<pi/2-.000001 else 0
    return P(s,j*q*(w+d),(b+h)/2+a*((h-b)/2+d))
def area(j,l,r,low,high):
    def pt(u,v,o=0):
        t=low+(high-low)*v
        a=l(t) if callable(l) else l
        b=r(t) if callable(r) else r
        return skin(j,a+(b-a)*u,t,o)
    return pt

def lower(j,s,f):
    w,b,h,n=dims(s)
    q=(1-abs(sin(LO))**n)**(1/n)
    a=(1-(q*f)**n)**(1/n)
    return P(s,j*q*f*w,(b+h)/2-a*(h-b)/2)

def floor(j):
    # Parameterise by width instead of angle near the keel, with open
    # rectangles exactly matching the upper edges of the well liners.
    for a,b,n,cut in ((0,1.119,18,None),(1.119,2.244,20,(0,.277,1.071)),
                      (2.244,5.49,23,None),(5.49,6.208,18,(.132,1.,.952)),
                      (6.208,8.406,28,None),(8.406,11.624,28,None)):
        bounds=[(0,1)] if not cut else [(cut[1],1)] if cut[0]==0 else [(0,cut[0])]
        for start,end in bounds:
            strip('Belly',[[lower(j,s,f) for f in span(start,end,16)] for s in span(a,b,n)],
                  'enamel' if a<5 else 'marine','fuselage')
        if cut:
            l,r,h=cut
            for f in ([r] if l==0 else [l]):
                e=[lower(j,s,f) for s in span(a,b,n)]
                strip('Wheelhouse',[e,[Vector((x,y,h)) for x,y,z in e]],'graphite','gear')
            for s in (a,b):
                e=[lower(j,s,f) for f in span(l,r,14)]
                strip('Wheelhouse',[e,[Vector((x,y,h)) for x,y,z in e]],'graphite','gear')
            def ceiling(s,f):
                v=lower(j,s,f)
                v.z=h
                return v
            strip('Wheelhouse',[[ceiling(s,f) for f in (l,r)] for s in span(a,b,n)],'sole','gear')
            for s in span(a+.047,b-.047,6):
                rod('Stiffener',ceiling(s,l),ceiling(s,r),.015,'seal','gear')
        if cut and cut[0]:
            # Convex lip of the main-gear pocket continues into the sill.
            def rim(s,t):
                v=lower(j,s,1)
                x=(s-a)/(b-a)
                v.y+=j*(.242-.088*(2*x-1)**6)*sin(1.92*t)
                v.z+=.057*sin(pi*t)-t**1.32*(v.z-.578-.10*(2*x-1)**4)
                return v
            for s in [a,b]:
                strip('Sponson end',[[lower(j,s,1).lerp(rim(s,1),t) for t in span(0,1,13)],
                                      [rim(s,t) for t in span(0,1,13)]],'marine','gear')
            strip('Sponson',[[rim(s,t) for t in span(0,1,13)] for s in span(a,b,n)],'marine','gear')
            strip('Well lip',[[rim(s,1),rim(s,1)-Y*j*.031] for s in span(a,b,n)],'seal','gear')

def wheels(P=P,*,main_pin=(5.847,1.002,.81),nose_pin=(1.279,0,.749),
           front=(1.421,.192),rear=(5.847,1.151,.225),lug=.151,widths=(.153,.112)):
    """Twin nose wheels and single mains. Local station and track dimensions
    are provided by each aircraft, as are the matching open wells."""

    for j,tag in [(0,'N'),*SIDES]:
        main=j!=0
        key='leg_'+tag
        wheel='wheel_'+tag
        s,r=front
        w=0
        if main:
            s,y,r=rear
            w=y*j
        a=P(s,w,r)
        b=P(main_pin[0],main_pin[1]*j,main_pin[2]) if main else P(*nose_pin)
        axis=F if main else Y
        joint(key,b,axis,rad(-90*j if main else 86),'gear','gear',motion=[(0,0),(.064,0),(.934,1),(1,1)])
        rod('Trunnion',b-axis*.077,b+axis*.077,.052,'steel','gear',key,18)
        for f in [-1,1]:
            k=b+axis*.071*f
            rod('Socket',k+axis*.004*f,k+axis*.049*f,.062,'kevlar','gear',None,18)
            rod('Mount',k+axis*.039*f,k+axis*.039*f+U*(.149 if main else .33),.024,'steel','gear')
        stem=a-Y*j*lug if main else a
        knee=stem.lerp(b,.34)+(.059 if main else .079)*F
        rod('Oleo casing',knee.lerp(b,.271),b,.046,'enamel','gear',key,22)
        rod('Oleo ring',knee.lerp(b,.254),knee.lerp(b,.297),.052,'silvergrey','gear',key)
        rod('Shock piston',knee,knee.lerp(b,.317),.028,'silver','gear',key)
        rod('Fork',stem,knee,.033,'enamel','gear',key)
        tip=knee.lerp(b,.19)+F*.088
        for t in [.048,.396]:rod('Torque link',knee.lerp(b,t),tip,.012,'steel','gear',key)
        if main:
            rod('Stub axle',stem-Y*j*.017,a-Y*j*.06,.034,'silvergrey','gear',key)
            rail('Brake hose',[b+F*.036,knee+F*.051,stem+F*.025,stem+j*Y*.03],.007,'sole','gear',key)
        else:
            rod('Stub axle',a-.072*Y,a+.072*Y,.024,'steel','gear',key)
            rod('Strut lamp',knee+F*.021,knee+F*.067,.041,'ice','gear',key,18)
        joint(wheel,a,Y,4*tau,'wheels','gear',key)
        for e in ([j] if main else [-1,1]):
            center=a if main else a+e*.129*Y
            width=widths[0 if main else 1]
            tire('Tyre',center,r,width,wheel)
            out=center+e*.525*width*Y
            rod('Alloy rim',out-Y*e*.01,out+Y*e*.006,.48*r,'enamel','gear',wheel,28)
            for ang in span(0,tau,7)[:-1]:
                spot=out+(F*cos(ang)+U*sin(ang))*.34*r
                rod('Lug',spot,spot+Y*e*.009,.008,'seal','gear',wheel,8)

def frame(stage,pod):
    setup(stage,D)
    for k,v in dict(marine=(.008,.021,.092),carbon=(.006,.009,.015),polar=(.217,.673,.89),
                    pewter=(.274,.341,.426),graphite=(.139,.169,.194)).items():d.M[k]=c.material(k,v,.15)
    for j,tag in SIDES:
        floor(j)
        flank(j,tag)
    fitout()
    wheels()
    anchors=dict(fuselage=P(4.131,1.129,1.377),cockpit=P(2.329,1.103,1.774),
                 windshield=P(1.542,.421,1.837),gear=P(5.847,1.227,.225))
    if not pod:
        from h160_drive import fit
        fit(anchors)
    return anchors

def forward(j):
    # Shallow, unglazed composite radome under a two-panel windscreen.
    front=lambda t:facing(1.394,1.947,LO,HI,t)
    bow=lambda t:facing(1.16,.92,-.33,.027,t)
    mid=.012
    sheet('Nose',area(j,0,bow,LO,pi/2),'enamel',nu=42,nv=44)
    # Close the nose centreline and bring the anti-glare sweep around the sides.
    mesh('Radome cap',[P(0,0,1.)]+[skin(j,0,t) for t in span(-pi/2,pi/2,17)],
         [(0,k,k+1) for k in range(1,18)],'enamel','fuselage')
    sheet('Mask',lambda u,v:skin(j,bow(t:=LO+1.007*v)-.335*(sin(pi*v)**.48)*(1-u),t,.006),
          'carbon',nu=10,nv=33)
    glazed('Chin light',area(j,bow,front,LO,mid),[(.076,.455),(.927,.071),(.939,.779),(.143,.859)],
           'carbon',r=.281)
    def back(t):return front(t)+.494*max(0,t-HI)/(pi/2-HI)
    def screen(u,v,d=0):
        t=mid+v*(pi/2-mid)
        if t>HI:
            x=(t-HI)/(pi/2-HI)
            t=HI+(pi/2-HI)*(1-(1-x)**1.51*(1+.51*x))
        return skin(j,bow(t)+(back(t)-bow(t))*u,t,d)
    glazed('Windscreen',screen,[(.107,.092),(.942,.054),(.956,.988),(.075,.991)],'carbon',r=.14)
    rail('Blade',edge(screen,.124,.476,.792,.631,17,.025),.013,'sole','windshield')
    rail('Arm',edge(screen,.413,.588,.883,.926,25,.035),.011,'kevlar','windshield')
    rail('Mullion',edge(screen,.032,.997,.963,.997,31,.008),.018,'sole','windshield')
    sheet('Crown',area(j,back,4.017,HI,pi/2),'enamel',nu=23,nv=31)
    sheet('Roof',area(j,4.017,8.406,HI,pi/2),'enamel',nu=22,nv=17)
    return front

def flank(j,tag):
    a=forward(j)
    b=lambda t:facing(2.786,2.982,LO,HI,t)
    c1=lambda t:facing(3.81,3.958,LO,HI,t)
    e=lambda t:facing(5.356,5.604,LO,HI,t)
    for first,last in ((a,b),(b,c1),(c1,e),(e,6.836),(6.836,7.672),(7.672,8.406)):
        tail=first==6.836
        cabin=first==c1
        crew=first==a
        fixed=first==b
        trim='enamel'
        if first==e or first==7.672:
            sheet('Rear deck',area(j,first,last,LO,HI),trim,nu=21,nv=19)
            continue
        low,high=(-.387,.336) if tail else (LO,HI)
        if tail:
            for lo,hi in [(LO,low),(high,HI)]:
                sheet('Hold sill',area(j,first,last,lo,hi),trim)
        fn=area(j,first,last,low,high)
        part='cockpit' if crew else 'fuselage'
        if fixed:
            glazed('Quarter light',quad(fn,0,1,.295,1),[(.175,.168),(.857,.157),(.867,.904),(.169,.885)],'carbon')
            sheet('Rocker',quad(fn,0,1,0,.295),trim)
            continue
        sill(fn,'Margin',part,None)
        def panel(u,v,d=0):
            toe=.092*max(0,1-u/.283)**2*max(0,1-v/.216)**2 if crew else 0
            return fn(.017+.966*u,.014+.971*v+toe,d)
        key=('hold_' if tail else 'pilot_' if crew else 'passenger_')+tag
        if cabin:
            k='runner_'+tag
            slide(k,'cabin_doors',part,(0,j*.233,0),motion=[(0,0),(.178,1),(1,1)])
            rod('Carriage',panel(.847,.245,-.059),panel(.936,.245,-.059),.014,'steel',part,k)
            slide(key,'cabin_doors',part,(-1.468,0,0),k,motion=[(0,0),(.184,0),(1,1)])
            rail('Rail',[skin(j,s,HI+.034,.014) for s in span(5.613,7.098,25)],.014,'seal',part)
            rail('Bottom track',[skin(j,s,LO-.021,.016) for s in span(5.36,6.825,23)],.015,'steel',part)
        else:
            hang(panel,key,j,'cargo_aft' if tail else 'crew_door',angle=81 if tail else 70,part=part)
        sill(panel,'Door edge',part,key,'seal')
        if tail:
            sheet('Hold hatch',panel,trim,part,key,16,16)
            sheet('Hold liner',lambda u,v:panel(u,v,-.023),'graphite',part,key,9,9)
            for u,v in [(0,0),(0,1),(1,0),(1,1)]:
                rail('Cross brace',edge(panel,.497,.51,.081+.841*u,.113+.774*v,d=-.035),.021,'seal',part,key)
            latch(panel,.741,.391,part,key)
            continue
        if crew:
            glazed('Pilot upper',quad(panel,0,1,.371,1),[(.079,.114),(.898,.099),(.913,.905),(.117,.666)],'carbon',part,key,.177)
            glazed('Pilot lower',quad(panel,0,1,0,.371),[(.137,.414),(.61,.211),(.758,.773),(.118,.892)],'carbon',part,key,.252)
            sheet('Livery',lambda u,v:panel(.69+.31*u,(.332*u+.04)*v,.006),trim,part,key,13,7)
            rail('Armrest',edge(panel,.251,.433,.854,.421,d=-.046),.019,'kevlar',part,key)
        else:
            glazed('Cabin slider',quad(panel,0,1,.295,1),[(.071,.183),(.879,.229),(.918,.889),(.073,.912)],'carbon',part,key,.181)
            sheet('Slide kick',quad(panel,0,1,0,.295),trim,part,key,17,8)
            rail('Window divider',edge(panel,.501,.455,.501,.896,d=.002),.016,'sole',part,key)
        latch(panel,.696 if crew else .091,.392 if crew else .313,part,key)
    for s0,s1 in [(3.447,3.932),(4.113,5.415)]:
        strip('Belly band',[[lower(j,s,f)-U*.006 for f in span(0,1,21)] for s in span(s0,s1,9)],'marine','fuselage')
    sheet('Tail sweep',lambda u,v:skin(j,7.677+.74*u,LO+v*(.431+.474*u),.009),
          'marine',nu=16,nv=14)
    sheet('Rear stripe',lambda u,v:skin(j,8.418+.86*u,.117+v*.118*(1-u),.006),'marine',nu=15,nv=5)
    for s,bx in ((2.634,.322),(4.563,.774)):
        pad('Footboard',P(s,1.219*j,.422),F,Y,U,bx,.133,.028,'kevlar','gear')
        for h in (-1,1):
            rod('Step brace',P(s+bx*h*.773,.697*j,.657),P(s+bx*h*.773,1.178*j,.425),.022,'silvergrey','gear')
        for yy in (1.209,1.28):
            rod('Step rib',P(s-bx*.91,yy*j,.451),P(s+bx*.91,yy*j,.451),.005,'silver','gear')
    for a,b in ((8.406,10.473),(10.473,11.624)):
        for lo,hi,mat in ((LO,.122,'marine'),(.122,pi/2,'enamel')):
            sheet('Boom',area(j,a,b,lo,hi),mat,nu=16,nv=19)

def fitout():
    def cushion(name,p,f,y,z,hw,hy,hz,col,part):
        def sp(a):return math.copysign(abs(a)**.461,a)
        strip(name,[[p+(f*(hw*sp(cos(t)))+y*(hy*sp(sin(t))))*size+z*hz*h for t in span(0,tau,18)[:-1]]
              for h,size in [(-1,.79),(-.68,.982),(.24,1),(.76,.951),(1,.749)]],col,part,None,True,True)
    def chair(s,y,z,dir,part='fuselage'):
        v=P(s,y,z+.356)
        a=Matrix.Rotation(rad(-9*dir),3,Y)
        cushion('Seat',v,F,Y,U,.216,.207,.053,'calf',part)
        cushion('Seat pan',v-U*.181,F,Y,U,.127,.127,.129,'steel',part)
        cushion('Back',v-F*.23*dir+U*.289,a@F,Y,a@U,.061,.207,.291,'calf',part)
        cushion('Headrest',v-F*.283*dir+U*.652,F,Y,U,.072,.148,.09,'kevlar',part)
        for j in (-1,1):
            rod('Harness',v-F*.207*dir+U*.534+Y*j*.091,v+U*.061-F*.057*dir,.014,'sole',part,None,7)
    pad('Cockpit floor',P(2.18,0,1.116),F,Y,U,.806,.864,.027,'graphite','cockpit')
    for j in (-1,1):
        y=j*.507
        chair(2.457,y,1.143,1,'cockpit')
        rail('Cyclic',[P(2.089,y,1.145),P(2.058,y,1.471),P(2.139,y,1.657)],.016,'sole','cockpit')
        rod('Collective',P(2.54,y+.247,1.279),P(2.136,y+.247,1.51),.019,'kevlar','cockpit')
        for dy in [-.086,.086]:rod('Toe pedal',P(1.811,y+dy,1.169),P(1.731,y+dy,1.317),.025,'seal','cockpit')
    pad('Glare shield',P(1.657,0,1.511),F,Y,U,.199,.714,.184,'sole','cockpit')
    pad('Console',P(2.21,0,1.298),F,Y,U,.464,.163,.147,'graphite','cockpit')
    for y in (-.509,-.17,.17,.509):
        a=Matrix.Rotation(rad(-14),3,Y)
        mid=P(1.871,y,1.541)
        pad('EFIS',mid,a@F,Y,a@U,.036,.157,.124,'kevlar','cockpit')
        pad('LCD',mid-(a@F)*.038,a@F,Y,a@U,.006,.137,.104,'screen','cockpit')
        for n in range(4):
            v=mid-(a@F)*.046+(a@U)*(.069-.039*n)
            rod('Tape',v-.105*Y,v-(.03+.014*n)*Y,.006,'ice','cockpit',None,7)
    pad('Deck',P(4.669,0,.994),F,Y,U,1.778,.938,.027,'graphite')
    for y in (-.708,-.236,.236,.708):
        for s in (3.443,4.868,5.826):
            chair(s,y,1.021,-1 if s<4 else 1)
        rod('Seat rail',P(3.103,y,1.023),P(6.244,y,1.023),.007,'silver','fuselage')
    pad('Bulkhead',P(6.361,0,1.763),F,Y,U,.033,.918,.756,'linen')
    pad('Hold floor',P(7.134,0,1.379),F,Y,U,.736,.831,.024,'graphite')
    pad('Aft wall',P(7.872,0,1.877),F,Y,U,.026,.662,.458,'graphite')
    for s in (6.571,6.993,7.477):
        rod('Roller',P(s,-.803,1.406),P(s,.803,1.406),.011,'seal','fuselage')
    pad('Case',P(7.103,-.139,1.561),F,Y,U,.342,.27,.146,'flame')
    pad('Strap',P(7.039,-.139,1.561),F,Y,U,.041,.275,.151,'sole')
