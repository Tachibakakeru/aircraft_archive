"""Dassault Falcon 6X, 8X and 10X. Separate longitudinal sections, deck
and window stations, knee locations, wings and tail structures in metres.
The public engineering/photographic basis is in models/blender/README.md.
"""
from falcon_classic import *

class Modern(Classic):
    tri=False
    tyre_sides=48
    # Retain the circumferential and airfoil sampling. Remove redundant
    # stations on ruled panels; the tail tip and root need closer spacing.
    target_samples=15
    seat_ratio=.158
    port_ratio=.185
    rail_lug=.368
    rail_gap=.086
    cheek_width=.102
    loop_x=.139
    collar=.052
    prototype=False
    ladder=True
    nose_height,nose_tire,deck=1.576,.2032,1.214
    risers=8
    tire_width,dual_offset=.2667,.193
    leg_offset=.429
    def paint(self):
        super().paint()
        for name,col in dict(scarlet=(.636,.016,.052),flame=(.84,.034,.047),
                 olive=(.236,.343,.301),dural=(.456,.542,.477),cyan=(.043,.329,.342),
                 zinc=(.647,.611,.501),warm=(.545,.332,.316),dove=(.319,.373,.455),
                 vapour=(.188,.276,.374),deep=(.005,.019,.053)).items():
            d.M[name]=c.material(name,col,.414)
    def flight_deck(self,s,z):
        if self.prototype:
            self.display_well(s,z+.836,[(i*.382,0,.177,.157) for i in (-1.5,-.5,.5,1.5)])
            for i in range(4):self.garmin(s+.043,(i-1.5)*.373,z+.529,.159,.11)
        else:
            self.display_well(s,z+.819,[(-.457,0,.184,.143),(0,.063,.173,.129),
                       (0,-.221,.161,.12),(.457,0,.184,.143)])
        for j in (-1,1):
            a=self.p(s,j*.554,z+1.035)
            pad('HUD frame',a,F,Y,U,.013,.144,.009,'gunmetal','cockpit')
            rod('HUD support',a+.139*Y,a+.139*Y-.222*F+.317*U,.009,'titanium','cockpit')

    def nose(self):
        p=self.p
        a,b,w,x=self.ng
        x0,x1=self.brow
        end=self.entry[0]
        factor=self.brow[0]/2.02
        for j,tag in SIDES:
            for l,r in ((.001,.14),*(([(.14,.934),(.934,a)]) if self.prototype else [(.14,a)]),(a,x0),(x0,x1),(x1,b),(b,end)):
                self.section_band(j,l,r,lambda s:self.vert(s,self.belly(s,w)) if a<=l<b else -pi/2,
                     (lambda s:self.vert(s,self.dims(x0)[2])) if l>=x0 else pi/2,'white',12,21)
            self.section_band(j,x1,end,lambda s:self.vert(s,self.dims(x1)[2]),pi/2,'white',15,17)
            s0=x0-.198
            rail('Radome joint',[self.sk(j,s0,q,.003) for q in span(self.vert(s0,self.belly(s0,w)),pi/2,37)],.003,'silvergrey','fuselage')
            for q in (.06,.644,1.29):
                rail('Diverter',[self.sk(j,s,q,.005) for s in span(s0*.128,s0-.018,23)],.0029,'silver','fuselage')
            for dx,z in ((.17,-.253),(.018,-.697),(.54,-.944)):
                x2=x0+dx*factor
                a0=self.sk(j,x2,self.vert(x2,self.dims(x0)[2]+z),.005)
                oval('Port',a0,(.045,.017,.049),'titanium','cockpit')
                rod('Pitot',a0,a0+.102*j*Y,.013,'silver','cockpit')
                rod('Probe',a0+.102*j*Y,a0+.113*j*Y+F*.156,.009,'chrome','cockpit')
            for s in (x0+.86,x0+1.24):
                nut(self.sk(j,s,.135,.008),Y*j,.018,'titanium','cockpit')
            self.ribbons(j,x0+.42,end)
            if not self.prototype:
                def paint(u,v):
                    s=end-.603+.353*(u if j>0 else 1-u)
                    return self.sk(j,s,self.vert(s,self.dims(x0)[2]-.617+.246*v),.011)
                self.mark(self.title,paint,'midnight' if self.tri else 'scarlet')
        self.bulk(.002,'white')
        # Four windows meet at the centre post. Use projected widths to
        # reproduce the narrower upper edge and the swept, rising side panes.
        from functools import lru_cache
        @lru_cache(None)
        def row(v):
            s=x0+(x1-x0)*v
            z=self.dims(s)[2]
            xx=[s+(end-s)*t*t for t in span(0,1,77)]
            return z,xx,[self.sk(1,v,self.vert(v,z)).y for v in xx]
        for j,tag in SIDES:
            def part(u,v,o=0):
                z,xx,ww=row(v)
                boundary=self.front[0]-v*self.front[1]
                width=u*boundary
                s=float(np.interp(width,ww,xx))
                return self.sk(j,s,self.vert(s,z),o)
            glazed('Windscreen',part,[(.046,.063),(.943,.058),(.919,.931),(.065,.939)],
                'white',r=.099,edge_steps=8,corner_steps=5,rings=9,border_steps=8)
            def side(u,v,o=0):
                z,xx,ww=row(v)
                boundary=self.front[0]-v*self.front[1]
                start=float(np.interp(boundary,ww,xx))
                s=start+(end-start)*u
                return self.sk(j,s,self.vert(s,z),o)
            glazed('Side light',side,[(.014,.064),(.779,.14),(.573,.816),(.017,.919)],
                  'white',r=.151 if self.tri else .196,edge_steps=8,corner_steps=5,rings=8,border_steps=6)
        # Sensor fairing and recessed forward glass below the brow.
        if self.prototype:
            self.anchor.update(windshield=p(x0+.21,-.58,3.361),cockpit=p(x1+.707,-1.089,3.426))
            self.nosegear()
            return
        def padcam(u,v):
            s=x0-.36+.264*v
            return self.sk(1 if u>.5 else -1,s,pi/2-.384*abs(u-.5),.056)
        sheet('Camera fairing',padcam,'silvergrey','cockpit',None,14,8)
        for u in (0,1):
            strip('Cheek',[[padcam(u,v),padcam(u,v)-.091*U] for v in (0,1)],'white','cockpit')
        o=padcam(.5,0)
        squash('Vision aperture',o-.027*U,.049,.146,.061,'jet')
        for y in (-.063,0,.063):
            nut(o+.047*F-.029*U+y*Y,F,.023,'slate','cockpit')
        self.anchor.update(windshield=p(x0+.219,-.469,self.dims(x0)[2]+.261),
                    cockpit=p(x1+.762,-1.049,self.dims(x0)[2]+.277))
        self.nosegear()
    def ribbons(self,j,a,b,k=None):
        if self.prototype:return
        def f(s):
            return self.belt-.562+.442*math.exp(-((s-self.entry[0]+.553)/1.154)**2)-.128*sin(.193*s)
        self.trim_band(j,a,b,f,lambda s:f(s)+.028,'deep',k,nu=9,nv=1)
        if a>=self.entry[1]:
            def g(s):return self.belt-.564-.318*math.exp(-((s-self.entry[1]-.993)/.459)**2)
            self.trim_band(j,a,b,g,lambda s:g(s)+.016,'scarlet',k,nu=14,nv=1)
    def sweep(self,j):
        # Painted ellipses track the curved fuselage, leaving clear glass
        # on both the 6X and 8X demonstrators.
        point=self.windows[-1]
        z=self.belt
        for v,col in enumerate(('scarlet' if self.tri else 'midnight','titanium')):
            def band(u,t):
                phi=(t-.5)*2.312
                s=point+.376+.365*v+.367*u*cos(phi)-3.454*(1-cos(phi))
                if j>0 and self.tri:s=point+(s-point)*.542
                return self.sk(j,s,self.vert(s,z+sin(phi)*(.861+v*.108+.014*u)),.013)
            sheet('Arc',band,col,'fuselage',None,6,45)
    def floor_line(self,s):
        a=self.entry[1]
        b=self.hatch[0]
        return float(np.interp(s,[a,a+2.213,b-1.14,b,b+.938,self.fair_end],
                                [-pi/2,-.719,-.617,-1.045,-1.153,-pi/2]))
    def crown_cut(self,s):
        if self.tri:
            u=min(1,max(0,(s-self.hatch[0])/.266),max(0,(21.307-s)/.502))
            return pi/2-u*math.asin(.524/self.dims(s)[0])
        return pi/2
    def cabin(self):
        p=self.p
        a,b,z,h=self.entry
        b0,b1,z0,z1=self.hatch
        self.club(z+.073,[(self.station,1)]+self.seats,.621 if self.tri else .687,.236,
                  self.station-.544,(b+.022,b0-.294),throttles=3 if self.tri else 1 if self.prototype else 2,
                  single_lever=self.prototype,side_sticks=True)
        strip('Threshold',[[p(s,y,z+.069) for y in (-.722,.622)] for s in (a-.094,b+.022)],'slate','cockpit')
        self.bulk(b0-.279,'frost')
        self.stairs()
        self.baggage()
        for j,tag in SIDES:
            self.section_band(j,a,b,-pi/2,lambda s:self.vert(s,z),'white',7,9)
            self.section_band(j,a,b,lambda s:self.vert(s,h),pi/2,'white',9,10)
            if j<0:
                sheet('Skin',self.wall(j,a,b,z,h),'white')
                self.ribbons(j,a,b)
            last=b
            for i,win in enumerate((*self.windows,0)):
                ex=(j<0 or self.prototype) and i==self.exit_index
                end=(self.windows[i+1]+win)*.5 if i+1<len(self.windows) else (win+.361 if win else b0)
                lo,hi=(self.belt-.508,self.belt+.511) if ex else (self.belt-.273,self.belt+.272)
                self.section_band(j,last,end,self.floor_line,lambda s:self.vert(s,lo),'white',3,12)
                self.section_band(j,last,end,lambda s:self.vert(s,hi),pi/2,'white',3,10)
                key=None
                f=self.wall(j,last,end,lo,hi)
                if ex:
                    key='exit_'+tag
                    slide(key,'service_door','fuselage',-j*Y*.237+.008*U)
                    f=self.port(key,j,last,end,lo,hi)
                    a1=f(.388,.798,.009)
                    rod('Exit handle',a1,a1-F*.124,.009,'ruby','fuselage',key)
                if win:
                    x=(win-last)/(end-last)
                    w=self.light/(end-last)
                    if ex:x=.5;w=self.light/(end-last)
                    q,l=(.312,.69) if ex else (.147,.853)
                    glazed('Cabin light',f,[(x-w,q),(x+w,q),(x+w,l),(x-w,l)],'white','fuselage',key,
                           r=.49,edge_steps=1,corner_steps=5,rings=2,border_steps=2)
                else:sheet('Skin',f,'white')
                if not ex:self.ribbons(j,last,end)
                last=end
            self.section_band(j,b0,b1,self.floor_line,lambda s:self.vert(s,z0),'white',8,11)
            self.section_band(j,b0,b1,lambda s:self.vert(s,z1),self.crown_cut,'white',7,14)
            if j<0:sheet('Skin',self.wall(j,b0,b1,z0,z1),'white')
            for x,y in ((b1,self.fair_end),(self.fair_end,self.body[-1][0])):
                self.section_band(j,x,y,self.floor_line,self.crown_cut,'white',23,23)
            if not self.prototype:self.sweep(j)
            s=self.main[0]-4.146
            q=self.sk(j,s,self.floor_line(s)+.117,.001)
            oval('Light cover',q,(.298,.079,.107),'titanium','fuselage')
            oval('Landing light',q+.02*j*Y,(.242,.069,.09),'frost','fuselage')
        if not self.tri and not self.prototype:
            s=b+.372
            o=p(s,0,self.dims(s)[2]+.006)
            oval('Skylight seal',o,(.281,.199,.022),'jet','fuselage')
            oval('Skylight',o+.019*U,(.245,.169,.015),'satinblue','fuselage')
        for s in (b+1.619,b0-1.843):
            foil('Antenna',[(p(s,0,self.dims(s)[2]-.033),.203),
                 (p(s+.091,0,self.dims(s)[2]+.166),.105)],-F,Y,'white','fuselage')
        self.bulk(self.body[-1][0],'white')
        self.anchor['fuselage']=p(self.windows[0],-1.153,2.341)



    def section_at(self,y):
        le,te,s1,s2,d1,d2,y1,z,h,th=self.plan
        v=y-h
        out=max(y-y1,0)
        x=le+s1*(v-out)+s2*out
        x1=te+d1*(v-out)+d2*out
        return x,x1-x,z+self.dihedral*max(0,v),th-.003*y,.012,.019-.0027*y

    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        y0,y1=self.apron[4]+.066,self.plan[6]
        if self.tri:
            y2,y3,slats=9.267,12.428,(20,35,35)
            brakes,up,down=(50,80,30),25,25
            hinges=[(2.982,4.191),(5.112,6.919,8.925)]
        elif self.prototype:
            y2,y3,slats=11.663,15.371,(22,28,28,28)
            brakes,up,down=(44,44,42,42,36,32),25,18
            hinges=[(3.69,4.993),(6.282,8.312,10.837)]
        else:
            y2,y3,slats=8.801,11.210,(30,30,30)
            brakes,up,down=(40,35),35,20
            hinges=[(3.114,4.877)]
        def c0(y):return le(y)+.442-.021*max(0,y-y0)
        def cut(y):return .767*te(y)+.233*le(y)
        def spar(y):return cut(y)-.124*(te(y)-le(y))
        for j,tag in SIDES:
            v=self.plan[8]
            self.panel_strip('Wing root',j,span(self.apron[2]-.045,v+.114,8),le,c0,n=11)
            ends=[v+.14]+span(y1,y3,len(slats)-1)
            for i,(a,b,angle) in enumerate(zip(ends,ends[1:],slats),1):
                if i>1:self.panel_strip('Slat fence',j,[a-.009,a+.008],le,c0,n=9)
                a,b=a+.084,b-.072
                def shaft(y):return self.section(y,c0(y)-.034,j,0)
                ax=j*(shaft(b)-shaft(a)).normalized()
                key='slat_'+str(i)+tag
                joint(key,shaft(a),ax,rad(angle),'slats','wing')
                # Slat tracks are parallel to the airframe station planes.
                d.RIG[key]['travel']=.136*F-.064*U-.016*j*Y
                self.panel_strip('Slat',j,span(a,b,6),le,lambda y:c0(y)-.026,'chrome',key,n=14)
                for v in span(a+.209,b-.208,4 if i==2 else 3):
                    at=shaft(v)+.017*F
                    rod('Track roller',at-.064*j*ax,at+.064*j*ax,.026,'steel','wing',key)
            i=0
            for n,(l,r) in enumerate(((y0,y1),(y1,y2)),1):
                self.panel_strip('Wing',j,span(l,r,8),c0,spar,'white',n=21)
                count=(2 if n==1 else 4) if self.prototype else (n if self.tri else 1)
                edges=span(l,r,count)
                for lo,hi in zip(edges,edges[1:]):
                    self.jet_spoiler(j,tag,lo+.051,hi-.059,spar,cut,'brake_'+str(i+1)+tag,'spoilers',brakes[i],setback=.036 if self.prototype else .014)
                    i+=1
                    for y in (lo,hi-.019):
                        self.panel_strip('Web',j,[y,y+.019],spar,cut,'silver',n=6)
                def hinge(y):return self.section(y,cut(y),j,0)
                a,b=l+(.183 if n==1 and self.prototype else .114 if n==1 else .058),r-.04
                ax=j*(hinge(b)-hinge(a)).normalized()
                if n>len(hinges):
                    # The outboard flaperon combines lift and differential roll.
                    key='camber_'+tag
                    roll='mix_'+tag
                    joint(key,hinge(a),ax,-rad(35),'flaps','wing')
                    joint(roll,hinge(a),ax,j*rad(5),'ailerons','wing',key)
                    self.panel_strip('Flaperon',j,span(a,b,7),lambda y:cut(y)+.039,te,'white',roll,n=17)
                    for u in (.129,.373,.628,.851):
                        y=a+(b-a)*u
                        pin=hinge(y)
                        rod('Trunnion sleeve',pin-.066*ax,pin+.066*ax,.012,'steel','wing',key)
                        rod('Flaperon eye',pin+.078*j*ax,pin+.078*j*ax-.081*(F-ax*F.dot(ax)),.012,'alloy','wing',roll)
                else:
                    full=40 if self.tri or self.prototype else 48
                    key=self.linkage(j,str(n)+tag,hinge(a),ax,stations=hinges[n-1],full=full,
                          gain=((2.89 if n==1 else 2.224) if self.prototype else (1.98 if n==1 else 1.471)),finish='white',dark='alloy')
                    self.panel_strip('Fowler panel',j,span(a,b,6),lambda y:cut(y)+.033,te,'white',key,n=17)
            self.panel_strip('Outboard spar',j,span(y2,y3,6),c0,cut,n=19)
            a,b=y2+.043,y3-.124
            def pin(y):return self.section(y,cut(y)+.012,j,0)
            ax=j*(pin(b)-pin(a)).normalized()
            key='aileron_'+tag
            ratio=down/up
            joint(key,pin(a),ax,rad(up*j),'ailerons','wing',
                    motion=[(-1,-ratio if j==1 else -1),(0,0),(1,1 if j==1 else ratio)])
            self.panel_strip('Aileron',j,span(a,b,5),lambda y:cut(y)+.049,te,'white',key,n=11)
            for y in (a+.08,a+.998,b-.115):
                control_bearing(pin(y),ax,F,key,'wing',r=.004)
            for y in span(a+.094,b-.091,14):
                s=cut(y)-.147
                bars('Vortex generator',[self.section(y,s,j,1),self.section(y+.01,s+.055,j,1),
                    self.section(y+.01,s+.055,j,1,.023),self.section(y,s+.005,j,1,.007)],'silver','wing')
            self.panel_strip('Outer rib',j,span(b+.023,y3,6),cut,te,part='wingtip',n=6)
            def winglet(t):
                # Rounded upsweep, different cant, toe and chord reduction on each wing.
                if self.tri:
                    curve=[(0,0,0,0,1,0),(.305,.305,.016,.319,.924,.126),
                           (.68,.546,.305,.775,.684,1.073),(1,.707,.916,1.543,.214,1.334)]
                elif self.prototype:
                    curve=[(0,0,0,0,1,0),(.179,.475,.055,.221,.861,.251),
                           (.35,.785,.238,.486,.653,.733),(.71,1.147,.981,1.291,.443,1.185),
                           (1,1.423,1.557,1.982,.076,1.025)]
                else:
                    curve=[(0,0,0,0,1,0),(.181,.437,.02,.302,.858,.128),
                           (.393,.891,.167,.641,.701,.527),(.797,1.524,.855,1.514,.305,.893),
                           (1,1.753,1.147,1.804,.112,.929)]
                dy,z,rise,cx,ang=c.profile(curve,t)
                ch=(te(y3)-le(y3))*cx
                root=self.section(y3,le(y3),j,0)-rise*F+j*dy*Y+z*U
                normal=U*cos(ang)-Y*j*sin(ang)
                return [root-ch*u*F+normal*ch*sign*d.naca(u,.088) for sign,x,y in
                         ((1,0,pi),(-1,pi,0)) for u in [.5-.5*cos(v) for v in span(x,y,17)]]
            sections=[winglet(t) for t in span(0,1,31)]
            strip('Blended winglet',sections,'white','wingtip',None,True,True)
            rail('Winglet cap',[s[0] for s in sections],.008,'silver','wingtip')
            q=sections[6][0]-.117*F
            oval('Position light',q,(.127,.055,.041),'ruby' if j>0 else 'emerald','wingtip')
            oval('Strobe',q-.084*F,(.032,.032,.041),'white','wingtip')
        self.anchor.update(wing=self.section(3.309,le(3.309)+.081,-1,1),wingtip=sections[18][0])



    def engines(self):
        p=self.p
        if self.tri:
            x,y,z,end=16.072,1.874,3.059,19.754
            a,b,d0=x+.553,x+2.353,end-.561
            fan=.418
            shell=[(x,.465),(x+.066,.537),(x+.212,.58),(a,.594),(a+.792,.62),
                   (b,.563),(d0-.264,.494),(d0,.46),(end,.391)]
            blades,rpm,reg=22,541,'F-WWQA'
        elif self.prototype:
            x,y,z,end=21.516,2.504,3.551,26.881
            a,b,d0=x+.794,x+3.138,end-1.473
            fan=.664
            shell=[(x,.749),(x+.073,.839),(x+.331,.963),(a,.993),(a+.923,.998),
                   (b,.94),(d0-.343,.905),(d0,.846)]
            blades,rpm,reg=24,445,'F-WINS'
        else:
            x,y,z,end=16.823,2.172,3.266,21.451
            a,b,d0=x+.644,x+2.741,end-1.386
            fan=.5588
            shell=[(x,.634),(x+.077,.725),(x+.281,.819),(a,.872),(a+.731,.881),
                   (b,.841),(d0-.353,.782),(d0,.706)]
            blades,rpm,reg=20,488,'F-WAVE'
        for j,tag in SIDES:
            def skin(s,t,o=0):
                r=c.profile(shell,s)[0]+o
                delta=(.039 if self.tri else .062)*math.exp(-((s-a-.417)/.86)**2)
                return p(s,j*(y+r*cos(t)),z+r*sin(t)-delta*max(0,-sin(t))**2)
            for lo,hi,n,col in [(x,x+.132,8,'chrome'),(x+.132,a,6,'white'),(b,d0,7,'white')]:
                part_ring('Fairing',skin,dense(lo,hi,shell,n),col,steps=48)
            strip('Inlet',[[p(s,j*(y+r*cos(t)),z+r*sin(t)-q*max(0,-sin(t))**2)
                      for t in span(0,tau,48)[:-1]]
                    for s,r,q in [(x,shell[0][1],.014),(x+.018,fan+.029,.009),(x+.099,fan+.013,0)]],
                    'chrome','engine',None,True)
            part_ring('Acoustic liner',lambda s,t:p(s,y*j+(fan+.013)*cos(t),z+(fan+.013)*sin(t)),
                      [x+.099,a+.113],'gunmetal')
            self.fan_stage(tag,p(a+.024,y*j,z),fan,blades,rpm,
                        cone=.264 if self.prototype else .336,finish='gunmetal' if self.prototype else 'silvergrey',
                        sweep=.181 if self.tri else .384,swirl=self.prototype)
            self.cowl_access(tag,j,a,b,skin,skin((a+b)/2,1.122,.032),
                           .088 if self.tri else .13,'white',71)
            def mark(u,v):
                return skin(a+.241+(u if j>0 else 1-u)*(b-a-.455),-.081+.389*v,.009)
            self.mark(reg,mark,'midnight' if self.prototype else 'titanium','engine','cover_'+tag)
            for i in range(4):
                nut(skin(x+.19+.047*i,-.594,.008),Y*j,.008,'gunmetal','engine')
            for i in range(2):
                o=skin(x+.156,-.849+.079*i,.005)
                rod('Scoop',o,o-.239*F,.023,'titanium','engine')
            length=end-x
            foil('Pylon',[(p(x+length*(.286+.113*v),j*(.854+(y-.854-fan-.038)*v),z-.176+.142*v),
                   (.648-.266*v)*length) for v in span(0,1,15)],-F,U,'white','engine',tc=.109)
            if self.tri:
                part_ring('Nozzle',skin,[d0,end-.057],'titanium')
                part_ring('Lip',skin,[end-.057,end],'chrome')
                part_ring('Liner',lambda s,t:skin(s,t,-.013),[d0,end],'gunmetal')
                rod('Duct',p(d0,j*y,z),p(d0+.007,j*y,z),.46,'jet','engine',None,42)
                self.mixer(d0,.459,j*y,z,.462)
            else:self.buckets(tag,j*y,z,d0,end,shell[-1][1],.626 if self.prototype else .519)
        self.anchor['engine']=p(x+.25,-y,z+.041)
        if self.tri:self.centre_engine()

    def centre_engine(self):
        p=self.p
        # Only the central exhaust has a deployable thrust reverser.
        x,z=15.381,4.224
        def duct(s,t,o=0):
            y,r=c.profile([(x,z,.466),(x+.157,z,.442),(16.489,4.194,.444),
                     (17.82,3.755,.442),(19.245,2.903,.443),(19.618,2.835,.439),(20.078,2.835,.439)],s)
            return p(s,(r+o)*cos(t),y+(r+o)*sin(t))
        def outer(s,t,o=0):
            y,r=c.profile([(x,z,.466),(x+.068,z,.521),(x+.271,z,.562),
                     (16.734,z,.589),(18.031,4.141,.634),(19.3,3.861,.614),
                     (20.593,3.586,.581),(21.47,3.312,.478),(22.421,2.894,.393)],s)
            return p(s,(r+o)*cos(t),y+(r+o)*sin(t))
        part_ring('Intake',duct,span(x,x+.127,8),'chrome')
        part_ring('S duct',duct,span(x+.127,20.078,33),'steel')
        part_ring('Inlet lips',outer,span(x,x+.147,14),'chrome')
        part_ring('Spine',outer,span(x+.147,18.512,24),'white')
        strip('Dorsal fairing',[[outer(s,t) for t in span(-.046,pi+.046,30)]
               for s in span(18.512,22.421,22)],'white','engine')
        self.fan_stage('C',p(19.906,0,2.835),.418,22,541,cone=.336,finish='silvergrey',sweep=.181)
        for j,tag in SIDES:
            # Round the transition under the lower half of the central lip.
            def chin(u,v):
                s=x+.29*u
                a=(0 if j>0 else pi)-j*pi/2*v
                outer_pt=outer(s,a)
                fillet=self.sk(j,s,self.crown_cut(s))
                return outer_pt.lerp(fillet,.977*(1-v)**2*(1-u)**3)
            sheet('Intake base',chin,'white','engine',None,8,12)
            for a,b in [(self.hatch[0],self.hatch[1]),(self.hatch[1],self.fair_end),(self.fair_end,21.307)]:
                def neck(u,v):
                    s=a+u*(b-a)
                    l=self.sk(j,s,self.crown_cut(s))
                    r=outer(s,0 if j>0 else pi)
                    q=p(s,r.y+.054*j,l.z+.11)
                    return l.lerp(q,v).lerp(q.lerp(r,v),v)
                sheet('Inlet saddle',neck,'white','engine',None,21,7)
        self.buckets('C',0,2.751,22.491,23.462,.538,.414)


    def tail(self):
        p=self.p
        # Fin reference at the horizontal tail pivot. The 10X rudder
        # stops below the T-tail, unlike the two cruciform designs.
        if self.prototype:
            z,base,start,top=8.124,3.326,4.174,self.H-.276
            s0,dx,w,dy,root,aft,limit=31.252,.526,1.009,.519,26.446,29.496,31
        elif self.tri:
            z,base,start,top=4.771,3.411,4.193,self.H-.158
            s0,dx,w,dy,root,aft,limit=21.322,.364,.926,.283,18.722,21.628,29
        else:
            z,base,start,top=4.981,3.125,3.935,self.H-.158
            s0,dx,w,dy,root,aft,limit=22.661,.307,1.193,.381,20.164,22.427,33
        def pin(h):return s0+(h-z)*dx
        def trail(h):return s0+w+(h-z)*dy
        def leading(h):
            u=(h-base)/(top-base)
            return root+(aft-root)*u-(.881 if self.prototype else 1.312)*(1-u)**5
        def skin(h,u,j,o=0):
            s=leading(h)
            w=pin(h)-s-.014
            return p(s+u*w,j*(min(.162,w*d.naca(u,.153))+.006+o),h)
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,53)[:-1]]
               for h in span(base,top,24)],'white','vstab',None,True,True)
        def blade(h):
            w=trail(h)-pin(h)-.021
            return p(pin(h)+.021+.25*w,0,h),w
        ax=U-dx*F
        joint('rudder',p(pin(start),0,start),ax,rad(limit),'rudder','vstab')
        foil('Rudder',[blade(h) for h in span(start,top-(.491 if self.prototype else .209),16)],-F,Y,'white','vstab','rudder',tc=.157)
        for h in span(start+.133,top-(.57 if self.prototype else .267),4):control_bearing(p(pin(h),0,h),ax,F,'rudder','vstab',r=.006)
        foil('Fin base',[blade(h) for h in span(base,start-.023,8)],-F,Y,'white','vstab',tc=.153)
        foil('Upper fillet',[blade(h) for h in span(top-(.461 if self.prototype else .171),top,6)],-F,Y,'white','vstab',tc=.143)
        if self.prototype:
            oval('Cap',p(30.906,0,z),(1.652,.248,.276),'dove','vstab')
            oval('Beacon',p(32.318,0,z+.128),(.053,.049,.062),'ruby','vstab')
        else:
            x=trail(top)-.814
            oval('Fin radome',p(x,0,top-.022),(.968,.183,.18),'white','vstab')
            oval('Beacon',p(x+.812,0,top+.051),(.063,.041,.048),'ruby','vstab')
        for j,tag in SIDES:
            if not self.prototype:
                # Position the test fleet's tail marks on the contoured
                # fixed fin only; the moving rudder carries no bridging mesh.
                for i,col in enumerate(('titanium','scarlet')):
                    def flash(u,v):
                        h=top-.973+.361*u+.105*sin(u*pi)+.121*i+.124*v*(1-u*u)
                        return skin(h,.991-.966*u,j,.007)
                    sheet('Flash',flash,col,'vstab',None,27,4)
                def label(u,v):
                    h=z+.465+.612*v
                    s=pin(h)-1.259+.879*(u if j>0 else 1-u)
                    return skin(h,(s-leading(h))/(pin(h)-leading(h)-.014),j,.012)
                self.mark(self.title,label,'titanium','vstab')
                def stripe(u,v):
                    return skin(z-.991+.504*u+.222*v,.087+.897*u,j,.007)
                sheet('Tail band',stripe,'dove','vstab',None,28,4)
            else:
                for i in range(3):
                    def test(u,v):
                        return skin(4.049+u*3.956,.038+i*.404+.013*v,j,.005)
                    sheet('Primer seam',test,'zinc','vstab',None,23,2)
                for h in (4.62,6.236,7.326):
                    oval('Inspection port',skin(h,.391,j,.012),(.109,.012,.106),'olive','vstab')
            rail('Leading rim',[skin(h,.012,j,.006) for h in span(base+.811,top-.168,23)],.007,'silver','vstab')
            for i in range(5):
                s=self.body[-1][0]-1.16-.061*i
                rail('Vent',[self.sk(j,s,t,.009) for t in span(-.347,-.122,8)],.013,'titanium','fuselage')
        if not self.tri:
            x=self.body[-1]
            o=p(x[0]-.007,0,.5*(x[2]+x[3]))
            rod('APU exhaust',o,o-.136*F,.107,'titanium','fuselage',None,32)
            rod('APU duct',o-.131*F,o-.139*F,.095,'jet','fuselage',None,32)
        else:
            o=self.sk(-1,20.348,-.073,.012)
            rod('APU exhaust',o+.04*Y,o-.02*Y,.107,'titanium','fuselage',None,27)
            rod('APU duct',o-.018*Y,o-.022*Y,.096,'jet','fuselage',None,27)
        self.stab(z,s0)
        self.anchor.update(vstab=p(pin(top-1.353)-.633,-.133,top-1.353),
                           hstab=p(s0,-2.211,z))

    def stab(self,z,s):
        p=self.p
        if self.prototype:
            tip,slope,root,sweep,dz,up,down,tn,tp=6.03,.497,28.737,.562,.007,23,24,4,9
        elif self.tri:
            tip,slope,root,sweep,dz,up,down,tn,tp=4.465,.426,19.727,.749,-.068,16,25,2,12
        else:
            tip,slope,root,sweep,dz,up,down,tn,tp=4.943,.451,20.421,.765,-.05,30,27.5,10.5,3
        def line(y):return self.L-.447-slope*(tip-y)
        def edge(y):return self.L-(slope-.114)*(tip-y)
        def nose(y):return root+sweep*y+.112*max(0,1-(tip-y)/.253)**2
        def loc(x,j,y):return p(x,j*y,z+dz*y)
        parent='stabilizer'
        o=p(s-.694,0,z)
        major=max(tn,tp)
        joint(parent,o,Y,-rad(major),'trim','hstab',motion=[(-1,-tn/major),(0,0),(1,tp/major)])
        rod('Trim shaft',o-Y*.344,o+Y*.344,.04,'gunmetal','hstab')
        for j,tag in SIDES:
            def panel(y):
                lo=nose(y)
                end=line(y)-.031-.767*max(0,1-(y-.21)/.367)
                return loc(lo+.25*(end-lo),j,y),end-lo
            def moving(y):
                w=edge(y)-line(y)-.023
                return loc(line(y)+.023+.25*w,j,y),w
            foil('Stabilizer',[panel(y) for y in span(.263 if self.prototype else .207,.577,4) +
                         span(.577,tip-.253,9)[1:] + span(tip-.253,tip,6)[1:]],
                 -F,U,'white','hstab',parent,tc=.113)
            rail('Polished edge',[loc(nose(y),j,y) for y in span(.273,tip-.253,10) + span(tip-.253,tip-.161,3)[1:]],.016,'silvergrey','hstab',parent)
            key='elevator_'+tag
            ax=Y+j*(dz*U-slope*F)
            limit=max(up,down)
            joint(key,loc(line(.663),j,.663),ax,-rad(limit),'elevators','hstab',parent,
                   motion=[(-1,-up/limit),(0,0),(1,down/limit)])
            for y in span(.726,tip-.136,4):
                control_bearing(loc(line(y),j,y),ax,F,key,'hstab',parent,.008)
            foil('Elevator',[moving(y) for y in span(.668,tip,6)],-F,U,'white','hstab',key,tc=.128)


    def primer(self):
        # First 10X, F-WINS, as photographed in June 2026. The removable
        # flight-test probe is excluded from the published length envelope.
        coats={'olive':('Skin','Door','Cabin light surround','Windscreen surround','Side light surround','Pressure shell','Wheel arch'),
               'zinc':('Fillet','Keel','Belly','Baggage hatch','Saddle','Shoulder','End','Fin base'),
               'cyan':('Wheel door','Outer leaf'),'dove':('Rear apron','Front apron')}
        byname={n:k for k,names in coats.items() for n in names}
        for ob in d.OBJECTS:
            name=ob.name.split('.')[0]
            if name not in byname:continue
            if name=='Pressure shell' and min(v[0] for v in ob.bound_box)>self.L/2-.95:continue
            ob.data.materials[0]=d.M[byname[name]]
        for j,tag in SIDES:
            def flank(u,v):
                s=6.081+u*14.242
                theta=self.floor_line(s)
                return self.sk(j,s,theta+v*(-.348+.12*u-theta),.008)
            sheet('Lower primer',flank,'zinc','fuselage',None,41,12)
            for n in (1,6,13,17):
                x=self.windows[n]-.327
                rail('Skin joint',[self.sk(j,x,t,.013) for t in span(-.641,1.452,21)],.007,'dural','fuselage')
            for n,x in enumerate(self.windows):
                y=self.belt
                def patch(u,v):
                    phi=tau*u
                    a=x+(.223+.031*v)*cos(phi)
                    return self.sk(j,a,self.vert(a,y+(.237+.028*v)*sin(phi)),.009)
                sheet('Seal primer',patch,'dural','fuselage','exit_'+tag if n==self.exit_index else None,31,1)
            for s in (3.759,4.821,21.271):
                for t in (.058,.078,.118,.152):
                    nut(self.sk(j,s,t,.01),Y*j,.014,'dove','fuselage')
            for y in (4.984,6.232,8.173,9.086,10.734,11.625,12.58,13.792,14.672):
                le,ch,*_=self.section_at(y)
                s=le+.437*ch
                strip('Test patch',[[self.section(y+t*sin(a),s+t*cos(a),j,-1,-.008)
                      for a in span(0,tau,24)[:-1]] for t in (.111,.007)],'olive','wing',None,True,True)


