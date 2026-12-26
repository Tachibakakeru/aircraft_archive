"""Common mechanisms on retractable-gear competition sailplanes.
All lofts and kinematics are in a level, nose-referenced datum. Park the
finished assembly on both tyres before packing the model and animation.
"""
from glider_structure import *

class Racer(Glider):
    def park(self):
        front,r,tail,t=self.wheels
        p=self.p(front,0,r)
        q=self.p(tail,0,self.tailz)
        lo,hi=0,.22
        for _ in range(36):
            tilt=(lo+hi)/2
            rot=Matrix.Rotation(-tilt,3,'Y')
            if (p+rot@(q-p)).z>t:lo=tilt
            else:hi=tilt
        T=Matrix.Translation(p)@rot.to_4x4()@Matrix.Translation(-p)
        for row in d.RIG.values():
            ob=row['object']
            row['pivot']=T@Vector(row['pivot'])
            row['axis']=rot@Vector(row['axis'])
            if 'travel' in row:row['travel']=rot@Vector(row['travel'])
            ob.location=row['pivot']
            if ob.parent:ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()
            bpy.context.view_layer.update()
        for ob in d.OBJECTS:
            if ob.parent and ob.parent.name in ('wheel','tailwheel'):
                # Wheels are axisymmetric. Keep the contact vertex of
                # each discretised tyre on the runway in the parked pose.
                at=Matrix.Translation(p if ob.parent.name=='wheel' else q)
                ob.data.transform(T@at@rot.transposed().to_4x4()@at.inverted())
            else:
                ob.data.transform(T)
            if ob.parent:ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()
        self.anchor={k:T@v for k,v in self.anchor.items()}
        return dict(tailwheel=True,tailRise=tilt,tailRotation=.049)

    def aperture(self,a,b,w,motor):
        # Open clamshell doors on the upper and lower fuselage. Opposing
        # hinges leave room for the *entire* moving unit to sweep through.
        channel='mast' if motor else 'gear'
        part='engine' if motor else 'gear'
        sgn=1 if motor else -1
        centre=pi*.5 if motor else pi*1.5
        for j,tag in SIDES:
            def point(s,u,d=0):
                return self.shell(s,centre-sgn*j*math.asin(u*w/self.dims(s)[0]),d)
            ss=dense(a,b,self.body,49)
            def shell_pts(s):
                lim=math.asin(w/self.dims(s)[0])
                return [self.shell(s,centre-sgn*j*t) for t in span(lim,pi/2,19)]
            strip('Bay surround',[shell_pts(s) for s in ss],'white','fuselage')
            hinges=(.071,.912)
            ends=[a,b]
            if not motor and type(self).__name__ in ('AS33','Ventus'):
                # Leave the sleeve and its mounting ear free of the lip,
                # including the curved section behind the hinge line.
                for y in hinges:
                    station=a+(b-a)*y
                    ends[1:1]=[station-.035,station+.035]
                ends.sort()
            for start,stop in zip(ends[::2],ends[1::2]):
                seals=[start]+[s for s in ss if start<s<stop]+[stop]
                strip('Bay seal',[[point(s,1),point(s,1,-.008)] for s in seals],'rubber',part)
            offset=getattr(self,'door_hinge',.006)
            pivot=point(a,1,offset)
            key=('power_bay' if motor else 'wheel_bay')+tag
            joint(key,pivot,point(b,1,offset)-pivot,rad((99 if motor else 101)*sgn*j),
                  channel,part,motion=[(0,1),(.811,1),(1,0)])
            pts=span(a+.006,b-.006,44)
            strip('Clamshell',[[point(s,u,o) for u,o in
                 [(u,.001) for u in span(.015,.968,13)]+[(u,-.0046) for u in span(.968,.015,13)]]
                  for s in pts],'white',part,key,True,True)
            for y in hinges:
                axis=point(a,1,offset).lerp(point(b,1,offset),y)
                rod('Hinge sleeve',axis-.028*F,axis+.028*F,.006,'steel',part,key)
                strut('Door lug',point(a+(b-a)*y,.871,-.003),axis,.004,'steel',part,key)
            # Wheel bay: no exposed holes into the cockpit.
            if not motor:
                def inner(s,v):return self.p(s,j*w*v,self.deck)
                strip('Gear liner',[[point(s,1,-.009),inner(s,1)] for s in ss],'charcoal','gear')
                strip('Wheelhouse roof',[[inner(s,0),inner(s,1)] for s in ss],'slate','gear')
                for s in [a,b]:
                    strip('Wheelhouse end',[[point(s,u,-.004),inner(s,u)] for u in span(0,1,18)],'slate','gear')

    def undercarriage(self):
        s,r,t,small=self.wheels
        p=self.p
        a,b,w,piv,h,amt=self.leg
        self.aperture(a,b,w,False)
        o=p(s,0,r)
        pin=p(piv,0,h)
        joint('strut',pin,Y,rad(amt),'gear','gear',motion=[(0,0),(.772,1),(1,1)])
        self.wheel('wheel',o,r,.101,4,'strut')
        rod('Bearing tube',pin-w*.83*Y,pin+w*.83*Y,.019,'steel','gear','strut',28)
        for j in [-1,1]:
            y=.075*j
            start=pin+y*Y
            end=o+y*Y
            n=(end-start).normalized()
            strut('Oleo',start,end-.115*n,.011,'silvergrey','gear','strut')
            strut('Sliding tube',start+n*.076,end,.009,'silver','gear','strut')
            strut('Fork',end-.021*n,end,.014,'steel','gear','strut')
            strut('Axle cap',end-.015*Y,end+.015*Y,.018,'charcoal','gear','strut')
            strut('Pin mount',pin+j*(w-.012)*Y,pin+j*(w+.012)*Y,.021,'steel','gear')
        rod('Brake disc',o+.053*Y,o+.056*Y,.073,'silvergrey','gear','wheel',28)
        self.anchor['gear']=o
        self.well(t-small-.011,t+small+.011,self.tailw,self.tailz+small+.009)
        self.wheel('tailwheel',p(t,0,self.tailz),small,self.tailw*1.39,9)
        for j in (-1,1):
            a=p(t,j*self.tailw*.92,self.tailz)
            strut('Tail fork',a,a+U*(small+.01)+F*.021,.005,'steel','gear')

    def cabin(self,a,b,base,w):
        # Trim the floor to the local elliptical section. A flat rectangular
        # pan breaks through the underside near the nose and wheel recess.
        end=min(b,self.leg[0]-.004)
        sections=dense(a,end,self.body,63)
        def rim(s,j):
            return self.shell(s,0 if j>0 else pi,-.016)
        def floor(s,j):
            radius,keel,top,sill=self.dims(s)
            z=max(base,keel+.029)
            e=(sill-z)/(sill-keel-.015)
            return self.p(s,j*min(w,(radius-.019)*math.sqrt(max(0,1-e*e))),z)
        for j in (-1,1):
            strip('Tub wall',[[rim(s,j),rim(s,j)-.028*U,floor(s,j)] for s in sections],
                  'slate','cockpit')
        strip('Footwell',[[floor(s,j) for j in (-1,1)] for s in sections],'charcoal','cockpit')
        for s in (a,end):
            strip('Bulkhead',[[floor(s,j),rim(s,j)] for j in [-1,1]],'slate','cockpit')
        # Close the aft deck behind the headrest. The rim follows the
        # fuselage section, leaving space for the bow and gasket.
        d0=b+.007
        strip('Seat fairing',[[self.p(s,j*(self.dims(s)[0]-.005),self.dims(s)[3]-.005) for j in (-1,1)]
              for s in span(end,d0,12)],'slate','cockpit')
        mesh('Rear frame',[self.shell(d0,t,-.002) for t in span(0,pi,48)],
             [tuple(range(48))],'slate','cockpit')
        if getattr(self,'moving_panel',False):return
        for j in (-1,1):
            strut('Glareshield strut',self.p(a+.087,.083*j,self.dims(a)[3]-.037),
                   self.p(a+.262,.086*j,self.dims(a)[3]-.069),.01,'slate','cockpit')

    def pod(self,front,back,fin,trim=None):
        s,r,t,small=self.wheels
        a,b=self.leg[:2]
        if hasattr(self,'nosewheel'):
            x,z,rad0,w0=self.nosewheel
            l=x-rad0-.011
            h=x+rad0+.011
            self.hull(0,l,False,21)
            self.well(l,h,w0,z+rad0+.013)
            self.hull(h,a,False,41)
            self.wheel('nosewheel',self.p(x,0,z),rad0,w0*1.4,9)
            for j in (-1,1):
                o=self.p(x,j*w0*.91,z)
                strut('Fork',o,o+(rad0+.011)*U+.022*F,.006,'steel','gear')
        else:self.hull(0,a,False,57)
        self.hull(b,t-small-.011,False,72)
        self.hull(t+small+.011,fin,False,11)
        self.hull(0,front,True,23)
        if trim:
            self.hull(back,trim[0],True,21)
            self.aperture(*trim,True)
            self.hull(trim[1],fin,True,53)
        else:self.hull(back,fin,True,96)
        for x in (0,fin):
            mesh('End plate',[self.shell(x,t) for t in span(0,tau,72)[:-1]],[tuple(range(72))],'white','fuselage')
        nose=self.p(0,0,self.dims(0)[-1])
        rod('Tow hook socket',nose,nose+.003*F,.021,'sole','fuselage',None,28)
        strut('Release pin',nose+.004*F-.013*Y,nose+.004*F+.013*Y,.003,'silvergrey','fuselage')
        self.undercarriage()

    def empennage(self,base,high,heel,top,root,head,rw,tip,hs,axis,rr,cr,tr,ec):
        # Fin and tailplane use independent leading edge and root stations.
        p=self.p
        x=lambda v:heel+(top-heel)*v
        def origin(u):return p(x(u),0,base+(high-base)*u)
        joint('rudder',origin(0),origin(1)-origin(0),rad(rr),'rudder','vstab')
        def fin(u):
            ch=root+(head-root)*u+.147*max(0,1-u*4.21)**3
            return origin(u)+F*(.006+.75*ch),ch
        def rudder(u):
            ch=(rw+(tip-rw)*u)*(1-.33*max(0,1-u*7.17)**2-.088*u**38)
            return origin(u)-F*(.006+.25*ch),ch
        foil('Fin',[fin(u) for u in span(0,1,52)],-F,Y,'white','vstab',tc=.14)
        foil('Rudder',[rudder(u) for u in span(-.022,1,47)],-F,Y,'white','vstab','rudder',tc=.132)
        z=high-.009
        q=p(axis,0,z)
        joint('elevator',q,Y,rad(23),'elevators','hstab')
        for j in [-1,1]:
            rows=[]
            for t in span(0,1,47):
                ch=cr-(cr-tr)*t-.045*t**18-.045*t**51
                rows.append((q+Y*(j*t*hs/2)+F*(.75*ch+.005),ch))
            foil('Stabilizer',rows,-F,U,'white','hstab',tc=.111)
            rows=[]
            for t in span(.092,1,38):
                ch=ec*(1-.286*t-.394*t**19)
                rows.append((q+Y*(j*t*hs/2)-F*(.006+.25*ch),ch))
            foil('Elevator',rows,-F,U,'white','hstab','elevator',tc=.099)
        self.anchor.update(vstab=origin(.435)+F*.193,hstab=q+F*.132+Y*.652)
        return fin,rudder

    def brake(self,j,tag,start,end,bx,depth,step,stroke,clear=0):
        # Multiple thin blades pack side by side in the low-profile wing.
        # Scaled pairs of levers lift the plates at different rates. Their
        # counter hinges hold the lettering and the cap parallel to the wing.
        a,b=start+.012,end-.142
        count=self.tiers
        angle=rad(step)
        axis=(Y*j-F*(bx(end)-bx(start))/(end-start)).normalized()
        f=axis.cross(U)*j
        gap=(depth*2-.01)/count
        ss=span(a,b,27)
        def point(y):return self.section(y,bx(y),j,1)
        slope=(point(b).z-point(a).z)/(b-a)
        for n in range(count):
            arm_len=stroke*(n+1)/(sin(angle)-slope*(1-cos(angle)))
            key='brake_'+tag+('_'+str(n) if n+1<count else '')
            offset=f*((n-(count-1)/2)*gap+.003)
            for i,t in enumerate((a+.095,b-.339)):
                head=point(t)+offset-f*.006-U*(stroke*.61+.006)
                pivot=head+axis*arm_len
                k=key+'_arm'+str(i)
                joint(k,pivot,f,-j*angle,'spoilers','wing')
                strut('Swivel lever',pivot,head,.0026,'steel','wing',k)
                strut('Pin',head-f*.003,head+f*.008,.0038,'silver','wing',k)
                if not i:joint(key,head,f,j*angle,'spoilers','wing',k)
            recess=getattr(self,'plate_recess',.006)
            strip('Blade',[[point(y)+offset+f*x-U*h for x,h in
                  [(-.00165,recess),(.00165,recess),(.00165,stroke+.004),(-.00165,stroke+.004)]]
                   for y in ss],'scarlet','wing',key,True,True)
            if n+1==count:
                strip('Brake cap',[[self.section(y,bx(y)+t*depth,j,1,h)
                     for t,h in [(-.923,-.004),(-.923,.0006),(.923,.0006),(.923,-.004)]]
                     for y in span(a,end-.008,37)],'white','wing',key,True,True)

    def flaperon(self,j,tag,n,a,b,hinge,flap,up,down,outer=False):
        def pivot(y):return self.section(y,hinge(y),j,0)
        axis=(pivot(b)-pivot(a)).normalized()*j
        name='camber_'+tag+str(n)
        joint(name,pivot(a),axis,-rad(flap),'flaps','wing')
        # A small torque tube keeps the flap channel separate from roll.
        if up:
            o=pivot(a)
            strut('Torque tube',o+axis*j*.025,o+axis*j*.067,.0023,'silvergrey','wing',name)
            key='roll_'+tag+str(n)
            joint(key,pivot(a),axis,rad(up),'ailerons','wing',name,
                  motion=[(-1,-down/up if j==1 else 1),(0,0),(1,1 if j==1 else -down/up)])
        else:key=name
        gap=.006 if outer else .0095
        self.panel_strip('Flaperon' if up else 'Flap',j,span(a+.004,b-(getattr(self,"outer_gap",.004) if b>.94*self.span*.5 else .004),28),
            lambda y:hinge(y)+gap,lambda y:sum(self.section_at(y)[:2]),'white',key,n=12)

    def winglet(self,j,sections):
        # Direction of the foil thickness follows the local cant. Blend a
        # horizontal last rib through a compound radius to the swept tip.
        pts=[]
        for i,(a,b) in enumerate(zip(sections,sections[1:])):
            pts.extend(span(a[0],b[0],10)[:-1])
        pts.append(sections[-1][0])
        def sample(t):return c.profile(sections,t)
        def ring(t):
            y,le,ch,z=sample(t)
            l,h=sample(t-.0002),sample(t+.0002)
            cant=math.atan2(h[3]-l[3],h[0]-l[0])
            norm=U*cos(cant)-Y*(j*sin(cant))
            mid=self.p(le,j*y,z)
            return [mid-F*(x*ch)+norm*ch*(.012*sin(pi*x)+k*d.naca(x,.113))
                    for th in span(0,tau,32)[:-1] for k,x in [(1 if th<pi else -1,(1-cos(th))/2)]]
        strip('Curved winglet',[ring(t) for t in pts],'white','wingtip',None,True,True)
