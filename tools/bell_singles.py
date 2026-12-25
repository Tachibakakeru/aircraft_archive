"""Bell 505 (standard skid) and 407GXi (high skid / Flitestep).
Station coordinates traced from the two different Bell product drawings.
X positive forward, S from the foremost point of the individual airframe.
"""
from light_twins import *
from h125_frame import loop,outline

def door_axis(fn,sign,tag,aft,part,channel,deg,offset=.039,lead=0.):
    # Pins sit outside the highly cambered shoulder. Keep their connecting
    # straps with the moving leaf instead of bridging an opened window.
    at=1 if aft else 0
    p=fn(at,.124)
    q=fn(at,.861)
    p.y=q.y=sign*(max(abs(fn(at,t).y) for t in span(0,1,28))+offset)
    reach=-.034 if tag.startswith('leaf_') else .019 if not aft else -.024
    p.x+=reach+lead
    q.x+=reach+lead
    joint(tag,p,q-p,rad(sign*deg*(1 if aft else -1)),channel,part)
    for t in (.099,.849):
        pt=p.lerp(q,t)
        axis=(q-p).normalized()
        rod('Knuckle',pt-.024*axis,pt+.024*axis,.012,'steel',part,tag,16)
        rod('Door stay',pt,fn(.945 if aft else .055,.124+.737*t,.008),.011,'silvergrey',part,tag)

def seating(P,st,y,z,face,part,mat):
    pt=P(st,y,z+.228)
    def cushion(name,mid,dim,c,deg):
        mx=Matrix.Rotation(rad(deg*face),3,Y)
        def f(a):return math.copysign(abs(a)**.469,a)
        a,b,h=dim
        strip(name,[[mid+mx@Vector((a*w*f(cos(t)),b*w*f(sin(t)),h*v)) for t in span(0,tau,21)[:-1]]
              for v,w in [(-1,.679),(-.941,.86),(-.728,.982),(.123,1),(.801,.963),(.937,.868),(1,.77)]],
              c,part,closed=True,caps=True)
    cushion('Seat',pt,(.204,.195,.064),mat,-4)
    cushion('Back',pt-.196*F*face+U*.284,(.056,.192,.297),mat,-7)
    cushion('Headrest',pt-.251*F*face+U*.664,(.071,.121,.095),'sole',-9)
    for j in (-1,1):
        q=pt+Y*j*.114
        rod('Belt',q+U*.549-.165*face*F,pt+U*.06,.016,'ink',part,None,10)
        rail('Seat leg',[q+F*.097-U*.034,q+F*.161-U*.221,q-F*.162-U*.221,q-F*.15-U*.029],.019,'steel',part)
    pad('Buckle',pt+U*.079,F,Y,U,.023,.034,.006,'silver',part)

