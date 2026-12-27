"""LCF and A321neo details, in metres. See models/blender/README.md v456.
Stations run aft from the nose. Positive lateral coordinates are port.
"""
from math import asin, cos, sin, pi, tau, radians as rad
import bpy
from mathutils import Vector
from airframe_parts import d, c, rod, strip, tube, span, joint


def palette():
    for label, color in {
        'alloy':(.48,.555,.59), 'charcoal':(.041,.053,.064), 'boot':(.012,.017,.022),
        'label':(.94,.48,.058), 'oxide':(.39,.122,.035), 'plating':(.22,.26,.27),
        'primer':(.30,.39,.31), 'seat':(.022,.085,.172), 'cushion':(.058,.165,.284),
        'mist':(.716,.787,.834), 'light':(.92,.976,1.), 'aisle':(.072,.095,.135)
    }.items():
        d.M[label]=c.material('456 '+label,color,.6 if label in ('alloy','plating') else .09)


def P(s,y,z):
    return Vector((d.X(s),y,z))


def pad(name,center,size,mat,part='fuselage',key=None,bevel=.015,lean=0):
    """Rounded rectangle loft with small end chamfers. No modifier dependencies."""
    x,y,z=center
    a,b,h=[value/2 for value in size]
    r=min(a*.84,b*.84,bevel)
    edge=min(h*.46,r*.48)
    rings=[]
    for height,inset in [(-h,edge),(-h+edge,0),(h-edge,0),(h,edge)]:
        ring=[]
        for i,(u,v) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for t in span(i*pi/2,(i+1)*pi/2,3):
                ring.append((x+u*(a-r)+(r-inset)*cos(t)-height*lean,
                             y+v*(b-r)+(r-inset)*sin(t),z+height))
        rings.append(ring)
    return strip(name,rings,mat,part,key,True,True)


def remove(ob):
    d.OBJECTS.remove(ob)
    bpy.data.objects.remove(ob,do_unlink=True)


