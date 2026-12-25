"""EMB-545/550 Praetor 500E/600E. Metres from radome tip.
Read the plan views independently. The nose, controls and HTF7500E
installation are from the same family; do not scale the passenger cabin.
"""
from bizjet_parts import *

class Praetor(Jet):
    span=21.50
    r=.348
    tyre_segments=38
    labels=dict(Jet.labels,reverse=('上下反推門','Target reversers','ターゲット式逆推力装置'),
               spoilers=('擾流板／地面卸升力','Spoilers / lift dump','スポイラー／リフトダンプ'))
    def paint(self):
        self.base_paint(emerald=(.012,.789,.031),atlantic=(.016,.029,.06) if not self.long else (.013,.019,.032),
            pearlgrey=(.496,.53,.561),ivory=(.795,.792,.775),dove=(.69,.717,.745),
            lining2=(.445,.315,.207),machined=(.297,.348,.388))
    def flight_deck(self,x,z):
        # Pro Line Fusion four display layout, with outboard sidesticks.
        self.display_well(x,z+.81,[(-.419,0,.185,.138),(0,0,.185,.138),(.419,0,.185,.138)])
        self.garmin(x+.072,0,z+.537,.171,.102)
    def nose(self):
        p=self.p
        a,b,w,x=self.ng
        # Raised centre windscreen divider, lower corners at the radome
        # crown. Clearance is through the hull, not a black decal.
        m0,m1,x0,x1=self.panes
        end=self.entry[0]
        for j,tag in SIDES:
            for l,r in ((.001,.143),(.143,a),(a,x0),(x0,b),(b,end)):
                self.section_band(j,l,r,lambda s:self.vert(s,self.belly(s,w)) if a<=l<b else -pi/2,
                     (lambda s:self.vert(s,self.dims(x0)[2])) if l>=x0 else pi/2,'white',15,21)
            def at(u,v,o=0,side=False):
                x=x0+(x1-x0)*v
                mid=m0+(m1-m0)*v
                s=mid+(end-mid)*u if side else x+(mid-x)*u*u
                return self.sk(j,s,self.vert(s,self.dims(x)[2]),o)
            def port(u,v,o=0):return at(u,v,o,True)
            glazed('Windscreen',at,[(.037,.087),(.945,.033),(.902,.846),(.04,.931)],
                   'white',r=.122,edge_steps=10,border_steps=7,rings=10)
            glazed('Side light',port,[(.044,.047),(.723,.07),(.668,.826),(.102,.856)],
                   'white',r=.339,edge_steps=8,rings=9)
            self.section_band(j,x1,end,lambda s:self.vert(s,self.dims(x1)[2]),pi/2,'white',10,10)
            rail('Radome seam',[self.sk(j,.782,t,.002) for t in span(-pi/2,pi/2,29)],.0026,'pearlgrey','fuselage')
            z=self.dims(x0)[2]
            def text(u,v):
                s=m0+.735*(u if j>0 else 1-u)
                return self.sk(j,s,self.vert(s,z-.141+.069*v),.006)
            self.mark('PRAETOR '+('600E' if self.long else '500E'),text,'atlantic','fuselage')
            for s,q in ((1.599,1.732),(1.583,1.46),(1.794,2.063)):
                y=self.sk(j,s,self.vert(s,q),.004)
                oval('Port',y,(.062,.017,.033),'slate','cockpit')
                rod('Pitot stand',y,y+Y*j*.077,.013,'alloy','cockpit')
                rod('Pitot tip',y+Y*j*.077,y+Y*j*.077+.085*F,.009,'chrome','cockpit')
            for s in (2.076,2.241):
                pos=self.sk(j,s,self.vert(s,1.598),.006)
                nut(pos,j*Y,.017,'chrome','cockpit')
            self.ribbons(j,2.655,end)
        self.bulk(.004,'white')
        self.anchor.update(cockpit=p(m1,-.811,z+.26),windshield=p(x0+.372,-.282,z+.24))
        self.nosegear()
    def twin(self,key,b,r,w,half,parent):
        joint(key,b,Y,tau*self.cycles,'wheels','gear',parent)
        for j in (-1,1):
            o=b+j*half*Y
            tire('Tyre',o,r,w,key,sides=self.tyre_segments)
            v=o+Y*j*w*.52
            for t in span(0,tau,7)[:-1]:
                a=v+(F*cos(t)+U*sin(t))*r*.36
                rod('Rim socket',a,a+Y*j*.003,.072*r,'carbon','gear',key,9)
                nut(a+(U*cos(t)-F*sin(t))*.09*r,Y,.023*r,'chrome','gear',key)
            nut(v+Y*j*w*.055,Y,.148*r,'machined','gear',key)
    def nosegear(self):
        p=self.p
        a,b,w,x=self.ng
        cut=x+.415
        def height(s):return 1.211-.033*(s-a)
        def skin(s,y,o=0):return p(s,y,height(s)+o)
        pin=p(x+.028,0,1.573)
        axle=p(x,0,.219)
        k='leg_N'
        joint(k,pin,Y,rad(89),'gear','gear',motion=[(0,0),(.17,0),(.796,1),(1,1)])
        def leg(t):return pin.lerp(axle,t)
        strip('Well roof',[[p(s,y,1.905) for y in (-w,w)] for s in (a,b)],'carbon','gear')
        for s in (a,b):
            strip('Well frame',[[skin(s,y),p(s,y,1.905)] for y in (-w,w)],'slate','gear')
        for j,tag in SIDES:
            strip('Nose liner',[[p(s,j*w,self.belly(s,w)),skin(s,j*w),p(s,j*w,1.905)]
                               for s in span(a,b,32)],'slate','gear')
            for rear,u,v in ((False,a,cut),(True,cut,b)):
                key=('nose_leaf_aft_' if rear else 'nose_leaf_')+tag
                t=skin(u,j*(w-.009))
                axis=F+.033*U
                joint(key,t,axis,rad(j*88),'gear','gear',motion=([(0,0),(.156,1),(.819,1),(1,0)] if rear
                    else [(0,1),(.811,1),(1,0)]))
                strip('Chin hatch',[[skin(s,j*y,o) for y,o in ((.003,0),(w-.019,0),(w-.019,.011),(.003,.011))]
                        for s in span(u+.008,v-.008,8)],'white','gear',key,True,True)
                for s in (u+.083,v-.083):
                    c=skin(s,j*(w-.009))
                    rod('Door pin',c-.044*axis,c+.044*axis,.0065,'alloy','gear')
                    rod('Door tang',c,skin(s,j*(w-.052),.006),.005,'chrome','gear',key)
        rod('Trunnion',pin-Y*w,pin+Y*w,.049,'steel','gear')
        rod('Cylinder',pin,leg(.505),.056,'white','gear',k)
        rod('Collar',leg(.43),leg(.482),.063,'silvergrey','gear',k)
        rod('Ram',leg(.461),leg(.749),.037,'chrome','gear',k)
        rail('Torque links',[leg(.393),leg(.549)+F*.114,leg(.695)],.013,'alloy','gear',k)
        for j in (-1,1):
            c=leg(.396)+Y*j*.076+F*.061
            rod('Light bracket',c,leg(.39),.017,'white','gear',k)
            rod('Light body',c,c+F*.034,.055,'steel','gear',k)
            oval('Landing light',c+F*.036,(.019,.049,.049),'ivory','gear',k)
        joint('fork',pin,axle-pin,rad(62),'steer','gear',k)
        rod('Kingpin',leg(.709),axle,.039,'white','gear','fork')
        rod('Axle spindle',axle-Y*.071,axle+Y*.071,.022,'steel','gear','fork')
        self.twin('wheel_N',axle,.219,.124,.118,'fork')
        self.anchor['gear']=axle

    def ribbons(self,j,a,b,key=None):
        # Two rising graphite sweeps. The lower one's broad end climbs
        # under the engine intake while the upper line meets the pylon.
        top=lambda s:c.profile(self.sweep,s)[0]
        def upper(s):
            return c.profile(self.line,s)[0]
        if b<=self.entry[0]:
            self.trim_band(j,a,b,lambda s:top(s)-.011,top,'machined',key)
            return
        if key!='exit_R':
            self.trim_band(j,a,b,lambda s:top(s)-.026,top,'machined',key)
            self.trim_band(j,a,b,upper,lambda s:upper(s)+.012,'pearlgrey',key,offset=.007)
    def stairs(self,f):
        p=self.p
        k='airstair'
        a,b,z,hi=self.entry
        o=f(.5,0)+.023*Y-.023*U
        angle=rad(126)
        joint(k,o,F,-angle,'cabin_doors','fuselage')
        sheet('Door',f,'white','fuselage',k,9,29)
        sheet('Inside panel',lambda u,v:f(u,v,-.034),'ivory','fuselage',k,8,24)
        for u in (.127,.873):
            t=o+F*(.5-u)*(b-a)
            rod('Hatch pin',t-.043*F,t+.043*F,.012,'chrome','fuselage')
            rod('Hatch lug',t,f(u,.059,-.018),.009,'machined','fuselage',k)
        rot=Matrix.Rotation(angle,3,F)
        for u in (.049,.951):
            rail('Stringer',[f(u,v,-.072) for v in span(.067,.933,19)],.021,'dove','fuselage',k)
        for i,v in enumerate((.135,.286,.447,.597,.743,.87)):
            # Tread in the open frame, transformed back to the stowed frame.
            u=f(.5,v)
            depth=.14 if i<4 else .206
            center=u-depth*Y
            pad('Step',center,F,rot@Y,rot@U,.307,.117,.017,'ivory','fuselage',k)
            pad('Anti skid',center+.018*(rot@U),F,rot@Y,rot@U,.286,.098,.003,'jet','fuselage',k)
            for j in (-1,1):
                rod('Step bracket',center+F*j*.27,f(.5-.357*j,v,-.031),.012,'machined','fuselage',k)
        for u,v in [(.41,.111),(.348,.573)]:
            rod('Door handle',f(u,v,.012),f(u+.242,v,.012),.014,'chrome','fuselage',k)
            nut(f(u+.249,v,.015),Y,.022,'jet','fuselage',k)
        # Parallelogram folds against the rear stringer after the door rises.
        railbase=o-F*.333-Y*.143+U*.153
        motion=[(0,0),(.733,0),(1,1)]
        for i in range(2):
            x=railbase+i*.865*U
            k1='hand'+str(i)
            joint(k1,x,F,rad(52),'cabin_doors','fuselage',k,motion=motion)
            rod('Rail pin',x-F*.017,x+F*.021,.009,'satin','fuselage',k)
            rod('Mount',x+F*.021,f(.921,.13+.51*i,-.032),.008,'dove','fuselage',k)
            q=x+.521*U
            rod('Folding rail',x,q,.01,'chrome','fuselage',k1)
            rod('Grip pin',q-F*.045,q+F*.012,.009,'alloy','fuselage',k1)
        joint('rail_cap',railbase+.521*U,F,-rad(52),'cabin_doors','fuselage','hand0',motion=motion)
        rod('Handgrip',railbase+.521*U-F*.034,railbase+1.386*U-F*.034,.014,'chrome','fuselage','rail_cap')

    def baggage(self):
        a,b,lo,hi=self.hatch
        p=self.p
        opening=self.wall(1,a,b,lo,hi)
        f=self.wall(1,a+.018,b-.018,lo+.017,hi-.021)
        k='aft_hatch'
        # Loading through the port opening under the pylon. Short access
        # to a much deeper tunnel along the length of the hold.
        axis=f(.03,1)+Y*.036+U*.027
        end=f(.97,1)+Y*.036+U*.027
        joint(k,axis,axis-end,rad(83),'cargo_aft','fuselage')
        sill(opening,'Jamb','fuselage',None)
        sill(f,'Seal','fuselage',k)
        sheet('Baggage hatch',f,'atlantic','fuselage',k,9,14)
        sheet('Inner lining',lambda u,v:f(u,v,-.029),'dove','fuselage',k,8,11)
        for r in (.086,.915):
            x=axis.lerp(end,r)
            rod('Hinge barrel',x-.04*F,x+.04*F,.01,'silver','fuselage')
            rod('Gooseneck',x,f(r,.895,.007),.006,'chrome','fuselage',k)
            rod('Latch',f(r-.05,.091,.011),f(r+.043,.091,.011),.009,'chrome','fuselage',k)
        def wall(u,v):return p(a-.637+2.404*u,-.417,lo+.047+v*(hi-lo-.094))
        for v in (0,1):
            strip('Luggage tunnel',[[opening(u,v),wall(u,v)] for u in span(0,1,17)],'lining2','fuselage')
        for u in (0,1):
            strip('Luggage web',[[opening(u,v),wall(u,v)] for v in span(0,1,12)],'dove','fuselage')
        sheet('Rear wall',wall,'carbon')
        for u in (.062,.215,.41,.59,.785,.938):
            rod('Skid',wall(u,0),opening(u,.009),.006,'chrome','fuselage')
            rod('Tie down',wall(u,0),wall(u,1),.008,'steel','fuselage')
    def floor_line(self,s):
        b=self.entry[1]
        a=self.hatch[0]
        return np.interp(s,[b,b+1.09,a-.269,a,self.hatch[1],self.blend_end],
                        [-pi/2,-.441,-.478,-1.194,-1.218,-pi/2])
    def cabin(self):
        p=self.p
        a,b,z,h=self.entry
        b0,b1,z0,z1=self.hatch
        self.club(1.459,[(3.375,1)]+self.seats,.574,.222,2.761,(b+.021,b0-.497),side_sticks=True)
        for j in (-1,1):
            strip('Deck',[[p(s,j*t,1.444) for t in (.258,.701)] for s in (2.59,3.761)],'carbon','cockpit')
        strip('Threshold',[[p(s,t,1.446) for t in (-.7050,.443)] for s in (3.751,b+.021)],'carbon','cockpit')
        self.bulk(b0-.474,'lining2')
        self.baggage()
        for j,tag in SIDES:
            k='airstair' if j>0 else None
            self.section_band(j,a,b,-pi/2,lambda s:self.vert(s,z),'white')
            self.section_band(j,a,b,lambda s:self.vert(s,h),pi/2,'white')
            opening=self.wall(j,a,b,z,h)
            if k:
                f=self.wall(j,a+.016,b-.016,z+.023,h-.019)
                self.stairs(f)
                sill(opening,'Jamb','fuselage',None)
                sill(f,'Seal','fuselage',k)
                self.ribbons(j,a+.028,b-.028,k)
            else:
                sheet('Skin',opening,'white')
                self.ribbons(j,a,b)
            last=b
            # Split bays on station boundaries so the RH exit includes its
            # window, jamb and surround. The aft lavatory window is frosted.
            for i,win in enumerate((*self.windows,0)):
                ex=j==-1 and i==self.exit_idx
                end=(self.windows[i+1]+win)*.5 if i+1<len(self.windows) else (win+.549 if win else b0)
                low,hi=(1.826,2.829) if ex else (2.104,2.594)
                def seam(s):return min(low-.016,max(self.sk(j,s,self.floor_line(s)).z+.01,c.profile(self.belt,s)[0]))
                self.section_band(j,last,end,self.floor_line,lambda s:self.vert(s,seam(s)),'atlantic',12,13)
                self.section_band(j,last,end,lambda s:self.vert(s,seam(s)),lambda s:self.vert(s,low),'white',10,6)
                self.section_band(j,last,end,lambda s:self.vert(s,hi),pi/2,'white',11,10)
                wall=self.wall(j,last,end,low,hi)
                if win:
                    key='exit_R' if ex else None
                    f=wall
                    if ex:
                        slide(key,'service_door','fuselage',Y*.181+U*.009)
                        sill(wall,'Jamb','fuselage',None)
                        f=self.wall(j,last+.019,end-.019,low+.028,hi-.024)
                        sill(f,'Seal','fuselage',key)
                        def ring(t,r):
                            s=win+(.293+r)*math.copysign(abs(cos(t))**.504,cos(t))
                            z=2.337+(.421+r)*math.copysign(abs(sin(t))**.504,sin(t))
                            return self.sk(j,s,self.vert(s,z),.011)
                        strip('Exit band',[[ring(t,r) for t in span(0,tau,46)[:-1]] for r in (0,.032)],
                              'atlantic','fuselage',key,True)
                        rod('Exit lever',f(.398,.172,.016),f(.598,.172,.016),.01,'scarlet','fuselage',key)
                    x=(win-last)/(end-last)
                    w=.167/(end-last)
                    l,r=(.329,.746) if ex else (.097,.89)
                    glazed('Cabin light',f,[(x-w,l),(x+w,l),(x+w,r),(x-w,r)],
                        'white','fuselage',key,.413,edge_steps=4,rings=4,border_steps=5)
                    if i==len(self.windows)-1:
                        for ob in d.OBJECTS[-4:]:
                            if ob.name.startswith('Cabin light glass'):ob.data.materials[0]=d.M['pearlgrey']
                else:sheet('Pressurized bay',wall,'white')
                if ex:
                    self.ribbons(j,last+.037,end-.037,key)
                else:self.ribbons(j,last,end)
                last=end
            self.section_band(j,b0,b1,self.floor_line,lambda s:self.vert(s,z0),'atlantic',12,7)
            self.section_band(j,b0,b1,lambda s:self.vert(s,z1),pi/2,'atlantic',12,15)
            if j<0:sheet('Hold skin',self.wall(j,b0,b1,z0,z1),'atlantic')
            for a1,b2 in ((b1,self.blend_end),(self.blend_end,self.body[-1][0])):
                self.section_band(j,a1,b2,self.floor_line,pi/2,'atlantic',31,23)
        for x in (b+.322,self.windows[-1]-.337):
            foil('VHF aerial',[(p(x,0,self.dims(x)[2]-.02),.246),(p(x+.131,0,self.dims(x)[2]+.207),.107)],
                -F,Y,'white','fuselage',tc=.091)
        for x in (b-.016,b+.193):
            foil('Ventral fin',[(p(x,0,self.dims(x)[1]+.01),.137),(p(x+.116,0,self.dims(x)[1]-.138),.068)],
                -F,Y,'atlantic','fuselage',tc=.091)
        self.bulk(self.body[-1][0],'atlantic')
        self.anchor['fuselage']=p(self.windows[0],-1.045,2.045)


    def section_at(self,y):
        a,b,c0=self.root
        le=a+.692*(min(3.237,y)-1.038)+.528*max(0,y-3.237)
        te=b-.029*(min(y,3.13)-1.064)+(c0-b+.06)*max(0,y-3.13)/6.566
        return le,te-le,1.453+.049*(y-1.064),.136-.0047*y,.0086,.022-.0034*y
    def leg(self,j,tag):
        p=self.p
        m,w,h=self.main
        a=p(m-.524,w*j,h)
        b=p(m,w*j,self.r)
        q=p(m-.481,w*j,.451)
        k='leg_'+tag
        joint(k,a,F,rad(-90*j),'gear','gear',motion=[(0,0),(.193,0),(.816,1),(1,1)])
        rod('Trunnion',a+.141*F,a-.216*F,.056,'steel','gear')
        rod('Cylinder',a,q,.066,'white','gear',k)
        rod('Collar',a.lerp(q,.46),a.lerp(q,.558),.077,'chrome','gear',k)
        rod('Knuckle',q+Y*.094,q-Y*.094,.064,'machined','gear',k)
        rod('Trailing link',q,b,.051,'white','gear',k)
        rod('Stub axle',b-Y*.061,b+Y*.061,.029,'steel','gear',k)
        self.twin('wheel_'+tag,b,self.r,.169,.153,k)
        d0=a-.173*F-.108*U
        d1=q.lerp(b,.731)
        rod('Shock mount',a,d0,.052,'white','gear',k)
        rod('Damper',d0,d0.lerp(d1,.539),.049,'white','gear',k)
        rod('Oleo',d0.lerp(d1,.503),d1,.031,'chrome','gear',k)
        rod('Lower eye',d1-.041*Y,d1+.041*Y,.044,'machined','gear',k)
        for sign in (-1,1):
            off=sign*.041*Y
            rail('Brake hose',[a.lerp(q,t)+off+.066*F for t in (.153,.55,.899)]+
                 [q+off-.024*U,b+off],.007,'rubber','gear',k)
            rod('Brake',b+off*1.116,b+off*1.303,.145,'carbon','gear',k,22)
        # A telescopic side brace, both eyes constrained through the stroke.
        fix=a-.999*j*Y+.117*U+(.137-.043*.482)*F
        lug=a.lerp(q,.482)+.137*F
        rod('Brace support',lug-F*.019,lug-.15*F,.021,'white','gear',k)
        line=lug-fix
        def path(t):
            delta=a+Matrix.Rotation(rad(-90*j*t),3,F)@(lug-a)-fix
            return math.atan2(line.cross(delta).dot(F),line.dot(delta)),delta.length-line.length
        phi,dx=path(1.)
        # Fold into the space forward of the wheel, without shortening the cylinder through itself.
        for i,x in enumerate([lug,fix]):
            rod('Brace eye',x-.024*F,x+.024*F,.028,'silvergrey','gear',None if i else k)
        seq=[(0,0)]+[(.193+.623*t,t) for t in span(0,1,80)]+[(1,1)]
        q1,q2='stay_'+tag,'stayrod_'+tag
        joint(q1,fix,F,phi,'gear','gear',motion=[(x,path(t)[0]/phi) for x,t in seq])
        slide(q2,'gear','gear',line.normalized()*dx,q1,[(x,path(t)[1]/dx) for x,t in seq])
        rod('Stay body',fix,fix+.557*line.normalized(),.026,'titanium','gear',q1)
        rod('Stay piston',lug-line.normalized()*.593,lug,.015,'chrome','gear',q2)


    def beam(self):
        p=self.p
        m,w,h=self.main
        front,rear=m-.777,m+.414
        span0,span1=.593,2.223
        start,stop=self.entry[1],self.blend_end
        def low(y):return .746+.007*y+.026*y*y
        for j,tag in SIDES:
            def lip(s):return self.sk(j,s,self.floor_line(s))
            def impact(s):
                t=min(1,max(0,(s-start)/(front-start-1.611)),max(0,(stop-s)/(stop-rear-.531)))
                return t*t*(3-2*t)
            def floor(x,y):
                r=impact(x)
                return p(x,j*y,(1-r)*self.belly(x,y)+r*low(y))
            def blend(x,t):
                g=impact(x)
                start=floor(x,g*.908)
                edge=lip(x)
                return start.lerp(edge,t)+sin(pi*t)*g*(.213*Y*j-.053*U)
            def seal(x,y,o=0):return p(x,j*y,low(y)+o)
            for a,b in ((start,front),(rear,stop)):
                ss=dense(a,b,[(start+1.09,), (self.hatch[0]-.269,), (self.hatch[0],),(self.hatch[1],)],49)
                strip('Belly',[[floor(s,impact(s)*.908*t) for t in span(0,1,9)] for s in ss],'atlantic','fuselage')
                strip('Cheek',[[blend(s,t) for t in span(0,1,14)] for s in ss],'atlantic','fuselage')
            # The backbone of the pressure shell arches over the two wheel boxes.
            strip('Keel',[[seal(x,y) for y in span(0,span0,9)] for x in (front,rear)],'atlantic','gear')
            def roof(x,y):return p(x,y*j,min(h+.288,self.section(max(.841,y),x,j,1).z-.024))
            strip('Well roof',[[roof(x,y) for x in span(front,rear,11)] for y in span(span0,span1,17)],'ink','gear')
            for u in (front,rear):
                strip('Well wall',[[seal(u,y),roof(u,y)] for y in span(span0,span1,15)],'gunmetal','gear')
                strip('Shoulder',[[blend(u,t),p(u,.846*j,1.436)] for t in span(.001,1,15)],'atlantic','gear')
            for y in (span0,span1):
                strip('Wheel liner',[[seal(x,y),roof(x,y)] for x in span(front,rear,11)],'slate','gear')
            strip('Belly arch',[[lip(x),p(x,.832*j,1.528),p(x,.831*j,1.421)]
                                  for x in span(front,rear,10)],'atlantic','fuselage')
            for y in (1.495,1.637,2.083):
                pts=[roof(x,y)-.038*U for x in span(front+.105,rear-.078,10)]
                rail('Manifold',pts,.009,'machined','gear')
                for v in pts[1::3]:rod('Collar',v,v+.042*U,.012,'steel','gear')
            for x in (m-.357,m+.395):
                rail('Wheel channel',[roof(x,y)-.009*U for y in span(span0+.061,span1-.019,16)],.015,'dove','gear')
            self.leg(j,tag)
            def relief(t):return .364*max(0,(t-1.377)/.846)**1.5
            strip('Bay haunch',[[seal(x,t) for x in (rear-relief(t),rear)] for t in span(1.385,span1,18)],'atlantic','gear')
            for label,y,a,b,deg,seq in [
                ('inner',span0+.009,span0+.024,1.309,-94,[(0,0),(.185,1),(.832,1),(1,0)]),
                ('outer',span1-.009,1.322,span1-.025,111,[(0,1),(.252,1),(.823,.264),(.933,.126),(1,0)])]:
                key=label+'_'+tag
                joint(key,seal(m,y),F,j*rad(deg),'gear','gear',motion=seq)
                strip('Wheel door',[[seal(x,t,z) for x,z in ((front+.009,0),(rear-.011-relief(t),0),(rear-.011-relief(t),.012),(front+.009,.012))]
                          for t in span(a,b,15)],'atlantic','gear',key,True,True)
                for x in (front+.092,rear-.092-relief(b)):
                    q=seal(x,y)
                    rod('Door pin',q+.042*F,q-.042*F,.008,'silver','gear')
                    rod('Door tang',q,seal(x,a+.037 if label=='inner' else b-.037,.006),.005,'alloy','gear',key)
                    rail('Stiffener',[seal(x,t,.014) for t in span(a+.041,b-.041,7)],.008,'machined','gear',key)
                for t in (a+.112,b-.112):
                    rod('Longeron',seal(front+.088,t,.018),seal(rear-.09-relief(t),t,.018),.009,'titanium','gear',key)
            for x,direction in [(front,-1),(rear,1)]:
                def fair(y,t):
                    u=x+direction*(.166 if direction==1 else .461)
                    q=seal(x+direction*.067,y)
                    return seal(x,y).lerp(q,t).lerp(q.lerp(self.section(y,u,j,-1),t),t)
                strip('Wheel bay rim',[[fair(y,t) for t in span(0,1,7)] for y in span(.85,span1,18)],'atlantic','gear')
            strip('Outer fillet',[[seal(x,span1),self.section(span1+.024,x,j,-1)] for x in span(front,rear,13)],
                'atlantic','gear')
            self.panel_strip('Forward spar',j,span(.804,span1+.024,10),lambda y:self.section_at(y)[0],front,'atlantic')
            self.panel_strip('Rear spar',j,span(.804,span1+.024,10),rear,lambda y:sum(self.section_at(y)[:2]),'atlantic')
            self.panel_strip('Crown',j,span(.804,span1+.024,10),front,rear,'atlantic',base=.914)


    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        inner=2.247
        break_y=3.236
        end=6.761 if self.long else 6.704
        tip=9.637
        for j,tag in SIDES:
            for n,l,r,tracks,lim,gain in [(1,inner,break_y,(2.688,),(6.77,20.11,35.72),1.906),
                   (2,break_y,end,(4.267,6.034),(6.56,19.72,36.58),1.439)]:
                def cut(y):return .742*te(y)+.258*le(y)
                def slot(y):return cut(y)-.129*(te(y)-le(y))
                self.panel_strip('Wing',j,span(l,r,15),le,slot,'atlantic',n=19)
                splits=[l,r] if n==1 else [l,(l+r)*.5,r]
                for i,(a,b) in enumerate(zip(splits,splits[1:])):
                    num=n+i
                    self.jet_spoiler(j,tag,a+.027,b-.027,slot,cut,'brake_'+str(num)+tag,'spoilers',
                           43 if num==2 else 40.5,'atlantic',air_travel=30)
                    for y in (a,b-.019):
                        self.panel_strip('Web',j,[y,y+.019],slot,cut,'machined',n=5)
                def pin(y):return self.section(y,cut(y),j,0)
                a,b=l+(.11 if n==1 else .048),r-.04
                axis=j*(pin(b)-pin(a)).normalized()
                key=self.linkage(j,str(n)+tag,pin(a),axis,stations=tracks,full=lim[-1],
                      detents=(lim[0]/lim[2],lim[1]/lim[2]),inputs=(1/3,2/3),
                      gain=gain,finish='atlantic',dark='steel')
                self.panel_strip('Fowler panel',j,span(a,b,15),lambda y:cut(y)+.021,te,'atlantic',key,n=15)
            def hinge(y):return .758*te(y)+.242*le(y)
            self.panel_strip('Outboard wing',j,span(end,tip,28),le,hinge,'atlantic',n=22)
            a,b=end+.035,tip-.171
            def pin(y):return self.section(y,hinge(y)+.012,j,0)
            ax=j*(pin(b)-pin(a)).normalized()
            key='aileron_'+tag
            joint(key,pin(a),ax,rad(25*j),'ailerons','wing',
                      motion=[(-1,-.6 if j==1 else -1),(0,0),(1,1 if j==1 else .6)])
            self.panel_strip('Aileron',j,span(a,b,18),lambda y:hinge(y)+.026,te,'atlantic',key,n=10)
            for y in (a+.071,a+.903,b-.042):
                control_bearing(pin(y),ax,F,key,'wing',r=.004)
            for y in span(a+.094,b-.091,14):
                x=hinge(y)-.161
                bars('Vortex generator',[self.section(y,x,j,1),self.section(y+.01,x+.053,j,1),
                    self.section(y+.01,x+.053,j,1,.021),self.section(y,x+.005,j,1,.007)],'pearlgrey','wing')
            self.panel_strip('Outer rib',j,span(b+.025,tip,5),hinge,te,'atlantic',part='wingtip',n=7)
            def tip_ring(t):
                dy,z,rise,c0,ang=c.profile([(0,0,0,0,1,0),(.167,.381,.041,.173,.89,.24),
                    (.335,.592,.172,.336,.796,.76),(.581,.81,.564,.701,.644,1.103),
                    (.838,1.011,.948,1.023,.429,1.165),(1,1.104,1.121,1.356,.097,1.17)],t)
                ch=(te(tip)-le(tip))*c0
                base=self.section(tip,le(tip),j,0)-rise*F+j*dy*Y+z*U
                normal=U*cos(ang)-Y*j*sin(ang)
                return [base-ch*u*F+normal*ch*sgn*d.naca(u,.085) for sgn,start,stop in
                         ((1,0,pi),(-1,pi,0)) for u in [.5-.5*cos(t) for t in span(start,stop,16)]]
            sections=[tip_ring(t) for t in span(0,1,28)]
            strip('Swept winglet',sections,'atlantic','wingtip',None,True,True)
            rail('Winglet cap',[s[0] for s in sections],.008,'pearlgrey','wingtip')
            for y,z in [(.942,3.237),(3.237,tip)]:
                self.panel_strip('Polished edge',j,span(y,z,26),le,lambda v:le(v)+.098,
                          'chrome',top=1.05,base=-1.05,n=6)
            q=sections[6][0]-.112*F
            oval('Light cover',q,(.127,.055,.041),'tint','wingtip')
            oval('Position light',q+.071*F,(.042,.051,.038),'scarlet' if j>0 else 'emerald','wingtip')
            oval('Strobe',q-.086*F,(.031,.032,.041),'white','wingtip')
            pos=self.section(1.624,le(1.624)+.041,j,0)
            oval('Landing light',pos,(.121,.149,.055),'white','wing')
        self.anchor.update(wing=self.section(3.246,le(3.246)+.081,-1,1),
                           wingtip=sections[19][0])

    def reversers(self,j,tag,s0,end,y,h,r0,re):
        # Two pivoting targets over a recessed nozzle, with a cutout over
        # the carrier pin. Both inner and outer skins turn with the door.
        p=self.p
        C=end-.163
        D=end-s0
        def at(u,t,o=0):
            r=r0+(re-r0)*u+.009*sin(pi*u)+o
            return p(s0+D*u,j*y+r*cos(t),h+r*sin(t))
        def arc(u):return .366+.155*math.exp(-((s0+D*u-C)/.079)**2)
        rows=span(.01,1,21)
        for side in (0,pi):
            for a,b in [(.001,.762),(.762,.854)]:
                strip('Tail beam',[[at(u,side+v*(arc(u)-.012),-.005-.112*min(1,max(0,(u-.827)/.037)))
                      for v in span(-1,1,12)] for u in span(a,b,17 if a<.1 else 26)],'atlantic','engine')
        for sign in (-1,1):
            k='target_'+('up_' if sign>0 else 'low_')+tag
            joint(k,p(C,j*y,h+sign*.172),Y,rad(-sign*62),'reverse','engine')
            def point(u,v,o=0):
                a=arc(u)+.011
                return at(u,sign*(a+(pi-2*a)*v),o)
            for o,mat in ((0,'atlantic'),(-.013,'titanium')):
                strip('Reverse bucket',[[point(u,v,o) for v in span(0,1,22)] for u in rows],mat,'engine',k)
            for u in (rows[0],1):
                strip('Target lip',[[point(u,v),point(u,v,-.013)] for v in span(0,1,22)],'alloy','engine',k)
            # Return lip closes across the curved shell at full deflection.
            strip('Deflector web',[[point(1,v,-.013),p(end-.003,j*y+.324*cos(pi*v),h+sign*.131)]
                       for v in span(0,1,22)],'titanium','engine',k)
            for v in (0,1):
                strip('Target hem',[[point(u,v),point(u,v,-.013)] for u in rows],'machined','engine',k)
                a=p(C,j*y+(.331 if v==0 else -.331),h+.172*sign)
                rod('Trunnion',a+.014*Y,a-.014*Y,.018,'machined','engine')
        part_ring('Exhaust shroud',lambda u,t:at(u,t,-.047),[.023,.366],'gunmetal')
        strip('Duct rim',[[at(.366,t,o) for t in span(0,tau,37)[:-1]] for o in (-.047,-.064)],
                'silvergrey','engine',None,True)
        part_ring('Exhaust liner',lambda u,t:at(u,t,-.064),[.01,.366],'titanium')
        rod('Turbine shadow',p(s0,j*y,h),p(s0+.005,j*y,h),r0,'jet','engine',None,48)
        part_ring('Mixer',lambda u,t:at(.027+.427*u+.049*sin(12*t)*u,t,
             -.285+.074*u*cos(t*12)+.07*u),[0,.46,1],'alloy',steps=74)
        part_ring('Tail cone',lambda u,t:p(s0+.53*u,j*y+.184*(1-u)*cos(t),h+.184*(1-u)*sin(t)),
            [.01,.27,.999],'gunmetal',cap=True)

    def engines(self):
        x,y,h,end=(12.081,1.719,3.008,15.71) if self.long else (11.749,1.713,3.05,15.324)
        p=self.p
        a,b=x+.536,x+2.053
        c0=end-1.044
        fan=.433
        sections=[(x,.484,.019),(x+.019,.523,.028),(x+.074,.559,.057),
                 (x+.28,.591,.093),(a,.612,.096),(a+.659,.631,.098),
                 (b,.602,.084),(b+.247,.585,.045),(c0,.555,0)]
        for j,tag in SIDES:
            def at(s,t,o=0):
                r,dz=c.profile(sections,s)
                return p(s,j*(y+(r+o)*cos(t)),h+(r+o)*sin(t)-dz*max(0,-sin(t))**3)
            for s,e,n,col in ((x,x+.117,11,'chrome'),(x+.117,a,7,'atlantic'),(b,c0,9,'atlantic')):
                part_ring('Nacelle',at,dense(s,e,sections,n),col,steps=48)
            strip('Intake',[[p(s,j*(y+r*cos(t)),h+r*sin(t)-d*max(0,-sin(t))**3)
                            for t in span(0,tau,48)[:-1]]
                    for s,r,d in [(x,.484,.019),(x+.011,.467,.013),(x+.074,fan+.014,0)]],
                    'chrome','engine',None,True)
            part_ring('Duct',lambda s,t:p(s,y*j+(fan+.014)*cos(t),h+(fan+.014)*sin(t)),
                    [x+.074,a+.069],'gunmetal')
            self.fan_stage(tag,p(a+.022,y*j,h),fan,24,509,cone=.314,sweep=.202)
            self.cowl_access(tag,j,a,b,at,at((a+b)/2,1.122,.033),.111,'atlantic',72)
            def mark(u,v):return at(a+.102+(u if j>0 else 1-u)*(b-a-.21),-.149+.427*v,.011)
            self.mark('N645EE' if self.long else 'N509EE',mark,'white','engine','cover_'+tag)
            for i in range(4):
                o=at(x+.157+.08*i,-.451,.003)
                nut(o,Y*j,.009,'silver','engine')
            def duct(t,k):return at(x+.169,-pi/2)+k*(.083*cos(t)*Y+.032*sin(t)*(U-.922*F))+.016*U
            strip('Oil inlet',[[duct(t,r)-F*l for t in span(0,tau,25)[:-1]]
                for r,l in [(1.21,.062),(1.06,0),(1,.004),(.932,.117)]],'alloy','engine',None,True)
            bars('Oil cooler',[duct(t,1)-.013*F for t in span(0,tau,25)[:-1]],'jet','engine')
            foil('Pylon',[(p(x+.944+.476*v,j*(.462+v*.772),h-.125+.111*v),
                  2.119-.774*v) for v in span(0,1,13)],-F,U,'atlantic','engine',tc=.119)
            self.reversers(j,tag,c0,end,y,h,.555,.368)
        self.anchor['engine']=p(x+.224,-y,h+.096)

    def tail(self):
        p=self.p
        end=self.L
        htop=self.H
        h0=3.218 if not self.long else 3.208
        z=htop-.226
        top=z-.356
        def pin(h):return end-3.014+(h-h0)*.581
        def trail(h):return end-1.961+(h-h0)*.541
        leading=[(3.021,5.883),(3.295,5.342),(3.471,4.978),(3.707,4.702),
                  (5.238,3.59),(5.76,3.262),(5.981,3.181),(z,3.149)]
        def skin(h,u,j,o=0):
            s=end-c.profile(leading,h)[0]
            w=pin(h)-s-.014
            return p(s+u*w,j*(min(.165,w*d.naca(u,.162))+.003+o),h)
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,51)[:-1]]
               for h in dense(leading[0][0],leading[-1][0],leading,32)],'atlantic','vstab',None,True,True)
        ax=U-.581*F
        joint('rudder',p(pin(h0),0,h0),ax,rad(30),'rudder','vstab')
        def panel(h):
            w=trail(h)-pin(h)-.019
            return p(pin(h)+.019+.25*w,0,h),w
        foil('Rudder',[panel(h) for h in span(h0,top,12)],-F,Y,'atlantic','vstab','rudder',tc=.147)
        for h in span(h0+.141,top-.13,4):control_bearing(p(pin(h),0,h),ax,F,'rudder','vstab',r=.006)
        for a,b in ((h0-.311,h0-.022),(top+.029,z-.117)):
            foil('Fin end',[panel(h) for h in span(a,b,6)],-F,Y,'atlantic','vstab',tc=.144)
        # Bullet fairing, running through the all-moving horizontal stabilizer.
        def crown(t):
            q=end-3.457+3.253*t
            r=(1-abs(2*t-1)**2.86)**.547*(1-.657*t)
            return [p(q,.21*r*cos(a),z+.29*r*sin(a)) for a in span(0,tau,32)[:-1]]
        rows=[crown(.5-.49999*cos(t)) for t in span(0,pi,38)]
        peak=max(p.z for row in rows for p in row)
        for row in rows:
            for o in row:o.z=z+(o.z-z)*(htop-z)/(peak-z)
        strip('Stab crown',rows,'atlantic','vstab',None,True,True)
        for j,tag in SIDES:
            level=h0+.977
            sheet('Livery',lambda u,v:skin(level+.027*v,.408+.59*u,j,.007),'pearlgrey','vstab',None,20,2)
            def flash(u,v):
                return skin(level-.235+.478*v,.168+.211*abs(2*v-1)+.118*u,j,.01)
            sheet('Arrow',flash,'satin','vstab',None,5,15)
            def moving(u,v):
                h=level+.027*v
                w=panel(h)[1]
                return p(pin(h)+.019+u*w,j*(.007+w*d.naca(u,.147)),h)
            sheet('Rudder flash',moving,'satin','vstab','rudder',14,2)
            rail('Fin trim',[skin(h,.028,j,.007) for h in span(h0+.295,top-.163,18)],.009,'pearlgrey','vstab')
            oval('Tail beacon',p(end-.441,j*.076,z),(.053,.018,.033),'scarlet','hstab')
        # Oblong APU exhaust on the starboard side of the housing.
        e=self.body[-1][0]
        o=p(e-.151,-.168,2.805)
        def ring(a,r,u):
            return o+.12*r*U*sin(a)+.157*r*F*cos(a)+(.59*.157*r*cos(a)+u)*(-Y)
        strip('APU lip',[[ring(a,r,u) for a in span(0,tau,29)[:-1]]
            for r,u in ((1.302,-.052),(1.067,.057),(1,.057),(.964,.029))],'titanium','fuselage',None,True)
        bars('APU vent',[ring(a,.999,.056) for a in span(0,tau,29)[:-1]],'jet')
        for l in range(7):
            x=e-1.741+.05*l
            a=self.sk(-1,x,-.296,.008)
            b=self.sk(-1,x,.096,.008)
            rail('Intake grille',[a,(a+b)*.5-.011*Y,b],.019,'gunmetal','fuselage')
        self.tailplane(z)
        self.anchor.update(vstab=p(pin(level)-.5,-.13,level),hstab=p(end-1.481,-1.794,z))

    def tailplane(self,z):
        p=self.p
        end=self.L
        def line(y):return end-1.861+.378*y
        def edge(y):return end-1.104+.301*y
        def nose(y):return end-3.174+.575*y+.164*max(0,1-(3.67-y)/.294)**2
        def section(x,j,y):return p(x,j*y,z+.008*y)
        parent='stabilizer'
        o=p(line(0)-.194,0,z)
        joint(parent,o,Y,rad(-12),'trim','hstab',motion=[(-1,-3/12),(0,0),(1,1)])
        rod('Trim shaft',o-Y*.304,o+Y*.304,.039,'gunmetal','hstab')
        for j,tag in SIDES:
            def fixed(y):
                w=line(y)-nose(y)-.017
                return section(nose(y)+.25*w,j,y),w
            def moving(y):
                w=edge(y)-line(y)-.022
                return section(line(y)+.022+.25*w,j,y),w
            foil('Stabilizer',[fixed(y) for y in span(.208,3.67,25)],-F,U,'atlantic','hstab',parent,tc=.119)
            rail('Stabilizer lip',[section(nose(y),j,y) for y in span(.227,3.623,33)],.017,'silvergrey','hstab',parent)
            ax=Y+j*(.008*U-.378*F)
            key='elevator_'+tag
            joint(key,section(line(.361),j,.361),ax,-rad(25),'elevators','hstab',parent,
                   motion=[(-1,-1),(0,0),(1,15/25)])
            for y in (.461,1.366,2.351,3.383):
                control_bearing(section(line(y),j,y),ax,F,key,'hstab',parent,.008)
            foil('Elevator',[moving(y) for y in span(.335,3.666,16)],-F,U,'atlantic','hstab',key,tc=.126)

