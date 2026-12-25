"""Falcon 2000LXS and Falcon 900LX: the common 2.50 m cross section,
seven-pane flight deck and split Fowler structure are drawn in metres.
Individual cabin stations, thrust reversers, fin and rear frames follow
the respective aircraft. Public references and limits: models/blender/.
"""
from bizjet_parts import *

class Classic(Jet):
    span=21.38
    labels=dict(Jet.labels,slats=('前緣縫翼','Leading-edge slats','前縁スラット'),
        spoilers=('減速板','Airbrakes','エアブレーキ'))
    r=.3683
    nose_height,nose_tire,deck=1.552,.22225,1.212
    tire_width,dual_offset=.189,.163
    leg_offset=.364
    risers=7
    rail_lug=.312
    rail_gap=.062
    cheek_width=.244
    loop_x=.097
    collar=.068
    apron=(.469,.459,.849,1.873,2.53,.866)
    def paint(self):
        self.base_paint(emerald=(.008,.407,.156),frost=(.741,.771,.82),alpine=(.021,.425,.626),midnight=(.008,.013,.039),
               satinblue=(.073,.162,.329),ruby=(.665,.008,.026),charcoal2=(.043,.058,.081))
    def flight_deck(self,x,z):
        self.display_well(x,z+.813,[(-.446,0,.156,.124),(0,0,.156,.124),(.446,0,.156,.124)])
        self.garmin(x+.081,0,z+.551,.147,.1)
    def nose(self):
        p=self.p
        a,b,w,x=self.ng
        x0,x1=self.brow
        end=self.entry[0]
        for j,tag in SIDES:
            for l,r in ((.001,.165),(.165,a),(a,x0),(x0,x1),(x1,b),(b,end)):
                self.section_band(j,l,r,lambda s:self.vert(s,self.belly(s,w)) if a<=l<b else -pi/2,
                     (lambda s:self.vert(s,self.dims(x0)[2])) if l>=x0 else pi/2,'white',11,17)
            self.section_band(j,x1,end,lambda s:self.vert(s,self.dims(x1)[2]),pi/2,'white',17,12)
            rail('Radome joint',[self.sk(j,1.742,q,.003) for q in span(self.vert(1.742,self.belly(1.742,w)),pi/2,27)],.003,'silver','fuselage')
            for s,z in ((2.998,2.413),(2.486,2.296),(2.113,1.921)):
                a0=self.sk(j,s,self.vert(s,z),.005)
                oval('Port',a0,(.053,.014,.038),'slate','cockpit')
                rod('Pitot',a0,a0+.096*j*Y,.012,'chrome','cockpit')
                rod('Probe',a0+.096*j*Y,a0+.097*j*Y+F*.12,.01,'silver','cockpit')
            for s in (3.216,3.309):
                q=self.sk(j,s,self.vert(s,2.484),.008)
                nut(q,Y*j,.019,'jet','cockpit')
            self.ribbons(j,.175,.779)
            self.ribbons(j,.779,end)
        self.bulk(.002,'white')
        # Symmetric centre pane continuous across the axis, two broad front
        # panes, intermediate panes and aft fan-shaped side panes.
        def crown(v):return x0+(x1-x0)*v
        from functools import lru_cache
        @lru_cache(None)
        def cuts(v):
            s0=crown(v)
            top=self.dims(s0)[2]
            xs=[s0+(end-s0)*q*q for q in span(0,1,37)]
            return xs,[self.sk(1,x,self.vert(x,top)).y for x in xs]
        def station(u,v):
            # Match the front projection and taper the posts toward the roof.
            width=float(np.interp(u,[0,.1975,.571,.811],[0,.218-.013*v,.677-.077*v,.873-.094*v]))
            xs,widths=cuts(v)
            return float(np.interp(width,widths,xs))
        def pane(u,v,o=0):
            s=station(abs(u),v)
            return self.sk(1 if u>=0 else -1,s,self.vert(s,self.dims(crown(v))[2]),o)
        glazed('Centre glass',lambda u,v,o=0:pane((u-.5)*.395,v,o),
               [(.017,.059),(.983,.059),(.976,.948),(.024,.948)],'white',
               r=.087,edge_steps=6,corner_steps=4,rings=7,border_steps=3)
        for j,tag in SIDES:
            for n,l,r in [(0,.1975,.571),(1,.571,.811)]:
                def fn(u,v,o=0):return pane(j*(l+(r-l)*u),v,o)
                glazed('Front light' if n==0 else 'Quarter light',fn,
                   [(.029,.047),(.958,.031),(.95,.927),(.031,.954)],'white',
                   r=.114,edge_steps=6,corner_steps=4,rings=7,border_steps=6)
            def side(u,v,o=0):
                s=station(.811,v)
                x=s+(end-s)*u
                return self.sk(j,x,self.vert(x,self.dims(crown(v))[2]),o)
            glazed('Side light',side,[(.022,.028),(.696,.044),(.401,.902),(.037,.921)],
                   'white',r=.124,edge_steps=7,corner_steps=4,rings=8,border_steps=6)
        self.anchor.update(windshield=p(x0+.211,-.47,self.dims(x0)[2]+.219),
                   cockpit=p(x1+.569,-.998,self.dims(x0)[2]+.272))
        self.nosegear()

    def dual(self,key,c0,r,w,d0,parent):
        joint(key,c0,Y,tau*5,'wheels','gear',parent)
        for j in (-1,1):
            o=c0+j*d0*Y
            tire('Tyre',o,r,w,key,sides=getattr(self,'tyre_sides',34))
            v=o+Y*j*w*.538
            for t in span(0,tau,8)[:-1]:
                a=v+(F*cos(t)+U*sin(t))*r*.359
                rod('Rim socket',a,a+Y*j*.003,.064*r,'jet','gear',key,8)
            nut(v+Y*j*w*.036,Y,.156*r,'alloy','gear',key)

    def nosegear(self):
        p=self.p
        a,b,w,x=self.ng
        pin=p(x-.063,0,self.nose_height)
        axle=p(x,0,self.nose_tire)
        k='leg_N'
        # A forward-closing fork; the two aft fairings follow the leg,
        # the port and starboard front leaves remain down on the ramp.
        joint(k,pin,Y,-rad(90),'gear','gear',motion=[(0,0),(.115,0),(.88,1),(1,1)])
        def leg(t):return pin.lerp(axle,t)
        deck=self.deck
        def skin(s,y,z=0):return p(s,y,deck+z)
        def roof(s,y):return p(s,y,self.nose_height+.291)
        strip('Well roof',[[roof(s,y) for y in (-w,w)] for s in (a,b)],'carbon','gear')
        for s in (a,b):
            strip('Well wall',[[skin(s,y),roof(s,y)] for y in (-w,w)],'steel','gear')
        for j,tag in SIDES:
            strip('Well fascia',[[p(s,j*w,self.belly(s,w)),skin(s,j*w),roof(s,j*w)] for s in span(a,b,29)],
                'white','gear')
            key='cheek_'+tag
            q=skin(a,j*(w-.008))
            joint(key,q,F,j*rad(92),'gear','gear',motion=[(0,1),(.812,1),(1,0)])
            strip('Front leaves',[[skin(s,j*y,z) for y,z in ((.004,0),(w-.021,0),(w-.021,.012),(.004,.012))]
                    for s in (a+.009,x-.511)],'white','gear',key,True,True)
            for s in (a+.127,x-.643):
                q=skin(s,j*(w-.008))
                rod('Door pin',q-F*.043,q+F*.043,.009,'satin','gear')
                rod('Door tang',q,skin(s,j*(w-.064),.005),.007,'alloy','gear',key)
            t=leg(.353)+j*.063*Y
            rod('Light bracket',t,t+.078*F,.016,'alloy','gear',k)
            oval('Landing light',t+.086*F,(.026,.044,.046),'white','gear',k)
        # Aft door and lower link, built in the closed frame.
        def down(s,y,z=0):return pin+Matrix.Rotation(rad(90),3,Y)@(skin(s,y,z)-pin)
        for s0,s1 in [(x-.492,x+.195)]:
            strip('Aft nose shield',[[down(s,y,z) for y,z in
                 ((-w+.025,0),(w-.025,0),(w-.025,.011),(-w+.025,.011))] for s in (s0,s1)],
                 'white','gear',k,True,True)
        joint('rear_N',skin(b-.009,0),Y,rad(79),'gear','gear',motion=[(0,1),(.452,1),(.91,0),(1,0)])
        strip('Rear apron',[[skin(s,y,z) for y,z in ((-w+.022,0),(w-.022,0),(w-.022,.012),(-w+.022,.012))]
              for s in (x+.219,b-.021)],'white','gear','rear_N',True,True)
        for s in (x-.383,x-.192):
            rod('Drag link',down(s,0,.015),leg((x-.063-s)/(self.nose_height-self.nose_tire)),.014,'silver','gear',k)
        rod('Trunnion',pin-.162*Y,pin+.162*Y,.043,'titanium','gear')
        rod('Cylinder',pin,leg(.536),.061,'white','gear',k)
        rod('Ram',leg(.506),leg(.781),.039,'chrome','gear',k)
        rod('Packing',leg(.51),leg(.562),.069,'alloy','gear',k)
        joint('fork',pin,axle-pin,rad(60),'steer','gear',k)
        rod('Kingpin',leg(.7),axle,.049,'white','gear','fork')
        rod('Axle spindle',axle-.068*Y,axle+.068*Y,.023,'titanium','gear','fork')
        rail('Scissors',[leg(.424),leg(.613)+.134*F,leg(.653)],.017,'alloy','gear',k)
        self.dual('wheel_N',axle,self.nose_tire,.137,.133,'fork')
        self.anchor['gear']=axle

    def ribbons(self,j,a,b,k=None):
        if self.tri:
            def f(x):return 1.897+.223*sin(min(1,x/9)*pi*.957)+.103*max(0,min(1,(x-10)/3))**2
            def peak(x):return f(x)+min(.236,.016*x)
            if b<3.99:self.trim_band(j,a,b,lambda s:f(s)-.038,lambda s:f(s)+.032,'ruby',k,nu=26)
            elif a<self.hatch[0]:self.trim_band(j,a,b,f,lambda s:f(s)+.048,'ruby',k,nu=10)
        elif a<self.hatch[0]:
            def f(x):return 1.834+.207*min(1,x/5)-.122*max(0,min(1,(x-5)/5))
            self.trim_band(j,a,b,f,lambda x:f(x)+.032,'midnight',k,nu=19)
            self.trim_band(j,a,b,lambda x:f(x)-.051,lambda x:f(x)-.036,'satinblue',k,nu=19)

    def port(self,key,j,a,b,lo,hi):
        blank=self.wall(j,a,b,lo,hi)
        def rounded(fn):
            def wall(u,v,z=0):
                r=max(0,1-min(v,1-v)*8)
                w=.142*(1-math.sqrt(max(0,1-r*r)))
                return fn(w+(1-2*w)*u,v,z)
            return wall
        opening=rounded(blank)
        panel=rounded(self.wall(j,a+.018,b-.018,lo+.024,hi-.021))
        for side in (0,1):
            for u in (0,1):
                strip('Corner',[[blank(u,v),opening(u,v)] for q in span(.0002,.123,11)
                       for v in [side+(1-2*side)*q**2/.123]],'white','fuselage')
        sill(opening,'Rebate','fuselage',None)
        sill(panel,'Seal','fuselage',key)
        strip('Door reveal',[[opening(u,v)-j*.036*Y,opening(u,v).lerp(panel(u,v),.36)-j*.036*Y] for edge0,edge1 in
              [((0,0),(1,0)),((1,0),(1,1)),((1,1),(0,1)),((0,1),(0,0))]
              for t in span(0,1,24)[:-1] for u,v in [Vector(edge0).lerp(Vector(edge1),t)]],
              'charcoal2','fuselage',None,True)
        return panel
    def stairs(self):
        p=self.p
        k='airstair'
        a,b,z,h=self.entry
        face=self.wall(1,a,b,z,h)
        o=face(.5,0)+.033*Y-.002*U
        angle=rad(getattr(self,"stair_angle",134))
        joint(k,o,F,-angle,'cabin_doors','fuselage')
        f=self.port(k,1,a,b,z,h)
        for s,col in ((0,'white'),(-.032,'frost')):
            sheet('Door',lambda u,v:f(u,v,s),col,'fuselage',k,7,32)
        self.ribbons(1,a+.022,b-.022,k)
        for u in (.133,.867):
            t=o+F*(.5-u)*(b-a)
            rod('Hatch pin',t-.043*F,t+.043*F,.012,'chrome','fuselage')
            rod('Hatch lug',t,f(u,.046,-.018),.009,'alloy','fuselage',k)
        rot=Matrix.Rotation(angle,3,F)
        for u in (.057,.943):
            rail('Stringer',[f(u,v,-.062) for v in span(.034,.964,21)],.021,'silver','fuselage',k)
        # Treads level with the ramp at full extension; the outside shell
        # continues around the lower stair. Hinges at the cabin threshold.
        for i in range(self.risers):
            v=.095+.81*i/(self.risers-1)
            cen=f(.5,v)-Y*(.183-.07*sin(pi*v))
            pad('Step',cen,F,rot@Y,rot@U,.318,.113,.021,'frost','fuselage',k)
            pad('Anti skid',cen+.022*(rot@U),F,rot@Y,rot@U,.307,.1,.003,'charcoal2','fuselage',k)
            for j in (-1,1):
                rod('Step bracket',cen+F*j*.271,f(.5-.325*j,v,-.044),.011,'steel','fuselage',k)
        rod('Door grip',f(.393,.52,.009),f(.644,.52,.009),.011,'slate','fuselage',k)
        nut(f(.322,.52,.012),Y,.017,'alloy','fuselage',k)
        # Fold-up handrail, telescoping with the aft side of the steps.
        base=o-F*self.rail_lug-Y*.117+U*.137
        for i in range(2):
            hinge=base+i*.874*U
            k1='hand'+str(i)
            joint(k1,hinge,F,rad(58),'cabin_doors','fuselage',k,motion=[(0,0),(.767,0),(1,1)])
            rod('Rail pin',hinge-F*.017,hinge+F*.021,.009,'silver','fuselage',k)
            rod('Mount',hinge+F*.015,f(.886,.114+.519*i,-.03),.007,'frost','fuselage',k)
            end=hinge+.559*U
            rod('Support',hinge,end,.012,'chrome','fuselage',k1)
            rod('Grip pin',end-F*.044,end+F*.012,.009,'alloy','fuselage',k1)
        joint('rail_cap',base+.559*U,F,-rad(58),'cabin_doors','fuselage','hand0',motion=[(0,0),(.767,0),(1,1)])
        rod('Handgrip',base+.559*U-F*.031,base+1.433*U-F*.031,.014,'chrome','fuselage','rail_cap')
    def baggage(self):
        a,b,z,h=self.hatch
        p=self.p
        k='aft_hatch'
        face=self.wall(1,a,b,z,h)
        axis=face(.04,0)+Y*.036-.012*U
        far=face(.96,0)+Y*.036-.012*U
        joint(k,axis,axis-far,-rad(146),'cargo_aft','fuselage')
        f=self.port(k,1,a,b,z,h)
        sheet('Baggage hatch',f,'white','fuselage',k,8,18)
        sheet('Door liner',lambda u,v:f(u,v,-.027),'frost','fuselage',k,8,18)
        if getattr(self,'ladder',self.tri):
            # Stowed against the inner panel, third tread clears the sill
            # before the telescopic lower frame is allowed to run.
            kk='aft_ladder'
            slide(kk,'cargo_aft','fuselage',.507*U,k,[(0,0),(.817,0),(1,1)])
            for side in (-1,1):
                a0=f(.5+side*.232,.132,-.107)
                rod('Ladder',a0,a0+.515*U,.016,'steel','fuselage',k)
                rod('Extension',a0+.063*U-self.rail_gap*Y,a0+.551*U-self.rail_gap*Y,.011,'silver','fuselage',kk)
                for h0 in (.132,.766):
                    if h0>.5:
                        rod('Guide',a0+.505*U,a0+.505*U-(self.rail_gap-.014)*Y,.018,'silvergrey','fuselage',k)
                    u=.5+side*.232
                    rod('Foot',f(u,h0,-.018),a0+(h0-.132)*.783*U,.009,'silver','fuselage',k)
            for i in range(4):
                o=f(.5,.132,-.107)-(self.rail_gap+.027 if i>1 else .023)*Y+U*(.089+.236*(i%2))
                pad('Ladder rung',o,F,Y,U,.227,.022,.013,'alloy','fuselage',kk if i>1 else k)
        for y in span(.426,.766,6):
            rod('Grille',f(.134,y,-.037),f(.307,y,-.037),.009,'alloy','fuselage',k)
        rod('Handle',f(.395,.653,.011),f(.649,.653,.011),.012,'slate','fuselage',k)
        for r in (.094,.906):
            t=axis.lerp(far,r)
            rod('Barrel',t-F*.03,t+F*.03,.012,'silver','fuselage')
            rod('Door link',t,f(r,.123,-.003),.007,'alloy','fuselage',k)
        def wall(u,v):return p(a-.184+1.711*u,-.413,z-.094+v*1.375)
        for v in (0,1):
            strip('Baggage deck',[[face(u,v),wall(u,v)] for u in span(0,1,16)],'slate','fuselage')
        for u in (0,1):
            strip('Side',[[face(u,v),wall(u,v)] for v in span(0,1,18)],'platinum','fuselage')
        sheet('Fire wall',wall,'suede')
        for u in span(.12,.88,5):
            rod('Hold frame',wall(u,0),wall(u,1),.008,'chrome','fuselage')
            rod('Runner',wall(u,0),face(u,.014),.008,'satin','fuselage')

    def floor_line(self,s):
        a=self.entry[1]
        b=self.hatch[0]
        return float(np.interp(s,[a,a+2.056,b-1.066,b,self.hatch[1],self.fair_end],
                                [-pi/2,-.689,-.646,-1.041,-1.146,-pi/2]))

    def crown_cut(self,s):
        if not self.tri:return pi/2
        u=min(1,max(0,(s-self.hatch[0])/.234),max(0,(17.693-s)/.437))
        return pi/2-u*math.asin(.458/self.dims(s)[0])
    def cabin(self):
        p=self.p
        a,b,z,h=self.entry
        b0,b1,z0,z1=self.hatch
        self.club(1.512,[(3.138,1)]+self.seats,.584,.223,2.586,(b+.022,b0-.279),throttles=3 if self.tri else 2)
        for j,tag in SIDES:
            strip('Floor',[ [p(s,j*y,1.499) for y in (.273,.703)] for s in (2.639,3.628)],'carbon','cockpit')
        strip('Threshold',[[p(s,y,1.528) for y in (-.667,.529)] for s in (3.832,b+.022)],'slate','cockpit')
        self.bulk(b0-.263,'frost')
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
                ex=j<0 and i==self.exit_index
                end=(self.windows[i+1]+win)*.5 if i+1<len(self.windows) else (win+.361 if win else b0)
                lo,hi=(2.154,3.105) if ex else (2.348,2.852)
                self.section_band(j,last,end,self.floor_line,lambda s:self.vert(s,lo),'white',6,12)
                self.section_band(j,last,end,lambda s:self.vert(s,hi),pi/2,'white',6,10)
                key=None
                f=self.wall(j,last,end,lo,hi)
                if ex:
                    key='exit_R'
                    slide(key,'service_door','fuselage',Y*.25+.008*U)
                    f=self.port(key,-1,last,end,lo,hi)
                    a1=f(.388,.798,.009)
                    rod('Exit handle',a1,a1-F*.124,.009,'ruby','fuselage',key)
                if win:
                    x=(win-last)/(end-last)
                    w=.156/(end-last)
                    if ex:x=.5;w=.276
                    q,l=(.262,.684) if ex else (.121,.879)
                    glazed('Cabin light',f,[(x-w,q),(x+w,q),(x+w,l),(x-w,l)],'white','fuselage',key,
                           r=.49,edge_steps=3,corner_steps=5,rings=4,border_steps=4)
                else:sheet('Skin',f,'white')
                self.ribbons(j,last,end)
                last=end
            self.section_band(j,b0,b1,self.floor_line,lambda s:self.vert(s,z0),'white',8,11)
            self.section_band(j,b0,b1,lambda s:self.vert(s,z1),self.crown_cut,'white',7,14)
            if j<0:sheet('Skin',self.wall(j,b0,b1,z0,z1),'white')
            for x,y in ((b1,self.fair_end),(self.fair_end,self.body[-1][0])):
                self.section_band(j,x,y,self.floor_line,self.crown_cut,'white',23,23)
            s=6.942 if self.tri else 7.121
            q=self.sk(j,s,self.floor_line(s)+.147,.001)
            oval('Light cover',q,(.298,.079,.107),'titanium','fuselage')
            oval('Landing light',q+.02*j*Y,(.242,.069,.09),'frost','fuselage')
        for s in (b+.908,b0-1.843):
            foil('Antenna',[(p(s,0,self.dims(s)[2]-.033),.203),
                 (p(s+.091,0,self.dims(s)[2]+.166),.105)],-F,Y,'white','fuselage')
        self.bulk(self.body[-1][0],'white')
        self.anchor['fuselage']=p(self.windows[0],-1.153,2.341)

    def section_at(self,y):
        # Kink between the inboard slat and the long outboard slat.
        m=self.main[0]
        w=max(y-4.291,0)
        le=m-2.858+.655*(min(4.291,y)-1.224)+.524*w
        te=m+1.097+.047*(min(4.291,y)-1.224)+.281*w
        z=1.48+.052*max(0,y-1.2)+(.018 if self.tri else 0)
        return le,te-le,z,.128-.0036*y,.011,.019-.0033*y

    def main_leg(self,tag,j):
        p=self.p
        m,y,h=self.main
        axle=p(m,y*j,self.r)
        top=p(m-.074,y*j,h)
        k='leg_'+tag
        def at(t):return top.lerp(axle,t)
        joint(k,top,F,rad(-90*j),'gear','gear',motion=[(0,0),(.19,0),(.81,1),(1,1)])
        rod('Trunnion',top-F*.161,top+F*.144,.052,'titanium','gear')
        rod('Cylinder',at(.012),at(.541),.059,'white','gear',k)
        rod('Collar',at(.493),at(.567),self.collar,'silvergrey','gear',k)
        rod('Piston',at(.513),at(.874),.044,'chrome','gear',k)
        rod('Axle lug',at(.823),axle,.052,'white','gear',k)
        rod('Axle spindle',axle-.066*Y,axle+.066*Y,.033,'steel','gear',k)
        self.dual('wheel_'+tag,axle,self.r,self.tire_width,self.dual_offset,k)
        for s in (-1,1):
            rod('Brake',axle+s*.058*Y,axle+s*.064*Y,.132,'jet','gear',k,24)
            rail('Anti skid line',[at(v)+.046*Y*s+self.loop_x*F for v in (.052,.36,.617,.814,1)],
                    .007,'carbon','gear',k)
            rail('Scissor',[at(v)+.024*Y*s-F*offset for v,offset in ((.376,.04),(.62,.171),(.882,.026))],
                    .012,'white','gear',k)
        rod('Scissor pin',at(.62)-.171*F-.034*Y,at(.62)-.171*F+.034*Y,.017,'alloy','gear',k)
        # Double-acting sidestay. The barrel pivot and lug must be in
        # one plane normal to the main trunnion, even on the swept wing.
        lug=at(.25)+self.leg_offset*F
        foot=top+.132*U-1.065*j*Y+(lug.x-top.x)*F
        rod('Brace clevis',lug,lug-(self.leg_offset+.023)*F,.021,'white','gear',k)
        for q,par in ((lug,k),(foot,None)):
            rod('Brace eye',q-.027*F,q+.027*F,.031,'alloy','gear',par)
        line=lug-foot
        def motion(t):
            v=top+Matrix.Rotation(-j*t*pi*.5,3,F)@(lug-top)-foot
            return math.atan2(line.cross(v).dot(F),line.dot(v)),v.length-line.length
        rot,ds=motion(1)
        seq=[(0,0)]+[(.19+.62*t,t) for t in span(0,1,80)]+[(1,1)]
        s1,s2='stay_'+tag,'stayrod_'+tag
        joint(s1,foot,F,rot,'gear','gear',motion=[(a,motion(b)[0]/rot) for a,b in seq])
        slide(s2,'gear','gear',ds*line.normalized(),s1,[(a,motion(b)[1]/ds) for a,b in seq])
        rod('Stay body',foot,foot+.611*line.normalized(),.026,'steel','gear',s1)
        rod('Stay piston',lug-.592*line.normalized(),lug,.015,'chrome','gear',s2)

    def keel(self):
        p=self.p
        m,w,h=self.main
        a0,b0,first,split,last,bed=self.apron
        front,rear=m-a0,m+b0
        start=self.entry[1]
        stop=self.fair_end
        for j,tag in SIDES:
            # A leg fairing closes the central strip. Hinge the short
            # outboard leaf higher on the shoulder of the well.
            limit=w-.088
            def low(t):
                shift=max(0,(t-limit)/(last-limit))
                return bed+.006*t+.011*t*t+(h-bed-.014)*shift**2
            def point(x,y,o=0):return p(x,j*y,low(y)+o)
            def rim(x):return self.sk(j,x,self.floor_line(x))
            def keel(x,t):
                u=min(1,(x-start)/(front-start-.519),(stop-x)/(stop-rear-.192))
                u=u*u*(3-2*u)
                y=first*t*u
                return p(x,j*y,self.belly(x,y)*(1-u)+u*low(y))
            def fillet(x,t):
                a=keel(x,1)
                b=rim(x)
                q=p(x,b.y+(b.z-a.z)*j*.384,a.z)
                return a.lerp(q,t).lerp(q.lerp(b,t),t)
            for a,b in ((start,front),(rear,stop)):
                ss=dense(a,b,[(self.hatch[0],),(self.hatch[1],),(self.hatch[0]-1.066,),(start+2.056,)],43)
                strip('Belly',[[keel(x,v) for v in span(0,1,8)] for x in ss],'white','fuselage')
                strip('Fillet',[[fillet(x,v) for v in span(0,1,13)] for x in ss],'white','fuselage')
            strip('Keel',[[point(s,y) for y in span(0,first,10)] for s in (front,rear)],'white','fuselage')
            strip('Wheel arch',[[rim(s),p(s,(first+.062)*j,bed+(.784 if self.tire_width>.2 else .67))] for s in (front,rear)],'white','fuselage')
            def roof(s,y):return self.section(y,s,j,.62)
            strip('Well roof',[[roof(s,y) for y in span(first,last,13)] for s in span(front,rear,9)],'slate','gear')
            for s in (front,rear):
                strip('Well wall',[[point(s,y),roof(s,y)] for y in span(first,last,18)],'alloy','gear')
                strip('End',[[fillet(s,v),p(s,(first+.028)*j,bed+.647)] for v in span(0,1,14)],'white','gear')
                def edge(y,v):
                    dr=-.394 if s==front else .211
                    a=point(s,y)
                    b=self.section(y,s+dr,j,-1)
                    c0=a-F*.497*dr
                    return a.lerp(c0,v).lerp(c0.lerp(b,v),v)
                strip('Shoulder',[[edge(y,v) for v in span(0,1,11)] for y in span(first+.033,last,14)],'white','gear')
            for y in (first,last):
                strip('Well end',[[point(s,y),roof(s,y)] for s in span(front,rear,12)],'silvergrey','gear')
            strip('Shoulder flange',[[point(s,last,.072),point(s,last-.156,.077)] for s in span(front,rear,10)],
                   'white','gear')
            strip('Saddle',[[point(s,last),self.section(last+.066,s,j,-1)] for s in span(front,rear,9)],'white','gear')
            for s in (front+.124,rear-.136):
                rail('Hydraulic',[roof(s,y)-.033*U for y in span(first+.024,last-.017,14)],.009,'chrome','gear')
            for y in (1.492,1.81,2.014):
                rail('Arch rib',[roof(s,y)-.01*U for s in span(front,rear,7)],.021,'alloy','gear')
            self.main_leg(tag,j)
            # Large inner doors close on the ground; the short shaped
            # outboard panel is attached to the leg, not the wing.
            a,b=first+.021,split-.011
            y=first+.005
            key='inner_'+tag
            joint(key,point(m,y),F,-j*rad(96),'gear','gear',
                  motion=[(0,0),(.171,1),(.842,1),(1,0)])
            strip('Wheel door',[[point(s,t,dz) for s,dz in ((front+.011,0),
                   (rear-.01,0),(rear-.01,.014),(front+.011,.014))]
                   for t in span(a,b,18)],'white','gear',key,True,True)
            strip('Lip seal',[[point(s,t,dz) for t,dz in [(b-.015,.004),(b-.014,-.012),
                         (b+.037,-.007),(b+.037,-.004)]] for s in (front+.019,rear-.018)],
                         'titanium','gear',key,True,True)
            for s in (front+.086,rear-.085):
                eye=point(s,y)
                rod('Door pin',eye+.032*F,eye-.032*F,.011,'silver','gear')
                rod('Door tang',eye,point(s,a+.077,.017),.009,'alloy','gear',key)
                rail('Channel',[point(s,t,.019) for t in span(a+.034,b-.034,9)],.012,'steel','gear',key)
            for t in (a+.083,b-.085):
                rod('Stringer',point(front+.067,t,.019),point(rear-.062,t,.019),.008,'frost','gear',key)
            key='outer_'+tag
            o=last-.014
            a,b=limit+.023,last-.031
            joint(key,point(m,o),F,j*rad(77),'gear','gear',
                  motion=[(0,1),(.808,1),(.971,0),(1,0)])
            strip('Outer leaf',[[point(s,t,dz) for s,dz in ((front+.018,0),
                  (rear-.018,0),(rear-.018,.012),(front+.018,.012))]
                  for t in span(a,b,21)],'white','gear',key,True,True)
            for s in (front+.104,rear-.103):
                eye=point(s,o)
                rod('Door pin',eye+.031*F,eye-.031*F,.009,'silver','gear')
                rod('Door tang',eye,point(s,b-.051,.014),.008,'alloy','gear',key)
                rail('Stringer',[point(s,t,.023) for t in span(a+.032,b-.031,17)],.012,'steel','gear',key)
            top=p(m-.074,w*j,h)
            key='leg_'+tag
            def pos(s,t,dz=0):
                return top+Matrix.Rotation(j*pi/2,3,F)@(point(s,t,dz)-top)
            def width(t):return .017*((t-split)/(limit-split))**2
            strip('Wheel door',[[pos(s,t,dz) for s,dz in ((front+.014+width(t),0),
                  (rear-.014-.813*width(t),0),(rear-.014-.813*width(t),.014),
                  (front+.014+width(t),.014))] for t in span(split+.012,limit,21)],'white','gear',key,True,True)
            for t in (w-.136,w-.245):
                s=m-.058
                rod('Leg link',p(s,j*w,h+t-w),pos(s,t,.011),.017,'alloy','gear',key)
                rod('Fairing rail',pos(front+.069+width(t),t,.018),
                    pos(rear-.071-width(t)*.813,t,.018),.015,'titanium','gear',key)
            def le(y):return self.section_at(y)[0]
            def te(y):return sum(self.section_at(y)[:2])
            self.panel_strip('Foreboard',j,span(first-.045,last+.066,13),lambda y:le(y)+.442,front,n=11)
            self.panel_strip('Rear spar',j,span(first-.045,last+.066,13),rear,te,n=11)
            self.panel_strip('Crown',j,span(first-.045,last+.066,13),front,rear,base=.793,n=9)


    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def c0(y):return le(y)+.442-.033*max(0,y-2.596)
        def cut(y):return .782*te(y)+.218*le(y)
        def spar(y):return cut(y)-.129*(te(y)-le(y))
        y0,y1,y2,y3=2.596,4.291,7.37,9.618
        for j,tag in SIDES:
            self.panel_strip('Wing root',j,span(.804,1.362,8),le,c0,n=10)
            for i,a,b,angle in [(1,1.388,y1-.034,20),(2,y1+.023,y3-.021,30)]:
                def shaft(y):return self.section(y,c0(y)-.034,j,0)
                ax=j*(shaft(b)-shaft(a)).normalized()
                key='slat_'+str(i)+tag
                joint(key,shaft(a),ax,rad(angle),'slats','wing')
                # Slat tracks are parallel to the airframe station planes.
                d.RIG[key]['travel']=.136*F-.064*U
                self.panel_strip('Slat',j,span(a,b,19),le,lambda y:c0(y)-.026,'chrome',key,n=14)
                for v in span(a+.209,b-.208,4 if i==2 else 3):
                    at=shaft(v)+.017*F
                    rod('Track roller',at-.064*j*ax,at+.064*j*ax,.026,'steel','wing',key)
            self.panel_strip('Slat fence',j,[y1-.012,y1],le,c0,n=8)
            for n,l,r,tracks in [(1,y0,y1,(2.953,4.028)),(2,y1,y2,(4.751,6.769))]:
                self.panel_strip('Wing',j,span(l,r,14),c0,spar,'white',n=20)
                edges=[l,r] if n==1 else [l,.5*(l+r),r]
                for ix,(lo,hi) in enumerate(zip(edges,edges[1:])):
                    i=n+ix
                    angle=68 if self.tri else (68,50,37)[i-1]
                    self.jet_spoiler(j,tag,lo+.027,hi-.027,spar,cut,'brake_'+str(i)+tag,'spoilers',angle)
                    for y in (lo,hi-.019):
                        self.panel_strip('Web',j,[y,y+.019],spar,cut,'silver',n=4)
                def hinge(y):return self.section(y,cut(y),j,0)
                a,b=l+(.064 if n==1 else .084),r-.024
                axis=j*(hinge(b)-hinge(a)).normalized()
                k,q='flap_'+str(n)+tag,'vane_'+str(n)+tag
                for driven,angle,dx,dz in [(k,40,.213,.074),(q,19,.091,.026)]:
                    joint(driven,hinge(a),axis,-rad(angle),'flaps','wing')
                    v=-dx*F-dz*U
                    d.RIG[driven]['travel']=v-axis*v.dot(axis)
                def slot(y):return cut(y)+.20-.011*(y-2.6)
                self.panel_strip('Slot vane',j,span(a,b,10),lambda y:cut(y)+.012,
                    lambda y:slot(y)-.011,'white',q,n=7)
                self.panel_strip('Fowler flap',j,span(a,b,14),slot,te,'white',k,n=16)
                for idx,y in enumerate(tracks):
                    o=hinge(y)
                    def bulb(x):
                        w=.048*max(.009,1-((x+.138)/.48)**2)**.611
                        v=o-x*F-U*(.209+.022*x)
                        return [v+w*(.924*Y*cos(t)+1.109*U*sin(t)) for t in span(0,tau,14)[:-1]]
                    strip('Front fairing',[bulb(t) for t in span(-.603,-.114,11)],'white','wing',None,True,True)
                    strip('Rear fairing',[bulb(t) for t in span(.214,.336,8)],'titanium','wing',k,True,True)
                    rod('Mount',o+.304*F-.231*U,o+.301*F-.009*U,.018,'steel','wing')
                    rod('Pylon',o-.266*F-.21*U,o-.266*F-.036*U,.013,'alloy','wing',k)
                    self.fowler_scissors(j,str(n)+tag,idx,o,hinge(a),axis,k,q,offset=.161 if n==2 else .123)
            self.panel_strip('Outboard spar',j,span(y2,y3,19),c0,cut,n=19)
            a,b=y2+.043,y3-.124
            def pin(y):return self.section(y,cut(y)+.012,j,0)
            ax=j*(pin(b)-pin(a)).normalized()
            key='aileron_'+tag
            ratio=149/152
            joint(key,pin(a),ax,rad((25+1/3)*j),'ailerons','wing',
                    motion=[(-1,-ratio if j==1 else -1),(0,0),(1,1 if j==1 else ratio)])
            self.panel_strip('Aileron',j,span(a,b,15),lambda y:cut(y)+.027,te,'white',key,n=11)
            for y in (a+.08,a+.998,b-.115):
                control_bearing(pin(y),ax,F,key,'wing',r=.004)
            for y in span(a+.094,b-.091,14):
                s=cut(y)-.147
                bars('Vortex generator',[self.section(y,s,j,1),self.section(y+.01,s+.055,j,1),
                    self.section(y+.01,s+.055,j,1,.023),self.section(y,s+.005,j,1,.007)],'silver','wing')
            self.panel_strip('Outer rib',j,span(b+.023,y3,6),cut,te,part='wingtip',n=6)
            def winglet(t):
                dy,z,rise,cx,ang=c.profile([(0,0,0,0,1,0),(.182,.358,.049,.174,.901,.28),
                    (.311,.544,.185,.352,.819,.798),(.559,.768,.662,.742,.572,1.158),
                    (.887,1.011,1.366,1.409,.259,1.27),(1,1.063,1.526,1.589,.092,1.276)],t)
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


    def buckets(self,tag,y,z,x,end,r,out):
        # Opposing, pivoting target shells. The slots beside the exhaust
        # stay clear of the two beams attached to the fixed thrust frame.
        p=self.p
        samples=getattr(self,'target_samples',26)
        centre=1-.155*(r/.531)/(end-x)
        pivot=x+centre*(end-x)
        def pt(u,a,o=0):
            s=x+u*(end-x)
            rr=r+(out-r)*(.586*u+.414*u*u)+o
            return p(s,y+rr*cos(a),z+rr*sin(a))
        def offset(u):return .379+.082*math.exp(-((u-centre)*12)**2)
        for side in (0,pi):
            strip('Beam',[[pt(u,side+a*(offset(u)-.023),-.005-.112*max(0,(u-.77)/.079))
                      for a in span(-1,1,10)] for u in span(0,.851,26)],'white','engine')
        for sign in (-1,1):
            k='target_'+('up_' if sign>0 else 'low_')+tag
            h=.461*out
            joint(k,p(pivot,y,z+sign*h),Y,rad(-sign*61),'reverse','engine')
            def pt1(u,v,dz=0):
                a=offset(u)
                return pt(u,sign*(a+v*(pi-2*a)),dz)
            for o,col in ((0,'white'),(-.013,'gunmetal')):
                strip('Clamshell',[[pt1(u,v,o) for v in span(0,1,22)] for u in span(.012,1,samples)],col,'engine',k)
            for u in (.012,1):
                strip('Lip',[[pt1(u,v),pt1(u,v,-.013)] for v in span(0,1,22)],'titanium','engine',k)
            strip('Return',[[pt1(1,v,-.013),p(end-.008,y+out*.886*cos(pi*v),z+sign*.369*out)]
                    for v in span(0,1,22)],'steel','engine',k)
            for v in (0,1):
                strip('Seam',[[pt1(u,v),pt1(u,v,-.013)] for u in span(.012,1,samples)],'silver','engine',k)
                a=p(pivot,y+out*(.801 if v==0 else -.801),z+h*sign)
                rod('Target pin',a+.016*Y,a-.016*Y,.017,'chrome','engine')
        part_ring('Nozzle',lambda u,a:pt(u,a,-.047),[.005,.343],'titanium')
        strip('Exhaust lip',[[pt(.343,t,o) for t in span(0,tau,41)[:-1]]
                for o in (-.047,-.066)],'alloy','engine',None,True)
        part_ring('Inner liner',lambda u,a:pt(u,a,-.066),[.002,.343],'gunmetal')
        rod('Turbine',p(x,y,z),p(x+.004,y,z),r,'jet','engine',None,40)
        self.mixer(x,(end-x)*.51,y,z,r)

    def mixer(self,x,length,y,z,r):
        p=self.p
        def lobe(u,a):
            radius=r*(.512+u*.065+.126*u*cos(12*a))
            return p(x+length*(u+.154*u*cos(12*a)),y+radius*cos(a),z+radius*sin(a))
        part_ring('Mixer',lobe,[0,.3,.75,1],'alloy',steps=74)
        part_ring('Plug',lambda u,t:p(x+length*1.104*u,y+r*.361*(1-u)*cos(t),
                  z+r*.361*(1-u)*sin(t)),[.01,.27,.999],'gunmetal',cap=True)

    def engines(self):
        p=self.p
        if self.tri:
            x,y,z,end=13.442,1.707,2.945,16.704
            a,b,d0=x+.47,x+1.83,end-.417
            fan=.386
            shell=[(x,.438),(x+.069,.505),(x+.239,.546),(a,.553),(a+.668,.571),(b,.531),
                   (d0-.235,.439),(d0,.409),(end,.36)]
        else:
            x,y,z,end=13.563,1.794,2.997,17.453
            a,b,d0=x+.54,x+2.161,end-1.083
            fan=.472
            shell=[(x,.526),(x+.06,.61),(x+.251,.668),(a,.68),(a+.636,.695),(b,.649),
                   (d0-.203,.616),(d0,.591)]
        for j,tag in SIDES:
            def skin(s,t,o=0):
                r=c.profile(shell,s)[0]+o
                delta=(.039 if self.tri else .062)*math.exp(-((s-a-.417)/.86)**2)
                return p(s,j*(y+r*cos(t)),z+r*sin(t)-delta*max(0,-sin(t))**2)
            for lo,hi,n,col in [(x,x+.132,13,'chrome'),(x+.132,a,8,'white'),(b,d0,12,'white')]:
                part_ring('Fairing',skin,dense(lo,hi,shell,n),col,steps=48)
            strip('Inlet',[[p(s,j*(y+r*cos(t)),z+r*sin(t)-q*max(0,-sin(t))**2)
                      for t in span(0,tau,48)[:-1]]
                    for s,r,q in [(x,shell[0][1],.014),(x+.018,fan+.029,.009),(x+.099,fan+.013,0)]],
                    'chrome','engine',None,True)
            part_ring('Acoustic liner',lambda s,t:p(s,y*j+(fan+.013)*cos(t),z+(fan+.013)*sin(t)),
                      [x+.099,a+.113],'gunmetal')
            self.fan_stage(tag,p(a+.024,y*j,z),fan,22 if self.tri else 24,
                           548 if self.tri else 481,cone=.349 if self.tri else .314,
                           finish='silvergrey',sweep=.133 if self.tri else .274)
            self.cowl_access(tag,j,a,b,skin,skin((a+b)/2,1.122,.032),
                           .084 if self.tri else .115,'white',71)
            if not self.tri:
                def mark(u,v):return skin(a+.211+(u if j>0 else 1-u)*(b-a-.411),-.152+.413*v,.009)
                self.mark('2000LXS',mark,'satinblue','engine','cover_'+tag)
            for i in range(4):
                nut(skin(x+.19+.047*i,-.594,.008),Y*j,.008,'gunmetal','engine')
            for i in range(2):
                o=skin(x+.156,-.849+.079*i,.005)
                rod('Scoop',o,o-.239*F,.023,'titanium','engine')
            foil('Pylon',[(p(x+.901+.475*v,j*(.577+.727*v),z-.105+.103*v),
                   2.131-.822*v) for v in span(0,1,13)],-F,U,'white','engine',tc=.112)
            if self.tri:
                part_ring('Nozzle',skin,[d0,end-.057],'titanium')
                part_ring('Lip',skin,[end-.057,end],'chrome')
                part_ring('Liner',lambda s,t:skin(s,t,-.013),[d0,end],'gunmetal')
                rod('Duct',p(d0,j*y,z),p(d0+.007,j*y,z),.41,'jet','engine',None,42)
                self.mixer(d0,.319,j*y,z,.411)
            else:self.buckets(tag,j*y,z,d0,end,.591,.408)
        self.anchor['engine']=p(x+.25,-y,z+.041)
        if self.tri:self.centre_engine()

    def centre_engine(self):
        p=self.p
        x,z=13.022,4.01
        # S-shaped passage above the baggage hold. Unlike the outboard
        # engines, the centre engine is not visible straight through the lip.
        def duct(s,t,o=0):
            y,r=c.profile([(x,z,.422),(x+.179,z,.403),(13.86,3.974,.405),
                     (14.88,3.56,.405),(15.86,2.978,.405),(16.321,2.866,.406),(16.712,2.866,.406)],s)
            return p(s,(r+o)*cos(t),y+(r+o)*sin(t))
        def outer(s,t,o=0):
            y,r=c.profile([(x,z,.422),(x+.047,z,.475),(x+.243,z,.504),
                     (13.86,z,.519),(15.14,3.939,.54),(16.613,3.772,.461),
                     (17.696,3.479,.575),(18.678,3.211,.396),(19.276,2.836,.391)],s)
            return p(s,(r+o)*cos(t),y+(r+o)*sin(t))
        part_ring('Intake',duct,span(x,x+.115,7),'chrome')
        part_ring('S duct',duct,span(x+.115,16.712,43),'steel')
        part_ring('Inlet lips',outer,span(x,x+.159,13),'chrome')
        part_ring('Spine',outer,span(x+.159,19.276,56),'white')
        self.fan_stage('C',p(16.58,0,2.866),.386,22,548,cone=.349,finish='silvergrey',sweep=.133)
        for j,tag in SIDES:
            for a,b in [(self.hatch[0],self.hatch[1]),(self.hatch[1],self.fair_end),(self.fair_end,17.693)]:
                def neck(u,v):
                    s=a+u*(b-a)
                    l=self.sk(j,s,self.crown_cut(s))
                    r=outer(s,0 if j>0 else pi)
                    q=p(s,r.y+.054*j,l.z+.11)
                    return l.lerp(q,v).lerp(q.lerp(r,v),v)
                sheet('Inlet saddle',neck,'white','engine',None,21,7)
            def reg(u,v):return outer(13.41+1.645*(u if j>0 else 1-u),(v-.5)*.577*j+(pi if j<0 else 0),.009)
            self.mark('ES-SLS',reg,'titanium','engine')
        self.buckets('C',0,2.733,19.283,20.21,.484,.388)


    def tail(self):
        p=self.p
        z=4.624 if self.tri else 4.216
        start=4.178 if self.tri else 3.388
        top=self.H-.158
        # The dihedral-free tailplanes pivot just above the engine pod.
        # Leave the sweep of the single rudder clear between the elevators.
        def pin(h):return 17.693+(h-z)*.377
        def trail(h):return 18.437+(h-z)*.279
        def leading(h):
            u=(h-z)/(top-z)
            if self.tri:
                return 15.655+u*2.063-.584*max(-u,0)**2
            return 15.416+2.189*u-1.201*max(-u,0)**2
        def skin(h,u,j,o=0):
            s=leading(h)
            w=pin(h)-s-.014
            return p(s+u*w,j*(min(.162,w*d.naca(u,.153))+.006+o),h)
        base=3.282 if self.tri else 3.056
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,53)[:-1]]
               for h in span(base,top,35)],'white','vstab',None,True,True)
        def blade(h):
            w=trail(h)-pin(h)-.021
            return p(pin(h)+.021+.25*w,0,h),w
        ax=U-.377*F
        joint('rudder',p(pin(start),0,start),ax,rad(29),'rudder','vstab')
        foil('Rudder',[blade(h) for h in span(start,top-.208,16)],-F,Y,'white','vstab','rudder',tc=.157)
        for h in span(start+.133,top-.269,4):control_bearing(p(pin(h),0,h),ax,F,'rudder','vstab',r=.006)
        foil('Fin base',[blade(h) for h in span(base,start-.023,8)],-F,Y,'white','vstab',tc=.153)
        foil('Upper fillet',[blade(h) for h in span(top-.177,top,6)],-F,Y,'white','vstab',tc=.143)
        p1=trail(top)-.884
        oval('Fin radome',p(p1,0,top-.022),(1.039,.184,.18),'white','vstab')
        oval('Beacon',p(p1+.832,0,top+.051),(.066,.032,.043),'ruby','vstab')
        for j,tag in SIDES:
            # Curved red flash on the 900LX. Slim double blue sweep on the twin.
            for i,colour in enumerate(('ruby','gunmetal') if self.tri else ('midnight','satinblue')):
                def flash(u,v):
                    if self.tri:
                        r=1-u if i else u
                        h=z+(.285+.994*r+.116*u*v if i==0 else 1.422+.715*u+.128*u*v)
                        a=.087+.836*(1-(1-u)**2) if i==0 else .919-.547*sin(pi*u)
                    else:
                        h=top-.437-.386*u-.203*i+v*.106*(1-u*.766)
                        a=.017+.974*u
                    return skin(h,a,j,.008)
                sheet('Fin livery',flash,colour,'vstab',None,22,3)
            rail('Leading rim',[skin(h,.015,j,.006) for h in span(z+.084,top-.144,21)],.007,'silver','vstab')
            for i in range(5):
                s=self.body[-1][0]-1.16-.061*i
                rail('Vent',[self.sk(j,s,t,.009) for t in span(-.347,-.122,8)],.013,'titanium','fuselage')
        if not self.tri:
            o=p(19.712,0,2.842)
            rod('APU exhaust',o,o-.128*F,.113,'titanium','fuselage',None,26)
            rod('APU duct',o-.127*F,o-.13*F,.097,'jet','fuselage',None,26)
        else:
            s=18.156
            o=self.sk(-1,s,-.076,.02)
            rod('APU exhaust',o+.037*Y,o-.013*Y,.117,'titanium','fuselage',None,26)
            rod('APU duct',o-.012*Y,o-.014*Y,.101,'jet','fuselage',None,26)
        self.stab(z)
        self.anchor.update(vstab=p(pin(z+1.637)-.373,-.113,z+1.637),
                           hstab=p(18.304,-1.988,z))

    def stab(self,z):
        p=self.p
        tip=3.871 if self.tri else 3.91
        end=20.091 if self.tri else self.L
        def line(y):return end-.459-.382*(tip-y)
        def edge(y):return end-.278*(tip-y)
        def nose(y):return end-3.933+.629*y+.143*max(0,1-(tip-y)/.245)**2
        def loc(s,j,y):return p(s,j*y,z-.049*y)
        parent='stabilizer'
        o=p(17.4,0,z)
        joint(parent,o,Y,-rad(10),'trim','hstab',motion=[(-1,-.2),(0,0),(1,1)])
        rod('Trim shaft',o-Y*.319,o+Y*.319,.04,'gunmetal','hstab')
        for j,tag in SIDES:
            def panel(y):
                lo=nose(y)
                end=line(y)-.027-.608*max(0,1-(y-.198)/.354)
                return loc(lo+.25*(end-lo),j,y),end-lo
            def moving(y):
                w=edge(y)-line(y)-.015
                return loc(line(y)+.015+.25*w,j,y),w
            foil('Stabilizer',[panel(y) for y in span(.199,tip,38)],-F,U,'white','hstab',parent,tc=.121)
            rail('Polished edge',[loc(nose(y),j,y) for y in span(.224,tip-.159,28)],.017,'silvergrey','hstab',parent)
            key='elevator_'+tag
            ax=Y+j*(-.049*U-.382*F)
            joint(key,loc(line(.617),j,.617),ax,-rad(20),'elevators','hstab',parent,
                   motion=[(-1,-1),(0,0),(1,.8)])
            for y in (.672,1.731,2.805,3.676):
                control_bearing(loc(line(y),j,y),ax,F,key,'hstab',parent,.008)
            foil('Elevator',[moving(y) for y in span(.594,tip,18)],-F,U,'white','hstab',key,tc=.131)

