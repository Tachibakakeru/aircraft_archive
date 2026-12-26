"""Airframes measured independently from Bell's February 2026 side,
top and front drawings. 429 on standard skids / 412EPX on low skids."""
from bell_singles import *

def frame_seat(P,s,j,z,face=1):
    # Pipe-framed sling seats with canvas upholstery and belt.
    a=P(s,j,z+.282)
    pad('Webbing',a,F,Y,U,.199,.185,.039,'calf')
    pad('Back',a+U*.223-face*.183*F,F,Y,U,.026,.192,.23,'calf')
    for k in (-1,1):
        b=a+Y*.178*k
        rail('Frame',[b+.164*face*F-U*.28,b+.158*face*F,b-.166*face*F,b-.17*face*F+.449*U],.012,'steel','fuselage')
        rod('Harness',b-U*.016,a+.047*U,.018,'kevlar','fuselage')
    pad('Clip',a+U*.057,F,Y,U,.014,.031,.007,'silvergrey')

class Utility(Ranger):
    def model(self,stage,pod):
        setup(stage,self.D)
        for k,v in dict(marine=(.018,.039,.106),graphite=(.078,.104,.141),rubyred=(.491,.011,.029),
                 butter=(.838,.706,.514),pearl=(.711,.747,.771)).items():
            d.M[k]=c.material(k,v,.18)
        d.M['coat']=d.M['enamel' if self.light else 'marine']
        d.M['trim']=d.M['rubyred' if self.light else 'pearl']
        P=self.P
        for j,tag in SIDES:
            self.pod(j,tag)
            self.doors(j,tag)
            self.skids(j)
        self.interior()
        self.consoles()
        hooks=dict(cockpit=P(self.pilot_station,.722,1.613),fuselage=P(self.centre,self.half,1.278),
            windshield=P(self.pilot_station-1.049,.441,1.793),gear=P(self.skid[2],self.skid[5],.154))
        if not pod:
            from utility_drive import fit
            fit(self,hooks)
        return hooks

    def skids(self,j):
        P=self.P
        tip,end,a,b,r,y=self.skid
        up=.101 if self.light else .169
        def pt(s):return P(s,y*j,r+up*facing(1,0,tip,tip+.364,s)**2)
        strip('Runner',[[pt(s)+r*(Y*cos(t)+n*sin(t)) for t in span(0,tau,24)[:-1]]
            for s in span(tip,end,57) for n in [(pt(s+.002)-pt(s-.002)).normalized().cross(Y)]],
            'enamel' if self.light else 'marine','gear',closed=True,caps=True)
        for s in (a,b):
            lift=.603 if self.light else .612
            def curve(t):
                tilt=-.52 if s==a and self.light else .106 if self.light else -.053
                return P(s+tilt*sin(t),y*j*cos(t),r+lift*sin(t))
            strip('Saddle bow',[[curve(v)+(.031 if self.light else .048)*(F*cos(t)+n*sin(t))
                  for t in span(0,tau,17)[:-1]] for v in span(0,pi/2,22)
                  for n in [(curve(v+.005)-curve(v-.005)).normalized().cross(F)]],
                  'enamel' if self.light else 'seal','gear',closed=True,caps=True)
            rod('Shoe',P(s-.109,y*j,r+.021),P(s+.109,y*j,r+.021),r+.004,'silvergrey','gear',None,19)
            for x in (-.065,.065):
                rod('Rivet',P(s+x,y*j,r+.038),P(s+x,y*j,r+.083),.013,'ink','gear')
        if self.light:
            for l,u in [(1.954,2.348),(2.567,3.169),(3.429,4.119)]:
                for x in (l,u):
                    rod('Folding step',P(x,j*.733,.734),P(x,j*.994,.523),.016,'steel','gear')
                rod('Step',P(l,j*.994,.523),P(u,j*.994,.523),.023,'graphite','gear')
        else:
            for x in (1.516,2.104):
                rod('Step brace',P(x,.765*j,.771),P(x,1.228*j,.32),.023,'silvergrey','gear')
            pad('Step',P(1.841,1.226*j,.31),F,Y,U,.371,.102,.023,'seal','gear')

    def doors(self,j,tag):
        P=self.P
        a=self.light
        low,high=self.lo,self.hi
        A,B,C,D=self.lines
        ranges=[('pilot',A,B),('leaf',B,C),('passenger',C,D)]
        for i,(key,left,right) in enumerate(ranges):
            part='fuselage' if i else 'cockpit'
            name=key+'_'+tag
            fn=self.panel(j,left,right,low,high)
            def frame(u,v,d=0):
                bevel=.069*max(0,1-u/.276)**2*max(0,1-v/.173)**2 if not a and not i else 0
                return fn(.019+.961*u,.026+.957*v+bevel,d)
            if i<2:
                door_axis(frame,j,name,False,part,'cabin_doors' if i else 'crew_door',68 if i else 72,
                          .068 if not i else .037)
                latch(frame,.761,.19,part,name)
            else:
                rider='runner_'+tag
                # Stage one: carriage lifts clear of the weather strip.
                # Stage two: the open panel slides back on the outboard rail.
                lift=.224 if a else .243
                slide(rider,'cabin_doors',part,(0,j*lift,0),motion=[(0,0),(.19,1),(1,1)])
                rod('Carriage',frame(.849,.179,-.048),frame(.972,.179,-.048),.013,'steel',part,rider)
                slide(name,'cabin_doors',part,(-self.travel,0,0),rider,motion=[(0,0),(.2,0),(1,1)])
                latch(frame,.034,.331,part,name)
                for w in (.143,.844):
                    pad('Roller',frame(.963,w,-.018),F,Y,U,.029,.018,.021,'seal',part,name)
                for phi in (low-.036,high+.041):
                    start=right(phi)
                    rail('Slide rail',[self.skin(j,s,phi,.021) for s in span(start-.079,min(self.end,start+self.travel),26)],.013,'silvergrey',part)
            sill(fn,'Reveal',part,None,'seal')
            sill(frame,'Inner lip '+name,part,name,'kevlar')
            if i==2 and not a:
                for b in (0,.5):
                    curved_window('Exit light',quad(frame,b,b+.5,0,1),
                        [(.104,.316),(.909,.313),(.909,.841),(.106,.842)],'coat',part,name,r=.116,rings=10,edge_steps=9)
            else:
                curved_window(('Pilot port','Extension','Side glass')[i],frame,self.lights[i],'coat',part,name,
                              r=.167 if a else .112,edge_steps=10,rings=13)
            if not i:
                rail('Pilot vent',edge(frame,.128,.529,.852,.541,18,.009),.009,'seal',part,name)
                rail('Vent bar',edge(frame,.412,.533,.421,.724,11,.009),.009,'sole',part,name)
            if a:
                if i:
                    start=.101 if i==1 else .194
                    sp=.093 if i==1 else .197
                    sheet('Sweep',lambda u,v:frame(u,(start+sp*u)*v,.007),'trim',part,name,20,8)
                    sheet('Line',lambda u,v:frame(u,start+sp*u+.017+.01*v,.008),'graphite',part,name,18,3)
            else:
                sheet('Beltline',lambda u,v:frame(u,.104+.171*v,.007),'pearl',part,name,19,6)
                sheet('Beltline',lambda u,v:frame(u,.122+.022*v,.009),'marine',part,name,18,2)

    def consoles(self):
        P=self.P
        a=self.light
        s,w,z=self.pilot_station,(.364 if a else .44),self.floor
        for j in (-1,1):
            seating(P,s,j*w,z,1,'cockpit','seal' if not a else 'butter')
            for side in (-1,1):
                y=j*w+.077*side
                rod('Pedal',P(s-.708,y,z+.046),P(s-.622,y,z+.162),.022,'steel','cockpit')
            # EPX force trim holds the longitudinal cyclic, not a tail tab.
            key=None
            if not self.light:
                key='cyclic_'+('L' if j>0 else 'R')
                joint(key,P(s-.21,j*w,z),(0,1,0),rad(-5),'trim','cockpit')
            root=P(s-.21,j*w,z)
            if key:
                # Floor-mounted flange. The bellows follow the stick above
                # the fixed ball centre, without sawing through the deck.
                bore=[]
                for h,r in ((0,.051),(.011,.051),(.011,.068),(0,.068),(0,.051)):
                    bore.append([root+h*U+r*(F*cos(t)+Y*sin(t)) for t in span(0,tau,33)[:-1]])
                strip('Gaiter seat',bore,'steel','cockpit',None,True)
                for n in range(6):
                    q=root+.056*(F*cos(tau*n/6)+Y*sin(tau*n/6))
                    rod('Gaiter bolt',q+.01*U,q+.015*U,.005,'silver','cockpit',None,6)
                rows=[]
                for i in range(11):
                    mid=root+(.009+i*.007)*U+.0016*i*F
                    radius=.048-.0021*i-.005*(i%2)
                    rows.append([mid+radius*(F*cos(t)+Y*sin(t)) for t in span(0,tau,23)[:-1]])
                strip('Cyclic gaiter',rows,'sole','cockpit',key,True)
                root+=.011*F+.048*U
                cap=P(s-.178,j*w,z+.624)
                rod('Switch head',cap-.024*U,cap+.019*U,.037,'seal','cockpit',key,20)
                for side in (-1,1):
                    u=cap+.016*side*Y
                    rod('Grip switch',u+.018*U,u+.029*U,.009,'ruby' if side<0 else 'silver','cockpit',key)
            rail('Cyclic',[root,P(s-.288,j*w,z+.34),P(s-.167,j*w,z+.517)],.021,'seal','cockpit',key)
            rod('Stick',P(s-.167,j*w,z+.497),P(s-.178,j*w,z+.624),.027,'sole','cockpit',key)
            rod('Collective',P(s,j*w+.212,z+.176),P(s-.426,j*w+.219,z+.386),.021,'ink','cockpit')
        p=P(s-.663,0,z+.663)
        pad('Cowl',p,F,Y,U,.173,.626,.176,'kevlar','cockpit')
        pad('Eyebrow',p+U*.178,F,Y,U,.216,.647,.016,'sole','cockpit')
        for y in ([-.382,0,.382] if a else [-.449,-.157,.157,.449]):
            q=p+Y*y-F*.179
            pad('EFIS',q,F,Y,U,.016,.133,.118,'sole','cockpit')
            pad('Attitude',q-F*.017,F,Y,U,.004,.107,.083,'screen','cockpit')
            for i in range(5):
                mid=q-F*.023+(.081-.039*i)*Y
                rod('Bezel',mid-U*.102,mid-U*.094,.007,'steel','cockpit',None,8)
            for u in (-.039,.043):rod('Cursor',q-F*.024+U*u-.056*Y,q-F*.024+U*u+.027*Y,.004,'ice','cockpit')
        pad('Radio pedestal',P(s-.255,0,z+.283),F,Y,U,.344,.128,.182,'graphite','cockpit')
        for i in range(6):
            pad('Radio',P(s-.091-.071*i,0,z+.468),F,Y,U,.027,.091,.008,'ink','cockpit')
            for j in (-1,1):
                rod('Tuner',P(s-.094-.071*i,.091*j,z+.468),P(s-.094-.071*i,.091*j,z+.494),.013,'steel','cockpit',None,9)

