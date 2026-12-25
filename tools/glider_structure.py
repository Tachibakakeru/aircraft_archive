"""Continuous-section sailplanes. Geometry in metres, datum at nose.
Planforms, sections and control travel come from each aircraft's drawing.
Airfoil ordinates between sections are a display approximation.
"""
from h125_frame import *
import numpy as np

LABELS=dict(canopy=('座艙罩','Canopy','キャノピー'),flaps=('襟翼','Flaps','フラップ'),
            spoilers=('減速板','Air brakes','エアブレーキ'),ailerons=('副翼','Ailerons','補助翼'),
            elevators=('升降舵','Elevators','昇降舵'),rudder=('方向舵','Rudder','方向舵'),
            gear=('主起落架','Main gear','主脚'),wheels=('機輪旋轉','Wheel rotation','車輪回転'),
            mast=('收回電動馬達','Stow motor','モーター収納'))
SIGNED=('ailerons','elevators','rudder')
def timeline(ch):
    if ch=='canopy':return [(0,0),(3,0),(3.51,1),(4,0)]
    if ch=='gear':return [(0,0),(1,1),(1.5,1),(2.5,0),(4,0)]
    if ch=='mast':return [(0,0),(1.1,0),(2.1,1),(2.9,1),(3.9,0),(4,0)]
    if ch=='wheels':return [(0,0),(.92,1),(4,1)]
    if ch in SIGNED:return [(0,0),(.8,1),(1.35,0),(1.9,-1),(2.7,0),(4,0)]
    return [(0,0),(.8,1),(1.9,.4),(2.7,0),(4,0)]

def key_demo(tracks=timeline):
    bpy.context.scene.render.fps=60
    for k,r in d.RIG.items():
        ob=r['object']
        ob.animation_data_clear()
        if 'rpm' in r:
            track=[(0,0),(1,60/abs(r['rpm'])),(4,60/abs(r['rpm']))]
        else:
            track=[]
            knots=r.get('motion',[(-1,-1),(0,0),(1,1)])
            seq=tracks(r['channel'])
            for (t,a),(u,b) in zip(seq,seq[1:]):
                track.append((t,np.interp(a,*zip(*knots))))
                if a!=b:
                    track.extend(sorted((t+(u-t)*(q-a)/(b-a),v) for q,v in knots if min(a,b)<q<max(a,b)))
            track.append((4,np.interp(seq[-1][1],*zip(*knots))))
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,v in track:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(ob)
    return 241

def strut(name,p,q,width,col,part,j=None):
    rod(name,p,q,width,col,part,j,12)

def nut(p,axis,r,mat,part,j=None):
    rod('Fastener',p-axis*r*.32,p+axis*r*.32,r,mat,part,j,12)

def dense(a,b,knots,n):
    return sorted(set(span(a,b,n))|{t[0] for t in knots if a<t[0]<b})

