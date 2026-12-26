"""A330-743L BelugaXL. SI stations measured aft of nose, Z above apron.
Airbus AC A330-700L Dec 2025 figs 2-2-0, 2-3-0, 2-6-2, 2-7-0, 2-9-0,
2-12-0, 7-2-0 and 8-0-0. See README for measured vs inferred details.
Run through build_airframe_batch.py, which initializes the export rig.
"""
import sys,json
from pathlib import Path
from base64 import b64encode
from array import array
from math import asin,acos,sqrt
from airframe_parts import *
import build_c919_a35k_blender as air
from build_c919_a35k_blender import jets,panels

ROOT=Path(__file__).resolve().parents[1]
PAINT='models/textures/belugaxl.png'
L=63.10
DECK=5.09
TOP=12.94
NLG=8.18
MAIN=NLG+22.19
SIDES=[(1,'L'),(-1,'R')]
X=lambda s:L*.5-s
def P(s,y,z):return Vector((X(s),y,z))
def plated(ob,side=1):
    ob['belugaSide']=side
    return ob

def livery():
    # Project after geometry has been joined, before animation. The texture
    # thus remains registered on the moving hood, service doors and rudder.
    mat=c.material("F-GXLH • No.2",(.94,.965,.98))
    im=bpy.data.images.load(str(ROOT/PAINT))
    im.pack()
    node=mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image=im
    mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    for ob in d.OBJECTS:
        if not ob.get('belugaSide'):continue
        ob.data.materials[0]=mat
        uv=ob.data.uv_layers.new(name="Station")
        for loop in ob.data.loops:
            uv.data[loop.index].uv=uv_at(ob.data.vertices[loop.vertex_index].co,ob['belugaSide'],True)

def uv_at(v,side,blender=False):
    x,z=X(v[0]),v[2]
    if abs(side)==2:
        # Endplate motif has a separate island above the forward fuselage.
        x,z=x-57.0,z+6.0
        side//=2
    s=x/64
    t=((20 if side==1 else 40)-z)/40
    return (s if side==1 else 1-s,1-t if blender else t)

def pack():
    path=ROOT/'models/belugaxl.json'
    m=json.loads(path.read_bytes())
    m['texture']=PAINT
    byname={ob.name:ob for ob in d.OBJECTS}
    for group in list(m['parts'].values())+[s['e'] for s in m['surfaces']]:
        for e in group:
            ob=byname[e['name']]
            if not ob.get('belugaSide'):continue
            qu=array('H',(round(max(0,min(1,x))*65535) for v in ob.data.vertices for x in uv_at(v.co,ob['belugaSide'])))
            assert len(qu)==len(__import__('base64').b64decode(e['q']))//3
            e.update(t=1,u=b64encode(qu.tobytes()).decode())
    path.write_text(json.dumps(m,separators=(',',':')),encoding='utf8')

# The flight deck is below a *separate* cargo cross section. Neither the
# radome nor glazing rotates with the hood. Section at sill changes as the
# forward cheek becomes tangent to the width of the lower A330 barrel.
LOW=[(0,.022,2.83,.023),(.052,.277,2.82,.196),(.18,.515,2.81,.342),
     (.52,.94,2.83,.618),(1.01,1.34,2.86,.96),(1.55,1.65,2.93,1.256),
     (2.319,1.98,3.066,1.642),(3.26,2.24,3.35,2.05),(4.34,2.49,3.68,2.35),
     (6.17,2.72,4.07,2.559),(7.85,2.82,4.46,2.724),(12.35,2.82,5.055,2.679),
     (19.1,2.82,5.09,2.68),(21.2,3.02,5.09,2.76),(26.5,3.55,5.09,3.08),
     (28.2,3.57,5.09,3.14),(32.6,3.57,5.09,3.14),(36.3,3.25,5.09,2.95),
     (38.2,2.82,5.09,2.67),(42,2.82,5.09,2.65),(46,2.766,5.09,2.45),
     (50,2.52,5.18,1.905),(54,1.95,5.87,1.53),(57.3,1.31,6.48,1.136),
     (59.75,.73,7.0,.773),(61.16,.295,7.26,.325),(61.2,.246,7.265,.301)]
BROW=[(0,2.86),(.18,3.13),(.7,3.43),(1.18,3.56),(1.61,3.824),(2.319,DECK)]
# Side profile of mould line forward of the oblique cargo hinge.
FORE=[(5.09,2.18),(5.68,2.48),(7.2,3.45),(8.52,4.355),(9.63,5.18),
      (10.65,6.161),(11.45,7.197),(12.14,8.48),(12.58,9.625),
      (12.8,10.455),(12.91,11.16),(TOP,11.67)]
TAIL=[(11.67,1,TOP),(38.6,1,TOP),(41.4,.989,12.786),(43.57,.95,12.44),
      (47.5,.825,11.622),(50.4,.659,10.826),(53.3,.492,10.03),(56.5,.327,9.121),
      (59.75,.167,8.17),(61.16,.067,7.615),(61.2,.056,7.57)]
def sill(s):
    w,z,r=c.profile(LOW,s)
    if s<2.319:return 0
    if s<7.85:
        return min(w-.0003,2.82*sqrt(max(0,1-((s-7.85)/5.531)**2)))
    return min(2.82,w)

def lower(s,t,side,offset=0):
    w,z,r=c.profile(LOW,s)
    # t below 0 covers the rounded lower shell. Above 0 the shoulders
    # converge under the forward cargo hatch.
    if t<=0:
        return P(s,side*(w+offset)*cos(t),z+(r+offset)*sin(t))
    hi=c.profile(BROW,s)[0] if s<2.319 else max(z,DECK)
    a=acos(min(1,sill(s)/w))
    return P(s,side*(w*cos(t*a)+offset),z+(hi-z)*(sin(t*a)/sin(a) if a>.000001 else t))

def stations(lo,hi,step=.24):
    return span(lo,hi,max(3,math.ceil((hi-lo)/step)))

def cheek(s,t,side,off=0):
    # Window/inspection-panel parameter uses height, not polar angle.
    w,z,r=c.profile(LOW,s)
    high=c.profile(BROW,s)[0] if s<2.319 else max(DECK,z)
    a=acos(min(1,sill(s)/w))
    if t<z:y=w*sqrt(max(.001,1-((z-t)/r)**2))
    else:y=w*sqrt(max(.001,1-(sin(a)*(t-z)/max(.0001,high-z))**2))
    return P(s,side*(y+off),t)

def window_set(side,tag):
    # Wraparound front, sliding side glass and aft quarter. Curved frames
    # sit slightly proud of the black smile mask.
    for j,points in enumerate([
        [(1.437,3.685),(1.924,4.31),(2.37,4.336),(2.162,3.74)],
        [(2.213,3.745),(2.442,4.35),(3.107,4.366),(3.142,3.766)],
        [(3.21,3.769),(3.18,4.365),(3.448,4.319),(3.866,3.89),(3.672,3.76)]]):
        pane('Windshield '+tag+str(j),lambda s,z,h:cheek(s,z,side,h),points,
             'windshield',color='glass',radius=.105,off=.033)
    for s in (4.32,4.7,5.08):
        a=cheek(s,2.92,side,.01)
        rod('Pitot static probe',a,a+Vector((.15,.075*side,0)),.017,'steel','cockpit')
    for a,b in [((2.07,3.68),(2.64,3.95)),((2.07,3.68),(1.745,3.99))]:
        if b[0]>2.4:continue
        rod('Wiper',cheek(*a,side,.085),cheek(*b,side,.085),.017,'ink','cockpit')