class Ranger:
    def P(self,s,y,z):return Vector((self.D/2-self.R+self.M-s,y,z))
    @lru_cache(maxsize=8192)
    def dims(self,s):return c.profile(self.rows,s)
    def skin(self,j,s,t,d=0):
        w,b,h,n=self.dims(s)
        # Arc parameter distributes vertices near the top centreline.
        si=sin(t)
        y=0 if abs(t)>pi/2-1.e-6 else (1-abs(si)**n)**(1/n)
        return self.P(s,(w+d)*j*y,.5*(h+b)+(.5*(h-b)+d)*si)
    def panel(self,j,start,end,lo,hi):
        def fn(u,v,d=0):
            t=lo+(hi-lo)*v
            a=start(t) if callable(start) else start
            b=end(t) if callable(end) else end
            return self.skin(j,a+(b-a)*u,t,d)
        return fn
    def pilot(self,j,tag,idx,l,r,lo,hi,name,pts,channel,aft,angle):
        part='cockpit' if channel=='crew_door' else 'fuselage'
        key=idx+'_'+tag if idx else None
        fn=self.panel(j,l,r,lo,hi)
        body=quad(fn,.018,.983,.037 if channel=='crew_door' and not self.small else .016,.981) if key else fn
        if key:
            door_axis(body,j,key,aft,part,channel,angle,.047 if self.small else .042)
            sill(fn,'Door reveal',part,None,'sole')
            sill(body,'Inner lip '+key,part,key,'seal')
            latch(body,.073 if aft else .754,.164,part,key)
            if not self.small:
                rail('Armrest',edge(body,.137,.219,.867,.219,13,-.066),.022,'kevlar',part,key)
        curved_window(name,body,pts,'coat',part,key,r=.152,edge_steps=12,rings=16)
        return body,key
    def luggage(self,j,fn):
        key='hold_'+('L' if j>0 else 'R')
        panel=quad(fn,.021,.979,.024,.981)
        part='fuselage'
        door_axis(panel,j,key,True,part,'cargo_aft',78,.053)
        sheet('Baggage hatch',panel,'coat',part,key,25,19)
        sill(panel,'Hatch lip',part,key,'sole')
        sheet('Liner',lambda u,v:panel(u,v,-.023),'seal',part,key,17,16)
        for v in [.172,.797]:
            rail('Stiffener',edge(panel,.093,v,.923,v,16,-.029),.018,'silvergrey',part,key)
        latch(panel,.098,.517,part,key)
        sill(fn,'Hold sill',part,None)
        def end(u,v,d=0):
            pp=fn(u,v,d)
            pp.y=-.492*j
            return pp
        strip('Hold', [loop(fn,-.019),loop(end)],'linen',part,closed=True)
        sheet('Rib',end,'kevlar',nu=10,nv=9)
        for u in (.127,.382,.655,.894):rod('Floor rib',fn(u,.028,-.047),end(u,.028),.011,'silvergrey',part)
        mid=end(.51,.436)
        mid.y=.021*j
        pad('Valise',mid,F,Y,U,.169,.319,.118,'calf')
        for t in [-1,1]:
            pad('Strap',mid+t*.133*Y,F,Y,U,.173,.016,.124,'seal')
        rod('Compartment light',fn(.169,.971,-.076),fn(.485,.971,-.076),.013,'ice',part)
    def instruments(self):
        P=self.P
        x,y,z=(1.073,.283,1.003) if self.small else (1.196,.339,1.178)
        pad('Glareshield',P(x,0,z),F,Y,U,.152,y+.031,.168,'kevlar','cockpit')
        for j in [-1,1]:
            pt=P(x+.169,j*y*.516,z)
            pad('Garmin',pt,F,Y,U,.024,y*.477,.117,'sole','cockpit')
            pad('PFD',pt-.025*F,F,Y,U,.004,y*.367,.089,'hems' if j<0 else 'screen','cockpit')
            for i in range(7):
                mid=pt-F*.029+(.071-.024*i)*Y
                rod('Bezel key',mid-U*.096,mid-U*.106,.005,'silvergrey','cockpit',None,8)
            for a in [-.054,.013,.057]:
                rod('Tape',pt-F*.031-Y*.08+U*a,pt-F*.031-Y*.03+U*a,.005,'ice','cockpit',None,8)
        st=1.836 if self.small else 1.777
        z0=self.floor
        pad('Central console',P(x+.431,0,z0+.137),F,Y,U,.341,.116,.131,'seal','cockpit')
        for i in range(5):
            for j in [-1,1]:
                s=x+.292+i*.051
                rod('Switch',P(s,.06*j,z0+.263),P(s+.009,.06*j,z0+.292),.008,'silver','cockpit',None,9)
        for j in [-1,1]:
            seating(P,st,.358*j,z0,1,'cockpit',self.seat)
            if j<0 or not self.small:
                rail('Cyclic',[P(st-.24,j*.35,z0),P(st-.353,j*.35,z0+.269),P(st-.254,j*.35,z0+.437)],.018,'seal','cockpit')
                rod('Grip',P(st-.254,j*.35,z0+.411),P(st-.251,j*.35,z0+.543),.023,'sole','cockpit')
                rod('Collective',P(st,j*.35+.212,z0+.11),P(st-.382,j*.35+.212,z0+.346),.02,'ink','cockpit')
                for k in [-1,1]:
                    rod('Pedal',P(x-.023,.351*j+.072*k,z0+.019),P(x-.112,.351*j+.072*k,z0+.114),.022,'steel','cockpit')
    def shoes(self,j):
        P=self.P
        tip,end,a,b,r,y=self.skid
        # Swept front ends and tubular, continuous transverse bows.
        def point(s):
            lip=facing(1,0,tip,tip+.331,s)
            return P(s,j*y,r+lip*lip*.164)
        sections=[]
        for s in span(tip,end,75):
            axis=(point(s+.002)-point(s-.002)).normalized().cross(Y)
            sections.append([point(s)+r*(Y*cos(t)+axis*sin(t)) for t in span(0,tau,24)[:-1]])
        strip('Runner',sections,'ink','gear',closed=True,caps=True)
        for x in span(a-.153,b-.173,4):
            rod('Wear shoe',P(x,y*j,.021),P(x+.263,y*j,.021),.021,'steel','gear')
        for x in (a,b):
            def curve(u):
                height=self.floor-.067 if self.small else self.floor-.078
                return P(x+.078*u,y*j*math.cos(pi*u/2),r+(height-r)*math.sin(pi*u/2)**.809)
            strip('Cross tube',[[curve(u)+.037*(F*cos(t)+n*sin(t)) for t in span(0,tau,18)[:-1]]
                  for u in span(0,1,29) for n in [(curve(u+.001)-curve(max(0,u-.001))).normalized().cross(F)]],
                  'ink' if self.small else 'steel','gear',closed=True,caps=True)
            rod('Saddle',P(x-.094,j*y,r+.038),P(x+.094,j*y,r+.038),.042,'silvergrey','gear')
            rod('Clamp',curve(.34),curve(.39),.044,'silvergrey','gear')
            for k in [-1,1]:
                rod('Bolt',curve(.368)+F*k*.027,curve(.368)+F*k*.056,.009,'silver','gear',None,8)
        if self.small:
            pad('Toe',point(tip+.061)+.068*U,F,Y,U,.105,.067,.014,'seal','gear')
        else:
            pad('Flitestep',P(2.979,j*1.116,.429),F,Y,U,1.501,.097,.021,'silvergrey','gear')
            for x in span(1.521,4.381,36):
                rod('Ridge',P(x,.999*j,.449),P(x,1.205*j,.449),.006,'ink','gear',None,7)
            for x in (a,b):
                rod('Brace',curve(.308),P(x,1.128*j,.407),.031,'steel','gear')

    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(marine=(.021,.035,.088),graphite=(.084,.106,.149),wine=(.355,.021,.036),
                 butter=(.851,.657,.347),cream=(.892,.798,.642),chrome=(.53,.679,.764)).items():
            d.M[k]=c.material(k,v,.42 if k=='chrome' else .106)
        d.M['coat']=d.M['wine' if self.small else 'marine']
        d.M['tint'].diffuse_color[3]=.493
        d.M['tint'].node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.493
        P=self.P
        for j,tag in SIDES:
            self.pod(j,tag)
            self.shoes(j)
        self.fitout()
        self.instruments()
        hooks=dict(cockpit=P(1.797,.745,1.423),fuselage=P(2.618,.739,1.229),windshield=P(.787,.384,1.502),
                   gear=P(self.skid[2],self.skid[5],.113))
        if not pod:
            from bell_drive import fit
            fit(self,hooks)
        return hooks

