"""Schempp-Hirth pure sailplanes, right-opening shell & cranked wings."""
from racing_glider import *

class Schempp(Racer):
    tiers=3
    door_hinge=.013
    def side_hood(self,a,b,width,z,vents,links):
        # The two bows, side window(s) and latch stay on the shell.
        # Only the bearing sockets stay on the longeron. X points forward.
        p=self.p
        key='hood_0'
        self.hood(key,a,b,p(a,-width,z),F,92,vent=vents[0])
        for s0,s1 in vents[1:]:
            for t in [.203,.542]:
                rail('Vent track',[self.shell(s,t,.006) for s in span(s0-.088,s1+.066,23)],.005,'steel','windshield',key)
            for s in [s0,s1]:
                rail('Vent edge',[self.shell(s,t,.006) for t in span(.203,.542,17)],.004,'steel','windshield',key)
            patch('Sliding pane',self.shell,s0,s1,.211,.536,'tint','windshield',key,.006,16,14)
            nut(self.shell(s1-.031,.385,.015),Y,.016,'silvergrey','windshield',key)
        for s in links:
            q=p(s,-width,z)
            rod('Hood shaft',q-.045*F,q+.045*F,.005,'steel','cockpit')
            for j in (-1,1):
                h=q+F*(.036*j)
                foot=self.shell(s-.036*j,pi+.048,-.006)
                elbow=p(s-.036*j,-width,foot.z)
                strut('Hood bearing',h,elbow,.006,'steel','cockpit')
                strut('Bearing base',elbow,foot,.006,'steel','cockpit')
            strut('Hood tang',q,self.shell(s,pi-.082,-.003),.0055,'silvergrey','cockpit',key)
        for a,b in vents:
            q=self.shell(b+.061,.051,-.017)
            strut('Canopy latch',q,q-.029*Y,.006,'steel','cockpit',key)
            strut('Red latch',q-.029*Y-F*.014,q-.029*Y+F*.046,.009,'scarlet','cockpit',key)
    @lru_cache(maxsize=5000)
    def section_at(self,y):
        # Production drawings define straight segments between each
        # change of planform and dihedral. Keep control axes straight too.
        for left,right in zip(self.plan,self.plan[1:]):
            if y<=right[0]+.00001:break
        f=(y-left[0])/(right[0]-left[0])
        le,ch,z=[a+(b-a)*f for a,b in zip(left[1:],right[1:])]
        ch*=self.chord_factor
        fraction=y/(self.span*.5)
        return le,ch,z+self.z0,self.tc-.024*fraction,.016,.031-.037*fraction**2

    def panels(self,breaks,slope,slot,tip):
        for j,tag in SIDES:
            def le(y):return self.section_at(y)[0]
            def hx(y):
                for (a,m,*_),(b,n,*_) in zip(breaks,breaks[1:]):
                    if y<=b+.00001:break
                return m+(n-m)*(y-a)/(b-a)
            def rear(y):return hx(y)-(.012 if y<=breaks[1][0] else .009)
            first=breaks[0][0]
            self.panel_strip('Cuff',j,span(self.start,first-.006,7),rear,lambda y:sum(self.section_at(y)[:2]))
            self.braked_box(j,tag,span(self.start,breaks[1][0],52),*slot,rear)
            for i,((a,_,flap,up,down),(b,*_)) in enumerate(zip(breaks,breaks[1:])):
                if i:
                    self.panel_strip('Outer spar',j,span(a,b,32 if i==1 else 24),le,rear,n=23)
                self.flaperon(j,tag,i,a,b,hx,flap,up,down,i>0)
                d.RIG['camber_'+tag+str(i)]['motion']=[(0,0),(.55,slope/flap),(1,1)]
            y=breaks[-1][0]
            x,ch,z,*_=self.section_at(y)
            self.winglet(j,[(0,y,x,ch,z)]+[(v,a,b,l,h+z) for v,a,b,l,h in tip])
            # Fillet above the wing shoulder, blending into the leading spar.
            strip('Wing shoulder',[[self.section(y,le(y)+self.section_at(y)[1]*q,j,
                   1+.423*(1-v)**3) for q in span(.015,.716,37)]
                   for v in span(0,1,12) for y in [self.start+.016+v*.231]],'white','wing')
        self.anchor.update(wing=self.section(slot[0]+.123,slot[2](slot[0]),-1,1),
                           wingtip=self.p(tip[2][2],-tip[2][1],z+tip[2][-1]))
    def paint_tail(self,fin,mark,y0,y1,scale):
        for j in (-1,1):
            def surface(u,v):
                q,ch=fin(y0+y1*v)
                f=.534+scale*(u-.5)*j
                return q+F*((.25-f)*ch)+j*Y*(ch*d.naca(f,.14)+.002)
            self.mark(mark,surface,'cobalt','vstab')
            for n,col in enumerate(('gold','scarlet','charcoal')):
                def flag(t,u):
                    q,ch=fin(.742+n*.024+t*.024)
                    f=.552+.267*(u-.5)*j
                    return q+F*((.25-f)*ch)+j*Y*(ch*d.naca(f,.14)+.0012)
                strip('Tail colours',[[flag(t,u) for u in span(0,1,17)] for t in (0,1)],col,'vstab')