def cap(s,side,t,inside=0):
    # Continuous arch, tangential shoulders and narrower A330 belly.
    w,peak=c.profile(TAIL,s)
    floor=max(DECK,c.profile(LOW,s)[1])
    f=sin(t*pi*.5)
    shoulder=(2.82+2.93*f-2.45*f*f+1.35*f**3)*cos(t*pi*.5)**.86
    # Saturate to an elliptical crown above the moulded lower shoulders.
    y=(1-min(1,f*2.65))*shoulder+min(1,f*2.65)*4.397*sqrt(max(0,1-((f-.421)/.579)**2))
    y+=(sill(s)-2.82*w)*(1-f)**2
    if w<.99:
        y=(y-(sill(s)-2.82*w)*(1-f)**2)*w+(sill(s)-2.82*w)*(1-f)**2
    return P(s,side*y*(1-inside),floor+(peak-floor)*f*(1-inside))


def lower_airframe(side,tag):
    # Split the shell on actual bay and door boundaries. The model has no
    # second closed hull under these leaves.
    x0,x1,half=air.NOSE
    m0,m1,_=air.MAIN
    door0,door1=41.28,44.06
    breaks=sorted(set([v[0] for v in LOW]+[door0,door1,45.21,46.09,10.80,12.30,x0,x1,m0,m1]))
    for a,b in zip(breaks,breaks[1:]):
        xs=stations(a,b,.068 if a<4 else .21 if a<13 or a>39 else .39)
        nose=x0<=a and b<=x1
        belly=10.80<=a and b<=12.30
        aft=side<0 and a>=door0 and b<=door1
        bulk=side<0 and a>=45.21 and b<=46.09
        well=a>=m0 and b<=m1
        def arc(s):
            w,z,r=c.profile(LOW,s)
            start=-acos((half if nose else .493 if belly else 0)/w)
            end=-.001
            if aft or bulk:
                end=asin((3.09-z)/r)
            return [lower(s,t,side) for t in span(start,end,32)]
        if not well:
            plated(strip('Pressure shell '+tag,[arc(s) for s in xs],'white','fuselage'),side)
            if aft or bulk:
                rows=[]
                for s in xs:
                    w,z,r=c.profile(LOW,s)
                    rows.append([lower(s,t,side) for t in span(asin(((3.8 if bulk else 4.77)-z)/r),0,10)])
                plated(strip('Upper coaming',rows,'white','fuselage'),side)
        if a<19.1:
            plated(strip('Flight deck shoulder '+tag,[[lower(s,t,side) for t in span(0,1,24)] for s in xs],
                     'white','cockpit' if 1.01<=a<4.34 else 'fuselage'),side)
        if 19.1<=a<38.2 and not well:
            plated(strip('Fairing return',[[lower(s,0,side),P(s,sill(s)*side,DECK)] for s in xs],
                   'white','fuselage'),side)
    # Nose wheel well: formed jambs, transverse ribs and hydraulic equipment.
    def ceiling(s,y):return P(s,side*y,4.914)
    for s in (x0,x1):
        strip('Nose bulkhead',[[P(s,side*y,panels.lower_shell(LOW,s,y)),ceiling(s,y)]
                 for y in span(0,half,16)],'bay','gear')
    strip('Nose bay sidewall',[[P(s,side*half,panels.lower_shell(LOW,s,half)),ceiling(s,half)]
            for s in stations(x0,x1)],'bay','gear')
    strip('Nose roof',[[ceiling(s,0),ceiling(s,half)] for s in (x0,x1)],'bay','gear')
    for s in span(x0+.14,x1-.14,9):
        rod('Wheel well frame',ceiling(s,0),ceiling(s,half),.028,'steel','gear')
    for h in [2.91,3.15,3.34]:
        rod('Hydraulic circuit',P(x0+.01,side*.733,h),P(x1-.01,side*.733,h),.021,'silver','gear')
    # Main bay is open through to the deck floor. Keep its central part
    # above the tips of the stowed tyres.
    for s in (m0,m1):
        strip('Centre box truss',[[P(s,y*side,4.94),P(s,y*side,5.057)] for y in [0,2.8]],'bay','gear')
    if side>0:
        # Crew access below the pressure cabin. No passenger door on the cheek.
        joint('belly_entry',P(12.31,0,panels.lower_shell(LOW,12.30,0)),(0,1,0),
              rad(78),'crew_door','fuselage')
        for key,offset,mat in [('belly_entry',0,'white'),(None,1.4,'bay')]:
            strip('Belly entry panel',[[P(s,y,panels.lower_shell(LOW,s,y)+offset) for y in span(-.48,.48,14)]
                  for s in stations(10.815,12.28)],mat,'fuselage',key)
        for s in span(10.95,12.18,6):
            rod('Entry ladder rung',P(s,-.31,panels.lower_shell(LOW,s,0)+.056),
                P(s,.31,panels.lower_shell(LOW,s,0)+.056),.033,'steel','fuselage','belly_entry')
    else:
        for key,a,b,high in [('cargo_aft',door0,door1,4.77),('bulk_door',45.21,46.09,3.80)]:
            # Main aft door pivots outwards. Smaller bulk access opens inwards.
            bulk=key=='bulk_door'
            hinge=cheek(a,high,side,.0)
            joint(key,hinge,(1,0,0),rad(91 if bulk else -136),key,'fuselage')
            def leaf(s,h,v=0):return cheek(s,h,-1,v)
            plated(strip('Hold hatch '+key,[[leaf(s,z) for z in span(3.115,high-.024,21)]
                  for s in stations(a+.026,b-.026)],'white','fuselage',key),side)
            ceiling=4.59 if bulk else high
            for s in (a,b):
                strip('Cargo jamb',[[leaf(s,z),leaf(s,z,-1.22)] for z in span(3.09,ceiling,16)],'steel','fuselage')
            for h in (ceiling,3.09):
                strip('Cargo jamb',[[leaf(s,h),leaf(s,h,-1.22)] for s in stations(a,b)],'steel','fuselage')
            strip('Hold liner',[[leaf(s,h,-1.22) for s in stations(a,b)] for h in span(3.09,ceiling,9)],'bay','fuselage')
            for s in span(a+.10,b-.10,4 if bulk else 8):
                strip('Cargo stiffener',[[leaf(s+v,z,-.04) for v in (0,.043)] for z in span(3.19,high-.137,9)],
                      'trim','fuselage',key)
    window_set(side,tag)

