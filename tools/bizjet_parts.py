"""Business jet fittings, in metres. Airframe datums live in each drawing."""
from turbine_single import *

def jet_clock(ch):
    if ch in ('roll_trim','trim','yaw_trim'):return timeline('ailerons')
    if ch=='flaps':return timeline('spoilers')
    if ch=='fan_cowl':return [(0,0),(1.21,0),(1.88,1),(2,1),(2.64,0),(4,0)]
    if ch=='ground':return [(0,0),(.3,1),(.62,0),(4,0)]
    return turbine_track(ch)

def part_ring(name,fn,stations,mat,key=None,steps=40,cap=False):
    strip(name,[[fn(t,a) for a in span(0,tau,steps)[:-1]] for t in stations],
        mat,'engine',key,True,cap)

def bars(name,corners,mat,part='fuselage',key=None):
    mesh(name,corners,[tuple(range(len(corners)))],mat,part,key)

class Jet(Turbine):
    signed=(*Turbine.signed,'roll_trim')
    labels=dict(Turbine.labels,
        fan_cowl=('風扇整流罩','Fan cowls','ファンカウル'),
        cargo_aft=('後貨艙門','Cargo door','貨物ドア'),
        cargo_fwd=('前行李艙門','Forward baggage doors','前方荷物ドア'),
        spoilers=('多功能擾流板','Multifunction spoilers','多機能スポイラー'),
        ground=('地面擾流板','Ground spoilers','地上スポイラー'),
        trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'),
        roll_trim=('副翼配平片','Aileron trim tab','エルロントリム'),
        reverse=('反推裝置','Thrust reversers','逆推力装置'))
    tyre_segments=48
    cycles=5
    def base_paint(self,**more):
        self.metals()
        palette=dict(satin=(.569,.626,.725),chrome=(.628,.711,.761),
                     titanium=(.193,.197,.208),gunmetal=(.062,.081,.094),
                     inkblue=(.006,.017,.042),stainless=(.727,.754,.781))
        for k,v in {**palette,**more}.items():d.M[k]=c.material(k,v,.43)
    def fan_stage(self,tag,o,r,n,rpm,*,swirl=False,sweep=.18,cone=.288,finish='gunmetal'):
        # Offset root and curved edges, camber and stagger vary with radius.
        k='fan_'+tag
        spin(k,o,-F,rpm,'engine')
        def nose(t,a):
            return o+r*((.7-.832*t)*F+cone*sin(1.57*t)**.763*(cos(a)*Y+sin(a)*U))
        part_ring('Fan cone',nose,span(.001,1,13),finish,k,32,True)
        if swirl:
            strip('Spinner spiral',[[nose(t,t*tau*1.42+q)+.0027*F for q in (-.116,.116)]
                for t in span(.052,.69,67)],'white','engine',k)
        for i in range(n):
            a=i*tau/n
            def point(t,u):
                w=.244+t*.751
                phi=a+t*sweep-u*(tau/n)*(.988-.241*t)
                x=.122+.061*t-u*(.421-.24*t)-.098*t*t+.064*sin(pi*u)
                return o+r*(w*(Y*cos(phi)+U*sin(phi))+F*x)
            strip('Fan blade',[[point(t,u) for u in span(0,1,4)] for t in span(0,1,8)],
                  'silvergrey' if i%2 else 'titanium','engine',k)
            strip('Blade leading edge',[[point(t,u)+F*.0019 for u in (0,.046)]
                    for t in span(.098,1,8)],'silver','engine',k)
        rod('Fan shadow',o-r*.482*F,o-r*.498*F,r*1.012,'jet','engine',None,40)
        rod('Drive',o-r*.106*F,o-r*.655*F,r*.161,'titanium','engine',None,24)
    def cowl_access(self,tag,j,s0,s1,skin,axis,depth,mat,open_angle=74,bottom=-1.01,top=1.12):
        # Outer cowl peels away from a fixed case with pipes and clamp bands.
        k='cover_'+tag
        joint(k,axis,F,j*rad(open_angle),'fan_cowl','engine')
        def cover(u,v,o=0):
            return skin(s0+.008+u*(s1-s0-.016),bottom+.014+v*(top-bottom-.028),o)
        for lo,hi in ((-pi/2,bottom),(top,pi*1.5)):
            strip('Inner cowl',[[skin(s,t) for t in span(lo,hi,round((hi-lo)*9))]
                  for s in span(s0,s1,11)],mat,'engine')
        sheet('Engine cover',cover,mat,'engine',k,9,21)
        sill(cover,'Heat shield lip','engine',k)
        for t in (.121,.863):
            u=axis-F*((s1-s0)*(t-.5))
            rod('Cowl pin',u+.041*F,u-.041*F,.007,'alloy','engine')
            rod('Cowl ear',u,cover(t,.954,-.012),.0045,'silver','engine',k)
            rod('Latch',cover(t,.068,.003),cover(t+.06,.068,.003),.007,'chrome','engine',k)
        for depth1,mat1,s2,s3 in [(depth,'gunmetal',s0,s1)]+[
            (.869*depth,'alloy',s-.013,s+.013) for s in span(s0+.05,s1-.03,4)]:
            part_ring('Casing',lambda s,t:skin(s,t,-depth1),[s2,s3],mat1,None,34,False)
        for i in range(6):
            rail('Line',[skin(s0+t*(s1-s0),-.694+.248*i+.106*sin(t*5),-.59*depth)
                for t in (0,.178,.567,.733,.863,1)],.005,'chrome' if i%3 else 'bronze','engine')
    def section_band(self,j,a,b,lo,hi,col,nu=9,nv=14,part='fuselage',k=None):
        def section(u,v):
            s=a+(b-a)*u
            l=lo(s) if callable(lo) else lo
            h=hi(s) if callable(hi) else hi
            return self.sk(j,s,l+(h-l)*v)
        sheet('Pressure shell',section,col,part,k,nu,nv)
    def trim_band(self,j,a,b,lower,upper,col,key=None,offset=.006,nu=25,nv=3):
        def stripe(u,v):
            s=a+(b-a)*u
            h=lower(s)*(1-v)+upper(s)*v
            return self.sk(j,s,self.vert(s,h),offset)
        sheet('Livery',stripe,col,'fuselage',key,nu,nv)
    def display_well(self,s,z,layout):
        b=self.p(s,0,z)
        squash('Coaming',b+F*.114,.135,.626,.166,'carbon')
        for y,h,w,r in layout:
            self.garmin(s,y,z+h,w,r)
        for j in (-1,1):
            for i in range(7):
                v=b+Y*j*(.059+i*.067)+.163*U
                rod('FCU selector',v+.026*F,v-.006*F,.012,'alloy' if i%2 else 'carbon','cockpit')

    def jet_spoiler(self,j,tag,a,b,x0,x1,key,ch,angle,finish='white',air_travel=None,setback=.014):
        # Cut into the skin. Fixed bottom sheet, exposed ribs and ram;
        # hinge upper lip and moving blade use the same chord stations.
        def pre(y):return x0(y)+.013
        def at(y):return self.section(y,pre(y),j,1,-.006)
        ax=j*(at(b)-at(a)).normalized()
        limits=([(0,0),(.7,air_travel/angle),(1,1)] if air_travel is not None
                 else [(0,0),(.5,20/35),(1,1)] if angle==35 else None)
        joint(key,at(a),ax,rad(angle),ch,'wing',motion=limits)
        ys=span(a,b,7)
        self.panel_strip('Spoiler pocket',j,ys,x0,x1,'steel',top=-.63,n=6)
        self.panel_strip('Speed brake',j,ys,lambda y:pre(y)+.011,x1,finish,key,base=.726,n=7)
        for f in (.05,.29,.51,.729,.948):
            y=a+(b-a)*f
            v=self.section(y,pre(y),j,-.568)
            w=self.section(y,x1(y),j,-.563)
            radius=(at(y)-v).length
            if f!=.51:rod('Pocket rib',v,w,.009,'alloy','wing',None,7)
            if f in (.05,.948):
                control_bearing(at(y),ax,F,key,'wing',r=.0045)
            if f==.51:
                # Swivel cylinder at the forward spar. Travel measured
                # along the ray to the driven eye in its rotated frame.
                joint_axis=at(a)
                mount=v.lerp(w,.094)+.013*U
                tip=self.section(y,.57*x1(y)+.43*pre(y),j,.769,-setback)
                # Put both eyes into the same plane normal to the hinge.
                tip-=ax*(tip-mount).dot(ax)
                line=(tip-mount).normalized()
                def path(t):
                    q=joint_axis+Matrix.Rotation(rad(angle*t),3,ax)@(tip-joint_axis)-mount
                    return math.atan2(line.cross(q).dot(ax),line.dot(q)),q.length-(tip-mount).length
                phi,dx=path(1)
                seq=[(t,t if angle!=35 else float(np.interp(t,[0,.5,1],[0,20/35,1]))) for t in span(0,1,14)]
                if air_travel is not None:
                    seq=[(t,float(np.interp(t,[0,.7,1],[0,air_travel/angle,1]))) for t in span(0,1,30)]
                sleeve=key+'_jack'
                rodkey=key+'_ram'
                joint(sleeve,mount,ax,phi,ch,'wing',motion=[(t,path(f)[0]/phi) for t,f in seq])
                slide(rodkey,ch,'wing',line*dx,sleeve,[(t,path(f)[1]/dx) for t,f in seq])
                rod('Barrel',mount,mount+.851*(tip-mount),.01,'gunmetal','wing',sleeve,9)
                rod('Piston',mount+.278*(tip-mount),tip,.005,'chrome','wing',rodkey,8)
                rod('Top eye',tip-ax*.012,tip+ax*.012,.009,'alloy','wing',key,9)
                rod('Clevis',tip,tip+(.013+setback)*U,.008,'slate','wing',key,8)
                rod('Bottom eye',mount-ax*.019,mount+ax*.019,.011,'silvergrey','wing',None,8)

    @staticmethod
    def fowler_scissors(j,tag,idx,o,center,axis,k,q,offset=.124):
        # The links fold around the vane. No straight exposed flap rail.
        rod('Vane link',o-.102*F,o-.111*F-.198*U,.013,'alloy','wing',q)
        for side,key,s in [(1,k,.27),(-1,q,.102)]:
            # Two unequal links in a plane normal to the driving
            # shaft. Recover the knee by intersecting the two arcs.
            drive=d.RIG[key]
            prefix='scissors_'+tag+str(idx)+('A' if key==k else 'V')
            v=o-s*F-.219*U
            tip=v+side*j*offset*axis
            mount=o+.219*F-.252*U
            mount+=axis*(tip-mount).dot(axis)
            def elbow(t):
                delta=center+Matrix.Rotation(drive['angle']*t,3,axis)@(tip-center)
                return delta+drive['travel']*t-mount
            length=max(elbow(t).length for t in span(0,1,30))+.009
            first=.54*length
            second=length-first
            def arm(t):
                ray=elbow(t)
                h=(ray.length_squared+first**2-second**2)/(2*ray.length)
                v=ray.normalized()
                u=v*h+axis.cross(v)*math.sqrt(max(0,first**2-h*h))
                return u,ray-u
            firstkey=prefix+'0'
            lastkey=prefix+'1'
            w,z=arm(0)
            def angles(t):
                a1,b1=arm(t)
                def angle(x,y):return math.atan2(axis.dot(x.cross(y)),x.dot(y))
                return angle(w,a1),angle(z,b1)-angle(w,a1)
            for i,(h,o1,parent) in enumerate([(firstkey,mount,None),(lastkey,mount+w,firstkey)]):
                beta=angles(1)[i]
                joint(h,o1,axis,beta,'flaps','wing',parent,
                      motion=[(v,angles(v)[i]/beta) for v in span(0,1,26)])
            rod('Fixed fork',o+.22*F-.25*U,mount,.012,'silver','wing',None,8)
            rod('Flap foot',v,tip,.011,'steel','wing',key,9)
            rod('First arm',mount,mount+w,.014,'slate','wing',firstkey,9)
            rod('Second arm',mount+w,mount+w+z,.011,'chrome','wing',lastkey,9)
            rod('Elbow',mount+w-.022*axis,mount+w+.022*axis,.013,'steel','wing',firstkey,10)

    def linkage(self,j,tag,origin,axis,*,stations=(2.175,3.052,3.913),
                full=50.,detents=(.314,),gain=1.,finish='obsidian',dark='basalt',inputs=None):
        # Solve two constant-length links against the rotating coupler.
        # Complex coordinates run aft and up in a plane normal to the hinge.
        import cmath
        pa=.035-.083j
        pb=-.005-.119j
        a=.0557-.14918j
        b=.02093-.16808j
        def path(t):
            theta=-rad(full*t)
            w=cmath.exp(1j*theta)
            c=b-(pb-pa)*w-a
            d=(abs(c)**2+abs(pa-a)**2-abs(pb-b)**2)/(2*abs(c))
            r=(d+1j*math.sqrt(abs(pa-a)**2-d*d))*c/abs(c)
            phi=cmath.phase(r/(pa-a))
            return phi,cmath.phase((a+r+(pb-pa)*w-b)/(pb-b)),theta-phi
        def at(o,k,offset=0):
            rear=(F.dot(axis)*axis-F).normalized()
            up=axis.cross(rear)
            return o+gain*(rear*k.real+up*k.imag)+offset*axis
        h,k,q='beam_'+tag,'rocker_'+tag,'flap_'+tag
        for i,(name,center,parent) in enumerate(((h,a,None),(k,b,None),(q,pa,h))):
            ang=path(1)[i]
            def handle(t):
                if inputs is None:return t
                return float(np.interp(t,[0,*detents,1],[0,*inputs,1]))
            joint(name,at(origin,center),axis,ang,'flaps','wing',parent,
                motion=[(handle(t),path(t)[i]/ang) for t in sorted(span(0,1,64)+list(detents))])
        for y in stations:
            base=origin+axis*((j*y-origin.y)/axis.y)
            for off,u,v,key in ((.022,a,pa,h),(-.022,b,pb,k)):
                foot=at(base,u,off)
                end=at(base,v,off)
                head=at(base,.059-.048j,off)
                rod('Fixed lug',foot,at(base,-.094-.188j,off),.009,'steel','wing')
                rod('Bearing pin',foot-.012*axis,foot+.012*axis,.01,'chrome','wing')
                rod('Crank',foot,end,.0076,'alloy','wing',key)
                rod('Coupler lug',end,head,.007,'titanium','wing',q)
                rod('Flap post',head,at(base,.058,off),.006,'alloy','wing',q)
                rod('Drive pin',end-axis*.012,end+axis*.012,.009,'slate','wing',q)
            def bulb(x):
                w=gain*.035*max(.015,1-((x+.104)/.266)**2)**.661
                o=at(base,x-.215j)
                return [o+w*(Y*cos(t)+U*.89*sin(t)) for t in span(0,tau,16)[:-1]]
            strip('Track fairing',[bulb(x) for x in span(-.368,.16,17)],finish,'wing',None,True,True)
            rod('Track',at(base,-.143-.197j),at(base,-.143-.031j),.018,dark,'wing')
            rod('Beam',at(base,-.105-.198j),at(base,.06-.198j),.011,'steel','wing')
        return q

    def optimize(self):
        # Match the tessellation of lamps and seat cushions to their scale.
        # Preserve the skin and the entire mechanism at full resolution.
        import bpy
        work=[]
        for ob in d.OBJECTS:
            name=ob.name.split('.')[0]
            if name in ('LED housing','LED light','Landing light','Port','Light cover','Position light','Strobe','LED','Tail beacon'):
                ratio=.14
            elif name in ('Seat plinth','Seat','Backrest','Centre pad','Headrest','G3X bezel','Step','Anti skid'):
                ratio=getattr(self,'seat_ratio',.30) if name in ('Seat plinth','Seat','Backrest','Centre pad','Headrest') else .30
            elif name=='Inspection port' and hasattr(self,'port_ratio'):
                ratio=self.port_ratio
            else:continue
            mod=ob.modifiers.new('Interior and lighting','DECIMATE')
            mod.ratio=ratio
            work.append((ob,mod))
        graph=bpy.context.evaluated_depsgraph_get()
        updates=[(ob,mod,bpy.data.meshes.new_from_object(ob.evaluated_get(graph),depsgraph=graph)) for ob,mod in work]
        for ob,mod,me in updates:
            old=ob.data
            ob.modifiers.remove(mod)
            ob.data=me
            if old.users==0:bpy.data.meshes.remove(old)
