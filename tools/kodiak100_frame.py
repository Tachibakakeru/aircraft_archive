"""Daher / Quest Kodiak 100, standard wheeled utility configuration.
General arrangement in Daher K100 / K900 comparison, p.3. Wing and wheel
datums in metres. Engine and controls correspond to EASA.IM.A.632 section A.
"""
from tourer_parts import *
import transport_parts as tp

class Kodiak(Tourer):
    L,span,area=10.3,13.72,22.3
    r=.335
    cycles=7
    signed=(*SIGNED,'steer','trim','roll_trim')
    labels=dict(reverse=('反槳','Reverse pitch','リバースピッチ'),
        cargo_aft=('後艙門與雙階梯','Aft door and steps','後部扉とステップ'),
        cabin_doors=('駕駛艙門','Crew doors','操縦室ドア'),
        trim=('雙升降舵配平片','Elevator trim tabs','左右昇降舵トリムタブ'),
        roll_trim=('左副翼配平片','Left aileron trim tab','左補助翼トリムタブ'))
    body=[(.664,.212,1.423,1.922,2),(.749,.286,1.302,1.962,2.05),
          (.938,.378,1.175,2.013,2.292),(1.303,.476,1.034,2.05,2.433),
          (1.705,.562,.941,2.061,2.612),(2.237,.653,.856,2.081,2.838),
          (2.369,.675,.842,2.12,2.947),(2.852,.727,.82,2.457,3.157),
          (3.202,.746,.814,2.626,3.37),(3.597,.749,.807,2.665,3.471),
          (4.239,.754,.812,2.656,3.559),(5.486,.742,.823,2.539,3.617),
          (6.843,.702,.853,2.492,3.498),(7.357,.597,.932,2.462,3.21),
          (8.296,.411,1.255,2.413,2.845),(9.082,.263,1.521,2.382,2.411),
          (9.711,.137,1.766,2.326,2.18),(10.044,.087,2.02,2.267,2),
          (10.107,.026,2.135,2.178,2)]
    def tone(self):
        self.coat()
        for name,rgb in dict(saffron=(.985,.46,.012),leather=(.57,.402,.264),
                         oat=(.827,.697,.539),bronze=(.262,.147,.085),
                         control=(.423,.492,.57),alloy=(.46,.491,.559)).items():
            d.M[name]=c.material(name,rgb,.49 if name in ('control','alloy','bronze') else .11)
    def turbine(self):
        p=self.p
        # Standard 96 in four-blade metal Hartzell, with reverse and
        # feather on the blade axis. Newer five-blade option is separate.
        tp.propeller(p,.547,0,1.699,4,'PT6',-1,1.2192,.547)
        rod('Backplate',p(.545,0,1.699),p(.609,0,1.699),.176,'steel','engine','prop_PT6',36)
        rod('Drive',p(.605,0,1.699),p(.879,0,1.699),.083,'silvergrey','engine')
        self.bulk(.665,'dark','engine')
        self.bulk(2.381,'charcoal')
        for a,b,r,col in [(.769,1.021,.181,'steel'),(1.021,1.311,.227,'bronze'),(1.311,1.811,.231,'silvergrey'),
                         (1.811,2.035,.201,'alloy'),(2.035,2.282,.161,'steel')]:
            rod('PT6 core',p(a,0,1.699),p(b,0,1.699),r,col,'engine',None,36)
            rod('Stage ring',p(b,0,1.699),p(b+.021,0,1.699),r+.018,'silver','engine',None,36)
            for t in span(0,tau,12)[:-1]:
                nut(p(b+.022,(r+.009)*cos(t),1.699+(r+.009)*sin(t)),F,.009,'silvergrey','engine')
        slide('upper_cowl','engine_access','engine',U*.604)
        for j,tag in SIDES:
            for k in range(4):
                rail('Scavenge line',[p(s,j*(y+.02*k),z+.041*k) for s,y,z in
                    [(.929,.184,1.648),(1.034,.235,1.642),(1.27,.263,1.71),(1.579,.266,1.76),
                     (1.84,.231,1.76),(2.138,.187,1.693)]],.009,'silver','engine')
            for h in (1.056,1.977):
                rod('Engine bearer',p(1.546,.224*j,1.601),p(2.385,.319*j,h),.027,'slate','engine')
            # The clamshell access cover stops above the exhaust outlets.
            split=lambda u:.615+.136*cos(pi*u)
            def cow(u,v,o=0):return self.sk(j,.664+1.7*u,v,o)
            sheet('Engine cover',lambda u,v:cow(u,split(u)+.019+(pi/2-split(u)-.019)*v),
                    'saffron','engine','upper_cowl',39,19)
            sheet('Lower cowl',lambda u,v:cow(u,-pi/2+(split(u)+pi/2-.004)*v),'saffron','engine',None,39,29)
            rail('Cowl split',[cow(u,split(u)-.003) for u in span(0,1,48)],.003,'charcoal','engine')
            for u in span(.088,.924,6):
                nut(cow(u,split(u)+.042),Y*j,.009,'steel','engine','upper_cowl')
            for x in [1.569,2.318]:
                rail('Station line',[self.sk(j,x,t) for t in span(-pi/2,.305,26)],.002,'slate','engine')
            def band(u,v,low=False):
                s=.863+u*1.501
                lo=self.level(s,1.222+.118*u)
                hi=self.level(s,1.224+.295*u)
                return self.sk(j,s,-pi/2+(pi/2+lo)*v if low else lo+(hi-lo)*v,.005)
            sheet('Livery',band,'sole','engine',None,27,6)
            sheet('Livery',lambda u,v:band(u,v,True),'white','engine',None,27,14)
            # Thick hollow lateral ejectors and a dark, recessed throat.
            centres=[p(.965,.207*j,1.706),p(1.046,.386*j,1.704),p(1.143,.503*j,1.678),p(1.362,.598*j,1.631)]
            def rim(i,size):
                axis=(centres[min(i+1,3)]-centres[max(0,i-1)]).normalized()
                v=U.cross(axis).normalized()
                return [centres[i]+(v*.124*cos(a)+axis.cross(v)*.092*sin(a))*size for a in span(0,tau,30)[:-1]]
            strip('Exhaust', [rim(i,1) for i in range(4)]+[rim(3,.917)],'silvergrey','engine',None,True)
            strip('Hot section',[rim(3,.916),rim(2,.93),rim(1,.92)],'sole','engine',None,True,True)
            self.mark('KODIAK',lambda u,v:self.sk(j,1.469+.507*(u if j==1 else 1-u),.071+v*.169,.004),'sole','engine')
        oval('Intake lip',p(1.013,0,1.29),(.323,.297,.172),'sole','engine')
        oval('Screen',p(.799,0,1.286),(.121,.241,.111),'charcoal','engine')
        for i in range(10):
            y=(i-4.5)*.044
            rod('Inlet slat',p(.705,y,1.218),p(.698,y,1.364),.006,'silvergrey','engine')
        self.anchor['engine']=p(1.342,-.415,1.745)
    def level(self,s,z):
        w,b,h,n=self.dims(s)
        return math.asin(max(-1,min(1,(2*z-b-h)/(h-b))))
    def wall(self,j,a,b,z,h):
        def q(u,v,o=0):
            s=a+u*(b-a)
            return self.sk(j,s,self.level(s,z+v*(h-z)),o)
        return q

    def cargo(self,a,b):
        # Two glazed lights on the upper leaf, two steps on the lower one.
        # Positive X rotation lifts the top, negative rotation lowers the steps.
        P=self.p
        q=P((a+b)/2,.754,2.255)
        top='upper_L'
        joint(top,q,F,rad(106),'cargo_aft','fuselage',motion=[(0,0),(.51,1),(1,1)])
        f=self.wall(1,a,b,.97,2.22)
        sill(f,'Cargo jamb','fuselage',None)
        mid=1.545
        upper=self.wall(1,a+.011,b-.011,mid+.011,2.206)
        for i in range(2):
            glass=quad(upper,i*.5,(i+1)*.5,0,1)
            glazed('Cargo pane',glass,[(.168,.246),(.759,.246),(.759,.882),(.168,.882)],
                   'saffron','fuselage',top,r=.228,edge_steps=8,rings=7)
        sill(upper,'Upper lip','fuselage',top)
        sheet('Livery',lambda u,v:upper(u,v*.142,.004),'sole','fuselage',top,16,4)
        a0=upper(.529,.232,.006)
        rod('Lock base',a0,a0+Y*.024,.037,'steel','fuselage',top)
        rod('Lock',a0+Y*.024,a0+Y*.024-.123*F,.014,'slate','fuselage',top)
        a1=upper(.494,.12,-.049)
        rod('Release',a1,a1+.124*U,.022,'red','fuselage',top)
        foot=P((a+b)/2,.736,.949)
        k='lower_L'
        joint(k,foot,F,-rad(148),'cargo_aft','fuselage',motion=[(0,0),(.535,0),(1,1)])
        lower=self.wall(1,a+.011,b-.011,.982,mid-.008)
        sheet('Baggage hatch',lower,'white','fuselage',k)
        sheet('Livery',lambda u,v:lower(u,.861+v*.139,.004),'sole','fuselage',k,16,4)
        sheet('Step bed',lambda u,v:lower(u,v,-.032),'oat','fuselage',k)
        sill(lower,'Lower lip','fuselage',k)
        # Rotating a lip out of the recess raises each tread; stage after
        # the lower door has swung well clear of the cabin aperture.
        for i,h in enumerate((.098,.335)):
            o=foot+U*h-.192*Y+.137*F
            key='step_'+str(i)
            joint(key,o,F,rad(58),'cargo_aft','fuselage',k,motion=[(0,0),(.81,0),(1,1)])
            squash('Step',o+.082*U,.219,.013,.086,'alloy','fuselage',key)
            for t in span(.034,.144,6):
                rod('Tread',o+U*t-.203*F-.014*Y,o+U*t+.203*F-.014*Y,.0025,'slate','fuselage',key,6)
            for j in (-1,1):
                y=o+j*F*.238
                rod('Bracket',y,y+Y*(.101 if not i else .144),.009,'steel','fuselage',k)
                rod('Step pin',y-.022*F,y+.022*F,.008,'steel','fuselage',k)
                rod('Step cheek',y-j*.017*F,y+.068*U-j*F*.024,.006,'charcoal','fuselage',key)
        for j in [-1,1]:
            for hinge,ch,fn,r,t in [(q,top,upper,.983,2.222),(foot,k,lower,.017,.969)]:
                pivot=hinge+j*.442*F
                rod('Hatch pin',pivot-.083*F,pivot+.083*F,.009,'steel','fuselage')
                rod('Hatch stay',pivot,pivot+Vector((0,-.062,.006 if hinge==q else -.004)),.013,'slate','fuselage')
                rod('Hatch lug',pivot+j*.046*F,fn(.5-j*.396,r),.008,'silvergrey','fuselage',ch)
    def pilot(self,j,tag,a,b):
        fn=self.wall(j,a,b,.965,2.297)
        # The windscreen post also cuts off the forward corner of each door.
        def shape(u,v,o=0):
            forward=.498*max(0,(v-.704)/.296)
            return fn(forward+(1-forward)*u,v,o)
        # Share the exact diagonal with the frame.
        sheet('A post',lambda u,v:fn(.498*u*v,.704+.296*v),'saffron')
        s=self.p(a,j*.761,1.313)
        key='entry_'+tag
        joint(key,s,U,rad(-j*63),'cabin_doors','cockpit')
        leaf=quad(shape,.014,.986,.011,.982)
        sill(shape,'Crew door jamb','fuselage',None)
        glazed('Pilot window',leaf,[(.11,.647),(.916,.647),(.88,.953),(.119,.953)],
             'saffron','cockpit',key,r=.182,edge_steps=13,rings=12)
        sill(leaf,'Cabin lip','cockpit',key)
        for lo,hi,col in ((0,.371,'white'),(.371,.518,'sole')):
            sheet('Livery',lambda u,v:leaf(u,lo+(hi-lo)*v-.052*(1-u)*(hi*v+lo*(1-v))/.518,.004),
                col,'cockpit',key,20,12)
        a0=leaf(.806,.39,.012)
        rod('Latch boss',a0,a0+j*.024*Y,.039,'steel','cockpit',key)
        rod('Door lever',a0+j*.028*Y,a0+j*.028*Y+F*.139,.018,'silver','cockpit',key)
        for z in (1.108,1.708):
            o=s+U*(z-s.z)
            rod('Door pin',o-.069*U,o+.069*U,.01,'steel','cockpit')
            rod('Door bracket',o,o+F*.013-.11*j*Y,.012,'slate','fuselage')
            rod('Door tang',o+.044*U,leaf(.058,(z+.045-.965)/1.332),.009,'charcoal','cockpit',key)
        for x in (a+.183,b-.184):
            rail('Foot rail',[self.p(x,j*y,z) for y,z in [(.482,.899),(.666,.794),(.833,.591),(.934,.57)]],
                 .016,'steel','fuselage')
        squash('Cabin step',self.p((a+b)/2,j*.911,.573),.278,.079,.014,'sole','fuselage')
    def fuselage(self):
        p=self.p
        # Canopy crown spans the wing root. Through windows and separate
        # moving doors are bounded by bands of uninterrupted fuselage skin.
        # Forward cargo jamb aft of the full Fowler travel, including
        # intermediate flap positions. Keep the folding steps ahead of row 5.
        start,x1,x2,a,b=2.371,3.031,3.932,5.676,6.954
        for j,tag in SIDES:
            def front(s,v,o=0):
                return self.sk(j,s,-pi/2+v*(pi/2+self.level(s,1.929)),o)
            sheet('Keel',quad(front,start,x1,0,1),'saffron','fuselage',None,26,38)
            def front_band(u,v,low=False):
                s=start+(x1-start)*u
                lo=self.level(s,1.34+u*.072)
                hi=self.level(s,1.519+u*.063)
                return self.sk(j,s,-pi/2+(pi/2+lo)*v if low else lo+(hi-lo)*v,.006)
            sheet('Livery',front_band,'sole','fuselage',None,18,5)
            sheet('Livery',lambda u,v:front_band(u,v,True),'white','fuselage',None,18,14)
            def wscreen(u,v,o=0):
                s=start+(x1-start)*v
                angle=self.level(s,1.929)
                return self.sk(j,s,angle+(pi/2-angle)*u,o)
            glazed('Windscreen',wscreen,[(.211,.071),(.983,.084),(.979,.973),(.157,.925)],
                'saffron','windshield',r=.16,rings=17)
            sheet('Keel',lambda u,v:self.sk(j,x1+u*(b-x1),-pi/2+(pi/2+self.level(x1+u*(b-x1),.965))*v),
                  'white','fuselage',None,48,16)
            sheet('Crown',lambda u,v:self.sk(j,x1+u*(b-x1),pi/2+(self.level(x1+u*(b-x1),2.297)-pi/2)*v),
                  'saffron','fuselage',None,47,22)
            self.pilot(j,tag,x1,x2)
            for s0,s1 in [(x2,a),(a,b)]:
                if j==1 and s0==a:
                    self.cargo(a,a+1.25)
                    for lo,hi in [(.965,.97),(2.22,2.297)]:sheet('Sill rail',self.wall(j,a,a+1.25,lo,hi),'white' if lo<1 else 'saffron')
                    for z,h,col in [(.965,1.46,'white'),(1.46,1.65,'sole'),(1.65,2.297,'saffron')]:
                        sheet('Aft door post',self.wall(j,a+1.25,b,z,h),col,'fuselage',None,3,9)
                    continue
                for low,high,col in [(.965,1.46,'white'),(1.46,1.65,'sole')]:
                    sheet('Waist',self.wall(j,s0,s1,low,high),col)
                for i in range(2):
                    lo=s0+i*(s1-s0)/2
                    fn=self.wall(j,lo,lo+(s1-s0)/2,1.65,2.297)
                    glazed('Cabin light',fn,[(.22,.106),(.751,.106),(.751,.758),(.22,.758)],
                        'saffron','fuselage',r=.192,edge_steps=8,rings=6)
            sheet('Tail cone',quad(lambda s,t,o=0:self.sk(j,s,t,o),b,10.107,-pi/2,pi/2),'white','fuselage',None,52,48)
            def line(u,v,band=False):
                s=b+(10.107-b)*u
                w,low,high,n=self.dims(s)
                hi=self.level(s,1.65+.506*u)
                lo=self.level(s,1.46+.696*u)
                return self.sk(j,s,hi+(lo-hi)*v if band else hi+(pi/2-hi)*v,.005)
            sheet('Livery',line,'saffron','fuselage',None,47,21)
            sheet('Band',lambda u,v:line(u,v,True),'sole','fuselage',None,47,6)
            self.mark('KODIAK',lambda u,v:self.sk(j,7.115+1.201*(u if j==1 else 1-u),.146+.389*v,.012),'sole')
        self.bulk(10.107,'silvergrey')
        self.anchor.update(windshield=p(2.743,-.347,2.259),cockpit=p(3.48,-.736,1.921),fuselage=p(6.146,-.719,1.567))

    def gear(self):
        p=self.p
        for j,tag in SIDES:
            o=p(4.72,1.74*j,self.r)
            rows=[]
            for t in span(0,1,14):
                y=.462+1.091*t
                z=.973-.637*t+.044*sin(t*pi)
                q=p(4.72-.08*(1-t),y*j,z)
                rows.append((q+(.056-.019*t)*F,.253-.117*t))
            foil('Undercarriage spring',rows,-F,(0,j*.479,.878),'white','gear',tc=.294)
            rail('Brake hose',[q-F*(ch*.724) for q,ch in rows],.006,'slate','gear')
            oval('Root boot',p(4.708,.634*j,.908),(.393,.224,.124),'white','gear')
            rod('Inner spindle',o-.208*j*Y,o-.141*j*Y,.032,'steel','gear')
            rod('Brake pack',o-.179*j*Y,o-.151*j*Y,.102,'slate','gear',None,26)
            self.wheel('wheel_'+tag,o,self.r,.223,self.cycles)
        o=p(1.39,0,.256)
        axis=(p(1.247,0,1.138)-o).normalized()
        joint('fork',o,axis,rad(31),'steer','gear')
        rod('Oleo',o+axis*.48,o+axis*.911,.055,'steel','gear',None,26)
        rod('Plunger',o+axis*.347,o+axis*.506,.034,'silver','gear','fork',26)
        rod('Clamp',o+axis*.616,o+axis*.648,.07,'silvergrey','gear')
        foil('Leg fairing',[(o+axis*t+F*.018,.169+(t-.589)*2.434) for t in span(.589,.864,13)],-F,Y,'white','gear',tc=.253)
        for j,tag in SIDES:
            rod('Drag link',o+axis*.562,p(2.344,j*.223,.997),.018,'slate','gear')
            rail('Nose fork',[o+j*Y*w+axis*h for w,h in
                 [(.145,.001),(.139,.214),(.107,.279),(.077,.313),(.041,.322),(0,.328)]],
                 .024,'white','gear','fork')
            rod('Axle nut',o+j*.142*Y,o+j*.167*Y,.031,'steel','gear','fork')
            rod('Axle spindle',o+j*.11*Y,o+j*.145*Y,.019,'silvergrey','gear','fork')
        rod('Swivel',o+axis*.318,o+axis*.363,.052,'white','gear','fork')
        self.wheel('wheel_N',o,.256,.177,9,'fork')
        self.anchor['gear']=p(4.719,-1.741,.37)

    def interior(self):
        p=self.p
        # Flat floor, two seat rails each side. Five rows including crew, with
        # the left rear station vacant to leave the stairway and aisle free.
        for j,tag in SIDES:
            for h0,h1,col in [(1.046,1.483,'leather'),(1.483,1.621,'oat')]:
                sheet('Sidewall',lambda u,v:self.wall(j,3.964,5.648,h0,h1)(u,v,-.029),col)
            for s0,s1 in [(2.397,3.966),(3.966,7.041)]:
                sheet('Headliner',lambda u,v:self.sk(j,s0+(s1-s0)*u,1.053+v*.518,-.02),'oat','fuselage',None,26,8)
            for y in [.219,.438]:
                rod('Seat rail',p(3.341,y*j,.979),p(6.808,y*j,.979),.009,'silvergrey','cockpit',None,8)
            for index,s in enumerate([3.548,4.319,5.036,5.776,6.526]):
                if j==1 and index==3:continue
                q=p(s,j*.325,1.271)
                for t in (-1,1):
                    foot=q+Y*t*.113-.294*U
                    for v in (-1,1):
                        rod('Seat support',foot+v*.164*F,foot+v*.121*F+.233*U,
                            .021,'slate','cockpit',None,8)
                    rod('Arm rest',q+.229*t*Y-.162*F+.132*U,q+.229*t*Y+.078*F+.132*U,.023,'leather','cockpit')
                squash('Seat base',q,.202,.209,.066,'oat')
                squash('Backrest',q-F*.209+U*.269,.074,.196,.302,'leather',tilt=.158)
                squash('Head rest',q-F*.266+U*.618,.063,.124,.093,'oat',tilt=.158)
                for a,b in [(-.152,-.043),(.043,.152)]:
                    rod('Head restraint',q-F*.255+U*.523+Y*b,q-F*.26+U*.584+Y*b,.01,'steel','cockpit',None,8)
            q=p(3.122,j*.317,1.647)
            rod('Control column',q+F*.035,q-F*.19,.019,'slate','cockpit')
            rail('Yoke',[q-F*.181+Y*y+U*h for y,h in
               [(-.139,.081),(-.143,-.022),(-.111,-.054),(0,-.069),(.111,-.054),(.143,-.022),(.139,.081)]],
               .013,'sole','cockpit')
            for y in (-.093,.093):
                squash('Pedal',p(2.879,j*.327+y,1.151),.016,.054,.081,'steel',tilt=.214)
        squash('Floor',p(4.858,0,.952),2.352,.542,.027,'fabric')
        squash('Rear bulkhead',p(7.082,0,1.628),.04,.519,.61,'leather')
        squash('Panel base',p(2.881,0,1.731),.202,.639,.183,'charcoal')
        for w in (-.391,0,.391):self.garmin(3.104,w,1.764,.187,.134)
        squash('Pedestal',p(3.105,0,1.28),.321,.105,.285,'slate')
        for i,col in enumerate(['sole','blue','red']):
            q=p(3.21,(i-1)*.057,1.561)
            rod('Power lever',q,q+.084*U+.045*F,.01,'silver','cockpit')
            rod('Grip',q+.084*U+.045*F-.021*Y,q+.084*U+.045*F+.021*Y,.026,col,'cockpit')

    @lru_cache(maxsize=2048)
    def section_at(self,y):
        # The discontinuity in the leading edge is just outboard of the
        # flaps. The inner trailing edge and both flap rails remain straight.
        tooth=max(0,min(1,(y-4.28)/.012))
        f=max(0,y-4.28)/2.58
        tip=(max(0,y-6.54)/.32)**3
        le=3.791-.129*tooth+.235*f+.493*tip
        ch=1.70306+.129*tooth-.64*f-.493*tip
        return le,ch,2.53+math.tan(rad(3))*y,.157-.032*f-.104*tip,.032,rad(2.5-1.9*f)
    def rails(self,j,key,y,pivot,axis,travel):
        # The two distinct roller loci are derived from the parent transform;
        # guides stay fixed to the rear spar. Units are metres.
        w=axis*j
        hub=self.section(y,5.013,j,0)
        roof=self.section(y,4.929,j,-1)
        for i,(station,depth) in enumerate([(-.336,.265),(-.05,.193)]):
            pin=hub-F*station-U*depth
            knee=hub-.052*F-U*.142
            rod('Flap support',pin,knee,.009,'slate','wing',key)
            if not i:rod('Flap post',knee,hub-F*.049-.008*U,.011,'slate','wing',key)
            rod('Flap brace',pin,hub-F*(.242 if not i else .288),.007,'steel','wing',key)
            rod('Roller spindle',pin-.042*w,pin+.042*w,.006,'steel','wing',key,10)
            for sign in (-1,1):
                q=pin+w*sign*.031
                rod('Carriage roller',q-.006*w,q+.006*w,.011,'silvergrey','wing',key,14)
            def loc(t):return pivot+Matrix.Rotation(-rad(35*t),3,axis)@(pin-pivot)+travel*t
            def at(t,off):
                normal=w.cross(loc(t+.001)-loc(t-.001)).normalized()*j
                return loc(t)+.031*w+normal*off
            def plate(t,offset):
                a=at(t,offset)
                b=at(t,offset*2)
                return [a-.006*w,a+.006*w,b+.006*w,b-.006*w]
            # Same section along the rail, with a real gap between the lips.
            for side in (-1,1):
                delta=w*(side-1)*.031
                for edge in (-1,1):
                    strip('Guide cheek',[[v+delta for v in plate(t,.014*edge)] for t in span(-.368,1.245,20)],
                         'alloy','wing',None,True,True)
                for t in (-.369,1.246):
                    rod('Track end',at(t,-.026)+delta,at(t,.026)+delta,.006,'silvergrey','wing',None,8)
                anchor=roof+side*w*.067
                for t in [-.321,1.155]:
                    end=at(t,.022)+w*(side-1)*.031
                    u=end+w*.045*side
                    rod('Fixed brace',anchor,u,.009,'silvergrey','wing')
                    rod('Cross tie',u,end,.006,'steel','wing')
            rod('Strap',roof+.079*w,roof-.079*w,.014,'steel','wing')

    def wings(self):
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def cut(y):return 5.013-max(0,y-4.28)*.129
        def edge(y):return te(y)-.117
        for j,tag in SIDES:
            ys=span(.461,4.28,7)+span(4.28,4.292,2)[1:]+span(4.292,6.531,13)[1:]
            self.panel_strip('Wing',j,ys,le,lambda y:cut(y)-.021,'saffron',n=36)
            self.panel_strip('Wing root',j,span(.478,.888,7),lambda y:cut(y)-.021,te,'saffron',n=14)
            k='flap_'+tag
            axis=(self.section(4.26,5.013,j,0)-self.section(.902,5.013,j,0)).normalized()*j
            pivot=self.section(.902,5.013,j,0)
            joint(k,pivot,axis,-rad(35),'flaps','wing')
            travel=-F*.215-U*.118
            d.RIG[k]['travel']=travel
            self.panel_strip('Fowler flap',j,span(.902,4.251,7),5.024,te,'saffron',k,n=16)
            for y in (1.259,2.487,3.756):
                self.rails(j,k,y,pivot,axis,travel)
            # Differential roll, trailing tab only on the pilot's side.
            k='aileron_'+tag
            def axis_point(y):return self.section(y,cut(y),j,0)
            axis=(axis_point(6.52)-axis_point(4.297))*j
            joint(k,axis_point(4.297),axis,rad(28*j),'ailerons','wing',
                  motion=[(-1,-15/28 if j>0 else -1),(0,0),(1,1 if j>0 else 15/28)])
            for y in [4.421,5.343,6.392]:control_bearing(axis_point(y),axis,F,k,'wing',r=.006)
            def make(a,b,end):
                self.panel_strip('Aileron',j,span(a,b,7),lambda y:cut(y)+.025,end,'saffron',k,n=14)
            if j==1:
                make(4.297,4.531,te)
                make(4.531,5.238,lambda y:edge(y)-.01)
                make(5.238,6.509,te)
                def point(y):return self.section(y,edge(y),j,0)
                v=point(5.225)-point(4.542)
                joint('roll_tab',point(4.542),v,rad(30),'roll_trim','wing',k)
                self.panel_strip('Roll tab',j,span(4.542,5.225,12),lambda y:edge(y)+.009,
                          te,'white','roll_tab',n=10)
                for y in [4.641,5.106]:control_bearing(point(y),v,F,'roll_tab','wing',k,.0034)
            else:make(4.297,6.509,te)
            self.panel_strip('Curved tip',j,span(6.531,6.86,17),le,te,'saffron',part='wingtip',n=26)
            q=self.section(6.762,le(6.762)+.061,j,0)
            oval('Nav light',q,(.064,.044,.038),'red' if j==1 else 'green','wingtip')
            q=self.section(6.329,le(6.329)+.042,j,0)
            oval('Lens',q,(.061,.149,.044),'silver','wing')
            for y in [1.054,4.115]:
                q=self.section(y,4.24,j,1)
                rod('Fuel cap',q-U*.009,q+.007*U,.048,'steel','wing',None,24)
            # Long diagonal single strut. Aerodynamic section with a narrow
            # mounting boss at the wing and a separate fuselage cuff.
            a=self.p(4.628,.621*j,1.027)
            b=self.section(3.16,4.231,j,-1)
            foil('Lift strut',[(a.lerp(b,t),.18-.051*t) for t in span(0,1,9)],-F,(0,-.519*j,.851),'white','wing',tc=.294)
            for k in [a,b]:
                oval('Cuff',k,(.144,.079,.064),'white','wing')
                nut(k+.142*F,F,.013,'steel','wing')
            for y in (1.154,2.018,3.166,4.238,4.808,5.635,6.468):
                rail('Rib seam',[self.section(y,s,j,1,.0004) for s in span(le(y)+.017,cut(y)-.031,15)],.0011,'steel','wing')
        self.anchor.update(wing=self.p(4.284,-3.069,2.896),wingtip=self.p(4.337,-6.647,2.914))

    def tail(self):
        p=self.p
        o=p(9.68,0,2.14)
        joint('elevator',o,Y,rad(30),'elevators','hstab',motion=[(-1,-22/30),(0,0),(1,1)])
        for j,tag in SIDES:
            def stab(y):
                lead=9.078+.034*(y/3.095)**2
                chord=9.667-lead
                return p(lead+chord/4,j*y,2.14),chord
            foil('Stabilizer',[stab(y) for y in span(.068,2.697,8)],-F,U,'saffron','hstab',tc=.157)
            # Fixed short nose of the balance cut-out carries the tip fence.
            foil('Outer stab',[(p(9.15,j*y,2.14),.109) for y in (2.689,3.071)],-F,U,'saffron','hstab',tc=.31)
            def flap(a,b,end):
                ch=end-9.694
                foil('Elevator',[(o+Y*j*y-F*(.014+.25*ch),ch) for y in span(a,b,3)],-F,U,'saffron','hstab','elevator',tc=.143)
            flap(.318,.924,10.106)
            flap(.924,2.08,9.972)
            flap(2.08,2.698,10.106)
            key='tab_'+tag
            pivot=p(9.982,j*.938,2.14)
            joint(key,pivot,Y,rad(15),'trim','hstab','elevator',motion=[(-1,-12/15),(0,0),(1,1)])
            foil('Elevator tab',[(p(10.02,y*j,2.14),.115) for y in span(.938,2.065,3)],-F,U,'white','hstab',key,tc=.094)
            for y in (1.021,1.942):control_bearing(p(9.982,j*y,2.14),Y,F,key,'hstab','elevator',.003)
            for y in (.427,1.47,2.623):control_bearing(o+Y*j*y,Y,F,'elevator','hstab')
            foil('Outboard balance',[(p(9.457,y*j,2.14),.865) for y in span(2.709,3.029,10)],-F,U,'saffron','hstab','elevator',tc=.081)
            foil('End plate',[(p(s,j*3.066,z),ch) for s,z,ch in
                  [(9.337,2.102,.623),(9.337,2.139,.613),(9.44,2.24,.482),
                   (9.617,2.396,.286),(9.648,2.416,.232)]],-F,Y,'saffron','hstab',tc=.092)
        def line(z):return 9.429+.243*(z-2.264)
        pivot=p(line(2.393),0,2.393)
        axis=U-.243*F
        joint('rudder',pivot,axis,rad(26),'rudder','vstab')
        for k in (None,'rudder'):
            def section(z):
                a=8.275+.606*(z-2.857)-1.971*max(0,(2.854-z)/.511)**2
                b=line(z)
                return (b+.013,9.897+.191*(z-2.393)) if k else (a,b-.014)
            def at(z,u,j,offset=0):
                a,b=section(z)
                ch=b-a
                return p(a+u*ch,j*(min(.131,ch*d.naca(u,.133 if k else .163))+offset),z)
            def row(z):
                return [at(z,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,56)[:-1]]
            strip('Rudder' if k else 'Fin',[row(z) for z in span(2.393 if k else 2.341,4.48,36 if not k else 8)],
                   'saffron','vstab',k,True,True)
        for z in (2.57,3.538,4.294):
            control_bearing(p(line(z),0,z),axis,F,'rudder','vstab',r=.006)
        self.anchor.update(hstab=p(9.483,-1.381,2.198),vstab=p(9.276,-.058,3.588))

def build(stage):
    g=Kodiak(stage)
    g.tone()
    g.turbine()
    g.fuselage()
    g.interior()
    g.gear()
    g.wings()
    g.tail()
    g.finish_aircraft('kodiak100','Daher Kodiak 100 / PT6A-34',takeoffFlaps=20/35,propellerBlades=4,betaProp=True)
