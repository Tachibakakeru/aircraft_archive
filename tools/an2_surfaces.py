"""An-2 late biplane: staggered wings, flying wires and bracing strut,
automatic slats, differential drooping ailerons and slotted flaps.
"""
from an2_frame import *
W='wing'
def loft(name,rows,col='fabric',key=None,part=W):
    strip(name,rows,col,part,key,True,True)
def band(a,b,n):return list(zip(ease(a,b,n)[:-1],ease(a,b,n)[1:]))
def oval_tip(t):return math.sqrt(max(0,1-(1-t)**2))
def gun(name,p,q,r,col='steel',k=None,part=W):
    pin(name,p,q,r,col,k,part,12)
def bearing(p,v,k,part=W):
    boss('Pin',p,v,.016,.091,'steel',k,part,12)
    for j in (-1,1):boss('Clevis',p+j*v*.036,v,.023,.016,'dove',None,part,14)

class Plane:
    def __init__(self,upper,j,tag):
        self.j,self.tag,self.upper=j,tag,upper
        self.rise=math.tan(rad(3 if upper else 4+19/60))
        self.inc=math.tan(rad(3 if upper else 1))
        self.half=(B if upper else LOW)/2
        self.le=3.244 if upper else 3.544
        self.c=2.4 if upper else 2.
        self.height=3.732 if upper else 1.783
        self.span_axis=(Y+U*(self.rise*j)).normalized()
        self.lo=.663 if upper else 1.322
        self.cut=.745 if upper else .634
        self.end=8.671 if upper else 6.987
        self.lip=.36 if upper else .0
        self.xh=self.c*.75
    def p(self,y,x,h=0):
        z=self.height+self.rise*max(0,y-self.lo)+(self.c*.25-x)*self.inc
        return P(self.le+x,self.j*y,z+h)
    def section(self,y,x,j,factor=1):
        u=min(1,max(x/self.c,0))
        camber=self.c*.015*4*u*(1-u)
        height=self.c*d.naca(u,.131 if self.upper else .12)
        return self.p(y,x,factor*(camber+j*height))
    def box(self):
        # A true slot at the rear lip; the flaps are not stacked on
        # the trailing edge of a second wing.
        def main(y,l,r):
            return [self.section(y,x,k) for k in (1,-1) for x in ease(l,r,38)[::k]]
        if self.upper:
            loft('Centre wing',[main(y,0,self.c) for y in span(0,.736,12)],'pearl')
            loft('Fixed nose',[main(y,0,.36) for y in (.736,.882)],'pearl')
            loft('Fixed nose',[main(y,0,.36) for y in (8.643,8.671)],'fabric')
            for i,start in enumerate([.91,4.762]):
                # Two 3850 mm slats per console, three arms on each.
                k='slat_'+self.tag+str(i)
                p=self.p(start,.173,-.384)
                joint(k,p,self.span_axis,rad(24),'slats',W)
                loft('Automatic slat',[main(y,0,.36) for y in span(start,start+3.85,22)],'dove',k)
                for y in [start+.184,start+1.942,start+3.641]:
                    pivot=self.p(y,.173,-.384)
                    bearing(pivot,self.span_axis,k)
                    gun('Slat horn',pivot,self.p(y,.191,-.063),.013,'steel',k)
                    for s in (-1,1):
                        b=pivot+self.span_axis*s*.036
                        gun('Slat bracket',b,self.p(y+s*.036,.513,-.081),.012,'dove')
        grid=span(self.cut,self.end,48)
        loft('Main wing box',[main(y,self.lip+(.007 if self.upper else 0),self.xh-(.051 if self.upper and y>3.95 else .012)) for y in grid])
        # Narrow fabric rib tapes at the aft half of the fixed structure.
        for i in range(1,23 if self.upper else 19):
            y=mix(self.cut,self.end,i/(23 if self.upper else 19))
            for j in (1,-1):
                strip('Rib tape',[[self.section(s,x,j)+U*(j*.0015) for x in span(.35*self.c,self.xh-.063,15)]
                    for s in (y-.009,y+.009)],'pearl',W)
        tip=self.half-self.end
        def end(y):
            u=(y-self.end)/tip
            r=math.sqrt(max(.0002,1-u*u))
            xc=self.c*(.296+.063*u)
            return [self.p(y,xc+r*(x-xc),r*self.c*(.012*sin(x/self.c*pi)+sign*d.naca(x/self.c,.131)))
                for sign in (1,-1) for x in ease(0,self.c,43)[::sign]]
        for u,v,col in [(0,.464,'pearl'),(.464,1,'coral')]:
            loft('Tip bow',[end(self.end+tip*s) for s in ease(u,v,16)],col,part='wingtip')
        oval('Nav light',self.p(self.half-.055,.478,.005),(.073,.045,.038),
             'red' if self.j==1 else 'green','wingtip')
        if not self.upper:
            for y in (5.985,6.467):
                x=self.p(y,.007)
                for s,r,col in [(.042,.093,'steel'),(.056,.074,'ink'),(.061,.051,'lamp')]:
                    boss('Landing lamp',x+s*F,F,r,.02,col,None,W)
    def trailing(self,start,end,n,ail=False):
        # Slot bracket below the trailing spar; the common droop and
        # individual differential motion share an axis on the outer panel.
        t=self.tag
        x0=self.xh
        v=self.span_axis
        def p(y):return self.p(y,x0+(-.009 if ail else .043),-.049 if ail else -.177)
        if ail:
            parent='droop_'+t
            key='aileron_'+t
            joint(parent,p(start),v,rad(-16),'flaps',W)
            up=-self.j
            motion=sorted([(0,0),(up,1),(-up,-14/30)])
            joint(key,p(start),v,rad(30),'ailerons',W,parent=parent,motion=motion)
        else:
            key='flap_'+('U' if self.upper else 'D')+t+str(n)
            joint(key,p(start),v,rad(-40),'flaps',W)
        chord=.65 if ail else self.c*.25
        def panel(name,l,r,x,y,col,k):
            def contour(z):
                return [self.p(max(z,.762+.121*clamp(u*3)) if self.upper and not ail else z,x0+chord*u,chord*(.016*sin(u*pi)+j*d.naca(u,.183)))
                        for j in (1,-1) for u in ease(x,y,28)[::j]]
            loft(name,[contour(a) for a in span(l,r,14)],col,k)
        if ail and self.j==1:
            a,b=6.228,7.408
            panel('Aileron',start,a-.007,0,1,'control',key)
            panel('Aileron',a-.007,b+.007,0,.787,'control',key)
            panel('Aileron',b+.007,end,0,1,'control',key)
            joint('ail_tab',self.p(a,x0+chord*.817),v,rad(24),'roll_trim',W,parent=key,motion=[(-1,-1),(0,0),(1,1)])
            panel('Port tab',a,b,.817,1,'alloy','ail_tab')
        else:panel('Aileron' if ail else 'Slotted flap',start,end,0,1,'control',key)
        for y in span(start+.152,end-.158,3 if ail else 2):
            axis=p(y)
            bearing(axis,v,parent if ail else key)
            if ail:
                gun('Roll spindle',axis-v*.011,axis+v*.011,.018,'alloy',key)
                gun('Aileron bearing',axis,self.p(y,x0+.122,-.017),.014,'steel',key)
            else:
                gun('Flap horn',axis,self.p(y,x0+.086,-.004),.016,'alloy',key)
            for j in (-1,1):
                v0=axis+v*j*.036
                gun('Hanger',v0,self.p(y+j*.036,x0-.247,-.041),.015,'dove')
                if not ail:gun('Hanger web',v0,self.p(y+j*.036,x0-.057,-.049),.013,'steel')
    def build(self):
        self.box()
        if self.upper:
            self.trailing(.757,3.967,0)
            self.trailing(3.978,8.67-.007,1,True)
        else:
            self.trailing(1.333,4.493,0)
            self.trailing(4.508,6.958,1)
            # Fixed lower-root trailing gap extends to the inboard flap.
            loft('Lower wing fillet',[[self.section(y,x,j) for j in (1,-1) for x in ease(self.xh-.018,self.c,22)[::j]]
                 for y in (.593,.831,1.318)],'pearl')