class F6(Modern):
    title='6X'
    plan=10.808,15.673,.754,.581,.067,.439,5.289,1.659,1.308,.119
    dihedral=.051
    L,span,H=25.546,25.942,7.856
    windows=[7.081+.568*i for i in range(14)]
    belt,light,exit_index=2.761,.163,8
    entry=4.027,4.925,1.621,3.516
    hatch=16.007,17.028,1.755,2.548
    station,ng,brow,front=3.185,(1.516,3.717,.26,3.214),(1.905,2.591),(.962,.252)
    seats=[(7.233,-1),(8.437,1),(9.839,-1),(11.315,1),(12.305,-1),(13.582,1)]
    main,r= (14.006,2.078,1.249),.4191
    apron=(.547,.503,.739,1.657,2.491,.826)
    fair_end=18.535
    body=[(.001,.015,1.762,1.784,2),(.041,.119,1.711,1.872,2),(.264,.311,1.58,2.051,2),
          (.793,.552,1.412,2.409,2),(1.467,.798,1.314,2.729,2.021),(1.905,.914,1.276,2.87,2.081),
          (2.591,1.101,1.231,3.419,2.183),(3.011,1.2,1.223,3.654,2.173),(3.842,1.319,1.21,3.914,2.118),
          (4.81,1.387,1.203,4.004,2.086),(6.014,1.405,1.202,4.031,2.072),
          (14.889,1.405,1.201,4.029,2.072),(16.321,1.364,1.232,4.023,2.043),
          (18.215,1.275,1.325,3.989,2.026),(19.663,1.133,1.546,3.918,2.047),
          (21.477,.891,1.931,3.866,2.104),(22.568,.699,2.164,3.739,2.071),
          (23.317,.538,2.413,3.582,2.05),(24.144,.329,2.692,3.429,2),(24.471,.216,2.923,3.339,2)]