def fan_detail(center,pw,tag):
    # Clamps and harnesses sit on the fan case, never on a translating sleeve.
    x,y,z=center
    radius,start,end=(1.382,1.105,2.07) if pw else (1.085,.84,1.84)
    for side in (-1,1):
        def point(t,a,h=0):
            a=rad(a)
            return Vector((x-start-(end-start)*t,y+side*(radius+h)*sin(a),z+(radius+h)*cos(a)))
        for i,angle in enumerate((55,59,72,114,119,132)):
            path=[point(t,angle+off,.012) for t,off in [(0,0),(.19,0),(.31,6),(.68,6),(.81,2),(1,2)]]
            tube('Case harness',path,.011 if i%2 else .016,('boot','oxide','alloy')[i%3],'engine')
            for a,b in ((.05,.105),(.90,.95)):
                offset=0 if a<.2 else 2
                rod('Coupling nut',point(a,angle+offset,.012),point(b,angle+offset,.012),.022,'alloy','engine',None,8)
        pad('Accessory junction',point(.49,88),(.35,.085,.234),'plating','engine',bevel=.032)
        for t in (.39,.5,.61):
            a=point(t,88,.042)
            rod('Connector',a,a+Vector((0,side*.019,0)),.026,'label','engine',None,12)
        # External cowl catches follow the opening panel.
        key='fan_cowl_'+tag+('_left' if side>0 else '_right') if pw else 'fan_cowl_'+tag+str(side)
        for u in (.13,.48,.87):
            depth=start+u*(end-start)
            if pw:
                r=1.474+.016*min(1,(depth-1.01)/.39,(2.16-depth)/.34)
            else:
                r=1.320-.050*min(1,(depth-.633)/.76)-.01*max(0,(depth-1.39)/.56)
            pad('Cowl fastener',(x-depth,y+side*.091,z-r+.003),(.111,.104,.016),'plating','engine',key)
            pad('Cowl latch',(x-depth,y+side*.091,z-r-.006),(.067,.076,.008),'alloy','engine',key)
    if pw:
        # A swept, twisted blade row around the 94-inch class centrebody.
        fan='pw4062_rotor_'+tag
        for i in range(38):
            rows=[]
            for t in span(0,1,9):
                r=.285+.85*t
                row=[]
                for a in span(0,tau,10)[:-1]:
                    b=tau*i/38+.086*t+.098*cos(a)
                    row.append((x-.805+.062*t+.081*cos(a)+.009*sin(a),y+r*cos(b),z+r*sin(b)))
                rows.append(row)
            strip('PW4062 blade',rows,'alloy','engine',fan,True,True)
        profile=[(.35,.004),(.373,.064),(.426,.119),(.508,.17),(.64,.222),(.82,.278),(.937,.305)]
        d.revolve('PW spinner',center,profile,'charcoal','engine',fan,64)
        ribbon=[]
        for i,((a,r),(b,s)) in enumerate(zip(profile,profile[1:])):
            for t in span(0,1,18)[:-1]:
                q=(i+t)/6
                angle=q*1.42*tau
                radius2=r+(s-r)*t+.003
                ribbon.append([(x-a-(b-a)*t,y+radius2*cos(angle+w),z+radius2*sin(angle+w)) for w in (-.086,.086)])
        strip('PW spinner stripe',ribbon,'light','engine',fan)
    else:
        # LEAP nacelle strake on the inboard half moves with that cowl.
        side=-1 if tag=='L' else 1
        key='fan_cowl_'+tag+str(side)
        rows=[]
        for t in span(0,1,16):
            rr=1.31-.055*t
            rise=.017+.18*sin(pi*.7*t)
            rows.append([(x-.86-.961*t,y+side*(rr-.019+h)*.811,z+(rr-.019+h)*.585+u)
                         for h,u in [(0,-.018),(rise,-.005),(rise,.005),(0,.018)]])
        strip('Inboard chine',rows,'alloy','engine',key,True,True)


def triple_slot(w,tag,flaps,stroke):
    """Three telescoping elements on each of the four 747 TE flap assemblies."""
    for i,(a,b,f,tracks) in enumerate(flaps):
        # The shared widebody spar reserves 3.6% chord for the shroud.
        # Close this space above the mechanism, retaining a deployment gap.
        sections=[]
        for y in span(a,b,12):
            station=[]
            for u,v in ((.036,-.004),(.022,0),(.0024,-.008),(.0024,-.029),(.022,-.051),(.036,-.061)):
                station.append(w.point(y,f-u,1,v))
            sections.append(station)
        strip('Flap upper shroud '+tag,sections,'white','wing',None,True,True)
        root=f'flap_{tag}_{i}'
        old,=[o for o in d.OBJECTS if o.get('joint')==root and o.name.startswith('flap_')]
        remove(old)
        for ob in d.OBJECTS:
            if ob.get('joint')==root and 'slide' in ob:del ob['slide']
        d.RIG[root]['travel']=stroke
        # Preserve original fairing and rail pivot. Both smaller vanes
        # translate in that pivot's frame so their slots widen progressively.
        cuts=[f,f+.38*(1-f),f+.765*(1-f),1]
        for j,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
            key=root
            if j:
                key=root+('_middle' if j==1 else '_aft')
                p=w.point(a,lo)
                joint(key,p,w.point(b,lo)-p,rad(5 if j==1 else 12),'flaps','wing',root,
                      probe=w.point((a+b)/2,hi),want=d.DOWN)
                d.RIG[key]['travel']=(-.102*j,0,-.02*j)
            rows=[]
            for y in span(a,b,6):
                row=[]
                for side in (1,-1):
                    for t in span(0,pi,14)[::side]:
                        rel=.5-.5*cos(t)
                        u=lo+(.003 if j else 0)+(hi-lo-(.003 if j else 0))*rel
                        # Keep a finite trailing lip at each division.
                        row.append(w.point(y,u,side*(.52+.48*sin(t))))
                rows.append(row)
            strip(('Fore flap','Main flap','Aft flap')[j],rows,'control','wing',key,True,True)