def install():
    for j,tag in SIDES:
        top,low=Plane(True,j,tag),Plane(False,j,tag)
        top.build()
        low.build()
        s=low.p(5.216,.913)
        e=top.p(5.571,1.026)
        cross('Interplane strut',(s,e),.062,.178,'pearl',W)
        for f in (0,1):
            a=s.lerp(e,f)
            z=1-2*f
            loft('Strut shoe',[[a+U*z*h+F*.275*w*cos(t)+Y*.152*w*sin(t) for t in span(0,tau,30)[:-1]]
                for h,w in [(.045,1.45),(.139,.87),(.21,.603),(.33,.447)]],'pearl')
        for a,b in [(.568,.712),(1.283,1.506)]:
            for off in (-.032,.032):
                p=low.p(.874,a+off,.06)
                q=top.p(5.494,b+off,-.061)
                gun('Flying wire',p,q,.006,'wire')
                gun('Rigging turnbuckle',p,p.lerp(q,.066),.013,'steel')
            p=top.p(.799,b+.059,-.062)
            q=low.p(5.232,a+.061,.056)
            gun('Landing wire',p,q,.006,'wire')
            gun('Rigging turnbuckle',q,q.lerp(p,.09),.013,'steel')
        for y in (.754,1.04,1.407,1.781):
            r=top.section(y,.969,1)
            boss('Tank access',r,U,.067,.012,'alloy',part=W)
            boss('Filler',r+U*.006,U,.034,.014,'steel',part=W)