def hold():
    # Figs 2-7-0 / 055 and 2-6-2 / 007. The 60-degree hood pivots at the
    # roof instead of hauling the cockpit upwards with it.
    joint('nose_hatch',P(11.67,0,TOP+.025),(0,-1,0),rad(60),'nose_hatch','fuselage')
    def join(t):return 7.85+(11.67-7.85)*sin(t*pi/2)
    for side,tag in SIDES:
        def hood(t,q,inner=0):
            e=cap(join(t),side,t)
            s=c.profile(FORE,e.z)[0]+.139*max(0,1-t*t*4)
            return P(s+(join(t)-s)*(1-cos(q))-.012+.033*inner*(1-2*t),e.y*sin(q)*(1-inner*.027),
                     e.z+.010*(1-t)+(.055-.156*t)*inner)
        ts=span(0,.99965,56)
        qs=span(0,pi/2,34)
        plated(strip('Cargo hood '+tag,[[hood(t,q) for q in qs] for t in ts],
             'white','fuselage','nose_hatch'),side)
        strip('Cargo lining '+tag,[[hood(t,q,1) for q in qs] for t in ts],
               'control','fuselage','nose_hatch')
        for t in (0,.99965):
            strip('Hood coaming',[[hood(t,q),hood(t,q,1)] for q in qs],
                   'trim','fuselage','nose_hatch')
        strip('Hood rear seal',[[hood(t,pi/2),hood(t,pi/2,1)] for t in ts],
              'trim','fuselage','nose_hatch')
        for q in span(.12,1.46,9):
            strip('Hood stiffeners',[[hood(t,q+v,1.65) for v in [0,.027]] for t in ts],
                  'silver','fuselage','nose_hatch')
        for t in [.012,.17,.33,.5,.641,.805]:
            strip('Hood frame',[[hood(t+v,q,i) for v,i in ((0,1),(.002,1.55),(.014,1.55),(.016,1))]
                  for q in qs],'silver','fuselage','nose_hatch')
        # Continuous roof from the oblique door cut to the APU.
        plated(strip('Main deck barrel '+tag,[[cap(join(t)+.009+(14-join(t)-.009)*a,side,t)
            for a in span(0,1,16)]+[cap(s,side,t) for s in stations(14,61.2,.42)[1:]] for t in ts+[1]],
            'white','fuselage'),side)
        strip('Door surround '+tag,[[cap(join(t)+.018,side,t,dz) for dz in (0,.048)]
                 for t in ts],'silver','fuselage')
        strip('Cargo sidewall',[[cap(join(t)+.02+(51.34-join(t)-.02)*q,side,t,.049)
             for q in span(0,1,54)] for t in ts],'control','fuselage')
        for s in span(12.1,51.08,43):
            strip('Fuselage hoop',[[cap(s+v,side,t,h) for v,h in ((0,.048),(.017,.062),(.079,.062),(.093,.048))]
                   for t in ts[::2]],'trim','fuselage')
        strip('Aft bulkhead',[[cap(51.34,side,t,.049),P(51.34,0,cap(51.34,side,t,.049).z)]
              for t in ts],'bay','fuselage')
        for q in span(.22,1.53,8):
            line=hood(.009,q)
            rod('Locking lug',line,line+Vector((0,-side*.018,.092)),.044,'steel','fuselage','nose_hatch')
        for s in [6.08,46.48]:
            rod('Roller stop',P(s,.07*side,DECK+.04),P(s,2.55*side,DECK+.04),.042,'amber','fuselage')
        for y in [.45,1.34,2.16]:
            y*=side
            d.extrude('Load rail',[P(x,y+v,DECK+.03) for x,v in ((5.79,-.12),(5.79,.12),(46.95,.12),(46.95,-.12))],
                      (0,0,.04),'ink','fuselage')
            for x in span(5.87,46.91,46):
                rod('Load roller',P(x,y-.105,DECK+.074),P(x,y+.105,DECK+.074),.048,'steel','fuselage',n=10)
        strip('Freight floor',[[P(s,y*side,DECK-.014) for y in [0,sill(s)]] for s in stations(2.319,51.34,.13)],
              'trim','fuselage')
        for i in [side]:
            rod('Latch pin',P(11.477,i*.57,TOP-.013),P(11.477,i*.73,TOP-.013),.058,'steel','fuselage','nose_hatch')
        lower_airframe(side,tag)
    d.revolve('APU exhaust',P(61.14,0,7.27),[(0,.257),(.16,.236),(.16,.17),(0,.165)],'steel','fuselage')