def lcf_demo():
    from classic_transport import animation
    from transport_parts import linear_gear_motion
    end=animation()
    for key,r in d.RIG.items():
        if r['channel']!='swingtail':continue
        ob=r['object']
        ob.animation_data_clear()
        motion=r['motion']
        track=[(0,0)]+[(2.4+t*.94,u) for t,u in motion]+[(4.97-t*.94,u) for t,u in reversed(motion)]
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,v in track:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(ob)
    return end


def lcf_bay():
    # Triumph supplied 21 latch-pin actuators. The individual stations,
    # stroke and the teaching delay before swinging are approximations.
    for name in ('swing_fuselage','swing_hstab','swing_vstab'):
        d.RIG[name]['motion']=[(0,0),(.16,0),(1,1)]
    key='latch_pins'
    joint(key,(0,0,0),(1,0,0),0,'swingtail','fuselage',motion=[(0,0),(.13,1),(1,1)])
    d.RIG[key]['travel']=(.205,0,0)
    for angle in span(22,338,20):
        a=rad(angle)
        p=d.hull_point(48.5,a,-.255)
        y,z=p.y,p.z
        def at(s):return P(s,y,z)
        d.revolve('Latch pin actuator',at(48.006),[(0,.042),(0,.070),(.269,.070),(.269,.042),(0,.042)],'plating','fuselage',None,24)
        rod('LCF lock pin',at(48.311),at(48.674),.031,'alloy','fuselage',key,20)
        for station,parent in [(48.346,None),(48.696,'swing_fuselage')]:
            # Hollow bush, including the inner bore at both ends.
            profile=[(-.051,.048),(-.051,.089),(-.038,.099),(.044,.099),(.051,.087),(.051,.048),(-.051,.048)]
            d.revolve('Lock eye',at(station),profile,'alloy','fuselage',parent,24)
            tip=d.hull_point(station,a,-.063)
            rod('Latch mount',at(station).lerp(tip,.39),tip,.045,'primer','fuselage',parent)
        d.revolve('Lock indicator',at(48.278),[(0,.042),(0,.064),(.024,.064),(.024,.042),(0,.042)],'label','fuselage',None,24)
    for f in (1,-1):
        strip('Deck edge lining',[[P(s,f*y,z) for y,z in
              [(3.027,5.184),(3.163,5.222),(3.274,5.381),(3.319,5.47)]]
              for s in (15.184,47.93)],'plating','fuselage')
        for y,z in ((2.94,5.49),(3.347,6.2),(3.49,6.72)):
            rod('Hold conduit',P(15.04,y*f,z),P(48.06,y*f,z),.037,'plating','fuselage')
        for i in range(23):
            s=15.598+i*1.394
            pad('Sidewall service panel',P(s,f*3.321,5.89),(1.306,.062,.94),'mist',bevel=.028)
            pad('Local control',P(s,f*3.261,5.92),(.388,.063,.366),'plating')
            for a in (-.105,0,.105):
                rod('Selector',P(s+a,f*3.23,5.94),P(s+a,f*3.205,5.94),.028,
                    'label' if not a else 'light','fuselage')
            rod('Deck stanchion',P(s,3.008*f,5.125),P(s,f*3.325,5.72),.039,'alloy','fuselage')
            pad('Pallet shoe',P(s,2.781*f,5.205),(.363,.186,.122),'plating')
            pad('Pallet restraint',P(s,2.781*f,5.288),(.217,.124,.05),'label')
            pad('Deck joint',P(s,1.552*f,5.135),(.018,3.056,.015),'charcoal')
            a=rad(60)
            p=P(s,3.97*f*cos(a),7.91+3.97*sin(a))
            pad('Cargo light',p,(.725,.145,.064),'light')
        for a in (44,72,82):
            for h in (3.963,4.035):
                v=rad(a)
                rod('Crown trunk',P(15.13,f*h*cos(v),7.91+h*sin(v)),
                    P(48.09,f*h*cos(v),7.91+h*sin(v)),.031,'alloy','fuselage')
        for s in (48.91,50.18,51.45,52.72):
            pad('Tail shoe',P(s,2.74*f,5.208),(.43,.177,.126),'plating',key='swing_fuselage')
    # Extend the lower holds inboard beyond the previous shallow cut-out.
    # Close the service bay beneath the roller deck, not the loading aperture.
    for s,j in ((47.824,None),(49.164,'swing_fuselage')):
        # Clip the actual two-lobe section at deck level. The lobe switch
        # jumps past the sill, so interpolate on the bridging face.
        section=[d.hull_point(s,rad(a),-.084) for a in range(180,361,5)]
        profile=[]
        for lo,hi in zip(section,section[1:]):
            if (lo.z<=5.069)!=(hi.z<=5.069):
                profile.append(lo.lerp(hi,(5.069-lo.z)/(hi.z-lo.z)))
            if hi.z<=5.069:profile.append(hi)
        strip('Lower bay end wall',[[v+Vector((u,0,0)) for v in profile] for u in (-.035,.035)],
              'plating','fuselage',j,True,True)
        for i in range(-4,5):
            y=i*.62
            z=5.402-(3.105**2-y*y)**.5
            rod('Bulkhead stiffener',P(s+(.048 if not j else -.048),y,z),P(s+(.048 if not j else -.048),y,5.008),.043,'alloy','fuselage',j)
    for a,z in ((15.3,2.71),(44.2,2.84)):
        for i in range(10):
            s=a+.19+.25*i
            rod('Hold ball mat',P(s,1.41,z+.049),P(s,-1.564,z+.049),.038,'alloy','fuselage')
        for y in (-1.30,0,1.3):
            pad('LD restraint rail',P(a+1.32,y,z+.076),(2.56,.074,.04),'plating')
        for s in (a+.11,a+2.53):
            rod('Hold jamb guard',P(s,1.5,z+.09),P(s,1.5,z+1.61),.038,'label','fuselage')
        for i in range(8):
            s=a+.192+.32*i
            tube('Net webbing',[P(s,1.544,z+.028),P(s+.133,1.43,z+.85),P(s,1.544,z+1.628)],
                 .016,'oxide','fuselage')
        for i in range(1,6):
            rod('Cross webbing',P(a+.106,1.47,z+i*.263),P(a+2.54,1.47,z+i*.263),
                .013,'charcoal','fuselage')
        pad('Hold ceiling light',P(a+1.32,.24,z+1.631),(1.17,.19,.047),'light')
    for s in (8.495,9.10):
        rod('Entry handrail',P(s,1.3,5.17),P(s,1.3,6.645),.032,'alloy','cockpit')
    for i in range(4):
        pad('Crew stair',P(8.8,-.38+i*.32,5.53-i*.139),(.81,.327,.086),'plating','cockpit')
    pad('Crew bulkhead',P(8.8,-.77,5.84),(.96,.07,1.72),'mist','cockpit')
    pad('Equipment panel',P(8.8,-.72,6.04),(.631,.076,.68),'charcoal','cockpit')
    for i in range(4):
        pad('Equipment drawer',P(8.8,-.659,5.815+i*.149),(.55,.08,.102),'alloy','cockpit')


