"""Structural details of the early 707/727. Stations aft of the radome (m)."""
from classic_transport import *

DECK = dict(cargo_main=('主艙貨門','Main deck freight door','メインデッキ貨物扉'))

def loading_door(name,a,b,lo,hi,f,tag,executive,angle,*,sliding=False):
    if name!='cargo_main':
        if sliding and name in ('cargo_fwd','cargo_aft','lower_hold'):
            return hold_door(name,a,b,lo,hi)
        return bd.door(name,a,b,lo,hi,f,tag,executive,angle,inset_arm=True)
    assert f==1
    # An outboard axis clears the thick upper seal on the first degrees of travel.
    edge=lambda x,z,h=0:bd.wall(x,z,f,h)
    pivot=edge((a+b)/2,hi,.105)+Vector((0,0,.057))
    joint(name,pivot,(1,0,0),rad(134),'cargo_main','fuselage')
    for z in (lo,hi):
        strip('Deck sill',[[edge(s,z,h) for h in (0,-.105)] for s in span(a,b,38)],'steel','fuselage')
    for s in (a,b):
        strip('Deck jamb',[[edge(s,z,h) for h in (0,-.105)] for z in span(lo,hi,60)],'steel','fuselage')
    for gap,offset,thick,mat in ((.016,-.003,.055,'trim'),(.047,.005,.019,'white')):
        strip('Deck leaf',[[edge(s,z,h) for h,g in ((offset,1),(-thick,-1))
              for z in span(lo+gap,hi-gap,54)[::g]] for s in span(a+gap,b-gap,39)],mat,'fuselage',name,True,True)
    for s in span(a+.143,b-.143,9):
        rod('Latch',edge(s,lo+.121,-.067),edge(s,lo+.192,-.067),.026,'gold','fuselage',name)
        rod('Deck rib',edge(s,lo+.202,-.081),edge(s,lo+.483,-.081),.026,'steel','fuselage',name)
    for s in (a+.282,b-.282):
        rod('Hinge lug',edge(s,hi-.074,.011),P(s,pivot.y,pivot.z),.027,'steel','fuselage',name)
        rod('Hinge pin',P(s-.068,pivot.y,pivot.z),P(s+.068,pivot.y,pivot.z),.035,'trim','fuselage')
    rod('Recessed handle',edge(a+.38,lo+.446,.024),edge(a+.67,lo+.446,.024),.023,'steel','fuselage',name)

def hatch_ports(a,b,z,n):
    for x in span(a+.286,b-.286,n-1):
        pane('Deck window',lambda s,t,h:bd.wall(s,t,1,h if h>0 else h-.059),
             [(x-.125,z-.17),(x+.125,z-.17),(x+.125,z+.17),(x-.125,z+.17)],
             'fuselage','cargo_main',radius=.39,off=.021)

def load_floor(a,b,z,qc=False,full=False):
    # The preview segment begins just beyond the freight threshold.
    strip('Reinforced floor',[[P(s,y,z-.035) for y in (-1.755,1.755)]
        for s in [a,b]],'trim','fuselage')
    for y in (-1.32,-.69,.69,1.32):
        strip('Pallet rail',[[P(s,y+t,z-.021) for t in (-.061,.061)]
            for s in [a,b]],'steel','fuselage')
        for s in span(a+.13,b-.13,round((b-a)/.34)):
            rod('Floor roller',P(s,y-.051,z-.009),P(s,y+.051,z-.009),.024,'ink','fuselage',None,10)
    if qc:
        for y in (-1.52,1.52):
            for s in span(a+.28,b-.28,4):
                rod('QC pallet stop',P(s-.05,y,z+.016),P(s+.05,y,z+.016),.028,'gold','fuselage')
    if full:
        for s in span(a,b,round((b-a)/.56)):
            strip('Frame return',[[P(s+t,1.746*sin(u),z+.446+1.801*cos(u)) for t in (-.027,.027)]
                for u in span(-.51 if 5.99<s<7.26 else -1.811, .145 if 8.83<s<12.43 else 1.811,63)],'steel','fuselage')
        for s in (a,b):
            strip('Cargo lining',[[P(s,1.738*v*sin(u),z+.446+1.79*cos(u)) for v in (-1,1)]
                for u in span(.001,1.809,35)],'bay','fuselage')

