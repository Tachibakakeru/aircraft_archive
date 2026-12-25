"""EMB-500 Phenom 100EX and EMB-505 Phenom 300EV in metres.
Drawings measured separately on Embraer brochure spreads 21 and 10.
Coordinates (station aft, port, height). See models/blender/README.md.
"""
from bizjet_parts import *

class Phenom(Jet):
    labels=dict(Jet.labels,trim=Turbine.labels['trim'],
        cargo_fwd=('機鼻行李艙門','Nose baggage door','前部荷物扉'),
        cargo_aft=('後行李艙門','Aft baggage door','後部荷物扉'),
        spoilers=('擾流板／減速板','Spoilers / speed brakes','スポイラー／スピードブレーキ'))
    def paint(self):
        self.base_paint(phgreen=(.021,.851,.145),ocean=(.024,.041,.083) if self.large else (.019,.027,.054),
            ash=(.351,.387,.422),aluminium=(.669,.712,.81),
            ceramic=(.876,.829,.736),metallic=(.375,.444,.508),cream=(.7,.49,.275))
    def flight_deck(self,s,z):
        self.display_well(s,z+.774,[(i*.346,0,.149,.104) for i in (-1,0,1)])
        for j in (-1,1):self.garmin(s+.088,j*.105,z+.517,.074,.072)
    def nose(self):
        p=self.p
        a,b,w,h,nx,nr=self.ng
        s0,s1,z0,z1=self.nose_door
        x0,x1,m0,m1=self.panes
        for j,tag in SIDES:
            end=self.entry[0]
            for l,r in zip((.001,a,s0,s1,x0,b),(a,s0,s1,x0,b,end)):
                assert l<r
                top=z0 if l==s0 and j==1 else self.dims(x0)[2] if l>=x0 else None
                self.section_band(j,l,r,lambda s:self.vert(s,self.belly(s,w)) if a<=l<b else -pi/2,
                    (lambda s:self.vert(s,top)) if top else pi/2,'white',13,22)
                if l==s0 and j==1:
                    self.section_band(j,l,r,lambda s:self.vert(s,z1),pi/2,'white',13,8)
                    self.hold(True,l,r,z0,z1)
            def at(u,v,o=0,side=False):
                x=x0+(x1-x0)*v
                mid=m0+(m1-m0)*v
                s=mid-.001+(end-mid)*u if side else x+(mid-x)*u*u
                return self.sk(j,s,self.vert(s,self.dims(x)[2]),o)
            def side(u,v,o=0):return at(u,v,o,True)
            glazed('Windscreen',at,[(.041,.06),(.931,.093),(.912,.864),(.065,.941)],
                  'white',r=.132,edge_steps=11,border_steps=7,rings=12)
            glazed('Side light',side,[(.047,.089),(.783,.093),(.708,.813),(.074,.895)],'white',r=.31,edge_steps=9,rings=9)
            self.section_band(j,x1,end,lambda s:self.vert(s,self.dims(x1)[2]),pi/2,'white',9,11)
            rail('Radome join',[self.sk(j,s0-.068,t,.002) for t in
                    span(self.vert(s0-.068,self.belly(s0-.068,w)),pi/2,28)],.002,'silvergrey','fuselage')
            s=m0+.061
            z=self.dims(x0)[2]
            self.mark('PHENOM '+('300EV' if self.large else '100EX'),lambda u,v:
                  self.sk(j,s+.564*(u if j>0 else 1-u),self.vert(s,z-.162+.053*v),.008),'ocean','fuselage')
            pos=self.sk(j,x0+.412,self.vert(x0+.412,z-.482),.004)
            oval('Port',pos,(.089,.02,.074),'slate','cockpit')
            rod('Pressure probe',pos,pos+j*Y*.061,.021,'alloy','cockpit')
            rod('Pitot head',pos+j*Y*.061,pos+j*Y*.061+F*.123,.012,'chrome','cockpit')
            for k in (s1+.049,s1+.283):
                xyz=self.sk(j,k,self.vert(k,z-.559),.004)
                nut(xyz,j*Y,.017,'gunmetal','cockpit')
            self.stripes(j,s1,end)
        self.bulk(.004,'white')
        self.anchor.update(cockpit=p(m1,-.698,z+.215),windshield=p(x0+.325,-.285,z+.151))
        self.frontgear()

    def hold(self,nose,a,b,low,high):
        # Goosenecks move the door out of its aperture. The aft hatch
        # opens under the pylon. The loading floor is below the opening.
        key='nose_hatch' if nose else 'aft_hatch'
        color='white' if nose else 'ocean'
        opening=self.wall(1,a,b,low,high)
        f=self.wall(1,a+.019,b-.019,low+.016,high-.018)
        p=self.p
        sill(opening,'Jamb','fuselage',None)
        A=f(.025,1)+Y*(.062 if self.large else .013)+U*.032
        B=f(.975,1)+Y*(.062 if self.large else .013)+U*.032
        joint(key,A,A-B,rad(98 if nose else 74),'cargo_fwd' if nose else 'cargo_aft','fuselage')
        sill(f,'Door gasket','fuselage',key)
        sheet('Baggage hatch',f,color,'fuselage',key,14,17)
        sheet('Lining',lambda u,v:f(u,v,-.024),'cream','fuselage',key,11,12)
        for u in (.148,.81):
            point=A.lerp(B,u)
            rod('Hinge barrel',point+.038*F,point-.038*F,.011,'alloy','fuselage')
            rod('Gooseneck',point,f(u,.917,.003),.007,'alloy','fuselage',key)
            rod('Latch',f(u,.061,.006),f(u+.093,.061,.006),.008,'metallic','fuselage',key)
        for v in (.144,.854):
            rail('Stiffener',[f(u,v,-.024) for u in span(.083,.916,11)],.007,'bronze','fuselage',key)
        def depth(u,v):
            return p(a+.061+u*(b-a-.122),.239 if nose else -.24,low+.041+(high-low-.092)*v)
        for name,v in (('Loading deck',0),('Ceiling',1)):
            strip(name,[[opening(u,v),depth(u,v)] for u in span(0,1,15)],'suede','fuselage')
        for u in (0,1):
            strip('Sidewall',[[opening(u,v),depth(u,v)] for v in span(0,1,13)],'cream','fuselage')
        sheet('Hold',depth,'bronze')
        for u in (.101,.308,.516,.726,.892):
            rod('Skid',opening(u,.005),depth(u,.005),.005,'alloy','fuselage')
            rod('Webbing',depth(u,0)+Y*.008,depth(u,1)+Y*.008,.006,'ink','fuselage')

    def frontgear(self):
        p=self.p
        a,b,w,z,x,r=self.ng
        # Long paired doors remain open with the leg down.
        k='leg_N'
        pin=p(x+.083,0,z+.174)
        bot=p(x,0,r)
        def roof(s,y):
            w0,lo,hi,n=self.dims(s)
            return p(s,y,min(z+.497,hi-(self.belly(s,y)-lo)-.036))
        def lip(s):return z-.012-.024*(s-a)
        for j,tag in SIDES:
            shade='white'
            ss=span(a,b,25)
            strip('Chin',[[p(s,w*j,self.belly(s,w)),p(s,w*j,lip(s))] for s in ss],shade,'fuselage')
            strip('Chin return',[[p(s,w*j,lip(s)),p(s,(w-.005)*j,lip(s)+.006)] for s in ss],shade,'gear')
            strip('Well rail',[[p(s,w*j,lip(s)+.007),roof(s,w*j)] for s in ss],'slate','gear')
            dkey='nose_leaf_'+tag
            u=p(a,j*(w-.009),lip(a))
            axis=F+.024*U
            joint(dkey,u,axis,rad(91*j),'gear','gear',
                motion=[(0,1),(.716 if j==1 else .783,1),(.962 if j==1 else 1,0),(1,0)] if j==1 else
                       [(0,1),(.783,1),(1,0)])
            def leaf(s,t,h=0):return p(s,t*j,lip(s)+h)
            strip('Nose leaf',[[leaf(s,t,h) for t,h in ((.002,0),(w-.018,0),(w-.018,.011),(.002,.011))]
                  for s in span(a+.012,b-.012,7)],shade,'gear',dkey,True,True)
            if j==1:
                strip('Door lip',[[leaf(s,t,.013) for t in (-.011,.023)] for s in (a+.021,b-.02)],
                    'jet','gear',dkey)
            for s in (a+.132,x-.341,b-.123):
                q=leaf(s,w-.009)
                rod('Door pin',q-axis*.049,q+axis*.049,.007,'alloy','gear')
                rod('Door tang',q,leaf(s,w-.046,.007),.005,'metallic','gear',dkey)
                rod('Stiffener',leaf(s,.021,.013),leaf(s,w-.035,.013),.005,'alloy','gear',dkey)
        strip('Well roof',[[roof(s,y) for y in span(-w,w,9)] for s in ss],'carbon','gear')
        for s in (a,b):
            strip('End wall',[[p(s,y,lip(s)+.003),roof(s,y)] for y in span(-w,w,8)],'white','gear')
        joint(k,pin,Y,-rad(89),'gear','gear',motion=[(0,0),(.731,1),(1,1)])
        def at(t):return pin.lerp(bot,t)
        rod('Trunnion',pin-w*Y,pin+w*Y,.028,'steel','gear')
        rod('Cylinder',pin,at(.491),.042,'white','gear',k)
        rod('Collar',at(.48),at(.518),.049,'slate','gear',k)
        rod('Oleo',at(.51),at(.716),.026,'chrome','gear',k)
        joint('fork',pin,bot-pin,rad(16 if self.large else 21),'steer','gear',k)
        rod('Kingpin',at(.697),at(.765),.037,'white','gear','fork')
        for j in (-1,1):
            rail('Scissors',[at(.41)+.038*j*Y,at(.55)-F*.101+.027*j*Y,at(.69)+.021*j*Y],
                 .01,'alloy','gear',k)
            rail('Fork',[at(.736),at(.816)+Y*j*.104+.052*F,bot+Y*j*.104],.017,'white','gear','fork')
            rod('Axle spindle',bot+Y*j*.062,bot+Y*j*.109,.018,'chrome','gear','fork')
        self.wheel('wheel_N',bot,r,.134,self.cycles,'fork')
        self.anchor['gear']=bot

    def stairs(self,f):
        p=self.p
        a,b,z,top=self.entry
        k='airstair'
        o=f(.5,0)+.021*Y-.023*U
        angle=rad(134 if self.large else 132)
        joint(k,o,F,-angle,'cabin_doors','fuselage')
        sheet('Door',f,'white','fuselage',k,9,29)
        sheet('Inside panel',lambda u,v:f(u,v,-.032),'pearl','fuselage',k,8,24)
        for u in (.151,.835):
            t=o+F*(.5-u)*(b-a)
            rod('Hatch pin',t-.04*F,t+.04*F,.011,'chrome','fuselage')
            rod('Hatch lug',t,f(u,.056,-.012),.009,'ash','fuselage',k)
        for u in (.082,.918):
            rail('Side stringer',[f(u,v,-.088) for v in span(.06,.928,14)],.019,'satin','fuselage',k)
            for v in (.141,.438,.71,.89):rod('Fastening',f(u,v,-.016),f(u,v,-.089),.011,'chrome','fuselage',k)
        for v in (.1,.399):
            rod('Red handle',f(.378,v,.008),f(.706,v,.008),.012,'scarlet','fuselage',k)
            nut(f(.715,v,.006),Y,.019,'jet','fuselage',k)
        rot=Matrix.Rotation(angle,3,F)
        for v in (.204,.441,.688,.877):
            c=f(.5,v,-.149)
            pad('Step',c,F,rot@Y,rot@U,.224,.106,.016,'alloy','fuselage',k)
            pad('Anti skid',c+.018*(rot@U),F,rot@Y,rot@U,.21,.089,.003,'jet','fuselage',k)
            for j in (-1,1):
                rod('Step bracket',c+F*j*.188,f(.5-j*.309,v,-.041),.011,'metallic','fuselage',k)

    def stripes(self,j,a,b,k=None):
        def band(x):return c.profile(self.water,x)[0]
        if self.large:
            contour=[(1.919,1.423),(2.967,1.635),(3.647,1.889),(4.106,2.267),(4.634,2.523),
                     (5.461,2.564),(7.696,2.54),(8.649,2.521),(9.968,2.532),(10.16,2.547)]
            def upper(s):return c.profile(contour,s)[0]
            self.trim_band(j,a,b,upper,lambda s:upper(s)+.016,'ash',k,.008)
        else:
            self.trim_band(j,a,b,lambda s:band(s)+.159,lambda s:band(s)+.174,'ash',k,.005)
        if b<=self.entry[0]:return
        # Stop the dark sweep at the lower edge of each window surround.
        if not k or k=='airstair':
            self.trim_band(j,a,b,lambda s:band(s)-.048,band,'aluminium',k)
            if b<=self.entry[1]:
                self.trim_band(j,a,b,lambda s:self.entry[2]+.039,lambda s:band(s)-.05,'ocean',k)

    def sillline(self,s):
        b=self.entry[1]
        return np.interp(s,[b,b+.367,self.aft[0]-.353,self.aft[0],self.aft[1],self.belt[2]],
                            [-pi/2,-.547,-.547,-1.17,-1.364,-pi/2])

    def cabin(self):
        p=self.p
        self.club(*self.interior)
        a,b,z,h=self.entry
        x0,x1,x2=self.belt
        b0,b1,z0,z1=self.aft
        self.bulk(b0-.073,'bronze')
        for j,tag in SIDES:
            last=b
            for i,win in enumerate((*self.windows,0)):
                # Buffer around the last light for the wing-root fillet.
                end=(self.windows[i+1]+win)*.5 if i+1<len(self.windows) else (win+.394 if win else b0)
                ex=j<0 and i==self.exit_window
                if i==0:
                    k='airstair' if j>0 else None
                    self.section_band(j,a,b,-pi/2,lambda s:self.vert(s,z),'white')
                    self.section_band(j,a,b,lambda s:self.vert(s,h),pi/2,'white')
                    opening=self.wall(j,a,b,z,h)
                    if k:
                        f=self.wall(j,a+.016,b-.016,z+.016,h-.016)
                        self.stairs(f)
                        sill(opening,'Jamb','fuselage',None)
                        sill(f,'Seal','fuselage',k)
                        self.stripes(j,a+.026,b-.026,k)
                    else:
                        sheet('Skin',opening,'white')
                        self.stripes(j,a,b)
                low,hi=self.lights
                if ex:low-=.123;hi+=.063
                floor=self.sillline
                def color_line(s):return min(low-.01,max(self.sk(j,s,floor(s)).z+.013,c.profile(self.water,s)[0]-.049))
                self.section_band(j,last,end,floor,lambda s:self.vert(s,color_line(s)),'ocean',19,15)
                self.section_band(j,last,end,lambda s:self.vert(s,color_line(s)),lambda s:self.vert(s,low),'white',17,6)
                self.section_band(j,last,end,lambda s:self.vert(s,hi),pi/2,'white',9,13)
                opening=self.wall(j,last,end,low,hi)
                if win:
                    key='exit_R' if ex else None
                    f=opening
                    if ex:
                        # Removable emergency exit: lift off then move inward.
                        slide(key,'service_door','fuselage',Y*.245+U*.008)
                        sill(opening,'Jamb','fuselage',None)
                        f=self.wall(j,last+.019,end-.019,low+.024,hi-.032)
                        sill(f,'Seal','fuselage',key)
                    if ex:
                        # The safety border follows a rounded rectangle centred
                        # on the exit window, not on the gap to the next light.
                        def ring(m):
                            pts=[]
                            for t in span(.001,tau+.001,65)[:-1]:
                                u=win+(.232+.032*m)*math.copysign(abs(cos(t))**.469,cos(t))
                                h=(low+hi)/2+((hi-low)*.377+.029*m)*math.copysign(abs(sin(t))**.469,sin(t))
                                pts.append(self.sk(j,u,self.vert(u,h),.009))
                            return pts
                        strip('Exit outline',[ring(0),ring(1)],'ocean','fuselage',key,True)
                    x=(win-last)/(end-last)
                    w=(.174 if self.large else .169)/(end-last)
                    y0,y1=(.219,.841) if ex else (.083,.924)
                    glazed('Cabin light',f,[(x-w,y0),(x+w,y0),(x+w,y1),(x-w,y1)],
                        'white','fuselage',key,.354,edge_steps=4,rings=6,border_steps=6)
                    if ex:rod('Exit latch',f(.35,.139,.014),f(.666,.139,.014),.01,'scarlet','fuselage',key)
                else:sheet('Side',opening,'white')
                self.stripes(j,last,end)
                last=end
            # Floor chine beside the luggage hold is independent of its lid.
            def sillline(s):
                return self.sillline(s)
            self.section_band(j,b0,b1,sillline,lambda s:self.vert(s,z0),'ocean',14,9)
            self.section_band(j,b0,b1,lambda s:self.vert(s,z1),pi/2,'ocean',15,13)
            if j==1:self.hold(False,b0,b1,z0,z1)
            else:sheet('Hold wall',self.wall(j,b0,b1,z0,z1),'ocean')
            for s,t in [(b1,x2),(x2,self.body[-1][0])]:
                self.section_band(j,s,t,sillline,pi/2,'ocean',24,31)
            for s in span(b1+.129,b1+.496,9):
                rail('Vent',[self.sk(j,s,t,.007) for t in span(-.172,.147,7)],.009,'gunmetal','fuselage')
            for x in (b+.106,b1+.22):
                t=self.belly(x,.121)
                foil('Bottom aerial',[(p(x,.121*j,t+.033),.177),(p(x+.193,.121*j,t-.174),.068)],
                      -F,j*Y,'white','fuselage',tc=.064)
        self.bulk(self.body[-1][0],'ocean')
        for x in [a+1.228,b0-.889]:
            t=self.dims(x)[2]
            foil('VHF aerial',[(p(x,0,t-.01),.239),(p(x+.153,0,t+.212),.114)],-F,Y,'white','fuselage',tc=.09)
        self.anchor.update(fuselage=p(self.windows[0],-.851,self.lights[0]-.167))


    def leg(self,j,tag):
        m,w,h,trail=self.main
        s=m-trail
        p=self.p
        axle=p(m,j*(w-.149),self.r)
        pin=p(s,j*w,h)
        k='leg_'+tag
        key='shield_'+tag
        joint(k,pin,F,rad(-90*j),'gear','gear')
        rod('Trunnion',pin+.079*F,pin-.125*F,.042,'steel','gear')
        q=p(s,j*w,self.r+.123)
        rod('Cylinder',pin,q,.046,'white','gear',k)
        rod('Collar',q+.092*U,q+.125*U,.055,'silvergrey','gear',k)
        rod('Pivot',q-.068*Y,q+.068*Y,.045,'steel','gear',k)
        rail('Trailing link',[q,q-.082*F-.142*j*Y,axle],.036,'white','gear',k)
        ext=pin-.117*F-.089*U-.146*j*Y
        rod('Shock mount',pin,ext,.032,'white','gear',k)
        top=axle+F*.051+.019*U
        rod('Damper',ext,ext.lerp(top,.606),.039,'alloy','gear',k)
        rod('Piston',ext.lerp(top,.592),top,.024,'chrome','gear',k)
        rod('Eye',top,axle,.031,'gunmetal','gear',k)
        rail('Brake hose',[q-.074*j*Y,q-.163*j*Y-.083*F,axle-.043*j*Y],.009,'sole','gear',k)
        # Wheel plane sits outboard of the fork. Offset the linkage, not
        # the tyre, so the visual tyre centre matches its exposed socket.
        o=axle+Y*j*.149
        rod('Axle spindle',axle,o-Y*j*.069,.024,'metallic','gear',k)
        self.wheel('wheel_'+tag,o,self.r,.172,self.cycles,k)
        outer=w+.245
        centre=w-h+self.r
        R=self.r+.047
        q0=p(s,j*outer,h)
        joint(key,q0,F,rad(-90*j),'gear','gear')
        # Offset mechanical parallelogram keeps both door and leg moving
        # during the whole stroke. The rod is parallel with the retracted axle.
        high=pin-.247*U+.109*F
        low=q0-.247*U+.109*F
        rod('Pushrod boss',high-.014*F,high-.109*F,.009,'metallic','gear',k)
        foot='door_rod_'+tag
        joint(foot,high,F,rad(90*j),'gear','gear',k)
        rod('Pushrod',high+.002*F,low+.002*F,.008,'chrome','gear',foot)
        for t,u in [(high,k),(low,key)]:
            rod('Door eye',t-.017*F,t+.019*F,.014,'white','gear',u)
        def point(x,y,dz=0):
            z=self.deck(y)+dz
            base=p(x,y*j,z)
            return q0+Matrix.Rotation(rad(j*90),3,F)@(base-q0)
        # Contoured rear edge around the exposed wheel. Keep one continuous
        # door instead of splitting the moving skin at the brush seal.
        def curve(y):
            x=self.door_end(y)-.009
            return [point(z,y,dz) for z,dz in ((s-.15,0),(x,0),(x,.012),(s-.15,.012))]
        ys=dense(centre+.055,outer-.012,[(centre+R*cos(t),) for t in span(0,1.39,18)],28)
        strip('Outer shield',[curve(y) for y in ys],'ocean','gear',key,True,True)
        # A radiused edge rolls with the door; clearance all around the pin.
        def return_edge(t):
            y=outer-.012+.074*t
            z=(.011 if self.large else .018)*t*t
            return [point(x,y,z) for x in span(s-.15,self.door_end(y)-.009,5)]
        strip('Shield turn',[return_edge(t) for t in span(0,1,9)],'ocean','gear',key)
        for x in (s-.074,m-.086):
            control_bearing(p(x,j*outer,h),F,U,key,'gear',r=.007)
            rod('Door rib',p(x,j*outer,h)-U*.041,point(x,outer-.106,.007),.009,'alloy','gear',key)
        rod('Door foot',low+.022*F,point(s-.134,outer-.247,.003),.011,'steel','gear',key)
        for x in (s-.05,s+.089):
            rail('Stiffener',[point(x,y,.014) for y in span(centre+.124,outer-.04,6)],.007,'satin','gear',key)

    def door_end(self,y):
        m,w,h,trail=self.main
        r=self.r+.047
        t=y-(w-h+self.r)
        if t<r:
            return m-math.sqrt((r+.004)**2-t*t)
        return m-.04+.062*min(1,(t-r)/.476)

    def deck(self,y):
        m,w,h,_=self.main
        return h-.159+.119*(y-w+h-self.r)


    def underbody(self):
        p=self.p
        m,w,h,trail=self.main
        s=m-trail
        outer=w+.245
        yc=w-h+self.r
        R=self.r+.047
        fore,aft=s-.155,m+R+.009
        x0=self.entry[1]
        x1=self.belt[2]
        self.anchor['gear']=p(m,-w,.35)
        for j,tag in SIDES:
            def lip(s):return self.sk(j,s,self.sillline(s))
            def impact(s):
                t=min(1,max(0,(s-x0)/(fore-.184-x0)),max(0,(x1-s)/(x1-aft-.237)))
                return t*t*(3-2*t)
            def side(s):
                return impact(s)*(yc+.05)
            def floor(s,y):
                v=impact(s)
                return p(s,j*y,self.deck(y)*v+(1-v)*self.belly(s,y))
            def blend(s,t):
                start=floor(s,side(s))
                end=lip(s)
                r=impact(s)*sin(pi*t)
                return start.lerp(end,t)+r*(.211*Y*j-.033*U)
            for l,b in [(x0,fore),(aft,x1)]:
                ss=dense(l,b,[(x0+.367,),(self.aft[0]-.353,), (self.aft[0],),(self.aft[1],)],37)
                strip('Belly',[[floor(x,side(x)*t) for t in span(0,1,8)] for x in ss],'ocean','fuselage')
                strip('Belly chine',[[blend(x,t) for t in span(0,1,17)] for x in ss],'ocean','fuselage')
            # Half ellipse under the stowed wheel, narrow crescent behind it.
            def seal(phi,r=R):return floor(m+r*cos(phi),yc+r*sin(phi))
            ts=span(-pi,0,39)
            strip('Centre keel',[[floor(m+R*cos(t),u*(yc+R*sin(t))) for u in span(0,1,6)]
                 for t in ts],'ocean','fuselage')
            for l,b,y in [(fore,m-R,yc+.05),(m+R,aft,outer+.067)]:
                strip('Keel',[[floor(x,v) for v in span(0,y,9)] for x in (l,b)],'ocean','gear')
            strip('Socket apron',[[floor(m+R*cos(t),y) for y in span(yc+R*sin(t),yc+R,7)]
                    for t in span(0,pi/2-.003,27)],'ocean','gear')
            strip('Shoulder',[[floor(x,y) for x in span(self.door_end(y),m+R,9)]
                     for y in span(yc+R,outer+.067,23)],'ocean','gear')
            strip('Forward lip',[[floor(x,y) for x in (fore-.010,fore)] for y in (yc+.05,outer+.067)],'ocean','gear')
            strip('Aft lip',[[floor(x,y) for x in (aft,aft+.01)] for y in (yc+.05,outer+.067)],'ocean','gear')
            # Only a narrow gap separates the wheel and its flexible seal.
            arc=span(-pi-math.asin(.05/R),pi/2,75)
            strip('Brush seal',[[seal(t,d)+.004*U for d in (R-(.025 if self.large else .014),R)] for t in arc],'ink','gear')
            strip('Rim',[[seal(t),seal(t)+.04*U] for t in arc],'ink','gear')
            strip('Brush backing',[[seal(t,R-(.022 if self.large else .013))+.03*U,seal(t,R+.019)+.063*U] for t in arc],
                  'ink','gear')
            # Beam and liner arch over the folded trailing link.
            def upper(x,y):
                return min(h+.248,self.section(max(.754,y),x,j,1).z-.027)
            def cap(x,y):
                return p(x,j*y,upper(x,y))
            z=h+.219
            ys=span(yc-R-.051,outer,15)
            for x,delta in ((fore,.006),(aft,-.082)):
                strip('Curved liner',[[floor(x,y),cap(x+delta,y)] for y in ys],'cream','gear')
            strip('Wheel well roof',[[cap(x,y) for y in ys] for x in span(fore+.006,aft-.082,14)],'cream','gear')
            for x in (fore,aft):
                strip('Cheek',[[blend(x,t),p(x,j*.88,z)] for t in span(.001,1,16)],'ocean','gear')
            strip('Carry through',[[lip(x),p(x,j*.884,z)] for x in span(fore,aft,9)],'ocean','gear')
            # Pocket behind the hinge gap and aft sill returns: a dark,
            # recessed lip leaves the doors' full swept envelope clear.
            strip('Hinge recess',[[cap(x,outer),p(x,j*(outer+.013),h+.074),
                 p(x,j*(outer+.073),h+.058)] for x in span(fore,aft,11)],'ocean','gear')
            for y in (yc-.269,yc+.106,w+.098):
                rod('Conduit',cap(fore+.097,y)-U*.013,cap(aft-.091,y)-U*.013,.008,'ink','gear')
                for x in (s-.064,m+.111):
                    rod('Clip',cap(x,y),cap(x,y)-.018*U,.009,'alloy','gear')
            for x in (s-.072,s+.106):
                rod('Main attach',p(x,j*w,h),cap(x,w),.015,'steel','gear')
            self.leg(j,tag)


    def engines(self):
        p=self.p
        if self.large:
            x,y,h,fan=9.24,1.467,2.478,.306
            a,b=9.621,10.887
            sections=[(x,.358,.015),(9.256,.387,.025),(9.299,.411,.049),
                 (9.531,.453,.102),(9.918,.476,.128),(10.454,.472,.126),
                 (10.911,.429,.113),(11.394,.323,.072),(11.749,.262,.018)]
        else:
            x,y,h,fan=7.139,1.221,2.329,.236
            a,b=7.443,8.534
            sections=[(x,.272,.019),(7.153,.299,.032),(7.196,.319,.046),
                 (7.378,.359,.112),(7.773,.393,.128),(8.117,.39,.117),
                 (8.722,.331,.102),(9.103,.229,.063),(9.28,.17,.023)]
        tail,r0,_=sections[-1]
        for j,tag in SIDES:
            def at(s,t,o=0):
                r,depth=c.profile(sections,s)
                d=depth*max(0,-sin(t))**2
                return p(s,j*(y+(r+o)*cos(t)),h+(r+o+d)*sin(t))
            for i,m,cnt,col in ((x,x+.134,14,'chrome'),(x+.134,a,6,'ocean'),
                 (b,tail-.082,18,'ocean'),(tail-.082,tail,5,'titanium')):
                part_ring('Nacelle',at,dense(i,m,sections,cnt),col,steps=48)
            ring=sections[0][1]
            strip('Intake',[[p(s,j*(y+r*cos(t)),h+r*sin(t)-d*max(0,-sin(t))**3)
                            for t in span(0,tau,48)[:-1]]
                    for s,r,d in [(x,ring,sections[0][2]),(x+.007,ring-.013,.012),(x+.052,fan+.015,0)]],
                    'chrome','engine',None,True)
            part_ring('Duct',lambda s,t:p(s,y*j+(fan+.011)*cos(t),h+(fan+.011)*sin(t)),
                   [x+.052,a+.07],'gunmetal')
            along=a+.007
            self.fan_stage(tag,p(along,y*j,h),fan,16,504 if self.large else 533,cone=.272,sweep=.264)
            for k in range(6 if self.large else 3):
                t=tau*k/(6 if self.large else 3)
                bolt=p(along-.47*fan,y*j+fan*.229*cos(t),h+fan*.229*sin(t))
                rod('Spinner bolt',bolt,bolt+F*.107*fan,.007,'alloy','engine','fan_'+tag)
            axis=at((a+b)*.5,1.121,.029)
            self.cowl_access(tag,j,a,b,at,axis,.078,'ocean',69)
            def inscription(u,v):return at(a+.166+(u if j>0 else 1-u)*(b-a-.33),-.287+v*.503,.007)
            self.mark('N373EE' if self.large else 'N6032F',inscription,'white','engine','cover_'+tag)
            # The lower intake changes from rounded to narrow and recessed.
            eye=at(x+.177,-pi/2,.002)+.013*U
            def scoop(t,r):
                n=.457 if self.large else .969
                return eye+.061*r*math.copysign(abs(cos(t))**n,cos(t))*Y+(.027 if self.large else .039)*r*math.copysign(abs(sin(t))**n,sin(t))*(U-.737*F)
            strip('Oil inlet',[[scoop(t,k)-F*d for t in span(0,tau,26)[:-1]]
                    for k,d in [(1.21,.065),(1.055,0),(1,.006),(.949,.113)]],'chrome','engine',None,True)
            bars('Inlet shadow',[scoop(t,.99)-.012*F for t in span(0,tau,26)[:-1]],'jet','engine')
            strip('Exhaust',[[p(s,j*(y+r*cos(t)),h+r*sin(t)-d*max(0,-sin(t))**3)
                    for t in span(0,tau,48)[:-1]]
                    for s,r,d in ((tail,r0,sections[-1][-1]),(tail,r0-.012,.013),(tail-.275,r0-.021,0))],
                    'gunmetal','engine',None,True)
            rod('Turbine',p(tail-.275,j*y,h),p(tail-.28,j*y,h),r0,'carbon','engine',None,30)
            part_ring('Core nozzle',lambda u,t:p(tail-.274+.204*u,j*y+.46*r0*(1-u)*cos(t),
                      h+.46*r0*(1-u)*sin(t)),[0,.2,.501,.967],'titanium',cap=True)
            def chord(v):
                w=(1.433-.523*v) if self.large else (1.294-.489*v)
                return p(a+.461+.143*v,j*(.459+v*(y-.667)),h-.094*v),w
            foil('Pylon',[chord(v) for v in span(0,1,10)],-F,U,'white' if self.large else 'ocean','engine',tc=.113)
            for i in range(6):
                pt=at(tail-.364-.034*i,-.709,.003)
                rod('Gills',pt,pt+.065*U+.054*j*Y,.005,'ink','engine')
        self.anchor['engine']=p(x+.136,-y,h+.092)


    def section_at(self,y):
        if self.large:
            le=5.312+.495*y
            te=9.935-.303*y if y<=3.722 else 8.807+.289*(y-3.722)
            return le,te-le,1.068+.046*y,.132-.0047*y,.013,.033-.0052*y
        le=5.077+.146*y
        te=7.101-.071*y
        return le,te-le,1.021+.061*y,.151-.007*y,.011,.026-.0042*y

    def wing(self):
        p=self.p
        m,w,h,trail=self.main
        front,rear=m-trail-.165,m+self.r+.066
        edge=w+.335
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        end=5.694 if self.large else 4.013
        for j,tag in SIDES:
            ss=span(.754,edge,9)
            self.panel_strip('Forward spar',j,ss,le,front,'ocean')
            self.panel_strip('Crown',j,ss,front,rear,'ocean',base=.873)
            self.panel_strip('Rear spar',j,ss,rear,te,'ocean')
            self.panel_strip('Wing root',j,span(edge,edge+.064,4),le,te,'ocean')
            # Fillet across the fixed root leading panel, tapered fairing
            # aft. The centre section meets the lower wing at a tangent.
            for x,sign in [(front,-1),(rear,1)]:
                def fascia(y,t):
                    D=(.211 if sign==1 and not self.large else .33)*(1-.59*(y-.78))
                    start=p(x,j*y,self.deck(y))
                    along=self.section(y,x+D*sign,j,-1)
                    control=p(x+sign*.063,j*y,self.deck(y))
                    return start.lerp(control,t).lerp(control.lerp(along,t),t)
                strip('Bay fascia',[[fascia(y,t) for t in span(0,1,11)]
                    for y in span(.732,edge,14)],'ocean','gear')
            # Fixed edge flares to the swept radius of the shield hinge.
            # The second return hides the light-coloured bulkhead at glancing angles.
            out=w+.245
            def rim(x):
                return [self.section(edge,x,j,-1),p(x,j*edge,self.deck(edge)),
                        p(x,j*(out+.067),self.deck(out+.067)),p(x,j*(out+.073),h+.001),
                        p(x,j*(out+.073),h+.058)]
            strip('Overhang',[rim(x) for x in span(front,rear,12)],'ocean','gear')
            for x in (front,rear):
                strip('Sill return',[[p(x,j*y,self.deck(y)),p(x,j*y,h+.02)]
                    for y in (out-.021,edge)],'ocean','gear')
            split=3.722
            if self.large:
                panels=[(edge+.064,split,'1'+tag,(2.702,),1.62),(split,end,'2'+tag,(3.877,5.466),1.226)]
            else:panels=[(edge+.064,end,tag,(1.954,3.884),1.013)]
            for l,r,index,stations,gain in panels:
                def cut(y):return .296*le(y)+.704*te(y)
                def slot(y):return cut(y)-.19-.034*(te(y)-le(y))
                self.panel_strip('Wing',j,span(l,r,15),le,slot,'ocean',n=21)
                self.jet_spoiler(j,tag,l+.026,r-.027,slot,cut,'brake_'+index,'spoilers',
                     35 if self.large else 31.5,'ocean')
                for y in (l,r-.018):
                    self.panel_strip('Web',j,[y,y+.018],slot,cut,'metallic',n=5)
                a,b=l+.046,r-.046
                def pin(y):return self.section(y,cut(y),j,0)
                axis=j*(pin(b)-pin(a)).normalized()
                track=self.linkage(j,index,pin(a),axis,stations=stations,full=35 if self.large else 36,
                      detents=(8/35,26/35) if self.large else (10/36,26/36),gain=gain,finish='ocean',dark='alloy')
                self.panel_strip('Fowler panel',j,span(a,b,12),lambda y:cut(y)+.017,te,'ocean',track,n=14)
            self.outer(j,tag,end,le,te)
        self.anchor.update(wing=self.section(3.366,le(3.366)+.124,-1,1),
                           wingtip=self.section(self.span/2-.203,le(self.span/2-.203)+.22,-1,1))

    def outer(self,j,tag,y0,le,te):
        p=self.p
        a,b=(y0+.033,7.429) if self.large else (y0+.031,5.883)
        r=b+.024
        def slot(y):return te(y)-.261*(te(y)-le(y))
        self.panel_strip('Outer wing',j,span(y0,r,17),le,slot,'ocean',n=24)
        def pin(y):return self.section(y,slot(y)+.01,j,0)
        ax=j*(pin(b)-pin(a)).normalized()
        k='aileron_'+tag
        joint(k,pin(a),ax,rad(25*j),'ailerons','wing',
              motion=[(-1,-.6 if j==1 else -1),(0,0),(1,1 if j==1 else .6)])
        for y in (a+.063,(a+b)/2,b-.063):control_bearing(pin(y),ax,F,k,'wing',r=.004)
        def edge(y):return te(y)-.061
        l=a+.221
        h=l+(.648 if self.large else .47)
        for x,z in ([(a,l),(l,h),(h,b)] if j>0 else [(a,b)]):
            self.panel_strip('Aileron',j,span(x,z,9),lambda y:slot(y)+.023,
                edge if x==l else te,'ocean',k,n=9)
        if j>0:
            q='tab_'+tag
            def at(y):return self.section(y,edge(y)+.006,j,0)
            ax=at(h)-at(l)
            joint(q,at(l),ax,rad(20),'roll_trim','wing',k)
            self.panel_strip('Trim tab',j,span(l+.014,h-.014,7),lambda y:edge(y)+.013,te,'ocean',q,n=6)
            for y in (l+.068,h-.068):control_bearing(at(y),ax,F,q,'wing',k,.002)
        y1=7.518 if self.large else 6.111
        self.panel_strip('Tip',j,span(r,y1,6),le,te,'ocean',part='wingtip',n=20)
        s=le(y1)+.091
        h=self.section_at(y1)[2]
        if self.large:
            def winglet(t):
                x,y,z,w=c.profile([(0,0,7.51,h,te(y1)-le(y1)),(.086,.05,7.628,h+.058,.882),
                    (.27,.201,7.731,h+.203,.754),(.84,.711,7.913,h+.774,.401),
                    (1,.951,7.948,h+.911,.174)],t)
                return p(le(y1)+x+.25*w,j*y,z),w
            foil('Winglet',[winglet(t) for t in span(0,1,22)],-F,Y,'ocean','wingtip',tc=.08)
            rail('Winglet lip',[q+w*.25*F for q,w in map(winglet,span(.072,.993,18))],
                    .006,'silvergrey','wingtip')
        else:
            oval('Wing end',p(s+.323,j*y1,h),(.429,.039,.039),'ocean','wingtip')
        lamp=p(s,j*y1,h)
        oval('Light cover',lamp,(.142,.033,.041),'tint','wingtip')
        oval('Position light',lamp+.085*F,(.052,.031,.023),'scarlet' if j>0 else 'phgreen','wingtip')
        oval('Strobe',lamp-.065*F,(.027,.032,.025),'white','wingtip')
        if self.large:
            self.panel_strip('Bright edge',j,span(.866,y1,45),le,lambda y:le(y)+.094,
                  'chrome',top=1.062,base=-1.062,n=7)
            oval('LED',p(s+.884,7.929*j,h+.89),(.028,.023,.02),'white','wingtip')
            for d0 in (.059,.176,.298):
                pos=self.sk(j,2.041+d0,-.986)
                oval('LED housing',pos,(.051,.023,.029),'titanium','fuselage')
                oval('LED light',pos+F*.019+Y*j*.009-.008*U,(.04,.019,.021),'white','fuselage')
        for y in (1.12,y0):
            q=self.section(y,le(y)+.027,j,0)
            oval('Landing light',q,(.048,.113,.038),'white','wing')
        rail('Polished leading edge',[self.section(y,le(y),j,0) for y in span(1.018,y1,63)],.01,'silvergrey','wing')


    def tail(self):
        p=self.p
        if self.large:
            leading=[(2.316,9.731),(2.717,10.182),(2.801,11.719),(2.955,12.097),
                (3.394,12.503),(4.68,13.364),(4.891,13.412)]
            foot,tip,first,slope,back,rake,limit=2.636,4.684,13.261,.509,14.002,.428,34
            cap=4.779
            keel=12.842
        else:
            leading=[(2.149,7.947),(2.553,8.542),(2.741,9.833),(2.918,10.162),
                (3.565,10.692),(4.142,10.989)]
            foot,tip,first,slope,back,rake,limit=2.368,4.049,10.632,.632,11.343,.502,27
            cap=4.077
            keel=10.161
        def hinge(h):return first+slope*(h-foot)
        def edge(h):return back+rake*(h-foot)
        def skin(h,u,j,o=0):
            x=c.profile(leading,h)[0]
            w=hinge(h)-.011-x
            return p(x+w*u,j*(min(.149,w*d.naca(u,.128))+.002+o),h)
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,57)[:-1]]
               for h in dense(leading[0][0],leading[-1][0],leading,46)],'ocean','vstab',None,True,True)
        ax=U-slope*F
        joint('rudder',p(first,0,foot),ax,rad(limit),'rudder','vstab')
        lo,hi=foot+.226,foot+.69*(tip-foot)
        for h0,h1,dz in ([(foot,tip,0)] if self.large else [(foot,lo,0),(lo,hi,.147),(hi,tip,0)]):
            def sec(h):
                w=edge(h)-hinge(h)-.017-dz
                return p(hinge(h)+.017+w*.25,0,h),w
            foil('Rudder',[sec(h) for h in span(h0,h1,9)],-F,Y,'ocean','vstab','rudder',tc=.151)
        for h in span(foot+.103,tip-.094,5):
            control_bearing(p(hinge(h),0,h),ax,F,'rudder','vstab',r=.005)
        if not self.large:
            def pin(h):return p(edge(h)-.141,0,h)
            ax=U-F*rake
            joint('yawtab',pin(lo),ax,rad(16.5),'yaw_trim','vstab','rudder')
            foil('Trim tab',[(pin(h)-F*.044,.132) for h in span(lo+.014,hi-.014,6)],
                     -F,Y,'gunmetal','vstab','yawtab')
            for h in (lo+.092,hi-.072):control_bearing(pin(h),ax,F,'yawtab','vstab','rudder',.003)
        foil('Heel',[(p(first-.11,0,foot-.184),.862),(p(first+.088,0,foot-.019),.714)],
             -F,Y,'ocean','vstab')
        end=self.body[-1][0]
        foil('Keel',[(p(keel+.326,0,self.dims(keel)[1]+.124),1.377),
              (p(keel+.494,0,1.668 if self.large else 1.505),.797),
              (p(end-.442,0,1.619 if self.large else 1.442),.43)],-F,Y,'ocean','vstab',tc=.074)
        for i in (-1,1):
            x=end-2.09
            foil('Drain fairing',[(self.sk(i,x,-1.155),.348),
               (self.sk(i,x+.19,-1.23)-.164*U,.183)],-F,Y,'white','fuselage',tc=.088)
        z=(cap+self.H)/2
        s=c.profile(leading,cap)[0]-.051
        def dome(v):
            x=s+(self.L-s)*v
            rad0=max(0,1-(abs(v-.5)*2)**3)**.54
            return [p(x,.146*rad0*cos(t),z+.5*(self.H-cap)*rad0*sin(t)) for t in span(0,tau,29)[:-1]]
        strip('T fairing',[dome(t) for t in span(.0002,.9998,35)],'ocean','vstab',None,True,True)
        for j,tag in SIDES:
            level=foot+(tip-foot)*.442
            def stripe(u,v):
                return skin(level+.027*v,u,j,.007)
            sheet('Tail flash',stripe,'silvergrey','vstab',None,21,2)
            def chevron(u,v):
                h=level-.203+.347*v
                return skin(h,.174+.262*abs(2*v-1)+u*.149,j,.008)
            sheet('Chevron',chevron,'white','vstab',None,4,13)
            if self.large:
                # 300EV, no independent tab inferred from the older 505.
                def moving(u,v):
                    h=level+.027*v
                    w=edge(h)-hinge(h)-.017
                    return p(hinge(h)+.017+w*u,j*(.008+w*d.naca(u,.151)),h)
                sheet('Rudder stripe',moving,'silvergrey','vstab','rudder',16,3)
                oval('Tail beacon',p(self.L-.403,j*.129,z),(.046,.029,.035),'scarlet','hstab')
        self.tailplane(z)
        self.anchor.update(vstab=p(hinge(level)-.294,-.087,level),hstab=p(end+.451,-1.331,z))

    def tailplane(self,z):
        p=self.p
        parent=None
        def pin(x,j,y):return p(x,j*y,z)
        if self.large:
            s,w,a,inc,b,dc,c,dd=13.313,2.985,14.381,.298,14.987,.211,.512,.073
            parent='stabilizer'
            o=p(a-.146,0,z)
            joint(parent,o,Y,rad(-13),'trim','hstab',motion=[(-1,-2/13),(0,0),(1,1)])
            rod('Trim shaft',o-Y*.327,o+Y*.327,.037,'metallic','hstab')
        else:
            s,w,a,inc,b,dc,c,dd=10.764,2.67,11.717,.324,12.185,.212,.496,.085
        for j,tag in SIDES:
            def front(y):return s+c*y+dd*max(0,1-(w-y)*7)**2
            def axis(y):return pin(a+inc*y,j,y)
            def edge(y):return b+dc*y
            def fixed(y):
                ch=a+inc*y-front(y)-.011
                return pin(front(y)+.25*ch,j,y),ch
            start=.199 if self.large else .063
            foil('Stabilizer',[fixed(y) for y in span(start,w,28)],-F,U,'ocean','hstab',parent,tc=.121)
            rail('Stabilizer lip',[pin(front(y),j,y) for y in span(start+.019,w-.016,31)],.006,
                 'silvergrey','hstab',parent)
            ax=Y-F*inc*j
            k='elevator_'+tag
            up,down=(25,15) if self.large else (27,19)
            joint(k,axis(.243),ax,rad(-up),'elevators','hstab',parent,
                    motion=[(-1,-1),(0,0),(1,down/up)])
            for y in (.51,1.061,w-.206):control_bearing(axis(y),ax,F,k,'hstab',parent,r=.005)
            hi=w-.832
            for r,t,gap in ((.393 if self.large else .213,.848,0),(.848,hi,.102),(hi,w-.011,0)):
                def form(y):
                    x=a+inc*y+.014
                    ch=edge(y)-x-gap
                    return pin(x+ch*.25,j,y),ch
                foil('Elevator',[form(y) for y in span(r,t,8)],-F,U,'ocean','hstab',k,tc=.118)
            key='pitchtab_'+tag
            def at(y):return pin(edge(y)-.096,j,y)
            sax=Y-j*dc*F
            if self.large:
                joint(key,at(1),sax,rad(-9.3),'elevators','hstab',k,
                     motion=[(-1,1),(0,-1.8/9.3),(1,-2.7/9.3)])
            else:
                joint(key,at(1),sax,rad(-13),'trim','hstab',k,motion=[(-1,-6/13),(0,0),(1,1)])
            foil('Tab',[(at(y)-.029*F,.089) for y in span(.864,hi-.018,9)],-F,U,'gunmetal','hstab',key)
            for y in (.914,hi-.11):control_bearing(at(y),sax,F,key,'hstab',k,.003)