def clear_deck(lcf):
    """Blend buried wing-box vertices below each deck without changing the exposed wing."""
    for ob in d.OBJECTS:
        if ob.name.startswith('Wing torsion box'):
            if lcf:
                # Insert a root section so long triangles do not bridge
                # the deck between the centre box and the first wing rib.
                import bmesh
                bm=bmesh.new()
                bm.from_mesh(ob.data)
                y0=3.36 if ob.name.endswith(' L') else -3.36
                bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],
                                       plane_co=(0,y0,0),plane_no=(0,1,0))
                bm.to_mesh(ob.data)
                bm.free()
            for v in ob.data.vertices:
                y=abs(v.co.y)
                top=5.031+max(0,y-3.307)*.44 if lcf else 3.338+max(0,y-1.78)*.38
                v.co.z=min(v.co.z,top)
        if not lcf and ob.name.startswith('Belly fillet'):
            for v in ob.data.vertices:
                v.co.z=min(v.co.z,3.329+max(0,abs(v.co.y)-1.728)*.45)
        if not lcf and ob.name.startswith('Drag brace') and ob.get('joint')=='gear_nose':
            # The stowed rod end sits under the boarding floor.
            pivot=Vector(d.RIG['gear_nose']['pivot'])
            for v in ob.data.vertices:
                if v.co.x>pivot.x+.35:v.co.x-=.149


