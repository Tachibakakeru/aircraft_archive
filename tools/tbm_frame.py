"""TBM 910 and 960 (TBM700 N). PIM 1.2/7.2/7.3/7.4/7.5 and
EASA.A.010 issue 22. Coordinates measured from the spinner in metres.
The landing gear has two covers per leg, including the scalloped cuff
on the outside of each main wheel. Kinematics fitted to photographs.
"""
from turbine_single import *

class TBM(Turbine):
    L,span,area=10.736,12.833,18.
    r=.2286
    cycles=5
    labels=dict(Turbine.labels,
        cabin_doors=('客艙門與折梯','Cabin door and stairs','客室扉と折り畳み階段'),
        crew_door=('駕駛艙門與踏板','Pilot door and step','操縦席扉とステップ'),
        cargo_fwd=('前行李艙','Forward baggage','前部手荷物室'),
        ailerons=('副翼與擾流板','Ailerons and spoilers','補助翼とスポイラー'),
        roll_trim=('副翼配平片','Aileron trim','補助翼トリム'),
        engine_access=('引擎側罩','Engine cowls','エンジン側面カウル'))
    signed=(*Turbine.signed,'roll_trim')
    body=[(.689,.249,1.205,1.715,2.1),(.779,.312,1.084,1.741,2.2),
          (.963,.406,.937,1.772,2.26),(1.301,.448,.901,1.804,2.4),
          (1.517,.461,.889,1.826,2.44),(1.966,.509,.878,1.865,2.48),
          (2.453,.545,.87,1.898,2.48),(2.935,.588,.861,1.945,2.43),
          (3.299,.638,.859,2.181,2.39),(3.694,.688,.86,2.375,2.41),
          (4.039,.716,.864,2.427,2.46),(4.532,.725,.862,2.435,2.52),
          (5.561,.727,.856,2.435,2.52),(6.411,.72,.909,2.437,2.477),
          (6.914,.673,1.039,2.441,2.335),(7.533,.58,1.202,2.449,2.239),
          (8.079,.478,1.353,2.456,2.138),(8.991,.326,1.599,2.463,2.094),
          (9.713,.213,1.837,2.451,2.022),(10.268,.128,2.019,2.346,2),
          (10.6,.058,2.127,2.239,2),(10.736,.009,2.174,2.192,2)]
    def paint(self):
        self.metals()
        for mat,rgb in dict(midnight=(.014,.035,.054),rapids=(.108,.343,.741),
                 garnet=(.576,.007,.017),stone=(.433,.476,.516),navy=(.026,.046,.093),
                 obsidian=(.019,.026,.038),bluegrey=(.063,.099,.149)).items():
            d.M[mat]=c.material(mat,rgb,.437)
        self.upper,self.lower,self.line,self.boot=(
            ('midnight','bluegrey','rapids','navy') if self.digital else
            ('pearl','garnet','garnet','slate'))
    def nose(self):
        p=self.p
        self.hartzell(.582,1.462,1.1555,5,.218,19.5,
                       86.1 if self.digital else 85,-9.3 if self.digital else -9,
                       spinner='graphite' if self.digital else 'silver',new_blade=self.digital)
        self.bulk(.711,'slate','engine')
        self.turbine_core(.784,1.498,1.547,.601)
        mesh('Firewall',[self.sk(j,2.451,t,-.003) for j in (1,-1)
              for t in span(self.vert(2.451,1.266),pi/2,32)[::j]], [tuple(range(66))],'alloy','engine')
        if self.digital:
            # EPECS wiring and harness behind the reduction case.
            squash('EPECS',p(2.024,.275,1.511),.149,.052,.087,'alloy','engine')
            for z in (1.47,1.522,1.568):
                rail('Harness',[p(s,y,z+(s-2)*.136) for s,y in [(1.527,.272),(1.988,.336),(2.27,.336),(2.442,.273)]],
                     .008,'jet','engine')
        else:
            rod('Governor',p(.866,.155,1.719),p(1.049,.155,1.719),.051,'alloy','engine')
            rail('Governor line',[p(.952,.171,1.718),p(1.312,.293,1.536),p(2.421,.289,1.442)],.011,'steel','engine')
        for j,tag in SIDES:
            def pipe(t,f=1):
                mid=p(.899+.443*t,j*(.241+.333*sin(t*1.82)),1.45+.017*t)
                return [mid+(U*.086*cos(a)+(j*Y*sin(t*1.52)+F*cos(t*1.52))*.118*sin(a))*f
                        for a in span(0,tau,27)[:-1]]
            strip('Stack',[pipe(t) for t in span(0,1,22)]+[pipe(1,.881)],'steel','engine',None,True)
            strip('Outlet',[pipe(t,.881) for t in span(1,.583,7)],'jet','engine',None,True,True)
            for s1,s2 in [(.689,1.412),(1.412,2.448)]:
                def shell(u,v,o=0):
                    s=s1+u*(s2-s1)
                    lo=-pi/2 if s1<1 else self.vert(s,self.belly(s,.192))
                    return self.sk(j,s,lo+(pi/2-lo)*v,o)
                if s1<1:sheet('Forward case',shell,self.upper,'engine',None,21,34)
                else:
                    # Split at the dorsal hinge. Leave the exhaust clear.
                    def wrap(u,v,o=0):
                        s=s1+(s2-s1)*u
                        t=self.vert(s,1.233)+v*(1.362-self.vert(s,1.233))
                        return self.sk(j,s,t,o)
                    def apron(u,v):
                        s=s1+(s2-s1)*u
                        lo=self.vert(s,self.belly(s,.192))
                        return self.sk(j,s,lo+v*(self.vert(s,1.233)-lo))
                    sheet('Sump',apron,self.boot,'engine',None,18,14)
                    sheet('Hood spine',lambda u,v:self.sk(j,s1+(s2-s1)*u,1.362+v*(pi/2-1.362)),
                           self.upper,'engine',None,18,8)
                    key='bonnet_'+tag
                    pivot=wrap(0,1,.035)
                    axis=pivot-wrap(1,1,.035)
                    joint(key,pivot,axis,rad(104*j),'engine_access','engine')
                    f=quad(wrap,.011,.989,.017,.949)
                    sheet('Engine cover',f,self.upper,'engine',key,18,19)
                    sill(f,'Hood edge','engine',key)
                    for t in [.24,.831]:
                        a=pivot-axis*t
                        rod('Cowl pin',a-F*.064,a+F*.064,.012,'steel','engine')
                        rod('Cowl ear',a,f(t,.979),.009,'alloy','engine',key)
                        rod('Latch',f(t-.047,.074,.009),f(t+.047,.074,.009),.009,'steel','engine',key)
            rod('Brace',p(2.451,.34*j,1.272),p(1.379,.25*j,1.373),.019,'steel','engine')
        def ring(s,z,w,h):
            return [p(s,w*cos(t),z+h*sin(t)) for t in span(0,tau,35)[:-1]]
        strip('Intake',[ring(*x) for x in [(1.461,1.03,.211,.126),(.938,1.023,.314,.128),
                (.739,1.047,.288,.135),(.714,1.047,.265,.117)]],self.boot,'engine',None,True)
        strip('Induction',[ring(.714,1.047,.265,.117),ring(.99,1.063,.224,.098)],'sole','engine',None,True,True)
        self.anchor['engine']=p(1.748,-.501,1.507)
    def front_gear(self):
        p=self.p
        self.nosewell(1.412,2.846,.192,.832,1.247)
        o=p(1.606,0,.177)
        a=p(1.731,0,1.068)
        # Positive caster, strut in the aft-running well. No twist.
        joint('leg_N',a,Y,rad(96.35),'gear','gear',motion=[(0,0),(.028,0),(.709,1),(1,1)])
        rod('Trunnion',a-Y*.228,a+Y*.228,.031,'steel','gear')
        def q(t):return a.lerp(o,t)
        rod('Cylinder',a,q(.526),.038,'alloy','gear','leg_N')
        rod('Seal',q(.503),q(.551),.042,'steel','gear','leg_N')
        rod('Ram',q(.54),q(.687),.021,'silver','gear','leg_N')
        rod('Shimmy damper',q(.543)-F*.047-Y*.067,q(.543)-F*.047+Y*.067,.013,'alloy','gear','leg_N')
        rail('Torque link',[q(.51),q(.593)-F*.071,q(.657)],.011,'pearl','gear','leg_N')
        joint('fork',a,o-a,rad(20),'steer','gear','leg_N')
        rod('Kingpin',q(.684),q(.74),.029,'pearl','gear','fork')
        for j,tag in SIDES:
            rail('Nose fork',[q(.723),q(.759)+Y*j*.094,q(.845)+Y*j*.113,o+Y*j*.113],
                 .018,'pearl','gear','fork')
            rod('Axle spindle',o+Y*j*.069,o+Y*j*.127,.021,'steel','gear','fork')
        self.wheel('wheel_N',o,.177,.127,self.cycles,'fork')

    @lru_cache(maxsize=8192)
    def section_at(self,y):
        # The winglet tip adds a small amount of projected span.
        t=max(0,(y-.744)/5.411)
        return (3.742+.139*t,1.733-0.6822546496*t,
                1.028+.0913*y,.187-.079*t,.021-.009*t,rad(1.721-2.801*t))

    def main(self,j,tag):
        p=self.p
        x=4.52
        o=p(x,j*1.937,self.r)
        a=p(x,j*1.989,1.173)
        key='leg_'+tag
        turn=Matrix.Rotation(-j*rad(84),3,F)
        joint(key,a,F,rad(-84*j),'gear','gear',motion=[(0,0),(.027,0),(.985,1),(1,1)])
        ctr=a+turn@(o-a)
        def centre(t):return a.lerp(o,t)-Y*j*min(.126,.172*t)
        rod('Trunnion',a-F*.158,a+F*.158,.031,'steel','gear')
        rod('Cylinder',a,centre(.551),.035,'pearl','gear',key,19)
        rod('Seal',centre(.531),centre(.56),.038,'alloy','gear',key)
        rod('Ram',centre(.551),centre(1),.022,'silver','gear',key)
        rail('Torque link',[centre(.52),centre(.648)-F*.105,centre(.785)],.014,'slate','gear',key)
        rail('Brake hose',[centre(t)+F*h for t,h in
             [(.053,.036),(.515,.04),(.668,.082),(.768,.034),(.98,.026)]],.007,'jet','gear',key)
        rod('Stub axle',o-j*Y*.075,o-j*Y*.151,.021,'steel','gear',key)
        self.wheel('wheel_'+tag,o,self.r,.1397,self.cycles,key)
        # Door shape taken in retracted coordinates. The aft and forward
        # corners are relieved around the tyre before transforming back.
        def width(y):
            return c.profile([(.743,.143),(.816,.208),(1.01,.271),(1.112,.263),
                  (1.269,.212),(1.366,.161),(1.601,.15),(1.896,.171),
                  (2.104,.221),(2.236,.204)],y)[0]
        def lower(y,u):return self.section(y,x+width(y)*u,j,-1)
        def roof(y,u):return self.section(y,x+width(y)*u,j,1,-.007)
        vs=dense(.743,2.236,[(v,) for v in (.816,1.01,1.112,1.269,1.366,1.601,1.896,2.104)],41)
        for sign,s in [(-1,4.239),(1,4.801)]:
            strip('Well lip',[[lower(y,sign),roof(y,sign)] for y in vs],'slate','gear')
            strip('Belly',[[self.section(y,q,j,-1) for q in span(s,x+sign*width(y),9)]
                  for y in vs],self.boot,'wing')
        for y in [.743,2.236]:
            strip('Well end',[[lower(y,u),roof(y,u)] for u in span(-1,1,17)],'slate','gear')
        strip('Arch roof',[[roof(y,u) for u in span(-1,1,15)] for y in vs],'jet','gear')
        for m,n in [(0,.743),(2.236,2.39)]:
            strip('Belly',[[self.section(y,q,j,-1) for q in span(4.239,4.801,16)]
                  for y in span(m,n,5)],self.boot,'wing')
        def stow(y,u,z):return a+turn.transposed()@(lower(y,u)+z*U-a)
        # The outer leaf pivots at the edge. The lower cover moves
        # with the oleo as the weight comes off the wheels.
        cuff='cover_'+tag
        slide(cuff,'gear','gear',-.143*U,key,[(0,0),(.152,0),(.572,1),(1,1)])
        strip('Wheel shield',[[stow(y,u,h)+.143*U for h in (-.003,.004)
               for u in span(-.968,.968,13)[::1 if h<0 else -1]]
               for y in span(.759,1.319,27)],'pearl','gear',cuff,True,True)
        for u in [-.644,.644]:
            rail('Slide rail',[stow(y,u,.011)+.143*U for y in [1.044,1.158,1.289]],.007,'slate','gear',cuff)
        rod('Cuff strap',centre(.637),stow(1.348,0,.042),.012,'steel','gear',key)
        leaf='outer_'+tag
        pin=lower(2.236,0)-U*.027
        joint(leaf,pin,F,rad(91*j),'gear','gear',
                motion=[(0,1),(.37,.998),(.755,.94),(.859,.71),(.953,.464),(.99,.2),(1,0)])
        strip('Shin fairing',[[lower(y,u)+U*h for h in (-.003,.004)
               for u in span(-.944,.944,11)[::1 if h<0 else -1]]
               for y in span(1.333,2.205,24)],'pearl','gear',leaf,True,True)
        for u in (-.496,.496):
            v=pin+u*.207*F
            rod('Cowl pin',v-.036*F,v+.036*F,.009,'steel','gear')
            rod('Cowl ear',v,lower(2.193,-u),.009,'alloy','gear',leaf)
        if j>0:self.anchor['gear']=o
    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def cut(y):return te(y)-.425+.0301*y
        for j,tag in SIDES:
            self.main(j,tag)
            ys=sorted(set(span(0,2.39,16)+[.744]))
            self.panel_strip('Spar',j,ys,le,4.239,'pearl',n=24)
            self.panel_strip('Rear spar',j,ys,4.801,lambda y:cut(y)-.008,'pearl',n=8)
            strip('Wing crown',[[self.section(y,q,j,1) for q in span(4.239,4.801,13)]
                        for y in ys],'pearl','wing')
            self.panel_strip('Root',j,[0,.424,.741],lambda y:cut(y)-.008,te,self.boot)
            # A lined well ahead of the flap replaces the upper skin.
            back=lambda y:cut(y)-.008
            fore=lambda y:back(y)-.208
            for a,b,slot in [(2.39,3.345,False),(3.345,4.723,True),(4.723,6.155,False)]:
                ys=span(a,b,14)
                self.panel_strip('Outer wing',j,ys,le,fore if slot else back,'pearl',n=24)
                if slot:self.panel_strip('Spoiler floor',j,ys,fore,back,'slate',top=-.62,n=7)
            sk='spoiler_'+tag
            def railpt(y,f,z=0):
                return self.section(y,fore(y)+.208*f,j,1,z)
            axis=(railpt(4.723,.067)-railpt(3.345,.067))*j
            joint(sk,railpt(3.345,.067),axis,rad(58),'ailerons','wing',
                motion=[(-1,0 if j>0 else 1),(0,0),(1,1 if j>0 else 0)])
            strip('Spoiler',[[railpt(y,t,z) for z in (-.009,0)
                   for t in span(.104,.973,7)[::1 if z<0 else -1]]
                   for y in span(3.358,4.71,17)],'pearl','wing',sk,True,True)
            for y in (3.44,3.778,4.134,4.607):
                control_bearing(railpt(y,.034),axis,F,sk,'wing',r=.004)
                rail('Actuator',[railpt(y,.13,-.037),railpt(y,.507,-.029),
                        railpt(y,.78,-.045)],.009,'alloy','wing')
                rod('Spoiler rib',railpt(y,.147,-.011),railpt(y,.857,-.011),.006,'steel','wing',sk)
            def hinge(y):return self.section(y,cut(y)+.044,j,-1,-.043)
            a,b=.758,4.737
            key='flap_'+tag
            o=hinge(a)
            axis=(hinge(b)-o)*j
            joint(key,o,axis,rad(-34),'flaps','wing')
            self.panel_strip('Flap',j,span(a,b,29),lambda y:cut(y)+.014,te,'pearl',key,n=15)
            for y in [1.012,2.663,4.459]:
                tip=o.lerp(hinge(b),(y-a)/(b-a))
                control_bearing(tip,axis,F,key,'wing')
                # Two fairing halves skew with the hinge line in plan.
                def track(u):
                    r=.047*math.sqrt(max(.005,1-((u+.027)/.239)**2))
                    return [tip-F*u+U*(.086*max(0,-u)+r*.78*sin(t))+r*cos(t)*Y
                             for t in span(0,tau,14)[:-1]]
                strip('Track fairing',[track(u) for u in span(-.265,-.023,12)],'stone','wing',None,True,True)
                strip('Aft fairing',[track(u) for u in span(.019,.211,12)],'pearl','wing',key,True,True)
                rail('Flap drive',[tip+.026*F,tip+.163*F+.014*U,tip+.19*F+.063*U],.01,'steel','wing')
                rail('Flap link',[tip-.026*F,tip-.068*F+.02*U,tip-.121*F+.095*U],.009,'steel','wing',key)
            a,b=4.764,6.13
            def pt(y):return self.section(y,cut(y),j,0)
            axis=j*(pt(b)-pt(a))
            key='aileron_'+tag
            joint(key,pt(a),axis,rad(15*j),'ailerons','wing',motion=[
                    (-1,-20/15 if j>0 else -1),(0,0),(1,1 if j>0 else 20/15)])
            for y in (4.884,5.961):control_bearing(pt(y),axis,F,key,'wing')
            def trailing(y):return te(y)-.079
            if j>0:
                for start,end,trim in [(a,4.916,False),(4.916,5.513,True),(5.513,b,False)]:
                    self.panel_strip('Aileron',j,span(start,end,6),
                             lambda y:cut(y)+.013,trailing if trim else te,'pearl',key,n=13)
                def pin(y):return self.section(y,trailing(y)+.006,j,0)
                ax=pin(5.513)-pin(4.916)
                joint('roll_tab',pin(4.916),ax,rad(14),'roll_trim','wing',key)
                self.panel_strip('Roll tab',j,span(4.929,5.5,7),
                     lambda y:trailing(y)+.012,te,'stone','roll_tab',n=8)
                for y in [4.984,5.42]:control_bearing(pin(y),ax,F,'roll_tab','wing',key,.0035)
            else:
                self.panel_strip('Aileron',j,span(a,b,14),lambda y:cut(y)+.013,te,'pearl',key,n=14)
            self.tip(j)
            for face in (-1,1):
                sheet('Boot',lambda u,v:self.section(.647+5.32*u,le(.647+5.32*u)+v*.116,j,face,face*.004),
                      'jet','wing',None,32,16)
            cap=self.section(2.898,4.17,j,1)
            rod('Fuel cap',cap-.014*U,cap+.006*U,.044,'alloy','wing')
            if j>0:
                o=self.section(4.568,le(4.568)-.033,j,0)-.038*U
                oval('Weather radar',o,(.353,.193,.174),'sole','wing')
                for side in (-1,1):
                    lamp=self.section(2.96+.076*side,le(2.96)-.019,j,0)
                    rod('Lamp bezel',lamp-.083*F,lamp,.067,'slate','wing')
                    rod('Lamp',lamp,lamp+.01*F,.054,'cream','wing')
        self.anchor.update(wing=self.section(3.153,4.289,-1,1),wingtip=p(4.578,-6.378,1.976))

    def tip(self,j):
        # Elliptical blend into a swept, almost upright winglet.
        c0=self.section_at(6.155)[1]
        def sec(t,u,side):
            chord=c0+(.32-c0)*t
            y=6.155+.23265*(1-(1-t)**3.51)
            h=1.028+.0913*6.155+.611*t**1.61
            a=math.atan2(.984*t**.61,.828*(1-t)**2.51)
            dz=chord*d.naca(u,.11)*side
            return self.p(3.881+.955*t+u*chord,
                j*(y-dz*sin(a)),h+dz*cos(a)+chord*(.26-u)*rad(-1.08)*(1-t)+.012*sin(u*pi))
        strip('Winglet',[[sec(t,.5-.5*cos(u),1 if u<pi else -1) for u in span(0,tau,33)[:-1]]
              for t in span(0,1,24)],self.upper,'wingtip',None,True,True)
        for side in (-1,1):
            for col,v in [(self.line,.026),(self.boot,.102)]:
                sheet('Tip stripe',lambda u,t:sec(.56+v+.24*u+t*.049,u,side)-
                     j*Y*side*.003,col,'wingtip',None,21,3)
        a=sec(.114,.069,1)
        oval('Position lamp',a,(.086,.026,.022),'red' if j>0 else 'green','wingtip')

    def forward_hold(self):
        p=self.p
        for j,tag in SIDES:
            def panel(u,v,o=0):
                s=2.455+.492*u
                return self.sk(j,s,v,o)
            def bottom(u,v):
                s=2.455+.492*u
                low=self.vert(s,self.belly(s,.192)) if s<2.846 else -pi/2
                return self.sk(j,s,low+v*(-.354-low))
            for a,b in [(0,.7947),(.795,1)]:
                sheet('Keel',lambda u,v:bottom(a+u*(b-a),v),self.boot,'fuselage',None,9,16)
            sheet('Crown',quad(panel,0,1,.59,pi/2),self.upper,'fuselage',None,11,16)
            body=quad(panel,0,1,-.354,.59)
            if j<0:
                sheet('Cheek',body,self.upper)
                continue
            sill(body,'Forward compartment','fuselage',None)
            q=p(2.709,.553,1.712)
            key='front_hatch'
            joint(key,q,F,rad(106),'cargo_fwd','fuselage')
            skin=quad(body,.025,.977,.026,.954)
            sheet('Baggage hatch',skin,self.upper,'fuselage',key,12,15)
            sill(skin,'Hatch seal','fuselage',key)
            sheet('Liner',lambda u,v:skin(u,v,-.026),'stone','fuselage',key)
            for a in (-.157,.157):
                nut(skin(.5+2*a,.109,.003),Y,.014,'silver','fuselage',key)
            self.box(2.464,2.948,-.138,.36,1.272,1.698)
        self.bulk(2.95,'ink')
    def box(self,a,b,y1,y2,z1,z2):
        # Open at the outboard face.
        p=self.p
        def row(s):
            return [p(s,y2,z1),p(s,y1,z1),p(s,y1,z2),p(s,y2,z2)]
        strip('Baggage trunk',[row(a),row(b)],'carbon','fuselage')
        for s in (a,b):mesh('Partition',row(s),[(0,1,2,3)],'suede','fuselage')

    def line_z(self,s):
        # Stay below the hatch cut-outs and the rising pilot door sill.
        mid=1.275+.833*(s-3.3)/7 if self.digital else 1.152+1.023*(s-3.3)/7
        return min(mid,1.071+.156*(s-2.947)) if s>2.947 else 1.071-.038*(2.947-s)
    def stripe(self,j,a,b,key=None):
        # Registration and colours are independent of the pressure shell.
        def pts(u,v,k):
            s=a+(b-a)*u
            t=(s-3.3)/7
            z0=self.line_z(s)
            z=min(z0,self.dims(s)[2]-.04)
            n=max(.022,min(1,.195*(s-1.518),4.64-4.5*t))
            z+=n*v
            return self.sk(j,s,self.vert(s,z),.007+.002*k)
        if a>4.24 and b<6.806:
            def paint(u,v):
                s=a+u*(b-a)
                z0=self.line_z(s)-.014
                lo=self.vert(s,1.19) if key else -pi/2
                return self.sk(j,s,lo+(self.vert(s,z0)-lo)*v,.004)
            sheet('Apron',paint,self.lower,'fuselage',key,15,17)
        for k,(lo,hi,col) in enumerate([(-.097,-.028,self.boot),(-.018,.061,self.line),(.062,.078,'stone')]):
            sheet('Livery',lambda u,v:pts(u,lo+v*(hi-lo),k),col,'fuselage',key,15,3)

    def cockpit(self):
        p=self.p
        for j,tag in SIDES:
            for a,b in [(1.55,2.449),(2.458,2.945),(2.956,3.395)]:
                self.stripe(j,a,b)
            def radius(s):return self.vert(s,1.883)
            def fore(u,v,o=0):
                s=2.951+.437*u
                return self.sk(j,s,-pi/2+(pi/2+radius(s))*v,o)
            sheet('Keel',fore,self.upper,'fuselage',None,13,21)
            # Windshield side post sweeps back. Side glazing belongs to
            # the hinged pilot door, not to the stationary roof panel.
            def screen(u,v,o=0):
                s=2.951+u*(.437+.411*v)
                return self.sk(j,s,radius(s)+(pi/2-radius(s))*v,o)
            glazed('Windscreen',screen,[(.05,.15),(.923,.097),(.97,.973),(.035,.975)],
                self.upper,r=.154,edge_steps=10)
            def post(z):return 3.388+.411*z
            def upper(u,v,o=0):
                s=post(v)+(4.248-post(v))*u
                return self.sk(j,s,radius(s)+(pi/2-radius(s))*v,o)
            sheet('Crown',quad(upper,0,1,.557,1),self.upper,'fuselage',None,12,17)
            def low(u,v,o=0):
                s=3.388+u*.86
                return self.sk(j,s,self.vert(s,1.277+.178*u+(.606-.178*u)*v),o)
            def sole(u,v):
                s=3.388+u*.86
                return self.sk(j,s,-pi/2+v*(pi/2+self.vert(s,1.277+.178*u)))
            sheet('Keel',sole,self.boot,'fuselage',None,14,17)
            f=quad(upper,0,1,0,.557)
            corners=[(.073,.028),(.886,.091),(.899,.934),(.237,.939)]
            if j<0:
                sheet('Side sill',low,self.upper)
                glazed('Pilot R',f,corners,self.upper,r=.152,edge_steps=10,rings=9)
                self.stripe(j,3.399,4.246)
                continue
            sill(low,'Door jamb','fuselage',None)
            sill(f,'Window jamb','fuselage',None)
            def bottom(u,v,o=0):
                return low(.018+u*.964,.028+v*.966,o)
            def glass(u,v,o=0):
                return f(.049+u*.932,.041+v*.928,o)
            # Forward hinge axis ahead of the left wing.
            key='pilot_L'
            pin=p(3.378,.745,1.419)
            joint(key,pin,U,rad(-104),'crew_door','fuselage',motion=[(0,0),(.55,1),(1,1)])
            sheet('Pilot lower',bottom,self.upper,'fuselage',key,14,15)
            sheet('Door lining',lambda u,v:bottom(u,v,-.041),'suede','fuselage',key)
            sill(bottom,'Door seal','fuselage',key)
            glazed('Pilot L',glass,corners,self.upper,'windshield',key,r=.152,edge_steps=10,rings=9)
            sill(glass,'Window seal','fuselage',key)
            self.stripe(j,3.412,4.225)
            rod('Lever',bottom(.711,.754,.015),bottom(.877,.754,.015),.014,'silver','fuselage',key)
            for v in (.269,.861):
                q=p(3.378,.745,1.277+.606*v)
                rod('Hatch pin',q-.036*U,q+.036*U,.012,'steel','fuselage')
                rod('Hatch lug',q,bottom(.054,v,.014),.011,'stone','fuselage',key)
                rod('Hinge foot',q+.037*U,q+.037*U+.024*F-.189*Y,.01,'alloy','fuselage')
            o=p(3.635,.51,1.46)
            slide('sill_step','crew_door','fuselage',.192*Y,None,
                    [(0,0),(.56,0),(.69,1),(1,1)])
            rod('Step pin',o-.098*F,o+.098*F,.012,'steel','fuselage','sill_step')
            for k in (-1,1):
                shoe=o+k*.091*F
                rod('Step slide',shoe,shoe-.242*Y,.009,'steel','fuselage','sill_step')
                def collar(dy,r):
                    return [shoe-Y*dy+r*(cos(t)*U+sin(t)*F) for t in span(0,tau,16)[:-1]]
                strip('Step guide',[collar(dy,r) for dy,r in [(.25,.011),(.041,.011),
                      (.041,.017),(.25,.017),(.25,.011)]],'slate','fuselage',None,True)
                rod('Step foot',shoe-.063*Y-.014*U,shoe-.063*Y-.333*U,.013,'alloy','fuselage')
            joint('pilot_step',o,F,rad(-138),'crew_door','fuselage','sill_step',
                  motion=[(0,0),(.705,0),(1,1)])
            for k in (-1,1):
                v=o+k*.061*F
                rod('Post',v,v+.376*U,.013,'alloy','fuselage','pilot_step')
            rod('Lower step',o+.367*U-.074*F,o+.367*U+.074*F,.021,'steel','fuselage','pilot_step')
        self.club(1.131,[(4.039,1),(4.774,-1),(6.41,1)],.276,.194,3.495,(3.247,6.755))
        if self.digital:
            for j in (-1,1):
                a=p(3.637,j*.137,1.764)
                squash('GTC',a,.054,.108,.079,'jet')
                squash('Touch screen',a-.047*F,.019,.092,.063,'cobalt')
            squash('Autoland',p(3.714,0,2.301),.046,.051,.027,'scarlet')
        else:
            for j in (-1,1):
                for i in range(8):
                    nut(p(3.521,j*.472,1.947+.019*i),F,.007,'steel','cockpit')
            for i in range(3):
                for j in range(6):nut(p(3.665+i*.023,(j-2.5)*.024,1.793),U,.008,'stone','cockpit')
        self.anchor.update(windshield=p(3.385,-.324,2.125),cockpit=p(3.718,-.661,1.98))

    def cabin(self):
        p=self.p
        for j,tag in SIDES:
            for i,(a,b) in enumerate([(4.251,4.895),(4.895,5.551),(5.551,6.805)]):
                exit=j<0 and i==0
                door=j>0 and i==2
                lo=1.159 if door else (1.518 if exit else 1.797)
                hi=2.299 if door else 2.261
                def shell(u,v,o=0):
                    return self.sk(j,a+u*(b-a),v,o)
                def base(u,v):
                    return shell(u,-pi/2+v*(pi/2+self.vert(a+u*(b-a),lo)))
                def top(u,v):
                    k=self.vert(a+u*(b-a),hi)
                    return shell(u,k+(pi/2-k)*v)
                sheet('Keel',base,self.lower if door else self.upper,'fuselage',None,12,18)
                sheet('Crown',top,self.upper,'fuselage',None,12,11)
                wall=self.wall(j,a,b,lo,hi)
                key=None
                if exit or door:
                    sill(wall,'Jamb','fuselage',None)
                    if exit:
                        key='egress'
                        o=p(4.556,-.715,lo-.032)
                        joint(key,o,F,-rad(10),'service_door','fuselage')
                    else:
                        key='entry'
                        o=p(6.177,.487,2.349)
                        joint(key,o,F,rad(106),'cabin_doors','fuselage',
                            motion=[(0,0),(.47,1),(1,1)])
                        for x in (5.69,6.646):
                            v=p(x,o.y,o.z)
                            rod('Hatch pin',v-.088*F,v+.088*F,.012,'steel','fuselage')
                            rod('Hatch lug',v,p(x,wall((x-a)/(b-a),.971).y,2.261),.012,'alloy','fuselage',key)
                            rod('Bracket',v+.071*F,v+.071*F-.104*Y,.012,'steel','fuselage')
                    wall=quad(wall,.017,.983,.024,.967)
                h0=(1.865-lo)/(hi-lo)
                h1=(2.184-lo)/(hi-lo)
                x0=.182 if i==2 else .297
                x1=x0+.288/(b-a)
                glazed('Door light' if door or exit else 'Window',wall,
                     [(x0,h0),(x1,h0),(x1,h1),(x0,h1)],self.upper,'fuselage',key,
                     r=.246,edge_steps=8,rings=7)
                if key:sill(wall,'Seal','fuselage',key)
                if exit:
                    q=wall(.5,.954,.014)
                    rod('Emergency catch',q-.064*F,q+.064*F,.012,'scarlet','fuselage',key)
                if door:
                    self.stripe(j,a+.033,b-.033,key)
                    sheet('Door lining',lambda u,v:wall(u,v*.55,-.039),'suede','fuselage',key,11,9)
                    q=wall(.826,.412,.019)
                    rod('Hatch lever',q-.087*F,q+.087*F,.015,'silver','fuselage',key)
                else:
                    self.stripe(j,a,b)
                    wall0=self.wall(j,a+.006,b-.006,1.141,lo-.027)
                    sheet('Inner lining',lambda u,v:wall0(u,v,-.019),'suede','fuselage',None,10,10)
            def cone(u,v,o=0):return self.sk(j,6.806+u*3.93,v,o)
            sheet('Tail cone',lambda u,v:cone(u,(v-.5)*pi),self.upper,'fuselage',None,43,30)
            def ribbon(u,v):
                s=6.806+u*3.229
                z0=self.line_z(s)
                z=max(self.belly(s,.024)+.012,z0-.03)
                return self.sk(j,s,-pi/2+v*(pi/2+self.vert(s,z)),.003)
            for a,b in [(6.806,8.365),(8.365,9.555)]:self.stripe(j,a,b)
            sheet('Swoop',ribbon,self.lower,'fuselage',None,37,15)
            if not self.digital:
                def stencil(u,v):
                    s=7.138+1.327*(u if j>0 else 1-u)+.084*v
                    return self.sk(j,s,self.vert(s,1.401+(s-7.138)*.167+.197*v),.014)
                self.mark('HB-KRC',stencil,'pearl')
        self.bulk(7.413,'carbon')
        self.bulk(10.71,self.upper)
        for s,h in [(4.148,2.426),(6.259,2.411)]:
            foil('Radio',[(p(s,0,h),.18),(p(s+.086,0,h+.064),.069)],-F,Y,'pearl','fuselage',tc=.255)
        foil('Aerial',[(p(6.534,0,1.014),.137),(p(6.811,0,.709),.066)],-F,Y,'pearl','fuselage')
        self.anchor.update(fuselage=p(5.765,-.672,1.926))
        # Stairs pivot out independently of the raised shell.
        a=p(5.991,.514,1.278)
        key='ladder'
        joint(key,a,F,-rad(129),'cabin_doors','fuselage',
            motion=[(0,0),(.497,0),(1,1)])
        rod('Step pin',a-.247*F,a+.247*F,.014,'steel','fuselage')
        for sign in (-1,1):
            base=a+F*sign*.236
            rod('Stair bracket',base,base-.046*Y-.151*U,.018,'alloy','fuselage')
            rod('Foot plate',base-.139*U,base-.134*Y-.139*U,.016,'slate','fuselage')
            q=a+F*sign*.201
            rod('Step cheek',q,q+.798*U,.016,'silver','fuselage',key)
            rod('Riser',q+.073*U,q+.768*U,.01,'jet','fuselage',key)
        for i,z in enumerate([.314,.568,.779]):
            step='tread_'+str(i)
            q=a+U*z
            joint(step,q,F,rad(39),'cabin_doors','fuselage',key,
                    motion=[(0,0),(.724,0),(1,1)])
            rod('Step spindle',q-.207*F,q+.207*F,.009,'steel','fuselage',step)
            squash('Tread',q,.174,.015,.101,'slate','fuselage',step)
            for v in (-.042,0,.042):
                rod('Groove',q-F*.158+v*U-.014*Y,q+F*.158+v*U-.014*Y,.004,'alloy','fuselage',step)

    def tail(self):
        p=self.p
        z=2.269
        s=10.158
        joint('elevator',p(s,0,z),Y,rad(30),'elevators','hstab',
                motion=[(-1,-1/3),(0,0),(1,1)])
        for j,tag in SIDES:
            def edge(y):
                x=9.483+.043*y+.041*(y/2.494)**12
                w=s-x-.009
                return p(x+w/4,j*y,z),w
            foil('Stabilizer',[edge(y) for y in span(.071,2.494,22)],-F,U,'pearl','hstab',tc=.147)
            def back(y):return 10.68-.114*y
            def pin(y):return p(back(y)-.107,y*j,z)
            for u,v,t in [(.332,.634,False),(.634,1.859,True),(1.859,2.476,False)]:
                def row(y):
                    c0=back(y)-s-.015-(.113 if t else 0)
                    return p(s+.015+c0*.25,y*j,z),c0
                foil('Elevator',[row(y) for y in span(u,v,6)],-F,U,'pearl','hstab','elevator',tc=.132)
            k='tab_'+tag
            axis=j*(pin(1.859)-pin(.634))
            joint(k,pin(.634),axis,rad(15),'trim','hstab','elevator',
                  motion=[(-1,-20/15),(0,0),(1,1)])
            foil('Pitch trim',[(pin(y)-F*.032,.099) for y in (.651,1.846)],-F,U,'stone','hstab',k,tc=.123)
            for y in (.77,1.624):control_bearing(pin(y),axis,F,k,'hstab','elevator',.003)
            for y in (.488,1.326,2.245):
                control_bearing(p(s,y*j,z),Y,F,'elevator','hstab')
            # Dark de-ice boot around the stabilizer leading edge.
            rail('Tail boot',[edge(y)[0]+F*(edge(y)[1]/4) for y in span(.277,2.398,19)],.013,'jet','hstab')
        def lead(h):
            return c.profile([(2.344,6.217),(2.504,7.612),(2.683,8.171),(2.964,8.537),
                (4.237,9.687),(4.33,9.786),(4.355,9.852)],h)[0]
        def shaft(h):return 9.417+.415*(h-2.37)
        def fin(h,u,j,offset=0):
            a=lead(h)
            chord=shaft(h)-.012-a
            return p(a+u*chord,j*(.002+min(.114,d.naca(u,.126)*chord)+offset),h)
        strip('Fin',[[fin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,49)[:-1]]
             for h in span(2.344,4.355,47)],self.upper,'vstab',None,True,True)
        def end(h):return 9.931+.313*(h-2.37)
        axis=U-F*.415
        joint('rudder',p(shaft(2.37),0,2.37),axis,rad(35),'rudder','vstab',
              motion=[(-1,-26/35),(0,0),(1,1)])
        for a,b,t in [(2.488,2.653,0),(2.653,3.551,1),(3.551,4.355,0)]:
            def row(h):
                ch=end(h)-shaft(h)-.011-.109*t
                return p(shaft(h)+.011+ch/4,0,h),ch
            foil('Rudder',[row(h) for h in span(a,b,9)],-F,Y,self.upper,'vstab','rudder',tc=.122)
        for h in [2.597,3.293,4.101]:control_bearing(p(shaft(h),0,h),axis,F,'rudder','vstab')
        tab=lambda h:p(end(h)-.103,0,h)
        axis=tab(3.537)-tab(2.668)
        joint('ruddertrim',tab(2.668),axis,rad(9.5),'yaw_trim','vstab','rudder',
              motion=[(-1,-13.5/9.5),(0,0),(1,1)])
        foil('Rudder tab',[(tab(h)-F*.031,.094) for h in (2.668,3.537)],-F,Y,
              self.upper,'vstab','ruddertrim',tc=.117)
        for h in [2.706,3.463]:control_bearing(tab(h),axis,F,'ruddertrim','vstab','rudder',.003)
        for j,tag in SIDES:
            sheet('Tail boot',lambda u,v:fin(2.929+u*1.23,.081*v,j,.004),'jet','vstab',None,33,6)
            for h,o,mat in [(3.013,.049,self.boot),(3.089,.126,self.line),(3.248,.033,'stone')]:
                sheet('Tail flash',lambda u,v:fin(h+u*.731+v*o,.112+u*.858,j,.007),mat,'vstab',None,22,4)
            if self.digital:
                for z0,label,mat in [(2.655,'TBM','pearl'),(2.495,'960','scarlet')]:
                    def badge(u,v):
                        z=z0+.137*v
                        return fin(z,.539+.408*(u if j>0 else 1-u),j,.009)
                    self.mark(label,badge,mat,'vstab')
        # The ventral fin follows the rising tail cone in PIM fig. 1.2.1.
        # Build spanwise sections so the entire root buries in the shell.
        def strake(t):
            rows=[]
            for a in span(0,tau,45)[:-1]:
                u=.5-.5*cos(a)
                s=7.48+.132*t+u*(1.44-.201*t)
                h=self.dims(s)[1]+.045-t*(.208-.02*u)
                rows.append(p(s,(.002+.031*(1-.18*t))*sin(a),h))
            return rows
        strip('Strake',[strake(t) for t in span(0,1,6)],self.lower,'fuselage',None,True,True)
        self.anchor.update(hstab=p(9.934,-1.734,2.29),vstab=p(9.261,-.132,3.39))

def make(stage,id):
    g=TBM(stage)
    g.digital=id=='tbm960'
    g.paint()
    g.nose()
    g.front_gear()
    g.forward_hold()
    g.cockpit()
    g.cabin()
    g.wing()
    g.tail()
    g.finish_aircraft(id,'Daher TBM '+id[3:]+' / TBM700 N',fixed=False,
            clock=turbine_track,takeoffFlaps=10/34,betaProp=True,propellerBlades=5,parkPropsForEntry=True)