class XLWing:
    """A330-700L 2-2-0 plan view. Use the diagram for station ratios,
    A330 structure for the leading-edge split. Foil thickness, seal and
    actuator geometry are visual approximations in metres."""
    shift=0.
    fence_sweep=1.75
    fence_taper=.94
    fence_span=1.143
    kink=9.23
    tip=29.
    slats=[(4.28,8.82),(9.98,13.025),(13.035,16.245),(16.255,19.472),
           (19.482,22.664),(22.674,25.808),(25.818,28.946)]
    flaps=[(3.65,9.223,.898,(7.46,)),(9.237,19.31,.762,(10.88,14.21,17.65))]
    ailerons=[(19.345,23.595),(23.605,27.78)]
    spoilers=[3.84,6.66,kink,11.94,14.42,16.96,19.37]

    def cut(self,ob):
        panels.open_wheel_bay(ob,*air.MAIN,4.665)
        if ob.name.startswith(('Wing torsion','Root trailing')):
            panels.open_wheel_bay(ob,*air.MAIN[:2],2.75,air.ROOF)

    def build(self,side,tag):
        le=lambda y:self.shift+19.24+.632*y
        te=lambda y:self.shift+32.28+.062*y+.286*max(0,y-self.kink)
        w=d.Surface(le,te,lambda y:4.515+.081*y,lambda y:.133-.00139*y,
                    (0,1,0),(0,0,1),side)
        spans=[(a+.021,b-.021) for a,b in zip(self.spoilers,self.spoilers[1:])]
        self.cut(w.spoiler_box('Wing torsion box '+tag,
                 [1.2,3.54,self.kink,19.495,23.60,27.82,self.tip],.123,.70,
                 'white',spans,.485,.665))
        for i,(u,v) in enumerate(spans):
            w.spoiler(f'spoiler_{tag}_{i}',u,v,.485,.665,43)
        self.cut(w.solid('Root trailing edge',[1.2,3.626],.7003,1,'white','wing',nf=18))
        self.leading(w,tag)
        for i,(u,v,f,tracks) in enumerate(self.flaps):
            key=f'flap_{tag}_{i}'
            self.spar(w,u,v,f,True,tag)
            flap=self.device(w,u,v,f,key,True)
            # Inboard panel has to clear the aft jamb before loading down.
            panels.move_panel(flap,key,(-1.21,0,-.022) if i==0 else (-.86,.064*side,-.093))
            for y in tracks:
                self.carriage(w,y,flap,f)
        for i,(u,v) in enumerate(self.ailerons):
            self.spar(w,u,v,.738,False,tag)
            self.device(w,u,v,.738,f'aileron_{tag}_{i}',False)
        w.solid('Fixed tip trailing edge '+tag,[27.795,self.tip],.7004,1,'white','wing',nf=16)
        self.finish(w,side,tag)
        self.end_cuts(w)

    def end_cuts(self,w):
        # The slat butt joints at the fixed nose and the adjacent flap /
        # aileron tips are swept cuts. At neutral their mating edges match.
        # While deploying they separate in the direction of track travel.
        bevels=[(4.28,.122,.43),(8.82,.122,-.17),(9.98,.122,.28),(28.946,.122,-.12),
                (19.31,.70,.25),(19.345,.70,.25)]
        for ob in d.OBJECTS:
            if ob.get('partId')!='wing':continue
            if not ob.name.startswith(('slat_', 'Root nose','Pylon leading edge','Fixed tip nose',
                                       'Slat joint','Rear spar','flap_','aileron_')):continue
            for pt in ob.data.vertices:
                y=pt.co.y*w.side
                if y<0:continue
                for base,f,m in bevels:
                    if not (abs(y-base)<(.012 if f<.2 else .001)):continue
                    a=w.point(y,f).x-pt.co.x
                    if (f<.2 and a>.015) or (f>.2 and a<-.004):continue
                    dy=m*a/(1-m*((.632-.57*f) if base<9.23 else (.632-.284*f)))
                    pt.co+=Vector((-(.632 if f<.2 else .348)*dy,w.side*dy,.081*dy))

    def carriage(self,w,y,flap,f):
        o=w.point(y,f,-1,-.291)
        def skin(name,points,key=None):
            x=c.sampled(points,.062)
            # An annular mouth leaves a passage for the steel slider.
            if key is None:
                x=[(-1.526,.001)]+x+[(-.23,.085),(-.34,.082)]
            return d.revolve(name,o,x,'white','wing',key,sides=30,caps=key is not None)
        skin('Fixed flap track fairing',[(-1.52,.017),(-1.46,.064),(-1.24,.115),
              (-.75,.184),(-.48,.204),(-.23,.18)])
        # A straight telescoping rail stays inside its sleeve at both
        # stops. Track velocity is independent of the flap pitch angle.
        slider='carriage_'+flap['joint']
        if slider not in d.RIG:
            d.joint(slider,o,(0,1,0),0,'flaps','wing')
        rod('Carriage sleeve',o+Vector((1.18,0,0)),o+Vector((.266,0,0)),
            .066,'actuator','wing',n=18)
        rod('Sleeve collar',o+Vector((.319,0,0)),o+Vector((.258,0,0)),
            .077,'steel','wing',n=18)
        piston=rod('Flap carriage rail',o+Vector((1.108,0,0)),o+Vector((-.398,0,0)),
                   .036,'steel','wing',slider,n=18)
        piston['slide']=(-.672 if y<self.kink else -.35,0,0)
        aft=skin('Moving flap track fairing tail',[(-.17,.177),(.11,.186),(.3,.177),
                 (.69,.117),(1.03,.037),(1.12,.009)],flap['joint'])
        aft['slide']=tuple(flap['slide'])
        # Both halves need a visible attachment to the underside. The
        # mobile shoe shares both the pivot and the Fowler translation.
        for a,b,key in [(-.95,-.43,None),(.188,.519,flap['joint'])]:
            rows=[]
            for dx in span(a,b,9):
                t=(dx-a)/(b-a)
                centre=w.point(y,f,-1)
                top=w.point(y,f+dx/(w.te(y)-w.le(y)),-1).z+.017
                width=.09*(.54+.46*sin(pi*t)**.65)
                rows.append([Vector((centre.x-dx,centre.y+k*width,z))
                        for k,z in [(-1,o.z+.116),(-.9,top),(.9,top),(1,o.z+.116)]])
            ob=strip('Moving shoe' if key else 'Track root',rows,'white','wing',key,True,True)
            if key:ob['slide']=tuple(flap['slide'])

    def leading(self,w,tag):
        guide='leading_edge_tracks_'+tag
        d.joint(guide,w.point(self.kink,.093),(0,1,0),0,'slats','wing')
        for name,us in [('Root nose',[1.2,3.54,4.274]),('Pylon leading edge',[8.824,self.kink,9.975]),
                        ('Fixed tip nose',[28.949,self.tip])]:
            w.solid(name,us,0,.1226,'white','wing',nf=17)
        for i,(u,v) in enumerate(self.slats):
            key=f'slat_{tag}_{i}'
            a,b=w.point(u,.093),w.point(v,.093)
            d.joint(key,a,b-a,rad(20),'slats','wing',probe=w.point((u+v)/2,0),want=(0,0,-1))
            ob=w.solid(key,[u,v],0,.1218,'control','wing',key,nf=19)
            stroke=min(.47,.087*(w.te(v)-w.le(v)))
            panels.move_panel(ob,key,(stroke,0,-.063))
            jets.guides(w,guide,tag,i,u,v,stroke,.096,.129)

    @staticmethod
    def nose(w,y,f,flap):
        # Radius in the chord plane. Leave room for the rounded leading
        # edge to rotate inside the aft spar rather than through it.
        h=w.point(y,f,1).z-w.height(y)
        return h,h*(.74 if flap else 1.14)

    def spar(self,w,u,v,f,flap,tag):
        def profile(y):
            h,r=self.nose(w,y,f,flap)
            front=.7004
            q=f-(r+.011)/(w.te(y)-w.le(y))
            # Top and bottom skins wrap around a concave cove.
            end=f-(.034 if flap else .023)/(w.te(y)-w.le(y))
            arc=[w.point(y,q)+(w.point(y,end)-w.point(y,q))*(1-cos(t))+
                 Vector((0,0,(h+.011)*sin(t))) for t in span(pi/2,-pi/2,22)]
            return ([w.point(y,x,1) for x in span(front,q,5)]+arc+
                    [w.point(y,x,-1) for x in span(q,front,5)])
        body=strip('Rear spar '+tag,[profile(y) for y in (u,v)],'white','wing',None,True,True)
        if u<6.04:self.cut(body)

    def device(self,w,u,v,f,key,flap):
        a,b=w.point(u,f),w.point(v,f)
        d.joint(key,a,b-a,rad(34 if flap else 19),'flaps' if flap else 'ailerons','wing',
                probe=w.point((u+v)/2,1),want=(0,0,-1 if flap else w.side))
        def profile(y):
            h,r=self.nose(w,y,f,flap)
            fs=span(f,1,16)
            nose=[w.point(y,f)+Vector((r*cos(t),0,h*sin(t))) for t in span(-pi/2,pi/2,24)[1:-1]]
            return ([w.point(y,x,1) for x in fs]+
                    [w.point(y,x,-1) for x in reversed(fs)]+nose)
        return strip(key,[profile(y) for y in (u,v)],'control','wing',key,True,True)

    def finish(self,w,side,tag):
        # Keep the centre wing box under the main deck. The end of the
        # inboard airfoil is hidden in the fairing but can breach the floor.
        for ob in d.OBJECTS:
            if not ob.name.startswith(('Wing torsion','Root trailing','Root nose')):continue
            if ob.data.vertices[0].co.y*side<0:continue
            for v in ob.data.vertices:
                y=abs(v.co.y)
                if y<3.8 and v.co.z>5.046:v.co.z=5.046
        # Short swept A330ceo tip fence. The A330neo sharklet is not fitted.
        def station(v):
            return P(w.le(29)+self.fence_sweep*v,side*(29+self.fence_span*v),w.height(29)+1.32*v**1.65)
        width=w.te(29)-w.le(29)
        rows=[]
        for v in span(0,1,20):
            n=Vector((0,-side*1.32*1.65*v**.65,1.143)).normalized()
            chord=width*(1-self.fence_taper*v)
            rows.append([station(v)+Vector((-f*chord,0,0))+n*(h*chord*max(.002,d.naca(f,.081)))
                    for h in (1,-1) for f in [.5-.5*cos(i*pi/16) for i in (range(17) if h>0 else reversed(range(17)))]])
        strip('Tip transition '+tag,rows[:8],'white','wingtip',None,True,True)
        strip('Wing fence '+tag,rows[7:],'navy','wingtip',None,True,True)
        oval('Position light',station(.42),(.076,.043,.053),'red' if side>0 else 'green','wingtip')
        # Each marking travels with its slat, above that panel's two-station skin.
        for i,(a,b) in enumerate(self.slats):
            key=f'slat_{tag}_{i}'
            panel=next(o for o in d.OBJECTS if o.get('joint')==key)
            def p(t):
                return w.point(a,t,1).lerp(w.point(b,t,1),.968)+Vector((0,0,.005))
            mark=strip('Slat joint '+tag,[[p(t),p(t)+Vector((0,side*.013,0))]
                       for t in span(.008,.115,14)],'trim','wing',key)
            mark['slide']=panel['slide']
            mark['slideEnd']=panel.get('slideEnd',1.)

