"""C929 air-show study and unbranded C939 size hypothesis.
Only the early CR929 reference envelope is dimensioned from a public brief.
No released production drawings: all kinematics and structural stations illustrative.
Blender -b -P tools/build_comac_studies.py -- --stage c929 c939
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from transport_parts import *
import build_c919_a35k_blender as air
from build_c919_a35k_blender import jets,panels,SIDES,UP,DOWN
from fleet44 import TYPES
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/comac'
X=lambda s:L/2-s

class Gear:
    wheel=staticmethod(braked_wheel)
    def __init__(self):
        self.axles=3 if study else 2
        self.reach=1.475 if study else .976
        self.tilt=10 if study else 12
        self.main_pair=(.696,.515) if study else (.65,.477)
        self.nose_pair=(.368,.393)
        self.bar_scale=1.43
        self.nose_hinge=3.36
        self.split=.75
        self.pivot=4.05 if study else 3.74
        self.partition=(1.20,3.02,track/2-.19) if study else (1.06,2.79,track/2-.25)
        self.outer=track/2+.69
        self.depth=self.reach+R+.23
        self.base=1.96 if study else 1.86
        self.crown=4.81 if study else 4.45
        self.roof_h=5.39 if study else 5.02
    def underside(self,y):
        lip=self.partition[1]
        return self.base+.048*min(y,lip)**2+.431*max(0,y-lip)
    def roof(self,y):
        return min(max(self.crown,self.roof_h-.02-12*max(0,y-self.partition[1]+.335)),
                   self.underside(y)+max(.13,(self.outer-y)*1.76))

def setup(id):
    global study,L,B,H,W,Z,nose,main,track,R,N,kit,hull,belly,doors,holds,engine
    study=id=='c939'
    L,B,H=TYPES[id].size
    reset(L,'silver' if study else 'white')
    d.ROOT=QA if '--stage' in sys.argv else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    for k,rgb in dict(steel=(.49,.56,.63),trim=(.29,.37,.45),control=(.82,.86,.92),
            mask=(.012,.016,.026),rubber=(.021,.024,.03),cobalt=(.028,.065,.49),
            cherry=(.79,.009,.035),study=(.085,.213,.281),ice=(.39,.79,.83)).items():
        d.M[k]=c.material(k,rgb,.56 if k=='steel' else 0)
    W,Z,nose,main,track,R,N=((6.38,5.49,6.24,37.36,10.94,.69,.525) if study else
                               (5.92,5.18,5.66,32.11,9.91,.678,.496))
    kit=Gear()
    # Singapore, February 2026: round shoulder, very low radome apex, almost
    # straight sill, long crown. The other study uses a longer elliptic forebody.
    if study:
        hull=[(0,.011,4.81,.013),(.12,.426,4.795,.42),(.57,1.02,4.84,.858),
              (1.56,1.63,4.98,1.42),(3.32,2.285,5.23,2.27),(5.67,2.857,5.413,2.89),
              (10.6,3.19,Z,3.19),(54.4,3.19,Z,3.19),(59.34,3.01,5.69,2.95),
              (64.58,2.32,6.31,2.15),(69.7,1.01,6.94,.97),(72.09,.22,7.06,.23)]
        doors=[6.67,18.14,23.03,46.36,57.65]
        holds=[(11.05,2.79,3.03,1.76),(50.2,2.79,3.03,1.76)]
        engine=(24.97,11.89,3.12,3.22,1.64,18)
    else:
        hull=[(0,.018,4.27,.018),(.066,.249,4.269,.207),(.34,.652,4.296,.512),
              (.88,1.108,4.416,.88),(1.46,1.438,4.608,1.237),(2.35,1.839,4.86,1.788),
              (3.65,2.261,5.039,2.302),(5.67,2.709,5.143,2.765),(8.46,2.96,Z,2.96),
              (46.41,2.96,Z,2.96),(50.2,2.796,5.321,2.801),(54.7,2.052,5.901,2.063),
              (59.46,.93,6.48,.986),(61.94,.346,6.659,.385),(62.47,.218,6.692,.233)]
        doors=[6.52,18.52,39.91,51.39]
        holds=[(9.34,2.66,2.76,1.728),(43.51,2.66,2.76,1.728)]
        engine=(21.79,10.04,2.841,2.92,1.524,22)
    belly=[(main+s*W,r*W,kit.base+W*h+off,W*h*sc) for s,r,h,sc,off in
       [(-2.16,.18,.336,.18,.025),(-1.59,.48,.264,.67,.08),(-.84,.578,.245,.98,0),
        (-.39,.601,.245,1,0),(.4,.591,.245,1,0),(.89,.48,.29,.72,.034),(1.36,.17,.33,.16,0)]]
    jets.X=d.X=panels.station_x=air.X=X
    jets.HULL=air.HULL=hull
    air.WIDE=True
    air.NLG,air.BASE,air.TRACK,air.WHEEL_Z,air.NOSE_Z,air.PIVOT=nose,main-nose,track,R,N,kit.pivot
    air.MAIN=(main-kit.depth,main+kit.depth,kit.outer)
    air.NOSE=(nose-3.86,nose+kit.split,.79)
    panels.UPDATED=True
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]

def underbody():
    body=c.loft('Pressure shell',[(X(s),r,z,h) for s,r,z,h in c.sampled(hull,.155)],d.M['white'],'fuselage',sides=112)
    fair=jets.loft('Wing body fairing',belly,'white')
    panels.open_wheel_bay(body,*air.NOSE,4.96)
    for ob in (body,fair):panels.open_wheel_bay(ob,*air.MAIN,kit.roof_h)
    air.rolling_gear('nose',0,kit)
    p=Vector(d.RIG['gear_nose']['pivot'])
    rod('Nose trunnion',p-Vector((0,.807,0)),p+Vector((0,.807,0)),.116,'steel','gear')
    rod('Nose yoke',p+Vector((.39,0,-.08)),p,.094,'steel','gear','gear_nose')
    a,b,y=air.NOSE
    for side,tag in SIDES:
        air.rolling_gear(tag,side,kit)
        p=Vector(d.RIG['gear_'+tag]['pivot'])
        rod('Main trunnion '+tag,p-Vector((.624,0,0)),p+Vector((.624,0,0)),.149,'steel','gear')
        for i in (-1,1):
            foot=p+Vector((i*.587,0,0))
            rod('Main bearing '+tag,foot,foot+Vector((0,0,kit.roof(abs(p.y))-p.z+.024)),.086,'trim','gear')
            rod('Yoke '+tag,p+Vector((i*.36,-side*.26,-.08)),p+Vector((i*.36,0,0)),.092,'silver','gear','gear_'+tag)
        for u in (.076,.33,.591):
            centre=p.lerp(Vector((X(main),side*track*.5,R)),u)
            rod('Oleo collar '+tag,centre-Vector((0,0,.036)),centre+Vector((0,0,.036)),.216,'steel','gear','gear_'+tag)
        air.bay(side,tag,kit)
        # Set the hinge below the curved skin. Leaving the pivot on the
        # chord would sweep the top lip through the outer well wall.
        for prefix,drop in [('nose_door_fwd_',.152),('nose_door_leg_',.062),
                            ('main_door_leg_',.14),('main_door_hinge_',.14)]:
            info=d.RIG[prefix+tag]
            obj=info['object']
            info['pivot']=Vector(info['pivot'])-Vector((0,0,drop))
            if prefix.startswith('main'):
                info['pivot'].y=side*(kit.outer-.111)
                info['pivot'].z=kit.underside(kit.outer)-.026
            obj.location=info['pivot']
            bpy.context.view_layer.update()
            for child in obj.children:child.matrix_parent_inverse=obj.matrix_world.inverted()
        for ob in d.OBJECTS:
            if ob.get('joint')=='nose_door_fwd_'+tag:
                for v in ob.data.vertices:v.co.x=min(v.co.x,X(a+.045))
            if ob.get('joint')=='bay_flank_'+tag:
                for v in ob.data.vertices:
                    if abs(v.co.x-X(main))<1:v.co.x+=math.copysign(.031,v.co.x-X(main))
                    v.co.y=side*min(abs(v.co.y),kit.outer-.024)
        # Overlapping edge seals carried on the door, lightly recessed
        # beneath the adjoining fairings. Short of the trunnion axis.
        lip,link=kit.partition[1:]
        for label,lo,hi,dx,dw in [('leg',lip+.025,link-.041,.43,.57),('hinge',link-.04,kit.outer-.252,.57,.658)]:
            for sign in (-1,1):
                def seal(v,u):
                    y=lo+(hi-lo)*v
                    x=dx+(dw-dx)*v
                    return (X(main+sign*(x+u)),side*y,kit.underside(y)-.043)
                strip('Shield lip',[[seal(t,u) for u in (-.018,.081)] for t in span(0,1,9)],
                      'control','gear','main_door_'+label+'_'+tag)
        strip('Hinge seal',[[(X(main+x),side*y,kit.underside(y)-.041)
            for x in (-.558,.558)] for y in (link-.036,link+.019)],'control','gear','main_door_hinge_'+tag)
        strip('Nose bay longeron',[[(X(s),side*y,z) for z in (panels.lower_shell(hull,s,y),4.91)]
              for s in span(a,b,48)],'trim','gear')
        for s in (a,b):
            strip('Nose bay frame',[[(X(s),side*i,z) for z in (panels.lower_shell(hull,s,i),4.91)]
                  for i in span(0,y,24)],'trim','gear')
        for s in span(a+.28,b-.25,8):
            rod('Recess stiffener',(X(s),side*.755,4.865),(X(s),side*.755,panels.lower_shell(hull,s,.755)+.17),.024,'silver','gear')
    strip('Nose well roof',[[(X(s),i,4.91) for i in (-y,y)] for s in (a,b)],'dark','gear')
    return body

def timeline():
    end=animate(True)
    for r in d.RIG.values():linear_gear_motion(r['object'])
    for ob in d.OBJECTS:
        if 'slide' not in ob:continue
        ob.animation_data_clear()
        ch=d.RIG[ob['joint']]['channel']
        track=([(0,0),(2.32,0),(2.69,1),(2.84,1),(3.19,0)] if ch=='reverse'
               else [(0,0),(.82,1),(1.6,.61),(2.24,0)])
        for t,u in track:
            ob.location=Vector(ob['slide'])*u
            ob.keyframe_insert('location',frame=1+60*t)
        linear_gear_motion(ob)
    return end

def build(id):
    setup(id)
    body=underbody()
    pts=dict(gear=(main,track/2,R),fuselage=(L*.26,0,Z+W/2))
    if '--pod' not in sys.argv:
        cabin(body)
        pts.update(cockpit=(4.33,2.1,Z+1.03),windshield=(2.33,.71,Z+1.04))
        if '--shell' not in sys.argv:
            for side,tag in SIDES:
                air.wing(side,tag,Wing())
                power(side,tag)
            tail()
            le,te,h,_,_,_,tip,*_=Wing().geometry()
            pts.update(engine=(engine[0]+1,engine[1],engine[2]),wing=(le(B*.263)+2,B*.263,h(B*.263)+.25),
              wingtip=(le(tip)+.79,tip+.52,h(tip)+.12),vstab=(L*.892,.09,H*.82),hstab=(L*.91,B*.091,Z+2.13))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    # Split reveal normals from the skin for indexed web rendering.
    import bmesh
    for ob in d.OBJECTS:
        if not ob.name.startswith(('Pressure shell','Door skin','Fin','Tailplane','Wing body fairing')):continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        hard=[e for e in bm.edges if e.is_manifold and e.calc_face_angle(0)>rad(44)]
        if hard:bmesh.ops.split_edges(bm,edges=hard)
        bm.to_mesh(ob.data)
        bm.free()
    labels=[j for j in jets.jet_controls() if any(r['channel']==j[0] for r in d.RIG.values())]
    for k,r in d.RIG.items():
        if r['channel'] in ('ailerons','rudder','elevators','trim'):r['motion']=[(-1,-1),(0,0),(1,1)]
    d.export_model(id,id,'SKY ARCHIVE / '+('C939 hypothetical study, dimensions and systems unconfirmed' if study else
        'C929 concept, early CR929 envelope and Singapore 2026 show model, illustrative systems'),labels,
        {k:(X(x),y,z) for k,(x,y,z) in pts.items()},timeline,takeoff=dict(
        batch=312,revision=5,concept=True,fixedGear=False,wheelCycleTurns=5,rigidBatches=True,wheelRadius=R*c.SCALE,unloadGear=.065,bogiePitch=kit.tilt,
        viewExtent=6.12,engines=2,takeoffFlaps=.36))
    if '--stage' in sys.argv:
        from build_airframe_batch import prune_quantized_faces
        prune_quantized_faces(QA/'models'/(id+'.json'))


def skin(side,s,z,pad=0):
    r,m,h=c.profile(hull,s)
    return Vector((X(s),side*(r*math.sqrt(max(0,1-((z-m)/h)**2))+pad),z))

def cabin(body):
    from build_an124 import stencil
    w=1.105
    sill=Z-.36
    for j,tag in SIDES:
        # Windshield: spherical front, adjacent flat-looking sliding pane and
        # tapered fixed rear light. Locate inner and outer edges by height,
        # not by equal angles: the radome and crown have different curvature.
        def face(t,v,o):
            z=Z+.884+.825*v-.037*t
            def pc(s):
                r,m,h=c.profile(hull,s)
                return min(1,(z-m)/h)
            a,b=0,4
            for _ in range(22):
                s=(a+b)*.5
                if pc(s)>.9999:a=s
                else:b=s
            # Find the station on each radial plane between brow and sill.
            phi=rad(89.13-t*56)
            a,b=0,7
            for _ in range(19):
                s=(a+b)*.5
                if pc(s)>sin(phi):a=s
                else:b=s
            return jets.shell(s,math.degrees(phi),j,o)
        pane('Front light',face,[(.003,0),(.88 if study else .79,.015),(.61 if study else .51,.905),(.003,.827)],
             'windshield',radius=.075,off=.022)
        def border(v):
            t=(.88 if study else .79)-(.27 if study else .28)*v
            x,y,z=face(t,.015+.89*v,0)
            return L*.5-x,z
        def sidepane(t,v,o):
            s,z=border(v)
            return skin(j,s+.073+t*((5.96 if study else 5.38)-s),z-.19*t+.061*t*v,o)
        pane('Sliding light',sidepane,[(0,0),(.52,.018),(.39,.958),(0,1)],'cockpit',radius=.113,off=.021)
        pane('Quarter light',sidepane,[(.551,.025),(.963,.012),(.86,.43),(.54,.90),(.415,.955)],
             'cockpit',color='smoke',radius=.25,off=.021)
        for s,a in [(2.64,4),(3.25,-5),(4.18,-11)]:
            p=jets.shell(s,a,j,.003)
            rod('Pitot mast',p,p+Vector((.073,.101*j,0)),.022,'silver','cockpit')
            rod('Air data probe',p+Vector((.053,.101*j,0)),p+Vector((.304,.101*j,0)),.011,'ink','cockpit')
        if not study:
            # Lower course stops just short of the third and fourth door
            # jambs. The exact station is shared with the upper course.
            for lo,hi,col in [(0,8.19,'cobalt'),(8.58,9.53,'cherry')]:
                for aa,bb in [(41.068,51.338),(29,39.871)]:
                    def edge(t,du):
                        r=rad(t)
                        return min(bb,max(aa,43.2-12.8*sin(r)+1.58*cos(r)+du))
                    for a1,a2 in [(8,34.4),(34.4,39)]:
                        if a1>34:
                            if aa>40:continue
                            aa,bb=28,53
                        rows=[]
                        for t in span(a1,a2,45):
                            l,h=edge(t,lo),edge(t,hi)
                            if h-l>.006:rows.append([jets.shell(s,t,j,.018) for s in span(l,h,30)])
                        if len(rows)>1:strip('Lower ribbon',rows,col,'fuselage')
        for i,s in enumerate(doors):
            key=f'door{i}_{tag}'
            jets.opening_door(body,key,s,w,sill,2.01,j)
            # Lower the linked hinge below the vision panel. The inboard
            # end is on the jamb, the other follows the moving plug.
            dz=-.478
            arm=key+'_arm'
            height=sill+2.01*.53+dz
            shift=skin(j,s+.065,height,.031 if not study and i==3 else .004)-Vector(d.RIG[arm]['pivot'])
            for name in (arm,key):
                r=d.RIG[name]
                r['pivot']=Vector(r['pivot'])+shift
                r['object'].location=r['pivot']
                bpy.context.view_layer.update()
                for child in r['object'].children:child.matrix_parent_inverse=r['object'].matrix_world.inverted()
            for child in d.RIG[arm]['object'].children:
                if child.type=='MESH':
                    for v in child.data.vertices:v.co+=shift
            # Carry both inside and outside glazing with the plug, including
            # the thin gap between the structural door and the weatherstrip.
            def wall(s,z,pad):return skin(j,s,z,pad if pad>0 else pad-.027)
            mid=s+w*.5
            pane('Door light',wall,[(mid-.099,Z+.64),(mid+.099,Z+.64),(mid+.099,Z+.922),(mid-.099,Z+.922)],
                 'fuselage',key,radius=.48,off=.017)
            strip('Vestibule',[[Vector((X(q),j*y,z)) for y in (.339,1.02,1.96)] for q,z in
                [(s+.008,sill+1.97),(s+.008,sill+.005),(s+w-.008,sill+.005),(s+w-.008,sill+1.97)]],
                'trim','fuselage')
            rod('Entry rail',(X(s+w-.113),j*1.86,sill+.18),(X(s+w-.113),j*1.86,sill+1.62),.023,'silver','fuselage')
            for z in (sill+.18,sill+1.62):
                rod('Entry bracket',(X(s+w-.113),j*1.86,z),(X(s+w-.008),j*1.86,z),.022,'silver','fuselage')
            rod('Rescue marker',skin(j,mid-.106,Z+1.23,.015),skin(j,mid+.106,Z+1.23,.015),.019,'cherry','fuselage',key)
        for start,end in zip(doors,doors[1:]):
            n=1+int((end-start-w-.907)/(.59 if study else .57))
            for s in span(start+w+.456,end-.451,n-1):
                if not study and 32.5<s<34:continue
                points=[]
                for dy,dz,pad in [(.159,.221,.037),(.132,.197,.044)]:
                    row=[]
                    for t in span(0,tau,28)[:-1]:
                        def curve(x):return math.copysign(abs(x)**.75,x)
                        row.append(skin(j,s+dy*curve(cos(t)),Z+.766+dz*curve(sin(t)),pad))
                    points.append(row)
                strip('Window gasket',points,'silver','fuselage',closed=True)
                mesh('Cabin glazing',points[1],[tuple(range(28))],'glass','fuselage')
        if not study:
            # Sweep the blue belt over the crown, with a white reveal before
            # the red stripe. Cut the band at the rear entry, never across it.
            for lo,hi,ink in [(0,8.19,'cobalt'),(8.58,9.53,'cherry')]:
                def ribbon(u,deg):
                    t=math.radians(deg)
                    s=43.2-12.8*sin(t)+1.58*cos(t)+u
                    return jets.shell(s,deg,j,.018)
                strip('Show ribbon',[[ribbon(u,t) for t in span(39,90,45)] for u in span(lo,hi,33)],ink,'fuselage')
            stencil('C929',lambda u,v:skin(j,13.19+j*(u-.5)*3.35,Z-.46+.531*v,.031),'cherry')
            stencil('COMAC',lambda u,v:jets.shell(13+j*(u-.5)*6.63,30.9+14.3*v,j,.047),'cherry')
        else:
            stencil('CONCEPT',lambda u,v:jets.shell(13+j*(u-.5)*6.1,31+10*v,j,.041),'study')
    for key,values in zip(('cargo_fwd','cargo_aft'),holds):jets.opening_door(body,key,*values,-1,True)
    x,r,z,h=hull[-1]
    d.revolve('APU exhaust',(X(x),0,z),[(-.09,r*.99),(.08,r*.89),(.077,.007)],'dark','fuselage',caps=True)

class Wing:
    stroke=(-.584,0,-.105)
    def geometry(self):
        root,kink,tip=(3.87,engine[1],31.65) if study else (3.59,engine[1],27.44)
        le=lambda y:(25.14 if study else 22.05)+(y-root)*(.686 if study else .65)
        end=main+(4.637 if study else 3.06)
        h=lambda y:(4.695 if study else 4.369)+y*(.091 if study else .105)
        tc=lambda y:.131-.00125*y
        chord=1.842 if study else 2.23
        te=lambda y:end+.037*(y-kink)+(le(tip)+chord-end-.037*(tip-kink))*max(0,y-kink)/(tip-kink)
        def split(a,b,n):
            p=span(a,b,n)
            return [(u+.067,v-.067) for u,v in zip(p,p[1:])]
        stop=23.24 if study else 20.602
        self.spans=split(root+.28,kink,2)+split(kink,stop,6 if study else 5)
        slats=[(root+.34,kink-.64)]+split(kink+.57,tip,7 if study else 6)
        outer=[kink+t*(stop-kink) for t in (.156,.508,.858)]
        edges=[(root,kink-.061,.895,[kit.outer+1.08]),(kink+.069,stop,.822,outer)]
        division=.48*stop+.52*tip
        return le,te,h,tc,root,kink,tip,None,slats,edges,[(stop+.132,division-.071),(division+.071,tip-.12)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*air.MAIN,kit.crown+.035)
        panels.open_wheel_bay(ob,*air.MAIN[:2],kit.partition[1]-.218,kit.roof_h)
    def finish(self,w,j,tag):
        # Short upturned sickle tip on the air-show model, thicker rolled
        # tip on the hypothetical design. Turn the profile normal with it.
        le,te,h,tc,root,kink,tip,*_=self.geometry()
        # Close the open aft box just ahead of each translating surface.
        # A narrow kerf still gives the nose of the flap room to rotate.
        _,_,_,_,_,_,_,_,slats,edges,ailerons=self.geometry()
        for i,(a,b,f,tracks) in enumerate(edges):
            self.cut(w.solid('Flap shroud '+tag,[a,b],f-.0361,f-.0068,'white','wing'))
            for y in tracks:
                # Attach the canoe to the fixed spar and its aft extension
                # to the underside of the moving flap, not to each other.
                p=w.point(y,f,-1)
                lower=p-Vector((0,0,.24))
                for x in (.68,.91):
                    start=lower+Vector((x,0,0))
                    rod('Fixed track post',start,w.point(y,f-x/(te(y)-le(y)),-1,.036),.062,'trim','wing')
                key='flap_'+tag+'_'+str(i)
                for x in (.201,.376):
                    start=lower-Vector((x,-j*.128,0))
                    rail=rod('Travel bracket',start,w.point(y+j*.128,f+x/(te(y)-le(y)),-1,.044),.038,'steel','wing',key)
                    rail['slide']=tuple(next(o['slide'] for o in d.OBJECTS if o.get('joint')==key))
        # At quarter travel the leading lip swings upwards under the
        # flap shroud. Keep the front edge of the movable canoe clear.
        for ob in d.OBJECTS:
            if ob.name.startswith('Moving flap track fairing tail') and ob['joint']=='flap_'+tag+'_1':
                for v in ob.data.vertices:v.co.z-=.058
        # The torsion box already terminates under the aileron hinge.
        for a,b in slats:w.solid('Droop web '+tag,[a,b],.161,.171,'white','wing')
        rows=[]
        for t in span(0,1,54):
            a=t*pi/2
            u=sin(a)
            v=1-cos(a)
            y=tip+.006+(B/2-tip-.006)*u
            z=h(tip)+.285*u+(1.837*v**1.38 if study else .997*v**1.67)
            front=le(tip)+(B/2-tip)*(.644*u+(.66 if study else .493)*v)
            chord=(te(tip)-le(tip))*(1-.55*u-.377*v)
            beta=math.atan2(.285*cos(a)+(2.535*v**.38 if study else 1.665*v**.67)*u,(B/2-tip)*cos(a))
            fs=[.5-.5*cos(pi*m/26) for m in range(27)]
            row=[]
            for sign in (1,-1):
                for f in (fs if sign==1 else reversed(fs)):
                    r=sign*max(.003,d.naca(f,tc(y))*chord)
                    row.append((X(front+f*chord),j*(y-sin(beta)*r),z+cos(beta)*r))
            rows.append(row)
        scale=(B/2-tip)/(max(abs(y) for row in rows for x,y,z in row)-tip)
        rows=[[(x,j*(tip+(abs(y)-tip)*scale),z) for x,y,z in row] for row in rows]
        strip('Curved tip '+tag,rows,'ice' if study else 'white','wingtip',closed=True,caps=True)
        oval('Nav lens',rows[15][0],(.061,.102,.043),'red' if j>0 else 'green','wingtip')

def tail():
    from build_an124 import stencil
    base,root,end,top,last,reach,hs,ht,hz=((7.31,54.1,66.3,65.81,69.36,11.76,58.92,65.19,7.22)
            if study else (6.99,46.945,56.716,56.42,59.66,10.12,52.842,57.61,6.725))
    ramp=lambda a,b:lambda z:a+(b-a)*(z-base)/(H-base)
    v=d.Surface(ramp(root,top),ramp(end,last),lambda z:0,lambda z:.105-.0021*(z-base),UP,(0,1,0))
    color='study' if study else 'cherry'
    v.solid('Fin',span(base,H,26),0,.692,color,'vstab',nf=23)
    v.hinged('rudder',base+1.32,H-.152,.713,rad(26),'rudder','vstab',color,(0,1,0))
    for j,tag in SIDES:
        def letter(u,t):
            p=v.point(base+(H-base)*(.25+.645*(u if j==1 else 1-u)),.536-.258*t,j)
            return p+Vector((0,j*.031,0))
        if not study:stencil('C929',letter,'white','vstab')
        key='trim_'+tag
        stab=d.Surface(lambda y:hs+(L-1.92-hs)*y/reach,lambda y:ht+(L-ht)*y/reach,
                       lambda y:hz+(.093 if study else .125)*y,lambda y:.107-.0017*y,(0,1,0),UP,j)
        joint(key,stab.point(.47,.376),(0,1,0),rad(5),'trim','hstab')
        stab.solid('Tailplane '+tag,span(.45,reach,18),0,.675,'white','hstab',key,nf=23)
        stab.hinged('elevator_'+tag,2.39,reach,.711,rad(22),'elevators','hstab','control',DOWN,parent=key)

def power(j,tag):
    s,y,z,diam,axial,count=engine
    top=Wing().geometry()[2](y)
    r=diam/1.8542
    pylon=[(1.284*axial,z+1.14*r),(1.79*axial,z+1.294*r),(5.55*axial,top+.086),(4.12*axial,z+1.06*r)]
    jets.engine(j,installation=((X(s),j*y,z),'Study',diam,axial,count,pylon))
    d.RIG['cowl_'+tag+'_-1']['angle']=-rad(36)
    d.RIG['cowl_'+tag+'_1']['angle']=rad(36)
    for m in (-1,1):
        for station in (.604,1.21,1.815):
            pts=[(X(s+station*axial),j*y+m*1.153*r*sin(t),z+1.153*r*cos(t)) for t in span(.36,2.72,43)]
            strip('Band clamp',[[p,(p[0]-.047,p[1],p[2])] for p in pts],'steel','engine')
        for angle in (1.37,1.6,1.81):
            def conduit(t):
                a=angle+.081*cos(t*pi)
                return (X(s+t*axial),j*y+m*1.161*r*sin(a),z+1.161*r*cos(a))
            tube('Bypass loom',[conduit(t) for t in span(.415,1.82,6)],.027,'silver' if angle!=1.6 else 'ink','engine')
    # Small contrasting witness on the cone. Illustrative, tied to fan shaft.
    stripe=[]
    for t in span(0,1,95):
        row=[]
        for a in (.017+.21*t,.043+.201*t):
            u=.22+.10*(a-.009)/.151 if a<.16 else .32+.27*(a-.16)/.112
            row.append((X(s+u*axial-.011),j*y+r*a*cos(8*t),z+r*a*sin(8*t)))
        stripe.append(row)
    strip('Cone stripe',stripe,'ink','engine','fan_'+tag)

if __name__=='__main__':
    for id in sys.argv:
        if id in ('c929','c939'):build(id)