class Phenom100(Phenom):
    large=False
    L,span,H=12.82,12.30,4.35
    main=(6.47,1.336,.912,.429)
    r=.275
    entry=(3.415,4.083,1.124,2.544)
    ng=(.458,1.977,.145,.982,1.664,.185)
    nose_door=(.881,1.673,1.259,1.544)
    panes=(1.916,2.623,2.393,2.744)
    windows=[4.427,5.024,5.618]
    lights=(1.921,2.316)
    exit_window=0
    aft=(8.076,8.859,1.198,1.91)
    interior=(1.166,[(3.079,1),(4.697,-1),(5.947,1)],.391,.187,2.638,(2.308,6.502))
    belt=(4.45,8.076,9.348)
    water=[(1.673,1.32),(2.31,1.375),(3.36,1.471),(4.398,1.601),(5.916,1.612),
           (6.677,1.698),(7.509,1.947),(8.076,2.027)]
    body=[(.001,.022,1.111,1.145,2),(.033,.089,1.059,1.216,2),
         (.193,.166,1.019,1.327,2.094),(.632,.322,.998,1.529,2.159),
         (1.099,.473,.982,1.694,2.223),(1.711,.624,.969,1.896,2.252),
         (1.916,.675,.966,1.969,2.255),(2.569,.789,.959,2.421,2.284),
         (2.947,.819,.951,2.551,2.306),(3.417,.859,.95,2.605,2.34),
         (4.111,.871,.95,2.615,2.389),(6.404,.866,.96,2.614,2.361),
         (7.182,.85,.97,2.587,2.313),(8.082,.767,1.039,2.576,2.292),
         (8.816,.637,1.113,2.537,2.174),(9.913,.478,1.392,2.434,2.128),
         (10.847,.347,1.711,2.314,2.068),(11.408,.213,1.817,2.229,2.049),
         (11.541,.158,1.911,2.221,2)]

