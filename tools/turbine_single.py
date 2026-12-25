"""Shared shop parts for pressurized single-engine turboprops.
All dimensions in metres. Body, doors, gear and planform live in each
aircraft drawing. The propeller is dimensioned at the specified radial
station, not by visually rotating an already twisted blade by its pitch.
"""
from tourer_parts import *
from tourer_parts import track as utility_clock

def turbine_track(ch):
    if ch=='steer':return [(0,0),(2.58,0),(2.94,1),(3.28,-1),(3.82,0),(4,0)]
    if ch in ('gear','cabin_doors','service_door','crew_door','cargo_fwd'):
        return timeline('gear' if ch=='gear' else 'canopy')
    if ch=='yaw_trim':return timeline('rudder')
    return utility_clock(ch)

class Turbine(Tourer):
    signed=(*SIGNED,'steer','trim','yaw_trim')
    labels=dict(gear=('起落架','Landing gear','降着装置'),
        steer=('前輪轉向','Nosewheel steering','前輪操向'),
        pitch=('順槳','Feather','フェザリング'),
        reverse=('反槳','Reverse pitch','リバースピッチ'),
        cabin_doors=('客艙門與階梯','Door and airstair','乗降ドアとステップ'),
        service_door=('緊急出口','Emergency exit','非常口'),
        trim=('升降舵配平片','Elevator trim tabs','昇降舵トリムタブ'),
        yaw_trim=('方向舵配平片','Rudder trim tab','方向舵トリムタブ'))
    def metals(self):
        self.coat()
        for name,rgb in dict(graphite=(.024,.034,.047),bronze=(.191,.098,.043),ceramic=(.765,.667,.418),
              suede=(.232,.178,.115),alloy=(.28,.331,.388),carbon=(.015,.021,.031),
              jet=(.007,.012,.016),platinum=(.643,.635,.602),smoke=(.026,.033,.043),
              pearl=(.771,.78,.789),copper=(.73,.147,.023),denim=(.041,.073,.123),
              cream=(.69,.63,.53),brass=(.514,.326,.104)).items():
            d.M[name]=c.material(name,rgb,.08 if name in ('cream','suede') else .392)
    def hartzell(self,s,h,radius,n,boss,low,feather,reverse,ref=.762,spinner='carbon',new_blade=False, *, mccauley=False):
        p=self.p
        o=p(s,0,h)
        rotor='prop_Catalyst' if mccauley else 'prop_PT6'
        spin(rotor,o,-F,491,'engine')
        strip('Spinner',[[p(t*s,boss*sin(t*1.57)**.926*cos(a),h+boss*sin(t*1.57)**.926*sin(a))
                  for a in span(0,tau,40)[:-1]] for t in span(.001,1,22)],spinner,'engine',rotor,True,True)
        rod('Backplate',o,o-F*.051,boss,'steel','engine',rotor,44)
        rod('Drive',o-.046*F,o-.366*F,boss*.54,'steel','engine')
        for i in range(n):
            phi=i*tau/n
            v=U*cos(phi)+Y*sin(phi)
            cross=v.cross(F)
            beta='beta_'+rotor+'_'+str(i)
            blade=rotor+'_'+str(i)
            joint(beta,o,v,rad(low-reverse),'reverse','engine',rotor)
            joint(blade,o,v,-rad(feather-low),'pitch','engine',beta)
            rod('Pitch bearing',o+v*boss*.779,o+v*boss*1.255,.033,'silver','engine',beta,16)
            def row(a):
                w,bend=c.profile([(.115,.053,0),(.201,.074,.001),(.403,.141,.003),
                       (.591,.163,.007),(.773,.148,.022),(.926,.097,.062),(.98,.073,.084),
                       (1,.026,.11)],a)
                if new_blade: # 86DB01B, outline fitted to the 960 photographs
                    w,bend=c.profile([(.115,.056,0),(.204,.08,.003),(.41,.157,.003),
                        (.589,.161,.011),(.77,.142,.029),(.921,.112,.065),(.98,.082,.091),
                        (1,.03,.114)],a)
                if mccauley:
                    w,bend=c.profile([(.115,.049,0),(.203,.068,.004),(.376,.124,.003),
                        (.604,.142,.007),(.79,.118,.011),(.89,.104,.033),
                        (.974,.077,.081),(1,.032,.108)],a)
                alpha=rad(low+29*(ref/radius-a)+11*max(0,.5-a)**2)
                return [o+v*(a*radius)+radius*(bend*cross+w*((.5*cos(t)-.055)*
                    (cos(alpha)*cross+sin(alpha)*F)+(.068*sin(t)+.038*sin(t)**2)*
                    (cos(alpha)*F-sin(alpha)*cross))) for t in span(0,tau,19)[:-1]]
            for a,b,l,mat in [(.126,.928,28,'smoke'),(.928,.943,2,'platinum'),
                    (.943,.964,2,'smoke'),(.964,.977,2,'platinum'),(.977,1,4,'smoke')]:
                if mccauley and a==.943:mat='scarlet'
                strip('Twisted blade',[row(t) for t in span(a,b,l)],mat,'engine',blade,True,True)
    def turbine_core(self,s,h,length,dia):
        # Exhaust case at the front and intake screen aft on the reverse-flow PT6.
        def p(u,v=0,w=0):return self.p(s+u*length,v*dia,h+w*dia)
        for lo,hi,r,col in [(0,.112,.276,'alloy'),(.112,.29,.378,'silvergrey'),
                (.29,.409,.43,'bronze'),(.409,.645,.423,'alloy'),(.645,.796,.373,'graphite'),
                (.796,.934,.414,'slate'),(.934,1,.301,'silvergrey')]:
            rod('Core',p(lo),p(hi),r*dia,col,'engine',None,34)
            rod('Stage ring',p(hi-.008),p(hi+.005),(r+.028)*dia,'silver','engine',None,38)
            for a in span(0,tau,10)[:-1]:
                nut(p(hi+.007,(r+.014)*cos(a),(r+.014)*sin(a)),F,.009,'steel','engine')
        for t in span(.81,.919,8):
            rod('Intake mesh',p(t),p(t+.0018),.418*dia,'steel','engine',None,18)
        for j,tag in SIDES:
            for h0 in (.138,.194,.23):
                rail('Scavenge line',[p(u,j*v,w+h0) for u,v,w in
                   [(.106,.291,-.149),(.164,.421,-.164),(.261,.461,.008),(.534,.467,.038),
                    (.656,.449,.025),(.794,.339,.02),(.906,.297,.04)]],.008,'bronze' if h0==.194 else 'silver','engine')
            rod('Accessory case',p(.849,j*.302,.166),p(1.037,j*.302,.166),dia*.137,'steel','engine',None,20)
        rod('Starter',p(.75,.107,.39),p(.972,.107,.39),.106*dia,'charcoal','engine',None,21)
    def vert(self,s,z):
        w,b,h,n=self.dims(s)
        return math.asin(max(-1,min(1,(2*z-h-b)/(h-b))))
    def belly(self,s,y):
        w,b,h,n=self.dims(s)
        return (b+h)/2-.5*(h-b)*max(0,1-abs(y/w)**n)**(1/n)
    def wall(self,j,a,b,low,high):
        def at(u,v,o=0):
            s=a+(b-a)*u
            return self.sk(j,s,self.vert(s,low+v*(high-low)),o)
        return at
    def nosewell(self,front,end,halfwidth,hinge_z,roof):
        # The bottom of each well is open. The two lips bridge the shaped
        # lower cowl to the straight hinge barrels; both leaves are rigid.
        p=self.p
        for j,tag in SIDES:
            y=j*halfwidth
            pin=p(front,y,hinge_z)
            key='nose_leaf_'+tag
            h=hinge_z+.003
            def face(s,v,z=0):return p(s,j*v,h+z+.018*(v/halfwidth)**2)
            joint(key,pin,F,rad(93*j),'gear','gear',
                  motion=[(0,1),(.743,1),(.903,0),(1,0)] if j==1 else [(0,1),(.812,1),(1,0)])
            lim=halfwidth-.016
            strip('Nose leaf',[[face(s,v,z) for z in (0,.008)
                for v in span(.001,lim,8)[::1 if z==0 else -1]]
                for s in [front+.009,end-.009]],'carbon','gear',key,True,True)
            if j>0:
                strip('Door seal',[[face(s,v,z) for v,z in [(-.005,.012),(.008,.012),(.008,.015),(-.005,.015)]]
                    for s in [front+.016,end-.016]],'sole','gear',key,True,True)
            xs=span(front,end,43)
            strip('Bottom rail',[[face(s,halfwidth),p(s,y+j*.025,self.belly(s,y+j*.025))] for s in xs],'carbon','gear')
            for station,length in ((front,-.355),(end,.311)):
                def ramp(t,v):
                    s=station+length*t
                    height=self.belly(s,j*v)
                    blend=1-t*t*(3-2*t)
                    foot=face(s,v).z
                    return p(s,j*v,height-.001+blend*(foot-height))
                strip('Chin ramp',[[ramp(t,v) for v in span(0,halfwidth,13)]
                      for t in span(0,1,16)],'carbon','gear')
                strip('Chin ramp',[[ramp(t,halfwidth),
                      p(station+length*t,y+j*.025,self.belly(station+length*t,y+j*.025)-.001)]
                      for t in span(0,1,16)],'carbon','gear')
            strip('Well side',[[face(s,halfwidth),p(s,y,roof)] for s in xs],'slate','gear')
            for u in (.124,.851):
                s=front+(end-front)*u
                q=p(s,y,hinge_z)
                rod('Door pin',q-F*.081,q+F*.081,.008,'steel','gear')
                rod('Door tang',q,face(s,halfwidth-.053,.004),.005,'silvergrey','gear',key)
                rod('Pin bracket',q+.036*F,q+.036*F+U*.056+j*.01*Y,.007,'slate','gear')
            for s in (front+.299,end-.299):
                for off in (-.054,.054):
                    x0=halfwidth*.513+off
                    rail('Door vent',[face(s+t,x0,-.003) for t in (-.077,.078)],.005,'slate','gear',key)
        for s in (front,end):
            strip('Well end',[[p(s,y,h),p(s,y,roof)] for y in [-halfwidth,halfwidth]],'slate','gear')
        strip('Well roof',[[p(s,y,roof) for y in [-halfwidth,halfwidth]] for s in (front,end)],'ink','gear')

    def club(self,level,seatstations,aisle,separation,display,span_x,*,single_lever=False,side_sticks=False,throttles=2):
        # Occupied volume stays free of the folding stair. The consoles,
        # tables and steps belong to the corresponding airframe.
        p=self.p
        def floor(s):
            w,low,high,n=self.dims(s)
            y=w*max(.003,1-abs((2*(level-.041)-low-high)/(high-low))**n)**(1/n)-.028
            return [p(s,j*y,h) for j,h in ((1,level),(1,level-.036),(-1,level-.036),(-1,level))]
        strip('Floor',[floor(x) for x in span(*span_x,36)],'carbon','cockpit',None,True,True)
        for j,tag in SIDES:
            for i,(s,look) in enumerate(seatstations):
                w=separation
                y=aisle
                q=p(s,y*j,level+.148)
                squash('Seat plinth',q,.17,w*.75,.155,'carbon')
                squash('Seat',q+U*.166,.223,w,.075,'suede')
                a=q-.213*look*F+.471*U
                squash('Backrest',a,.068,w,.303,'jet',tilt=look*.128)
                squash('Centre pad',a+look*.042*F,.05,w*.768,.244,'alloy',tilt=look*.128)
                squash('Headrest',a-look*.044*F+U*.288,.076,w*.697,.095,'charcoal')
                for k in [-1,1]:
                    rail('Stitch',[a+F*(.074*look)+k*Y*w*.742+U*z-F*z*look*.128
                            for z in (-.162,0,.194)],.0033,'platinum','cockpit')
                if i:
                    rod('Armrest',a-j*w*Y-.092*U,a-j*w*Y+F*.294*look-.092*U,.022,'carbon','cockpit')
                if i==0 and side_sticks:
                    q=p(display+.477,j*(aisle+w+.046),level+.389)
                    squash('Side console',q,.238,.079,.116,'carbon')
                    o=q+U*.087
                    rod('Stick',o,o+U*.171,.019,'jet','cockpit')
                    o+=U*.162
                    rod('Trigger',o,o+.038*F,.011,'scarlet','cockpit')
                    nut(o+.017*U,F,.017,'steel','cockpit')
                elif i==0:
                    o=p(display+.249,j*y,level+.674)
                    rod('Column',o+F*.295,o,.016,'silvergrey','cockpit')
                    rail('Yoke',[o+Y*v+U*h for v,h in
                         [(-.147,.087),(-.143,-.01),(-.11,-.045),(.11,-.045),(.143,-.01),(.147,.087)]],
                         .014,'jet','cockpit')
                    nut(o-.013*F,F,.02,'steel','cockpit')
                    nut(o+Y*.145+U*.094,U,.009,'scarlet','cockpit')
        a=p(display+.088,0,level+.454)
        squash('Pedestal',a,.211,.103,.212,'slate')
        for n in range(1 if single_lever else throttles):
            b=a+Y*(n-(throttles-1)*.5)*.08+U*.276-F*.035
            rod('Throttle',a,b,.011,'alloy','cockpit')
            rod('Grip',b-.025*Y,b+.025*Y,.026,'scarlet' if n else 'carbon','cockpit')
        self.flight_deck(display,level)
    def flight_deck(self,display,level):
        b=self.p(display-.079,0,level+.874)
        squash('Glareshield',b,.077,.529,.148,'carbon')
        for j in (-1,0,1):
            self.garmin(display,.312*j,level+.878,.147,.112)
        for j in (-1,1):
            squash('Touch control',b+.091*F+.081*j*Y-U*.17,.03,.072,.052,'ink')