def stabilizers():
    # Vertical fin and large unpowered stabilizer endplates. Fin-root fillet
    # is fixed below the rudder so that no aft control enters the tail cone.
    r=10.12
    f=lambda z:(z-r)/(18.90-r)
    v=d.Surface(lambda z:51.34+(59.35-51.34)*f(z),lambda z:58.13+(62.49-58.13)*f(z),
                lambda z:0,lambda z:.098-.021*f(z),d.UP,(0,1,0))
    plated(v.solid('Fin',span(r,18.90,16),0,.664,'white','vstab',nf=17))
    plated(v.solid('Rudder foot',[r,r+.54],.665,1,'white','vstab'))
    plated(v.hinged('rudder',r+.77,18.86,.7,rad(26),'rudder','vstab','control',(0,1,0)))
    foil('Dorsal fillet',[(P(48.06,0,10.62),6.5),(P(50.96,0,12.36),4.26),
         (P(54.54,0,14.20),1.25)],(-1,0,0),(0,1,0),'white','vstab',tc=.071)
    for side,tag in SIDES:
        h=d.Surface(lambda y:53.03+.719*y,lambda y:60.24+.275*y,lambda y:6.94+.077*y,
                    lambda y:.104-.003*y,(0,1,0),d.UP,side)
        # Rigid stabilizer with tip fins. The elevators keep their local axis.
        trim='ths_'+tag
        joint(trim,h.point(0,.61),(0,1,0),rad(4),'trim','hstab')
        first=len(d.OBJECTS)
        h.solid('Horizontal stabilizer '+tag,[.07,1.88,5.34,9.7],0,.68,'white','hstab',nf=16)
        h.solid('Elevator root fairing '+tag,[.08,1.94],.679,1,'white','hstab')
        h.hinged('elevator_'+tag,1.98,9.26,.695,rad(23),'elevators','hstab','control',d.DOWN,parent=trim)
        h.solid('Tip fairing '+tag,[9.30,9.70],.681,1,'white','hstab')
        foil('Stabilizer endplate '+tag,[(P(59.87,side*9.58,6.73),3.05),
             (P(59.37,side*9.61,7.12),3.67),(P(59.18,side*9.64,7.71),3.86),
             (P(60.03,side*9.78,11.47),2.21),(P(60.13,side*9.79,11.62),2.04)],
             (-1,0,0),(0,1,0),'white','vstab',tc=.069)
        # Acoustic fairing joins the tips to their endplates.
        oval('Tip bullet '+tag,P(61.37,side*9.61,7.68),(1.73,.30,.256),'control','hstab')
        plate=next(o for o in d.OBJECTS if o.name=='Stabilizer endplate '+tag)
        plated(plate,side*2)
        for ob in d.OBJECTS[first:]:
            if 'joint' not in ob:
                ob['joint']=trim
                ob.parent=d.RIG[trim]['object']
                ob.matrix_parent_inverse=ob.parent.matrix_world.inverted()

def wheel_profile(name,point,key,r,w,bored=False):
    x,y,z=point
    # The common A330 hub recesses sit behind this thicker local flange.
    # Fit the exposed face and fasteners to the actual outside plane.
    rings=[(.414,-.456),(.603,-.51),(.783,-.491),(.933,-.404),(.984,-.314)]
    for t in (-.246,-.094,.094,.246):
        rings.extend([(.999,t-.022),(.977,t-.012),(.977,t+.012),(.999,t+.022)])
    rings+= [(1,0.31),(.948,.408),(.816,.492),(.645,.513),(.414,.46)]
    strip(name+' tyre',[[Vector((x+r*m*cos(t),y+w*dy,z+r*m*sin(t))) for t in span(0,tau,44)[:-1]]
          for m,dy in rings],'rubber','gear',key,True)
    if bored:
        # Keep a real through-bore around the axle. The outer end cap
        # already belongs to rolling_gear, the inboard face is open.
        bore=(.119 if name!='nose' else .094)
        inward=-1 if y>d.RIG[key]['pivot'][1] else 1
        def bearing(label,profile,material):
            strip(label,[[Vector((x+rad*cos(t),y+dy,z+rad*sin(t))) for t in span(0,tau,36)[:-1]]
                         for dy,rad in profile+[profile[0]]],material,'gear',key,True)
        b=w*.509
        bearing(name+' hub',[(-b,bore),(b,bore),(b,.457*r),(-b,.457*r)],'steel')
    else:
        rod(name+' hub',Vector((x,y-w*.518,z)),Vector((x,y+w*.518,z)),r*.457,'steel','gear',key,32)
    for sign in (-1,1):
        a=Vector((x,y+sign*w*.509,z))
        face=a+Vector((0,sign*.012,0))
        if bored:
            depth=.012 if sign==inward else .007-.009*w
            bearing('Flange',[(sign*(b+u),m) for u,m in [(0,bore),(depth,bore),(depth,.474*r),(0,.474*r)]],'control')
            if sign==inward:
                bearing('Bearing collar',[(sign*(b+u),m) for u,m in [(.012,bore),(.027,bore),(.027,.196*r),(.012,.196*r)]],'trim')
            else:
                # rolling_gear supplies the outer cap and recesses.
                continue
        else:
            rod('Flange',a,a+Vector((0,sign*.012,0)),.474*r,'control','gear',key,36)
            rod('Hub end',face,face+Vector((0,sign*.011,0)),.196*r,'trim','gear',key,24)
        for i in range(10):
            t=tau*i/10
            for radius,size,colour,depth in ((.358,.056,'dark',.003),(.236,.019,'steel',.006)):
                q=face+Vector((r*radius*cos(t),0,r*radius*sin(t)))
                rod('Wheel insert',q,q+Vector((0,sign*depth,0)),r*size,colour,'gear',key,8)

