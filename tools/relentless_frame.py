"""Bell 525. Metric stations from the Bell SAR three-view and the
N525TY photograph in ICAF 2023, Beltempo et al., slide 5.
The angular tracks inside the wells are illustrative."""
from bell_singles import *
from h160_frame import wheels

class Relentless(Ranger):
    D,R,M=19.75,8.31,5.8
    lo,hi=-.608,.859
    # Profile breaks above the glazing and where the flotation pods join
    # the aft body. Low tailboom underneath the canted fin.
    rows=[(0,.009,.758,.807,2),(.037,.199,.683,.899,2.038),(.188,.394,.613,1.022,2.227),
          (.646,.713,.524,1.261,2.512),(.991,.876,.497,1.39,2.664),(1.319,1.009,.473,1.618,2.879),
          (1.828,1.085,.463,2.01,3.033),(2.31,1.145,.439,2.271,3.263),(2.656,1.182,.431,2.324,3.504),
          (3.171,1.203,.418,2.36,3.608),(4.364,1.215,.411,2.365,3.712),(5.392,1.215,.409,2.344,3.716),
          (6.183,1.209,.405,2.29,3.694),(7.311,1.194,.414,2.231,3.618),(7.79,1.154,.463,2.218,3.602),
          (8.369,1.066,.576,2.189,3.379),(9.027,.929,.858,2.178,3.142),(9.786,.773,1.226,2.178,2.739),
          (10.193,.568,1.333,2.198,2.562),(11.271,.429,1.418,2.182,2.362),(12.803,.32,1.541,2.126,2.217),
          (14.114,.254,1.701,2.141,2.159),(15.237,.226,1.868,2.162,2.097),(15.836,.154,1.921,2.196,2.042),
          (16.164,.014,2.004,2.106,2)]
    def bottom(self,j):
        P=self.P
        def pt(s,u):
            w,b,h,n=self.dims(s)
            v=u*(1-abs(sin(self.lo))**n)**(1/n)
            return P(s,j*w*v,b+.5*(h-b)*(1-(1-v**n)**(1/n)))
        # Two genuine breaks in the belly. Each has a deep pocket with
        # end walls, backing ribs and an open bottom, including when down.
        for a,b,l,r in [(0,1.392,0,1),(1.392,2.614,.267,1),(2.614,7.046,0,1),
                       (7.046,7.963,0,.432),(7.963,10.633,0,1),(10.633,16.164,0,1)]:
            strip('Belly',[[pt(s,u) for u in span(l,r,13)] for s in span(a,b,28)],'coat','fuselage')
            if not l and r==1:continue
            main=not l
            start,stop=(r,1) if main else (0,l)
            def high(s,t):
                v=pt(s,t)
                v.z=.814 if main else 1.047
                if t==1:v.y=j*1.763
                return v
            strip('Pocket',[[high(x,u) for u in (start,stop)] for x in span(a,b,12)],'ink','gear')
            side=start if main else stop
            strip('Wall',[[pt(x,side),high(x,side)] for x in span(a,b,16)],'graphite','gear')
            for s in (a,b):
                strip('Wheelhouse',[[pt(s,u) for u in span(start,stop,18)],
                    [high(s,start).lerp(high(s,stop),t) for t in span(0,1,18)]],'seal','gear')
            for s in span(a+.052,b-.052,5):
                rod('Ring frame',high(s,start),high(s,stop),.012,'seal','gear')
        # Broad, very low fairing tapering toward the outboard axle.
        def side(s,t):
            w,z,r=c.profile([(6.452,1.19,.641,.05),(6.819,1.58,.641,.106),(7.148,1.841,.647,.176),
                (7.428,1.89,.652,.219),(7.818,1.816,.689,.207),(8.169,1.581,.713,.176),
                (8.501,1.124,.766,.091),(8.774,.881,.847,.013)],s)
            return P(s,j*(.919+(w-.919)*cos(t)),z+r*sin(t))
        strip('Sponson',[[side(s,t) for t in span(.022,pi/2,15)] for s in span(6.452,8.774,36)],'pewter','gear')
        for a,b in ((6.452,7.046),(7.963,8.774)):
            strip('Sponson',[[side(s,t) for t in span(-pi/2,.022,15)] for s in span(a,b,13)],'pewter','gear')
        for s in (7.046,7.963):
            strip('Edge rib',[[side(s,t) for t in span(-pi/2,.022,15)],[P(s,.923*j,.647) for _ in range(16)]],
                  'graphite','gear')
        rail('Lip',[side(s,.026) for s in span(6.452,8.774,26)],.011,'graphite','gear')
        # Step and adjacent flotation bags, tapered in plan view.
        pad('Step',P(5.824,1.141*j,.394),F,Y,U,1.048,.246,.035,'graphite','gear')
        for s in (4.912,6.693):
            rod('Support',P(s,.671*j,.587),P(s,1.232*j,.398),.033,'steel','gear')
        for i in range(7):
            y=j*(1.063+.043*i)
            rod('Non-slip',P(4.85,y,.431),P(6.78,y,.431),.006,'seal','gear',None,7)
        rail('Float',[self.skin(j,s,-.864+.056*cos(s),.036) for s in span(2.463,4.623,23)],.072,'graphite','gear')
    def windshield(self,j):
        P=self.P
        a,b=self.lo,self.hi
        def L(t):return facing(1.193,.929,.05,pi/2,t)
        def T(t):return self.A(t)+facing(0,.216,b,pi/2,t)
        sheet('Radome',self.panel(j,0,L,a,pi/2),'coat',nu=24,nv=29)
        sheet('Cheek',self.panel(j,L,self.A,a,-.32),'coat',nu=13,nv=12)
        def glass(u,v,d=0):
            q=-.32+(pi/2+.32)*(1-(1-v)**1.673)
            # Two forward lights continuous to the top of the nose,
            # one nearly vertical, deep side light on either side.
            l,r=L(q),T(q)
            return self.skin(j,l+(r-l)*u,q,d)
        for lo,hi,pts in [(0,.313,[(.151,.127),(.893,.024),(.847,.971),(.032,.942)]),
                        (.313,1,[(.043,.025),(.749,.031),(.806,.986),(.192,.989)])]:
            pane=quad(glass,0,1,lo,hi)
            curved_window('Windscreen',pane,pts,'trim',r=.144,edge_steps=14 if lo else 9)
        rail('Wiper',edge(glass,.483,.367,.243,.821,16,.024),.012,'sole','windshield')
        rail('Wiper arm',edge(glass,.798,.683,.377,.585,13,.031),.016,'graphite','windshield')
        rail('Probe',[P(2.268,j*.246,2.184),P(2.069,j*.23,2.559)],.014,'steel','cockpit')
        sheet('Crown',self.panel(j,T,5.913,b,pi/2),'coat',nu=25,nv=13)
        sheet('Rear crown',self.panel(j,5.913,10.383,b,pi/2),'coat',nu=27,nv=14)
        lamp=self.skin(j,1.017,-.674)
        rod('Light',lamp+U*.02,lamp-.039*U,.057,'pewter','cockpit')
        rod('Lamp',lamp-.051*U,lamp-.038*U,.043,'ice','cockpit')
    def A(self,t):return facing(2.104,2.381,self.lo,self.hi,t)
    def sides(self,j,tag):
        a,b=self.lo,self.hi
        P=self.P
        # The first cabin door has one window. Then a narrower fixed
        # window precedes the wide sliding door with two exit windows.
        for i,(l,r) in enumerate([(self.A,2.997),(2.997,3.987),(3.987,5.09),(5.09,6.957),
                                  (6.957,7.927),(7.927,9.003),(9.003,10.383)]):
            part='cockpit' if i==0 else 'fuselage'
            key=None
            lo,hi=((- .314,.416) if i==5 else (-.523,b) if i in [1,3] else (a,b))
            if lo!=a:sheet('Plinth',self.panel(j,l,r,a,lo),'coat',nu=12,nv=8)
            if hi!=b:sheet('Hatch rim',self.panel(j,l,r,hi,b),'coat',nu=15,nv=9)
            fn=self.panel(j,l,r,lo,hi)
            panel=fn
            if i in (0,1,3,5):
                key={0:'pilot',1:'entry',3:'passenger',5:'hold'}[i]+'_'+tag
                def panel(u,v,d=0):
                    taper=.09*max(0,1-u/.331)**2*max(0,1-v/.154)**2 if not i else 0
                    return fn(.019+.965*u+(.028*(1-u) if i==1 else 0),.021+.956*v+taper,d)
                sill(fn,'Reveal',part,None)
                if i==3:
                    slide('runner_'+tag,'cabin_doors',part,(0,j*.197,0),motion=[(0,0),(.223,1),(1,1)])
                    rod('Trolley',panel(.769,.133,-.034),panel(.89,.133,-.034),.016,'steel',part,'runner_'+tag)
                    slide(key,'cabin_doors',part,(-1.839,0,0),'runner_'+tag,motion=[(0,0),(.232,0),(1,1)])
                    for angle in (lo-.027,b+.038):
                        rail('Guide',[self.skin(j,s,angle,.013) for s in span(6.849,8.837,29)],.016,'pewter','fuselage')
                else:
                    door_axis(panel,j,key,i==5,part,'crew_door' if not i else 'cargo_aft' if i==5 else 'cabin_doors',
                              71 if not i else 78,.057)
                sill(panel,'Door lip',part,key,'sole')
                latch(panel,.089 if i==5 else .714,.116 if i in [1,3] else .194,part,key)
            if i==5:
                sheet('Baggage hatch',panel,'coat',part,key,17,18)
                sheet('Liner',lambda u,v:panel(u,v,-.028),'seal',part,key,13,13)
                for v in (.175,.792):rail('Frame',edge(panel,.051,v,.949,v,14,-.03),.018,'steel',part,key)
                for u in (.109,.78):rod('Lock',panel(u,.471),panel(u,.471,.022),.028,'graphite',part,key)
                continue
            if i<4:
                for n in range(2 if i==3 else 1):
                    glass=quad(panel,n*.5,n*.5+.5,0,1) if i==3 else panel
                    left=.292 if i==2 else .113
                    q=[(left,.211),(.91,.207),(.901,.884),(left+.026,.932)]
                    if not i:q=[(.067,.247),(.917,.241),(.87,.94),(.096,.902)]
                    if i==3 and n:q[1]=(.754,.232);q[2]=(.828,.852)
                    curved_window('Crew glass' if i==0 else 'Cabin pane',glass,q,'coat',part,key,
                                  edge_steps=9,rings=12,r=.258 if i else .227)
                    center=Vector((.509,.557))
                    def border(k):
                        return outline(lambda u,v:glass(u,v,.007),[center.lerp(Vector(pt),k) for pt in q],.237,11)
                    strip('Window edge',[border(1.018),border(1.037)],'pewter',part,key,True)
            else:
                sheet('Shoulder',panel,'coat',part,nu=22,nv=19)
                if i==4:
                    pt=fn(.516,.421)
                    rod('Filler',pt,pt+Y*j*.02,.061,'graphite',part,None,19)
            if i in (3,4):
                for w,v,col in [(.039,.02,'ink'),(.064,.011,'pewter')]:
                    sheet('Stripe',lambda s,t:panel(s,w+t*v+(.09*s if i==3 else .137+.223*s),.006),
                          col,part,key,21,3)
        sheet('Tail cone',self.panel(j,10.383,16.164,a,pi/2),'coat',nu=37,nv=24)
        for s in [10.083,11.209,12.768,14.711,15.69]:
            rail('Splice',[self.skin(j,s,t,.003) for t in span(a,pi/2,21)],.007,'graphite','fuselage')
        for low,col in [(-.246,'trim'),(-.109,'pewter')]:
            sheet('Ribbon',lambda u,v:self.skin(j,9.167+6.829*u,low+.072*v+.167*sin(4.817*u),.006),col,nu=37,nv=3)

    def interior(self):
        P=self.P
        pad('Floor',P(5.461,0,.872),F,Y,U,2.32,1.028,.019,'seal')
        pad('Flight deck',P(2.373,0,1.089),F,Y,U,.788,.946,.016,'ink')
        for x,face in [(3.754,1),(4.622,-1),(5.985,1),(6.984,1)]:
            for y in [-.762,-.254,.254,.762]:
                seating(P,x,y,.889,face,'fuselage','pewter')
        for j,tag in SIDES:
            seating(P,2.626,.479*j,1.103,1,'cockpit','calf')
            for q in (.253,.707):
                p=P(2.436,q*j,1.489)
                pad('Side console',p,F,Y,U,.216,.043,.062,'graphite','cockpit')
                rod('Side stick',p,p+U*.199+F*.063,.021,'sole','cockpit')
                rod('Grip',p+U*.148+F*.054,p+U*.221+F*.032,.026,'steel','cockpit')
            for y in (.244,.662):
                p=P(2.034,.99*j*y,1.752)
                pad('EFIS',p,F,Y,U,.091,.19,.139,'ink','cockpit')
                pad('G5000H',p-F*.093,F,Y,U,.009,.159,.108,'screen','cockpit')
                for i in range(6):
                    mid=p-F*.106+Y*(.116-.046*i)
                    rod('Key',mid-U*.126,mid-U*.112,.008,'seal','cockpit',None,8)
        pad('Console',P(2.203,0,1.446),F,Y,U,.352,.177,.216,'kevlar','cockpit')
        for j in [-1,1]:pad('Touch',P(2.341,.081*j,1.664),F,Y,U,.123,.072,.006,'screen','cockpit')
        pad('Divider',P(7.524,0,1.614),F,Y,U,.035,1.022,.533,'calf')
        pad('Hold floor',P(8.423,0,1.103),F,Y,U,.846,.76,.026,'seal')
        pad('Bulkhead',P(9.231,0,1.579),F,Y,U,.024,.739,.422,'graphite')
        for x in (8.031,8.447,8.869):
            for j in [-1,1]:
                p=P(x,.428*j,1.317)
                pad('Duffel',p,F,Y,U,.176,.227,.183,'hazel' if x==8.447 else 'calf')
                pad('Belt',p,F,Y,U,.024,.23,.189,'graphite')

def frame(stage,pod):
    h=Relentless()
    setup(stage,h.D)
    for k,v in dict(coat=(.053,.083,.12),trim=(.012,.025,.046),pewter=(.297,.387,.465),graphite=(.063,.077,.089)).items():
        d.M[k]=c.material(k,v,.251)
    P=h.P
    for j,tag in SIDES:
        h.bottom(j)
        h.windshield(j)
        h.sides(j,tag)
    h.interior()
    wheels(P,main_pin=(7.497,1.661,.708),nose_pin=(1.646,0,.714),front=(1.777,.164),
           rear=(7.497,1.771,.224),lug=.173,widths=(.143,.099))
    anchors=dict(fuselage=P(5.741,1.172,1.61),cockpit=P(2.667,1.109,1.634),windshield=P(1.694,.702,1.774),gear=P(7.497,1.769,.249))
    if not pod:
        from relentless_drive import fit
        fit(h,anchors)
    return h,anchors