def clear_collapsed_triangles(model):
    # The 16-bit grid can collapse a tiny triangle at a rounded window
    # centre or a wheel bay cut even when the source mesh is valid.
    from base64 import b64encode,b64decode
    import numpy as np
    for rows in [*model['parts'].values(),*(s['e'] for s in model['surfaces'])]:
        for e in rows:
            v=np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3).astype(np.int64)
            f=np.frombuffer(b64decode(e['i']),'<u2' if e['iw']==2 else '<u4').reshape(-1,3)
            a,b,c=v[f].transpose(1,0,2)
            good=np.any(np.cross(b-a,c-a),axis=1)
            if not good.all():
                assert good.any(),e['name']
                e['i']=b64encode(f[good].tobytes()).decode()


def cli(default,choices):
    import sys
    k=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else default
    if k not in choices:raise ValueError(k)
    return k

class Barrel:
    """Single welded barrel. A doorway changes the sampling, never the
    number of edge vertices on the adjoining ring. Both sides use the
    same station list, even where a galley and a passenger door differ.
    """
    def __init__(self,spacing=.206):
        self.spacing=spacing
        self.halves={}

    def side(self,f,zones,cuts,bays):
        self.halves[f]=zones,cuts,bays
        if len(self.halves)<2:return
        N=80
        zones=sorted(set(zones+self.halves[-f][0]))
        stations=[x for a,b in zip(zones,zones[1:])
                  for x in bd.steps(a,b,.053 if a<4.5 else .135 if b>zones[-1]-9 else self.spacing)[:-1]]+[zones[-1]]
        verts,faces=[],[]
        ends=[[],[]]
        for side,(_,doors,wells) in self.halves.items():
            def angle(s,h,width=0):
                r,base,top=bd.ring(s)
                return pi-math.asin(width/r) if width else math.acos((2*h-base-top)/(top-base))
            def index(a,b,h,w=0):return round(N*angle((a+b)/2,h,w)/pi)
            holes=[(a,b,index(a,b,hi),index(a,b,lo),hi,lo,0) for _,a,b,lo,hi in doors]
            holes.extend((a,b,index(a,b,z,w),N,z,None,w) for a,b,w,z in wells)
            for i,s in enumerate(stations):
                at={0:0.,N:pi}
                skip=set()
                for a,b,first,last,h,l,w in holes:
                    if a<=s<=b:
                        at[first]=angle(s,h,w)
                        if l is not None:at[last]=angle(s,l)
                    if a<s<=b:skip.update(range(first,last))
                base=len(verts)
                keys=sorted(at)
                for u,v in zip(keys,keys[1:]):
                    assert at[u]<at[v],(s,u,v)
                    verts.extend(bd.section(s,t,side) for t in span(at[u],at[v],v-u)[:-1])
                verts.append(bd.section(s,pi,side))
                if i==0 or i==len(stations)-1:
                    ends[int(i!=0)].append(list(range(base,base+N+1)))
                if not i:continue
                for j in range(N):
                    if j in skip:continue
                    x=base+j
                    faces.append((x-N-1,x-N,x+1,x))
        for left,right in ends:
            # Triangle fan avoids Blender triangulating two long, skinny
            # n-gons across the nose cap.
            centre=len(verts)
            verts.append((verts[left[0]]+verts[left[-1]])*.5)
            for run in (left,right):
                faces.extend((centre,x,y) for x,y in zip(run,run[1:]))
        # Omit unused points inside openings. prepare_skin welds the two
        # halves at the keel and crown before packing the whole component.
        used=sorted({i for face in faces for i in face})
        remap={i:j for j,i in enumerate(used)}
        assert len(used)<65536
        mesh('Pressure shell',[verts[i] for i in used],
             [tuple(remap[i] for i in face) for face in faces],'white','fuselage')