class F2(Classic):
    tri=False
    windows=[5.852+.523*i for i in range(9)]
    exit_index=6
    seats=[(5.913,-1),(7.237,1),(8.358,-1),(9.656,1)]
    fair_end=14.339
    L,H=20.23,7.11
    ng=1.597,3.793,.254,3.314
    brow=1.86,2.337
    entry=3.934,4.795,1.441,3.19
    main=10.704,2.225,1.226
    hatch=11.955,12.931,1.729,2.483
    body=[(.001,.012,1.741,1.763,2),(.042,.108,1.688,1.837,2),(.205,.257,1.591,1.97,2),
          (.779,.493,1.417,2.287,2.023),(1.476,.751,1.314,2.573,2.066),(1.86,.876,1.271,2.673,2.098),
          (2.337,.997,1.219,3.102,2.115),(2.813,1.097,1.182,3.35,2.151),
          (3.446,1.185,1.172,3.524,2.132),(4.659,1.245,1.146,3.64,2.053),
          (5.851,1.25,1.144,3.647,2.012),(11.938,1.249,1.149,3.645,2),
          (13.091,1.186,1.168,3.634,2),(14.442,1.088,1.261,3.55,2.021),
          (16.336,.854,1.477,3.413,2.063),(17.891,.674,1.682,3.227,2.052),
          (18.897,.47,1.965,3.164,2.018),(19.547,.303,2.247,3.044,2),(19.719,.119,2.722,2.957,2)]

