"""Beechcraft Model 220 Denali. N222NT flight-test aircraft.

Metric stations reconstructed from Textron's portrait and plan views and
N220BT gear photos. External design model, not Cessna/Pilatus tooling.
See models/blender/README.md for dimensions, references and assumptions.
"""
from turbine_single import *

class Denali(Turbine):
    L,span=14.86,16.54
    area=2*.91*2.49+6.96*(2.49+1.009)  # projected wing, excluding fences
    cycles=6
    signed=(*Turbine.signed,'roll_trim')
    labels=dict(Turbine.labels,
        cargo_aft=('上掀貨門與雙撐桿','Cargo hatch and stays','貨物ドアと支柱'),
        engine_access=('Catalyst 側罩','Catalyst panels','Catalyst 点検カバー'),
        roll_trim=('副翼配平片','Aileron trim tab','補助翼トリムタブ'))
    # Nose, windshield break, circular pressure vessel and upswept tail.
    body=[(.642,.256,1.633,2.078,2),(.782,.368,1.418,2.098,2.155),
          (1.123,.427,1.318,2.172,2.274),(1.653,.486,1.19,2.256,2.393),
          (2.288,.609,1.113,2.341,2.388),(2.963,.739,1.082,2.407,2.39),
          (3.168,.781,1.078,2.519,2.367),(3.643,.878,1.074,2.873,2.229),
          (3.978,.932,1.072,3.014,2.218),(4.547,.973,1.07,3.039,2.197),
          (6.48,.976,1.066,3.042,2.183),(8.776,.971,1.069,3.037,2.191),
          (9.422,.928,1.154,3.032,2.21),(10.187,.836,1.334,3.013,2.254),
          (11.074,.695,1.56,3.01,2.214),(12.291,.437,1.961,2.988,2.145),
          (12.838,.317,2.123,2.998,2.177),(13.265,.227,2.213,2.998,2.165),
          (13.481,.145,2.349,2.998,2.152),(13.729,.046,2.718,2.984,2.07)]
    def paint(self):
        self.metals()
        for k,v in dict(indigo=(.009,.019,.051),china=(.903,.889,.853),
                      ruby=(.692,.013,.024),satin=(.491,.524,.587),
                      mirror=(.538,.611,.661),bronzed=(.264,.152,.048)).items():
            d.M[k]=c.material(k,v,.411)
    def catalyst(self):
        p=self.p
        self.hartzell(.561,1.838,1.3335,5,.244,16,84,-13,.985,spinner='mirror',mccauley=True)
        self.bulk(.644,'indigo','engine')
        # Catalyst reduction gearbox, twin outlets and accessories.
        for a,b,r,col in [(.671,1.064,.192,'alloy'),(1.064,1.366,.249,'bronzed'),
                     (1.366,1.814,.291,'slate'),(1.814,2.173,.309,'silvergrey'),
                     (2.173,2.458,.254,'slate'),(2.458,2.813,.231,'alloy')]:
            rod('Catalyst case',p(a,0,1.824),p(b,0,1.824),r,col,'engine',None,36)
            rod('Flange',p(a,0,1.824),p(a+.026,0,1.824),r+.021,'steel','engine',None,36)
            for t in span(0,tau,12)[:-1]:
                nut(p(a+.027,(r+.011)*cos(t),1.824+(r+.011)*sin(t)),F,.008,'steel','engine')
        for x in span(2.5,2.68,4):
            rod('Inlet screen',p(x,0,1.824),p(x+.002,0,1.824),.242,'carbon','engine')
        for j,tag in SIDES:
            for i in range(5):
                rail('Oil lines',[p(s,j*y,1.824+h+.053*(i-2)) for s,y,h in
                     [(1.275,.231,.076),(1.527,.321,.061),(1.92,.344,.027),(2.088,.338,.014),
                      (2.391,.314,-.029),(2.558,.279,-.047),(2.761,.219,.024)]],.008,'silver' if i else 'bronze','engine')
            rod('Control unit',p(2.26,j*.235,2.062),p(2.682,j*.235,2.062),.093,'alloy','engine')
            rod('Brace',p(2.71,.308*j,1.989),p(1.58,.306*j,1.632),.021,'mirror','engine')
            def exhaust(t,k):
                q=p(.948+.541*t,j*(.249+.319*sin(1.51*t)),1.813-.052*t)
                v=F*cos(1.48*t)+j*Y*sin(1.48*t)
                return [q+k*(v*.119*cos(a)+.095*U*sin(a)) for a in span(0,tau,32)[:-1]]
            strip('Stack',[exhaust(t,1) for t in span(.0,1,17)]+[exhaust(1,.915)],'bronzed','engine',None,True)
            strip('Stack bore',[exhaust(t,.915) for t in span(1,.56,7)],'jet','engine',None,True,True)
            for a,b in [(.642,1.557),(1.557,1.766),(1.766,2.902)]:
                def chin(u,v):
                    x=a+(b-a)*u
                    t0=-pi/2 if a<1.766 else self.vert(x,self.belly(x,.192))
                    return self.sk(j,x,t0+(self.vert(x,1.603)-t0)*v)
                sheet('Chin',chin,'china','engine',None,9,21)
                if a<1:
                    def face(u,v):
                        s=a+u*(b-a)
                        lo=self.vert(s,1.603)
                        return self.sk(j,s,lo+(pi/2-lo)*v)
                    sheet('Nose',face,'china','engine',None,19,21)
            def hood(u,v,o=0):
                x=1.557+1.345*u
                lo=self.vert(x,1.603)
                return self.sk(j,x,lo+(1.237-lo)*v,o)
            sheet('Cowl spine',lambda u,v:self.sk(j,1.557+1.345*u,1.237+v*(pi/2-1.237)),'china','engine',None,19,9)
            k='bonnet_'+tag
            q=hood(0,1,.027)
            joint(k,q,q-hood(1,1,.027),rad(99*j),'engine_access','engine')
            panel=quad(hood,.006,.988,.009,.968)
            sheet('Engine cover',panel,'china','engine',k,18,26)
            sill(panel,'Cowl seal','engine',k)
            for t in (.13,.86):
                a=hood(t,1,.027)
                rod('Cowl pin',a-F*.067,a+F*.067,.011,'silver','engine')
                rod('Cowl ear',a,panel(t,.931),.008,'steel','engine',k)
                rod('Latch',panel(t,.048,.007),panel(t+.058,.048,.007),.009,'satin','engine',k)
            for i in range(6):
                s=1.814+i*.054
                rod('Louvre',self.sk(j,s,-.765,.005),self.sk(j,s+.021,-.421,.005),.014,'jet','engine')
            self.flash(j,1.597,2.89)
        def scoop(s,z,w,h):
            return [p(s,w*cos(t),z+h*math.copysign(abs(sin(t))**.715,sin(t))) for t in span(0,tau,36)[:-1]]
        strip('Belly inlet',[scoop(*t) for t in [(1.729,1.432,.282,.097),(1.09,1.388,.358,.196),
            (.721,1.42,.344,.151),(.681,1.419,.314,.132),(.693,1.419,.299,.119)]],'satin','engine',None,True)
        strip('Collector',[scoop(.691,1.419,.299,.119),scoop(1.051,1.417,.268,.104)],'jet','engine',None,True,True)
        self.anchor['engine']=p(1.34,-.513,1.82)
    def nosegear(self):
        p=self.p
        self.nosewell(1.766,3.441,.192,1.051,1.575)
        a=p(1.973,0,1.31)
        b=p(2.067,0,.205)
        joint('leg_N',a,Y,rad(85),'gear','gear',motion=[(0,0),(.041,0),(.719,1),(1,1)])
        rod('Trunnion',a-.241*Y,a+.241*Y,.033,'silvergrey','gear')
        def point(f):return a.lerp(b,f)
        k='leg_N'
        rod('Cylinder',a,point(.413),.049,'china','gear',k)
        rod('Seal',point(.393),point(.437),.058,'alloy','gear',k)
        rod('Ram',point(.422),point(.722),.032,'mirror','gear',k)
        rail('Torque link',[point(.441),point(.538)-.104*F,point(.652)],.014,'china','gear',k)
        joint('fork',a,b-a,rad(17),'steer','gear',k)
        rod('Kingpin',point(.698),point(.758),.038,'china','gear','fork')
        for j in [-1,1]:
            rail('Wheel fork',[point(.762),point(.779)+.099*j*Y+.034*F,
                point(.892)+.116*j*Y+.056*F,b+.109*j*Y],.019,'china','gear','fork')
            rod('Axle spindle',b+.077*j*Y,b+.137*j*Y,.023,'silvergrey','gear','fork')
        self.wheel('wheel_N',b,.205,.139,self.cycles,'fork')

    def flash(self,j,a,b,k=None):
        # The narrow lower stripes split, cross and taper under the wing.
        for lo,hi,z,w,col in [(1.66,8.177,lambda x:1.421+.048*sin(.68*(x-2.59)),.031,'indigo'),
                  (3.345,9.09,lambda x:1.549-.013*(x-5.642)**2,.041,'ruby'),
                  (5.103,10.85,lambda x:1.671+.044*(x-5.1),.033,'satin'),
                  (6.144,11.965,lambda x:1.708-.052*(x-6.144)+.021*(x-6.144)**2,.057,'indigo'),
                  (8.161,12.986,lambda x:1.756+.041*(x-8.07)**2,.105,'ruby')]:
            l=max(a,lo)
            r=min(b,hi)
            if r<=l:continue
            def sweep(u,v):
                x=l+(r-l)*u
                h=z(x)+w*(v*2-1)*sin(pi*.885*(x-lo)/(hi-lo))
                return self.sk(j,x,self.vert(x,h),.008 if col=='ruby' else .005)
            sheet('Pinstripe',sweep,col,'fuselage',k,12,1)
    def windscreen(self):
        p=self.p
        for j,tag in SIDES:
            for a,b in [(2.902,3.441),(3.441,4.546)]:
                def under(u,v):
                    s=a+(b-a)*u
                    t=-pi/2 if a>3.4 else self.vert(s,self.belly(s,.192))
                    return self.sk(j,s,t+(self.vert(s,1.931)-t)*v)
                sheet('Keel',under,'china','fuselage',None,12,19)
            def upper(u,v,o=0,side=False):
                mid=3.562+.491*sin(1.552*v)
                x=mid-.007+(4.553-mid)*u if side else 2.902+(mid-2.902)*u
                t=self.vert(x,1.931)
                return self.sk(j,x,t+(pi/2-t)*v,o)
            def rear(u,v,o=0):return upper(u,v,o,True)
            def front(u,v,o=0):return upper(u,v**2.67,o)
            glazed('Windscreen',front,[(.869,.524),(.916,.771),(.723,.992),(.051,.99)],
                'china',r=.154,edge_steps=11)
            glazed('Side light',quad(rear,0,1,0,.614),[(.027,.134),(.866,.213),(.909,.511),(.055,.793)],
                'china',r=.305,edge_steps=11,rings=11)
            sheet('Roof',quad(rear,0,1,.614,1),'china','fuselage',None,16,16)
            self.flash(j,2.902,4.545)
            def badge(u,v):
                s=3.942+.496*(u if j>0 else 1-u)+.043*v
                return self.sk(j,s,self.vert(s,1.817+.083*v),.008)
            self.mark('DENALI',badge,'indigo')
            rail('Summits',[badge(u,v) for u,v in [(0,1.46),(.75,1.52),(.81,2.08),(.855,1.52),(.923,2.63),(1,1.52)]],
                .005,'indigo','fuselage')
        self.anchor.update(windshield=p(3.426,-.574,2.479),cockpit=p(3.916,-.87,2.201))
        self.club(1.309,[(3.986,1),(5.75,-1),(6.964,1),(8.016,1)],.422,.231,3.538,(3.831,9.412),single_lever=True)
        for j,tag in SIDES:
            squash('Walnut table',p(6.325,j*.643,1.843),.29,.212,.014,'suede')
            for x in (6.245,6.418):
                rod('Cup holder',p(x,.792*j,1.85),p(x,.792*j,1.859),.042,'indigo','cockpit')
    def stairs(self,f):
        k='airstair'
        a=self.p(4.924,.766,1.197)
        joint(k,a,F,-rad(143),'cabin_doors','fuselage')
        sheet('Door skin',f,'china','fuselage',k,9,28)
        sheet('Door liner',lambda u,v:f(u,v,-.034),'slate','fuselage',k,8,24)
        v=f(.508,.174,.016)
        rod('Latch',v+F*.08,v-F*.08,.013,'satin','fuselage',k)
        for j in (-1,1):
            pin=a+F*.268*j
            rod('Hatch pin',pin-.056*F,pin+.056*F,.014,'silvergrey','fuselage')
            rod('Mount',pin-.047*F,pin-.047*F+.049*U-.265*Y,.014,'steel','fuselage')
            rod('Hatch lug',pin,f(.5-j*.367,.016),.013,'alloy','fuselage',k)
            rail('Beam',[f(.5+j*.359,t,-.073) for t in span(.055,.934,13)],.017,'satin','fuselage',k)
        ax=Matrix.Rotation(rad(143),3,F)
        for t in [.153,.386,.611,.836]:
            q=f(.5,t,-.128)
            pad('Tread',q,F,ax@Y,ax@U,.217,.103,.015,'carbon','fuselage',k)
            for j in (-1,1):
                rod('Strap',q-j*F*.218,f(.5+j*.351,t,-.027),.014,'silvergrey','fuselage',k)
            for h in (-.063,-.032,0,.032,.063):
                v=q+ax@(Y*h+U*.015)
                rod('Nosing',v-F*.198,v+F*.198,.003,'alloy','fuselage',k)
        # Forward folding grab rail moves parallel to its feet.
        base=a+.291*F-.244*Y+.146*U
        for i in (0,1):
            k1='hand'+str(i)
            u=base+.67*i*U
            joint(k1,u,F,rad(52),'cabin_doors','fuselage',k,motion=[(0,0),(.686,0),(1,1)])
            rod('Rail pin',u-.016*F,u+.034*F,.01,'alloy','fuselage',k)
            rod('Rail foot',u+.026*F,f(.06,.089+.475*i,-.035),.012,'silvergrey','fuselage',k)
            rod('Folding rail',u,u+.438*U,.012,'satin','fuselage',k1)
            rod('Grip pin',u+.438*U,u+.438*U-.047*F,.01,'silver','fuselage',k1)
        joint('rail_cap',base+.438*U,F,-rad(52),'cabin_doors','fuselage','hand0',
             motion=[(0,0),(.686,0),(1,1)])
        rod('Handgrip',base+.438*U-.041*F,base+1.179*U-.041*F,.013,'alloy','fuselage','rail_cap')
    def stays(self,f,pin,a,b):
        # Derive angle and extension from both eyes at each door angle.
        for idx,sign in enumerate([1,-1]):
            u=.054 if idx==0 else .946
            v=f(u,.294,-.114)
            q=self.p(.5*(a+b)-sign*.498, .744,2.508)
            q.x=v.x
            fix='stay_'+str(idx)
            ram='piston_'+str(idx)
            direction=(v-q).normalized()
            def path(t):
                w=pin+Matrix.Rotation(rad(105*t),3,F)@(v-pin)-q
                return math.atan2(direction.cross(w).x,direction.dot(w)),w.length-(v-q).length
            ang,dist=path(1)
            times=span(0,1,48)
            joint(fix,q,F,ang,'cargo_aft','fuselage',motion=[(t,path(t)[0]/ang) for t in times])
            rod('Gas tube',q,q+.675*direction,.019,'graphite','fuselage',fix)
            rod('Gland',q+.632*direction,q+.679*direction,.02,'alloy','fuselage',fix)
            rod('Body pivot',q+sign*.168*F,q-sign*.031*F,.012,'slate','fuselage')
            slide(ram,'cargo_aft','fuselage',direction*dist,fix,[(t,path(t)[1]/dist) for t in times])
            rod('Gas piston',v-.701*direction,v,.009,'mirror','fuselage',ram)
            rod('Hatch pivot',v+.031*F,v-.031*F,.013,'slate','fuselage','freight')
            rod('Hatch foot',f(u,.294,-.013)-.023*F,v-.023*F,.01,'steel','fuselage','freight')
    def cabin(self):
        p=self.p
        for j,tag in SIDES:
            bays=[(4.546,5.293,'airstair' if j>0 else '',0),
                  (5.293,5.988,'',5.622),(5.988,6.609,'exit' if j<0 else '',6.294),
                  (6.609,7.543,'',6.939),(7.543,8.893,'freight' if j>0 else '',8.012)]
            for a,b,k,win in bays:
                key=k or None
                lo,hi={'airstair':(1.267,2.77),'exit':(1.894,2.556),'freight':(1.262,2.761)}.get(k,(1.849,2.584))
                def keel(u,v):
                    x=a+(b-a)*u
                    return self.sk(j,x,v*(pi/2+self.vert(x,lo))-pi/2)
                def top(u,v):
                    x=a+(b-a)*u
                    return self.sk(j,x,pi/2-v*(pi/2-self.vert(x,hi)))
                sheet('Keel',keel,'china','fuselage',None,6,21)
                sheet('Roof',top,'china','fuselage',None,6,16)
                f=self.wall(j,a,b,lo,hi)
                if k:
                    sill(f,'Jamb','fuselage',None)
                    f=self.wall(j,a+.015,b-.015,lo+.014,hi-.016)
                if k=='airstair':self.stairs(f)
                if k=='freight':
                    o=p(8.218,.799,2.816)
                    joint(k,o,F,rad(105),'cargo_aft','fuselage')
                    for t in [.168,.832]:
                        q=p(a+t*(b-a),o.y,o.z)
                        rod('Hatch pin',q-F*.091,q+F*.091,.012,'alloy','fuselage')
                        rod('Hatch lug',q,f(t,.976,-.012),.014,'satin','fuselage',k)
                        rod('Mount',q+.068*F,q+.068*F-.265*Y,.014,'steel','fuselage')
                    q=f(.464,.179,.019)
                    rod('Hatch handle',q,q+.132*U,.02,'indigo','fuselage',k)
                    sheet('Door lining',lambda u,v:f(u,v*.468,-.028),'suede','fuselage',k)
                    self.stays(f,o,a,b)
                if k=='exit':
                    slide('exit','service_door','fuselage',Y*.197)
                    rail('Release',[f(t,.929,.012) for t in (.26,.74)],.013,'ruby','fuselage',k)
                if k:sill(f,'Door seal','fuselage',k)
                if win:
                    x=(win-a)/(b-a)
                    w=.202/(b-a)
                    l=(1.979-lo)/(hi-lo)
                    h=(2.432-lo)/(hi-lo)
                    glazed('Cabin light',f,[(x-w,l),(x+w,l),(x+w,h),(x-w,h)],'china','fuselage',key,
                            r=.476,edge_steps=5,rings=6)
                elif not k:sheet('Sidewall',f,'china')
                if not k or k=='exit':
                    self.flash(j,a,b)
                    sheet('Liner',lambda u,v:self.wall(j,a,b,1.321,1.83)(u,v,-.027),'cream','fuselage',None,6,6)
                else:self.flash(j,a+.021,b-.021,k)
            # Split the skins at the actual livery curves so that their
            # boundaries meet even at the rounded dorsal fillet.
            def cuts(s):
                lo=self.dims(s)[1]
                top=self.dims(s)[2]
                x=(s-8.893)/(13.729-8.893)
                lower=1.616+.153*x+.999*x*x
                ink=lower+.101-.048*x**3
                red=ink+.022+.052*x-.046*x**4
                redtop=red+.079+.13*x-.117*x**5
                navy=redtop+.038+.092*x-.105*x**4
                spine=navy+.033+.841*(x/.575)**2
                raw=[lower,ink,red,redtop,navy,spine]
                vals=[]
                for i,z in enumerate(raw):
                    val=(z-lo)/(top-lo)
                    # Soft squeeze where the pressure shell ends.
                    val=max(.001,min(.999,val))
                    if i<5:val=min(val,.999-(5-i)*.014)
                    vals.append(math.asin(2*val-1))
                return [-pi/2]+vals+[pi/2]
            stations=span(8.893,13.351,55)[:-1]+span(13.351,13.729,17)
            stack=[cuts(s) for s in stations]
            for i,(colour,n) in enumerate([('china',14),('indigo',2),('china',2),('ruby',3),
                         ('china',2),('indigo',14),('china',12)]):
                strip('Tail cone',[[self.sk(j,s,t) for t in span(v[i],v[i+1],n)] for s,v in zip(stations,stack)],
                      colour,'fuselage')
        self.bulk(9.343,'cream')
        self.bulk(13.725,'indigo')
        for s in (4.765,6.612,8.017):
            oval('Static antenna',p(s,0,3.022),(.122,.074,.067),'china','fuselage')
        foil('VHF',[(p(7.339,0,3.019),.206),(p(7.577,0,3.267),.081)],-F,Y,'china','fuselage')
        for s in (8.114,9.825):
            z=self.dims(s)[1]
            foil('VHF',[(p(s,0,z+.043),.155),(p(s+.102,0,z-.144),.077)],-F,Y,'china','fuselage')
        self.anchor['fuselage']=p(7.31,-.941,2.287)
    r=.315
    @lru_cache(maxsize=8192)
    def section_at(self,y):
        # N222NT: tapered planform with almost straight inboard leading edge.
        u=max(0,(y-.91)/6.96)
        return (5.331+.18*u,2.49-1.481*u,
                1.138+.083*y,.169-.059*u,.022-.012*u,rad(1.82-2.88*u))
    def cut(self,y):
        return 7.309-.104*y-.084*max(0,y-2.92)
    def main(self,j,tag):
        p=self.p
        a=p(6.193,j*2.473,1.317)
        o=p(6.584,j*2.473,self.r)
        k='leg_'+tag
        joint(k,a,F,-j*rad(83.5),'gear','gear')
        t=Matrix.Rotation(-j*rad(83.5),3,F)
        ctr=a+t@(o-a)
        rod('Trunnion',a-.194*F,a+.194*F,.037,'alloy','gear')
        q=p(6.152,j*2.307,.469)
        sleeve=o-.206*j*Y
        rod('Upper link',a,q,.051,'china','gear',k,22)
        rod('Ankle pin',q-.056*Y,q+.056*Y,.042,'alloy','gear',k)
        rail('Trailing link',[q,q-.182*F-.077*U,sleeve],.039,'china','gear',k)
        rod('Stub axle',sleeve+j*.094*Y,sleeve-j*.036*Y,.027,'steel','gear',k)
        u=a-.148*F-.113*Y*j-.098*U
        rod('Fork brace',a+.077*F,u-.134*U,.042,'china','gear',k)
        rod('Cylinder',u,u.lerp(sleeve,.544),.045,'china','gear',k,24)
        rod('Seal',u.lerp(sleeve,.523),u.lerp(sleeve,.579),.048,'alloy','gear',k,20)
        rod('Ram',u.lerp(sleeve,.56),sleeve,.029,'mirror','gear',k)
        rail('Brake hose',[a+F*.053-.064*U,q+.067*F,q-.058*U,sleeve-.052*U],.009,'jet','gear',k)
        self.wheel('wheel_'+tag,o,self.r,.211,self.cycles,k)
        # The wheel has an open recess. Return the lower wing skin around
        # the tyre and split it from the trapezoidal cover on the strut.
        def skin(x,y,z=0):return self.section(y,x,j,-1,z)
        def roof(x,y):return self.section(y,x,j,1,-.009)
        def outer(x):return 2.636
        def inner(x):
            return abs(ctr.y)-math.sqrt(max(0,.348**2-(x-6.584)**2))
        xs=span(5.919,6.236,11)[:-1]+[6.584-.348*cos(w) for w in span(0,pi,51)]
        ys=span(0,2.92,19)
        self.panel_strip('Forward spar',j,ys,lambda y:self.section_at(y)[0],5.919,'china',n=23)
        self.panel_strip('Rear spar',j,ys,6.932,lambda y:max(6.934,self.cut(y)-.008),'china',n=8)
        strip('Wing crown',[[self.section(y,x,j,1) for x in span(5.919,6.932,14)] for y in ys],'china','wing')
        for fn,end in [(inner,0),(outer,2.92)]:
            strip('Belly',[[skin(x,y) for y in span(fn(x),end,8)] for x in xs],'china','wing')
            strip('Bay wall',[[skin(x,fn(x)),roof(x,fn(x))] for x in xs],'slate','gear')
        for x in (5.919,6.932):
            strip('Bay wall',[[skin(x,y),roof(x,y)] for y in span(inner(x),outer(x),18)],'alloy','gear')
        strip('Bay roof',[[roof(x,y) for y in span(inner(x),outer(x),8)] for x in xs],'indigo','gear')
        def curve(x):return abs(ctr.y)+math.sqrt(max(0,.353**2-(x-6.584)**2))
        def start(y):return 6.034-.089*(y-1.47)
        def end(y):return 6.384+.202*(y-1.47)
        def lip(x):return curve(x)+.037
        strip('Skin return',[[skin(x,y) for y in span(lip(x),outer(x),16)] for x in
                   [6.681]+[x for x in xs if x>6.681]],'china','wing')
        strip('Skin return',[[skin(x,y) for x in span(5.919,start(y)-.014,4)]
              for y in span(abs(ctr.y),2.604,15)],'china','wing')
        strip('Skin return',[[skin(x,y) for x in span(end(y)+.061,6.681,8)]
              for y in span(abs(ctr.y)+.404,2.604,14)],'china','wing')
        def cuff(x,y,h=0):return a+t.transposed()@(skin(x,y,h)-a)
        def panel(y):
            return [cuff(x,y,h-.014*max(0,(y-2.24)/.35)) for h in (-.005,.007) for
                 x in span(start(y),end(y),12)[::1 if h<0 else -1]]
        strip('Shin fairing',[panel(y) for y in span(abs(ctr.y)+.387,2.56,19)],'china','gear',k,True,True)
        def narrow(x):
            return [cuff(x,y,h) for h in (-.005,.007) for y in
                    span(lip(x),abs(ctr.y)+.386,11)[::1 if h<0 else -1]]
        strip('Shin fairing',[narrow(x) for x in span(6.04,6.329,18)],'china','gear',k,True,True)
        for z in (.216,.553):
            rod('Panel leg',a.lerp(q,z),cuff(6.197,2.479-z*.82),.016,'steel','gear',k)
        if j==1:self.anchor['gear']=o

    def wing(self):
        p=self.p
        for j,tag in SIDES:
            self.main(j,tag)
            def le(y):return self.section_at(y)[0]
            def te(y):return sum(self.section_at(y)[:2])
            self.panel_strip('Outer wing',j,span(2.92,7.87,17),le,lambda y:self.cut(y)-.008,'china',n=31)
            self.panel_strip('Wing root',j,span(0,1.01,6),lambda y:self.cut(y)-.008,te,'china',n=12)
            self.panel_strip('Wing tip',j,span(7.745,7.87,3),lambda y:self.cut(y)-.008,te,'indigo',n=11)
            # Black leading-edge protection and a short guard ahead of the outboard light.
            for face in (-1,1):
                def boot(u,v):
                    y=.863+7.001*u
                    return self.section(y,le(y)+v*(.226-.109*u),j,face,.004*face)
                sheet('Deice',boot,'indigo','wing',None,25,9)
            def station(y):return self.section(y,self.cut(y)+.028,j,0)
            a,b=1.033,5.717
            ax=(station(b)-station(a)).normalized()*j
            key='flap_'+tag
            delta=-.193*F-.087*U
            joint(key,station(a),ax,-rad(38),'flaps','wing')
            d.RIG[key]['travel']=delta
            self.panel_strip('Flap',j,span(a,b,16),lambda y:self.cut(y)+.012,te,'china',key,n=19)
            for y in [1.165,3.477,5.409]:
                q=station(y)-.161*U
                def section(s):
                    r=.061*math.sqrt(max(.005,1-((s+.111)/.333)**2))
                    return [q-s*F+.102*U*max(0,-s)+r*(Y*.78*cos(t)+U*sin(t)) for t in span(0,tau,18)[:-1]]
                strip('Track forward',[section(t) for t in span(-.244 if y<2 else -.441,-.035,13)],
                     'china','wing',None,True,True)
                strip('Track aft',[section(t) for t in span(.03,.221,11)],'satin','wing',key,True,True)
                rod('Bracket',q+.114*F,q+.138*F+.132*U,.021,'silvergrey','wing')
                rod('Follower',q-.068*F,q-.091*F+.172*U,.017,'steel','wing',key)
                pin=q-.012*F
                def way(t):
                    return station(a)+Matrix.Rotation(-rad(38*t),3,ax)@(pin-station(a))+t*delta
                for side in (-1,1):
                    rail('Runner',[way(t)+side*.072*Y for t in span(-.201,1.216,10)],.008,'alloy','wing')
                    rod('Flap arm',q+.136*F,way(-.201)+side*.072*Y,.012,'alloy','wing')
                rod('Roller',pin-.059*Y,pin+.059*Y,.011,'slate','wing',key)
            def pt(y):return self.section(y,self.cut(y),j,0)
            a,b=5.753,7.709
            k='aileron_'+tag
            axle=(pt(b)-pt(a))*j
            joint(k,pt(a),axle,j*rad(24),'ailerons','wing',
                motion=[(-1,-.625 if j>0 else -1),(0,0),(1,1 if j>0 else .625)])
            for y in (5.84,7.531):control_bearing(pt(y),axle,F,k,'wing')
            def edge(y):return te(y)-.081
            for lo,hi,tab in [(a,5.985,0),(5.985,6.671,j>0),(6.671,b,0)]:
                self.panel_strip('Aileron',j,span(lo,hi,8),lambda y:self.cut(y)+.023,edge if tab else te,'china',k,n=13)
            if j==1:
                def tip(y):return self.section(y,edge(y)+.006,j,0)
                v=tip(6.65)-tip(6.003)
                joint('roll_tab',tip(6.003),v,rad(12),'roll_trim','wing',k)
                self.panel_strip('Trim tab',j,span(6.001,6.655,8),lambda y:edge(y)+.013,te,'satin','roll_tab',n=8)
                for y in (6.079,6.582):control_bearing(tip(y),v,F,'roll_tab','wing',k,.003)
            # N222NT and N220BT both show a curved swept fence, with the
            # weather radar blister on the right leading edge, below it.
            def tip(t,u,face):
                y=7.867+.394*sin(1.473*t)
                x=5.51+.72*t+.157*t*t
                ch=1.009-.481*t-.327*t*t
                h=1.791+.792*t**2
                w=d.naca(u,.111)*ch*face
                return p(x+ch*u,j*(y-w*sin(1.416*t)),h+w*cos(1.416*t))
            strip('Winglet',[[tip(t,.5-.5*cos(v),1 if v<pi else -1)
                       for v in span(0,tau,41)[:-1]] for t in span(0,1,26)],'indigo','wingtip',None,True,True)
            oval('Position light',tip(.732,.272,0),(.061,.018,.023),'red' if j==1 else 'green','wingtip')
            if j<0:oval('Radar pod',p(5.531,-7.74,1.768),(.381,.174,.172),'indigo','wingtip')
        self.anchor.update(wing=p(6.215,-3.845,1.551),wingtip=p(6.041,-8.109,2.066))

    def tail(self):
        p=self.p
        # Dorsal fillet and cutout above the curved rear fuselage.
        def fore(h):
            return c.profile([(2.928,9.493),(3.032,10.019),(3.14,10.832),
                              (3.346,11.331),(4.254,12.267),(4.531,12.58)],h)[0]
        def shaft(h):return 12.683+.911*(h-3.015)
        def edge(h):return 13.679+.807*(h-3.015)
        def side(h,u,j,o=0):
            c0=shaft(h)-fore(h)-.015
            return p(fore(h)+u*c0,j*(min(.163,c0*d.naca(u,.146))+.003+o),h)
        strip('Fin',[[side(h,.5-.5*cos(a),1 if a<pi else -1) for a in span(0,tau,47)[:-1]]
                  for h in span(2.928,4.507,31)],'indigo','vstab',None,True,True)
        for j,tag in SIDES:
            # N222NT experimental registration, slanted with the dorsal fillet.
            def badge(u,v):
                z=3.341+.263*v
                s=11.71+(u if j>0 else 1-u)*1.19+.27*v
                return side(z,(s-fore(z))/(shaft(z)-fore(z)-.015),j,.007)
            self.mark('N222NT',badge,'china','vstab')
            sheet('Pinstripe',lambda u,v:side(3.031+1.364*u,.15+.017*v,j,.006),'satin','vstab',None,29,3)
            sheet('Boot',lambda u,v:side(3.167+1.24*u,.001+.076*v,j,.004),'carbon','vstab',None,27,4)
        # The trailing edge and inset tab have their own swept axes.
        axis=U-F*.911
        joint('rudder',p(shaft(3.015),0,3.015),axis,rad(27),'rudder','vstab')
        for start,stop,tab in [(3.022,3.38,0),(3.38,4.026,.118),(4.026,4.339,0)]:
            def section(h):
                chord=edge(h)-tab-shaft(h)-.018
                return p(shaft(h)+.018+chord/4,0,h),chord
            def rudder_row(h):
                q,chord=section(h)
                relief=.117*max(0,(h-4.026)/.313)
                def at(t):
                    u=.5-.5*cos(t)
                    return q-F*chord*(u-.25)+Y*(1 if t<pi else -1)*chord*d.naca(u,.123)-U*relief*u*u
                return [at(t) for t in span(0,tau,35)[:-1]]
            strip('Rudder',[rudder_row(h) for h in span(start,stop,12)],'indigo','vstab','rudder',True,True)
        for h in (3.146,4.257):
            control_bearing(p(shaft(h),0,h),axis,F,'rudder','vstab',r=.006)
        axis=U-F*.807
        def yaw(h):return p(edge(h)-.111,0,h)
        joint('ruddertrim',yaw(3.393),axis,rad(14),'yaw_trim','vstab','rudder')
        foil('Yaw trim',[(yaw(h)-.034*F,.102) for h in [3.396,4.01]],-F,Y,'graphite','vstab','ruddertrim')
        for h in (3.443,3.94):
            control_bearing(yaw(h),axis,F,'ruddertrim','vstab','rudder',.003)
        oval('Crown fairing',p(13.576,0,4.512),(1.284,.155,.138),'indigo','vstab')
        oval('Beacon',p(12.511,0,4.58),(.071,.059,.037),'red','vstab')
        joint('elevator',p(13.961,0,4.514),Y,rad(23),'elevators','hstab',
                       motion=[(-1,-.707),(0,0),(1,1)])
        for j,tag in SIDES:
            def leading(y):
                return 12.442+.262*y+.139*(max(0,y-2.264)/.431)**2
            def row(y):
                chord=13.945-leading(y)
                return p(leading(y)+chord*.25,j*y,4.514),chord
            foil('Stabilizer',[row(y) for y in span(0,2.695,22)],-F,U,'china','hstab',tc=.127)
            rail('Boot',[p(leading(y),j*y,4.514) for y in span(.163,2.68,25)],.014,'indigo','hstab')
            def trailing(y):return 14.541-.195*(y/2.695)**2
            for a,b,tab in [(.192,.667,0),(.667,1.663,.124),(1.663,2.686,0)]:
                def tail(y):
                    chord=trailing(y)-tab-13.982
                    return p(13.982+.25*chord,y*j,4.514),chord
                foil('Elevator',[tail(y) for y in span(a,b,9)],-F,U,'china','hstab','elevator')
            for y in (.352,2.413):control_bearing(p(13.961,y*j,4.514),Y,F,'elevator','hstab',r=.006)
            def pin(y):return p(trailing(y)-.116,y*j,4.514)
            ax=(pin(1.649)-pin(.681))*j
            k='tab_'+tag
            joint(k,pin(.681),ax,rad(15),'trim','hstab','elevator')
            foil('Pitch tab',[(pin(y)-.037*F,.103) for y in span(.681,1.649,8)],-F,U,'satin','hstab',k)
            for y in (.746,1.57):control_bearing(pin(y),ax,F,k,'hstab','elevator',.003)
        self.anchor.update(vstab=p(12.472,-.159,3.563),hstab=p(13.419,-1.818,4.563))

def build(stage):
    g=Denali(stage)
    g.paint()
    g.catalyst()
    g.nosegear()
    g.windscreen()
    g.cabin()
    g.wing()
    g.tail()
    g.finish_aircraft('denali','Beechcraft Denali / Model 220',fixed=False,clock=turbine_track,
              takeoffFlaps=15/38,betaProp=True,propellerBlades=5)