def paint(k,doors,f,tag,z,end):
    """Unbranded period colours, measured from the window belt.
    Door-borne pieces end inside the seals at *both* sides of each aperture.
    """
    tri=k.startswith('b72')
    dc=k.startswith(('dc9','md8','md90'))
    freight=k=='b722f'
    if 'belt' not in d.M:
        d.M['belt']=c.material('Archive blue',(.141,.402,.626) if tri else (.071,.278,.51))
        d.M['keyline']=c.material('Archive pinstripe',(.053,.098,.177))
    def edge(s,t,h):return bd.wall(s,t,f,h)
    # Narrow accent below the windows. The package freighter has no window belt.
    styles=[(-.296,-.262,'gold'),(-.232,-.181,'keyline')]
    if not freight:styles.extend([(-.18,.202,'belt'),(.204,.232,'keyline')])
    else:styles.append((-.18,-.062,'belt'))
    if k.startswith(('md8','md90')):
        # Twin pinstripes below the glazing, with a later swept accent.
        styles=[(-.346,-.31,'gold'),(-.284,-.212,'keyline'),
                (-.209,.205,'belt')] if k in ('md81','md80') else [
                (-.392,-.239,'belt'),(-.221,-.19,'gold'),(.223,.249,'keyline')]
        if k=='md87':styles=[(-.308,-.27,'gold'),(-.258,-.187,'belt'),(.19,.218,'belt')]
        if k=='md90':styles=[(-.354,-.194,'keyline'),(-.401,-.372,'gold'),(.202,.256,'belt')]
    def ribbon(a,b,key=None,nose=False,tail=False):
        if a>=b:return
        for lo,hi,col in styles:
            def curve(s,v):
                u=(s-a)/(b-a)
                rate=u if nose else 1-u if tail else 1
                offset=.25*((1-rate)**2)
                if nose:
                    # Run beneath the V sill, then sweep up behind the rear post.
                    rate=max(.0,min(1,(s-3.43)/.455 if dc else (s-3.58)/.634))
                    offset=-(.63 if tri else .514)*(1-rate*rate*(3-2*rate))
                    rate=(.26+.74*rate)*min(1,u*3)
                return edge(s,z+offset+v*(.105+.895*rate),.012 if key else .006)
            strip('Window belt '+col,[[curve(s,v) for v in span(lo,hi,1 if hi-lo<.1 else 10)]
                  for s in bd.steps(a,b,.068 if nose or tail else .18)],col,'fuselage',key)
    start=3.885 if dc else 4.214
    ribbon(1.505,start,nose=True)
    for name,a,b,lo,hi in sorted(doors,key=lambda item:item[1]):
        if not lo<z<hi:continue
        cargo=name=='cargo_main'
        key=name if cargo else name+'_'+tag
        ribbon(start,a-.009)
        gap=.054 if cargo else .038
        ribbon(a+gap,b-gap,key)
        start=b+.009
        # Rounded contrasting bands on each moving leaf, a latch recess
        # and the small red witness marks above and below its handle.
        if not cargo:
            surround((a+b)/2,lo+.057,(b-a)/2-.057,hi-lo-.114,f,key)
        x=a+.525 if cargo else b-.234
        h=lo+(.446 if cargo else min(.844,.45*(hi-lo)))
        w=.17 if cargo else .113
        patch('Handle recess',edge,x-w,x+w,h-.041,h+.041,'keyline','fuselage',key,off=.015,ns=3,nt=4)
        for sign in (-1,1):
            patch('Latch index',edge,x-.051,x+.051,h+.061*sign,h+.076*sign,
                'coral','fuselage',key,off=.016,ns=3,nt=1)
        if cargo:
            for s in span(a+.21,b-.21,8):
                patch('Lock indicator',edge,s-.047,s+.047,lo+.097,lo+.143,
                      'keyline','fuselage',key,off=.011,ns=2,nt=2)
                patch('Lock witness',edge,s-.013,s+.013,lo+.104,lo+.136,
                      'gold','fuselage',key,off=.014,ns=2,nt=2)
    # Keep the 727's belt clear of the aft-mounted engine pylons.
    # Start the taper behind the two aft windows and keep the painted
    # accent off the edge of the final window seal.
    fade=.44 if k.startswith('md') and k!='md87' else .92
    ribbon(start,end-fade)
    ribbon(end-fade,end,tail=True)