class F8(Modern):
    title='8X'
    plan=9.641,14.598,.761,.561,.139,.336,4.609,1.554,1.22,.123
    dihedral=.043
    tri=True
    L,span,H=24.46,26.29,7.94
    windows=[6.184+.551*i for i in range(16)]
    belt,light,exit_index=2.632,.167,9
    entry=3.932,4.814,1.492,3.209
    hatch=15.375,16.387,1.579,2.336
    station,ng,brow,front=3.163,(1.566,3.807,.26,3.332),(1.986,2.597),(.929,.211)
    seats=[(6.413,-1),(7.623,1),(8.983,-1),(10.351,1),(11.473,-1),(12.876,1),(13.993,1)]
    main,r=(13.632,2.16,1.218),.4064
    apron=(.547,.498,.821,1.731,2.562,.797)
    fair_end=18.674
    body=[(.001,.012,1.706,1.739,2),(.054,.127,1.631,1.819,2),(.23,.271,1.501,1.994,2),
          (.68,.497,1.373,2.308,2.027),(1.393,.744,1.261,2.606,2.031),(1.986,.922,1.207,2.779,2.067),
          (2.597,1.056,1.165,3.253,2.083),(3.244,1.163,1.143,3.513,2.107),
          (3.941,1.217,1.126,3.609,2.083),(4.914,1.248,1.123,3.661,2.021),
          (6.153,1.25,1.124,3.674,2.012),(14.788,1.25,1.131,3.676,2.013),
          (16.175,1.201,1.236,3.671,2.021),(18.969,1.083,1.58,3.62,2.14),
          (20.438,.916,1.864,3.575,2.117),(21.762,.699,2.092,3.49,2.066),
          (22.089,.637,2.171,3.388,2),(22.488,.538,2.214,3.29,2)]

