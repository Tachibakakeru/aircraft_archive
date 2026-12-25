"""MD 500E and MD 530F, MD Helicopters product specs, §3.
The stations of the 369 airframe are measured aft from the point of
the E nose. Ground datum changes with landing gear, not cabin depth.
"""
from bell_singles import *
from build_an124 import stencil

EGG=[(0,.007,1.256,1.279,2),(.014,.123,1.216,1.332,2),(.057,.216,1.154,1.417,2.016),
     (.198,.385,1.043,1.605,2.063),(.403,.504,.919,1.813,2.155),
     (.692,.611,.792,2.005,2.245),(.964,.659,.712,2.119,2.47),
     (1.292,.692,.637,2.191,2.655),(1.592,.7,.577,2.216,2.87),
     (1.967,.699,.54,2.22,2.96),(2.263,.663,.551,2.202,2.768),
     (2.584,.612,.582,2.144,2.555),(2.929,.538,.637,2.041,2.396),
     (3.179,.486,.711,1.935,2.227),(3.492,.402,.848,1.764,2.149),
     (3.814,.286,1.029,1.597,2.038),(4.017,.157,1.196,1.48,2)]
class Hughes(Ranger):
    lo,hi=-.602,.858
    def __init__(self,id):
        self.hot=id=='md530f'
        self.D,self.M,self.R,self.TR,self.H,self.T=(9.8,2.15,4.19,.775,2.65,2.86) if self.hot else (9.39,2.165,4.025,.70,2.75,2.947)
        self.lift=0 if self.hot else .11
        self.tail=self.M+self.D-self.R-self.TR
        self.rows=[(s,w,b+self.lift,h+self.lift,n) for s,w,b,h,n in EGG]
        self.c='emerald' if self.hot else 'coat'
        self.trim='coat' if self.hot else 'platinum'
    def post(self,t):
        return .691+.146*(sin(t)+.11)**2+.248*max(0,sin(t))
    def divide(self,t):
        return facing(1.587,2.041,self.lo,self.hi,t)
    def back(self,t):
        return 2.471+.058*cos(t)+.035*sin(t)
    def face(self,j):
        # Two continuous arcs of wrap-around glazing. The transverse frame
        # joins the post through the top of the instrument panel.
        for a,b in [(-pi/2,0),(0,pi/2)]:
            sheet('Nose cap',self.panel(j,0,.019,a,b),'coat','windshield',nu=6,nv=22)
        for a,b,uv in [
          (-pi/2,.34,[(.016,.189),(.959,.186),(.978,.99),(.008,.986)]),
          (.34,pi/2,[(.008,.017),(.978,.023),(.971,.935),(.007,.961)])]:
            def face(u,v,d=0):
                t=a+(b-a)*v
                return self.skin(j,.019+u*(self.post(t)-.019),t,d)
            curved_window('Windscreen',face,uv,'coat',r=.086,edge_steps=26,rings=24)
        for a,b,uv in [(self.post,self.divide,[(.067,.098),(.952,.105),(.96,.919),(.081,.929)]),
                       (self.divide,self.back,[(.067,.097),(.943,.105),(.901,.919),(.091,.929)])]:
            glazed('Skylight',self.panel(j,a,b,self.hi,pi/2),uv,'coat',r=.165)
        sheet('Belly',self.panel(j,self.post,self.back,-pi/2,self.lo),'coat',nu=39,nv=22)
        p=self.P(.336,.073*j,.962+self.lift)
        n=(.385*F-U+.162*j*Y).normalized()
        rod('Landing light',p-.04*n,p+.024*n,.055,'sole','cockpit',None,24)
        rod('Reflector',p+.023*n,p+.028*n,.046,'silver','cockpit',None,24)
        rod('Search lens',p+.028*n,p+.03*n,.037,'ice','cockpit',None,24)
    def opening(self,fn,j,key,part,rear):
        f=quad(fn,.029,.962,.024,.974)
        sill(fn,'Aperture',part,None,'sole')
        strip('Door rebate',[loop(fn,-.021),loop(quad(fn,.055,.942,.049,.951),-.038)],'sole',part,closed=True)
        door_axis(f,j,key,False,part,'cabin_doors' if rear else 'crew_door',71 if rear else 68,.038,-.022 if rear else .008)
        sill(f,'Inner lip '+key,part,key,'seal')
        if rear:
            pts=[(.09,.197),(.896,.254),(.878,.922),(.104,.96)]
        else:pts=[(.10,.124),(.867,.119),(.905,.962),(.035,.879)]
        curved_window('Rear light' if rear else 'Pilot side',f,pts,'coat',part,key,
                      r=.236 if rear else .422,edge_steps=14,rings=18)
        latch(f,.787,.099 if rear else .201,part,key)
        # A small rotating vent and its centre pin follow the glazing.
        if not rear:
            u,v=.447,.611
            ring=[f(u+.057*cos(t),v+.054*sin(t),.004) for t in span(0,tau,31)]
            rail('Rotary vent',ring,.004,'steel',part,key)
            rod('Vent tab',f(u-.015,v,.014),f(u+.036,v,.014),.005,'silver',part,key)
        if not self.hot:
            sheet('Sill stripe',lambda u,v:f(u,.035+.04*v,.002),'platinum',part,key,24,3)
    def flank(self,j,side):
        self.face(j)
        for rear in (False,True):
            key=('passenger_' if rear else 'pilot_')+side
            self.opening(self.panel(j,self.divide if rear else self.post,self.back if rear else self.divide,self.lo,self.hi),
                         j,key,'fuselage' if rear else 'cockpit',rear)
        sheet('Rear deck',self.panel(j,self.back,3.032,-pi/2,pi/2),'coat',nu=18,nv=49)
        sheet('Crown',self.panel(j,3.032,4.017,.358,pi/2),self.c,'engine',nu=25,nv=24)
        sheet('Keel',self.panel(j,3.032,4.017,-pi/2,-1.31),self.c,'engine',nu=19,nv=8)
        # Small hinged clam shells over the single turbine, NOT baggage bays.
        part='engine'
        k='cowl_'+side
        f=self.panel(j,3.032,4.017,-1.31,.358)
        g=quad(f,.022,.982,.037,.971)
        door_axis(g,j,k,False,part,'engine_access',75,.029,-.024)
        sheet('Closure',quad(f,.996,1,0,1),self.c,'engine',nu=3,nv=25)
        sill(f,'Engine aperture',part,None,'sole')
        sill(g,'Engine lip',part,k,'steel')
        sheet('Engine cover',g,self.c,part,k,27,39)
        for v in (.277,.73):
            rod('Fastener',g(.147,v),g(.147,v,.01),.009,'silver',part,k)
        # Form the band across three independent meshes, clipping to each seam.
        def stripes(u,v,left,right):
            t=-.522+1.4*v
            x=2.486+.407*(v**.72)+.266*(u*(.23+.77*v))+.194*v*v
            x=min(right,max(left,x))
            return self.skin(j,x,t,.0036)
        # Clip the same curve separately onto the door and its surround.
        for a,b,col in ([(.0,.198,'emerald'),(.32,.581,'emerald'),(.713,.938,'bronze')]
                        if self.hot else [(0,1.22,'platinum')]):
            sheet('Livery band',lambda u,v:stripes(a+u*(b-a),v,self.back(-.522+1.4*v)+.004,3.029),col,nu=13,nv=46)
            if b>1.05:
                sheet('Livery edge',lambda u,v:stripes(a+u*(b-a),.62*v,3.061,3.51),col,part,k,11,29)
            sheet('Livery return',lambda u,v:stripes(a+u*(b-a),.63+.37*v,3.036,3.51),col,part,None,12,25)
    def skids(self,j):
        P=lambda s,z:self.P(s,.952*j,z)
        pts=[P(-.109+.512*t,.033+.157*(1-t)**2) for t in span(0,1,18)]+[P(2.689,.033)]
        rail('Runner',pts,.033,'sole','gear')
        rod('Shoe end',pts[0],pts[1],.032,'steel','gear')
        for a in (1.388,2.679):
            p=self.P(a,j*.337,.822+self.lift)
            q=P(a-.28,.042)
            v=q-p
            chord=(F-F.dot(v)*v/v.length_squared).normalized()
            foil('Spring strut',[(p,.16),(p+.18*v,.143),(p+.886*v,.107),(q,.112)],-chord,v.normalized().cross(chord),'emerald' if self.hot and a>2 else 'coat','gear',tc=.442)
            oval('Saddle',p+.134*v,(.139,.101,.096),'steel','gear')
            rod('Shoe',q-.069*F,q+.071*F,.033,'kevlar','gear',None,18)
            step=p+v*(.521 if a<2 else .711)
            rod('Step',step,step+.239*F,.022,'ink','gear')
            rod('Grip',step+.106*F,step+.247*F,.026,'sole','gear')
        p=self.P(2.081,.592*j,.846+self.lift)
        q=p-.293*U
        rod('Stirrup',p,q,.019,'sole','gear')
        pad('Tread',q,F,Y,U,.153,.045,.012,'sole','gear')
    def inside(self):
        P=lambda s,y,z:self.P(s,y,z+self.lift)
        pad('Floor',P(1.63,0,.803),F,Y,U,1.035,.378,.018,'kevlar','fuselage')
        for side in [1,-1]:
            seating(P,1.333,side*.267,.82,1,'cockpit','calf')
            seating(P,2.203,side*.349,.82,1,'fuselage','seal')
            for i in (-1,1):
                a=P(.542,side*.26+i*.078,.982)
                rod('Pedal',a-Y*.052,a+Y*.052,.015,'steel','cockpit')
                rod('Pedal pivot',a,a-F*.122-U*.141,.01,'sole','cockpit')
        pad('Jump cushion',P(2.2,0,1.046),F,Y,U,.18,.171,.062,'seal','fuselage')
        pad('Jump back',P(2.396,0,1.366),F,Y,U,.045,.179,.288,'seal','fuselage')
        for i in [1,-1]:
            a=P(.949,i*.28,.83)
            rail('Cyclic',[a,a+U*.223,a+U*.332+F*.056,a+U*.443],.013,'steel','cockpit')
            rod('Grip',a+U*.443,a+U*.525-F*.025,.021,'sole','cockpit')
        rod('Collective',P(1.444,.485,.961),P(.965,.491,1.181),.016,'steel','cockpit')
        rod('Throttle',P(1.105,.489,1.118),P(.964,.491,1.181),.02,'sole','cockpit')
        rod('Panel mount',P(.498,0,.984),P(.546,0,1.324),.081,'kevlar','cockpit')
        a=P(.555,.054,1.369)
        pad('Shroud',a,F,Y,U,.136,.239,.139,'sole','cockpit')
        for i in range(2):
            if self.hot:
                q=a-F*.142+Y*(i-.5)*.204
                pad('Display',q,F,Y,U,.005,.095,.093,'hems' if i else 'screen','cockpit')
                pad('Horizon',q-F*.007-.042*U,F,Y,U,.003,.091,.046,'hazel' if i else 'ice','cockpit')
            else:
                for j in range(4):
                    q=a-F*.138+Y*(j-1.5)*.107+U*(i-.5)*.112
                    rod('Gauge',q,q-F*.014,.045,'silvergrey','cockpit',None,23)
                    rod('Dial',q-F*.014,q-F*.017,.04,'dark','cockpit',None,23)
                    rod('Pointer',q-F*.018,q-F*.018+U*.027+Y*(j-2)*.012,.002,'linen','cockpit')
        for s in (2.604,2.924):
            strip('Firewall',[[self.skin(j,s,t,-.014) for j in (-1,1)] for t in span(-pi/2,pi/2,41)],'seal','fuselage')
    def model(self,stage,pod):
        setup(stage,self.D)
        for name,col in [('coat',(.948,.939,.891) if self.hot else (.028,.033,.053)),('platinum',(.687,.682,.593)),
                         ('emerald',(.012,.185,.142)),('bronze',(.677,.492,.25))]:
            d.M[name]=c.material(name,col,.326)
        for j,side in SIDES:
            self.flank(j,side)
            self.skids(j)
        self.inside()
        P=self.P
        a=dict(fuselage=P(2.366,.633,1.348+self.lift),windshield=P(.344,.397,1.539+self.lift),
               cockpit=P(1.22,.661,1.517+self.lift),gear=P(1.21,.793,.334))
        if not pod:
            from md500_drive import fit
            fit(self,a)
        return a