def surround(x,z,w,h,f,key=None):
    edge='Door outline' if key else 'Exit edge'
    mid=z+h*.5
    r=.094 if key else .078
    # Following the curvature on the *straight* sides is important here.
    loop=[]
    for i in range(4):
        a=i*pi/2
        u,v=math.copysign(1,cos(a+.5)),math.copysign(1,sin(a+.5))
        def corner(t):
            return [bd.wall(x+u*(w-r)+(r-gap)*cos(t),
                    mid+v*(h*.5-r)+(r-gap)*sin(t),f,.016) for gap in (0,.022)]
        loop.extend(corner(t) for t in span(a,a+pi/2,8))
        n=28 if i%2 else 10
        for j in range(1,n):
            t=1-2*j/n
            loop.append([bd.wall(x+u*(w-gap if i%2 else (w-r)*t),
                mid+v*((h*.5-r)*t if i%2 else h*.5-gap),f,.016) for gap in (0,.022)])
    strip(edge,loop+[loop[0]],'keyline','fuselage',key)
    if not key:
        def edgept(s,t,dz):return bd.wall(s,t,f,dz)
        patch('Exit pull',edgept,x-.085,x+.085,z+.34,z+.376,'ice','fuselage',off=.016,ns=4,nt=2)
        patch('Exit witness',edgept,x-.054,x+.054,z+.297,z+.327,'coral','fuselage',off=.016,ns=3,nt=2)

def wing_lines(w,end,stations,root=2.74):
    # Two maintenance boundaries and small chordwise panel joints,
    # wholly on the fixed wing box, ahead of the spoiler wells.
    for a,b in ((.209,.2125),(.439,.4425)):
        strip('Walk boundary',[[w.point(y,u,1,.012) for u in (a,b)]
              for y in span(root,end,95)],'trim','wing')
    for y in stations:
        strip('Tank break',[[w.point(y+t,u,1,.011) for t in (0,.016)]
              for u in span(.219,.431,14)],'steel','wing')
    for y in (root+.38,root+1.05,root+1.72):
        # Point away from the fuselage, mirrored on the second wing.
        def point(v,dx):
            return w.point(v,.311+dx/(w.te(v)-w.le(v)),1,.018)
        strip('Escape arrow',[[point(y+t,dx) for dx in (-r,r)] for t,r in
              [(-.277,.043),(.051,.043),(.052,.17),(.275,.006)]],'keyline','wing')

def cowl_marks(loc,rev,r,tag):
    # Both the cowl break stripe and the paired fastener plates have to
    # rotate with the access panel. Do not span the cut at the crown.
    rev('Inlet joint',[(.414,r-.0006),(.449,r+.0035)],'trim')
    for sign in (-1,1):
        key='fan_cowl_'+tag+str(sign)
        def patch_at(a,b,prof,mat):
            strip('Cowl stencil',[[loc(x,sign*radial*sin(t),radial*cos(t))
                for t in span(rad(a),rad(b),max(2,round((b-a)/3)))]
                for x,radial in prof],mat,'engine',key)
        patch_at(17,178,[(.572,r+.014),(.596,r+.016)],'coral')
        for a in (59,132):
            patch_at(a,a+4.5,[(.654,r+.019),(.752,r+.02)],'trim')


def loading_bay(start,end,z):
    """A short section of the freight threshold, seen from the ramp."""
    for side in (-1,1):
        s=(start+.012 if side==1 else end-.012)
        strip('Loading header',[[P(s+side*u,1.684*sin(t),z+.474+1.672*cos(t))
              for u in (0,.054)] for t in span(-1.8,1.8,45)],'steel','fuselage')
    for dy in (-.689,.689):
        strip('Threshold light',[[P(s,dy+u,z+1.982) for u in (-.039,.039)]
              for s in (start+.21,end-.21)],'ice','fuselage')
    for s in span(start+.193,end-.193,6):
        strip('Liner frame',[[P(s+t,-1.724*sin(a),z+.421+1.722*cos(a))
              for t in (-.026,.026)] for a in span(-.061,1.79,36)],'steel','fuselage')
    for u in (0,.211,.422):
        rod('Side rail',P(start+.082,-1.666,z+.26+u),P(end-.082,-1.666,z+.26+u),.023,'trim','fuselage')
    for y in (-1.52,1.52):
        strip('Loading limit',[[P(s,y+t,z-.018) for t in (0,.044)]
              for s in (start+.074,end-.074)],'gold','fuselage')