class F10(Modern):
    title='10X'
    plan=12.481,20.211,.749,.669,.121,.342,5.371,1.846,1.464,.127
    dihedral=.076
    prototype=True
    ladder=False
    L,span,H=33.4,33.6,8.4
    windows=[7.186+.676*i for i in range(19)]
    belt,light,exit_index=2.976,.204,10
    entry=4.909,5.938,1.746,3.724
    hatch=20.534,21.684,1.876,2.762
    nose_height,nose_tire,deck=1.792,.254,1.385
    station,ng,brow,front=3.843,(2.168,4.61,.267,4.117),(2.326,3.061),(1.031,.238)
    stair_angle=137
    risers=9
    seats=[(7.436,-1),(8.735,1),(10.214,-1),(11.767,1),(13.367,-1),(14.723,1),(16.314,-1),(17.992,1),(19.132,1)]
    main,r= (18.016,2.621,1.423),.449
    leg_offset=.459
    apron=(.583,.554,.917,2.21,3.016,.966)
    fair_end=23.689
    body=[(.001,.015,1.981,2.007,2),(.124,.199,1.839,2.137,2),(.499,.387,1.723,2.389,2.02),
          (1.396,.736,1.529,2.791,2.027),(2.029,.946,1.481,3.009,2.102),
          (2.326,1.035,1.445,3.121,2.176),(3.061,1.227,1.372,3.675,2.218),
          (3.593,1.342,1.347,3.927,2.264),(4.231,1.454,1.329,4.164,2.257),
          (5.346,1.514,1.321,4.317,2.127),(6.54,1.534,1.318,4.385,2.095),
          (19.339,1.535,1.318,4.381,2.096),(21.424,1.469,1.404,4.38,2.063),
          (23.693,1.323,1.671,4.296,2.085),(26.689,1.107,2.144,4.217,2.083),
          (28.447,.871,2.497,4.107,2.057),(29.539,.601,2.869,3.969,2.036),
          (30.329,.273,3.173,3.872,2),(30.62,.118,3.434,3.686,2)]

def build(stage,id):
    g={'f6x':F6,'f8x':F8,'f10x':F10}[id](stage)
    g.paint()
    g.nose()
    g.cabin()
    g.keel()
    g.wing()
    g.engines()
    g.tail()
    if g.prototype:g.primer()
    g.optimize()
    g.finish_aircraft(id,'Dassault Falcon '+g.title,
         engines=3 if g.tri else 2,clock=jet_clock,fixed=False,takeoffFlaps=.5)