def seals(side,tag,close_edges=False):
    # The A330 shoulder tapers to meet the lower wing. This return is a
    # permanent jamb, outboard of the moving leg. Do not cap the wheel well.
    a,b,w=air.MAIN
    root,lip=1.155,3.066
    def pt(s,y,h=0):
        return P(s,side*y,2+.046*min(lip,y)**2+.446*max(0,y-lip)+h)
    if close_edges:
        # Recess the centre over the swept path of the hinge. Outboard
        # of the bay, return the skin to the wing instead of leaving an
        # exposed vertical bulkhead visible from beneath the aircraft.
        def shoulder(t,x):
            rise=.49*max(0,1-(t/.65)**2) if abs(x)<1 else 0
            return P(MAIN+x,side*(w-.001+.765*t),3.81+.36*t+.21*t*t+rise)
        strip('Trunnion shoulder '+tag,[[shoulder(t,x) for x in (-1.874,-1.1,-.84,.84,1.1,1.874)]
              for t in span(0,1,25)],'white','gear')
        strip('Outboard trunnion wall '+tag,[[P(x,side*(w+.764),z) for z in (4.38,4.67)]
              for x in (a,b)],'control','gear')
    else:
        strip('Outboard trunnion wall '+tag,[[pt(s,w+.30,-.22),pt(s,w+.30,.61)] for s in (a,b)],'bay','gear')
    # Recessed weatherstrips. Each is attached to its respective leaf so
    # retraction still exposes the interior and the unloaded bogies.
    def bridge(name,key,rows):
        strip(name+' '+tag,rows,'control' if close_edges else 'trim','gear',key)
    for k,lo,hi in [('fwd',air.NOSE[0],NLG-.78),('leg',NLG-.78,air.NOSE[1])]:
        key='nose_door_'+k+'_'+tag
        if side==1:
            bridge('Nose centre seal',key,[[P(s,y,panels.lower_shell(LOW,s,0)+.018)
                   for y in (-.02,.025)] for s in stations(lo+.014,hi-.014,.13)])
    # Inboard leaf perimeter. These strips sit above the outer skins.
    key='main_door_inner_'+tag
    for y in (root,lip):
        bridge('Keel gasket',key,[[pt(s,u,.014) for u in (y-.022,y+.044)] for s in (a+.014,b-.014)])
    for s in (a,b):
        sg=1 if s==a else -1
        strip('Keel return '+tag,[[pt(s+sg*ds,y,.039) for ds in (.001,.041)]
              for y in span(root-.028,lip+.007,52)],'trim','gear')
        strip('Jamb lip '+tag,[[pt(s,y,h) for h in (-.032,.015)]
              for y in span(root-.03,w+.007,80)],'trim','gear')
        strip('Bay return '+tag,[[pt(s+sg*ds,y,-.018) for ds in (.001,.041)]
              for y in span(lip+.005,w+.025,48)],'trim','gear')
    key='main_door_leg_'+tag
    for sg in (1,-1):
        def edge(y):
            return (.44+.13*(y-lip-.025)/(5.124-lip-.025) if y<5.14 else
                    .57+.12*(y-5.14)/(w-.015-5.14))
        bridge('Leg fairing seal',key,[[pt(MAIN+sg*(edge(y)+p),y,-.012) for p in (-.02,.071)]
               for y in span(lip+.025,5.585,52)])
        # Follow the taper at the trunnion. The hinged piece leaves a
        # narrower gap than the leg panel, so the overlapping lip ends here.
        # Form the seal just proud of the cheeks. It moves with the
        # hinge leaf, including the return at the outer edge of the bay.
        # The rotating hinge sweeps closest to the cheek at 96–99%.
        # Fold the inboard edge back to the leaf, below the cheek's arc.
        profile=[(-.014,.002),(-.012,-.032),(.046,-.032)] if close_edges else [(-.012,-.01),(.026,-.01)]
        # Scarf the raised rim over the adjacent leg seal. A coplanar
        # butt at 5.585 m can intersect again after quantization.
        def rim(y,p,z):
            if close_edges and z>0:y=max(y,5.601)
            return pt(MAIN+sg*(edge(y)+p),y,z)
        bridge('Hinge edge gasket','main_door_hinge_'+tag,
               [[rim(y,p,z) for p,z in profile]
                for y in span(5.582 if close_edges else 5.585,w-(.014 if close_edges else .027),14)])
    if close_edges:
        bridge('Hinge tip return','main_door_hinge_'+tag,
               [[pt(MAIN+dx,y,-.032) for dx in (-.736,.736)] for y in (w-.016,w+.005)])
    bridge('Hinge cover seal','main_door_hinge_'+tag,
           [[pt(MAIN+dx,y,.039) for dx in (-.565,.565)] for y in [5.098,5.173]])


def undercarriage(forward_drop=.065,refined=False):
    # Reuse the A330 trunnion, bogie pitch joint, steering and door layout.
    # Footprint from 7-2-0: twin nose, four wheels per truck, 1.98 m axles.
    original=d.wheel
    d.wheel=lambda *args:wheel_profile(*args,bored=refined)
    try:
        air.rolling_gear('nose',0)
        for side,tag in SIDES:
            air.rolling_gear(tag,side)
            for ob in d.OBJECTS:
                if ob.get('joint')=='gear_'+tag and ob.name.startswith('Drag brace'):
                    for v in ob.data.vertices:
                        v.co.x=X(MAIN)+.76*(v.co.x-X(MAIN))
            air.bay(side,tag)
            # A flat hinge axis lies below the convex door lip. Allow room
            # for the skin thickness as well as the longitudinal curvature.
            for leaf in ('fwd','leg'):
                r=d.RIG['nose_door_'+leaf+'_'+tag]
                hub=r['object']
                hub.location.z-=forward_drop if leaf=='fwd' else .045
                r['pivot']=tuple(hub.location)
                bpy.context.view_layer.update()
                for ob in hub.children:ob.matrix_parent_inverse=hub.matrix_world.inverted()
            d.RIG['main_door_inner_'+tag]['angle']=side*rad(81)
            seals(side,tag,close_edges=refined)
            # Torque links and bogie pitch trim cylinder. Lower beam, brake
            # rods and both wheel groups rotate about their common centre.
            leg='gear_'+tag
            bogie='bogie_'+tag
            y=side*5.34
            def A(dx,dy,z):return P(MAIN+dx,y+side*dy,z)
            for dy in [-.22,.22]:
                rod('Brake reaction tie',A(-.98,dy,.528),A(.98,dy,.528),.041,'trim','gear',bogie)
            for s0,z0,s1,z1 in [(.06,1.95,.314,1.53),(.314,1.53,.045,1.12)]:
                rod('MLG torque arm',A(s0,0,z0),A(s1,0,z1),.061,'control','gear',leg)
            for sign in (-1,1):
                tube('Bogie brake hose',[A(u,sign*v,h) for u,v,h in [(.21,.24,.72),(.52,.18,.75),(.71,.275,.92),(.968,.247,.805)]],
                     .022,'dark','gear',bogie)
                for dx,h in [(.314,1.53),(.045,1.12)]:
                    rod('Link pin',A(dx,0,h),A(dx,.107*sign,h),.038,'steel','gear',leg)
            rod('Pitch trim barrel',A(-.07,0,1.58),A(-.43,0,1.14),.075,'actuator','gear',leg)
            rod('Pitch trim piston',A(-.39,0,1.19),A(-.72,0,.805),.039,'steel','gear',leg)
            rod('Trunnion pin',A(-.48,-.09,4.01),A(.49,-.09,4.01),.126,'steel','gear')
            for i in range(4):
                h=2.03+i*.168
                rod('Oleo collar',A(.04,0,h),A(.04,0,h+.072),.216,'control','gear',leg)
            # Nose gear taxi and landing lights on the moving upper leg.
            rod('Lamp bracket',P(NLG-0.010,0,1.315),P(NLG-0.124,.31*side,1.315),.035,'steel','gear','gear_nose')
            rod('Taxi lamp',P(NLG-0.068,.267*side,1.332),P(NLG-0.213,.267*side,1.332),.099,'trim','gear','gear_nose')
            rod('Lamp lens',P(NLG-0.214,.267*side,1.332),P(NLG-0.233,.267*side,1.332),.085,'white','gear','gear_nose')
    finally:d.wheel=original