def hold_door(name,a,b,lo,hi):
    """707 D6-58322 §2.7. Inward clearance first, then travel aft.
    The offsets and time split illustrate the track, not shop drawings.
    """
    retract=.184
    def wall(s,z,h):return bd.wall(s,z,-1,h)
    for s in (a,b):
        strip('Hold reveal',[[wall(s,z,h) for h in (0,-.064)]
              for z in span(lo,hi,41)],'steel','fuselage')
    for height in (lo,hi):
        strip('Hold sill',[[wall(s,height,h) for h in (0,-.072)]
              for s in span(a,b,16)],'steel','fuselage')
    # A shallow lined pocket behind the sliding track.
    strip('Hold lining',[[P(x,.036,z) for z in (lo,hi)] for x in (a,b)],'bay','fuselage')
    for z in (lo,hi):
        strip('Hold floor',[[wall(x,z,-.079),P(x,.036,z)] for x in (a,b)],'trim','fuselage')
        rod('Roller guide',wall(a,z+.035 if z==lo else z-.035,-retract-.119),
            wall(2*b-a+.04,z+.035 if z==lo else z-.035,-retract-.119),.016,'steel','fuselage')
    rail=name+'_guide'
    joint(rail,(0,0,0),(1,0,0),0,name,'fuselage',motion=[(0,0),(.24,1),(1,1)])
    d.RIG[rail]['travel']=(0,retract,0)
    for z in (lo+.09,hi-.09):
        rod('Sill slide',wall(a+.019,z,-.086),wall(a+.115,z,-.086),.016,'gold','fuselage',rail)
    joint(name,(0,0,0),(1,0,0),0,name,'fuselage',rail,motion=[(0,0),(.24,0),(1,1)])
    d.RIG[name]['travel']=(-(b-a)-.052,0,0)
    for gap,offset,mat in ((.014,-.004,'trim'),(.042,.004,'white')):
        strip('Sliding hold leaf',[[wall(s,z,h) for h,sign in ((offset,1),(-.041+gap*.5,-1))
              for z in span(lo+gap,hi-gap,37)[::sign]] for s in span(a+gap,b-gap,14)],
              mat,'fuselage',name,True,True)
    for s in (a+.17,b-.17):
        patch('Hold latch',wall,s-.061,s+.061,lo+.251,lo+.328,'trim','fuselage',name,off=.009,ns=3,nt=4)
        patch('Hold lever',wall,s-.048,s+.048,lo+.281,lo+.299,'steel','fuselage',name,off=.014,ns=3,nt=2)


def wheel(tag,hub,key,r,width):
    # Through-bore instead of rotating a solid disc around the fixed axle.
    wheel_profile(tag,hub,key,r,width,bored=True)
    side=1 if hub.y>d.RIG[key]['pivot'][1] else -1
    face=hub+Vector((0,side*(width*.5+.007),0))
    rod('Hub dust cap',face,face+Vector((0,side*.017,0)),.21*r,'trim','gear',key,24)
    for i in range(10):
        a=tau*i/10
        pt=face+Vector((r*.356*cos(a),0,r*.356*sin(a)))
        rod('Brake vent',pt,pt+Vector((0,side*.004,0)),.055*r,'dark','gear',key,10)
        pt=face+Vector((r*.265*cos(a),0,r*.265*sin(a)))
        rod('Rim bolt',pt,pt+Vector((0,side*.007,0)),.022*r,'trim','gear',key,8)
    # A narrow creep mark spanning the flange and shoulder.
    strip('Tyre witness',[[face+Vector((t,side*u,z*r)) for t in (-.012,.012)]
          for z,u in ((.4,.001),(.472,.001),(.506,-.001),(.669,.0002))],
          'coral','gear',key)