def lcf_windows(forebody):
    def glass(s,angle,lift):
        return forebody(s,rad(angle),lift)
    for f in (-1,1):
        def skin(label,corners,colour,lift,part='windshield'):
            rows=[]
            for t in span(0,1,12):
                row=[]
                for u in span(0,1,7):
                    coords=[(a*(1-t)+b*t)*(1-u)+(d0*(1-t)+c0*t)*u
                            for a,b,c0,d0 in zip(*corners)]
                    v=glass(*coords,lift)
                    v.y*=f
                    row.append(v)
                rows.append(row)
            strip(label,rows,colour,part)
        for corners in [[(5.017,89.1),(5.35,57.2),(5.951,60.6),(5.606,89.1)],
                        [(5.386,56.0),(6.117,41.72),(6.408,51.3),(6.021,59.8)],
                        [(6.191,41.2),(7.076,36.2),(7.139,46.0),(6.477,50.7)]]:
            skin('Windscreen gasket',corners,'charcoal',.027)
            ss,aa=[sum(col)/4 for col in zip(*corners)]
            skin('747 glazing',[(ss+(s-ss)*.90,aa+(a-aa)*.88) for s,a in corners],'glass',.036)
        p=[glass(s,a,.059) for s,a in [(5.34,58),(5.145,73),(5.047,86)]]
        for v in p:v.y*=f
        tube('747 wiper',p,.017,'boot','windshield')
        for i in range(13):
            s=2.41+i*.452
            # Include the plugged positions on the freighter's retained nose.
            def port(t,u,lift):
                a=rad(9.6+u)
                v=forebody(s+t,a,lift)
                v.y*=f
                return v
            for lift,w,h,col in [(.022,.135,3.19,'alloy'),(.029,.114,2.88,'glass' if i<7 or i==11 else 'white')]:
                strip('Nose cabin window',[[port(w*t*cos(a),h*t*sin(a),lift) for a in span(0,tau,24)[:-1]]
                      for t in (.052,.5,1)],col,'cockpit',None,True)
        # Right side closed service outline. Left side door gets cut in the next pass.
        def patch(label,a,b,low,high,col):
            rows=[]
            for x in span(a,b,6):
                row=[]
                for h in span(low,high,10):
                    z=forebody(x,0).z
                    ht=abs(forebody(x,pi/2 if h>z else -pi/2).z-z)
                    pt=forebody(x,asin((h-z)/ht),.018)
                    pt.y*=f
                    row.append(pt)
                rows.append(row)
            strip(label,rows,col,'cockpit')
        for s0,s1,a0,a1 in ((8.31,8.344,4.97,6.81),(9.25,9.29,4.97,6.81),(8.31,9.29,6.77,6.81),(8.31,9.29,4.97,5.01)):
            patch('Crew door outline',s0,s1,a0,a1,'control')
        patch('Crew port',8.735,8.94,5.85,6.134,'glass')
        patch('Crew handle',8.61,8.674,5.85,6.18,'charcoal')