class Phenom300(Phenom):
    large=True
    labels=dict(Phenom.labels,trim=Jet.labels['trim'],
         rudder=('電傳方向舵','Rudder by wire','電気式方向舵'))
    L,span,H=15.64,15.91,5.10
    main=(8.277,1.598,.988,.511)
    r=.294
    entry=(4.009,4.758,1.227,2.705)
    ng=(.431,2.284,.151,1.077,1.667,.221)
    nose_door=(1.102,1.919,1.329,1.58)
    panes=(1.941,2.761,2.691,2.964)
    windows=[5.017,5.677,6.334,7.042,8.188]
    lights=(2.022,2.463)
    exit_window=3
    aft=(10.16,11.044,1.31,1.937)
    interior=(1.212,[(3.343,1),(5.155,1),(6.174,-1),(7.839,1),(8.841,1)],.379,.19,2.926,(2.634,9.341))
    belt=(5.13,10.16,11.639)
    water=[(1.919,1.43),(2.31,1.458),(3.36,1.471),(4.69,1.526),(6.261,1.562),
           (7.484,1.61),(8.512,1.726),(9.43,1.936),(10.16,2.081)]
    body=[(.001,.024,1.148,1.19,2),(.035,.09,1.101,1.299,2),
         (.282,.191,1.077,1.433,2.097),(.791,.375,1.043,1.624,2.138),
         (1.417,.554,1.029,1.811,2.204),(1.941,.665,1.012,2.103,2.25),
         (2.511,.779,1.013,2.531,2.308),(2.863,.831,1.017,2.745,2.316),
         (3.33,.868,1.031,2.816,2.369),(4.466,.879,1.041,2.826,2.37),
         (7.914,.884,1.041,2.822,2.39),(9.703,.843,1.098,2.768,2.354),
         (10.512,.806,1.223,2.71,2.307),(11.603,.687,1.351,2.664,2.207),
         (12.78,.496,1.626,2.586,2.148),(13.846,.317,1.879,2.502,2.053),
         (14.112,.249,1.972,2.459,2.06),(14.218,.166,2.048,2.43,2)]

def build(stage,id):
    g=(Phenom300 if id=='phenom300ev' else Phenom100)(stage)
    g.paint()
    g.nose()
    g.cabin()
    g.underbody()
    g.engines()
    g.wing()
    g.tail()
    if g.large:g.optimize()
    g.finish_aircraft(id,'Embraer Phenom '+('300EV / N373EE' if g.large else '100EX / N6032F'),
        fixed=False,engines=2,clock=jet_clock,takeoffFlaps=8/35 if g.large else 10/36,**({'rollSpoilerDeadband':.5} if g.large else {}))