class P500(Praetor):
    long=False
    main=10.006,1.819,1.122
    root=6.817,10.915,12.292
    L,H=19.68,6.43
    ng=(1.648,3.711,.243,1.967)
    panes=(2.276,2.668,1.784,2.591)
    entry=(4.116,4.957,1.304,3.061)
    seats=[(5.773,-1),(7.171,1),(7.987,-1),(9.362,1)]
    windows=[5.493,6.251,7.005,7.845,9.129]
    exit_idx=3
    hatch=(11.864,13.168,1.565,2.317)
    blend_end=14.134
    sweep=[(2.655,1.739),(3.274,1.885),(4.116,2.334),(4.962,2.622),(6.317,2.67),(10.066,2.62),(11.864,2.477)]
    belt=[(4.957,1.578),(7.683,1.661),(9.54,1.669),(10.872,1.828),(11.864,2.182)]
    line=[(4.116,1.811),(5.731,1.925),(8.019,1.941),(9.882,2.046),(11.864,2.59)]
    body=[(.001,.017,1.499,1.542,2),(.023,.091,1.445,1.596,2),(.117,.199,1.359,1.718,2),
          (.542,.369,1.287,1.961,2.066),(1.182,.615,1.225,2.221,2.115),(1.784,.804,1.203,2.368,2.106),
          (2.113,.896,1.186,2.617,2.155),(2.591,.981,1.16,3.017,2.21),
          (3.003,1.032,1.152,3.221,2.274),(3.642,1.093,1.137,3.346,2.257),
          (4.137,1.117,1.12,3.361,2.178),(5.429,1.124,1.113,3.365,2.166),
          (9.631,1.121,1.111,3.362,2.161),(10.81,1.091,1.153,3.358,2.149),
          (11.874,1.028,1.272,3.357,2.118),(12.984,.927,1.423,3.339,2.08),
          (13.447,.873,1.505,3.33,2.06),(14.79,.665,1.79,3.271,2.042),
          (16.067,.461,2.09,3.204,2.02),(17.339,.278,2.387,3.106,2),
          (17.791,.199,2.518,3.046,2),(17.907,.094,2.638,2.969,2)]