class B505(Ranger):
    small=True
    D,R,M=12.95,5.64,3.217
    floor=.643
    skid=1.48,4.12,2.244,3.655,.042,.948
    seat='cream'
    # Envelope of the lower shell and one-piece glazed nose, before the
    # Arrius fairing. Cabin width / roof taper based on Bell fig. 6.
    rows=[(0,.012,.722,.784,2),(.048,.174,.665,.871,2.07),(.183,.324,.616,1.061,2.24),
          (.346,.442,.556,1.246,2.416),(.669,.569,.509,1.514,2.596),(.971,.669,.488,1.739,2.802),
          (1.288,.72,.483,1.942,3.071),(1.544,.753,.481,2.002,3.416),(1.903,.758,.48,2.03,3.441),
          (2.315,.76,.48,2.037,3.649),(2.878,.738,.482,2.054,3.441),
          (3.216,.719,.526,2.029,3.068),(3.648,.677,.612,1.972,2.728),
          (4.014,.567,.746,1.879,2.466),(4.493,.421,.979,1.782,2.269),
          (4.96,.25,1.371,1.742,2.148),(5.094,.223,1.419,1.716,2.128)]
    def pod(self,j,tag):
        P=self.P
        lo,hi=-.655,.764
        A=lambda t:facing(1.161,1.501,lo,hi,t)
        B=2.332
        C=lambda t:facing(2.799,2.891,lo,hi,t)
        # No centre post between the opposed copilot and passenger leaves.
        sheet('Belly',self.panel(j,0,2.822,-pi/2,lo),'coat',nu=34,nv=24)
        sheet('Belly',self.panel(j,2.822,5.094,-pi/2,lo),'coat',nu=29,nv=25)
        sheet('Nose',self.panel(j,0,.195,lo,pi/2),'coat',nu=15,nv=31)
        def top(t):return A(t)+facing(0,.115,hi,pi/2,t)
        def glass(u,v,d=0):
            t=lo+(pi/2-lo)*(1-(1-v)**1.422)
            return self.skin(j,.195+(top(t)-.195)*u,t,d)
        q=[(.241,.056),(.965,.04),(.905,.969),(.032,.976)]
        curved_window('Windscreen',glass,q,'coat',r=.142,edge_steps=21,rings=28)
        def band(f):
            cen=Vector((.526,.514))
            return outline(lambda u,v:glass(u,v,.005),[cen.lerp(Vector(pt),f) for pt in q],.142,16)
        strip('Windshield border',[band(.992),band(1.035)],'sole','windshield',closed=True)
        if j==1:
            # Forward lamps and roof-mounted probe.
            rod('Landing bezel',P(.095,0,.743),P(0,0,.743),.074,'sole','cockpit',None,18)
            rod('Lamp',P(.014,0,.743),P(-.002,0,.743),.055,'ice','cockpit',None,19)
        sheet('Crown',self.panel(j,top,3.39,hi,pi/2),'coat',nu=29,nv=19)
        sheet('Dorsal',self.panel(j,3.39,5.094,hi,pi/2),'coat',nu=27,nv=18)
        crew,k=self.pilot(j,tag,'pilot',A,B,lo,hi,'Crew window',
                   [(.107,.102),(.954,.265),(.942,.939),(.089,.943)],'crew_door',False,72)
        obs,leaf=self.pilot(j,tag,'passenger' if j==1 else None,B,C,lo,hi,'Passenger window',
                   [(.064,.314),(.769,.343),(.838,.88),(.079,.951)],'cabin_doors',True,82)
        if j<0:
            l,r=3.034,3.696
            for a,b in ((C,l),(r,5.094)):sheet('Tail cone',self.panel(j,a,b,lo,hi),'coat',nu=21,nv=24)
            for z,w in [(lo,-.349),(.491,hi)]:sheet('Sill',self.panel(j,l,r,z,w),'coat')
            self.luggage(j,self.panel(j,l,r,-.349,.491))
        else:
            sheet('Tail cone',self.panel(j,C,5.094,lo,hi),'coat',nu=42,nv=21)
            for s in (3.293,3.948):rail('Join',[self.skin(j,s,t,.003) for t in span(lo,hi,31)],.004,'seal','fuselage')
            q=self.skin(1,3.723,.067)
            rod('Fuel cap',q-.012*Y,q+.022*Y,.064,'seal','fuselage',None,21)
        # Thin warm cheat line under the glass attaches to its own leaf.
        for fn,key,part in [(crew,k,'cockpit'),(obs,leaf,'fuselage')]:
            sheet('Livery',lambda u,v:fn(u,.061+.019*v,.006),'butter',part,key,21,3)
        sheet('Livery',lambda u,v:self.skin(j,C(lo)+1.975*u,-.566+.026*v,.005),'butter',nu=25,nv=4)
    def fitout(self):
        P=self.P
        pad('Deck',P(1.946,0,.623),F,Y,U,.931,.615,.018,'ink')
        pad('Kick panel',P(2.849,0,1.208),F,Y,U,.017,.571,.492,'graphite')
        for y in (-.42,0,.42):
            seating(P,2.583,y,self.floor,1,'fuselage',self.seat)
            rod('Tie-down',P(2.209,y,.64),P(2.312,y,.64),.017,'steel','fuselage',None,16)
        rod('Pitot base',P(1.94,0,2.013),P(1.771,0,2.207),.021,'steel','cockpit')
        rod('Air data probe',P(1.797,0,2.177),P(1.652,0,2.358),.009,'silver','cockpit')