def tail():
    # The stabilizer is braced on both sides. Both elevators have a
    # separate 1.778 m tab and are scalloped at the rudder.
    H,V='hstab','vstab'
    def st(y,x,h=0):return P(9.671+x,y,4.039+x*math.tan(rad(1))+h)
    for j,t in SIDES:
        key='elev_'+t
        xh=1.062
        def circle(y,a,b,r=1):
            return [st(j*y,.59+r*(x-.59),r*sign*1.8*d.naca(x/1.8,.108)) for sign in (1,-1)
                for x in ease(a,b,26)[::sign]]
        loft('Stabilizer',[circle(y,0,1.018) for y in span(.044,3.174,24)],'fabric',part=H)
        for lo,hi,col in [(0,.46,'pearl'),(.46,1,'coral')]:
            loft('Tail bow',[circle(3.175+.425*u,0,1.8,math.sqrt(max(.0002,1-u*u))) for u in ease(lo,hi,24)],col,part=H)
        p=st(0,xh)
        joint(key,p,Y,rad(42),'elevators',H,motion=[(-1,-22.5/42),(0,0),(1,1)])
        def rear(l,r,a,b,k,col='control'):
            def line(y):
                return [st(j*y,x,sign*(.082-.073*clamp((x-xh)/.737))*oval_tip(clamp((x-1.079)/.131)))
                    for sign in (1,-1) for x in ease(a,b,22)[::sign]]
            loft('Elevator' if k==key else 'Pitch tab',[line(y) for y in span(l,r,9)],col,k,H)
        rear(.276,.811,1.079,1.8,key)
        rear(.811,2.603,1.079,1.631,key)
        rear(2.603,3.16,1.079,1.8,key)
        k='pitch_tab_'+t
        joint(k,st(j*.818,1.652),Y,rad(14),'trim',H,parent=key,motion=[(-1,-1),(0,0),(1,1)])
        rear(.818,2.596,1.654,1.8,k,'dove')
        for y in (.481,1.679,2.994):
            q=st(j*y,1.046)
            bearing(q,Y,key,H)
            gun('Elevator fitting',q,st(j*y,.941),.012,'steel',part=H)
        cross('Tail brace',(P(10.262,.18*j,2.553),st(1.891*j,.563,-.042)),.033,.081,'pearl',H)
        for y in span(.372,3.055,14):
            strip('Tail rib tape',[[st(j*yy,x,1.8*d.naca(x/1.8,.108)+.0014) for x in span(.547,1.024,12)]
                for yy in (y-.006,y+.006)],'pearl',H)
    # Use a swept pivot, with section widths tending to zero at the tip.
    def post(z):return 11.795-.127*(z-3.05)
    top=6.027
    stations=[(2.669,11.15,12.071,.078),(2.857,10.411,12.538,.101),
         (3.133,9.817,12.707,.129),(3.396,9.573,FLIGHT,.14),
         (3.674,9.744,12.723,.147),(4.118,9.983,12.619,.133),
         (4.972,10.324,12.41,.109),(5.521,10.572,12.163,.085),
         (5.848,10.818,11.921,.068),(5.985,11.068,11.67,.041),
         (top,11.332,11.428,.009)]
    def rim(z,c,m=0,col=False):
        a,b,r=c_profile(z)
        s=mix(a,b,c)
        d0=s-post(z)
        factor=.36+.64*oval_tip(clamp((d0-.038)/.221)) if d0>=0 and z<5.7 else 1.
        return P(s,m*(r*d.naca(c,.123)*16.3+.0015)*factor,z)
    def c_profile(z):return c.profile(stations,z)
    def frac(z,s):
        a,b,w=c_profile(z)
        return clamp((s-a)/(b-a))
    def row(z,front=False,start=None,stop=None):
        a,b,r=c_profile(z)
        cut=post(z)+(-.038 if front else .038)
        l=start(z) if start else (a if front else cut)
        h=stop(z) if stop else (cut if front else b)
        return [rim(z,u,j) for j in (1,-1) for u in ease(frac(z,l),frac(z,h),30)[::j]]
    loft('Vertical fin',[row(z,True) for z in span(3.299,5.69,82)],'pearl',part=V)
    loft('Lower fin',[row(z,True) for z in span(2.669,3.299,18)],'pearl',part=V)
    tailaxis=(P(post(5),0,5)-P(post(3),0,3)).normalized()
    joint('rudder',P(post(3),0,3),tailaxis,rad(-28),'rudder',V)
    def tab(z):return 12.39-.261*(z-4.231)
    def notch(z):return tab(z)-.017
    for a,b,e in [(2.671,4.21,None),(4.21,4.913,notch),(4.913,5.688,None)]:
        loft('Rudder',[row(z,stop=e) for z in span(a,b,31)],'control','rudder',V)
    loft('Rudder balance',[row(z,start=lambda z:max(c_profile(z)[0],post(z)-.128))
        for z in ease(5.704,top,40)],'control','rudder',V)
    loft('Fin cap',[row(z,True,stop=lambda z:min(post(z)-.176,c_profile(z)[1])) for z in span(5.69,5.963,24)],'pearl',part=V)

    joint('yaw_tab',P(tab(4.22),0,4.22),Vector(F*.261+U),rad(14),'yaw_trim',V,
        parent='rudder',motion=[(-1,-1),(0,0),(1,1)])
    loft('Rudder tab',[row(z,start=tab) for z in span(4.222,4.901,23)],'alloy','yaw_tab',V)
    # Wrap a convex nose around the pivot inside the cove. Leave short
    # clearance notches at the three bearings rather than a full-depth slit.
    pins=[3.235,4.165,5.342]
    for a,b in zip([2.688]+[z+.061 for z in pins],[z-.061 for z in pins]+[5.677]):
        def roll(z):
            x=post(z)+.039
            w=abs(rim(z,frac(z,x),1).y)*.947
            return [P(x-.063*cos(t),w*sin(t),z) for t in span(-pi/2,pi/2,22)]
        loft('Rudder leading roll',[roll(z) for z in span(a,b,21)],'dove','rudder',V)
    for z in pins:
        p=P(post(z),0,z)
        bearing(p,tailaxis,'rudder',V)
        gun('Fin hinge',p+F*.008,p+F*.095,.014,'alloy',part=V)
        gun('Rudder hinge',p,p-F*.083,.013,'steel','rudder',V)
    for j,_ in SIDES:
        for a,b in [(4.532,4.719),(5.111,5.319)]:
            for fore,k in [(True,None),(False,'rudder')]:
                def line(z):
                    l,h,w=c_profile(z)
                    l,h=(l+.018,post(z)-.044) if fore else (post(z)+.044,(notch(z) if 4.21<z<4.913 else h)-.013)
                    return [rim(z,u,j)+Y*(j*.003) for u in span(frac(z,l),frac(z,h),34)]
                strip('Tail flash',[line(z) for z in span(a,b,11)],'band',V,k)
            if a<4.8:
                strip('Tab flash',[[rim(z,u,j)+Y*(j*.003) for u in span(frac(z,tab(z)+.006),.964,10)]
                    for z in span(a,b,10)],'band',V,'yaw_tab')
    oval('Tail light',P(11.389,0,6.008),(.049,.043,.016),'red',V,'rudder')