class GlobalRanger(Utility):
    light=True
    D,R,M=13.11,5.485,4.105
    end,centre,half,floor=5.374,3.744,.845,.689
    lo,hi=-.566,.842
    lines=(lambda t:facing(1.431,1.991,-.566,.842,t),lambda t:facing(2.274,2.507,-.566,.842,t),
        lambda t:facing(3.113,3.351,-.566,.842,t),lambda t:facing(4.272,4.501,-.566,.842,t))
    lights=([(.084,.282),(.936,.263),(.925,.956),(.367,.929)],
            [(.072,.294),(.941,.301),(.929,.941),(.069,.942)],
            [(.046,.401),(.905,.554),(.94,.862),(.061,.938)])
    travel=1.16
    skid=2.039,5.44,2.535,5.046,.046,1.289
    pilot_station=1.968
    rows=[(0,.009,1.031,1.057,2),(.047,.239,.978,1.128,2.098),(.194,.415,.91,1.221,2.143),
          (.651,.641,.752,1.447,2.284),(.934,.735,.659,1.539,2.437),(1.26,.761,.608,1.941,2.601),
          (1.554,.779,.559,2.153,2.775),(1.857,.803,.51,2.216,2.932),(2.391,.834,.488,2.255,3.381),
          (2.876,.837,.469,2.238,3.594),(3.621,.831,.46,2.222,3.714),(4.161,.811,.473,2.209,3.641),
          (4.621,.786,.497,2.187,3.571),(5.017,.748,.621,2.173,3.524),(5.374,.681,.791,2.169,3.182)]
    def pod(self,j,tag):
        P=self.P
        A,B,C,D=self.lines
        a,b=self.lo,self.hi
        t=.139
        def L(v):return facing(.944,.819,t,pi/2,v)
        def T(v):return A(v)+facing(0,.218,b,pi/2,v)
        sheet('Nose',self.panel(j,0,.283,-pi/2,pi/2),'enamel',nu=16,nv=34)
        for l,r in ((.283,2.487),(2.487,4.149),(4.149,self.end)):
            sheet('Belly',self.panel(j,l,r,-pi/2,a),'coat' if l<2 else 'trim',nu=26,nv=19)
        sheet('Radome',self.panel(j,.283,L,t,pi/2),'coat',nu=20,nv=18)
        curved_window('Chin',self.panel(j,.283,A,a,t),[(.387,.13),(.881,.224),(.593,.627),(.429,.6)],
                      'coat',edge_steps=12,rings=15)
        def nose(u,v,d=0):
            q=t+(pi/2-t)*(1-(1-v)**1.47)
            # The sill wraps around the nose at a nearly level station.
            # Resample its height rather than linearly blending the two
            # longitudinal coordinates through the curved crown.
            uv=facing(.242,.088,.187,.977,v)
            l,r=L(q),T(q)
            wanted=1.535-.174*cos(q)**3
            for _ in range(11):
                mid=(l+r)*.5
                if self.skin(j,mid,q).z<wanted:l=mid
                else:r=mid
            x=max(L(q)+.047,min(T(q)-.325,(l+r)*.5))
            return self.skin(j,facing(L(q),x,0,uv,u) if u<uv else facing(x,T(q),uv,1,u),q,d)
        curved_window('Windscreen',nose,[(.242,.187),(.898,.054),(.628,.977),(.088,.977)],'coat',r=.17,edge_steps=19)
        rail('Wiper',edge(nose,.157,.762,.238,.264,21,.02),.009,'ink','windshield')
        rail('Arm',edge(nose,.176,.58,.02,.912,17,.028),.009,'ink','windshield')
        sheet('Crown',self.panel(j,T,self.end,b,pi/2),'coat',nu=31,nv=17)
        behind=self.panel(j,D,self.end,a,b)
        sheet('Shoulder',behind,'coat',nu=22,nv=17)
        sheet('Sweep',lambda u,v:behind(u,(.391+.163*u)*v,.006),'trim',nu=17,nv=7)
        sheet('Stripe',lambda u,v:behind(u,.401+.163*u+.013*v,.007),'graphite',nu=17,nv=3)
        lamp=P(.224,j*.239,1.018)
        rod('Spotlight',lamp+F*.059,lamp,.044,'graphite','cockpit')
        rod('Lens',lamp+.071*F,lamp+.043*F,.032,'ice','cockpit')
        q=self.skin(j,5.169,-.076)
        rod('Fuel cap',q,q+Y*j*.021,.074,'graphite','fuselage',None,23)
        if j>0:rod('Pitot',P(2.459,0,2.136),P(1.881,0,2.731),.013,'steel','cockpit')
        self.shell(j,tag)

    def shell(self,j,tag):
        # Optional windowed loading doors. Follow the descending underside
        # of the tail fairing into the side profile, leaving a true aperture.
        P=self.P
        k='shell_'+tag
        def panel(u,v,d=0):
            t=pi*u/2
            pt=self.skin(j,self.end,-.81+v*1.304,d)
            pole=P(5.526+1.121*v+d,0,.826+1.081*v)
            r=pt.lerp(pole,sin(t))
            r.y=pt.y*max(0,1-sin(t)**(4.39-v))**.492
            return r
        for v,b,edge_t,txt,col in [(0,-.81,-pi/2,'Threshold','trim'),(1,.494,pi/2,'Boom mount','coat')]:
            def join(u,r):
                q=panel(u,v)
                base=panel(0,v)
                side=self.skin(j,self.end,b+(edge_t-b)*r)
                return Vector((q.x,q.y*side.y/base.y,q.z+(side.z-base.z)*(1-(1-.131*v)*u*u)))
            sheet(txt,join,col,nu=31,nv=16)
        leaf=quad(panel,.048,.987,.024,.979)
        pin=P(5.343,j*.768,1.235)
        joint(k,pin,U,rad(-j*93),'cargo_aft','fuselage')
        for l,r,b,t in [(0,.019,0,1),(0,1,0,.012),(0,1,.989,1)]:sheet('Collar',quad(panel,l,r,b,t),'seal',nu=20,nv=6)
        curved_window('Rear light',leaf,[(.261,.369),(.707,.364),(.766,.84),(.322,.869)],'trim','fuselage',k,r=.212,edge_steps=15)
        sill(leaf,'Liner','fuselage',k)
        latch(leaf,.754,.227,'fuselage',k)
        for v in (.169,.782):
            q=leaf(.039,v)
            p=Vector((pin.x,pin.y,q.z))
            anchor=self.skin(j,self.end-.059,-.81+(v+.024)*1.304,-.026)
            rod('Fixed lug',anchor,p+U*.059,.014,'steel','fuselage')
            rod('Pin',p-U*.033,p+U*.033,.016,'steel','fuselage',k)
            rod('Arm',p,q,.018,'steel','fuselage',k)
    def interior(self):
        P=self.P
        pad('Floor',P(3.011,0,.661),F,Y,U,1.793,.648,.023,'kevlar')
        for s,face in ((2.871,-1),(4.173,1)):
            for y in (-.469,0,.469):seating(P,s,y,.689,face,'fuselage','butter')
        pad('Bulkhead',P(4.582,0,1.312),F,Y,U,.024,.644,.559,'linen')
        pad('Cargo floor',P(4.976,0,.829),F,Y,U,.399,.537,.014,'seal')
        for y in (-.293,.291):
            pad('Bag',P(4.921,y,1.024),F,Y,U,.246,.198,.174,'calf')
            for t in (-.142,.142):
                pad('Strap',P(4.921+t,y,1.024),F,Y,U,.014,.202,.18,'ink')

