"""Classic passenger 747s. SI stations from the Boeing startup drawings.
See models/blender/arc-classic.md for selected examples and approximations.
Run Blender with -- b741, b742, b743 or b74s, then fit the two cabin decks.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
import build_b748 as jumbo
import boeing_classic as skin
import airliner_detail as detail
import transport456 as mech

K=skin.cli('b741',('b741','b742','b743','b74s'))
SP=K=='b74s'
SUD=K=='b743'
NAME,JT,PAINT={
    'b741':('747-100','7A',(.043,.312,.58)),
    'b742':('747-200B','7R4G2',(.022,.413,.708)),
    'b743':('747-300','7R4G2',(.8,.042,.054)),
    'b74s':('747SP','7J',(.034,.124,.24))
}[K]
L=56.31 if SP else 70.66
D=-6.66 if SP else 0.
MID=33.34+D
AFT=53.88 if SP else 68.63
NOSE=jumbo.NOSE
MAIN=(31.843+D,34.837+D,6.377)
BODY=(34.87+D,38.12+D,3.153)
# Short upper cabin and SUD have different crown curvature. In particular the
# SP loses MORE barrel aft of the wing than ahead of it. Don't scale the nose.
HULL=jumbo.HULL[:10]+(
    [(15.91,3.25,5.823,3.926),(19.69,3.25,5.75,3.85),(22.14,3.25,5.569,3.676),
     (25.06,3.25,5.265,3.375),(27.99,3.25,5.138,3.25)] if SUD else
    [(13.16,3.25,5.81,3.913),(15.03,3.25,5.747,3.85),(17.73,3.25,5.491,3.594),
     (20.39,3.25,5.207,3.317),(22.48,3.25,5.138,3.25)])+[
    (AFT-23.12 if not SP else 32.76,3.25,5.138,3.25),(AFT-18.42,3.24,5.241,3.151),
    (AFT-12.28,3.129,5.65,2.741),(AFT-8.28,2.712,6.251,2.184),
    (AFT-5.06,1.866,6.837,1.539),(AFT-1.68,.803,7.47,.803),
    (AFT-.24,.353,7.813,.397),(AFT,.224,7.89,.281)]
class Wing(jumbo.Wing):
    def geometry(self):
        le,te,h,tc,r,k,t,_,sl,fl,ail=super().geometry()
        if SP:fl=[(a,b,u,())for a,b,u,_ in fl]
        return le,te,h,tc,r,k,t,None,sl,fl,ail

    def finish(self,w,f,tag):
        # Rounded caps of the 195 ft 8 in wing, without a winglet.
        rows=[]
        for t in span(0,pi/2,24):
            y=29.516+.304*sin(t)
            le=w.le(y)+.198*(1-cos(t))
            ch=w.te(y)-le-.114*(1-cos(t))
            rows.append([P(le+ch*x,f*y,w.height(y)+side*max(.003,d.naca(x,w.tc(y))*ch*max(.06,cos(t))))
                         for side in (1,-1) for x in span(0,1,35)[::side]])
        strip('Classic wing tip '+tag,rows,'white','wingtip',None,True,True)
        l=P(w.le(29.679)+.109,f*29.68,w.height(29.68))
        oval('Lens frame',l,(.194,.122,.056),'steel','wingtip')
        oval('Navigation lamp',l+Vector((.043,f*.036,.014)),(.166,.094,.059),
             'red' if f>0 else 'green','wingtip')
        self.leading(w,tag,19.91,10.29)
        skin.wing_lines(w,29.27,[8.019,11.25,13.52,17.52,21.91,25.41,27.07,29.23],root=4.552)
        for y in (7.57,9.785,15.122,17.126,19.42,23.47,26.91):
            size=.182 if y<20 else .114
            for u in (.302,.426):
                def spot(a,b):
                    z=y+b*cos(a)
                    return w.point(z,u+b*sin(a)/(w.te(z)-w.le(z)),-1,-.011)
                strip('Fuel access',[[spot(a,r)for r in (size,size-.018)]for a in span(0,tau,26)],'trim','wing')
        if SP:
            # A single pivoted element at each position, no triple-track
            # extension or protruding canoe. A strip closes the reserved cove.
            for i,(a,b,u,_) in enumerate(self.geometry()[9]):
                w.solid('SP cove',[a,b],u-.036,u-.004,'white','wing')
                key='flap_'+tag+'_'+str(i)
                for ob in d.OBJECTS:
                    if ob.get('joint')==key and 'slide' in ob:del ob['slide']
                d.RIG[key]['travel']=(-.29,0,-.106)
                for y in (a+.32,(a+b)/2,b-.32):
                    p=w.point(y,u+.014,-1,-.055)
                    rod('SP pivot bearing',p+Vector((0,-.064,0)),p+Vector((0,.064,0)),.057,'trim','wing',key)
        else:
            mech.triple_slot(w,tag,self.geometry()[9],self.stroke)

def empennage(fin,stabilizer):
    z,top,x,te,u,v=fin
    ratio=lambda h:(h-z)/(top-z)
    vert=d.Surface(lambda h:x+(u-x)*ratio(h),lambda h:te+(v-te)*ratio(h),lambda h:0,
        lambda h:.111-.035*ratio(h),d.UP,(0,1,0))
    def panel(w,name,lo,hi,edge,angle,axis,channel,part,mat,parent=None):
        a,b=w.point(lo,edge),w.point(hi,edge)
        joint(name,a,b-a,rad(angle),channel,part,parent,probe=w.point((lo+hi)/2,1),want=axis)
        w.solid(name,span(lo,hi,6),edge,1,mat,part,name,nf=16)
        for side in (-1,1):
            for s in span(lo+.22,hi-.22,3):
                strip('Hinge inspection seam',[[w.point(t,c,side,.005*side) for c in span(edge+.02,.864,9)]
                        for t in (s,s+.016)],'trim',part,name)
    def leading(w,lo,hi,part,key=None):
        for side in (-1,1):
            strip('Leading edge joint',[[w.point(t,c,side,.005*side) for c in (.087,.091)]
                  for t in span(lo,hi,17)],'trim',part,key)
    vert.solid('Fin',span(z,top,20),0,.662,'navy','vstab',nf=35)
    vert.solid('Fin foot',[z,z+.463],.663,1,'navy','vstab',nf=15)
    vert.solid('Fin cap',[top-.086,top],.663,1,'navy','vstab',nf=15)
    leading(vert,z+.42,top-.013,'vstab')
    # Split the panels without splitting the pilot's inputs. The upper and
    # lower rudder, and both pairs of elevators, retain individual pivots.
    mid=z+.516*(top-z)
    for name,lo,hi in [('rudder',z+.517,mid-.029),('rudder_upper',mid+.029,top-.129)]:
        panel(vert,name,lo,hi,.699,26,(0,1,0),'rudder','vstab','navy')
    a,b,ta,tb,w,rise,base,gap=stabilizer
    for f,tag in air.SIDES:
        t=d.Surface(lambda y:a+(ta-a)*y/w,lambda y:b+(tb-b)*y/w,lambda y:base+rise*y,
           lambda y:.118-.037*y/w,(0,1,0),d.UP,f)
        key='trim_'+tag
        joint(key,t.point(.452,.375),(0,1,0),rad(4.25),'trim','hstab')
        t.solid('Horizontal stabilizer '+tag,span(.284,w,20),0,.654,'white','hstab',key,nf=31)
        for i,j in [(.298,gap-.063),(w-.115,w)]:
            t.solid('Stabilizer root sleeve' if i<.301 else 'Tip return',span(i,j,5),.655,1,'white','hstab',key,nf=15)
        leading(t,gap,w-.03,'hstab',key)
        cut=gap+.453*(w-gap)
        for prefix,lo,hi in [('elevator_',gap,cut-.04),('elevator_outboard_',cut+.04,w-.18)]:
            panel(t,prefix+tag,lo,hi,.694,23,d.DOWN,'elevators','hstab','control',key)

def fan_face(pos,tag,scale,start):
    # JT9D reference section. The older wide-chord substitute overlapped its
    # neighbours. Bound each airfoil by its own pitch even at the hub.
    for ob in list(d.OBJECTS[start:]):
        if ob.name.startswith(('Swept fan','Spinner','Exhaust cone','JT9D-')):
            mech.remove(ob)
    rotor='fan_'+tag
    radial=2.388/1.8542
    def lathe(label,profile,mat,key=None):
        d.revolve(label+' '+tag,pos,[(s*scale,r*radial) for s,r in profile],
                  mat,'engine',key,sides=96)
    lathe('JT9D rolled inlet',[(.179,1.015),(.126,.998),(.084,.995),(.052,1.001),
        (.023,1.017),(.006,1.037),(0,1.059),(.006,1.085),(.021,1.111),
        (.048,1.141),(.086,1.166),(.139,1.188),(.196,1.205)],'steel')
    lathe('Spinner',[(.233,.001),(.247,.051),(.28,.107),(.351,.169),(.438,.209),
          (.51,.252),(.537,.26),(.59,.264),(.679,.268)],'steel',rotor)
    lathe('Fan hub ring',[(.574,.265),(.589,.268),(.636,.27),(.677,.271)],'graphite',rotor)
    x,y,z=pos
    blades,faces=[],[]
    # Vary stagger and rake continuously from root to tip. Two part-span
    # shrouds are shown on the early -7 reference, see NASA NTRS 19800016837.
    rs=span(.333,1.194,7)
    chords=[(0,0),(.18,1),(.49,.85),(.84,.55),(1,0),(.84,-.55),(.49,-.85),(.18,-1)]
    idx=d.grid_faces(len(rs),len(chords))
    for j in range(46):
        start=len(blades)
        faces.extend(tuple(start+n for n in face) for face in idx)
        for r in rs:
            u=(r-.333)/.861
            for v,sg in chords:
                theta=tau*j/46+.037*u*u+(.063+.053*u)*(v-.5)+.012*sin(pi*v)+.006*sg
                station=.536-.141*u+.036*u*u+v*(.116+.096*u)
                blades.append((x-station*scale,y+r*cos(theta),z+r*sin(theta)))
    d.mesh('JT9D twisted fan '+tag,blades,faces,'steel','engine',rotor)
    for r in (.607,.919):
        u=(r-.333)/.861
        sta=.536-.141*u+.036*u*u+.5*(.116+.096*u)
        d.revolve('Part span damper '+tag,pos,[(sta*scale+dx,r+h) for dx,h in
                  [(-.037,0),(-.034,.008),(.034,.008),(.037,0),(-.037,0)]],
                  'trim','engine',rotor,sides=92)
    # Access panel catches on the moving leaves, not on the stationary core.
    for half in (-1,1):
        key=f'cowl_{tag}_{half}'
        for depth,radius,slope in ((.372,1.23046,.14222),(1.053,1.27552,.01370),(1.848,1.24785,-.06870)):
            def pad(dx,theta):
                a=rad(theta)
                r=(radius+slope*dx)*radial+.007
                return (x-(depth+dx)*scale,y+half*r*sin(a),z+r*cos(a))
            strip('Access catch',[[pad(v,a) for v in (-.069,.069)] for a in (169,171,173,175,177)],'trim','engine',key)
            strip('Recessed latch',[[Vector(pad(v,a))+Vector((0,0,-.004)) for v in (-.044,.044)]
                  for a in (170,172,174,176)],'steel','engine',key)
    # Close the hot core behind the bypass nozzle. Only one exhaust plug.
    lathe('Turbine liner',[(3.74,.614),(3.804,.549),(3.852,.526)],'dark')

def engine(f,i):
    # Short fan duct and exposed hot section. Independent sleeve / fan /
    # paired service cowls. 7R4 installation carries revised case and plug.
    x,y,z=[(21.06,11.44,2.67),(30.44,21.,3.77)][i]
    pos=P(x+D,f*y,z)
    long=JT=='7R4G2'
    scale=1.153 if long else 1.125
    le=19.299+.873*y-x
    h=4.246+.111*y
    pylon=None
    foil('Engine pylon '+('LR'[f<0])+str(i+1),
         [(P(x+D+2.1,f*y,z+1.287),3.5),(P(x+D+2.64,f*y,z+1.744),4.68),
          (P(x+D+4.37,f*y,z+2.07),5.63),(P(x+D+le-1.15,f*y,h-.214),4.76),
          (P(x+D+le+.51,f*y,h+.05),2.3)],(-1,0,0),(0,1,0),'white','engine',tc=.081)
    start=len(d.OBJECTS)
    jets.engine(f,installation=(pos,'JT9D-'+JT,2.388,scale,46,pylon),suffix=str(i+1))
    tag=('L' if f==1 else 'R')+str(i+1)
    fan_face(pos,tag,scale,start)
    detail.plumbing(pos,scale,2.388/1.8542)
    for half in (-1,1):
        d.RIG['cowl_'+tag+'_'+str(half)]['angle']=half*rad(37)
    for u in span(2.081,2.451,10):
        d.revolve('Cascade vane',pos,[(u*scale,1.455),((u+.009)*scale,1.477)],'steel','engine',sides=64)
    # Exposed turbine exhaust aft of the fan stream.
    d.revolve('JT9D thermal shield',pos,[(3.82,.992),(4.145,.949),(4.763,.823),
        (5.085 if long else 4.988,.752),(4.966,.698),(4.211,.766)],'metal','engine',sides=64)
    d.revolve('JT9D turbine plug',pos,[(4.148,.42),(4.762,.433),(5.21,.351),
        (5.778 if long else 5.612,.124),(5.835 if long else 5.666,.019)],'graphite','engine',sides=56)
    for u in (4.177,4.377,4.623):
        r=.955-(u-4.145)*.199
        d.revolve('Hot section band',pos,[(u,r),(u+.026,r-.005)],'trim','engine',sides=52)

def decorate(f,tag,doors):
    schemes={'b741':[(.262,.312,'belt'),(-.168,-.13,'belt')],
             'b742':[(.247,.51,'belt'),(-.39,-.243,'belt'),(-.205,-.165,'navy')],
             'b743':[(-.327,-.206,'navy'),(-.188,-.143,'belt')],
             'b74s':[(.227,.268,'belt'),(-.268,-.169,'belt'),(-.316,-.279,'gold')]}
    def lines(a,b,key=None):
        for lo,hi,mat in schemes[K]:
            def point(s,t):
                bend=max(0.,s-(AFT-11.8))
                end=bend*bend*(.028 if SP else .035)
                ramp=min(1.,max(.08,(s-2.)/2))
                start=ramp*ramp*(3-2*ramp)*max(.19,1-.068*bend*bend)
                return bd.wall(s,6.097+end+t*start,f,.018 if key else .011)
            strip('Cheatline '+mat,[[point(s,t)for t in span(lo,hi,5)]for s in bd.steps(a,b,.115)],mat,'fuselage',key)
    last=2.155
    for name,a,b,lo,hi in doors:
        hold=name.startswith('cargo') or name=='lower_hold'
        key=name if hold else name+'_'+tag
        if lo<6.1<hi:
            lines(last,a-.012)
            lines(a+.045,b-.045,key)
            last=b+.012
        if not hold:skin.surround((a+b)/2,lo+.057,(b-a)/2-.057,hi-lo-.114,f,key)
        def at(s,z,h):return bd.wall(s,z,f,h)
        x=b-.234
        z=lo+(.355 if hold else min(.844,.45*(hi-lo)))
        for r in (-1,1):
            patch('Release index',at,x-.085,x+.085,z+r*.077,z+r*.077+.018,'coral','fuselage',key,off=.021,ns=4,nt=2)
        if hold:
            for u in span(a+.19,b-.19,7):
                patch('Cargo lock',at,u-.041,u+.041,lo+.09,lo+.158,'keyline','fuselage',key,off=.016,ns=3,nt=2)
    lines(last,AFT-(9.97 if SP else 8.4))
    # Nose radar access seam is entirely ahead of the nose gear well.
    strip('Radome joint',[[bd.section(x,t,f,.008) for x in (1.765,1.79)] for t in span(.001,pi-.001,64)],'trim','fuselage')
    for x in (2.08,2.25,2.41):
        patch('Pressure port',at,x,x+.071,5.552,5.617,'trim','cockpit',off=.012,ns=3,nt=3)
    for x in (AFT-6.25,AFT-5.786,AFT-5.31):
        strip('APU vent',[[bd.section(x+dx,u,f,.013)for dx in (0,.25)]for u in span(1.75,1.867,5)],'graphite','fuselage')

def glazing(f):
    # Six panes mapped to the actual loft, leaving clearance at the centre
    # post and around the opening window. Don't bridge it with the aft seal.
    for j,name in enumerate(('Front windshield','Sliding side window','Aft quarter window')):
        def point(u,v,r):
            z=7.74+.727*v
            posts=(4.932+.578*v,5.916+.184*v,6.963-.158*v)
            if j:
                s=posts[j-1]+u*(posts[j]-posts[j-1])
                z-=.067*(j-1+u)*(1-v)
                w,b,t=bd.ring(s)
                angle=math.acos((2*z-b-t)/(t-b))
            else:
                w,b,t=bd.ring(posts[0])
                angle=u*math.acos((2*z-b-t)/(t-b))
                lo,hi=1.,posts[0]
                for _ in range(18):
                    s=(lo+hi)/2
                    if bd.section(s,angle,f).z<z:lo=s
                    else:hi=s
            return bd.section(s,angle,f,r)
        for suffix,inset,r,mat in [(' seal',.008,.019,'keyline'),('',.042,.025,'glass')]:
            rows=[]
            for v in span(inset,1-inset,22):
                p=max(0,.178-min(v,1-v))**2
                rows.append([point(u,v,r) for u in span(inset+.77*p,1-inset-p*(3 if j==2 else 1),28)])
            strip(name+suffix,rows,mat,'windshield' if j==0 else 'cockpit')
        if j==0:
            tube('Wiper arm',[point(.84,.052,.036),point(.68,.12,.044),point(.482,.176,.044)],.013,'trim','cockpit')
            tube('Wiper blade',[point(u,.176,.043)for u in span(.261,.732,9)],.014,'keyline','cockpit')


def body():
    barrel=skin.Barrel(.329 if SP else .436)
    belly=fairing([(x+D,y,z,h)for x,y,z,h in [
        (21.571,2.62,3.515,.417),(25.051,3.78,3.389,1.262),(30.165,4.214,3.345,1.57),
        (37.213,4.14,3.356,1.584),(40.29,3.17 if SP else 3.54,3.436,1.306),(41.05 if SP else 43.015,2.37,3.884,.226)]])
    panels.open_wheel_bay(belly,*BODY,4.75)
    for f,tag in air.SIDES:
        doors=[('entry'+str(i),x-.535,x+.535,4.946,6.876)
               for i,x in enumerate((9.48,16.21,32.19,40.803) if SP else (9.5,19.06,30.74,40.71,55.21))]
        if SUD:doors.append(('upper',15.158,16.002,7.623,9.294))
        if f<0:
            doors.extend([('cargo_fwd',12.02,14.66,2.884,4.564),
                ('cargo_aft',34.43 if SP else 43.66,37.07 if SP else 46.3,2.889,4.569),
                ('lower_hold',38.1 if SP else 48.08,39.32 if SP else 49.3,3.195,4.615)])
        pressure(f,tag,AFT,doors,[(*NOSE,4.977),(*MAIN[:2],0,4.81),(*BODY[:2],0,4.711)],116,skin.loading_door,barrel)
        glazing(f)
        pitot(f,2.072,5.057)
        decorate(f,tag,doors)
        # Upper-lobe exit hatch on short decks. SUD has a mid-cabin door.
        if not SUD:skin.surround(7.64,8.016,.29,.997,f)
        upper={'b741':[(10.853,12.92,3)],'b742':[(10.284,15.778,10)],
            'b743':[(9.879,14.653,10),(16.673,21.74,10)],'b74s':[(10.872,16.025,10)]}
        for a,b,n in upper[K]:row(a,b,n,8.63,f,.127,.172)
        spans=([(2.837,8.32,10),(10.517,15.14,9),(17.31,20.18,6),(21.42,22.61,3),
                (23.92,30.92,13),(33.12,39.75,12)] if SP else
            [(2.837,8.32,10),(10.573,17.918,14),(20.23,25.74,11),(26.818,29.638,6),
             (31.872,39.52,14),(41.761,54.18,23),(56.394,59.106,6)])
        for a,b,n in spans:row(a,b,n,6.097,f,.136,.185)
    d.revolve('APU',P(AFT-.02,0,7.91),[(0,.24),(.198,.168),(.201,.149),(.065,.138)],'trim','fuselage')
    for s in (16.817,32.894+D,AFT-19.101):
        z=bd.ring(s)[2]
        foil('VHF blade',[(P(s,0,z-.03),.343),(P(s+.166,0,z+.442),.161)],(-1,0,0),(0,1,0),'white','fuselage')

def oleo(origin,delta,key,slider,tag,seq):
    # Five concentric sections maintain a continuous load path while the
    # illustrative linkage shortens. Each sleeve has a real bore.
    y=Vector((0,1,0))
    x=delta.normalized().cross(y)
    def sleeve(label,rig,a,b,r,inside,mat):
        profile=[(a,r),(b,r),(b,inside),(a,inside)]
        strip(label,[[origin-u*delta+(x*cos(t)+y*sin(t))*radius for u,radius in profile]
                     for t in span(0,tau,40)],mat,'gear',rig,True)
    sleeve('Body upper barrel',key,.001,.212,.179,.164,'trim')
    for i in (.052,.092,.132,.178):
        sleeve('Body torque collar',key,i,i+.017,.201,.178,'steel')
    # The beam remains horizontal as the strut folds. Stagger the last
    # extensions to leave room above its aft end even at full travel.
    steps=[(.188,.409,.159,.144,.176),(.386,.606,.139,.124,.366),
           (.584,.807,.119,.104,.558)]
    for n,(a,b,ro,ri,travel) in enumerate(steps,1):
        sub=f'body_stage_{n}_{tag}'
        slide(sub,'gear','gear',tuple(travel*delta),key,seq)
        sleeve('Oleo stage '+str(n),sub,a,b,ro,ri,'steel' if n%2 else 'plating')
    rod('Sliding leg',origin-.782*delta,origin-delta,.098,'steel','gear',slider,32)

def build():
    with settings((jumbo,dict(DM=-2.52+D,MAIN=MAIN,BODY=BODY))),setup(L,HULL,NOSE,MAIN,7.74,MID,11,jumbo.R,.635,3.677,4.81):
        mech.palette()
        d.M['belt']=c.material('Period colour',PAINT)
        d.M['navy']=c.material('Fin tone',PAINT if K!='b742' else (.054,.125,.246))
        d.M['keyline']=c.material('Seals',(.062,.11,.197))
        d.wheel=detail.wheel
        body()
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            for i in (0,1):engine(f,i)
        gear(jumbo.kit,.284)
        for tag in 'LR':
            d.RIG['entry'+('1' if SP else '2')+'_'+tag+'_arm']['travel']=(0,0,.165)
        d.RIG['steer_nose']['angle']=rad(70)
        for f,tag in air.SIDES:jumbo.body_truck(f,tag,oleo)
        mech.clear_deck(True)
        for ob in d.OBJECTS:
            if ob.name.startswith(('Wing torsion box','Root nose','Root trailing')):
                for v in ob.data.vertices:
                    v.co.z=min(v.co.z,4.808+max(0,abs(v.co.y)-4.08)*.69)
        # SP fin reaches farther forward, with an extra 5 ft on each tailplane tip.
        x=40.777 if SP else 55.097
        foil('Fin fillet',[(P(x-2.815,0,8.087),6.398),(P(x+.811,0,8.899),4.06),
            (P(x+2.68,0,10.277),3.56)],(-1,0,0),(0,1,0),'navy','vstab',tc=.088)
        empennage((8.237,19.94 if SP else 19.58,x,L-5.417,L-(5.053 if SP else 4.138),L),
             ((L-14.96 if SP else L-13.16),L-5.77,L-3.35,L-.237,12.61 if SP else 11.09,.129,7.418,3.122))
        for ob in d.OBJECTS:
            if ob.name.startswith('Fin foot'):
                for v in ob.data.vertices:v.co.z=min(v.co.z,8.563)
        detail.hardware(steering_links=True)
        if SP:d.RIG['lower_hold']['angle']=rad(62)
        mech.gear_detail(True)
        for f,tag in air.SIDES:
            d.RIG['nose_door_fwd_'+tag].update(angle=-f*1.536,travel=(0,f*.26,-.06))
        detail.label()
        anchors=dict(windshield=P(4.441,.702,7.983),cockpit=P(6.101,2.416,8.078),
            fuselage=P(12.006,3.25,5.261),wing=P(37.84+D,16.315,6.39),wingtip=P(45.81+D,29.69,7.69),
            engine=P(21.44+D,11.44,2.6),gear=P(MID,5.5,.66),hstab=P(L-5.177,7.768,8.532),vstab=P(L-7.599,0,14.345))
    save(K,NAME+' / JT9D-'+JT,anchors,4,7.21 if SP else 6.43,jumbo.R,45,revision=524,nativeTrucks=True,
        extra=dict(slats=('前緣襟翼','Leading-edge flaps','前縁フラップ'),
                   steer=('前輪及機腹主輪轉向','Nose & body steering','前脚と胴体脚の操向')))
if __name__=='__main__':build()
