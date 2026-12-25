"""Pilatus PC-24: HB-VSA. Pilatus factsheet plan/side/front datums (m).
Wings, fairings, systems and gear envelopes estimated from public sections.
"""
from bizjet_parts import *

class PC24(Jet):
    L,span,H=16.80,17,5.30
    area=30.91
    r=.297
    wheels=5
    body=[(.001,.018,1.537,1.587,2),(.077,.112,1.483,1.651,2),
          (.317,.242,1.417,1.795,2),(.564,.338,1.376,1.918,2.08),
          (1.015,.479,1.334,2.091,2.131),(1.485,.612,1.303,2.262,2.155),
          (1.774,.674,1.297,2.371,2.166),(2.18,.756,1.296,2.562,2.168),
          (2.693,.852,1.296,2.838,2.167),(3.132,.918,1.295,3.009,2.136),
          (3.641,.946,1.293,3.076,2.117),(4.389,.951,1.292,3.079,2.123),
          (8.419,.951,1.292,3.079,2.123),(9.761,.928,1.327,3.078,2.126),
          (10.545,.867,1.408,3.076,2.132),(11.198,.763,1.538,3.081,2.137),
          (12.162,.602,1.761,3.057,2.143),(13.302,.462,1.952,3.027,2.081),
          (14.34,.293,2.219,2.922,2.038),(14.99,.186,2.404,2.797,2.02),
          (15.207,.075,2.552,2.747,2)]
    def paint(self):
        self.base_paint(lake=(.006,.257,.748),canton=(.003,.017,.079),
              night=(.002,.006,.023),frost=(.817,.898,.959))
    def flight_deck(self,s,z):
        self.display_well(s,z+.754,[(v,0,.146,.104) for v in (-.354,0,.354)])
        self.garmin(s+.126,0,z+.521,.137,.102)
    def radome(self):
        for j,tag in SIDES:
            def t0(s):
                return self.vert(s,self.belly(s,.169)) if .479<=s<=2.065 else -pi/2
            for a,b in ((.001,.479),(.479,1.695),(1.695,2.065),(2.065,3.809)):
                l=t0 if .479<=a<2.065 else -pi/2
                end=(pi/2 if b<=1.695 else lambda s:self.vert(s,self.dims(1.695)[2]))
                self.section_band(j,a,b,l,end,'lake',12,24)
            rail('Radome seam',[self.sk(j,.499,t,.001) for t in span(t0(.499),pi/2,30)],.0038,'canton','fuselage')
            # Construct the four transparencies in waterlines. The front
            # panes meet at a straight, narrow mullion, not a V-shaped sill.
            @lru_cache(maxsize=2000)
            def line(v):
                xc=1.695+.988*v
                h=self.dims(xc)[2]
                return xc,2.399+.565*v,h
            def front(u,v,o=0):
                xc,seam,h=line(v)
                s=xc+(seam-xc)*u**2
                return self.sk(j,s,self.vert(s,h),o)
            def side(u,v,o=0):
                xc,seam,h=line(v)
                s=seam-.002+(3.809-seam)*u
                return self.sk(j,s,self.vert(s,h),o)
            glazed('Windscreen',front,[(.049,.054),(.949,.057),(.904,.919),(.052,.953)],
                     'night',r=.067,edge_steps=11,border_steps=5)
            glazed('Side light',side,[(.045,.061),(.712,.081),(.676,.723),(.057,.889)],
                     'lake',r=.11,edge_steps=10,rings=9)
            self.section_band(j,2.683,3.809,lambda s:self.vert(s,line(1)[2]),pi/2,'lake',20,12)
            for x,h in [(1.697,1.514),(2.149,1.926),(1.974,1.713)]:
                q=self.sk(j,x,self.vert(x,h),.008)
                rod('Probe',q,q+j*.059*Y,.014,'chrome','cockpit')
                rod('Pitot head',q+j*.059*Y,q+j*.059*Y+.144*F,.008,'chrome','cockpit')
            def badge(u,v):return self.sk(j,2.319+.842*(u if j>0 else 1-u),self.vert(2.719,2.13+.089*v),.007)
            self.mark('PILATUS',badge,'canton')
            for s,w in ((.764,.101),(1.983,.078)):
                lamp=self.sk(j,s,self.vert(s,1.769),.004)
                nut(lamp,j*Y,.022,'silvergrey','fuselage')
        self.bulk(.002,'lake')

        self.anchor.update(cockpit=self.p(3.169,-.761,2.292),windshield=self.p(2.475,-.507,2.542))
    def nosegear(self):
        p=self.p
        start,split,end=.479,1.482,2.065
        a=p(1.902,0,1.389)
        b=p(1.673,0,.221)
        w=.169
        h=1.283
        def z(s):return h+.082*max(0,(split-s))
        def roof(s,t):
            return p(s,t,min(1.908,self.dims(s)[2]-.006-.124*(t/w)**2))
        for j,tag in SIDES:
            xs=span(start,end,29)
            strip('Nose well',[[p(x,j*w,self.belly(x,w)),p(x,j*w,z(x)),roof(x,j*w)] for x in xs],
                  'gunmetal','gear')
            pin=p(start,j*.163,z(start)+.005)
            k='nose_leaf_'+tag
            axis=p(split,j*.163,z(split)+.005)-pin
            joint(k,pin,-axis,rad(j*87),'gear','gear',motion=[(0,0),(.147,1),(.846,1),(1,0)])
            def leaf(s,t,dz=0):
                return p(s,j*t,z(s)+dz)
            strip('Forward door',[[leaf(s,v,o) for v,o in ((.002,0),(.155,.002),(.155,.009),(.002,.007))]
                 for s in span(start+.01,split-.009,18)],'lake','gear',k,True,True)
            if j==1:
                strip('Door lip',[[leaf(s,v,dz) for v,dz in ((.014,.008),(.002,.011),(-.009,.011))]
                      for s in (start+.011,split-.009)],'canton','gear',k)
            for x in (.109,.902):
                q=pin+x*axis
                rod('Door pin',q-axis*.041,q+axis*.041,.006,'silver','gear')
                rod('Door tang',q,leaf(start+x*(split-start),.141,.005),.005,'silver','gear',k)
        strip('Well roof',[[roof(s,y) for y in span(-w,w,14)] for s in xs],'carbon','gear')
        for x in (start,end):
            strip('Well end',[[p(x,y,z(x)),roof(x,y)] for y in span(-w,w,14)],'slate','gear')
        joint('aft_nose',p(end,0,h-.007),Y,rad(112),'gear','gear',motion=[(0,1),(.493,1),(.902,0),(1,0)])
        strip('Follow up door',[[p(x,y,h+o) for y,o in ((-.161,0),(-.161,.013),(.161,.013),(.161,0))]
            for x in (split+.006,end-.012)],'lake','gear','aft_nose',True,True)
        k='leg_N'
        joint(k,a,Y,rad(-89),'gear','gear',motion=[(0,0),(.16,0),(.819,1),(1,1)])
        rod('Trunnion',a-Y*.205,a+Y*.205,.036,'slate','gear')
        def point(t):return a.lerp(b,t)
        rod('Cylinder',a,point(.451),.046,'white','gear',k)
        rod('Seal',point(.405),point(.453),.057,'steel','gear',k)
        rod('Ram',point(.432),point(.704),.033,'chrome','gear',k)
        joint('fork',a,b-a,rad(16),'steer','gear',k)
        rod('Kingpin',point(.679),point(.751),.044,'white','gear','fork')
        rail('Torque links',[point(.417),point(.529)-.123*F,point(.64)],.012,'alloy','gear',k)
        for j,tag in SIDES:
            rail('Wheel fork',[point(.735),point(.776)+j*.122*Y,point(.841)+j*.119*Y+.018*F,
                 b+j*.122*Y],.019,'white','gear','fork')
            rod('Axle spindle',b+.082*j*Y,b+.129*j*Y,.021,'silvergrey','gear','fork')
        self.wheel('wheel_N',b,.221,.155,self.cycles,'fork')
    def livery(self,j,a,b,k=None):
        # Route the lightning stripe under the exit sill on both sides.
        for x0,x1,low,high,col,o in [
            (1.284,5.84,lambda s:1.317+.126*(s-1.26),lambda s:1.374+.132*(s-1.26),'canton',.007),
            (1.284,13.257,lambda s:1.317+.064*(s-1.284),lambda s:1.318+.119*(s-1.284)-.0008*(s-1.284)**2,'frost',.009),
            (3.10,6.23,lambda s:1.383+.161*(s-3.22),lambda s:1.424+.161*(s-3.22),'canton',.014),
            (6.041,12.83,lambda s:1.637+.042*(s-6.04)+.341*min(1,2*(s-6.04))**.824,
                lambda s:1.645+.042*(s-6.04)+.411*min(1,2*(s-6.04))**.832,'canton',.014)]:
            a1=max(x0,a)
            b1=min(x1,b)
            if a1>=b1:continue
            self.trim_band(j,a1,b1,low,high,col,k,o,nu=max(6,int((b1-a1)*11)),nv=8 if col=='frost' else 2)
    def entry(self,f):
        p=self.p
        k='airstair'
        a=p(4.411,.661,1.429)
        joint(k,a,F,-rad(139),'cabin_doors','fuselage')
        sheet('Door skin',f,'lake','fuselage',k,7,29)
        sheet('Door lining',lambda u,v:f(u,v,-.023),'cream','fuselage',k,6,22)
        rod('Latch',f(.734,.42,.009),f(.734,.618,.009),.013,'satin','fuselage',k)
        rot=Matrix.Rotation(rad(139),3,F)
        for j in (-1,1):
            o=a+F*.217*j
            rod('Hatch pin',o-.037*F,o+.037*F,.012,'satin','fuselage')
            rod('Hatch lug',o,f(.5-.363*j,.035),.011,'slate','fuselage',k)
            rail('Stringer',[f(.50+.4*j,t,-.061) for t in span(.076,.91,12)],.017,'slate','fuselage',k)
        for u in (.189,.391,.606,.864):
            q=f(.5,u,-.14)
            pad('Tread',q,F,rot@Y,rot@U,.209,.105,.015,'gunmetal','fuselage',k)
            for j in (-1,1):
                rod('Riser',q+F*.192*j,f(.5-j*.37,u,-.024),.019,'steel','fuselage',k)
            for y in (-.073,-.028,.028,.073):
                b=q+rot@(Y*y+U*.014)
                rod('Tread insert',b+F*.2,b-F*.2,.0038,'chrome','fuselage',k)
        # Compact forward folding handrail: equal links keep the grip parallel.
        base=a+F*.257-Y*.106+U*.144
        for i in (0,1):
            o=base+i*.686*U
            k1='hand'+str(i)
            joint(k1,o,F,rad(49),'cabin_doors','fuselage',k,motion=[(0,0),(.673,0),(1,1)])
            rod('Rail pin',o-F*.016,o+F*.025,.01,'satin','fuselage',k)
            rod('Mount',o+F*.024,f(.035,.054+.506*i,-.027),.01,'alloy','fuselage',k)
            q=o+.399*U
            rod('Folding rail',o,q,.009,'chrome','fuselage',k1)
            rod('Grip pin',q-F*.052,q+F*.008,.009,'alloy','fuselage',k1)
        joint('rail_cap',base+.399*U,F,-rad(49),'cabin_doors','fuselage','hand0',
                motion=[(0,0),(.673,0),(1,1)])
        rod('Handgrip',base+ .399*U-F*.043,base+1.085*U-F*.043,.012,'chrome','fuselage','rail_cap')
    def freight(self,f):
        p=self.p
        k='freight'
        a=p(9.906,.764,2.894)
        joint(k,a,F,rad(106),'cargo_aft','fuselage')
        sheet('Cargo door',f,'lake','fuselage',k,12,27)
        sheet('Cargo liner',lambda u,v:f(u,v,-.036),'cream','fuselage',k,9,24)
        for j in (-1,1):
            o=a+F*.47*j
            rod('Hatch pin',o-.067*F,o+.067*F,.014,'chrome','fuselage')
            rod('Hatch lug',o,f(.5-.379*j,.951),.014,'satin','fuselage',k)
            rod('Mount',o+.05*F,o+.05*F-.228*Y,.016,'alloy','fuselage')
            rod('Side channel',f(.5+.428*j,.045,-.043),f(.5+.428*j,.921,-.043),.013,'steel','fuselage',k)
        for u in (.039,.601,.834):
            rod('Latch',f(u,.078,.01),f(u+.123,.078,.01),.011,'silver','fuselage',k)
        for v in (.123,.88):
            rail('Crossmember',[f(t,v,-.048) for t in span(.048,.959,6)],.012,'alloy','fuselage',k)
    def cabin(self):
        p=self.p
        self.club(1.539,[(3.412,1),(5.411,-1),(6.667,1),(7.624,-1),(8.795,1)],.413,.204,2.96,(2.96,10.622))
        for j,tag in SIDES:
            def title(u,v):
                s=5.167+1.916*(u if j>0 else 1-u)
                return self.sk(j,s,self.vert(s,2.806+.069*v),.005)
            self.mark('THE SUPER VERSATILE JET',title,'white')
            for x in (5.993,8.146):
                squash('Console',p(x,.741*j,1.93),.275,.096,.11,'suede')
                pad('Table',p(x,.657*j,2.051),F,Y,U,.268,.188,.013,'platinum','cockpit')
            for w in (.24,.393):
                rod('Cargo floor rail',p(9.239,w*j,1.539),p(10.597,w*j,1.539),.009,'silver','cockpit')
            self.livery(j,1.412,3.809)
            bays=[(3.809,4.092,'',0),(4.092,4.730,'airstair' if j>0 else '',0),
                (4.73,5.773,'',5.391),(5.773,6.492,'',6.134),(6.492,7.36,'',6.848),
                (7.36,7.874,'exit_'+tag,7.617),(7.874,8.629,'',8.297),
                (8.629,9.267,'',8.95),(9.267,10.545,'freight' if j>0 else '',0 if j>0 else 9.575)]
            for a,b,k,win in bays:
                lo,hi={'airstair':(1.49,2.858),'freight':(1.512,2.84),'exit_'+tag:(2.166,2.827)}.get(k,(2.15,2.871))
                floor=-pi/2 if b<=4.73 else self.sill_t
                self.section_band(j,a,b,floor,lambda s:self.vert(s,lo),'lake',4,14)
                self.section_band(j,a,b,lambda s:self.vert(s,hi),pi/2,'lake',4,9)
                key=k or None
                f=self.wall(j,a,b,lo,hi)
                if k:
                    sill(f,'Jamb','fuselage',None)
                    f=self.wall(j,a+.014,b-.014,lo+.014,hi-(.041 if k.startswith('exit') else .014))
                if k=='airstair':self.entry(f)
                elif k=='freight':self.freight(f)
                elif not win:sheet('Sidewall',f,'lake')
                if win:
                    if k:
                        slide(k,'service_door','fuselage',-j*.155*Y)
                        rod('Exit release',f(.336,.926,.011),f(.668,.926,.011),.014,'scarlet','fuselage',k)
                    x=(win-a)/(b-a)
                    w=.15/(b-a)
                    l=(2.299-lo)/(hi-lo)
                    h=(2.696-lo)/(hi-lo)
                    glazed('Cabin light',f,[(x-w,l),(x+w,l),(x+w,h),(x-w,h)],
                           'satin' if k else 'lake','fuselage',key,r=.274,edge_steps=3,rings=4,border_steps=6,corner_steps=5)
                if k:sill(f,'Door seal','fuselage',k)
                if k in ('airstair','freight'):
                    self.livery(j,a+.016,b-.016,k)
                else:self.livery(j,a,b)
            self.section_band(j,10.545,15.205,-pi/2,pi/2,'lake',31,32)
            self.livery(j,10.545,13.257)
            q=p(11.1,.757*j,1.967)
            rod('Pack vent',q,q+.029*j*Y,.104,'night','fuselage',None,23)
            if j>0:
                foil('VHF',[(p(7.772,0,3.073),.283),(p(8.022,0,3.368),.124)],-F,Y,'white','fuselage')
            foil('Aerial',[(p(3.776,j*.199,1.319),.292),(p(3.954,j*.226,.982),.131)],-F,Y,'white','fuselage')
        self.bulk(10.626,'cream')
        self.bulk(15.204,'slate')
        self.anchor['fuselage']=p(5.7,-.923,2.228)

    @lru_cache(maxsize=3000)
    def section_at(self,y):
        r=(0,.961,3.16,8.15,8.35,8.5)
        le=np.interp(y,r,(6.3659,6.3659,7.368,8.554,8.897,9.35))
        te=np.interp(y,r,(9.231,9.231,9.308,9.50,9.507,9.57))
        return le,te-le,1.166+.064*y,.159-.008*y,.014,.031-.0053*y
    def mount(self,j,tag):
        p=self.p
        k='leg_'+tag
        a=p(8.089,1.48*j,1.13)
        o=p(8.619,1.48*j,self.r)
        link=p(8.132,j*1.48,.398)
        joint(k,a,F,-j*rad(90),'gear','gear',motion=[(0,0),(.046,0),(.953,1),(1,1)])
        rod('Trunnion',a+F*.177,a-F*.189,.043,'gunmetal','gear')
        rod('Cylinder',a,link,.057,'white','gear',k)
        rod('Trailing link',link,o,.034,'white','gear',k)
        rod('Pivot',link-.079*Y,link+.079*Y,.051,'satin','gear',k)
        pa=a-F*.089-U*.118
        pb=o+.081*F+.021*U
        rod('Shock mount',a,pa,.041,'alloy','gear',k)
        rod('Damper',pa,pa.lerp(pb,.617),.043,'white','gear',k)
        rod('Oleo',pa.lerp(pb,.613),pb,.032,'chrome','gear',k)
        rod('Stop',pb,o,.031,'silver','gear',k)
        rod('Brake line',link+.033*j*Y,o+.033*j*Y,.008,'sole','gear',k)
        for i in (1,-1):
            q=o+j*i*.17*Y
            rod('Stub axle',o,q-i*j*.095*Y,.024,'steel','gear',k)
            self.wheel('wheel_'+tag+('' if i==1 else 'i'),q,self.r,.181,self.cycles,k)
        # Low-pressure twin tyres retract onto their sides; only the
        # outer face of each outboard wheel remains in the slipstream.
        k='shield_'+tag
        pivot=p(8.11,j*1.693,1.038)
        joint(k,pivot,F,-j*rad(101),'gear','gear',motion=[(0,0),(.21,.052),(.794,.524),(.954,.772),(1,1)])
        def leaf(s,y,z=0):
            w=(1.693-y)/.887
            pt=p(s,j*y,1.038-.192*w-.029*w*w+z)
            return pivot+Matrix.Rotation(rad(j*101),3,F)@(pt-pivot)
        def row(y):
            x=np.interp(y,[.714,.793,.847,.906,.971,.999,1.032,1.669],
                        [8.267,8.299,8.337,8.39,8.471,8.536,8.85,8.85])
            return [leaf(s,y,z) for s,z in ((7.873,0),(x,0),(x,.009),(7.873,.009))]
        for a,b,shade in [(.715,1.048,'lake'),(1.048,1.671,'white')]:
            strip('Outer shield',[row(y) for y in span(a,b,18)],shade,'gear',k,True,True)
        for x in (7.914,8.542):
            rod('Link lug',p(x,j*1.693,1.038),leaf(x,1.629,.006),.008,'gunmetal','gear',k)
        for x in (7.914,8.542):control_bearing(p(x,1.693*j,1.038),F,U,k,'gear',r=.009)
    def sill_t(self,x):
        return -.594+max(0,min(1,(x-9.026)/.241))*(self.vert(x,1.432)+.594)
    def gear(self):
        p=self.p
        self.anchor['gear']=p(8.623,-1.702,.415)
        for j,tag in SIDES:
            def sill_pt(x):return self.sk(j,x,self.sill_t(x))
            def floor(x,y):
                z=np.interp(x,[4.73,5.983,6.54,7.69,8.37,9.219,10.545],
                   [1.292,1.061,.901,.766,.781,.922,1.408])
                if x<5.983 or x>9.219:
                    s=min(1,max(0,(5.983-x)/1.253,(x-9.219)/1.326))
                    return p(x,j*y,z+(self.belly(x,y)-self.dims(x)[1])*s+.091*y*y*(1-s))
                return p(x,j*y,z+.091*y*y)
            def shoulder(x):return np.interp(x,[4.73,5.43,6.45,7.54,8.7,9.41,10.545],
                [abs(sill_pt(x).y),.979,1.054,1.104,1.099,1.042,abs(sill_pt(x).y)])
            def fair(x,t):
                y=.70-.593*max(0,min(1,(x-9.026)/1.519))
                pt=floor(x,y)
                edge=sill_pt(x)
                w=shoulder(x)
                bend=.881*abs(sin(pi*(x-4.73)/5.815))**.526+.012
                return pt.lerp(edge,t)+j*Y*(w-(.757 if x<9.026 else .688))*bend*sin(pi*t)-.118*U*bend*sin(pi*t)
            def aperture(x):
                return .647-math.sqrt(max(0,.343**2-(x-8.619)**2))
            for start,end,lower in [(4.73,8.276,False),(8.276,8.962,True),(8.962,10.545,False)]:
                ss=span(start,end,21) if not lower else [8.619-.343*cos(t) for t in span(0,pi,22)]
                strip('Belly',[[floor(x,y) for y in span(0,aperture(x) if lower else .70-.593*max(0,min(1,(x-9.026)/1.519)),8)] for x in ss],
                      'lake','fuselage')
            for start,end in ((4.73,7.786),(9.026,10.545)):
                strip('Fairing',[[fair(x,t) for t in span(0,1,16)] for x in dense(start,end,[(9.267,)],37)],
                       'lake','fuselage')
            # Wing root crown over the leading door edge is continuous.
            for x in (7.786,9.026):
                strip('Wheelbox rib',[[fair(x,t),p(x,j*.71,1.48)] for t in span(.002,1,16)],'steel','gear')
            strip('Wheelbox beam',[[floor(x,aperture(x)),p(x,j*aperture(x),1.491)] for x in
                 [8.619-.343*cos(t) for t in span(0,pi,22)]],'slate','gear')
            xs=[8.619-.343*cos(t) for t in span(.46,pi,21)]
            strip('Rear socket',[[floor(x,y) for y in span(.647+math.sqrt(max(0,.343**2-(x-8.619)**2)),1.059,6)]
                 for x in xs if x>8.762],'lake','gear')
            for x1,x2 in ((7.786,7.862),(8.963,9.026)):
                strip('Apron',[[floor(x,y) for y in span(.696,1.07,6)] for x in (x1,x2)],'lake','gear')
            strip('Bay roof',[[p(x,j*y,1.49-.041*y) for y in (0,1.01)] for x in (7.76,9.054)],'night','gear')
            strip('Upper fairing',[[sill_pt(x),p(x,j*1.055,1.422),p(x,j*1.105,1.238)] for x in
                  span(7.786,9.026,11)],'lake','fuselage')
            strip('Deep lip',[[p(x,j*y,.832+.193*(y-.804)) for y in span(.803,1.685,10)] for x in (7.764,7.867)],'white','gear')
            strip('Outer lip',[[p(x,j*y,1.04+2.47*(y-1.711)) for x in (7.795,8.85)] for y in span(1.711,1.757,4)],'white','gear')
            strip('Back lip',[[p(x,j*y,.828+.193*(y-.804)) for y in (1.033,1.68)] for x in (8.858,8.902)],'white','gear')
            strip('Rear fillet',[[p(8.922,j*y,.884+(y-1.01)*.24),p(8.922,j*y,1.212)]
                 for y in span(1.018,1.677,11)],'white','gear')
            strip('Root closure',[[floor(x,1.061),p(x,j*1.105,1.238)] for x in (8.944,9.026)],'lake','gear')
            for x in (7.876,8.218):
                rod('Leg mount',p(x,j*1.481,1.13),p(x,j*1.474,1.299),.037,'silvergrey','gear')
            for y in (.917,1.043,1.471):
                rod('Bay line',p(7.838,y*j,1.397),p(8.512,y*j,1.389),.008,'silver','gear')
            self.mount(j,tag)
        def code(u,v):
            y=(u-.5)*1.054
            return floor(9.31-.312*v,abs(y))+Y*(y-abs(y)*j)-.005*U
        self.mark('PC-24',code,'white')

    def williams(self):
        p=self.p
        # Width from plan, local radius and centre height from elevation.
        sections=[(10.697,.335,2.671),(10.712,.367,2.669),(10.795,.401,2.658),
                 (10.945,.434,2.631),(11.428,.477,2.614),(11.811,.481,2.608),
                 (12.429,.444,2.604),(12.881,.362,2.638),(13.192,.276,2.688),
                 (13.427,.218,2.715)]
        for j,tag in SIDES:
            def at(s,t,o=0):
                r,h=c.profile(sections,s)
                return p(s,j*(1.486+(r+o)*cos(t)),h+(r+o)*sin(t))
            for a,b,n,col in [(10.697,10.833,7,'chrome'),(10.833,11.034,4,'white'),
                (12.203,13.236,14,'white'),(13.236,13.427,5,'stainless')]:
                part_ring('Nacelle',at,span(a,b,n),col)
            for a,b,r,z,col in [(10.697,10.716,.313,2.671,'satin'),(10.716,10.939,.297,2.671,'slate'),
                                (10.939,11.108,.296,2.671,'carbon')]:
                part_ring('Intake',lambda s,t:p(s,j*(1.486+r*cos(t)),z+r*sin(t)),
                     [a,b],col)
            for s,r,x,t,col in [(10.697,.335,10.716,.313,'chrome'),(10.716,.313,10.939,.297,'alloy')]:
                strip('Inlet lip',[[p(q,j*(1.486+b*cos(t)),2.671+b*sin(t)) for t in span(0,tau,40)[:-1]]
                      for q,b in [(s,r),(x,t)]],col,'engine',None,True)
            self.fan_stage(tag,p(11.104,1.486*j,2.671),.292,22,529,cone=.273,sweep=.248)
            a,b=11.034,12.203
            axis=p((a+b)/2,j*1.705,3.061)
            self.cowl_access(tag,j,a,b,at,axis,.091,'white')
            for a0,b0 in [(a-.005,a+.006),(b-.006,b+.005)]:
                part_ring('Cowl seal',lambda s,t:at(s,t,.001),[a0,b0],'slate')
            # Registration spans the cowling on the demonstrator.
            self.mark('HB-VSA',lambda u,v:at(11.084+.96*(u if j==1 else 1-u),-.16+.394*v,.008),
                     'night','engine','cover_'+tag)
            for lo,hi,low,high,col in [(12.229,12.697,-.297,.332,'red'),(12.39,12.498,-.205,.23,'white'),
                                      (12.314,12.57,-.064,.094,'white')]:
                sheet('Swiss mark',lambda u,v:at(lo+(hi-lo)*u,low+(high-low)*v,.009 if col=='white' else .004),
                     col,'engine',None,6,6)
            # High exhaust port and sharply cut lower lip.
            strip('Nozzle',[[p(x,j*(1.486+w*cos(t)),z+w*sin(t)) for t in span(0,tau,32)[:-1]]
                  for x,w,z in [(13.427,.218,2.715),(13.433,.201,2.715),(13.202,.193,2.703),
                                 (12.996,.197,2.68)]],'titanium','engine',None,True)
            rod('Throat',p(12.991,1.486*j,2.68),p(13.012,1.486*j,2.68),.201,'jet','engine',None,28)
            part_ring('Tail plug',lambda u,t:p(13.048+.188*u,j*(1.486+.081*(1-u)*cos(t)),
                                                2.68+.081*(1-u)*sin(t)),span(0,.961,4),'gunmetal',None,20,True)
            foil('Engine pylon',[(p(11.951-.129*u,j*(.458+.81*u),2.609+.102*u),
                2.194-.196*u) for u in span(0,1,6)],-F,U,'white','engine',tc=.083)
        self.anchor['engine']=p(10.933,-1.708,2.72)

    def wing(self):
        p=self.p
        def le(y):return self.section_at(y)[0]
        def te(y):return sum(self.section_at(y)[:2])
        def notch(y):return 8.544+.119*(y-1.83)
        def spoiler(y):return notch(y)-.382+.038*(y-1.83)
        for j,tag in SIDES:
            # The gear rotates through a cut-out behind the carry-through.
            ys=span(.855,1.758,9)
            self.panel_strip('Forward spar',j,ys,le,7.769,'white',n=17)
            self.panel_strip('Wing crown',j,span(1.087,1.758,6),7.769,8.87,'white',base=.865,n=13)
            self.panel_strip('Root closeout',j,ys,8.87,te,'white',n=8)
            self.panel_strip('Wing web',j,span(1.758,1.901,3),le,te,'white',n=22)
            for x in (7.914,8.542):
                q=p(x,j*1.693,1.078)
                rod('Hinge pylon',q,p(x,1.693*j,1.315),.018,'alloy','wing')
            self.panel_strip('Landing strip',j,span(1.901,1.932,1),le,te,'white',n=18)
            self.panel_strip('Outer wing',j,span(1.932,3.16,7)[:-1]+span(3.16,5.469,12),le,spoiler,'white',n=18)
            for i,(a,b) in enumerate(((1.932,3.16),(3.16,4.362),(4.362,5.469))):
                self.jet_spoiler(j,tag,a+.02,b-.02,spoiler,notch,'brake_'+tag+str(i),
                     'ground' if not i else 'spoilers',51 if not i else 35)
                for y in (a,b-.009):
                    self.panel_strip('Web',j,[y,y+.009],spoiler,notch,'silver',n=4)
            def hinge(y):return self.section(y,notch(y),j,0)
            a,b=1.97,5.434
            k='flap_'+tag
            axis=(hinge(b)-hinge(a)).normalized()*j
            joint(k,hinge(a),axis,-rad(33),'flaps','wing')
            d.RIG[k]['travel']=-.191*F-.063*U
            def slot(y):return notch(y)+.194-.0165*(y-a)
            def vane(y):return slot(y)-.013
            # Narrow auxiliary vane opens the first slot while the
            # aft element opens a second slot between vane and flap.
            q='vane_'+tag
            joint(q,hinge(a),axis,-rad(17),'flaps','wing')
            d.RIG[q]['travel']=-.084*F-.023*U
            for driven in (k,q):
                v=d.RIG[driven]['travel']
                d.RIG[driven]['travel']=v-axis*axis.dot(v)
            self.panel_strip('Slot vane',j,span(a,b,11),lambda y:notch(y)+.014,vane,'white',q,n=7)
            self.panel_strip('Fowler flap',j,span(a,b,13),slot,te,'white',k,n=14)
            for idx,y in enumerate((2.247,3.216,4.879)):
                o=hinge(y)
                def bulb(x):
                    w=.053*max(.009,1-((x+.138)/.48)**2)**.611
                    v=o-x*F-U*(.209+.022*x)
                    return [v+w*(.91*Y*cos(t)+1.301*U*sin(t)) for t in span(0,tau,14)[:-1]]
                strip('Front fairing',[bulb(t) for t in span(-.602,-.114,10)],'white','wing',None,True,True)
                strip('Rear fairing',[bulb(t) for t in span(.209,.336,7)],'lake','wing',k,True,True)
                rod('Mount',o+.304*F-.231*U,o+.301*F-.009*U,.018,'steel','wing')
                rod('Pylon',o-.266*F-.21*U,o-.266*F-.036*U,.013,'alloy','wing',k)
                self.fowler_scissors(j,tag,idx,o,hinge(a),axis,k,q)
            def cut(y):return 8.967+.104*(y-5.469)
            self.panel_strip('Outboard spar',j,span(5.469,8.047,14),le,cut,'white',n=17)
            def pivot(y):return self.section(y,cut(y)+.013,j,0)
            a,b=5.526,8.022
            k='aileron_'+tag
            ax=j*(pivot(b)-pivot(a))
            joint(k,pivot(a),ax,rad(j*23),'ailerons','wing')
            for y in (5.67,7.98):control_bearing(pivot(y),ax,F,k,'wing',r=.004)
            def edge(y):return te(y)-.096
            for v,w in ((a,6.143),(6.143,6.846),(6.846,b)):
                self.panel_strip('Aileron',j,span(v,w,4),lambda y:cut(y)+.028,edge if v==6.143 else te,'white',k,n=9)
            pin=self.section(6.158,edge(6.158)+.007,j,0)
            axis=self.section(6.828,edge(6.828)+.007,j,0)-pin
            tab='tab_'+tag
            joint(tab,pin,axis,rad(-j*13),'roll_trim' if j==1 else 'ailerons','wing',k)
            self.panel_strip('Tab',j,span(6.158,6.828,5),lambda y:edge(y)+.014,te,'white',tab,n=6)
            for v in (.117,.847):control_bearing(pin+axis*v,axis,F,tab,'wing',k,.0028)
            self.panel_strip('Tip',j,span(8.047,8.15,3)[:-1]+span(8.15,8.35,7)[:-1]+span(8.35,8.5,6),le,te,'white',part='wingtip',n=14)
            for sign in (1,-1):
                strip('Leading edge',[[self.section(y,le(y)+.1*t*t,j,sign,sign*.003)
                    for t in span(0,1,8)] for y in span(1.108,3.16,9)[:-1]+span(3.16,8.15,17)],'chrome','wing')
            def registration(u,v):
                y=5.768+1.993*(u if j>0 else 1-u)
                return self.section(y,8.806-.369*v,j,-1,-.007)
            self.mark('HB-VSA' if j==1 else 'PILATUS',registration,'night','wing')
            oval('Navigation light',self.section(8.284,8.812,j,0),(.057,.055,.03),'red' if j==1 else 'green','wingtip')
        self.anchor.update(wing=p(7.962,-4.346,1.657),wingtip=p(9.02,-8.306,1.722))

    def tail(self):
        p=self.p
        def fore(h):return c.profile([(2.836,10.719),(3.092,11.122),(3.437,12.609),
                       (3.603,12.893),(4.812,14.012),(5.14,14.353)],h)[0]
        def pivot(h):return 14.084+.643*(h-2.91)
        def edge(h):return 15.078+.493*(h-2.91)
        def skin(h,u,j,o=0):
            w=pivot(h)-fore(h)-.014
            return p(fore(h)+u*w,j*(min(.17,w*d.naca(u,.152))+.002+o),h)
        strip('Fin',[[skin(h,.5-.5*cos(t),1 if t<pi else -1) for t in span(0,tau,42)[:-1]]
                 for h in span(2.836,5.073,32)],'lake','vstab',None,True,True)
        for j,tag in SIDES:
            # Faceted alpine motif on the otherwise rounded fin.
            def logo(u,v):return skin(3.652+.98*v,.162+.636*u-.044*v,j,.006)
            center=(.462,.28)
            points=[(.018,.06),(.547,.109),(.883,.367),(.641,.992),(.183,.433)]
            for i,col in enumerate(('canton','skyblue','white','satin','blue')):
                x,y=points[i-1]
                z,w=points[i]
                sheet('Alpine mark',lambda u,v:logo(center[0]*(1-v)+v*(x*(1-u)+z*u),
                      center[1]*(1-v)+v*(y*(1-u)+w*u)),col,'vstab',None,6,7)
            sheet('Tail band',lambda u,v:skin(3.091+.168*v+.175*u,.061+.934*u,j,.006),
                'frost','vstab',None,25,3)
            foil('Ventral chine',[(p(12.02,.139*j,1.946),1.985),(p(13.019,.289*j,1.968),1.546),
                 (p(14.02,.277*j,2.121),.759)],-F,Y*j,'lake','vstab',tc=.06)
        ax=U-.643*F
        joint('rudder',p(pivot(2.927),0,2.927),ax,rad(25),'rudder','vstab')
        for s,e,w in [(3.011,3.176,0),(3.176,4.373,.161),(4.373,4.834,0)]:
            def station(h):
                a=pivot(h)+.017
                chord=edge(h)-a-w
                return p(a+chord/4,0,h),chord
            foil('Rudder',[station(h) for h in span(s,e,7)],-F,Y,'lake','vstab','rudder',tc=.158)
        for h in (3.083,4.633):control_bearing(p(pivot(h),0,h),ax,F,'rudder','vstab',r=.006)
        def roll(h):return p(edge(h)-.154,0,h)
        ax=U-.493*F
        joint('ruddertrim',roll(3.19),ax,rad(13),'yaw_trim','vstab','rudder')
        foil('Trim tab',[(roll(h)-.044*F,.143) for h in span(3.199,4.351,4)],-F,Y,'white','vstab','ruddertrim')
        for h in (3.305,4.247):control_bearing(roll(h),ax,F,'ruddertrim','vstab','rudder',.003)
        # Centre bullet, trimmable tailplane and split elevators.
        # Fair the fixed root into the rear shell and extend the fin cap
        # under the centre bullet, keeping the moving rudder below it.
        foil('Heel',[(p(14.407,0,2.691),1.095),(p(14.284,0,2.967),1.127)],
             -F,Y,'lake','vstab',tc=.148)
        foil('Fin head',[(p(15.471,0,4.929),.972),(p(15.562,0,5.07),.919)],
             -F,Y,'lake','vstab',tc=.123)
        center=p(15.218,0,5.118)
        def cap(s,t):
            w=c.profile([(14.088,.01),(14.392,.14),(14.788,.16),(15.362,.146),
                         (16.526,.084),(16.79,.033),(16.8,.009)],s)[0]
            return p(s,w*cos(t),5.14+w*sin(t))
        strip('Tail cone',[[cap(s,t) for t in span(0,tau,28)[:-1]] for s in span(14.088,16.8,21)],'lake','vstab',None,True,True)
        rod('Trim shaft',center-Y*.275,center+Y*.275,.04,'gunmetal','hstab')
        joint('stabilizer',center,Y,rad(5),'trim','hstab')
        for j,tag in SIDES:
            def le(y):return 14.312+.393*y+.194*max(0,(y-3.037)/.363)**2
            def hinge(y):return 15.462+.186*y
            def te(y):return 16.037+.089*y
            def st(y):
                w=hinge(y)-le(y)-.012
                return p(le(y)+w/4,j*y,5.118),w
            foil('Stabilizer',[st(y) for y in span(.18,3.4,24)],-F,U,'white','hstab','stabilizer',tc=.124)
            rail('Leading lip',[p(le(y),j*y,5.118) for y in span(.184,3.394,29)],.011,'chrome','hstab','stabilizer')
            k='elevator_'+tag
            ax=Y-F*j*.186
            joint(k,p(hinge(.188),j*.188,5.118),ax,rad(24),'elevators','hstab','stabilizer',
                motion=[(-1,-.702),(0,0),(1,1)])
            def aft(y):
                w=te(y)-hinge(y)-.013
                return p(hinge(y)+.013+w/4,j*y,5.118),w
            foil('Elevator',[aft(y) for y in span(.199,3.359,12)],-F,U,'white','hstab',k)
            for y in (.362,1.547,3.196):
                control_bearing(p(hinge(y),j*y,5.118),ax,F,k,'hstab','stabilizer',.005)
        self.anchor.update(hstab=p(15.465,-1.993,5.118),vstab=p(13.922,-.164,4.022))

def build(stage,id):
    g=PC24(stage)
    g.paint()
    g.radome()
    g.nosegear()
    g.cabin()
    g.gear()
    g.williams()
    g.wing()
    g.tail()
    g.finish_aircraft(id,'Pilatus PC-24 / HB-VSA',fixed=False,engines=2,clock=jet_clock,
        takeoffFlaps=15/33,rollSpoilersAt=8/33)