class P600(Praetor):
    long=True
    main=10.476,1.824,1.122
    root=7.192,11.337,12.785
    L,H=20.74,6.41
    ng=(1.661,3.727,.243,1.989)
    panes=(2.289,2.699,1.814,2.605)
    entry=(4.037,4.864,1.292,3.057)
    seats=[(5.794,-1),(7.174,1),(8.452,-1),(9.917,1)]
    windows=[5.485,6.262,7.053,7.834,8.631,9.428,10.522]
    exit_idx=5
    hatch=(12.793,14.126,1.562,2.315)
    blend_end=15.198
    sweep=[(2.655,1.718),(3.331,1.916),(4.037,2.328),(4.864,2.608),(5.81,2.674),(11.659,2.623),(12.793,2.513)]
    belt=[(4.864,1.593),(7.921,1.638),(10.537,1.65),(11.771,1.867),(12.793,2.241)]
    line=[(4.037,1.784),(5.312,1.914),(9.173,1.904),(10.643,1.959),(12.793,2.528)]
    body=[(.001,.014,1.491,1.529,2),(.024,.09,1.441,1.596,2),(.128,.201,1.361,1.719,2),
          (.548,.381,1.285,1.964,2.066),(1.203,.621,1.212,2.214,2.115),(1.814,.817,1.19,2.361,2.106),
          (2.116,.903,1.178,2.611,2.151),(2.605,.981,1.153,3.023,2.206),
          (3.006,1.032,1.144,3.213,2.271),(3.639,1.092,1.128,3.342,2.258),
          (4.135,1.118,1.111,3.355,2.185),(5.372,1.124,1.102,3.36,2.166),
          (10.613,1.122,1.105,3.358,2.164),(11.854,1.112,1.147,3.356,2.151),
          (12.931,1.034,1.256,3.344,2.118),(14.038,.931,1.407,3.323,2.08),
          (14.51,.878,1.491,3.319,2.06),(15.851,.668,1.774,3.254,2.046),
          (17.125,.463,2.074,3.193,2.021),(18.4,.279,2.371,3.094,2),
          (18.858,.198,2.508,3.037,2),(18.975,.092,2.632,2.959,2)]

def build(stage,id):
    g=(P600 if id=='praetor600e' else P500)(stage)
    g.paint()
    g.nose()
    g.cabin()
    g.beam()
    g.wing()
    g.engines()
    g.tail()
    g.optimize()
    g.finish_aircraft(id,'Embraer Praetor '+('600E / N645EE' if g.long else '500E / N509EE'),
          fixed=False,engines=2,clock=jet_clock,takeoffFlaps=1/3)