def gear_detail(lcf):
    # Coordinates of the strut heads and wheel centres match each native rig.
    for tag,f in [('nose',0),('L',1),('R',-1)]:
        key='gear_'+tag
        top=Vector(d.RIG[key]['pivot'])
        wheel=P(33.34,5.5*f,.6604) if lcf else P(21.97,3.795*f,.5842)
        if not f:wheel=P(7.74,0,.635) if lcf else P(5.07,0,.315)
        if not lcf:
            r=.143 if f else .093
            for t in (.089,.252,.472,.571,.6):
                rod('Strut ferrule',top.lerp(wheel,t),top.lerp(wheel,t+.022),r+.014,'alloy','gear',key,32)
            for g in (-1,1):
                off=Vector((.044,g*(r+.012),0))
                off2=Vector((.024,g*(.111 if f else .071),0))
                path=[top.lerp(wheel,t)+(off if t<.61 else off2) for t in (.157,.574,.646,.799,.906)]
                tube('Flexible leg hose',path,.011,'boot','gear',key)
                for t in (.207,.533):
                    rod('Hydraulic union',top.lerp(wheel,t)+off,top.lerp(wheel,t+.035)+off,.019,'oxide','gear',key,10)
            for t,u in ((.542,0),(.696,-.205),(.826,0)):
                hub=top.lerp(wheel,t)+Vector((u,0,0))
                for g in (-1,1):
                    rod('Link clevis',hub,hub+Vector((0,g*.063,0)),.041,'plating','gear',key)
                    rod('Link bolt',hub+Vector((0,g*.063,0)),hub+Vector((0,g*.077,0)),.024,'alloy','gear',key,6)
            if f:
                for g in (-1,1):
                    for i in range(4):
                        a=.116+.022*i
                        rod('Carbon brake pack',wheel+Vector((0,g*a,0)),wheel+Vector((0,g*(a+.018),0)),
                            .172-.009*(i%2),'charcoal' if i%2 else 'plating','gear',key,32)
                    tube('Brake flexible',[wheel+Vector((.042,g*.168,.139)),wheel+Vector((.153,g*.181,.202)),
                        top.lerp(wheel,.762)+Vector((.104,g*.118,0))],.013,'boot','gear',key)
        if not f:
            for g in (-1,1):
                centre=top.lerp(wheel,.655 if lcf else .612)+Vector((.152 if lcf else .104,g*(.134 if lcf else .078),0))
                rod('Taxi lamp case',centre,centre+Vector((.089,0,0)),.07,'plating','gear',key,24)
                rod('Taxi lamp lens',centre+Vector((.09,0,0)),centre+Vector((.104,0,0)),.061,'light','gear',key,24)
        if not (lcf and f):continue
        for name in ('body_steer_'+tag,'bogie_'+tag):
            pivot=Vector(d.RIG[name]['pivot'])
            for j in (-1,1):
                axle=pivot+Vector((j*.72,0,0))
                for g in (-1,1):
                    for i in range(3):
                        y=.191+.036*i
                        rod('Brake disc stack',axle+Vector((0,g*y,0)),axle+Vector((0,g*(y+.031),0)),.183,
                            'plating' if i%2 else 'charcoal','gear',name,32)
                    if name.startswith('body'):
                        start=pivot+Vector((j*.226,g*.19,.014))
                        end=axle+Vector((-j*.081,g*.226,.124))
                        rod('Body brake stay',start,end,.029,'alloy','gear',name)
                        tube('Body hydraulic return',[start,start+Vector((j*.135,g*.064,.157)),end],.016,'boot','gear',name)