def trent(side,tag,lip=19.58,offset=9.35,throat=1.177):
    # Rolls-Royce Trent 700: 26 swept blades, 97.4 in fan, common nozzle.
    # The four pivoting reverse doors are distinct from cowl maintenance.
    origin=P(lip,side*offset,2.61)
    x,y,z=origin
    def ring(n,profile,color,key=None,caps=False):
        d.revolve(n+' '+tag,origin,profile,color,'engine',key,sides=68,caps=caps)
    def pt(s,r,t):return Vector((x-s,y+r*sin(t),z+r*cos(t)))
    def sector(n,profile,t0,t1,color,key=None):
        return strip(n+' '+tag,[[pt(s,r,t) for t in span(t0,t1,28)] for s,r in profile],
                      color,'engine',key)
    ring('Lip',[(.23,1.14),(.091,1.129),(.043,1.161),(.008,1.212),
             (0,1.265),(.023,1.324),(.066,1.36),(.197,1.421)],'steel')
    ring('Inlet',[(.197,1.421),(.42,1.476),(.77,1.507),(1.36,1.525)],'white')
    ring('Acoustic liner',[(.23,1.14),(.42,throat),(.55,1.257),(.65,1.282),(.78,1.29),(.96,1.282),(1.15,1.254)],'trim')
    ring('Fan backing',[(1.13,1.255),(1.19,1.253)],'dark',caps=True)
    fan=c.rotor('fan_'+tag,origin,55)
    profile=[(.9,.24,-.15),(.78,.58,-.097),(.69,.98,.013),(.665,1.236,.087),
             (.765,1.236,.263),(.888,.89,.133),(1.01,.57,.086),(.998,.24,.057)]
    c.rotor_blades('Wide chord fan '+tag,origin,profile,26,.018,d.M['steel'],fan)
    cone=[(.266,.009),(.295,.094),(.386,.175),(.599,.29),(.871,.349),(1.12,.353)]
    ring('Spinner',cone,'dark',fan)
    def stripe(t,a):
        r=.018+.30*t+a*(.042-.027*t)
        for (p,u),(q,v) in zip(cone,cone[1:]):
            if u<=r<=v:return pt(p+(q-p)*(r-u)/(v-u)-.008,r+.005,1.5+t*10)
    strip('Spinner spiral '+tag,[[stripe(t,h) for h in (0,1)] for t in span(0,1,100)],'white','engine',fan)
    ring('Fan case',[(1.28,1.34),(1.54,1.353),(2.17,1.315),(2.64,1.17),(3.072,1.099)],'trim')
    for s,r in [(1.67,1.348),(2.14,1.327),(2.59,1.186)]:
        ring('Containment band',[(s-.04,r),(s-.018,r+.018),(s+.02,r+.018),(s+.044,r)],'steel')
    for t in span(0,tau,16)[:-1]:
        tube('Oil circuit',[pt(s,r,t+dt) for s,r,dt in [(1.49,1.391,0),(2.25,1.356,0),
             (2.43,1.322,.10),(2.99,1.182,.10)]],.022,'steel','engine')
    for half in (1,-1):
        for i in range(3):
            a=half*(1.72+.12*i)
            tube('Accessory lead',[pt(s,r,a+half*t) for s,r,t in [(1.51,1.39,0),(1.85,1.386,.17),
                 (2.17,1.38,.17),(2.4,1.308,.39),(2.96,1.206,.34)]],.019,'dark' if i==1 else 'control','engine')
        for t in (1.44,2.38,2.68):
            rod('Service canister',pt(2.33,1.321,half*t),pt(2.89,1.26,half*t),.083,'steel','engine',None,18)
            rod('Line coupling',pt(2.71,1.282,half*t),pt(2.80,1.27,half*t),.093,'dark','engine',None,18)
        key='cowl_'+tag+str(half)
        pivot=pt(1.37,1.558,half*.20)
        joint(key,pivot,(1,0,0),rad(55*half),'fan_cowl','engine')
        shape=[(1.373,1.527),(1.81,1.544),(2.56,1.552),(3.064,1.542)]
        sector('Fan cowl',shape+[(s,r-.034) for s,r in reversed(shape)]+[shape[0]],
               half*.205,half*3.126,'white',key)
        sector('Cowl backbone',shape,half*.002,half*.19,'white')
        for s in (1.55,2.038,2.52,2.88):
            sector('Cowl fastener',[(s,1.562),(s+.089,1.562)],half*3.07,half*3.12,'trim',key)
    ring('Fan duct fairing',[(3.075,1.531),(3.158,1.522)],'white')
    ring('Reverser internal duct',[(3.075,.85),(4.72,.71),(5.58,.641)],'dark')
    for i,t in enumerate([pi/4,-pi/4,3*pi/4,-3*pi/4]):
        key='reverse_'+tag+str(i)
        center=pt(4.37,1.176,t)
        # Outboard half opens into the bypass flow. A wider stationary
        # pylon sector keeps the upper doors clear of the wing strut.
        joint(key,center,(0,cos(t),-sin(t)),rad(40),'reverse','engine',
              probe=pt(3.2,1.53,t),want=(0,sin(t),cos(t)))
        outline=[(3.17,1.516),(3.837,1.501),(4.628,1.46)]
        sector('Pivot door',outline+[(s,r-.064) for s,r in reversed(outline)]+[outline[0]],
               t-.535,t+.535,'white',key)
        sector('Door rail',[(3.156,1.522),(4.63,1.457)],t+.545,t+pi/2-.545,'white')
        sector('Reverse seal',[(3.176,1.445),(4.644,1.395)],t+.608,t+pi/2-.608,'trim')
    ring('Common barrel',[(4.655,1.453),(5.56,1.37),(5.64,1.353),(7.21,.976)],'white')
    ring('Exhaust rim',[(7.21,.976),(7.32,.945),(7.32,.89)],'steel')
    ring('Exhaust liner',[(7.32,.889),(5.05,1.067)],'dark')
    ring('Turbine cone',[(5.07,.598),(5.72,.51),(6.71,.084)],'smoke')
    foil('Trent pylon '+tag,[(origin+Vector((-3.08,0,1.423)),3.26),
                            (origin+Vector((-4.63,0,1.89)),5.18),
                            (origin+Vector((-5.61,0,2.72)),5.46)],
         (-1,0,0),(0,1,0),'white','engine',tc=.094)

