"""Piston singles. Common gear hardware, powerplant and demo clock.
The control and loading datums belong to each airframe module.
"""
from racing_glider import *
from glider_structure import LABELS, SIGNED, timeline, key_demo

def track(ch):
    if ch=='engine_access':return [(0,0),(1.22,0),(1.8,1),(2,1),(2.65,0),(4,0)]
    if ch=='reverse':return [(0,0),(2.75,0),(2.86,1),(2.98,0),(4,0)]
    if ch in ('flaps','steer','trim','roll_trim'):return timeline('ailerons')
    if ch in ('cabin_doors','cargo_aft','canopy'):return timeline('canopy')
    return timeline(ch)

def squash(name,o,x,y,z,col,part='cockpit',key=None,tilt=0):
    f=F*cos(tilt)+U*sin(tilt)
    pad(name,o,f,Y,f.cross(Y),x,y,z,col,part,key)

class Tourer(Racer):
    tyre_segments=64
    cycles=5
    def finish_aircraft(self,id,title,*,clock=track,fixed=True,engines=1,**spec):
        for ob in d.OBJECTS:ob['modelLabel']=True
        prepare_skin()
        labels=dict(LABELS,steer=('前輪轉向','Nose steering','前輪操向'),
             pitch=('槳距','Blade pitch','プロペラピッチ'),
             engine_access=('上整流罩拆卸','Remove upper cowling','上部カウルの取り外し'),
             cabin_doors=('左右艙門','Cabin doors','左右のドア'),
             cargo_aft=('行李艙門','Baggage hatch','手荷物室扉'),
             trim=('配平片','Trim tab','トリムタブ'))
        labels.update(self.labels)
        ctrls=[(k,tr(*v),-1 if k in self.signed else 0) for k,v in labels.items()
               if any(r['channel']==k for r in d.RIG.values())]
        d.export_model(id,id,'SKY ARCHIVE / '+title,ctrls,self.anchor,lambda:key_demo(clock),
            takeoff=dict(revision=5,overall=self.L,rigidBatches=True,engines=engines,wheelCycleTurns=self.cycles,
                         wheelRadius=self.r*12/self.L,viewExtent=round(6.12*self.span/self.L,4),
                         fixedGear=fixed,**spec))
        if d.ROOT==QA:
            from build_airframe_batch import prune_quantized_faces
            prune_quantized_faces(QA/'models'/(id+'.json'))

    def spat(self,o,r,key=None):
        # Wheel pants. Shell with an open arch in its belly, shaped cheeks,
        # exposed sidewall and bolted axle covers. Width is independent of radius.
        outline=[(-1.28,.013,-.053,.043),(-1.21,.052,-.273,.334),
             (-1,.089,-.405,.669),(-.57,.115,-.526,1.037),(0,.124,-.557,1.15),
             (.53,.115,-.446,1.025),(1.17,.089,-.231,.827),
             (1.76,.059,-.084,.736),(2.116,.018,.036,.711)]
        ss=dense(-1.28,2.116,outline,44)
        def point(s,j,t):
            w,b,h=c.profile(outline,s)
            return o+Y*(j*w*cos(t))-F*(r*(s+.123*sin(t)))+U*(r*(b+h+(h-b)*sin(t))/2)
        for j in [-1,1]:
            def cut(s):return -1.57079+.934*min(1,max(0,(s+1.235)/.18),max(0,(1.234-s)/.18))
            strip('Wheel spat',[[point(s,j,t) for t in span(cut(s),pi/2,24)] for s in ss],
                    'white','gear',key)
            rail('Spat lip',[point(s,j,cut(s)) for s in ss],.003,'slate','gear',key)
            for x in (-.025,.025):
                a=o+F*x+j*Y*.119
                rod('Axle cover',a-.01*j*Y,a+.004*j*Y,.014,'silvergrey','gear',key)
                nut(a+.005*j*Y,Y,.0055,'steel','gear',key)
        for s in [ss[0],ss[-1]]:
            rim=[point(s,j,t*j) for j in [1,-1] for t in span(-pi/2,pi/2,24)[:-1]]
            mesh('Spat end',rim,[tuple(range(len(rim)))],'white','gear',key)

    def rotax(self,station,z,injected=False):
        # Rotax 912 flat four. Reduction case at the front, paired barrels,
        # cylinder fins, pushrod covers, HT leads, intake runners, exhaust.
        p=lambda x,y,h:self.p(station+x,y,z+h)
        def box(name,x,y,h,a,b,c,col):
            squash(name,p(x,y,h),a,b,c,col,'engine')
        box('Crankcase',.263,0,-.079,.224,.089,.12,'steel')
        box('Reduction case',.103,0,-.023,.069,.104,.112,'silver')
        box('Gear cover',.074,0,.007,.041,.086,.084,'silvergrey')
        rod('Prop bearing',p(-.032,0,0),p(.099,0,0),.052,'steel','engine',None,32)
        box('Plenum',.34,0,.078,.112,.083,.039,'sole')
        for j in (-1,1):
            box('Intake manifold',.301,j*.152,.066,.099,.029,.026,'silver')
            box('Injection' if injected else 'Carburettor',.451,j*.123,.053,.045,.05,.058,'steel')
            for i,x in enumerate([.195+.012*j,.345+.012*j]):
                a=p(x,0,-.081)
                rod('Barrel',a,a+Y*j*.201,.059,'slate','engine',None,22)
                for y in span(.097,.186,7):
                    pt=a+Y*j*y
                    rod('Cooling fin',pt,pt+Y*j*.004,.066,'silver','engine',None,18)
                box('Cylinder head',x,j*.22,-.081,.062,.041,.062,'steel')
                box('Rocker cover',x,j*.266,-.081,.059,.012,.054,'ink' if not injected else 'scarlet')
                nut(a+j*Y*.279,Y,.01,'silver','engine')
                for dx in (-.031,.031):
                    rod('Pushrod tube',a+F*dx-U*.05,a+F*dx-U*.05+j*.221*Y,.009,'silver','engine')
                rail('Intake runner',[p(x,j*y,h) for y,h in [(.155,.063),(.193,.055),(.211,.036),(.214,-.031)]],.015,'silver','engine')
                rail('Exhaust header',[p(x+t,j*y,h) for t,y,h in [(0,.214,-.133),(0,.217,-.174),(.043,.176,-.233),(.116,.095,-.243)]],.016,'silvergrey','engine')
                rail('Ignition lead',[p(x+t,j*y,h) for t,y,h in [(.015,.25,-.045),(.018,.223,.031),(.015,.16,.123),(.003,.095,.131),(0,.04,.062)]],.005,'sole','engine')
            rail('Coolant hose',[p(.297+t,j*y,h) for t,y,h in [(.02,.203,-.011),(.025,.185,.083),(.027,.124,.127),(.145,.053,.096)]],.009,'rubber','engine')
            for y in [.112,.18]:
                rail('Cradle',[p(.341,j*.124,-.171),p(.55,j*y,.1)],.012,'slate','engine')
        box('Muffler',.405,0,-.239,.068,.128,.042,'silvergrey')

    def prop(self,station,height,diam,blades,tip='white',pitch=15):
        mid=self.p(station,0,height)
        spin('propeller',mid,-F,730,'engine')
        rod('Flange',mid+F*.032,mid-F*.075,.078,'steel','engine','propeller',32)
        for n in range(blades):
            a=n*tau/blades+.501
            r=Y*sin(a)+U*cos(a)
            tangent=r.cross(F)
            k='blade_'+str(n) if pitch else 'propeller'
            if pitch:joint(k,mid,r,rad(pitch),'pitch','engine','propeller')
            rod('Grip',mid+(.085*r),mid+r*.159,.031,'ink','engine','propeller',22)
            def row(u):
                w,ang,dx=c.profile([(.15,.059,41,0),(.235,.083,36,0),(.42,.129,29,-.001),
                       (.623,.136,23,-.003),(.83,.103,18,-.012),(.964,.065,15,-.027),
                       (1,.032,14,-.034)],u)
                ang=rad(ang)
                return [mid+r*(diam*u*.5)+tangent*dx+
                    (tangent*cos(ang)+F*sin(ang))*(w*(.5*cos(t)+.072))+
                    (F*cos(ang)-tangent*sin(ang))*w*(.067*sin(t)+.036*sin(t)**2)
                    for t in span(0,tau,24)[:-1]]
            for lo,hi,col,m in [(.15,.954,'sole',31),(.954,.963,tip,2),(.963,.973,'sole',2),(.973,1,tip,4)]:
                strip('Prop blade',[row(t) for t in span(lo,hi,m)],col,'engine',k,True,True)

    def garmin(self,s,y,z,w,h):
        # Panel datum is the front of the bezel. Different aspect ratios
        # suit the portrait and landscape G3X installations.
        p=self.p(s,y,z)
        def rect(name,x,y,z,a,b,c,col):
            # Co-oriented planar screen details rather than tiny boxes.
            q=p+F*x+Y*(y*w)+U*(z*h)
            verts=[q+Y*(k*a*w)+U*(l*b*h) for k,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            mesh(name,verts,[(0,1,2,3)],col,'cockpit')
        squash('G3X bezel',p+F*.009,w*.095,w,h,'sole')
        rect('Screen',-.004,0,.063,.856,.825,0,'ink')
        rect('Sky',-.005,.01,.421,.648,.37,0,'skyblue')
        rect('Ground',-.005,.01,-.212,.648,.261,0,'earth')
        for j in [-1,1]:
            rect('Tape',-.006,.627*j,.18,.112,.53,0,'sole')
            for i in range(9):rect('Scale',-.007,.58*j,-.27+i*.11,.051,.008,0,'white')
            rect('Cue',-.007,.627*j,.078,.141,.052,0,'white')
            rect('Bars',-.008,.183*j,.046,.146,.012,0,'gold')
            a=p+Y*(j*w*.721)-U*(h*.837)
            rod('Encoder',a,a-F*.021,.012,'slate','cockpit')
        for i in range(4):rect('Pitch',-.007,0,.17+.103*i,.132,.007,0,'white')
        for i in range(6):rect('Alert',-.006,.245*(i-2.5),-.598,.086,.029,0,'green' if i!=2 else 'amber')
    def sk(self,j,s,t,o=0):
        w,b,h,n=self.dims(s)
        z=sin(t)
        w0=0 if abs(z)>.99999999 else max(0,1-abs(z)**n)**(1/n)
        return self.p(s,j*(w+o)*w0,(b+h)/2+z*((h-b)/2+o))

    def bulk(self,s,mat,part='fuselage'):
        mesh('Bulkhead',[self.sk(j,s,t*j,-.001) for j in (1,-1) for t in span(-pi/2,pi/2,40)[:-1]],
              [tuple(range(80))],mat,part)
    def coat(self):
        for name,rgb in dict(earth=(.53,.189,.031),skyblue=(.023,.284,.69),
                     petrol=(.002,.067,.117),turq=(.008,.316,.476)).items():
            d.M[name]=c.material(name,rgb,.11)
        tint=d.M['tint']
        tint.diffuse_color=(.032,.083,.119,.595)
        bs=tint.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Alpha'].default_value=.595
        bs.inputs['Base Color'].default_value=(.032,.083,.119,1)

def control_bearing(p,axis,forward,key,part,parent=None,r=.005):
    # A segmented hinge, not two overlapping leaves. Fixed ears straddle
    # the turning lug; the only intended mesh contact is lug to shaft.
    v=axis.normalized()
    u=forward.normalized()
    rod('Control shaft',p-4*r*v,p+4*r*v,r,'silvergrey',part,parent,10)
    for j in (-1,1):
        q=p+v*j*3*r
        rod('Control ear',q,q+u*(6*r),1.09*r,'steel',part,parent,8)
    rod('Control link',p,p-u*(6*r),r,'silvergrey',part,key,10)