class EPX(Utility):
    light=False
    D,R,M=17.13,7.01,4.033
    end,centre,half,floor=6.688,3.716,1.191,.813
    lo,hi=-.621,.77
    lines=(lambda t:facing(1.217,1.716,-.621,.77,t),lambda t:facing(2.242,2.341,-.621,.77,t),
           lambda t:facing(2.949,3.027,-.621,.77,t),lambda t:facing(4.712,4.819,-.621,.77,t))
    lights=([(.087,.319),(.941,.34),(.934,.941),(.283,.918)],
           [(.234,.308),(.812,.309),(.804,.849),(.241,.846)])
    travel=1.791
    skid=1.368,5.051,2.149,4.703,.061,1.384
    pilot_station=1.945
    rows=[(.024,.021,1.109,1.234,2),(.131,.322,.999,1.314,2.02),(.297,.498,.893,1.432,2.115),
         (.584,.658,.754,1.54,2.157),(.856,.761,.658,1.602,2.281),(1.063,.823,.611,1.955,2.558),
         (1.438,.916,.567,2.243,2.853),(1.597,.969,.563,2.317,3.192),(1.981,1.049,.529,2.322,3.498),
         (2.382,1.126,.492,2.313,3.738),(2.701,1.186,.476,2.293,4.134),(3.723,1.191,.46,2.216,4.319),
         (4.631,1.191,.46,2.171,4.341),(5.313,1.169,.491,2.095,4.061),(5.785,1.127,.543,2.057,3.871),
         (6.219,.821,.681,2.023,3.572),(6.474,.712,.735,2.013,3.291),(6.688,.607,.802,1.991,2.917)]
    def pod(self,j,tag):
        P=self.P
        A,B,C,D=self.lines
        a,b=self.lo,self.hi
        def L(t):return facing(.792,.719,.151,pi/2,t)
        def T(t):return A(t)+facing(0,-.051,b,pi/2,t)
        for l,r in ((.024,.36),(.36,2.401),(2.401,4.631),(4.631,6.688)):
            sheet('Belly',self.panel(j,l,r,-pi/2,a),'marine',nu=20,nv=18)
        sheet('Cap',self.panel(j,.024,.248,a,pi/2),'marine',nu=12,nv=22)
        sheet('Radome',self.panel(j,.248,L,.151,pi/2),'marine',nu=16,nv=16)
        curved_window('Chin',self.panel(j,.248,A,a,.151),[(.062,.052),(.922,.096),(.831,.779),(.251,.839)],
                      'marine',edge_steps=10,rings=15)
        def nose(u,v,d=0):
            t=.151+(pi/2-.151)*(1-(1-v)**1.49)
            return self.skin(j,L(t)+(T(t)-L(t))*u,t,d)
        curved_window('Windscreen',nose,[(.133,.241),(.889,.108),(.936,.973),(.084,.977)],'marine',
                     edge_steps=17,r=.093)
        rail('Wiper',edge(nose,.353,.904,.399,.206,20,.023),.014,'ink','windshield')
        rail('Wiper strut',edge(nose,.388,.688,.967,.824,11,.029),.012,'sole','windshield')
        canopy=self.panel(j,T,2.419,b,pi/2)
        curved_window('Skylight',canopy,[(.142,.119),(.951,.104),(.856,.66),(.087,.689)],'trim','cockpit',
                      edge_steps=9,rings=13)
        sheet('Crown',self.panel(j,2.419,self.end,b,pi/2),'marine',nu=27,nv=16)
        wall=self.panel(j,D,self.end,a,b)
        sheet('Rear deck',wall,'marine',nu=22,nv=18)
        for y,col,w in [(.105,'pearl',.171),(.122,'marine',.022)]:
            sheet('Stripe',lambda u,v:wall(u,y+w*v+.075*u,.007+.003*(col=='marine')),col,nu=18,nv=5)
        rail('Aft splice',[self.skin(j,5.791,t,.002) for t in span(a,b,23)],.006,'seal','fuselage')
        def bulkhead(u,v):
            pt=self.skin(j,6.688,pi*v-pi/2)
            pt.y*=u
            return pt
        sheet('Aft frame',bulkhead,'marine',nu=8,nv=32)
        rod('Nose lamp',P(.201,.16*j,1.137),P(.059,.16*j,1.137),.047,'ice','cockpit')
        if j>0:rod('Probe',P(.117,0,1.209),P(-.211,0,1.251),.019,'silver','cockpit')
        # Retractable cabin steps (illustrative deployment linked to doors).
        k='step_'+tag
        pivot=P(3.77,.931*j,.444)
        joint(k,pivot,F,rad(j*144),'cabin_doors','gear')
        def brace(x,y,z):return pivot+x*F+y*j*Y+z*U
        for q in (-.529,.529):
            for dx in [-.1,.1]:
                rod('Bracket',brace(q+dx,0,0),brace(q+dx,0,.209),.024,'silvergrey','gear')
            rod('Step arm',brace(q,0,0),brace(q,-.347,-.016),.021,'silvergrey','gear',k)
            rod('Step pin',brace(q-.071,0,0),brace(q+.071,0,0),.029,'steel','gear',k)
        rod('Tread',brace(-.656,-.347,-.016),brace(.656,-.347,-.016),.031,'ink','gear',k,18)
    def interior(self):
        P=self.P
        pad('Cabin floor',P(4.017,0,.783),F,Y,U,1.571,.997,.027,'seal')
        pad('Flight deck',P(1.963,0,.782),F,Y,U,.87,.74,.03,'seal')
        pad('Gearbox tunnel',P(5.239,0,1.398),F,Y,U,.521,.479,.691,'graphite')
        for n,s in ((4,2.997),(5,4.292)):
            for i in range(n):frame_seat(P,s,(i-(n-1)/2)*.408,.818)
        for j in [-1,1]:
            for s in (4.999,5.458):
                t=P(s,j*.716,.841)
                pad('Bench',t+.226*U,F,Y,U,.196,.188,.034,'calf')
                pad('Bench back',t+.432*U-j*.176*Y,F,Y,U,.193,.029,.243,'calf')
                for x in (-.166,.166):
                    rod('Bracket',t+x*F,t+x*F+U*.199,.023,'steel','fuselage')
                    rod('Belt',t+x*F+U*.22,t+U*.286,.023,'ink','fuselage')