class F9(Classic):
    tri=True
    windows=[5.375+.523*i for i in range(12)]
    exit_index=7
    seats=[(5.651,-1),(6.973,1),(8.061,-1),(9.481,1),(10.278,-1),(11.74,1)]
    fair_end=15.527
    L,H=20.21,7.55
    ng=1.563,3.747,.254,3.271
    brow=1.834,2.313
    entry=3.927,4.766,1.426,3.164
    main=11.171,2.225,1.259
    hatch=13.343,14.322,1.501,2.283
    body=[(.001,.012,1.754,1.771,2),(.037,.099,1.698,1.843,2),(.201,.244,1.594,1.977,2),
          (.793,.502,1.414,2.295,2.042),(1.496,.757,1.281,2.562,2.079),(1.834,.888,1.239,2.662,2.12),
          (2.313,.988,1.197,3.094,2.126),(2.784,1.083,1.171,3.362,2.142),
          (3.452,1.185,1.15,3.54,2.124),(4.673,1.242,1.141,3.631,2.06),
          (5.884,1.25,1.139,3.638,2.01),(13.333,1.25,1.142,3.637,2),
          (14.581,1.227,1.154,3.636,2.051),(15.945,1.094,1.325,3.595,2.125),
          (17.704,.836,1.663,3.594,2.038),(18.799,.649,1.873,3.477,2),
          (19.037,.538,2.162,3.359,2),(19.281,.484,2.249,3.217,2)]

def build(stage,id):
    g=(F9 if id=='f900lx' else F2)(stage)
    g.paint()
    g.nose()
    g.cabin()
    g.keel()
    g.wing()
    g.engines()
    g.tail()
    g.optimize()
    g.finish_aircraft(id,'Dassault Falcon '+('900LX' if g.tri else '2000LXS'),
        engines=3 if g.tri else 2,clock=jet_clock,fixed=False,takeoffFlaps=.5)