def oleos(kit,tri):
    for tag in ('nose','L','R'):
        key='gear_'+tag
        nose=tag=='nose'
        top=Vector(d.RIG[key]['pivot'])
        bottom=Vector(d.RIG['steer_nose' if nose else ('wheel_' if tri else 'bogie_')+tag]['pivot'])
        r=.135*kit.bar_scale*(.79 if nose else 1)
        def pt(t,x,y):return top.lerp(bottom,t)+Vector((x*r,y*r,0))
        for t in (.231,.472,.584):
            rod('Oleo collar',pt(t-.011,0,0),pt(t+.011,0,0),r*1.058,'steel','gear',key,24)
        for sign in (-1,1):
            tube('Hydraulic feed',[pt(t,-.996,sign*.446) for t in (.201,.391,.561)],
                 .069*r,'ink','gear',key)
            for t in (.222,.538):
                rod('Coupling',pt(t-.012,-.996,sign*.446),pt(t+.012,-.996,sign*.446),
                    .106*r,'gold','gear',key,8)

def detailing(kit,tri):
    oleos(kit,tri)
    # Paint on the stationary fin follows the actual varying chord.
    if tri:
        nose=lambda z:34.751+bd.L-46.68+1.323*(z-6.071)
        rear=lambda z:41.219+bd.L-46.68+.839*(z-6.071)
        gauge=lambda z:.102
        start=8.39
    else:
        nose=lambda z:36.523+bd.L-46.61+6.338*(z-5.523)/7.277
        rear=lambda z:42.886+bd.L-46.61+2.551*(z-5.523)/7.277
        gauge=lambda z:.111-.035*(z-5.523)/7.277
        start=11.18
    for f,tag in air.SIDES:
        for dz,h,mat in [(0,.074,'gold'),(.136,.216,'ice')]:
            def accent(t,u):
                z=start+dz+u+.397*t
                chord=rear(z)-nose(z)
                return P(nose(z)+chord*t,f*(chord*d.naca(t,gauge(z))+.009),z)
            strip('Fin flash',[[accent(t,u) for u in (0,h)]
                for t in span(.033,.616,45)],mat,'vstab')
    for x in (9.73,bd.L-(19 if tri else 14)):
        z=bd.ring(x)[2]
        foil('VHF blade',[(P(x,0,z-.034),.336),(P(x+.112,0,z+.327),.139)],
             (-1,0,0),(0,1,0),'white','fuselage',tc=.171)
    x=16.1 if tri else 20.41
    top=bd.ring(x)[2]
    rod('Beacon base',P(x,0,top-.012),P(x,0,top+.036),.094,'trim','fuselage',None,24)
    oval('Beacon lens',P(x,0,top+.044),(.081,.081,.057),'red','fuselage')

def wiper(f):
    # Trace the real curved model pane instead of using a chord through it.
    pane=d.BY_NAME['Front windshield'].data
    def pt(i,j,depth):
        p=pane.vertices[i*25+j].co.copy()
        return p+Vector((-depth,f*.25*depth,.37*depth))
    foot=pt(0,21,0)
    z=foot.z-.092
    _,b,t=bd.ring(bd.L/2-foot.x)
    a=math.acos((2*z-b-t)/(t-b))
    base=bd.section(bd.L/2-foot.x,a,f)
    pivot=bd.section(bd.L/2-foot.x,a,f,.061)
    rod('Wiper pivot',base,pivot,.028,'trim','windshield')
    tube('Wiper arm',[pivot,pt(1,20,.06),pt(3,14,.06)],.012,'ink','windshield')
    rod('Wiper clevis',pt(3,14,.06),pt(3,14,.028),.016,'trim','windshield')
    tube('Wiper blade',[pt(3,j,.028) for j in range(4,23,2)],.014,'ink','windshield')

def cove(w,aps,gap):
    # The lower spar must stay clear of the carriage as the flap starts
    # to rotate. Only the thin upper lip spans the slot in cruise.
    for a,b,f,_ in aps:
        strip('Cove lip',[[w.point(y,t,1,lift) for t,lift in (
            (f-gap+.0001,0),(f-.003,0),(f-.003,-.009),(f-gap+.0001,-.028))]
            for y in span(a,b,18)],'white','wing',None,True,True)