class Glider:
    def __init__(self,stage):
        init(stage,self.L)
        self.anchor={}
        for name,rgb in dict(orange=(.972,.093,.014),charcoal=(.036,.042,.051),
                             buckle=(.453,.482,.51),belt=(.29,.325,.377),
                             rubber=(.016,.018,.021),slate=(.103,.127,.159),
                             cobalt=(.012,.089,.32),scarlet=(.78,.023,.016),
                             lining=(.228,.268,.301)).items():
            d.M[name]=c.material(name,rgb,.12)
        tint=d.M['tint']
        tint.diffuse_color=(.167,.268,.31,.276)
        bs=tint.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Alpha'].default_value=.276
        bs.inputs['Base Color'].default_value=(.167,.268,.31,1)

    def p(self,s,y,h):return Vector((.5*self.L-s,y,h))
    @lru_cache(maxsize=10000)
    def dims(self,s):return c.profile(self.body,s)
    def shell(self,s,t,o=0):
        w,b,h,rim=self.dims(s)
        # Two halves share a tangent at the canopy sill. A raised rim
        # near the instrument bow keeps the transparent shell taut.
        return self.p(s,(w+o)*cos(t),rim+((h-rim if sin(t)>=0 else rim-b)+o)*sin(t))

    def hull(self,a,b,up,n,material='white'):
        t0=0 if up else pi
        strip('Crown' if up else 'Keel',[[self.shell(s,t) for t in span(t0,t0+pi,48)]
               for s in dense(a,b,self.body,n)],material,'fuselage')
    def well(self,a,b,w,ceiling,apron=None):
        # Cut the opening in the lower half and return the edge to the
        # internal liner, including both transverse ends.
        ss=span(a,b,36)
        for j in [-1,1]:
            def lip(s,v=1,o=0):
                return self.shell(s,1.5*pi+math.asin(j*w*v/self.dims(s)[0]),o)
            def corner(s,v):
                return self.p(s,j*w*v,ceiling)
            strip('Wheel shoulder',[[self.shell(s,t) for t in span(1.5*pi+math.asin(j*w/self.dims(s)[0]),(1.5+j*.5)*pi,21)]
                 for s in ss],'white','fuselage')
            strip('Wheel recess',[[lip(s),corner(s,1)] for s in ss],'charcoal','gear')
            for s in [a,b]:
                strip('Wheel bulkhead',[[lip(s,v),corner(s,v)] for v in span(0,1,16)],'charcoal','gear')
            if apron:
                # Blended cheek fairings and a dark flexible lip.
                def point(s,v):
                    h,r=c.profile(apron,s)
                    v0=w+.006
                    y=(1-v)*v0+v*r
                    q=self.shell(s,1.5*pi+math.asin(j*y/self.dims(s)[0]))
                    q.z=h+(q.z-h+.004)*v**2
                    return q
                ss1=dense(a,b,apron,48)
                strip('Wheel spat',[[point(s,v) for v in span(0,1,15)] for s in ss1],'white','gear')
                strip('Flexible seal',[[point(s,0),lip(s)] for s in ss1],'rubber','gear')
        strip('Wheel house cover',[[self.p(s,j*w,ceiling) for j in [-1,1]] for s in ss],'slate','gear')

    def wheel(self,k,o,r,w,cycles,parent=None):
        joint(k,o,Y,tau*cycles,'wheels','gear',parent)
        tire('Main tyre' if k=='wheel' else 'Tyre',o,r,w,k,sides=getattr(self,'tyre_segments',32))
        for j in (-1,1):
            for angle in span(0,tau,6)[:-1]:
                a=o+(F*cos(angle)+U*sin(angle))*r*.388
                nut(a+Y*(j*w*.517),Y,.039*r,'rubber','gear',k)
            nut(o+Y*(j*w*.572),Y,r*.145,'steel','gear',k)
        return k

    def hood(self,k,a,b,pivot,axis,angle,vent=None):
        joint(k,pivot,axis,rad(angle),'canopy','cockpit')
        # End bows follow the shell. The vent panel runs on two rails.
        def glazing(s,t,e=0):
            return self.shell(s,t,e)
        left=a+.012
        right=b-.012
        ss=dense(left,right,self.body,56)
        strip('Blown canopy',[[glazing(s,t) for t in span(.047,pi-.047,58)] for s in ss],'tint','windshield',k)
        for s in [a,b]:
            l,r=(a,left+.008) if s==a else (right-.008,b)
            strip('Composite bow',[[glazing(s0,t,o) for t in span(.021,pi-.021,64)] for s0,o in
                [(l,-.016),(l,.001),(r,.001),(r,-.016),(l,-.016)]],'white','cockpit',k)
            rail('Bow gasket',[glazing(r if s==a else l,t,-.004) for t in span(.046,pi-.046,46)],.006,'rubber','cockpit',k)
        for j in [1,-1]:
            at=0 if j==1 else pi
            strip('Sill',[[glazing(s,at+j*t,o) for t,o in [(.029,-.012),(.029,.001),(.06,.001),(.06,-.012)]]
                          for s in dense(a,b,self.body,45)],'white','cockpit',k,True)
            rail('Sill seal',[glazing(s,at-j*.021,-.005) for s in ss],.004,'rubber','cockpit')
        if not vent:return
        s0,s1=vent
        # Port sliding window, upper balance slot and knob.
        for t in [.203,.542]:
            rail('Vent track',[glazing(s,t,.006) for s in span(s0-.095,s1+.053,18)],.005,'silvergrey','windshield',k)
        for s in [s0,s1]:
            rail('Vent edge',[glazing(s,t,.006) for t in span(.203,.542,16)],.0035,'steel','windshield',k)
        patch('Sliding pane',glazing,s0,s1,.21,.536,'tint','windshield',k,.006,15,13)
        nut(glazing(s1-.023,.365,.015),Y,.016,'silvergrey','windshield',k)

    def mark(self,text,fn,col,part='fuselage',key=None):
        # Subdivide only type outlines that will be draped over compound
        # curvature. Straight chords on a convex tail otherwise sink in.
        import bmesh
        stencil(text,lambda a,b:Vector((a,b,0)),col,part,key)
        ob=d.OBJECTS[-1]
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        for threshold in (.231,.124,.092,.076):
            edges=[e for e in bm.edges if e.calc_length()>threshold]
            if not edges:continue
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        for v in bm.verts:v.co=fn(v.co.x,v.co.y)
        bm.to_mesh(ob.data)
        bm.free()

    def cabin(self,a,b,base,w):
        # Recessed tub with a continuous lip below each canopy.
        ss=span(a,b,42)
        for j in (-1,1):
            def at(s):return self.shell(s,0 if j==1 else pi,-.012)
            strip('Tub wall',[[at(s),at(s)-.036*U,self.p(s,j*w,base)] for s in ss],'slate','cockpit')
        strip('Footwell',[[self.p(s,j*w,base) for j in [-1,1]] for s in ss],'charcoal','cockpit')
        for s in [a,b]:
            strip('Bulkhead',[[self.p(s,j*w,base),self.shell(s,0 if j==1 else pi,-.013)] for j in [-1,1]],'slate','cockpit')

    def seat(self,s,h,w,rake=.368):
        v=U*cos(rake)-F*sin(rake)
        f=F*cos(rake)+U*sin(rake)
        def cushion(label,o,axis,u,dx,dy,dz,col):
            pad(label,o,axis,Y,u,dx,dy,dz,col,'cockpit')
        a=self.p(s,0,h)
        b=a-.172*F+v*.218
        cushion('Pan',a,F,U,.221,w,.034,'charcoal')
        cushion('Backrest',b,f,v,.029,w*.921,.211,'lining')
        cushion('Headrest',b+v*.249,f,v,.038,w*.508,.065,'slate')
        for j in (-1,1):
            cushion('Bolster',a+Y*(j*w*.914)+.042*U,F,U,.219,w*.101,.056,'slate')
            o=b+f*.034+Y*(j*.066)
            cushion('Harness',o,f,v,.003,.021,.192,'belt')
            cushion('Harness adjuster',o+f*.006+.087*v,f,v,.006,.024,.015,'buckle')
            cushion('Webbing',a+Y*(j*w*.504)+U*.045,F,U,.021,w*.398,.005,'belt')
        nut(a+.063*U,U,.031,'steel','cockpit')
        nut(a+.076*U,U,.017,'scarlet','cockpit')
        grip=a+F*.245+U*.19
        strut('Control',a+F*.274-U*.027,grip,.012,'steel','cockpit')
        strut('Grip',grip-U*.025,grip+U*.058,.019,'rubber','cockpit')
        nut(grip+U*.059,U,.011,'scarlet','cockpit')
        for j,col in ((1,'blue'),(-1,'gold')):
            b=a+F*.052+Y*(j*(w+.037))+U*.182
            strut('Handle',b,b+F*.096,.012,col,'cockpit')
            strut('Handle mount',b,b-.118*U,.006,'steel','cockpit')

    def panel(self,s,z,w,j=None,digital=False):
        # The panel faces aft. The trainer's front one is part of the hood.
        p=self.p(s,0,z)
        def circle(name,o,r,x,y,color):
            rod(name,o+F*x,o+F*y,r,color,'cockpit',j,24)
        pad('Instrument hood',p+.056*F,F,Y,U,.063,w,.119,'rubber','cockpit',j)
        pad('Panel plate',p,F,Y,U,.008,.952*w,.108,'charcoal' if digital else 'slate','cockpit',j)
        for i,(y,h,rad0) in enumerate([(-.49,.035,.04),(0,.051,.036),(.49,.037,.041),
                                        (-.435,-.047,.029),(.029,-.036,.039),(.508,-.048,.032)]):
            o=p+y*w*Y+h*U
            if digital and i in [1,4]:
                if i==4:continue
                pad('Display',p-.011*F,F,Y,U,.005,.045,.078,'screen','cockpit',j)
                pad('Sky',p-.018*F+.039*U,F,Y,U,.001,.042,.033,'blue','cockpit',j)
                continue
            r=min(rad0,w*.214)
            circle('Bezel',o,r,-.014,-.007,'steel')
            circle('Dial',o,r*.91,-.016,-.014,'sole')
            for q in span(0,tau,10)[:-1]:
                v=Y*cos(q)+U*sin(q)
                rod('Graduation',o+v*(.71*r)-F*.017,o+v*(.842*r)-F*.017,.00096,'white','cockpit',j,5)
            v=Y*cos(i*2.51)+U*sin(i*2.51)
            strut('Needle',o-.018*F-.25*r*v,o-.018*F+.694*r*v,.00143,'white','cockpit',j)
            circle('Axis',o,.0042,-.02,-.017,'scarlet')
        for y in [-1,1]:
            circle('Screw',p+Y*(w*.79*y)+.074*U,.006,-.011,-.006,'steel')

    def finish(self,id,title,**opts):
        for ob in d.OBJECTS:ob['modelLabel']=True
        prepare_skin()
        ctrls=[(k,tr(*v),-1 if k in SIGNED else 0) for k,v in LABELS.items()
               if any(r['channel']==k for r in d.RIG.values())]
        d.export_model(id,id,'SKY ARCHIVE / '+title,ctrls,self.anchor,key_demo,
                       takeoff=dict(sailplane=self.span*12/self.L,rigidBatches=True,
                                    overall=self.L,revision=3,**opts))
        if d.ROOT==QA:
            from build_airframe_batch import prune_quantized_faces
            prune_quantized_faces(QA/'models'/(id+'.json'))

    def section(self,y,station,side,k,extra=0):
        le,ch,z,tc,cam,inc=self.section_at(y)
        f=max(0,min(1,(station-le)/ch))
        return self.p(station,side*y,z+ch*((.26-f)*inc+cam*sin(f*pi)+
                           k*max(.0011,d.naca(f,tc)))+extra)

    def panel_strip(self,name,j,ys,a,b,mat='white',key=None,part='wing',top=1,base=-1,n=16):
        # Use the same x and y section datums for both lips and trough.
        ring=[]
        for y in ys:
            l=a(y) if callable(a) else a
            r=b(y) if callable(b) else b
            ring.append([self.section(y,l+(r-l)*(.5-.5*cos(t)),j,k)
                         for k,aa,bb in [(top,0,pi),(base,pi,0)] for t in span(aa,bb,n)])
        strip(name,ring,mat,part,key,True,True)

    def brake(self,j,tag,start,end,bx,depth,step,stroke,clear=.029):
        # Two equal swivel levers and a counter-rotating blade. Behind
        # the paddle there is a lined recess, not a continuous top skin.
        axis=(Y*j-F*(bx(end)-bx(start))/(end-start)).normalized()
        f=axis.cross(U).normalized()*j
        a=start+.011
        b=end-.131
        height=stroke+clear
        delta=self.section(b,bx(b),j,1)-self.section(a,bx(a),j,1)
        slope=delta.z/(b-a)
        # Account for the change in wing elevation over the inboard swing.
        angle=rad(step)
        length=height/(sin(angle)-(1-cos(angle))*slope)
        blade='brake_'+tag
        for i,t in enumerate([a+.089,b-.29]):
            arm=blade+'_arm'+str(i)
            head=self.section(t,bx(t),j,1)-U*(.74*stroke)-f*.011
            pivot=head+axis*length
            joint(arm,pivot,f,-j*angle,'spoilers','wing')
            strut('Swivel lever',pivot,head,.006,'steel','wing',arm)
            strut('Bearing',pivot-.009*f,pivot+.009*f,.009,'silvergrey','wing',arm)
            strut('Pin',head-.007*f,head+.014*f,.008,'silvergrey','wing',arm)
            if not i:joint(blade,head,f,j*angle,'spoilers','wing',arm)
        def lip(y):return self.section(y,bx(y),j,1)
        def wall(y):return lip(y)+f*.003
        ts=span(a,b,24)
        strip('Blade',[[wall(y)-U*z+f*x for z,x in
            [(.006,.003),(.006,-.003),(stroke,-.003),(stroke,.003)]] for y in ts],
              'scarlet','wing',blade,True,True)
        strip('Brake cap',[[self.section(y,bx(y)+t*depth,j,1,h)
                            for t,h in [(-.88,-.006),(-.88,.0006),(.88,.0006),(.88,-.006)]] for y in span(a,end-.011,32)],
              'white','wing',blade,True,True)
        rail('Pushrod',[lip(t)-U*(stroke*.74)-f*.025 for t in [a+.05,b-.173]],.004,'silver','wing')
        for t in [a+.07,b-.07]:
            strut('Blade stiffener',wall(t)+.006*f-U*.01,wall(t)+.006*f-U*(stroke-.002),.004,'red','wing',blade)
        for side in (-1,1):
            rail('Brake box seal',[self.section(y,bx(y)+side*depth,j,1) for y in ts],.0015,'slate','wing')

    def braked_box(self,j,tag,ys,a,b,bx,depth,step,stroke,back,clear=.029):
        le=lambda y:self.section_at(y)[0]
        pre=lambda y:bx(y)-depth
        aft=lambda y:bx(y)+depth
        for lo,hi,hole in [(ys[0],a,False),(a,b,True),(b,ys[-1],False)]:
            points=[lo]+[y for y in ys if lo<y<hi]+[hi]
            if hole:
                self.panel_strip('Forward spar',j,points,le,pre,n=22)
                self.panel_strip('Brake well',j,points,pre,aft,'white',top=-.86,n=3)
                strip('Brake well liner',[[self.section(y,bx(y)+depth*t,j,-.847)
                      for t in span(-.986,.986,5)] for y in points],'charcoal','wing')
                self.panel_strip('Rear spar',j,points,aft,back,n=15)
            else:
                self.panel_strip('Main spar',j,points,le,back,n=31)
        self.brake(j,tag,a,b,bx,depth,step,stroke,clear)