def demo():
    from transport_parts import linear_gear_motion
    bpy.context.scene.render.fps=60
    for r in d.RIG.values():
        obj=r['object']
        obj.animation_data_clear()
        ch=r['channel']
        if ch=='gear':
            seq=r.get('motion',[(0,0),(1,1)])
            steps=[(1.52*t,v) for t,v in seq]+[(3.20-1.52*t,v) for t,v in reversed(seq)]
        elif ch=='steer':steps=[(0,0),(3.2,0),(3.6,-.64),(4.15,.63),(4.61,0)]
        elif 'rpm' in r:steps=[(0,0),(1,2),(2,4),(3.2,5),(6,5)]
        elif ch=='wheels':steps=[(0,0),(1.2,.42),(3.2,1)]
        elif ch in ('nose_hatch','cargo_aft','bulk_door','crew_door','fan_cowl'):
            steps=[(0,0),(3.23,0),(4.28,1),(4.73,1),(6,0)]
        elif ch=='reverse':steps=[(0,0),(2.42,0),(2.82,1),(3.19,0)]
        else:steps=[(0,0),(.9,1),(1.76,-1 if ch in ('rudder','ailerons','elevators') else .47),(2.6,0)]
        c.keyframe_joint(r,steps)
        if ch=='gear':linear_gear_motion(obj)
    for ob in d.OBJECTS:
        if 'slide' not in ob:continue
        # d.export_model already set local slide at frame 61. Lock the
        # retracted position in sync with the airfoil on the way back.
        ob.animation_data_clear()
        base=Vector(ob.location)-Vector(ob['slide'])
        for t,v in [(0,0),(.9,1),(1.76,.47),(2.6,0)]:
            ob.location=base+v*Vector(ob['slide'])
            ob.keyframe_insert('location',frame=round(1+60*t))
    return 361

def batch_fittings():
    """Keep independent moving pieces. Merge only repeated fixed hardware
    of one material, on one side, so a rail is not 46 separate draw calls."""
    groups={}
    for ob in d.OBJECTS:
        name=ob.name.split('.')[0]
        if name not in ('Load roller','Fuselage hoop','Oil circuit','Wheel well frame',
                        'Hydraulic circuit','Slat joint','Locking lug','Hood stiffeners',
                        'Hood frame','Oleo collar','Entry ladder rung','Cargo stiffener'):continue
        if ob.get('slide') or ob.get('belugaSide'):continue
        key=(name,ob.get('joint'),ob['partId'],ob.data.materials[0],ob.data.vertices[0].co.y>0)
        groups.setdefault(key,[]).append(ob)
    for (name,key,part,mat,port),group in groups.items():
        if len(group)<2:continue
        vertices,faces=[],[]
        for ob in group:
            offset=len(vertices)
            vertices.extend(tuple(v.co) for v in ob.data.vertices)
            faces.extend(tuple(i+offset for i in f.vertices) for f in ob.data.polygons)
            d.OBJECTS.remove(ob)
            bpy.data.objects.remove(ob,do_unlink=True)
        c.mesh(name+(' L' if port else ' R'),vertices,faces,mat,part,key,True)


def build():
    reset(L,'blue')
    for mat,rgb in dict(navy=(.018,.093,.297),control=(.807,.857,.904),
            bay=(.145,.197,.256),steel=(.447,.556,.698),actuator=(.284,.342,.269),
            rubber=(.024,.027,.032),trim=(.266,.334,.429),glass=(.041,.127,.205)).items():
        d.M[mat]=c.material(mat,rgb,.53 if mat=='steel' else .06)
    # A330-200F centre section. Never leave these globals installed on
    # later models when Blender processes several IDs in the same session.
    config=dict(NEO=True,WIDE=True,L=L,NLG=NLG,BASE=22.19,TRACK=10.68,WHEEL_Z=.700,NOSE_Z=.525,
            PIVOT=4.01,NOSE=(4.31,8.99,.731),MAIN=(MAIN-1.874,MAIN+1.874,6.04),ROOF=5.055,HULL=LOW)
    overrides=[(air,config),(d,dict(X=X,FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)])),
               (jets,dict(X=X)),(panels,dict(station_x=X,UPDATED=True))]
    originals=[(module,{key:getattr(module,key) for key in changes}) for module,changes in overrides]
    try:
        for mod,changes in overrides:vars(mod).update(changes)
        hold()
        for side,tag in SIDES:
            XLWing().build(side,tag)
            trent(side,tag)
        undercarriage()
        stabilizers()
    finally:
        for mod,values in originals:vars(mod).update(values)
    batch_fittings()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    livery()
    anchors=dict(windshield=P(1.92,1.02,4.18),cockpit=P(3.71,1.84,4.19),fuselage=P(15.18,1.36,12.77),
            gear=P(MAIN,5.34,.70),engine=P(19.58,9.35,2.61),wing=P(30.9,15.4,5.94),
            wingtip=P(37.87,30.07,7.89),hstab=P(59.73,7.57,7.64),vstab=P(58.31,0,16.64))
    labels={'flaps':('襟翼','Flaps','フラップ'),'slats':('前緣縫翼','Slats','前縁スラット'),
     'spoilers':('擾流板','Spoilers','スポイラー'),'ailerons':('副翼','Ailerons','補助翼'),
     'elevators':('升降舵','Elevators','昇降舵'),'trim':('配平','Trim','トリム'),'rudder':('方向舵','Rudder','方向舵'),
     'gear':('起落架','Landing gear','降着装置'),'steer':('前輪轉向','Nose steering','前輪操舵'),
     'wheels':('機輪','Wheels','車輪'),'reverse':('反推門','Reverser doors','逆噴射ドア'),
     'fan_cowl':('風扇整流罩','Fan cowls','ファンカウル'),
     'crew_door':('機腹登機門','Belly entry','機腹乗降扉'),'nose_hatch':('主貨艙上掀門','Main cargo hood','主貨物扉'),
     'cargo_aft':('後貨艙門','Aft lower hold','後部貨物扉'),'bulk_door':('散裝貨艙門','Bulk door','バルク貨物扉')}
    controls=[(key,tr(*v),-1 if key in ('steer','ailerons','elevators','rudder') else 0) for key,v in labels.items()]
    d.export_model('belugaxl','belugaxl','SKY ARCHIVE / A330-743L · F-GXLH / visual reconstruction',
        controls,anchors,demo,takeoff=dict(batch=312,revision=4,concept=False,engines=2,
                   bogiePitch=14,wheelRadius=.70*c.SCALE,unloadGear=.065,viewExtent=6.28))
    pack()

if __name__=='__main__':build()