def airbus_cabin(bd):
    """Three seat modules per side; leave real access around the ACF exits."""
    # Keep curved reveals at the jambs but remove the placeholder walls
    # behind each opening. Side entry is now connected to the main aisle.
    for ob in list(d.OBJECTS):
        label=ob.name.split('.')[0]
        if label in ('Entry rail','Vestibule','Hold lining'):
            remove(ob)
        elif label in ('Door jamb','Threshold'):
            for v in ob.data.vertices:
                s=22.255-v.co.x
                if abs(v.co.y)<.38:
                    v.co.y=bd.wall(s,v.co.z,1 if v.co.y>0 else -1,-.125).y
        elif label in ('Well roof','Main well bulkhead','Arch return'):
            for v in ob.data.vertices:
                if v.co.z>3.5:
                    v.co.z=3.338+max(0,abs(v.co.y)-1.78)*.39
    clear_deck(False)
    # Main cabin. The centre wing box and gear roof remain under the floor.
    pad('Cabin deck',P(20.72,0,3.372),(30.14,3.471,.05),'aisle')
    pad('Aisle runner',P(20.72,0,3.402),(30.14,.523,.009),'charcoal')
    for f in (1,-1):
        rod('Floor path',P(5.68,f*.241,3.412),P(35.78,f*.241,3.412),.009,'mist','fuselage')
    for s in (5.644,35.813):
        for f in (-1,1):
            pad('Entry divider',P(s,f*.986,4.218),(.052,1.143,1.668),'mist')
            pad('Divider edge',P(s,f*.404,4.22),(.071,.028,1.65),'alloy')
        pad('Entry sign',P(s,0,5.133),(.05,.296,.122),'green')
    # 35 illustrative rows, 210 physical seats. Keep clear of both overwing
    # hatches and the shifted third door. No specific operator implied.
    rows=span(6.126,17.956,15)+span(20.11,25.927,7)+span(27.78,35.388,10)
    for s in rows:
        for f in (-1,1):
            pad('Triple beam',P(s,f*.971,3.721),(.211,1.336,.09),'plating')
            for y in (.483,1.434):
                pad('Seat foot',P(s,y*f,3.56),(.164,.069,.32),'alloy')
            for y in (.495,.962,1.429):
                pad('Seat pan',P(s,y*f,3.816),(.473,.437,.105),'cushion',bevel=.061)
                pad('Seat back',P(s+.208,y*f,4.156),(.084,.444,.78),'seat',bevel=.037,lean=.139)
                pad('Headrest',P(s+.219,y*f,4.473),(.117,.334,.199),'cushion',bevel=.043,lean=.142)
                pad('Tray table',P(s+.258,y*f,4.134),(.025,.344,.245),'mist',lean=.139)
            for y in (.261,.726,1.195,1.656):
                pad('Armrest',P(s+.018,y*f,4.032),(.377,.035,.063),'plating')
    # Moulded overhead bins, cabin lighting and recessed window liners.
    for a,b,count in ((5.7,26.29,16),(27.32,35.75,7)):
        strip('Ceiling',[[P(s,y,5.529-.176*y*y) for y in span(-1.03,1.03,18)] for s in (a,b)],'mist','fuselage')
        for f in (-1,1):
            for y,z in ((.653,5.418),(1.332,4.791)):
                rod('LED housing',P(a,y*f,z),P(b,y*f,z),.026,'light','fuselage')
            for j in range(count):
                s=a+(b-a)*j/count
                t=a+(b-a)*(j+1)/count
                strip('Airspace locker',[[P(v,f*y,z) for y,z in ((.754,5.395),(.764,5.25),(.798,5.121),
                      (.851,5.024),(.94,4.951),(1.08,4.886),(1.244,4.846),(1.49,4.85),(1.325,5.117),(1.073,5.343))]
                      for v in (s+.009,t-.009)],'mist','fuselage',None,True,True)
                pad('Bin handle',P((s+t)/2,.805*f,5.095),(.27,.024,.048),'plating')
    for ob in list(d.OBJECTS):
        if not ob.name.startswith('Cabin window pane'):continue
        s=22.255-sum(v.co.x for v in ob.data.vertices)/len(ob.data.vertices)
        f=1 if ob.data.vertices[0].co.y>0 else -1
        strip('Interior window reveal',[[bd.wall(s+w*cos(a),4.05+h*sin(a),f,off) for a in span(0,tau,26)[:-1]]
              for w,h,off in ((.174,.243,-.06),(.15,.205,-.093),(.124,.175,-.035))],'mist','fuselage',None,True)
        strip('Interior window',[[bd.wall(s+.126*t*cos(a),4.05+.177*t*sin(a),f,-.029) for a in span(0,tau,26)[:-1]]
              for t in (.05,1)],'glass','fuselage',None,True)
    # Entrance floors and transverse galleys forward and aft.
    for s,z in ((5.03,3.2),(26.82,3.24),(36.47,3.21)):
        # The sill meets the outside edge, gently rising to the aisle level.
        edge=abs(bd.wall(s+.635,z,1,-.087).y)
        strip('Cross aisle',[[P(x,y,h+dz) for x,dz in ((s-.636,0),(s+.636,0),(s+.636,-.023),(s-.636,-.023))]
              for y,h in ((-edge,z),(-.65,3.383),(.65,3.383),(edge,z))],'plating','fuselage',None,True,True)
        pad('Ceiling panel',P(s,0,5.146),(1.093,2.035,.05),'mist')
        for f in (-1,1):
            pad('Exit light',P(s,.937*f,5.097),(.311,.168,.035),'green')
    for s,sign in ((4.32,1),(37.18,-1)):
        pad('Galley wall',P(s,0,4.212),(.364,2.14,1.636),'mist')
        for y in (-.776,-.389,0,.389,.776):
            a=s+sign*.195
            pad('Trolley',P(a,y,3.866),(.096,.343,.822),'plating')
            pad('Cart face',P(a+sign*.055,y,3.866),(.017,.308,.715),'alloy')
            pad('Cart latch',P(a+sign*.073,y,4.132),(.034,.212,.048),'oxide')
            pad('Oven rim',P(a,y,4.741),(.07,.336,.393),'plating')
            pad('Oven glass',P(a+sign*.037,y,4.75),(.018,.292,.248),'charcoal')
    # Closed forward flight deck and trimmed rear bulkhead.
    for s in (4.115,37.382):
        pad('Galley partition',P(s,0,4.197),(.047,2.43,1.782),'plating')
    for s in (8.16,29.62,33.22):
        bulk=s>32
        a,b=(s-1.20,s+1.04) if bulk else (s-1.77,s+1.92)
        z=2.33 if bulk else (2.101 if s<10 else 2.109)
        w=1.02 if bulk else .856
        pad('Cargo deck',P((a+b)/2,0,z+.012),(b-a,2*w,.024),'plating')
        pad('Hold ceiling',P((a+b)/2,0,3.295),(b-a,2.566,.044),'mist')
        for u in (a,b):
            pad('Hold frame',P(u,0,(z+3.27)/2),(.056,1.72,3.27-z),'primer')
        for u in span(a+.1,b-.1,10):
            rod('Restraint net',P(u,.75,z+.04),P(u+.062,.883,3.242),.011,'oxide','fuselage')
        for h in span(z+.122,3.167,5):
            rod('Net cross strap',P(a,.812,h),P(b,.812,h),.012,'boot','fuselage')
        for y in (-.582,.394):
            pad('ULD track',P((a+b)/2,y,z+.037),(b-a,.099,.035),'alloy')
            for u in span(a+.117,b-.117,7):
                pad('Pallet detent',P(u,y,z+.069),(.072,.071,.037),'label')
        pad('Loading lamp',P(s,0,3.258),(.437,.142,.023),'light')
    for f in (-1,1):
        for s in (4.481,5.574,26.288,27.321,35.947,37.017):
            rod('Grab rail',P(s,f*1.269,3.491),P(s,f*1.269,4.663),.021,'alloy','fuselage')