class B407(Ranger):
    small=False
    D,R,M=12.61,5.335,3.288
    floor=.797
    skid=1.23,4.23,1.882,3.936,.042,1.278
    seat='butter'
    rows=[(0,.009,1.022,1.056,2),(.09,.134,.984,1.102,2),(.149,.303,.924,1.171,2.183),
          (.418,.523,.808,1.281,2.271),(.631,.612,.751,1.377,2.584),(.798,.674,.702,1.588,2.639),
          (1.052,.696,.68,1.895,2.787),(1.328,.733,.651,2.163,3.084),(1.637,.756,.647,2.207,3.248),
          (2.221,.768,.631,2.224,3.535),(2.918,.769,.615,2.221,3.553),(3.82,.766,.61,2.217,3.641),
          (4.168,.751,.643,2.178,3.342),(4.988,.614,.832,2.162,2.947),(5.413,.508,1.008,2.131,2.523),
          (5.838,.33,1.448,2.124,2.16),(6.093,.242,1.616,2.094,2.046)]
    def pod(self,j,tag):
        P=self.P
        low,high=-.716,.816
        A=lambda t:facing(1.099,1.69,low,high,t)
        B=lambda t:facing(1.965,2.219,low,high,t)
        C=lambda t:facing(2.611,2.802,low,high,t)
        D=lambda t:facing(3.682,3.92,low,high,t)
        for a,b in [(0,2.001),(2.001,4.128),(4.128,6.093)]:
            sheet('Belly',self.panel(j,a,b,-pi/2,low),'cream',nu=26,nv=18)
        sheet('Nose',self.panel(j,0,.153,low,pi/2),'coat',nu=16,nv=24)
        edge0=.024
        L=lambda t:facing(.437,.693,edge0,1.414,t)
        sheet('Nose',self.panel(j,.153,L,edge0,pi/2),'coat',nu=14,nv=18)
        def T(t):return A(t)+facing(0,-.089,high,pi/2,t)
        def screen(u,v,d=0):
            t=edge0+(pi/2-edge0)*(1-(1-v)**1.601)
            return self.skin(j,L(t)+(T(t)-L(t))*u,t,d)
        curved_window('Windscreen',screen,[(.139,.114),(.923,.021),(.904,.945),(.076,.958)],
                     'coat',r=.178,edge_steps=19)
        curved_window('Chin light',self.panel(j,.153,A,low,edge0),[(.208,.22),(.919,.089),(.886,.912),(.143,.909)],
                     'cream',r=.176)
        rail('Wiper arm',edge(screen,.173,.846,.423,.501,19,.034),.01,'seal','windshield')
        rail('Wiper',edge(screen,.375,.339,.479,.816,21,.027),.012,'sole','windshield')
        if j>0:rod('Probe',P(.219,0,1.081),P(0,0,1.087),.017,'steel','cockpit')
        roof=self.panel(j,T,2.81,high,pi/2)
        curved_window('Overhead light',roof,[(.126,.047),(.846,.101),(.79,.613),(.141,.561)],'coat','cockpit',r=.225,rings=12)
        sheet('Dorsal',self.panel(j,2.81,6.093,high,pi/2),'coat',nu=37,nv=20)
        crew,k=self.pilot(j,tag,'pilot',A,B,low,high,'Crew window',
            [(.089,.313),(.909,.271),(.908,.94),(.073,.922)],'crew_door',False,72)
        mid,m=self.pilot(j,tag,'leaf' if j>0 else None,B,C,low,high,'Club',
            [(.108,.308),(.876,.305),(.894,.93),(.125,.937)],'cabin_doors',False,71)
        rear,n=self.pilot(j,tag,'passenger',C,D,low,high,'Passenger window',
            [(.058,.321),(.924,.264),(.936,.923),(.078,.947)],'cabin_doors',True,75)
        for fn,key,part in [(crew,k,'cockpit'),(mid,m,'fuselage'),(rear,n,'fuselage')]:
            sheet('Livery',lambda u,v:fn(u,.241*v,.005),'cream',part,key,21,6)
            sheet('Livery',lambda u,v:fn(u,.244+.019*v,.008),'butter',part,key,22,3)
        if j>0:
            a,b=4.079,5.041
            for l,r in [(D,a),(b,6.093)]:sheet('Tail cone',self.panel(j,l,r,low,high),'coat',nu=16,nv=15)
            for l,r in [(low,-.569),(.261,high)]:sheet('Sill',self.panel(j,a,b,l,r),'coat')
            self.luggage(j,self.panel(j,a,b,-.569,.261))
        else:
            sheet('Tail cone',self.panel(j,D,6.093,low,high),'coat',nu=38,nv=24)
            for s in (4.123,5.162):
                rail('Join',[self.skin(j,s,t,.003) for t in span(low,high,21)],.004,'seal','fuselage')
            loc=self.skin(j,4.632,-.069)
            rod('Fuel cap',loc+.031*Y,loc-.017*Y,.091,'ink','fuselage',None,24)
            rod('Cap',loc-.016*Y,loc-.023*Y,.062,'steel','fuselage',None,19)
        for x in (1.571,2.017):
            a=self.skin(j,x,-1.294,.004)
            rod('Light',a+U*.018,a-U*.031,.044,'silver','cockpit')
    def fitout(self):
        P=self.P
        pad('Deck',P(2.381,0,.765),F,Y,U,1.464,.647,.029,'seal')
        for y in (-.42,0,.42):seating(P,3.488,y,self.floor,1,'fuselage',self.seat)
        for y in (-.362,.362):seating(P,2.421,y,self.floor,-1,'fuselage',self.seat)
        pad('Bulkhead',P(3.914,0,1.381),F,Y,U,.021,.616,.552,'graphite')
        for y in [-.514,0,.514]:
            rod('Rail',P(1.121,y,.797),P(3.782,y,.797),.012,'silver','fuselage')
