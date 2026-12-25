"""Diamond DA50 RG / DA 50 C, three gullwing doors and RH exit.
Stations from DA50 RG 2026 drawing and 9.01.01-E revision 20 sections
1, 7. Type data EASA.A.639 section A. Angles in degrees at the operator,
distances in metres aft of the spinner tip (not the CG datum).
"""
from tourer_parts import *
from tourer_parts import track as base_track

def rg_track(ch):
    if ch=='steer':return [(0,0),(2.6,0),(2.94,1),(3.28,-1),(3.8,0),(4,0)]
    if ch=='gear':return [(0,0),(1,1),(1.366,1),(2.4,0),(4,0)]
    if ch=='engine_access':return [(0,0),(2.48,0),(2.878,1),(3.161,1),(3.916,0),(4,0)]
    if ch in ('crew_door','service_door'):return timeline('canopy')
    if ch=='yaw_trim':return timeline('rudder')
    return base_track(ch)

class DA50(Tourer):
    L,span,area=9.24,13.41,16.43
    r=.211
    cycles=6
    signed=(*SIGNED,'trim','yaw_trim','steer')
    labels=dict(gear=('起落架','Landing gear','降着装置'),
        steer=('前輪偏轉','Nosewheel caster','前輪の首振り'),
        pitch=('槳距（自動調節）','Propeller pitch (automatic)','プロペラピッチ（自動）'),
        cabin_doors=('前排鷗翼門','Pilot doors','操縦席ガルウィングドア'),
        service_door=('左後乘客門','Left passenger door','左後席ドア'),
        crew_door=('右後緊急出口窗','Right emergency window','右後席の非常脱出窓'),
        trim=('升降舵配平片','Elevator trim tab','昇降舵トリムタブ'),
        yaw_trim=('方向舵配平片','Rudder trim tab','方向舵トリムタブ'))
    # Ellipsoid sections with a fuller cabin shoulder and a waisted boom.
    # Raising the wing saddle locally keeps the tyres below the cabin floor.
    body=[(.475,.241,1.231,1.694,2),(.576,.369,1.042,1.747,2.146),
        (.736,.422,.848,1.781,2.24),(.864,.45,.796,1.79,2.41),
        (1.252,.499,.766,1.831,2.449),(1.653,.557,.781,1.86,2.471),
        (2.102,.6,.794,1.857,2.441),(2.25,.638,.828,1.926,2.456),
        (2.692,.717,.888,2.176,2.723),(3.109,.762,.994,2.279,2.82),
        (3.42,.785,1.047,2.306,2.875),(3.763,.795,1.066,2.308,2.902),
        (4.031,.78,1.047,2.299,2.839),(4.323,.74,.981,2.256,2.836),
        (4.634,.685,.96,2.171,2.78),(4.931,.61,.989,2.096,2.68),
        (5.47,.482,1.071,1.961,2.542),(6.216,.371,1.175,1.838,2.318),
        (6.925,.282,1.253,1.822,2.071),(7.395,.202,1.224,1.899,2),
        (7.931,.129,1.142,1.878,2),(8.327,.101,1.082,1.586,2),
        (8.497,.075,1.069,1.309,2),(8.566,.036,1.118,1.241,2)]
    def tone(self):
        self.coat()
        for name,rgb in dict(marine=(.007,.04,.246),royal=(.011,.128,.604),
              flash=(.936,.212,.043),graphite=(.092,.111,.141),bronze=(.327,.184,.086),
              linen=(.809,.733,.604),seat=(.401,.368,.302)).items():
            d.M[name]=c.material(name,rgb,.32 if name not in ('linen','seat') else .039)
    def lower(self,s,y):
        w,b,h,n=self.dims(s)
        return (h+b)/2-(h-b)*.5*(1-abs(y/w)**n)**(1/n)
    def ang(self,s,z):
        w,b,h,n=self.dims(s)
        return math.asin(max(-1,min(1,(2*z-h-b)/(h-b))))
    def stripe(self,s):
        return c.profile([(.475,1.443),(.906,1.517),(2.113,1.507),(2.728,1.469),
               (3.491,1.361),(4.563,1.386),(5.433,1.416),(6.416,1.541),
               (7.85,1.53),(8.268,1.257),(8.566,1.151)],s)[0]

    def diesel(self):
        p=self.p
        # CD-300, liquid cooled V6. Triple blade constant speed MT prop.
        self.prop(.406,1.473,2.10,3,'linen',21)
        strip('Spinner',[[p(s,r*cos(a),1.473+r*sin(a)) for a in span(0,tau,44)[:-1]]
                for s,r in [(t*.468,.003+.204*math.sin(t*1.51)**.906)
                   for t in span(0,1,25)]],'ink','engine','propeller',True,True)
        rod('Prop bearing',p(.459,0,1.473),p(.801,0,1.473),.081,'steel','engine',None,22)
        slide('bonnet','engine_access','engine',U*.526)
        self.bulk(.563,'ink','engine')
        self.bulk(2.097,'slate','fuselage')
        squash('Crankcase',p(1.298,0,1.418),.523,.147,.128,'slate','engine')
        rod('Gearbox',p(.629,0,1.473),p(.921,0,1.473),.168,'silver','engine',None,27)
        for j,tag in SIDES:
            for i in range(3):
                q=p(1.014+i*.208+.026*j,0,1.392)
                axis=U*.718+Y*j*.696
                rod('Cylinder',q,q+axis*.326,.097,'steel','engine',None,18)
                q=q+axis*.297
                rod('Injector',q,q+.074*axis,.02,'silver','engine')
                rail('Intake',[q+axis*.037,q+.066*U,q+.071*U-j*.086*Y,q+.055*U-j*.159*Y],.032,'steel','engine')
                rail('Exhaust manifold',[q-.143*U,q-.143*U+.103*j*Y,p(1.633,.338*j,1.373)],.031,'bronze','engine')
            squash('Cam cover',p(1.258,.251*j,1.588),.351,.077,.066,'sole','engine')
            for h in (1.317,1.681):
                rod('Engine mount',p(1.367,.19*j,1.427),p(2.097,.343*j,h),.02,'steel','engine')
                rail('Fuel pipe',[p(1.019,.245*j,h),p(1.426,.259*j,h),p(1.626,.327*j,h),p(1.84,.33*j,1.427)],.009,'silver','engine')
            rod('Turbo',p(1.622,.183*j,1.387),p(1.664,.351*j,1.46),.102,'silvergrey','engine',None,20)
            axis=Vector((-.82,.289*j,-.469)).normalized()
            o=p(1.725,.31*j,1.386)
            end=o+axis*.435
            ring=lambda q,r:[q+r*(axis.cross(U).normalized()*cos(t)+axis.cross(axis.cross(U).normalized())*sin(t)) for t in span(0,tau,22)[:-1]]
            strip('Exhaust',[ring(o,.063),ring(end,.052),ring(end,.045)],'steel','engine',None,True)
            strip('Throat',[ring(end,.045),ring(end-.132*axis,.048)],'sole','engine',None,True,True)
            # Forward part with recessed cooling scoops, individual lip
            # and grille. The removable panel has no duplicated skin.
            for a,b in [(.475,.706),(.706,2.095)]:
                def ringface(u,v):
                    s=a+(b-a)*u
                    return s,self.ang(s,self.stripe(s))
                def low(u,v,o=0):
                    s,top=ringface(u,v)
                    start=-pi/2 if a<.706 else self.ang(s,self.lower(s,.154))
                    return self.sk(j,s,start+(top-start)*v,o)
                sheet('Underbody',low,'graphite','engine',None,29,19)
                sheet('Cheek',lambda u,v:self.sk(j,ringface(u,v)[0],ringface(u,v)[1]+(.762-ringface(u,v)[1])*v),
                      'royal','engine',None,26,8)
                sheet('Flash',lambda u,v:self.sk(j,ringface(u,v)[0],ringface(u,v)[1]+.024*v,.003),
                      'flash','engine',None,23,2)
                sheet('Upper cowling',lambda u,v:self.sk(j,a+(b-a)*u,.787+(pi/2-.787)*v),
                      'royal','engine','bonnet',24,18)
            for s in (.933,1.216,1.743,2.012):
                nut(self.sk(j,s,.852),j*Y,.009,'silver','engine','bonnet')
            self.mark('DA50',lambda u,v:self.sk(j,1.235+.428*(u if j>0 else 1-u),.138+.172*v,.004),'white','engine')
            o=p(.597,.281*j,1.551)
            def intake(t,r):
                return [o-t*F+r*(Y*j*(.113*cos(x)+.156*t)+U*.078*sin(x)) for x in span(0,tau,24)[:-1]]
            strip('Cooling lip',[intake(.272,1.055),intake(.003,1),intake(0,.897)],'marine','engine',None,True)
            strip('Cooling inlet',[intake(0,.897),intake(.086,.845)],'sole','engine',None,True,True)
            for i in range(5):
                a=self.sk(j,.833+.024*i,-.373,.005)
                b=self.sk(j,.873+.024*i,-.113,.004)
                rod('Vent',a,b,.009,'silvergrey','engine',None,8)
        self.anchor['engine']=p(1.441,-.502,1.601)

    def cabin(self):
        p=self.p
        for j,tag in SIDES:
            # Inset gutter surrounds three gullwing doors. The right rear
            # light breaks out separately rather than hinging at the roof.
            for a,b,kind in [(2.102,2.718,'front'),(2.718,3.665,'pilot'),
                             (3.665,4.664,'passenger'),(4.664,8.566,'boom')]:
                def fn(u,v,o=0):
                    s=a+u*(b-a)
                    return self.sk(j,s,v,o)
                def stripe(u):
                    s=a+(b-a)*u
                    return self.ang(s,self.stripe(s))
                count=63 if kind=='boom' else 23
                sheet('Keel',lambda u,v:fn(u,-pi/2+(stripe(u)+pi/2)*v),'graphite','fuselage',None,count,24)
                sheet('Belt',lambda u,v:fn(u,stripe(u)+.026*v,.002),'flash','fuselage',None,count,2)
                sill_t=lambda u:stripe(u)+.071
                sheet('Waist seam',lambda u,v:fn(u,stripe(u)+.071*v),'marine','fuselage',None,count,3)
                def upper(u,v,o=0):
                    t=sill_t(u)
                    return fn(u,t+(pi/2-t)*v,o)
                if kind=='front':
                    glazed('Windscreen',upper,[(.132,.501),(.959,.094),(.969,.98),(.045,.98)],
                           'royal','windshield',r=.238,rings=17,edge_steps=15)
                elif kind=='boom':
                    sheet('Turtledeck',upper,'marine','fuselage',None,count,24)
                    sheet('Swoop',lambda u,v:upper(u,.042+u*.492+v*(.21-.169*u),.004),
                          'royal','fuselage',None,count,6)
                    sheet('Key line',lambda u,v:upper(u,.043+u*.492+v*.026,.006),'white','fuselage',None,count,3)
                    self.mark('DA50',lambda u,v:upper(.109+.155*(u if j==1 else 1-u),.415+.219*v,.006),'white')
                elif kind=='passenger' and j<0:
                    # Non-hinged emergency light with a pull handle.
                    slide('exit_window','crew_door','cockpit',-Y*.573+U*.088)
                    for left,right,bot,top in [(0,1,0,.129),(0,1,.806,1),(0,.023,.129,.806),(.958,1,.129,.806)]:
                        sheet('Exit frame',quad(upper,left,right,bot,top),'marine','fuselage',None,18,10)
                    surround=quad(upper,.023,.958,.129,.806)
                    pane=quad(surround,.011,.989,.015,.985)
                    glazed('Escape window',pane,[(.036,.097),(.946,.117),(.876,.816),(.091,.923)],
                          'marine','cockpit','exit_window',r=.237,edge_steps=15,rings=14)
                    q=pane(.911,.786,.006)
                    rod('Emergency release',q,q-.084*U,.012,'red','cockpit','exit_window')
                    sill(surround,'Exit seal','fuselage',None)
                else:
                    front=kind=='pilot'
                    key='pilot_'+tag if front else 'pax_L'
                    hinge=p(a,.217*j,2.347)
                    joint(key,hinge,F,rad(69*j),'cabin_doors' if front else 'service_door','cockpit')
                    sheet('Roof',quad(upper,0,1,.938,1),'marine','fuselage',None,23,8)
                    face=quad(upper,0,1,0,.938)
                    glass=quad(face,.013,.987,.009,.986)
                    sill(face,'Frame','fuselage',None)
                    sill(glass,'Leaf','cockpit',key)
                    glazed('Pilot light' if front else 'Passenger light',glass,
                           [(.058,.249),(.936,.23),(.914,.856),(.072,.841)] if front else
                           [(.047,.212),(.876,.226),(.784,.671),(.082,.826)],
                           'marine','cockpit',key,r=.164 if front else .302,rings=14)
                    for u in (.136,.846):
                        q=hinge-F*(u*(b-a))
                        rod('Gullwing pin',q-.056*F,q+.056*F,.008,'steel','fuselage')
                        rod('Roof lug',q,q-j*.159*Y-.143*U,.007,'steel','fuselage')
                        rod('Door lug',q-.034*F,glass(u+.031,.939),.006,'silvergrey','cockpit',key)
                    q=glass(.727,.114,-.044)
                    rail('Pull',[q,q-j*.046*Y,q-j*.05*Y+F*.194,q+F*.208+j*Y*.036],.013,'linen','cockpit',key)
                    q=glass(.739,.122,.009)
                    rod('Handle',q,q+F*.092,.015,'silver','cockpit',key)
                    if front:
                        # Inset storm window and latch move with the pilot door.
                        rail('Vent rim',outline(lambda u,v:glass(u,v,.003),
                                 [(.154,.29),(.439,.298),(.434,.471),(.159,.468)],.267,4),
                                 .005,'silvergrey','cockpit',key)
                        rod('Vent latch',glass(.166,.331,.006),glass(.22,.331,.006),.009,'sole','cockpit',key)
            # Both LH doors share a fixed bow. It continues to the inner sill.
            rail('Door post',[self.sk(j,3.665,u,-.009) for u in span(-.045,1.496,27)],
                 .0075,'marine','fuselage')
        self.bulk(8.565,'marine')
        def floor(s):
            w,lo,hi,n=self.dims(s)
            width=w*max(.001,1-abs((2*1.105-hi-lo)/(hi-lo))**n)**(1/n)-.034
            return [p(s,j*width,z) for j,z in ((1,1.109),(1,1.138),(-1,1.138),(-1,1.109))]
        strip('Floor',[floor(x) for x in span(2.628,4.944,43)],'charcoal','cockpit',None,True,True)
        squash('Aft bulkhead',p(4.984,0,1.504),.051,.427,.349,'graphite')
        # Two front seats and a 60:40 rear bench.
        for x,y,w,front in [(3.259,.306,.221,True),(3.259,-.306,.221,True),
                             (4.183,.212,.304,False),(4.183,-.318,.208,False)]:
            q=p(x,y,1.248)
            squash('Seat plinth',q-.049*U,.22,w,.07,'sole')
            squash('Seat',q+U*.039,.243,w,.062,'linen')
            squash('Backrest',q+.293*U-.261*F,.064,w,.289,'linen',tilt=.219)
            squash('Cushion insert',q+.247*U-.202*F,.015,w*.766,.175,'seat',tilt=.219)
            squash('Head restraint',q+.618*U-.344*F,.078,w*.704,.093,'linen',tilt=.16)
            if front:
                o=q+F*.118+.092*U
                rod('Stick',o,o+.261*U+.062*F,.014,'silver','cockpit')
                rod('Grip',o+.193*U+.047*F,o+.29*U+.074*F,.022,'sole','cockpit')
                nut(o+.296*U+.074*F,U,.009,'scarlet','cockpit')
        squash('Glare shield',p(2.682,0,1.682),.184,.561,.163,'sole')
        for j,tag in SIDES:
            self.garmin(2.89,.244*j,1.686,.193,.128)
            rail('Boarding step',[p(4.596,.439*j,1.008),p(4.612,.718*j,.597),
                        p(4.605,.784*j,.592),p(4.546,.892*j,.601)],.016,'silvergrey','fuselage')
            squash('Footplate',p(4.542,.86*j,.604),.078,.071,.009,'sole','fuselage')
        squash('Console',p(3.142,0,1.278),.357,.07,.126,'graphite')
        q=p(3.143,0,1.392)
        rod('FADEC lever',q,q+U*.122+.047*F,.013,'slate','cockpit')
        rod('Lever end',q+.124*U+.05*F-Y*.039,q+.124*U+.05*F+Y*.039,.024,'sole','cockpit')
        self.anchor.update(windshield=p(2.466,-.412,1.925),cockpit=p(3.29,-.708,1.771),
                           fuselage=p(5.34,-.499,1.617))

    def nosegear(self):
        p=self.p
        o=p(.93,0,.178)
        axle=p(.874,0,1.015)
        joint('leg_N',axle,Y,rad(87.1),'gear','gear',motion=[(0,0),(.057,0),(.717,1),(1,1)])
        rod('Trunnion',axle-.184*Y,axle+.184*Y,.026,'silvergrey','gear')
        def a(t):return axle.lerp(o,t)
        rod('Cylinder',axle,a(.401),.034,'steel','gear','leg_N',22)
        rod('Packing',a(.39),a(.432),.042,'ink','gear','leg_N')
        rod('Ram',a(.42),a(.684),.024,'silver','gear','leg_N')
        rail('Scissors',[a(.354),a(.531)-F*.127,a(.637)],.012,'silvergrey','gear','leg_N')
        joint('fork',a(.68),axle-o,rad(42),'steer','gear','leg_N')
        rod('Kingpin',a(.68),a(.74),.041,'slate','gear','fork')
        for j,tag in SIDES:
            rail('Nose fork',[a(.729),a(.741)+j*.068*Y,a(.791)+j*.103*Y,
                 a(.896)+j*.11*Y,o+j*.115*Y],.018,'slate','gear','fork')
            rod('Axle spindle',o+.071*j*Y,o+.124*j*Y,.017,'steel','gear','fork')
            k='nose_leaf_'+tag
            hinge=p(.706,j*.155,.748)
            joint(k,hinge,F,rad(93*j),'gear','gear',motion=[(0,1),(.736,1),(.913,0),(1,0)] if j==1 else [(0,1),(.804,1),(1,0)])
            def face(s,y,z=0):return p(s,y*j,.751+.083*(s-1.394)**2*y/.154+z)
            strip('Nose leaf',[[face(s,y,h) for y,h in [(.001,0),(.139,0),(.139,.008),(.001,.008)]]
                              for s in span(.717,2.082,33)],'marine','gear',k,True,True)
            if tag=='L':
                strip('Door seal',[[face(s,y,h) for y,h in [(-.006,.012),(.009,.012),(.009,.016),(-.006,.016)]]
                      for s in span(.723,2.078,33)],'sole','gear',k,True,True)
            strip('Nose lip',[[face(s,.154),p(s,j*.154,self.lower(s,.154))]
                       for s in span(.706,2.095,29)],'marine','gear')
            strip('Nose jamb',[[face(s,.154),p(s,j*.154,1.256)] for s in span(.706,2.095,29)],'sole','gear')
            for s in (1.143,1.968):
                q=hinge-F*(s-.706)
                rod('Door pin',q-F*.066,q+F*.066,.007,'steel','gear')
                rod('Door tang',q,face(s,.116,.004),.006,'slate','gear',k)
                rod('Door ear',q+F*.04,face(s-.04,.178,.012),.008,'slate','gear')
        for s0,s1,z in [(.536,.706,.751),(2.284,2.095,.751)]:
            def ramp(t,y):
                s=s0+t*(s1-s0)
                d=2*t*t-t**3
                return p(s,y,(1-d)*(self.lower(s,y)-.001)+d*(z+.083*(s1-1.394)**2*abs(y)/.154))
            strip('Well ramp',[[ramp(t,y) for y in span(-.154,.154,19)] for t in span(0,1,15)],
                  'marine','gear')
            for j in (-1,1):
                strip('Ramp cheek',[[ramp(t,j*.154),p(s,j*.154,self.lower(s,j*.154))] for t in span(0,1,15)
                        for s in [s0+t*(s1-s0)]],'marine','gear')
        for s in (.706,2.095):
            strip('Nose end',[[p(s,y,.751+.083*(s-1.394)**2*abs(y)/.154),p(s,y,1.259)] for y in span(-.154,.154,16)],'sole','gear')
        squash('Well roof',p(1.402,0,1.267),.711,.161,.018,'slate','gear')
        rod('Firewall mount',p(2.053,0,1.267),p(2.124,0,1.267),.045,'steel','gear')
        self.wheel('wheel_N',o,.178,.133,8,'fork')
    @lru_cache(maxsize=4096)
    def section_at(self,y):
        t=max(0,min(1,(y-1.769)/4.747))
        d=max(0,y-6.516)/.189
        w=.5-.5*cos(d*pi)
        chord=1.627-1.04421327*t-.193*d
        return (2.766+y*math.tan(rad(1))+.151*d,chord,
                .933+math.tan(rad(5.5))*max(0,y-1.367)+.551*w,
                .165-.045*t-.061*d,.026,rad(2.1-2.2*t))
    def wells(self,j,tag):
        # The outer cover travels with the leg. The tyre itself remains
        # visible from below (Diamond photo DSC1388a1), as on the aircraft.
        p=self.p
        x=3.7
        o=p(x,j*1.435,self.r)
        key='leg_'+tag
        pivot=p(x,j*1.486,.923)
        angle=-j*rad(80.78)
        joint(key,pivot,F,angle,'gear','gear',motion=[(0,0),(.031,0),(.954,1),(1,1)])
        stowed=Matrix.Rotation(angle,3,F)
        centre=pivot+stowed@(o-pivot)
        def toward(t):return pivot.lerp(o,t)-Y*j*(.03*t+.107*min(1,max(0,t-.495)/.235))
        rod('Trunnion',pivot-.104*F,pivot+.104*F,.026,'steel','gear')
        rod('Cylinder',pivot,toward(.588),.034,'silvergrey','gear',key,18)
        rod('Seal',toward(.566),toward(.599),.036,'slate','gear',key)
        rail('Ram',[toward(.598),toward(.73),toward(.99)],.021,'silver','gear',key)
        rod('Stub axle',o-j*.088*Y,o-j*.155*Y,.026,'steel','gear',key)
        rail('Torque link',[toward(.623),toward(.788)-.045*F,toward(.924)],.012,'slate','gear',key)
        rail('Hydraulic line',[toward(t)+F*.039-.004*j*Y for t in [.081,.294,.581,.734,.939]],.006,'sole','gear',key)
        self.wheel('wheel_'+tag,o,self.r,.152,self.cycles,key)
        # Close an actual opening in the wing. Samples along the circular
        # forward edge of the shield leave only the wheel face exposed.
        def skin(y,s,h=0):return self.section(y,s,j,-1,h)
        def up(y,s):return self.section(y,s,j,1,-.016)
        def fixed(s):return abs(centre.y)-math.sqrt(max(0,.239**2-(s-x)**2))
        def edge(s):return abs(centre.y)+.012+math.sqrt(max(0,.238**2-(s-x)**2))
        xs=span(x-.265,x-.239,3)[:-1]+[x-.239*cos(u) for u in span(0,pi,42)]+span(x+.239,x+.265,3)[1:]
        for a,b in [(lambda s:0,fixed),(lambda s:1.667,lambda s:1.769)]:
            strip('Belly',[[skin(a(s)+(b(s)-a(s))*t,s) for t in span(0,1,6)] for s in xs],'marine','wing')
        strip('Inner arch',[[skin(fixed(s),s),up(fixed(s),s)] for s in xs],'sole','gear')
        strip('Arch roof',[[up(y,s) for y in span(fixed(s),1.667,9)] for s in xs],'sole','gear')
        strip('Outer arch',[[skin(1.667,s),up(1.667,s)] for s in xs],'sole','gear')
        # Raised outer lip and the fixed half of the pivot cover.
        def blister(u,v):
            s=x-.095+(.59 if u<0 else .358)*u
            radius=max(.002,math.sqrt(max(0,1-u*u)))
            y=1.749+.158*v*radius
            return skin(y,s,.014-.109*radius*math.sqrt(max(0,1-v*v)))
        strip('Outer pad',[[blister(sin(u),sin(v)) for v in span(-pi/2,pi/2,22)]
                         for u in span(-pi/2,pi/2,35)],'royal','gear')
        strip('Rim',[[skin(y,s) for y in (1.587,1.667)] for s in xs],'marine','wing')

        def hang(s,y,z=0):
            return pivot+stowed.transposed()@(skin(y,s,z)-pivot)
        def end(s):
            # The full-height centre section wraps the leg. Taper the
            # outboard corners, where the wheel is already below the spar.
            return 1.564-.026*((s-x)/.25)**4
        strip('Shin fairing',[[hang(s,edge(s)+(end(s)-edge(s))*u,z) for u,z in
              [(0,0),(.33,0),(.76,0),(1,0),(1,.009),(.76,.009),(.33,.009),(0,.009)]]
                   for s in xs[1:-1]],'marine','gear',key,True,True)
        for t in (.241,.541):
            rod('Cuff clamp',toward(t),hang(x,1.479-.735*t,.007),.011,'steel','gear',key)
        if j==1:self.anchor.update(gear=o)

    def wings(self):
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def cut(y):
            return te(y)-(.41-.16*max(0,(y-1.769)/3.064))
        def roll(y):return te(y)-(.245-.1*(y-4.833)/1.669)
        for j,tag in SIDES:
            p=self.p
            ys=span(0,1.367,8)+[1.769]
            self.panel_strip('Forward box',j,ys,le,3.435,'marine',n=21)
            self.panel_strip('Rear spar',j,ys,3.965,lambda y:cut(y)-.01,'marine',n=8)
            strip('Wing crown',[[self.section(y,x,j,1) for x in span(3.435,3.965,14)] for y in ys],'marine','wing')
            self.panel_strip('Trailing root',j,span(0,.6,5),lambda y:cut(y)-.01,te,'marine',n=13)
            self.panel_strip('Outer box',j,span(1.769,4.836,19),le,lambda y:cut(y)-.01,'marine',n=29)
            self.panel_strip('Outboard',j,span(4.836,6.517,15),le,lambda y:roll(y)-.015,'marine',n=26)
            self.wells(j,tag)

            def shoe(y):
                # The bracket and flap share the same hinge axis below the
                # wing. Its normal is tied to the fixed wing at each end.
                return self.section(y,cut(y)+(.095 if y<1.77 else -.055),j,-1)-U*.119
            for i,(a,b,locations) in enumerate([(.623,1.759,[.764,1.665]),
                                                 (1.776,4.81,[1.958,3.244,4.544])]):
                key='flap_'+tag+str(i)
                o=shoe(a)
                axis=(shoe(b)-o)*j
                joint(key,o,axis,rad(-38),'flaps','wing')
                # Single hinge / two slots. The vane is attached to the flap.
                def vane(y):
                    q=self.section(y,cut(y)+.025,j,0)
                    return q,.061
                foil('Vane',[vane(y) for y in span(a,b,9)],-F,U,'silvergrey','wing',key,.37)
                self.panel_strip('Flap',j,span(a,b,12),lambda y:cut(y)+.082,te,'marine',key,n=14)
                for y in locations:
                    q=o.lerp(shoe(b),(y-a)/(b-a))
                    norm=axis.normalized()
                    rod('Fairing pin',q-.045*norm,q+.045*norm,.007,'steel','wing')
                    rod('Push rod',q,q-.198*F+.135*U,.008,'silver','wing',key)
                    rod('Flap bracket',q+.026*norm,q+.026*norm+.069*F+.137*U,.009,'slate','wing')
                    for fixed in [True,False]:
                        rows=[]
                        for t in span(0,1,12):
                            x=(.016+(.093 if fixed and i==0 else .253)*t)*(1 if fixed else -1)
                            z=.129*t+.005
                            radius=.032+sin(t*pi/2)*.033
                            rows.append([q+x*F+z*U+(.038+.013*t)*Y*cos(h)+radius*U*sin(h) for h in span(0,tau,15)[:-1]])
                        strip('Nose fairing' if fixed else 'Aft fairing',rows,
                           'royal' if fixed else 'marine','wing',None if fixed else key,True,True)

            def pin(y):return self.section(y,roll(y),j,0)
            k='aileron_'+tag
            a,b=4.848,6.514
            axis=(pin(b)-pin(a))*j
            joint(k,pin(a),axis,rad(25*j),'ailerons','wing',
                  motion=[(-1,-.6 if j==1 else -1),(0,0),(1,1 if j==1 else .6)])
            self.panel_strip('Aileron',j,span(a,b,9),lambda y:roll(y)+.01,te,'marine',k,n=14)
            for y in (4.947,5.37,5.907,6.423):
                control_bearing(pin(y),axis,F,k,'wing',r=.0048)
            self.panel_strip('Wing fence',j,span(6.517,6.705,25),le,te,'royal',part='wingtip',n=22)
            q=self.section(6.564,le(6.564)+.03,j,0)
            oval('Nav',q,(.05,.035,.029),'red' if j==1 else 'green','wingtip')
            q=self.section(.418,le(.418)+.065,j,0)-U*.055
            oval('Light bezel',q,(.092,.142,.066),'silvergrey','wing')
            for dy in [-.052,.052]:
                lens=q+F*.079+dy*Y
                rod('Recess',lens-.022*F,lens+.006*F,.041,'sole','wing',None,18)
                rod('Lens',lens,lens+.01*F,.034,'linen','wing',None,17)
            for z in (-1,1):
                sheet('Tip decoration',lambda u,v:self.section(6.569+.022*u,le(6.569+.022*u)+
                      self.section_at(6.569+.022*u)[1]*v,j,z,.003*z),'flash','wingtip',None,6,19)
            for y in (.633,1.761,2.519,4.115,5.472,6.32):
                rail('Seam',[self.section(y,x,j,1) for x in span(le(y)+.021,cut(y)-.02,18)],
                      .001,'graphite','wing')
            sheet('Non-slip',lambda u,v:self.section(.812+.275*u,3.463+.481*v,j,1,.003),'graphite','wing',None,6,14)
        self.anchor.update(wing=p(3.34,-3.023,1.251),wingtip=p(3.233,-6.64,1.581))

    def tail(self):
        p=self.p
        # The leading edge of the T-tail sweeps aft 12.4 degrees. End
        # fairings turn slightly down; elevator and trim rotate separately.
        z=2.87
        pivot=p(8.91,0,z)
        joint('elevator',pivot,Y,rad(18.5),'elevators','hstab',motion=[(-1,-15/18.5),(0,0),(1,1)])
        def station(y,ch):
            le=8.115+math.tan(rad(12.4))*y
            return p(le+ch*.25,y,z-.091*(max(0,abs(y)-1.698)/.367)**2),ch
        for j,tag in SIDES:
            for a,b,end,mat in [(0,1.488,8.897,'marine'),(1.488,1.799,9.185,'royal'),(1.799,2.065,9.186,'flash')]:
                rows=[]
                for y in span(a,b,12):
                    ch=end-8.115-math.tan(rad(12.4))*y-.315*max(0,(y-1.799)/.266)**2
                    q,ch=station(y,ch)
                    q.y*=j
                    rows.append((q,ch))
                foil('Stabilizer',rows,-F,U,mat,'hstab',tc=.148)
            for y in [.201,.729,1.372]:control_bearing(pivot+Y*j*y,Y,F,'elevator','hstab')
        for a,b,end in [(-1.475,-.57,9.209),(-.57,.57,9.117),(.57,1.475,9.209)]:
            ch=end-8.921
            foil('Elevator',[(p(8.921+.25*ch,y,z),ch) for y in span(a,b,7)],-F,U,'marine','hstab','elevator',tc=.131)
        tab=p(9.126,0,z)
        joint('elevtrim',tab,Y,rad(-28),'trim','hstab','elevator',motion=[(-1,-25/28),(0,0),(1,1)])
        foil('Trim tab',[(p(9.152,y,z),.082) for y in (-.561,.561)],-F,U,'graphite','hstab','elevtrim',tc=.111)
        for y in [-.478,0,.478]:control_bearing(tab+y*Y,Y,F,'elevtrim','hstab','elevator',.0036)
        oval('Fin cap',p(8.479,0,2.868),(.411,.092,.082),'marine','hstab')
        def line(h):return 8.642+.116*(h-1.07)
        axis=U-.116*F
        joint('rudder',p(line(1.081),0,1.081),axis,rad(25),'rudder','vstab',motion=[(-1,-.8),(0,0),(1,1)])
        for k in (None,'rudder'):
            def edge(h):
                if k:return line(h)+.013,.448-.034*(h-1.071)
                a=7.298+(h-1.213)*math.tan(rad(34))-.883*max(0,1-(h-1.289)/.726)**3
                return a,line(h)-.012-a
            def profile(h,y,j=1,off=0,trim=False):
                a,ch=edge(h)
                t=y*(1-(.083/ch if trim else 0))
                return p(a+t*ch,j*(min(.092,ch*d.naca(t,.145))+.001+off),h)
            def rib(h,cut):
                return [profile(h,.5-.5*cos(t),1 if t<pi else -1,0,cut) for t in span(0,tau,44)[:-1]]
            ranges=[(1.07,1.253,False),(1.253,1.982,True),(1.982,2.747,False)] if k else [(1.212,2.844,False)]
            for a,b,cutout in ranges:
                strip('Rudder' if k else 'Fin',[rib(h,cutout) for h in span(a,b,11 if k else 42)],
                   'marine','vstab',k,True,True)
            if not k:
                for j in (-1,1):
                    def paint(u,v):
                        h=1.425+1.225*v
                        return profile(h,.238+.538*u+.164*v,j,.003)
                    sheet('Fin stripe',paint,'royal','vstab',None,13,31)
        for h in [1.362,1.946,2.59]:
            control_bearing(p(line(h),0,h),axis,F,'rudder','vstab')
        def yaw(h):return p(sum(edge(h))-.076,0,h)
        omega=yaw(1.976)-yaw(1.259)
        joint('ruddertrim',yaw(1.259),omega,-rad(35),'yaw_trim','vstab','rudder',
              motion=[(-1,-13/35),(0,0),(1,1)])
        foil('Yaw tab',[(yaw(h)-.023*F,.069) for h in span(1.259,1.976,5)],-F,Y,'graphite','vstab','ruddertrim',tc=.121)
        for h in [1.323,1.778]:
            control_bearing(yaw(h),omega,F,'ruddertrim','vstab','rudder',.0032)
        self.anchor.update(vstab=p(8.334,-.093,2.155),hstab=p(8.676,-1.138,2.87))

def build(stage):
    g=DA50(stage)
    g.tone()
    g.diesel()
    g.cabin()
    g.nosegear()
    g.wings()
    g.tail()
    g.finish_aircraft('da50','Diamond DA50 RG / Continental CD-300',
        clock=rg_track,fixed=False,propellerBlades=3,takeoffFlaps=20/38)
