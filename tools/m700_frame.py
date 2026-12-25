"""Piper PA-46-701TP Fury. EASA IM.A.077 F.III, FAA A25SO VI,
Piper 767-120 6-10-00 Fig 1, 32 and factory photos of N701FY.
Units metres aft of spinner. Door, leg joints and curves estimated.
"""
from turbine_single import *

class Fury(Turbine):
    L,span,area=9.05,13.15,19.42
    r=.2286
    cycles=5
    body=[(.569,.208,1.173,1.572,2),(.742,.329,1.056,1.683,2.024),
          (.971,.392,.93,1.708,2.16),(1.272,.439,.821,1.731,2.2),
          (1.498,.465,.758,1.745,2.254),(1.853,.512,.711,1.764,2.281),
          (2.252,.556,.687,1.781,2.303),(2.577,.599,.671,1.788,2.335),
          (3.181,.66,.625,2.135,2.374),(3.367,.675,.608,2.167,2.421),
          (3.88,.685,.592,2.175,2.466),(4.81,.681,.611,2.165,2.42),
          (5.375,.649,.636,2.134,2.414),(5.885,.58,.692,2.078,2.321),
          (6.21,.531,.786,2.023,2.241),(6.842,.41,1.033,1.956,2.168),
          (7.479,.272,1.305,1.892,2.01),(8.014,.166,1.443,1.817,2),
          (8.492,.077,1.553,1.734,2),(8.669,.023,1.611,1.667,2)]
    def paint(self):
        self.metals()
        for name,rgb in dict(sunset=(.811,.123,.012),ember=(.972,.285,.061),
                  bronze=(.354,.186,.101),graphite=(.024,.034,.047)).items():
            d.M[name]=c.material(name,rgb,.515)
    def nose(self):
        p=self.p
        self.hartzell(.459,1.37,1.04775,5,.188,17.7,83.2,-11)
        self.bulk(.582,'jet','engine')
        self.bulk(2.566,'charcoal')
        self.turbine_core(.694,1.374,1.514,.616)
        slide('upper_cowl','engine_access','engine',.577*U)
        for j,tag in SIDES:
            for z in [1.106,1.556]:
                rod('Engine mount',p(2.557,j*.337,z),p(1.691,j*.242,1.363),.019,'alloy','engine')
            # Paired, swept PT6A exhausts with hollow oval outlets.
            def pipe(t,f=1):
                mid=p(.907+.367*t*t,j*(.229+.282*t**.707),1.38-.034*t)
                n=(F*.341*(1-t)+j*t*Y).normalized()
                return [mid+(.14-.055*t)*cos(u)*n*f+.076*sin(u)*U*f for u in span(0,tau,33)[:-1]]
            strip('Exhaust',[pipe(t) for t in span(.06,1,24)]+[pipe(1,.864)],'steel','engine',None,True)
            strip('Exhaust throat',[pipe(t,.864) for t in span(1,.764,8)],'sole','engine',None,True,True)
            split=.867
            for a,b in [(.569,1.291),(1.291,2.556)]:
                def pt(u,v,h=0):
                    s=a+u*(b-a)
                    low=-pi/2 if a<1 else self.vert(s,self.belly(s,.243))
                    return self.sk(j,s,low+(split-low)*v,h)
                sheet('Lower cowl',pt,'graphite','engine',None,24,24)
                def chevron(u,v,line=False):
                    s=a+u*(b-a)
                    k=c.profile([(.569,-.875),(1.291,-.974),(1.708,-.753),
                            (2.043,-.497),(2.556,self.vert(2.556,1.189))],s)[0]
                    t=k+v*(.022 if line else (split-k))
                    return self.sk(j,s,t,.006 if line else .003)
                sheet('Chine',chevron,'sunset','engine',None,27,22)
                sheet('Pin stripe',lambda u,v:chevron(u,v,True),'pearl','engine',None,27,2)
            def crown(u,v,d0=0):
                s=.569+u*1.987
                a=split+.022
                return self.sk(j,s,a+(pi/2-a)*v,d0)
            sheet('Crown',crown,'sunset','engine','upper_cowl',43,14)
            for x in span(.11,.94,8):
                nut(crown(x,.055,.004),j*Y,.006,'silver','engine','upper_cowl')
            for z,txt,w in [(0,'M700',.249),(.137,'FURY',.388)]:
                self.mark(txt,lambda u,v:self.sk(j,2.105+w*((u if j>0 else 1-u)-.5)-.029*v,
                      .178+z+v*.101,.009),'carbon','engine')
        # Rounded scoop below the spinner and a narrow separator lip.
        def ring(s,w,r,h):
            return [p(s,w*cos(t),h+r*sin(t)) for t in span(0,tau,36)[:-1]]
        strip('Scoop',[ring(*r) for r in [(1.265,.216,.074,.907),(.921,.277,.082,1.004),
              (.676,.24,.089,1.112),(.661,.225,.074,1.111)]],'sunset','engine',None,True)
        strip('Ram intake',[ring(.661,.225,.074,1.111),ring(.826,.219,.049,1.096)],'sole','engine',None,True,True)
        self.anchor['engine']=p(1.823,-.516,1.443)
    def front_gear(self):
        p=self.p
        self.nosewell(1.291,2.556,.243,.636,1.049)
        for j in [-1,1]:
            rod('Bearer',p(1.544,.263*j,.849),p(2.614,.306*j,1.268),.019,'alloy','gear')
        o=p(1.544,0,.176)
        a=p(1.544,0,.849)
        joint('leg_N',a,Y,rad(90),'gear','gear',motion=[(0,0),(.031,0),(.709,1),(1,1)])
        rod('Trunnion',a-.267*Y,a+.267*Y,.024,'steel','gear')
        rod('Cylinder',a,a-.246*U,.034,'alloy','gear','leg_N')
        rod('Seal',a-.221*U,a-.254*U,.037,'steel','gear','leg_N')
        rail('Drag brace',[a-.051*U,a-.132*F-.178*U,a-.216*U],.017,'slate','gear','leg_N')
        joint('twist',a,U,rad(90),'gear','gear','leg_N',motion=[(0,0),(.115,0),(.667,1),(1,1)])
        joint('fork',a,U,-rad(30),'steer','gear','twist',motion=[(-1,-2/3),(0,0),(1,1)])
        rod('Ram',a-.254*U,a-.417*U,.021,'silver','gear','twist')
        rod('Kingpin',a-.416*U,a-.451*U,.033,'alloy','gear','fork')
        for j,tag in SIDES:
            rail('Nose fork',[a-.444*U,o+.215*U+j*.078*Y,o+.157*U+j*.108*Y,o+.114*j*Y],
                    .018,'alloy','gear','fork')
            rod('Axle spindle',o+.069*j*Y,o+.124*j*Y,.021,'steel','gear','fork')
        self.wheel('wheel_N',o,.176,.127,self.cycles,'fork')
    def waist(self,j,a,b,hi,key=None):
        # One curve, in world stations. Each door only owns the stretch
        # between its own jambs so the livery splits at the moving seams.
        def band(s):return c.profile([(2.562,1.189),(3.38,1.27),(4.84,1.346),(6.089,1.393)],s)[0]
        def wall(u,v):
            s=a+u*(b-a)
            z=band(s)
            return self.sk(j,s,self.vert(s,z+(hi-z)*v),.006)
        sheet('Waist',wall,'graphite','fuselage',key,18,7)
        def line(u,v):
            s=a+(b-a)*u
            z=band(s)
            return self.sk(j,s,self.vert(s,z+.012*v),.009)
        sheet('Pin stripe',line,'pearl','fuselage',key,18,2)

    def entry(self,j,a,b,sl,top):
        # Double seal at the joint. The single middle cabin light stays
        # on the top half. On the RH side the forward exit is one piece.
        p=self.p
        full=self.wall(j,a,b,sl,top)
        sill(full,'Door jamb','fuselage',None)
        if j<0:
            slide('escape','service_door','fuselage',-Y*.553+U*.117)
            f=self.wall(j,a+.01,b-.01,sl+.011,top-.011)
            glazed('Exit',f,[(.208,.226),(.786,.226),(.786,.851),(.208,.851)],
                'graphite','fuselage','escape',r=.224,edge_steps=8,rings=6)
            sill(f,'Hatch lip','fuselage','escape')
            q=f(.5,.213,-.03)
            rod('Release',q-F*.075,q+F*.075,.014,'scarlet','fuselage','escape')
            return
        x=(a+b)/2
        cut=1.481
        hi=self.wall(1,a+.012,b-.012,cut+.01,top-.011)
        low=self.wall(1,a+.012,b-.012,sl+.011,cut-.009)
        q=p(x,.536,top+.019)
        foot=p(x,.606,sl-.014)
        joint('upper_L',q,F,rad(105),'cabin_doors','fuselage',motion=[(0,0),(.445,1),(1,1)])
        joint('lower_L',foot,F,-rad(151),'cabin_doors','fuselage',motion=[(0,0),(.48,0),(1,1)])
        glazed('Door light',hi,[(.196,.169),(.779,.169),(.779,.845),(.196,.845)],
              'graphite','fuselage','upper_L',r=.241,edge_steps=9,rings=8)
        sill(hi,'Upper lip','fuselage','upper_L')
        sheet('Door skin',low,'sunset','fuselage','lower_L')
        self.waist(j,a+.012,b-.012,cut-.009,'lower_L')
        sheet('Step bed',lambda u,v:low(u,v,-.036),'alloy','fuselage','lower_L')
        sill(low,'Lower lip','fuselage','lower_L')
        z=low(.45,.725,.022)
        rod('Door handle',z-F*.066,z+F*.066,.014,'silver','fuselage','lower_L')
        for i,h in enumerate([.127,.357]):
            o=foot-.184*Y+h*U
            key='step_'+str(i)
            joint(key,o,F,rad(61),'cabin_doors','fuselage','lower_L',
                  motion=[(0,0),(.815,0),(1,1)])
            squash('Step',o+.072*U,.209,.011,.081,'steel','fuselage',key)
            for t in span(.018,.142,6):
                rod('Tread',o+.188*F+t*U-.012*Y,o-.188*F+t*U-.012*Y,.003,'sole','fuselage',key,7)
            for b0 in (-1,1):
                v=o+.239*F*b0
                rod('Step pin',v-F*.026,v+F*.026,.008,'steel','fuselage','lower_L')
                rod('Step cheek',v-.016*b0*F,v-.029*b0*F+.061*U,.007,'silver','fuselage',key)
                rod('Stringer',v+.018*b0*F,low(.5-b0*.373,(h-.037)/.54,-.021),.013,'steel','fuselage','lower_L')
        for k,o,fn,t in [('upper_L',q,hi,.975),('lower_L',foot,low,.018)]:
            for b0 in [-1,1]:
                v=o+.241*F*b0
                rod('Hatch pin',v+.051*F,v-.051*F,.009,'steel','fuselage')
                rod('Hatch lug',v,fn(.5-.343*b0,t,.002 if k=='upper_L' else .007),.009,'steel','fuselage',k)
                rod('Hatch bracket',v+.033*F,v+.033*F-Y*.085,.009,'alloy','fuselage')
    def fuselage(self):
        p=self.p
        for j,tag in SIDES:
            # Station 2.559 to 3.21 carries the split screen. The aft
            # edge leans with the A-post, which is separate from the roof.
            def skin(u,v,o=0):
                s=2.562+.688*u
                return self.sk(j,s,v,o)
            sheet('Keel',lambda u,v:skin(u,-pi/2+(pi/2+.235)*v),'sunset','fuselage',None,27,25)
            self.waist(j,2.562,3.25,1.351)
            sheet('Fascia',lambda u,v:skin(u,self.vert(2.562+u*.688,1.343)+
                  (.235-self.vert(2.562+u*.688,1.343))*v,.004),'graphite','fuselage',None,25,9)
            def under_chine(u,v):
                s=2.562+1.457*u
                top=c.profile([(2.562,1.189),(3.38,1.27),(4.84,1.346),(6.089,1.393)],s)[0]
                bottom=top-.489*(1-math.sqrt(u))-.051*(1-u)
                return self.sk(j,s,self.vert(s,max(self.belly(s,.015),bottom+(top-bottom)*v)),.006)
            sheet('Lower chine',under_chine,'graphite','fuselage',None,35,16)
            def mask(u,v):
                s=2.562+.431*u
                h0=1.212+.047*u+.291*u*u
                h1=self.sk(j,s,.235,0).z
                return self.sk(j,s,self.vert(s,h0+v*(h1-h0)),.009)
            sheet('Nose wrap',mask,'sunset','fuselage',None,24,18)
            def screen(u,v,o=0):
                s=2.562+.688*u
                return self.sk(j,s,.235+(pi/2-.235)*v,o)
            glazed('Windscreen',screen,[(.137,.068),(.922,.025),(.979,.973),(.098,.965)],
                   'graphite',r=.109,edge_steps=16)
            for i,(a,b) in enumerate([(3.25,4.032),(4.032,4.722),
                                        (4.722,5.448),(5.448,6.089)]):
                entry=(i==2 and j==1 or i==1 and j==-1)
                lo=(.911 if j==1 else 1.414) if entry else 1.454
                hi=1.991
                def under(u,v,o=0):
                    s=a+u*(b-a)
                    return self.sk(j,s,-pi/2+(pi/2+self.vert(s,lo))*v,o)
                def crown(u,v,o=0):
                    s=a+u*(b-a)
                    z=self.vert(s,hi)
                    return self.sk(j,s,z+(pi/2-z)*v,o)
                sheet('Keel',under,'sunset','fuselage',None,16,22)
                sheet('Crown',crown,'graphite','fuselage',None,16,14)
                if entry:self.entry(j,a,b,lo,hi)
                else:
                    f=self.wall(j,a,b,lo,hi)
                    corners=[(.029,.078),(.819,.159),(.826,.923),(.341,.928)] if not i else [
                        (.194,.183),(.799,.183),(.799,.839),(.194,.839)]
                    glazed('Side glass',f,corners,'graphite','windshield' if not i else 'fuselage',
                         r=.189 if not i else .262,edge_steps=10 if not i else 7,rings=9)
                if not entry or j<0:
                    self.waist(j,a,b,lo)
                    # An inner lining carries the window ledge and hides
                    # the reverse face of the livery through the open door.
                    wall=self.wall(j,a+.007,b-.007,.903,lo-.016)
                    sheet('Inner lining',lambda u,v:wall(u,v,-.034),'suede','fuselage',None,14,9)
                    for t,mat in [(.719,'bronze'),(.777,'platinum'),(.965,'suede')]:
                        rail('Seat rail',[wall(u,t,-.044) for u in span(.01,.99,9)],
                             .006 if t<.9 else .025,mat,'fuselage')
            def aft(u,v,o=0):return self.sk(j,6.089+u*2.58,v,o)
            sheet('Tail cone',lambda u,v:aft(u,pi*(v-.5)),'graphite','fuselage',None,52,36)
            sheet('Swoop',lambda u,v:aft(u,-pi/2+v*(pi/2+.01-.77*u),.003),'sunset','fuselage',None,42,21)
            sheet('Pin stripe',lambda u,v:aft(u,.01-.77*u+.022*v,.006),'pearl','fuselage',None,43,2)
            def insignia(u,v):
                s=5.531+1.292*(u if j>0 else 1-u)+v*.072
                return self.sk(j,s,-.697+.389*v,.01)
            self.mark('N701FY',insignia,'jet')
            rod('Probe',p(3.273,.586*j,.96),p(3.181,.659*j,.924),.012,'slate','fuselage')
        self.bulk(6.204,'charcoal')
        self.bulk(8.664,'graphite')
        self.club(.896,[(3.662,1),(4.281,-1),(5.741,1)],.27,.188,3.141,(2.73,6.19))
        for s,h in [(4.761,2.113),(5.344,2.089),(5.929,2.038)]:
            foil('Aerial',[(p(s,0,h),.139),(p(s+.152,0,h+.236),.049)],-F,Y,'pearl','fuselage',tc=.19)
        self.anchor.update(windshield=p(2.911,-.319,1.925),cockpit=p(3.668,-.603,1.686),
                           fuselage=p(5.734,-.595,1.526))
    @lru_cache(maxsize=4096)
    def section_at(self,y):
        t=max(0,(y-2.42)/4.155)
        u=min(1,max(0,(y-6.321)/.254))
        return (2.927+.694*t+.077*u*u,1.746-.851961492*t,
                .804+math.tan(rad(3))*y+.101*u*u,.158-.038*t-.048*u,
                .022-.008*t,rad(2.05-2.337*t))

    def main(self,j,tag):
        # The flush strut cover is carried inboard with the leg. The tyre
        # sidewall is not behind a door (underside photo, Piper N701FY).
        p=self.p
        s=4.034
        o=p(s,2.07*j,self.r)
        a=p(s,j*2.107,.898)
        state=-j*rad(79.4)
        turn=Matrix.Rotation(state,3,F)
        key='leg_'+tag
        joint(key,a,F,state,'gear','gear',motion=[(0,0),(.027,0),(.974,1),(1,1)])
        ctr=a+turn@(o-a)
        def centre(t):return a.lerp(o,t)-Y*j*min(.129,.173*t)
        rod('Trunnion',a-.125*F,a+.125*F,.023,'silvergrey','gear')
        rod('Cylinder',a,centre(.478),.035,'alloy','gear',key,20)
        rod('Seal',centre(.461),centre(.502),.039,'steel','gear',key)
        rod('Ram',centre(.501),centre(.998),.022,'silver','gear',key)
        rod('Stub axle',o-.084*j*Y,o-.146*j*Y,.019,'alloy','gear',key)
        rail('Torque link',[centre(.478),centre(.667)+.077*F,centre(.919)],.012,'slate','gear',key)
        rail('Brake hose',[centre(t)-F*dt for t,dt in [(.081,.034),(.451,.039),(.742,.071),(.935,.014)]],
             .006,'sole','gear',key)
        self.wheel('wheel_'+tag,o,self.r,.14,self.cycles,key)
        rx=.252
        xs=[s-rx*cos(t) for t in span(0,pi,43)]
        def bore(x):return abs(ctr.y)-math.sqrt(max(0,rx*rx-(x-s)**2))
        def skin(x,y,h=0):return self.section(y,x,j,-1,h)
        def roof(x,y):return self.section(y,x,j,1,-.009)
        def edge(x):return abs(ctr.y)+.008+math.sqrt(max(0,rx*rx-(x-s)**2))
        def outer(x):return 2.28-.057*((x-s)/rx)**2
        strip('Arch roof',[[roof(x,y) for y in span(bore(x),outer(x),11)] for x in xs],'slate','gear')
        for fn in [bore,outer]:
            strip('Arch lip',[[skin(x,fn(x)),roof(x,fn(x))] for x in xs],'sole','gear')
        for fn,bw in [(bore,0),(outer,2.42)]:
            strip('Belly',[[skin(x,y) for y in span(fn(x),bw,10)] for x in xs],'graphite','wing')
        def stow(x,y,h):
            return a+turn.transposed()@(skin(x,y,h)-a)
        def z(x):
            far=2.191-.021*((x-s)/rx)**2
            return [stow(x,y,v) for v in [-.001,.007] for y in span(edge(x),far,7)[::1 if v<0 else -1]]
        strip('Shin fairing',[z(x) for x in xs[4:-4]],'graphite','gear',key,True,True)
        for t in (.248,.528):
            rod('Cuff clamp',centre(t),stow(s,2.103-t*.675,.004),.009,'steel','gear',key)
        q=centre(.206)+.049*F
        rod('Light housing',q-.059*F,q+F*.047,.066,'graphite','gear',key,22)
        rod('Sealed beam',q+.047*F,q+.054*F,.054,'cream','gear',key,24)
        if j==1:self.anchor.update(gear=o)
    def wing(self):
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def cut(y):return te(y)-.355+.107*(y-.645)/5.621
        def joint_pos(y,j,fl):
            return self.section(y,cut(y)+(.037 if fl else 0),j,-1 if fl else 0)-U*(.039 if fl else 0)
        for j,tag in SIDES:
            self.main(j,tag)
            ys=span(0,2.42,17)
            self.panel_strip('Spar',j,ys,le,3.782,'graphite',n=29)
            self.panel_strip('Rear spar',j,ys,4.286,lambda y:cut(y)-.01,'graphite',n=5)
            strip('Wing crown',[[self.section(y,s,j,1) for s in span(3.782,4.286,15)]
                                for y in ys],'graphite','wing')
            self.panel_strip('Root',j,span(0,.659,5),lambda y:cut(y)-.01,te,'sunset')
            self.panel_strip('Outer wing',j,span(2.42,6.304,37),le,lambda y:cut(y)-.01,'graphite',n=28)
            self.panel_strip('Tip',j,span(6.304,6.575,18),le,te,'sunset',part='wingtip',n=19)
            for face in [-1,1]:
                def boot(u,v):
                    y=.614+u*5.651
                    return self.section(y,le(y)+.204*v,j,face,.0035*face)
                sheet('Boot',boot,'jet','wing',None,33,13)
            def colour(u,v,d0=0):
                y=.64+u*5.699
                s=le(y)+.209+.324*(1-u)**3+.306*u
                return self.section(y,s+(.062+.202*(1-u))*v,j,1,.004)
            sheet('Wing stripe',colour,'sunset','wing',None,31,6)
            sheet('Tracing',quad(colour,0,1,1,1.064),'pearl','wing',None,31,2)
            oval('Nav',self.section(6.539,le(6.539)+.067,j,0),(.061,.038,.027),
                 'red' if j>0 else 'green','wingtip')
            for i,(a,b,name) in enumerate([(.674,4.418,'flap'),(4.439,6.291,'aileron')]):
                k=name+'_'+tag
                o=joint_pos(a,j,i==0)
                end=joint_pos(b,j,i==0)
                axis=(end-o)*j
                if i==0:
                    joint(k,o,axis,rad(-35),'flaps','wing')
                else:
                    joint(k,o,axis,rad(24.7*j),'ailerons','wing',motion=[
                        (-1,-20/24.7 if j>0 else -1),(0,0),(1,1 if j>0 else 20/24.7)])
                self.panel_strip(name.title(),j,sorted(set(span(a,b,23)+([2.42] if not i else []))),
                         lambda y:cut(y)+.013,te,'graphite',k,n=16)
                for t in [.062,.51,.934]:
                    pt=o.lerp(end,t)
                    control_bearing(pt,axis,F,k,'wing',r=.005)
                    if not i:
                        rail('Hanger',[pt+.024*F,pt+.034*F+.018*U,pt+.111*F+.095*U],.011,'steel','wing')
                        rail('Lever',[pt-.024*F,pt-.046*F+.012*U,pt-.115*F+.092*U],.009,'alloy','wing',k)
            q=self.section(3.791,le(3.791)+.44,j,1)
            rod('Fuel cap',q-.018*U,q+.008*U,.049,'alloy','wing',None,22)
            for s in [3.349,3.544,4.464,5.019,5.726]:
                rail('Access seam',[self.section(s,x,j,1,.001) for x in span(le(s)+.211,cut(s)-.019,13)],.001,'alloy','wing')
            if j<0:
                radome=self.section(4.913,le(4.913)-.014,j,0)-.047*U
                oval('Weather radar',radome,(.288,.193,.148),'jet','wing')
        self.anchor.update(wing=self.section(3.55,3.753,-1,1),wingtip=self.section(6.443,4,-1,1))
    def tail(self):
        p=self.p
        st=8.256
        z=1.674
        joint('elevator',p(st,0,z),Y,rad(13),'elevators','hstab',motion=[(-1,-14/13),(0,0),(1,1)])
        for j,tag in SIDES:
            def section(y):
                x=7.495+.148*y+.039*(y/2.59)**9
                c0=st-x-.011
                return p(x+c0/4,y*j,z),c0
            foil('Stabilizer',[section(y) for y in span(.089,2.59,28)],-F,U,'graphite','hstab',tc=.163)
            for a,b,t in [(.304,.718,False),(.718,1.935,True),(1.935,2.572,False)]:
                c0=.214 if t else .326
                foil('Elevator',[(p(st+.012+c0*.25,j*y,z),c0) for y in span(a,b,4)],
                      -F,U,'graphite','hstab','elevator',tc=.17)
            k='tab_'+tag
            joint(k,p(st+.233,.74*j,z),Y,rad(19),'trim','hstab','elevator',
                  motion=[(-1,-16/19),(0,0),(1,1)])
            foil('Pitch trim',[(p(st+.263,j*y,z),.099) for y in (.733,1.921)],
                      -F,U,'platinum','hstab',k,tc=.127)
            for y in (.918,1.838):control_bearing(p(st+.233,y*j,z),Y,F,k,'hstab','elevator',.003)
            for y in (.44,1.435,2.251):
                control_bearing(p(st,y*j,z),Y,F,'elevator','hstab')
        def lead(h):
            return c.profile([(1.69,5.625),(1.981,6.454),(2.143,6.982),(2.392,7.274),
                (3.322,8.123),(3.417,8.227),(3.44,8.301)],h)[0]
        def hinge(h):return 7.96+.439*(h-1.766)
        def fin(h,u,j,e=0):
            a=lead(h)
            ch=hinge(h)-a-.014
            return p(a+ch*u,j*(min(.104,d.naca(u,.118)*ch)+.0015+e),h)
        def rib(h):return [fin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,50)[:-1]]
        strip('Fin',[rib(h) for h in span(1.69,3.44,56)],'jet','vstab',None,True,True)
        axis=U-F*.439
        joint('rudder',p(hinge(1.787),0,1.787),axis,rad(30),'rudder','vstab',
              motion=[(-1,-2/3),(0,0),(1,1)])
        def end(h):return 8.336+.428*(h-1.771)
        for a,b,t in [(1.871,2.029,0),(2.029,2.728,1),(2.728,3.44,0)]:
            def row(h):
                ch=end(h)-hinge(h)-.014-.093*t
                return p(hinge(h)+.014+ch/4,0,h),ch
            foil('Rudder',[row(h) for h in span(a,b,8)],-F,Y,'graphite','vstab','rudder',tc=.137)
        # The hinge is backlit against the sky. Fill its recess with a
        # round nose on the movable surface, interrupted at the bearings.
        for lo,hi in [(1.883,1.933),(2.001,2.393),(2.461,3.188),(3.256,3.429)]:
            rod('Rudder nose',p(hinge(lo)+.006,0,lo),p(hinge(hi)+.006,0,hi),
                .0125,'carbon','vstab','rudder',16)
        # Blended fixed cap above the horizontal tail, below the swept rudder.
        strip('Fin base',[[p(s,w*cos(a),z+h*sin(a)) for a in span(0,tau,24)[:-1]]
              for s,w,z,h in [(7.841,.109,1.764,.131),(8.051,.099,1.747,.098),
                          (8.259,.072,1.743,.092),(8.363,.051,1.731,.078),
                          (8.48,.034,1.702,.049),(8.602,.014,1.651,.026)]],
              'graphite','vstab',None,True,True)
        for h in [1.967,2.427,3.222]:
            control_bearing(p(hinge(h),0,h),axis,F,'rudder','vstab')
        trim=lambda h:p(end(h)-.086,0,h)
        axis=trim(2.716)-trim(2.043)
        joint('ruddertrim',trim(2.043),axis,rad(13),'yaw_trim','vstab','rudder',
              motion=[(-1,-25/13),(0,0),(1,1)])
        foil('Rudder tab',[(trim(h)-F*.029,.073) for h in span(2.043,2.716,3)],-F,Y,
              'graphite','vstab','ruddertrim',tc=.115)
        for h in [2.122,2.634]:control_bearing(trim(h),axis,F,'ruddertrim','vstab','rudder',.0035)
        for j in (-1,1):
            def word(u,v):
                if j<0:u=1-u
                h=2.283+.784*u+.257*v
                return fin(h,.339+u*.536-v*.166,j,.005)
            self.mark('FURY',word,'ember','vstab')
            for a,b,mat in [(3.312,3.439,'sunset'),(3.244,3.261,'pearl'),(2.202,2.227,'platinum')]:
                sheet('Fin stripe',lambda u,v:fin(a+v*(b-a),u,j,.004),mat,'vstab',None,19,5)
        self.anchor.update(hstab=p(8.078,-1.786,1.705),vstab=p(7.816,-.075,2.384))

def build(stage):
    g=Fury(stage)
    g.paint()
    g.nose()
    g.front_gear()
    g.fuselage()
    g.wing()
    g.tail()
    g.finish_aircraft('m700','Piper M700 Fury / PA-46-701TP',fixed=False,
            clock=turbine_track,takeoffFlaps=15/35,betaProp=True,propellerBlades=5)
