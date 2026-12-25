"""Pilatus PC-12 PRO / PC-12/47G. Pilot access, pressurized freight hatch,
trailing-link gear and T-tail based on HB-FSG, HB-FPA and the Pilatus brochure.
Station geometry in metres, origin at spinner. See models/blender/README.md.
"""
from turbine_single import *

class Pro(Turbine):
    L,span,area=14.4,16.28,25.81
    r=.321
    cycles=6
    labels=dict(Turbine.labels,
        cabin_doors=('前登機門與階梯','Forward airstair','前部乗降扉と階段'),
        cargo_aft=('上掀貨艙門','Cargo door','上開き貨物扉'),
        service_door=('右翼上方出口','Overwing exit','右主翼上の非常口'),
        trim=('水平尾翼配平','Stabilizer trim','水平安定板トリム'),
        roll_trim=('左副翼配平','Left aileron trim','左補助翼トリム'),
        engine_access=('引擎維修罩','Engine cowls','エンジンカウル'))
    signed=(*Turbine.signed,'roll_trim')
    # Axial station, beam/2, bottom and top ordinates, superellipse exponent
    body=[(.658,.271,1.489,1.922,2.),(.813,.362,1.227,1.977,2.11),
        (1.079,.432,1.128,2.054,2.24),(1.454,.53,1.055,2.109,2.196),
        (2.191,.628,.992,2.199,2.168),(2.764,.715,.977,2.273,2.267),
        (3.013,.756,.969,2.349,2.279),(3.38,.836,.96,2.586,2.335),
        (3.87,.921,.958,2.825,2.389),(4.169,.934,.956,2.864,2.419),
        (6.126,.937,.956,2.864,2.425),(7.728,.933,.96,2.862,2.381),
        (8.491,.89,1.013,2.864,2.318),(9.321,.787,1.188,2.872,2.251),
        (10.104,.664,1.348,2.895,2.21),(11.131,.494,1.584,2.96,2.16),
        (11.94,.372,1.759,3.004,2.14),(12.287,.293,1.839,2.93,2.091),(12.702,.216,1.925,2.347,2.06),(13.235,.121,2.031,2.304,2.02),(13.546,.015,2.149,2.172,2)]
    def paint(self):
        self.metals()
        for name,col in dict(basalt=(.066,.084,.105),silverblue=(.312,.352,.396),
               pearly=(.813,.828,.85),citrus=(.932,.174,.008),cloud=(.644,.685,.738),
               seal=(.012,.018,.024),chrome=(.517,.579,.62)).items():
            d.M[name]=c.material(name,col,.373)
    def nose(self):
        p=self.p
        self.hartzell(.552,1.709,1.3335,5,.241,14.7,80,-17.5,ref=1.067,spinner='chrome')
        self.turbine_core(.773,1.699,1.916,.716)
        self.bulk(.675,'basalt','engine')
        mesh('Firewall',[self.sk(j,2.773,t) for j in (-1,1)
             for t in span(self.vert(2.773,1.508),pi/2,21)[::j]],
             [tuple(range(44))],'graphite','engine')
        for j,tag in SIDES:
            # Twin swept exhaust stacks, open lips and a blackened bore.
            def rim(t,r=1):
                q=p(.967+.514*t,j*(.212+.384*sin(1.69*t)),1.668+.021*t)
                v=F*cos(1.505*t)+j*Y*sin(1.505*t)
                return [q+(v*.125*cos(a)+U*.095*sin(a))*r for a in span(0,tau,26)[:-1]]
            strip('Exhaust',[rim(t) for t in span(0,1,19)]+[rim(1,.901)],'bronze','engine',None,True)
            strip('Bore',[rim(t,.9) for t in span(1,.54,6)],'jet','engine',None,True,True)
            for a,b in [(.658,1.557),(1.557,2.092),(2.092,2.77)]:
                def outer(u,v,o=0):
                    s=a+(b-a)*u
                    low=-pi/2 if a<2 else self.vert(s,self.belly(s,.203))
                    return self.sk(j,s,low+v*(self.vert(s,1.423)-low),o)
                sheet('Chin',outer,'basalt','engine',None,15,17)
                if a<1:
                    sheet('Reduction cover',lambda u,v:self.sk(j,a+(b-a)*u,
                        self.vert(a+(b-a)*u,1.423)*(1-v)+v*pi/2),'basalt','engine',None,21,24)
                    continue
            def side(u,v,o=0):
                s=1.557+1.213*u
                t=self.vert(s,1.423)
                return self.sk(j,s,t+v*(1.331-t),o)
            def roof(u,v):return self.sk(j,1.557+1.213*u,1.331+v*(pi/2-1.331))
            sheet('Cowl spine',roof,'basalt','engine',None,21,7)
            q=side(0,1,.031)
            ax=q-side(1,1,.031)
            k='bonnet_'+tag
            joint(k,q,ax,rad(j*102),'engine_access','engine')
            panel=quad(side,.009,.991,.012,.95)
            sheet('Engine cover',panel,'basalt','engine',k,23,21)
            sill(panel,'Hood seam','engine',k)
            for t in [.14,.764]:
                o=q-ax*t
                rod('Cowl pin',o-.053*F,o+.053*F,.012,'steel','engine')
                rod('Cowl ear',o,panel(t,.969),.011,'chrome','engine',k)
                rod('Latch',panel(t,.062,.005),panel(t+.065,.062,.005),.009,'silverblue','engine',k)
            rod('Fire brace',p(2.766,j*.445,1.513),p(1.82,j*.32,1.424),.022,'alloy','engine')
            for t in [1.946,2.522]:
                q=self.sk(j,t,-.508)
                rod('Service cap',q-j*.012*Y,q+j*.008*Y,.038,'seal','engine')
        def loop(t):
            s,w,z,h=t
            return [p(s,w*cos(a),z+h*sin(a)) for a in span(0,tau,30)[:-1]]
        strip('Intake rim',[loop(t) for t in [(1.401,.189,1.247,.114),(.895,.314,1.307,.153),
            (.731,.3,1.335,.14),(.714,.271,1.333,.12)]],'basalt','engine',None,True)
        strip('Ram air',[loop(t) for t in [(.714,.271,1.333,.12),(1.063,.212,1.366,.092)]],
                'jet','engine',None,True,True)
        self.anchor['engine']=p(1.442,-.547,1.708)
    def nosegear(self):
        p=self.p
        self.nosewell(2.092,3.789,.203,.937,1.495)
        a=p(2.381,0,1.241)
        o=p(2.52,0,.22225)
        joint('leg_N',a,Y,rad(80),'gear','gear',motion=[(0,0),(.019,0),(.728,1),(1,1)])
        rod('Trunnion',a-Y*.251,a+Y*.251,.032,'steel','gear')
        def v(t):return a.lerp(o,t)
        rod('Cylinder',a,v(.484),.044,'pearly','gear','leg_N')
        rod('Seal',v(.463),v(.511),.052,'alloy','gear','leg_N')
        rod('Ram',v(.477),v(.652),.029,'silver','gear','leg_N')
        rail('Torque link',[v(.456),v(.556)+.108*F,v(.595)],.013,'steel','gear','leg_N')
        rod('Damper',v(.436)-.081*Y,v(.436)+.081*Y,.016,'alloy','gear','leg_N')
        joint('fork',a,o-a,rad(12),'steer','gear','leg_N')
        rod('Kingpin',v(.636),v(.729),.034,'pearly','gear','fork')
        for j,tag in SIDES:
            rail('Nose fork',[v(.699),v(.752)+j*.12*Y,v(.862)+j*.124*Y,o+j*.124*Y],
                    .019,'pearly','gear','fork')
            rod('Axle spindle',o+j*.088*Y,o+j*.15*Y,.02,'steel','gear','fork')
        self.wheel('wheel_N',o,.22225,.15875,self.cycles,'fork')
    def cockpit(self):
        p=self.p
        for j,tag in SIDES:
            def contour(s):return self.vert(s,2.047)
            def sill_skin(u,v):
                s=2.771+1.579*u
                lo=self.vert(s,self.belly(s,.203)) if s<3.789 else -pi/2
                return self.sk(j,s,lo+(contour(s)-lo)*v)
            for a,b in [(0,1.01799/1.579),(1.018/1.579,1)]:
                sheet('Keel',lambda u,v:sill_skin(a+u*(b-a),v),'basalt','fuselage',None,19,23)
            def upper(u,v,o=0):
                s=2.771+1.579*u
                return self.sk(j,s,contour(s)+v*(pi/2-contour(s)),o)
            def post(v):return 3.336+.458*v
            def side(u,v,o=0):
                s=post(v)+u*(4.35-post(v))
                return self.sk(j,s,contour(s)+(pi/2-contour(s))*v,o)
            # Fan the nose stations to keep the corner post shared and continuous.
            def front(u,v,o=0):
                s=2.771+(.565+.458*v)*u
                return self.sk(j,s,contour(s)+(pi/2-contour(s))*v,o)
            glazed('Windscreen',front,[(.604,.155),(.944,.478),(.917,.995),(.241,.993)],
                   'seal',r=.066,edge_steps=9,rings=9)
            glazed('Side light',quad(side,0,1,0,.55),[(.044,.192),(.823,.147),(.877,.791),(.134,.859)],
                   'seal',r=.189,edge_steps=9,rings=7)
            sheet('Roof',quad(side,0,1,.55,1),'basalt','fuselage',None,14,9)
            self.stripe(j,2.789,4.347,1.234,2.033,None)
            self.mark('PILATUS',lambda u,v:upper(.622+.201*(u if j>0 else 1-u),-.114+.054*v,.009),'pearly')
        self.anchor.update(cockpit=p(3.675,-.802,2.349),windshield=p(3.227,-.373,2.431))
        self.club(1.298,[(3.905,1),(5.402,-1),(6.669,1),(7.964,1)],.409,.253,3.482,(3.806,9.379))
        for j in (-1,1):
            sheet('Flight deck floor',lambda u,v:p(3.11+u*.7,j*(.205+v*.393),1.298),'carbon','cockpit',None,4,3)
            self.garmin(3.6,.169*j,1.947,.133,.085)
            rail('Yoke horn',[p(3.734,.41*j+.124*i,1.973+.085*abs(i)) for i in [-1,-.85,0,.85,1]],.014,'carbon','cockpit')
    def stripe(self,j,a,b,lo,hi,key):
        # Piecewise ribbons in world coordinates, split at every door seal.
        def line(s):
            return 1.32+(s-2.692)*.123
        for s0,s1,z,col,wd,h in [
            (2.79,7.941,lambda s:line(s)-.024,'silverblue',.056,.004),
            (2.79,4.097,line,'citrus',.062,.009),
            (5.41,9.63,lambda s:1.945-(s-5.41)*.14,'citrus',.087,.012),
            (7.873,9.889,lambda s:2.121+(s-7.873)*.114,'citrus',.043,.01),
            (8.89,11.39,lambda s:2.634+(s-8.89)*.151,'citrus',.071,.012)]:
            x0,x1=max(a,s0),min(b,s1)
            if x0>=x1:continue
            if max(z(x0),z(x1))+wd<lo or min(z(x0),z(x1))-wd>hi:continue
            def band(u,v):
                s=x0+u*(x1-x0)
                amp=max(.017,min(1,4*(s-s0)/(s1-s0),3*(s1-s)/(s1-s0)))
                zz=max(lo,min(hi,z(s)+(v*2-1)*amp*wd))
                return self.sk(j,s,self.vert(s,zz),h)
            sheet('Flash',band,col,'fuselage',key,16,3)
    def stairs(self,f):
        p=self.p
        k='airstair'
        a=p(4.655,.791,1.248)
        joint(k,a,F,-rad(148),'cabin_doors','fuselage')
        sheet('Door skin',f,'basalt','fuselage',k,12,20)
        sheet('Door liner',lambda u,v:f(u,v,-.039),'slate','fuselage',k,12,20)
        q=f(.434,.513,.015)
        rod('Handle',q-F*.087,q+F*.087,.012,'silver','fuselage',k)
        for j in (-1,1):
            v=a+j*F*.249
            rod('Hatch pin',v-.036*F,v+.036*F,.012,'steel','fuselage')
            rod('Hatch lug',v,f(.5-j*.394,.021,.006),.012,'silverblue','fuselage',k)
            rod('Mount',v-.027*F,v-.027*F-.206*Y+.038*U,.013,'slate','fuselage')
            rail('Step runner',[f(.5+j*.374,t,-.067) for t in [.054,.293,.515,.73,.917]],.015,'alloy','fuselage',k)
        for i,t in enumerate([.123,.374,.629,.876]):
            v=f(.5,t,-.145)
            # Fixed treads, horizontal with the door fully extended.
            ax=Matrix.Rotation(rad(148),3,F)
            tread=ax@Y
            n=ax@U
            pad('Stair tread',v,F,tread,n,.198,.094,.018,'graphite','fuselage',k)
            rod('Nosing',v+tread*.083-F*.204,v+tread*.083+F*.204,.009,'silver','fuselage',k)
            for j in (-1,1):
                x=v+F*j*.207
                rod('Riser',x,f(.5-j*.36,t,-.029),.012,'silvergrey','fuselage',k)
            for r in (-.052,-.018,.024):
                o=v+tread*r+n*.015
                rod('Anti slip',o-.171*F,o+.171*F,.003,'silvergrey','fuselage',k)
        # Handrail lies flat against the forward stringer when shut.
        v=a+.234*F-.235*Y+.137*U
        for i in (0,1):
            q=v+.723*i*U
            hand='hand'+str(i)
            joint(hand,q,F,rad(37),'cabin_doors','fuselage',k,
                    motion=[(0,0),(.741,0),(1,1)])
            rod('Folding rail',q,q+.337*U,.009,'silver','fuselage',hand)
            rod('Grip pin',q+.337*U,q+.337*U-.054*F,.006,'steel','fuselage',hand)
            rod('Rail pin',q-.019*F,q+.019*F,.007,'steel','fuselage',k)
            rod('Rail foot',q+.018*F,f(.037,.083+.558*i,-.049),.009,'alloy','fuselage',k)
        joint('rail_cap',v+.337*U,F,-rad(37),'cabin_doors','fuselage','hand0',
                motion=[(0,0),(.741,0),(1,1)])
        rod('Handgrip',v+.337*U-.051*F,v+1.06*U-.051*F,.012,'graphite','fuselage','rail_cap')
    def cabin(self):
        p=self.p
        for j,tag in SIDES:
            bays=[(4.35,4.96,'airstair' if j>0 else '',None if j>0 else 4.663),
             (4.96,5.627,'',5.298),(5.627,6.117,'exit' if j<0 else '',5.882),
             (6.117,6.999,'',6.669)]
            bays+=([(6.999,8.349,'freight',7.659)] if j>0 else
                [(6.999,7.876,'',7.658),(7.876,8.349,'',None)])
            for a,b,k,win in bays:
                key=k or None
                mat='basalt' if a<5 else 'silverblue' if a<7 else 'pearly'
                if k=='airstair':lo,hi=1.274,2.624
                elif k=='exit':lo,hi=1.802,2.482
                elif k=='freight':lo,hi=1.295,2.615
                else:lo,hi=1.812,2.511
                def bottom(u,v):
                    s=a+u*(b-a)
                    return self.sk(j,s,-pi/2+v*(pi/2+self.vert(s,lo)))
                def crown(u,v):
                    s=a+u*(b-a)
                    t=self.vert(s,hi)
                    return self.sk(j,s,t+(pi/2-t)*v)
                sheet('Keel',bottom,mat,'fuselage',None,14,17)
                sheet('Roof',crown,mat,'fuselage',None,14,14)
                f=self.wall(j,a,b,lo,hi)
                if k:
                    sill(f,'Jamb','fuselage',None)
                    f=self.wall(j,a+.013,b-.013,lo+.014,hi-.016)
                    if k=='airstair':self.stairs(f)
                    if k=='freight':
                        o=p(7.674,.746,hi+.054)
                        joint(k,o,F,rad(108),'cargo_aft','fuselage')
                        for x in (7.129,8.217):
                            q=p(x,o.y,o.z)
                            rod('Hatch pin',q-.064*F,q+.064*F,.013,'alloy','fuselage')
                            rod('Hatch lug',q,f((x-a)/1.35,.963,-.002),.012,'chrome','fuselage',k)
                            rod('Mount',q-.047*F,q-.047*F-Y*.273,.012,'alloy','fuselage')
                        q=f(.821,.314,.015)
                        rod('Latch',q-.093*F,q+.093*F,.016,'chrome','fuselage',k)
                        sheet('Door lining',lambda u,v:f(u,.539*v,-.035),'suede','fuselage',k)
                    if k=='exit':
                        slide('exit','service_door','fuselage',Y*.223)
                        q=f(.5,.939,.018)
                        rod('Release',q-F*.073,q+F*.073,.014,'scarlet','fuselage',k)
                    sill(f,'Door seal','fuselage',k)
                if win:
                    w=.143/(b-a)
                    x=(win-a)/(b-a)
                    low=(2.031-lo)/(hi-lo)
                    high=(2.408-lo)/(hi-lo)
                    glazed('Cabin light',f,[(x-w,low),(x+w,low),(x+w,high),(x-w,high)],mat,
                        'fuselage',key,r=.218,edge_steps=6,rings=6)
                elif not k:sheet('Rear bulkhead',f,mat)
                if not k:
                    self.stripe(j,a,b,1.26,2.415,None)
                else:
                    self.stripe(j,a+.024,b-.024,lo+.026,hi-.028,k)
                    if k=='exit':self.stripe(j,a,b,1.26,lo-.011,None)
                if not k:sheet('Side trim',lambda u,v:self.wall(j,a,b,1.287,2.014)(u,v,-.033),'suede')
            # Aft pressure shell, flowing dorsal fairing and single ventral fin.
            for a,b in [(8.349,10.135),(10.135,12.248),(12.248,13.546)]:
                sheet('Tail cone',lambda u,v:self.sk(j,a+u*(b-a),pi*(v-.5)),'pearly','fuselage',None,21,32)
            self.stripe(j,8.35,11.41,1.426,2.9,None)
            def reg(u,v):
                s=10.918+.877*(u if j>0 else 1-u)
                return self.sk(j,s,self.vert(s,2.565+.188*v+.047*(s-11.023)),.011)
            self.mark('HB-FSG',reg,'graphite')
            # Soft diagonal sweep below the tailplane.
            def sweep(u,v):
                s=10.881+1.467*u+.387*v
                h0=self.dims(s)[1]
                return self.sk(j,s,self.vert(s,h0+.012+v*(self.dims(s)[2]-h0-.024)),.006)
            sheet('Tail band',sweep,'silverblue','fuselage',None,23,21)
        self.bulk(9.462,'suede')
        self.bulk(13.542,'graphite')
        for s in [4.607,5.817,7.504]:
            oval('Aerial',p(s,0,2.855),(.164,.082,.055),'pearly','fuselage')
        foil('VHF',[(p(6.623,0,2.826),.202),(p(6.856,0,3.136),.081)],-F,Y,'pearly','fuselage')
        foil('Ventral',[(p(9.484,0,1.312),.194),(p(9.811,0,1.032),.063)],-F,Y,'pearly','fuselage')
        self.anchor['fuselage']=p(7.834,-.874,2.379)
    @lru_cache(maxsize=8192)
    def section_at(self,y):
        u=max(0,(y-.84)/6.9)
        return (5.021+.224*u,2.19160839160839-1.25160839160839*u,
               1.124+.09631*y,.188-.078*u,.021-.01*u,rad(1.633-2.623*u))
    def main(self,j,tag):
        p=self.p
        s=6.266
        a=p(5.923,2.30*j,1.302)
        o=p(s,2.265*j,self.r)
        key='leg_'+tag
        angle=-j*rad(81.1)
        turn=Matrix.Rotation(angle,3,F)
        ctr=a+turn@(o-a)
        joint(key,a,F,angle,'gear','gear')
        # Low pressure tyre, aft-swept trailing link and oleopneumatic strut.
        rod('Trunnion',a-.216*F,a+.215*F,.044,'steel','gear')
        q=p(5.804,2.142*j,.562)
        ax=o-.184*j*Y
        rod('Upper link',a,q,.045,'pearly','gear',key,21)
        rail('Brake hose',[a+.044*F-.075*U,q+.057*F,q-.062*U,ax-.023*U],.009,'jet','gear',key)
        rod('Ankle pin',q-.048*Y,q+.048*Y,.046,'alloy','gear',key)
        rail('Trailing link',[q,q-.151*F-.049*U-j*.042*Y,ax],.034,'pearly','gear',key)
        rod('Stub axle',ax-j*.018*Y,o-j*.114*Y,.03,'steel','gear',key)
        hi=a-.11*F-.113*j*Y-.043*U
        def shock(t):return hi.lerp(ax,t)
        rod('Cylinder',hi,shock(.495),.049,'pearly','gear',key,20)
        rod('Seal',shock(.482),shock(.527),.052,'steel','gear',key)
        rod('Ram',shock(.526),ax,.029,'silver','gear',key)
        rod('Fork brace',a+.073*F,hi-.189*U,.037,'alloy','gear',key)
        self.wheel('wheel_'+tag,o,self.r,.216,self.cycles,key)
        def skin(x,y,z=0):return self.section(y,x,j,-1,z)
        def roof(x,y):return self.section(y,x,j,1,-.009)
        def inner(x):
            return abs(ctr.y)-math.sqrt(max(0,.357**2-(x-s)**2)) if x>=s-.357 else abs(ctr.y)+.007
        def far(x):return 2.471-.009*((x-6.052)/.581)**2
        xs=span(5.604,s-.357,12)[:-1]+[s-.357*cos(t) for t in span(0,pi,43)]
        def cut(y):return self.cut(y)-.009
        ys=span(0,2.698,28)
        self.panel_strip('Forward spar',j,ys,lambda y:self.section_at(y)[0],5.604,'pearly',n=26)
        self.panel_strip('Rear spar',j,ys,6.623,cut,'pearly',n=6)
        strip('Wing crown',[[self.section(y,x,j,1) for x in span(5.604,6.623,22)] for y in ys],'pearly','wing')
        for fn in (inner,far):
            strip('Arch wall',[[skin(x,fn(x)),roof(x,fn(x))] for x in xs],'slate','gear')
        for x in (xs[0],xs[-1]):
            strip('Arch wall',[[skin(x,y),roof(x,y)] for y in span(inner(x),far(x),13)],'slate','gear')
        strip('Arch roof',[[roof(x,y) for y in span(inner(x),far(x),12)] for x in xs],'jet','gear')
        for fn,bw in [(inner,0),(far,2.698)]:
            strip('Belly',[[skin(x,y) for y in span(fn(x),bw,10)] for x in xs],'pearly','wing')
        # The aft half follows the tyre arc. Keep the upper arch over
        # the trunnion but return the skin on either side of the narrow shin.
        def rear(x):
            return abs(ctr.y)+.059+math.sqrt(max(0,.367**2-(x-s)**2))
        back=[6.251]+[x for x in xs if x>6.251]
        strip('Wheel surround',[[skin(x,y) for y in span(rear(x),far(x),9)] for x in back],'pearly','wing')
        strip('Arch flange',[[skin(x,rear(x)),roof(x,rear(x))] for x in back],'slate','gear')
        strip('Wheel surround',[[skin(x,y) for y in span(inner(x),far(x),9)]
               for x in [5.604,5.663]],'pearly','wing')
        strip('Wheel surround',[[skin(x,y) for y in span(2.445-.014*((x-5.957)/.303)**2,far(x),3)]
               for x in span(5.663,6.251,20)],'pearly','wing')
        # Wheel is left uncovered. The single scalloped leg door ends
        # against the circular tyre opening when viewed from below.
        def stow(x,y,z=0):
            return a+turn.transposed()@(skin(x,y,z)-a)
        def cuff(x):
            lo=abs(ctr.y)+.021+math.sqrt(max(0,.368**2-(x-s)**2))
            return [stow(x,y,h-.013*max(0,(y-2.049)/.335)) for h in (-.003,.008) for y in
                span(lo,max(lo+.012,2.404-.014*((x-5.957)/.303)**2),9)[::1 if h<0 else -1]]
        strip('Shin fairing',[cuff(x) for x in span(5.671,6.243,28)],'pearly','gear',key,True,True)
        for t in [.279,.511]:
            b=a.lerp(q,t)
            rod('Cuff clamp',b,stow(5.898,2.281-t*.714,.002),.015,'steel','gear',key)
        if j>0:self.anchor['gear']=o
    def cut(self,y):
        return 6.89-.088*y-.061*max(0,y-2.698)
    def flap(self,j,tag):
        # Three supports on a single full-span Fowler panel. The aft part
        # of each fairing travels with its arm. The front part stays put.
        a,b=.988,5.312
        def station(y):return self.section(y,self.cut(y)+.037,j,0)
        o=station(a)
        ax=(station(b)-o).normalized()*j
        key='flap_'+tag
        delta=-F*.274-U*.093
        joint(key,o,ax,rad(-40),'flaps','wing')
        d.RIG[key]['travel']=delta
        self.panel_strip('Fowler',j,span(a,b,28),lambda y:self.cut(y)+.017,
               lambda y:sum(self.section_at(y)[:2]),'pearly',key,n=15)
        for y in [1.205,3.182,5.041]:
            b0=station(y)
            q=b0-.156*U
            # Three track covers have a split below the wing slot.
            def section(t):
                r=.064*math.sqrt(max(.003,1-((t+.075)/.356)**2))
                return [q-t*F+.084*U*max(-t,0)+r*(Y*cos(w)+U*.935*sin(w)) for w in span(0,tau,15)[:-1]]
            strip('Track forward',[section(t) for t in span(-.142 if y<1.8 else -.429,-.041,17)],'cloud','wing',None,True,True)
            strip('Track aft',[section(t) for t in span(.024,.28,15)],'pearly','wing',key,True,True)
            rod('Bracket',q+.097*F,q+.121*F+.134*U,.021,'skyblue','wing')
            rod('Follower',q-.089*F,b0-.094*F,.02,'steel','wing',key)
            # Path of a pin fixed to the moving flap, with parallel rails.
            pin=q-.013*F
            def guide(t):
                return o+Matrix.Rotation(rad(-40*t),3,ax)@(pin-o)+delta*t
            for side in [-1,1]:
                rail('Guide',[guide(t)+side*Y*.081 for t in span(-.188,1.159,14)],.007,'alloy','wing')
                rod('Flap arm',q+.115*F,guide(-.188)+side*Y*.081,.009,'steel','wing')
            rod('Roller pin',pin-Y*.071,pin+Y*.071,.009,'steel','wing',key)
    def wing(self):
        p=self.p
        for j,tag in SIDES:
            self.main(j,tag)
            def le(y):return self.section_at(y)[0]
            def te(y):return sum(self.section_at(y)[:2])
            self.panel_strip('Outer wing',j,span(2.698,7.74,34),le,lambda y:self.cut(y)-.009,'pearly',n=28)
            self.panel_strip('Root',j,span(0,.967,6),lambda y:self.cut(y)-.009,te,'cloud')
            self.panel_strip('Tip fairing',j,span(7.669,7.74,4),lambda y:self.cut(y)-.009,te,'pearly')
            self.flap(j,tag)
            # Each Flettner tab is geared against the aileron. The left one
            # has independent pilot trim superimposed on the geared motion.
            a,b=5.352,7.641
            def pt(y):return self.section(y,self.cut(y),j,0)
            k='aileron_'+tag
            ax=(pt(b)-pt(a))*j
            joint(k,pt(a),ax,rad(j*21),'ailerons','wing',
                motion=[(-1,-.722 if j>0 else -1),(0,0),(1,1 if j>0 else .722)])
            for y in (5.46,7.53):control_bearing(pt(y),ax,F,k,'wing')
            def edge(y):return te(y)-.081
            for lo,hi,tab in [(a,5.849,False),(5.849,6.732,True),(6.732,b,False)]:
                self.panel_strip('Aileron',j,span(lo,hi,7),lambda y:self.cut(y)+.014,
                                 edge if tab else te,'pearly',k,n=11)
            def pin(y):return self.section(y,edge(y)+.007,j,0)
            pivot=pin(5.849)
            v=j*(pin(6.732)-pivot)
            tab='balance_'+tag
            joint(tab,pivot,v,rad(-j*9),'ailerons','wing',k)
            for y in (5.938,6.593):control_bearing(pin(y),v,F,tab,'wing',k,.0035)
            if j>0:
                joint('roll_tab',pivot,v,rad(12),'roll_trim','wing',tab)
                tab='roll_tab'
            self.panel_strip('Balance tab',j,span(5.868,6.719,9),lambda y:edge(y)+.014,te,'alloy',tab,n=8)
            for face in [-1,1]:
                sheet('Boot',lambda u,v:self.section(.903+6.761*u,le(.903+6.761*u)+v*.147,j,face,face*.004),
                      'jet','wing',None,38,11)
            def tip(t,u,f):
                ch=.94-.58*t
                return p(le(7.74)+.872*t+u*ch,j*(7.74+.388*t),
                     1.869+.056*t+.384*t*t+f*ch*d.naca(u,.089))
            strip('Winglet',[[tip(t,.5-.5*cos(a),1 if a<pi else -1) for a in span(0,tau,35)[:-1]]
                        for t in span(0,1,17)],'cloud','wingtip',None,True,True)
            q=tip(1,.246,0)
            oval('Light',q,(.088,.012,.023),'red' if j>0 else 'green','wingtip')
            if j<0:
                q=p(5.433,-7.547,1.863)
                oval('Radar',q,(.477,.213,.214),'graphite','wingtip')
        self.anchor.update(wing=p(5.699,-3.844,1.716),wingtip=p(5.764,-7.75,1.873))
    def tail(self):
        p=self.p
        def le(h):
            return c.profile([(2.857,7.721),(2.946,9.412),(3.114,10.774),
                        (3.299,11.929),(4.002,12.689),(4.156,12.916)],h)[0]
        def shaft(h):return 12.539+.454*(h-2.152)
        def pt(h,u,j,gap=0):
            chord=shaft(h)-le(h)-.016
            return p(le(h)+u*chord,j*(.003+min(.147,d.naca(u,.124)*chord)+gap),h)
        strip('Fin',[[pt(h,.5-.5*cos(v),1 if v<pi else -1) for v in span(0,tau,41)[:-1]]
                      for h in span(2.857,4.156,38)],'pearly','vstab',None,True,True)
        # Rear fillet and actuator spine support the variable-incidence tail.
        for j in [-1,1]:
            sheet('Fin sash',lambda u,v:pt(3.037+.957*u,.225+.524*v,j,.008),'silverblue','vstab',None,19,14)
            def badge(u,v):
                h=3.149+.776*(u if j>0 else 1-u)
                s=12.43+.763*(h-3.149)-.211*v
                return pt(h,(s-le(h))/(shaft(h)-le(h)-.016),j,.013)
            self.mark('PC-12',badge,'graphite','vstab')
        # Fillet under the swept fin, stopping ahead of the rudder post.
        def tail_root(h):
            leading=11.856
            chord=shaft(h)-leading-.022
            return p(leading+.25*chord,0,h),chord
        foil('Fin root',[tail_root(h) for h in span(2.229,2.993,11)],-F,Y,'pearly','vstab',tc=.309)
        def edge(h):return 13.196+.328*(h-2.152)
        axis=U-.454*F
        joint('rudder',p(shaft(2.152),0,2.152),axis,rad(26),'rudder','vstab')
        for lo,hi,t in [(2.412,2.766,0),(2.766,3.536,1),(3.536,3.947,0)]:
            def row(h):
                c=edge(h)-shaft(h)-.016-.105*t
                return p(shaft(h)+.016+c/4,0,h),c
            foil('Rudder',[row(h) for h in span(lo,hi,9)],-F,Y,'pearly','vstab','rudder',tc=.125)
        for h in (2.582,3.867):control_bearing(p(shaft(h),0,h),axis,F,'rudder','vstab',r=.007)
        def tip(h):return p(edge(h)-.099,0,h)
        axis=tip(3.518)-tip(2.784)
        joint('ruddertrim',tip(2.784),axis,rad(15),'yaw_trim','vstab','rudder')
        foil('Yaw trim',[(tip(h)-F*.031,.093) for h in (2.784,3.518)],-F,Y,'cloud','vstab','ruddertrim')
        for h in (2.835,3.427):control_bearing(tip(h),axis,F,'ruddertrim','vstab','rudder',.003)
        # Fairing is stationary. Both elevator halves are children of the
        # all-moving stabilizer trim pivot, leaving the rudder below.
        o=p(13.218,0,4.119)
        oval('Tail housing',o,(.731,.174,.141),'pearly','vstab')
        rod('Trim shaft',o-Y*.235,o+Y*.235,.026,'steel','hstab')
        joint('stabilizer',o,Y,rad(5),'trim','hstab')
        joint('elevator',p(13.939,0,4.119),Y,rad(24),'elevators','hstab','stabilizer',
               motion=[(-1,-.667),(0,0),(1,1)])
        for j,tag in SIDES:
            def start(y):
                s=12.538+.118*y+.374*(max(0,y-1.971)/.629)**2
                c=13.926-s
                return p(s+.25*c,y*j,4.119),c
            foil('Stabilizer',[start(y) for y in span(.19,2.6,24)],-F,U,'pearly','hstab','stabilizer',.141)
            rail('Boot',[start(y)[0]+F*start(y)[1]*.25 for y in span(.231,2.56,20)],
                    .014,'jet','hstab','stabilizer')
            def aft(y):
                c=.449-.111*((y-.217)/2.387)**3
                return p(13.951+.25*c,j*y,4.119),c
            foil('Elevator',[aft(y) for y in span(.217,2.6,18)],-F,U,'pearly','hstab','elevator')
            for y in (.271,2.188):
                control_bearing(p(13.939,y*j,4.119),Y,F,'elevator','hstab','stabilizer',.006)
        self.anchor.update(vstab=p(12.633,-.146,3.522),hstab=p(13.677,-1.867,4.21))

def build(stage):
    g=Pro(stage)
    g.paint()
    g.nose()
    g.nosegear()
    g.cockpit()
    g.cabin()
    g.wing()
    g.tail()
    g.finish_aircraft('pc12pro','Pilatus PC-12 PRO / PC-12/47G',fixed=False,clock=turbine_track,
              takeoffFlaps=15/40,betaProp=True,propellerBlades=5)
