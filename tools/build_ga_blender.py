"""Sky Archive single-engine GA. blender -b -P tools/build_ga_blender.py -- c172
Metric lofts in nose stations. Drawing fits, not maintenance dimensions.
"""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, tan, radians as rad, atan2, asin, hypot, degrees
from typing import NamedTuple
import bpy
from mathutils import Vector, Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_dreamlifter_blender as d
from build_dreamlifter_blender import c, mesh, joint, extrude, grid_faces, tr

class Airframe(NamedTuple):
    length:float; span:float; height:float
    radius:float; belly:float; cabin_top:float; firewall:float; screen_end:float; cabin_end:float
    front:float; main:float; track:float; tyre:float
    disk_z:float; prop:float; blades:int
    leading:float; chord:float; taper:float; tail_width:float; tail_z:float; fin:float
    accent:str; variant:str

# First three columns use the metric figures on each manufacturer's card.
TYPES={
 'c172':Airframe(8.28,11,2.72,.566,.73,2.32,1.51,1.98,3.94,1.03,2.69,2.55,.203,1.18,.956,2,1.91,1.64,.59,3.43,1.47,5.96,'blue','172S Skyhawk'),
 'c182':Airframe(8.84,10.97,2.84,.627,.75,2.37,1.66,2.12,4.10,1.02,2.92,2.74,.226,1.27,1.00,3,1.98,1.65,.60,3.49,1.54,6.31,'slate','182T Skylane'),
 'c182t':Airframe(8.84,10.97,2.84,.627,.75,2.37,1.69,2.12,4.10,1.02,2.92,2.74,.226,1.27,1.00,3,1.98,1.65,.60,3.49,1.54,6.31,'red','T182T Turbo Skylane'),
 'c206':Airframe(8.61,10.97,2.84,.634,.72,2.36,1.60,2.05,4.89,1.07,3.03,2.73,.242,1.29,1.01,3,1.84,1.72,.58,3.67,1.53,5.95,'green','T206H Turbo Stationair HD'),
 'c208':Airframe(11.45,15.88,4.52,.842,1.17,2.86,2.30,3.37,7.68,1.20,4.743,3.55,.34,1.71,1.34,3,3.28,1.91,.625,6.25,2.30,7.32,'slate','208 Caravan 675'),
 'c208b':Airframe(12.67,15.88,4.71,.842,1.16,2.86,2.30,3.37,8.90,1.20,5.251,3.55,.34,1.70,1.34,4,3.78,1.91,.625,6.25,2.36,8.54,'red','208B Grand Caravan EX'),
 'archerlx':Airframe(7.30,10.8,2.20,.579,.64,1.98,1.50,2.08,3.92,.92,2.93,3.05,.201,1.15,.965,2,1.99,1.64,.63,3.81,1.02,5.34,'navy','PA-28-181 Archer LX'),
 'archerdx':Airframe(7.30,10.8,2.20,.579,.64,1.98,1.51,2.08,3.92,.95,2.93,3.05,.201,1.15,.935,3,1.99,1.64,.63,3.81,1.02,5.34,'blue','PA-28-181 Archer DX'),
 'da20':Airframe(7.24,10.89,2.16,.568,.694,1.88,1.35,2.20,3.16,.914,2.40,1.90,.175,1.11,.75,2,1.93,1.25,.53,2.91,2.105,5.83,'red','DA20-C1'),
 'da40':Airframe(8.06,11.63,1.97,.628,.676,1.90,1.45,2.31,4.00,1.16,2.80,2.88,.192,1.16,.95,3,2.21,1.34,.48,3.21,1.92,6.37,'green','DA40 NG'),
 'kodiak900':Airframe(11.40,13.72,4.90,.761,.812,2.758,2.49,3.61,7.98,1.54,5.25,3.48,.288,1.627,1.231,5,3.85,1.725,.62,6.19,2.35,7.52,'red','Daher Kodiak 900'),
 'sr20':Airframe(7.92,11.68,2.70,.668,.680,2.12,1.50,2.17,4.29,1.09,2.80,3.05,.211,1.15,.937,3,2.27,1.55,.43,3.88,1.26,5.62,'navy','Cirrus SR20 G7+'),
 'sr22':Airframe(7.92,11.68,2.70,.668,.67,2.12,1.57,2.17,4.29,1.07,2.80,3.05,.216,1.17,.984,3,2.27,1.55,.43,3.88,1.26,5.62,'slate','Cirrus SR22 G7+'),
 'sr22t':Airframe(7.92,11.68,2.70,.668,.67,2.12,1.57,2.17,4.29,1.07,2.80,3.05,.216,1.17,.952,4,2.27,1.55,.43,3.88,1.26,5.62,'blue','Cirrus SR22T G7+'),
 'p2010':Airframe(7.92,10.30,2.64,.616,.634,2.12,1.65,2.16,4.20,1.28,2.91,2.36,.205,1.183,.945,3,2.12,1.66,.62,3.42,1.24,5.71,'red','Tecnam P2010 TDI'),
 'pmentor':Airframe(6.74,9.0,2.50,.615,.56,1.90,1.51,2.18,3.48,1.12,2.55,2.21,.178,1.096,.898,2,1.79,1.60,.54,3.29,1.04,4.92,'green','Tecnam P-Mentor'),
 'velise':Airframe(6.47,10.70,2.06,.562,.665,1.87,1.18,1.66,2.92,.906,2.14,1.78,.178,1.103,.82,3,1.50,1.02,.64,2.66,2.013,5.182,'blue','Pipistrel Velis Electro'),
 'slingtsi':Airframe(7.20,9.54,2.40,.615,.64,1.98,1.41,2.09,3.99,1.10,2.69,2.45,.201,1.124,.888,4,1.89,1.49,.61,3.11,1.18,5.57,'blue','Sling TSi'),
 'rv10':Airframe(7.442,9.6774,2.6416,.626,.674,2.185,1.481,2.01,4.02,1.043,2.87,2.81,.218,1.204,.984,2,2.24,1.49,.98,3.46,1.20,5.82,'navy','Van’s RV-10'),
 'rv14':Airframe(6.4262,8.2296,2.4892,.576,.628,1.984,1.34,1.92,3.36,.925,2.43,2.55,.184,1.138,.956,2,1.86,1.44,.98,3.16,1.10,4.93,'red','Van’s RV-14A'),
}
TYPES.update({
 'kodiak100':Airframe(10.3,13.72,4.65,.762,.925,2.77,2.29,3.35,7.2,1.45,4.82,3.35,.31,1.635,1.193,4,3.55,1.72,.62,6.12,2.35,6.86,'navy','Daher Kodiak 100'),
 'sling2':Airframe(6.675,9.165,2.50,.578,.62,1.9,1.34,1.91,3.22,1.02,2.50,2.29,.176,1.08,.858,3,1.8,1.45,.65,2.94,1.11,5.07,'red','Sling 2'),
 'explorer':Airframe(6.42,10.7,2.08,.57,.658,1.86,1.19,1.67,2.92,.91,2.15,1.79,.179,1.101,.82,3,1.52,1.02,.65,2.68,2.02,5.16,'green','Pipistrel Virus SW 121 Explorer')
})
TYPES['pa28']=TYPES['archerlx']._replace(length=7.25,span=10.67,height=2.21,variant='Piper PA-28-181 Archer II')
ID=sys.argv[-1]
a=TYPES[ID]
DETAIL_GEAR=ID in ["pmentor","p2010","archerdx","archerlx","pa28","c172","c182","c182t","c206","c208","c208b","sr20","sr22","sr22t","da20","da40","kodiak900","rv10","rv14","slingtsi","velise"]
L,B,H,W=a.length,a.span/2,a.height,a.radius
KOD=ID in ('kodiak900','kodiak100')
VEL=ID in ('velise','explorer')
EXP=ID=='explorer'
SL2=ID=='sling2'
K100=ID=='kodiak100'
SR=ID in ('sr20','sr22','sr22t')
SLEEK=SR or ID in ('slingtsi','rv10','rv14','sling2','pmentor')
TECNAM=ID in ('pmentor','p2010')
CAR=ID in ('c208','c208b')
UTILITY=CAR or KOD
EX=ID=='c208b'
# Preserve the first GA batch outside this refinement.
REFINED=UTILITY or SLEEK or VEL or ID in ('p2010','archerdx','archerlx')
TTAIL=ID.startswith('da') or VEL
GULL=SR or ID in ('slingtsi','rv10')
TRAVEL={}
# Magnitudes per side. T182T retains the old illustrative rig travel only;
# the cited 182T POH does not establish pedal limits for the turbo variant.
# Ground steering evidence and modelling limits: models/blender/detail-inspection.md
PEDAL_LIMITS={'c172':(10,30),'c182':(11,29),'c182t':(15,35),
              'c206':(15,35),'c208':(15,56),'c208b':(15,51.5)}
CASTER_LIMITS={'sr20':85,'sr22':85,'sr22t':85,'da20':64,'da40':30}
FORK_TRAIL=.077
PEDAL_LINK=ID in ('kodiak900','slingtsi','velise')
def wheel_heading(radius):
    # No lateral slip: the tyre axle line intersects the turn centre
    # on the main axle. Account for the fork pivot leading the contact.
    b=a.main-a.front+FORK_TRAIL
    return degrees(atan2(b,radius)-asin(FORK_TRAIL/hypot(b,radius)))
if ID=='kodiak900':
    STEER_ANGLE=17  # Only the pedal-controlled range, not the free caster.
elif ID in ('rv10','rv14'):
    STEER_ANGLE=wheel_heading(a.track/2)
elif ID in ('slingtsi','velise'):
    STEER_ANGLE=wheel_heading(a.span/2)
else:
    STEER_ANGLE=CASTER_LIMITS.get(ID,PEDAL_LIMITS.get(ID,(None,24))[1])
def translate(key,delta):
    TRAVEL[key]=Vector(delta)

DIA=ID.startswith('da')
PA=ID.startswith('archer') or ID=='pa28'
HIGH=ID.startswith('c') or KOD or VEL or ID=='p2010'
TURBO=ID in ('c206','c182t','archerdx','da40','sr22t','slingtsi','p2010')
PROP_FIXED=ID in ('c172','archerlx','pa28','da20','velise')
F,S,E=a.firewall,a.screen_end,a.cabin_end
floor=1.14 if KOD else 1.34 if CAR else a.belly+( .269 if PA else .145)
roof=a.cabin_top
belt=floor+(.872 if KOD else .70 if CAR else .47 if VEL else .59 if ID=='p2010' else .64 if HIGH else .39 if SLEEK else .50)
X=lambda s:L/2-s
P=lambda s,y,z:(X(s),y,z)
SIDES=((1,'L'),(-1,'R'))
c.SCALE=12/L
bpy.ops.wm.read_factory_settings(use_empty=True)
for key,col in dict(white=(.92,.955,1),pearl=(.73,.81,.87),blue=(.023,.23,.60),red=(.70,.032,.035),
        slate=(.095,.154,.23),navy=(.014,.041,.118),green=(.004,.32,.31),ink=(.011,.018,.026),
        glass=(.035,.107,.169),rim=(.24,.29,.35),gold=(.91,.52,.09),chrome=(.59,.67,.74),
        rubber=(.026,.03,.034),seat=(.18,.22,.265),light=(1,.97,.75)).items():
    d.M[key]=c.material(key,col,.65 if key in ('chrome','rim','glass') else .06)
color=a.accent
def bar(name,p,q,r,mat='white',part='fuselage',j=None):
    return c.rod(name,p,q,r,d.M[mat],part,j,12)
def tube(name,pts,r,mat,part,j=None):
    for p,q in zip(pts,pts[1:]):bar(name,p,q,r,mat,part,j)
def loft(name,rows,mat,part,j=None,smooth=True,caps=True):
    return mesh(name,sum(rows,[]),grid_faces(len(rows),len(rows[0]),caps=caps),mat,part,j,smooth)
def sheet(name,rows,mat,part,j=None):
    return mesh(name,sum(rows,[]),grid_faces(len(rows),len(rows[0]),False,False),mat,part,j,True)
def box(name,p,size,mat,part,j=None):
    x,y,z=p;u,v,t=[s*.5 for s in size]
    return extrude(name,[(x+i*u,y+k*v,z) for i,k in [(1,1),(-1,1),(-1,-1),(1,-1)]],(0,0,2*t),mat,part,j)
def oval(name,p,scale,mat,part,j=None):
    x,y,z=p;u,v,w=scale
    loft(name,[[(x+u*sin(t),y+v*cos(t)*cos(i*pi/10),z+w*cos(t)*sin(i*pi/10)) for i in range(20)]
         for t in (1.56,1.3,1,.65,.36,0,-.36,-.65,-1,-1.3,-1.56)],mat,part,j)
def ring(s,y,z,w,h,k=.81):
    def power(x):return (1 if x>0 else -1)*abs(x)**k
    return [P(s,y+w*power(cos(t*pi/16)),z+h*power(sin(t*pi/16))) for t in range(32)]
def skin(name,stations,mat,part,j=None):
    loft(name,[ring(s,0,(u+v)/2,w,(v-u)/2,k) for s,w,u,v,k in stations],mat,part,j)
def hatch(name,pts,mat,part,j=None,depth=.012):
    extrude(name,pts,(0,depth,0),mat,part,j)

# Propeller, spinner and variable-pitch hubs. Radial blade sections twist
# toward the root. Each pitch axis rides inside the rotating shaft.
axis=a.disk_z
hub=.526 if KOD else .415 if CAR else .28 if DIA else .32
rot=c.rotor('propeller',P(hub,0,axis),-139)
d.revolve('Spinner',P(0,0,axis),[(hub*s,hub*r) for s,r in ((0,.025),(.08,.15),(.27,.287),(.56,.40),(1,.453),(1.31,.45))],
          'chrome' if CAR or KOD or ID=='sr22t' else 'white','engine',rot,48,True)
d.revolve('Spinner band',P(0,0,axis),[(hub*1.245,.458*hub),(hub*1.275,.458*hub)],color,'engine',rot)
for b in range(a.blades):
    ang=tau*b/a.blades+(.23 if a.blades==2 else pi/3 if ID=="da40" else 0)
    radial=Vector((0,-sin(ang),cos(ang)))
    tangent=Vector((0,cos(ang),sin(ang)))
    pivot=Vector(P(hub,0,axis))
    j=rot
    if not PROP_FIXED:
        j='blade_'+str(b)
        parent=rot
        if CAR or KOD:
            parent='beta_'+str(b)
            joint(parent,pivot,radial,rad(-33),'reverse','engine',rot)
            bar('Pitch sleeve',pivot+radial*.165,pivot+radial*.241,.067,'chrome','engine',parent)
        joint(j,pivot,radial,rad(53 if CAR or KOD else 28),'pitch','engine',parent)
    def section(r,chord,twist):
        v=pivot+radial*(a.prop*r)-tangent*(a.prop*.035*r**3)
        m=Matrix.Rotation(rad(twist),3,radial)
        return [v+m@(tangent*cos(t*pi/8)+Vector((.16*sin(t*pi/8),0,0)))*(chord*a.prop/2) for t in range(16)]
    rows=[section(*k) for k in ((.093,.078,44),(.21,.146,39),(.4,.159,27),(.76,.116,14),(.926,.09,11),(.966,.085,10),(1,.065,9))]
    loft('Twisted blade',rows[:5],'ink','engine',j)
    loft('Blade marking',rows[4:6],'light','engine',j)
    loft('Blade tip',rows[5:],color,'engine',j)

# Cowling cross sections. A service lid replaces a patch of skin.
lip=hub+.214 if CAR or KOD else hub+.183
under=axis-(.38 if KOD else .49 if CAR else .38)
upper=2.18 if KOD else 2.24 if CAR else max(belt+.065,axis+.316) if SLEEK or EXP else belt+.065
def smooth(t):
    return t*t*(3-2*t)

def blend_row(a,b,t):
    return [tuple(Vector(p).lerp(Vector(q),t)) for p,q in zip(a,b)]

def deck(s,h):
    # The utility windshield wraps over the shoulders of the cowl.
    return [P(s,W*cos(pi*i/16),belt+(h-belt)*sin(pi*i/16)**.68) for i in range(17)]

def chin(s):
    return [P(s,W*cos(i*pi/16),floor-(floor-a.belly)*sin(i*pi/16)**.61) for i in range(17)]

sill=belt if DIA or ID in ('rv14','sling2','pmentor') else floor
def lower(s):
    if UTILITY:return chin(s)
    return [P(s,W*cos(i*pi/16),sill-(sill-a.belly)*sin(i*pi/16)**(.88 if EXP or SL2 else .61)) for i in range(17)]
def arch(s,z,w=W):
    if EXP:
        return [P(s,-w*cos(i*pi/16),sill+(z-sill)*sin(i*pi/16)**.93) for i in range(17)]
    if SLEEK:
        return [P(s,-w*((1 if i<=8 else -1)*abs(cos(i*pi/16))**(.938 if SL2 else .71)),sill+(z-sill)*sin(i*pi/16)**(.975 if SL2 else .85)) for i in range(17)]
    k=.72 if DIA else .30
    return [P(s,-w*cos(i*pi/16),sill+(z-sill)*sin(i*pi/16)**k) for i in range(17)]
def hoop(s,z):
    return lower(s)[:-1]+arch(s,z)[:-1]
def match_ring(row):return [row[0]]+row[:0:-1]

def engine_ring(s):
    u=(s-lip)/(F-lip)
    if UTILITY:
        # Rounded spinner shoulder, then a shallow PT6 thrust line. The
        # last bulkhead meets the keel, vertical cheeks and windshield.
        w=W*((.48 if KOD else .43)+(.52 if KOD else .57)*sin(pi*u/2)**.69)
        top=axis+(.296 if K100 else .27 if KOD else .235)
        high=top+(upper-top)*(1-(1-u)**(2.95 if KOD else 2.12))
        low=under+(a.belly-under)*smooth(u)
        row=ring(s,0,(low+high)/2,w,(high-low)/2,.88)
        flank=[P(s,W,floor+(belt-floor)*i/4) for i in range(4)]
        bulk=flank+deck(s,upper)[::2]+[(x,-y,z) for x,y,z in reversed(flank)]+chin(s)[-2:0:-1]
        return blend_row(row,bulk,smooth(u)**1.5)
    if REFINED:
        # Pistons and electric drive have different cowl lengths/shoulders.
        t=sin(pi*u/2)**.78
        w=W*((.56 if VEL else .63 if SR else .59)*(1-t)+t)
        high=axis+.24+(upper-axis-.24)*(1-(1-u)**2)
        low=under+(a.belly-under)*smooth(u)
        rounded=ring(s,0,(high+low)/2,w,(high-low)/2,.90-.14*u)
        # A progressive shoulder into the actual firewall ring avoids a
        # sudden step at the cowling seam on the narrow GA hulls.
        return blend_row(rounded,match_ring(hoop(s,upper)),smooth(u)**4)
    return ring(s,0,(under*(1-u)+a.belly*u+axis*(1-u)+.24*(1-u)+upper*u)/2,
                W*((.66+.34*u**.62) if SR else (.74+.26*u**.56)),((axis+.24-under)*(1-u)+(upper-a.belly)*u)/2,.73)
# Give the firewall a finite depth. Coplanar rings share their belly
# vertex and would create zero-area triangles after v2 quantization.
cs=[lip,lip+.08,lip+.17,F-.19,F-.07,F-.018 if KOD or SLEEK or TECNAM or VEL else F]
if REFINED:
    cs=[lip,lip+.022,lip+.06]+[lip+.06+(F-.082-lip)*i/18 for i in range(1,19)]
rows=[engine_ring(s) for s in cs]
lid0,lid1=(11,16) if KOD else (6,15) if REFINED else (2,3)
lid_axis=Vector(rows[lid0][6])+Vector((0,.012,.016) if CAR else (0,0,0))
joint('oil_access',lid_axis,Vector(rows[lid1][6])-Vector(rows[lid0][6]),rad(-64),'engine_access','engine')
for k,end in ((0,lid0),(lid0,lid1),(lid1,len(rows)-1)):
    for lo,hi in [(0,2),(2,6),(6,32)]:
        lid=k==lid0 and lo==2
        patch=[(q+[q[0]])[lo:hi+1] for q in rows[k:end+1]]
        if lid and DETAIL_GEAR:
            # Inset on all four sides leaves a physical panel gap at the
            # rolled hinge edge, even when the cowl changes curvature.
            for i,section in enumerate(patch):
                pts=[Vector(v) for v in section]
                pts[0]=pts[0].lerp(pts[1],.056)
                pts[-1]=pts[-1].lerp(pts[-2],.16 if REFINED else .052)
                if i in (0,len(patch)-1):
                    sgn=-1 if not i else 1
                    for v in pts:v.x+=sgn*.004
                patch[i]=pts
            # Return ribs follow the actual rolled skin, including its taper.
            for fraction in (.14,.86):
                u=fraction*(len(patch)-1)
                idx=int(u)
                curve=[v.lerp(w,u-idx) for v,w in zip(patch[idx],patch[idx+1])]
                inner=[v.lerp(Vector((v.x,0,axis)),.024) for v in curve]
                tube('Lid rib',[inner[0].lerp(inner[1],.28),*inner[1:-1],inner[-1].lerp(inner[-2],.4)],.006,'rim','engine','oil_access')
                bar('Latch stud',inner[0].lerp(inner[1],.5),curve[0].lerp(curve[1],.5),.011,'chrome','engine','oil_access')
        sheet('Oil inspection lid' if lid else 'Cowl',patch,'pearl' if lid else 'white','engine','oil_access' if lid else None)
mesh('Front plate',rows[0],[tuple(range(32))],'white','engine')
if REFINED:
    mesh('Firewall',rows[-1],[tuple(range(32))],'rim','engine',smooth=False)
from engine_bay import powerplant
powerplant(ID, X, lip + .065, F - .047, W, axis)
bar('Prop shaft',P(hub,0,axis),P(lip+.05,0,axis),.068,'rim','engine',rot)
for sign,tag in SIDES:
    if not CAR and not KOD and not VEL:
        oval('Intake bezel',P(lip,sign*W*.46,axis+.01),(.046,W*.241,.099),'rim','engine')
        oval('Cooling inlet',P(lip-.018,sign*W*.46,axis+.01),(.042,W*.21,.077),'ink','engine')
    # Caravan exhaust exits the right cowl.
    if KOD:
        # Paired high exhaust outlets ahead of the pilot doors.
        p=P(1.09,sign*.50,axis+.128)
        q=P(1.49,sign*.806,axis+.058)
        bar('Exhaust sleeve',p,q,.108,'chrome','engine')
        bar('Exhaust lip',q,Vector(q)+(Vector(q)-Vector(p))*.09,.112,'rim','engine')
        bar('Exhaust throat',q,Vector(q)+(Vector(q)-Vector(p))*.103,.093,'ink','engine')
    elif (TURBO or sign==-1) and ID!='velise':
        s=F-.34 if not (CAR or KOD) else lip+.69
        p=P(s,sign*W*.64,under+.075)
        q=P(s+.16,sign*W*1.01,under-.12)
        bar('Exhaust',p,q,.135 if CAR or KOD else .046,'rim','engine')
        bar('Exhaust opening',q,Vector(q)+(Vector(q)-Vector(p))*.04,.123 if CAR or KOD else .035,'ink','engine')
if CAR or KOD or TURBO or PA or VEL:
    oval('Lower air scoop',P(lip+.225,0,under+.035),(.24,W*.45,.139),'white','engine')
    oval('Induction opening',P(lip+.039,0,under+.025),(.077,W*.365,.087),'ink','engine')
if VEL:
    for sign,_ in SIDES:
        oval('Cooling duct',P(lip+.005,sign*.208,axis-.073),(.021,.089,.039),'ink','engine')
for s in [F-.07,F-.026]:
    ringpts=engine_ring(s)
    tube('Firewall seam',ringpts+[ringpts[0]],.004,'rim','engine')

# Cabin keel, matching bulkheads and aft loft. The glazed roof and doors
# occupy actual openings: no continuous opaque tube behind the cabin.
sheet('Keel',[lower(s) for s in (F,E)],'white','fuselage')
seal=match_ring([P(F,y,z) for x,y,z in rows[-1]]) if UTILITY else hoop(F,upper)
loft('Fire seal',[match_ring(rows[-1]),seal],'pearl','fuselage',caps=not REFINED)
aftroof=belt+(.318 if GULL else .265) if SLEEK else belt+.18 if DIA or VEL else roof-.15 if CAR or KOD else belt+.24
finish=1.02 if VEL else a.tail_z if not DIA else 1.14 if ID=='da40' else 1.02
# Keep the final tail point inside the fin and tailplane silhouette.
explorer_aft=roof-.178
ceiling=roof-(.234 if KOD else .192 if CAR else .084)
def roofrow(s):
    return [P(s,W*cos(i*pi/24),ceiling+(roof-ceiling)*sin(i*pi/24)) for i in range(25)]
def tail_ring(t):
    s=E+t*(L-(.832 if HIGH and not (CAR or KOD or VEL) else .23)-E)
    u=.5*(a.belly+aftroof)
    if UTILITY:
        # Match the straight cabin crown, curved upsweep and thin tailcone
        # in the individual profiles, easing away from the cargo frame.
        top=roof-(roof-finish-.13)*(.68*t+.32*t*t)
        base=a.belly+(finish-.14-a.belly)*(t**1.08 if KOD else t**1.22)
        w=W*(1-.861*t**1.08)
        rounded=ring(s,0,(base+top)/2,w,(top-base)/2,.75+.24*t)
        source=[P(s,y*w/W,base+(z-a.belly)*(top-base)/(roof-a.belly)) for _,y,z in tailrows[0]]
        return blend_row(source,rounded,smooth(min(1,t*1.54)))
    if REFINED:
        # Preserve more cabin fullness under the rear bench, then form
        # a curved shoulder before blending into the tailplane root.
        q=1-(1-t)**3.42 if EXP else 1-(1-t)**2.8 if VEL else 1-(1-t)**1.76 if SL2 else t*t*(2-t)
        if not SLEEK:
            u=((explorer_aft if EXP else roof)+a.belly)/2
        height=u-a.belly
        h=height-(height-.111)*q
        w=W-(W-.101)*q
        z=u+(finish-u)*(smooth(t) if SLEEK else q)
        if EXP:z-=.276*t*(1-t)**5
        row=ring(s,0,z,w,h,.95)
        source=[P(s,y*w/W,z+(z0-u)*h/height) for _,y,z0 in tailrows[0]]
        return blend_row(source,row,smooth(min(1,t*1.82)))
    if TTAIL:
        w=W*(.156+.844*(1-t)**3)
        z=u+(finish-u)*t
        h=.114+(.5*(aftroof-a.belly)-.114)*(1-t)**3
    else:
        w=W*(1-.84*t**1.18)
        z=u+(finish-u)*t
        h=.5*(aftroof-a.belly)*(1-.79*t)
    return ring(s,0,z,w,h,.83 if CAR else 1)
# Start on the actual last cabin frame. Match both jambs, crown and
# keel to a single ring to avoid an overlapping rectangular aft cap.
if DIA or SLEEK or EXP:
    tailrows=[match_ring(hoop(E,explorer_aft if EXP else aftroof))]
else:
    post=[P(E,W,sill+(ceiling-sill)*i/4) for i in range(4)]
    frame=post+roofrow(E)[::3]+[(x,-y,z) for x,y,z in reversed(post)]
    tailrows=[frame+lower(E)[-2:0:-1]]
    # Ease the square shoulders into the narrower oval aft section.
    for m in range(1,1 if REFINED else 4):
        row=tail_ring(m/18)
        tailrows.append([(x,b+(y-b)*m/4,c0+(z-c0)*m/4)
                         for (x,y,z),(_,b,c0) in zip(row,tailrows[0])])
sections=36 if REFINED else 18
tailrows+=[tail_ring(t/sections) for t in range(len(tailrows),sections+1)]
tailrows.append(ring(L-(.69 if HIGH and not (CAR or KOD or VEL) else .08),0,finish,.036,.04))
loft('Tail fairing',tailrows,'white','fuselage')
bar('Floor spar',P(F,0,sill),P(E,0,sill),.015,'rim')
box('Cabin floor',P((F+E)/2,0,sill-.014),(E-F,W*1.89,.028),'seat','cockpit')
# Diamond fuselage cross section reaches the window rail, so lower
# its floor and seating before the canopy is fitted.
if DIA or ID in ('pmentor','sling2','rv14'):
    for ob in d.OBJECTS[-2:]:
        for v in ob.data.vertices:v.co.z-=.32;v.co.y*=.8
    floor=sill-.295
for sign,tag in SIDES:
    for offset,width,mat in ([(0,.069,color),(.093,.017,'gold')] if DIA else [(.115,.098,color),(.242,.022,'gold')]):
        stripe=[]
        for r in tailrows:
            if REFINED:
                # Intersect each ring with the rising stripe. Keep both
                # edges on the actual skin through the last cabin frame.
                t=(X(r[0][0])-E)/(L-E-(.65 if ID=="p2010" else 0))
                z0=sill+(.093 if GULL else -.164 if SLEEK else 0)
                line=z0+(finish-z0)*t+(offset-.115 if SLEEK else offset)*(1-t)
                if UTILITY:
                    line-=.204*t*(1-t)
                def on_skin(z):
                    for p,q in zip(r,r[1:]+r[:1]):
                        if sign*p[1]>0 and min(p[2],q[2])<=z<=max(p[2],q[2]) and p[2]!=q[2]:
                            pos=Vector(p).lerp(Vector(q),(z-p[2])/(q[2]-p[2]))
                            return pos+Vector((0,.012*sign,0))
                    raise ValueError((ID,t,z))
                stripe.append([on_skin(line),on_skin(line+width*(1-t))])
                continue
            pt=Vector(r[0 if sign==1 else 16])
            pt.y+=.008*sign
            pt.z+=offset*(pt.y/W)*sign
            stripe.append([pt,pt+Vector((0,0,width*abs(pt.y/W)))])
        sheet('Tail pinstripe',stripe,mat,'fuselage')
    seat_rows=1 if ID in ('da20','rv14','sling2','pmentor','explorer','velise') else 5 if ID=='c208b' or KOD else 4 if CAR else 3 if ID=='c206' else 2
    for n in range(seat_rows):
        s=S+.17+.772*n if UTILITY else S+.37+.75*n
        if s+.20>E:continue
        y=sign*W*.45
        box('Seat cushion',P(s,y,floor+.13),(.38,.355,.115),'seat','cockpit')
        box('Seat back',P(s+.175,y,floor+.32),(.093,.355,.408),'seat','cockpit')
        oval('Headrest',P(s+.186,y,floor+.564),(.064,.14,.084),'seat','cockpit')
box('Instrument console',P(F+.22,0,belt-.119),(.28,1.59*W,.213),'ink','cockpit')
for y in (-.24,.24):
    box('Flight display',P(F+.365,y,belt-.115),(.012,.209,.138),'glass','cockpit')
    for z in (-.04,.035):box('Display tape',P(F+.374,y,belt-.115+z),(.003,.17,.009),'blue','cockpit')
if SLEEK:
    # Continuous curved cabin, split into fixed and moving strips. The
    # side window contours sit on the door curvature, not flat billboards.
    door_end=S+(.81 if SR else .947 if ID=='rv10' else .93)
    def crown(s):
        t=(s-F)/(E-F)
        if SL2:
            return c.profile([(F,upper),(F+.214,upper+.119),(S+.029,roof-.084),
                       (S+.42,roof),(S+.725,roof-.051),(E-.161,aftroof+.093),(E,aftroof)],s)[0]
        if s<S:
            v=(s-F)/(S-F)
            return upper+(roof-upper)*sin(v*pi/2)**1.035
        return roof-(roof-aftroof)*((s-S)/(E-S))**(1.92 if SR else 1.65 if ID=='rv14' else 2)
    def cab(s,t,side,off=0):
        # Same endpoints as the lower half and aft loft.
        ang=t*pi/2
        y=W*cos(ang)**(.938 if SL2 else .71)
        z=(crown(s)-sill)*sin(ang)**(.975 if SL2 else .85)
        return P(s,side*(y+off*cos(ang)),sill+z+off*sin(ang))
    def patch(n,lo,hi,bot,top,mat,part,key=None,off=0):
        def strip(x):
            s=lo+(hi-lo)*x
            z0=bot(x) if callable(bot) else bot
            z1=top(x) if callable(top) else top
            return [cab(s,z0+(z1-z0)*j/10,side,off) for j in range(11)]
        sheet(n,[strip(i/16) for i in range(17)],mat,part,key)
    def outline(n,lo,hi,bot,top,mat,part,key=None):
        # Tapered rounded windows bounded by a separately moving frame.
        def curve(t):
            degree=2.4 if n=='Aft window' and SR else 3.4 if ID=='slingtsi' else 4.4
            return (1-abs(2*t-1)**degree)**.32
        patch(n,lo,hi,lambda t:bot+.064*(1-curve(t)),lambda t:top-.144*(1-curve(t))-(.11*t*t if n=='Aft window' else .0),mat,part,key,.018)
        patch(n+' glass',lo+.023,hi-.023,lambda t:bot+.019+.063*(1-curve(t)),lambda t:top-.021-.141*(1-curve(t))-(.11*t*t if n=='Aft window' else .0),'glass',part,key,.029)
    if not GULL:
        tilt=ID=='rv14'
        joint('canopy',P(F-.174,0,sill+.137) if tilt else P(F+.112,0,upper+.086),(0,1,0),rad(49 if tilt else 0),'cabin_doors','cockpit')
        if not tilt:translate('canopy',(-.72,0,.087) if SL2 else (-.61,0,.055))
    for side,tag in SIDES:
        if GULL:
            # Cirrus uses a front-biased hinge. The RV and Sling doors
            # swing about a longitudinal rail above the outboard seat.
            j='entry_'+tag
            joint(j,cab(S,.856,side),(1,.066*side if SR else 0,.085 if SR else 0),side*rad(69 if SR else 78),'cabin_doors','cockpit')
            patch('Door skin',S+.032,door_end-.014,.03,.826,'white','cockpit',j)
            patch('Roof spine',S,door_end,.839,1,'pearl','cockpit')
            patch('Threshold',S,door_end,0,.022,'rim','cockpit')
            outline('Cabin gasket',S+.074,door_end-.068,.261,.713 if SR else .742,'ink','cockpit',j)
            bar('Door latch',cab(door_end-.19,.187,side,.027),cab(door_end-.086,.187,side,.027),.014,'chrome','cockpit',j)
            patch('Cabin stripe',S+.025,door_end-.025,.063,.112,color,'cockpit',j,.011)
            if side==1:
                patch('Side skin',door_end,E,.25,1,'white','fuselage')
                for lo,hi in [(door_end,E-.748),(E-.105,E)]:
                    patch('Baggage jamb',lo,hi,0,.25,'white','fuselage')
            else:patch('Side skin',door_end,E,0,1,'white','fuselage')
            outline('Aft window',door_end+.035,E-.334 if SR else E-.21,.28,.654,'ink','fuselage')
            if side<0:patch('Rear accent',door_end,E,.063,lambda x:.112+.10*x,color,'fuselage',off=.012)
            glass_sill=lambda x:.64-.35*x
            patch('Forward cheek',F,S,0,glass_sill,'white','cockpit')
            patch('Windscreen',F,S,glass_sill,1,'glass','windshield')
            tube('A pillar',[cab(S,t/20,side,.009) for t in range(6,21)],.031,'white','windshield')
            tube('Windshield seal',[cab(F+(S-F)*n/22,glass_sill(n/22),side,.009) for n in range(23)],.019,'rim','windshield')
            if SR:
                for idx in range(3):
                    bar('Step tread',P(S+.89,side*(W+.08),floor+.04+idx*.013),P(S+1.18,side*(W+.08),floor+.04+idx*.013),.009,'rim','fuselage')
        else:
            # RV-14A tips forward. P-Mentor slides aft over the fixed spine.
            stop=S+(.867 if SL2 else .596)
            for begin,end,k,part in [(F,S,'canopy' if tilt else None,'windshield'),(S,stop,'canopy','cockpit'),(stop,E,None,'fuselage')]:
                if tilt:
                    if begin==stop:begin+=.023
                    if end==stop:end-=.023
                # A sliding hood must run outside the rear glass, even at
                # the sill where vertical lift gives little lateral clearance.
                offset=.046 if ID=='pmentor' and k else 0
                patch('Canopy glazing' if k else 'Fixed glazing',begin+.012,end-.012,.032,1,'white' if begin==stop and not tilt else 'glass',part,k,offset)
                for s in [begin+.013,end-.013]:
                    tube('Canopy bow',[cab(s,t/18,side,offset) for t in range(19)],.015,'pearl',part,k)
                bar('Canopy rail',cab(begin,.024,side,offset),cab(end,.024,side,offset),.021,'white',part,k)
            bar('Side accent',P(F,side*W*.958,sill-.085),P(E,side*W*.958,sill-.085),.018,color,'fuselage')
    if GULL:
        # Luggage access under the rear side glazing with a real skin cutout.
        lo,hi=E-.748,E-.105
        j='luggage'
        side=1
        joint(j,cab(lo,.25,side),(1,0,-.08),rad(72),'cargo_aft','fuselage')
        patch('Baggage door',lo+.009,hi-.009,.016,.238,'pearl','fuselage',j,.009)
        bar('Baggage latch',cab(lo+.18,.073,side,.032),cab(lo+.27,.073,side,.032),.014,'chrome','fuselage',j)
        if SR:
            patch('CAPS cover',door_end+.159,E-.35,.862,1,'pearl','fuselage',off=.013)
            side=-1
            patch('CAPS cover',door_end+.159,E-.35,.862,1,'pearl','fuselage',off=.013)
elif UTILITY:
    # A compound, swept windscreen. Each side finishes on the sloping
    # leading edge of the pilot door, not on a vertical triangular pane.
    hinge=F+(.57 if KOD else .528)
    end=3.97 if ID=='kodiak100' else 4.32 if KOD else 3.96
    def screen(t):
        out=[]
        for i,(x,y,z) in enumerate(deck(F,upper)):
            h=sin(pi*i/16)
            q=1-h
            station=F+(hinge-F)*q**1.37*(1-t)+(S-F)*t
            top=ceiling+(roof-ceiling)*h
            out.append(P(station,y,z+(top-z)*(t+(.212 if KOD else .285)*sin(t*pi)*h)))
        return out
    strips=[screen(i/24) for i in range(25)]
    sheet('Windscreen',strips,'glass','windshield')
    tube('Center mullion',[r[8] for r in strips],.015 if KOD else .023,'pearl','windshield')
    for row in (strips[0],strips[-1]):
        tube('Windshield seal',row,.018,'ink','windshield')
    sheet('Crown',[roofrow(S),roofrow(E)],'white','cockpit')
    # Fill the curved plan-view wedge between firewall and windshield.
    for start in (0,8):
        idx=range(start,start+8) if start==0 else range(9,17)
        p=deck(F,upper)
        strip=[p[i] for i in idx]+[strips[0][i] for i in idx]
        mesh('Glare shield',strip+[p[8]],grid_faces(2,8,False,False)+[(7,15,16) if start==0 else (8,0,16)],'white','cockpit')
    def round_path(corners,radius):
        # Quadratic fillets on a polygon, preserving the different rake
        # of the two pilot windows and the curved aft window corners.
        pts=[]
        vs=list(map(Vector,corners))
        for i,b in enumerate(vs):
            a0=b+(vs[i-1]-b).normalized()*radius
            a1=b+(vs[(i+1)%len(vs)]-b).normalized()*radius
            for n in range(7):
                t=n/6
                pts.append((1-t)**2*a0+2*(1-t)*t*b+t*t*a1)
        return pts
    for side,tag in SIDES:
        def panel(n,coords,mat='white',j=None,off=0,part='fuselage'):
            hatch(n,[P(s,side*(W+off),z) for s,z in coords],mat,part,j)
        def slab(n,lo,hi,b,t,mat='white',j=None,off=0,part='fuselage'):
            panel(n,[(lo,b),(hi,b),(hi,t),(lo,t)],mat,j,off,part)
        def window(corners,part,j):
            path=round_path(corners,.104 if K100 else .083 if KOD else .072)
            center=sum(path,Vector((0,0)))/len(path)
            panel('Cabin gasket',path,'ink',j,.012,part)
            panel('Side window',[center+(v-center)*.923 for v in path],'glass',j,.020,part)
        def stripe(lo,hi,j):
            for off,h,m in ((.115,.098,color),(.242,.022,'gold')):
                def sweep(s):
                    t=(s-F)/(E-F)
                    return (.117 if KOD else .132)*sin(2*pi*t)*(1-t)*(-1 if EX else 1)
                sheet('Coach line',[[P(s,side*(W+.01),sill+off+sweep(s)+k) for k in (0,h)]
                      for s in [lo+(hi-lo)*i/10 for i in range(11)]],m,'fuselage',j)
        def latch(s,z,j):
            slab('Latch recess',s-.066,s+.066,z-.039,z+.039,'rim',j,.012)
            bar('Release',P(s-.042,side*(W+.034),z),P(s+.052,side*(W+.034),z),.011,'chrome','fuselage',j)
        slab('Firewall cheek',F,hinge,sill,belt)
        stripe(F,hinge,None)
        bar('A pillar',P(hinge,side*W,belt),P(S,side*W,ceiling),.026,'white','windshield')
        j='entry_'+tag
        joint(j,P(hinge,side*(W+.022),belt),(0,0,1),-side*rad(63),'crew_door','cockpit')
        panel('Door skin',[(hinge+.014,sill+.009),(end-.011,sill+.009),(end-.011,ceiling-.016),
              (S+.043,ceiling-.016),(hinge+.014,belt-.053)],'white',j,0,'cockpit')
        stripe(hinge+.014,end-.011,j)
        latch(end-.21,belt-.226,j)
        window([(hinge+.124,belt+.012),(end-.082,belt+.012),
                (end-.094,ceiling-(.209 if KOD else .142)),
                (S+.067,ceiling-.082),(hinge+.124,belt+.122)],'cockpit',j)
        # Keep the last Caravan window *behind* the cargo aperture.
        cut=E-(1.25 if KOD else 1.886)
        stop=cut+(1.25 if KOD else 1.244)
        mid=sill+(.61 if KOD else .548)
        def bay(lo,hi,n,j=None,b=sill,t=ceiling):
            gap=.011 if j else 0
            slab('Door skin' if j else 'Side skin',lo+gap,hi-gap,b+gap,t-gap,'white',j)
            if b==sill:stripe(lo+gap,hi-gap,j)
            for i in range(n):
                pitch=(hi-lo)/n
                x=lo+pitch*(i+.5)
                w=min(.215 if K100 else .193 if KOD else .249,pitch*.397)
                h=.389 if K100 else .337 if KOD else .364
                window([(x-w,belt),(x+w,belt),(x+w,belt+h),(x-w,belt+h)],'fuselage',j)
        if KOD:
            bay(end,4.80,0)
            bay(4.80,cut,2 if K100 else 3)
        else:bay(end,cut,4 if EX else 2)
        if KOD and side<0:
            bay(cut,E,2)
            continue
        if CAR:
            bay(stop,E,1)
            if side<0:
                bay(cut,cut+.627,1)
                cut+=.627
        ch='cargo_aft' if side>0 else 'cabin_doors'
        up,dn='upper_'+tag,'lower_'+tag
        joint(up,P(cut,W*side,ceiling),(1,0,0),side*rad(97),ch,'fuselage')
        if CAR and side>0:
            # Textron section 4: lower panel swings forward, upper up.
            joint(dn,P(cut,W+.087,sill),(0,0,1),-pi,ch,'fuselage')
        else:
            joint(dn,P(cut,W*side,sill),(1,0,0),-side*rad(119),ch,'fuselage')
            for n in range(3):
                box('Airstair',P((cut+stop)/2,side*(W-.068),sill+.09+.177*n),
                    ((stop-cut)*.83,.116,.028),'rim','fuselage',dn)
        bay(cut,stop,2 if side>0 else 1,up,mid)
        bay(cut,stop,0,dn,t=mid)
        latch((cut+stop)/2,mid+.071,up)
    bar('VHF antenna',P(S+.124,0,roof),P(S+.258,0,roof+.178),.017,'white','fuselage')
elif EXP:
    # A single compound bubble from the firewall to the tapered shell.
    # Moving doors and rails use identical stations and angular cuts.
    from airframe_parts import pane,patch
    for side,tag in SIDES:
        def bubble(s,t,off=0):
            u=min(1,(s-F)/(S-F))
            height=upper+(roof-upper)*sin(pi*u/2)**1.32
            height-=(roof-explorer_aft)*max(0,(s-2.265)/(E-2.265))**2
            return Vector(P(s,side*(W+off)*cos(t),sill+(height-sill+off)*sin(t)**.93))
        left=S-.102
        right=E-.261
        post=.855
        def cshape(u,t,off=0):
            return bubble(u+.319*sin(t)**2*(1-(u-left)/(right-left)),t,off)
        def bow(u,t,off=0):
            return bubble(u+.319*sin(t)**2*((u-F)/(left-F)),t,off)
        key='entry_'+tag
        joint(key,cshape(left,post,.04),cshape(left,post,.04)-cshape(right,post,.04),side*rad(63),'cabin_doors','cockpit')
        patch('Windscreen',bow,F,left,0,pi/2,'white','windshield',ns=24,nt=22)
        pane('Front glass',bow,[(F+.026,1.56),(F+.127,.487),(left-.027,.285),(left-.015,1.56)],
             'windshield',radius=.092,off=.011)
        patch('Door skin',cshape,left+.008,right-.008,.009,post-.019,'white','cockpit',key,ns=25,nt=26)
        patch('Crown',cshape,left,right,post,pi/2,'white','cockpit',ns=23)
        patch('Rear post',bubble,right,E,0,pi/2,'white','fuselage',nt=24)
        pane('Side window',cshape,[(left+.052,.155),(left+.059,.797),(right-.087,.794),
            (right-.045,.344),(right-.098,.116)],'cockpit',key,radius=.208,off=.019)
        bar('Door grip',cshape(right-.171,.088,.019),cshape(right-.074,.094,.018),.012,'chrome','cockpit',key)
        for u in (left+.048,right-.074):
            bar('Hinge',cshape(u,post,.016),cshape(u+.057,post,.016),.012,'rim','cockpit',key)
        patch('Livery',cshape,left+.009,right-.009,.046,.102,color,'cockpit',key,.006)
elif DIA:
    kat=ID=='da20'
    cut=E if kat else 2.94
    joint('canopy',P(cut-.017 if kat else F-.121,0,sill+.129 if kat else sill+.078),(0,1,0),rad(-36 if kat else 45),'cabin_doors','cockpit')
    def dome(s):
        t=(s-F)/(E-F)
        return arch(s,belt+.065+(roof-belt-.065)*sin(pi*t)**.78+.115*t)
    for start,end,j,part in [(F,S,'canopy','windshield'),(S,cut,'canopy','cockpit')]+([] if kat else [(cut,E,None,'fuselage')]):
        strips=[dome(start+(.024 if start==cut else .012)+(end-start-(.077 if kat and end==cut else .048 if end==cut else .04))*i/14) for i in range(15)]
        for h in range(3):
            # DA40 boarding hatch is on the left under the roof spine.
            k=j
            if not j and h==2:
                k='rear_hatch'
                joint(k,P(cut,.116,roof+.093),(-1,0,0),rad(-53),'service_door',part)
            u,v=[(0,7),(7,9),(9,16)][h]
            sheet('Canopy glazing',[r[u:v+1] if k!="rear_hatch" else [tuple(Vector(p)+Vector((0,.016,0))) for p in r[u:v+1]] for r in strips],'white' if (h==1 and start>=S) else 'glass',part,k)
            for row in [strips[0],strips[-1]]:
                tube('Canopy bow',row[u:v+1],.016,'white',part,k)
            tube('Canopy rail',[r[v if h==2 else u] for r in strips],.024,'white',part,k)
        if start==S:
            for side,_ in SIDES:
                bar('Latch',P(cut-.19,W*side,sill+.023),P(cut-.075,W*side,sill+.023),.014,'chrome',part,j)
else:
    # Forward windscreen and roof rails.
    def hood(s):
        t=(s-F)/(S-F)
        f=sin(t*pi/2)**1.12 if REFINED else t**.84
        return [P(s,W*cos(i*pi/24), (1-f)*(belt+(upper-belt)*sin(i*pi/24)**.53)
                  +f*(ceiling+.084*sin(i*pi/24))) for i in range(25)]
    strips=[hood(F+(S-F)*i/14) for i in range(15)]
    sheet('Windscreen',strips,'glass','windshield')
    if PA:tube('Center mullion',[r[12] for r in strips],.021,'white','windshield')
    for row in (strips[0],strips[-1]):tube('Windshield seal',row,.021,'rim','windshield')
    sheet('Crown',[roofrow(S),roofrow(E)],'white','cockpit')
    if not VEL and ID not in ('c206','p2010'):
        for left in (True,False):
            # Aft quarter glazing follows the tapered shoulder.
            rows=[]
            for idx in range(4):
                pts=[]
                for k in range(3,7):
                    p=Vector(tailrows[idx][k if left else 16-k])
                    p.y+=.011 if left else -.011
                    p.z+=.012
                    pts.append(p)
                rows.append(pts)
            sheet('Rear quarter',rows,'glass','fuselage')
    for side,tag in SIDES:
        def wall(n,s0,s1,z0,z1,mat='white',j=None,offset=0,part='fuselage'):
            hatch(n,[P(s,side*(W+offset),z) for s,z in ((s0,z0),(s1,z0),(s1,z1),(s0,z1))],mat,part,j)
        wall('Firewall cheek',F,S,sill,belt)
        edge=[row[0 if side>0 else -1] for row in strips]
        hatch('A pillar',edge+[P(S,W*side,belt)],'glass','windshield')
        tube('Cantrail',edge,.019,'white','cockpit')
        bar('Windscreen lower seal',P(F,W*side,belt),P(S,W*side,belt),.018,'rim','cockpit')
        bar('Door pillar',P(S,side*W,belt),P(S,side*W,ceiling),.018,'white','cockpit')
        for z0,width,mat in ((sill+.115,.098,color),(sill+.242,.022,'gold')):
            wall('Nose stripe',F,S,z0,z0+width,mat,offset=.009)
        def bay(s0,s1,j=None,glazing=1,part='fuselage',lo=sill,hi=ceiling):
            gap=.028 if j else 0
            wall('Door skin' if j else 'Side skin',s0+gap,s1-gap,lo+.002,hi-.002,'white',j,0,part)
            for z0,width,mat in ((sill+.115,.098,color),(sill+.242,.022,'gold')):
                if lo<z0<hi:wall('Coach line',s0+gap,s1-gap,z0,z0+width,mat,j,.009,part)
            if j:
                s=s1-.13 if s0==S else s0+.115
                wall('Handle base',s-.076,s+.076,min(hi,belt)-.125,min(hi,belt)-.081,'rim',j,.018,part)
                bar('Release',P(s-.05,side*(W+.034),min(hi,belt)-.102),P(s+.05,side*(W+.034),min(hi,belt)-.102),.012,'chrome',part,j)
            for k in range(glazing):
                span=(s1-s0)/glazing
                x=s0+k*span
                h=min(hi-.061,ceiling-.061,belt+(.46 if CAR else .487))
                if lo>belt:continue
                def pane(m):
                    r=min(.092,span*.115)
                    pts=[]
                    for ux,uz,t in ((1,1,0),(0,1,90),(0,0,180),(1,0,270)):
                        for n in range(5):
                            angle=rad(t+n*22.5)
                            ds=.056+m+r+ux*(span-.112-2*r-2*m)+r*cos(angle)
                            z=belt+m+r+uz*(h-belt-2*r-2*m)+r*sin(angle)
                            if ID=='p2010':
                                q=(z-belt)/(h-belt)
                                if s0==S:
                                    ds+=.17*q*(1-ds/span)
                                else:
                                    z-=.224*q*(ds/span)**2
                                    ds-=.153*q*(ds/span)**3
                            elif s1==E and ID not in ('c206','kodiak100'):ds-=((z-belt)/(h-belt))*.18*(ds/span)**2
                            pts.append(P(x+ds,side*(W+.015+m*.5),z))
                    return pts
                hatch('Cabin gasket',pane(0),'ink',part,j)
                hatch('Side window',pane(.022),'glass',part,j)
        hasdoor=side<0 if PA else (side>0 or ID!='c206')
        end=S+(.72 if VEL else .824 if PA else .885)
        j=None
        if hasdoor:
            j='entry_'+tag
            if VEL:
                joint(j,P(S,side*W,ceiling),(1,0,0),side*rad(75),'cabin_doors','cockpit')
            else:joint(j,P(S,side*(W+.019),belt),(0,0,1),-side*rad(59 if HIGH else 67),'cabin_doors','cockpit')
        bay(S,end,j,1,'cockpit')
        if VEL:
            bay(end,E,None,0)
        elif ID=='p2010':
            # Third cabin door on the right, baggage port on the left.
            if side<0:
                joint('rear_R',P(end,-W-.02,belt),(0,0,1),rad(56),'service_door','fuselage')
                wall('Rear lintel',end,E,ceiling-.087,ceiling)
                bay(end,E-.31,'rear_R',1,hi=ceiling-.087)
                wall('Rear post',E-.31,E,sill,ceiling-.087)
            else:
                joint('baggage',P(E-.66,W+.034,belt-.035),(1,0,0),rad(73),'cargo_aft','fuselage')
                bay(end,E,None,1,lo=belt-.035)
                bay(end,E-.66,None,0,hi=belt-.035)
                bay(E-.66,E,'baggage',0,hi=belt-.035)
        elif ID=='c206':
            mid=(end+E)*.5
            for idx,(p,q) in enumerate([(end,mid),(mid,E)]):
                j=None
                if side<0:
                    j='cargo_'+str(idx)
                    joint(j,P(p if not idx else q,-W-.016,belt),(0,0,1),rad(-68 if idx else 62),'cargo_aft','fuselage')
                bay(p,q,j)
        else:
            cargo=side==(-1 if PA else 1)
            bay(end,E,None,2 if PA else 1,lo=belt-.05 if cargo else sill)
            if cargo:
                # Keep the upper lip clear of the fixed 12 mm skin during the swing.
                joint('baggage',P(E-.64,side*(W+.012),belt-.05),(1,0,0),side*rad(72),'cargo_aft','fuselage')
                bay(end,E-.64,None,0,hi=belt-.05)
                bay(E-.64,E,'baggage',0,hi=belt-.05)
    if not PA:
        for i in (0,.41):
            bar('VHF antenna',P(S+.26+i,0,roof),P(S+.327+i,0,roof+.129),.012,'white','fuselage')

if DETAIL_GEAR and (GULL or HIGH) and not VEL:
    # Luggage is left out so the threshold, restraints, and the bulkhead
    # stay visible through the opening. The utility cabin uses seat tracks.
    utility_bay=UTILITY or ID=='c206'
    start_bay=E-1.96 if utility_bay else E-.61
    end_bay=E-(.048 if utility_bay else .026)
    mid_bay=(start_bay+end_bay)/2
    wide=W*(.84 if not GULL else .69)
    deck_height=sill+.018
    top=deck_height+(.83 if UTILITY else .49 if not GULL else .286)
    box('Luggage carpet',P(mid_bay,0,deck_height),(end_bay-start_bay,2*wide,.023),'ink','fuselage')
    box('Luggage liner',P(end_bay,0,(top+deck_height)/2),(.028,wide*2,top-deck_height),'slate','fuselage')
    for side in (-1,1):
        for fraction in ((.33,.89) if utility_bay else (.78,)):
            y=side*wide*fraction
            box('Floor channel',P(mid_bay,y,deck_height+.018),(end_bay-start_bay,.021,.013),'chrome','fuselage')
            for n in range(5 if utility_bay else 3):
                u=start_bay+.061+n*(end_bay-start_bay-.122)/(4 if utility_bay else 2)
                box('Tie ring',P(u,y,deck_height+.029),(.049,.046,.008),'rim','fuselage')
                tube('Restraint loop',[P(u+.015*cos(pi*j/8),y+side*.007*sin(pi*j/8),
                                        deck_height+.035+.015*sin(pi*j/8)) for j in range(9)],.003,'chrome','fuselage')
                box('Anchor slot',P(u,y,deck_height+.034),(.022,.021,.004),'ink','fuselage')
        for h in (.22,.66):
            bar('Restraint bar',P(end_bay-.031,0,deck_height+(top-deck_height)*h),
                P(end_bay-.031,side*wide*.968,deck_height+(top-deck_height)*h),.011,'pearl','fuselage')
    if utility_bay:
        hand=-1 if ID=='c206' else 1
        for n in range(3):
            bar('Cargo scuff strip',P(start_bay+.086,hand*W*(.86+.025*n),deck_height),
                P(end_bay-.055,hand*W*(.86+.025*n),deck_height),.009,'chrome','fuselage')
    elif not GULL:
        # Moulded liner on the moving Cessna luggage door.
        box('Door inner trim',P(E-.329,W-.026,(sill+belt-.05)/2),(.547,.023,belt-sill-.144),'pearl','fuselage','baggage')
        box('Door latch',P(E-.329,W-.044,sill+.103),(.134,.017,.036),'rim','fuselage','baggage')

if ID=='kodiak900' or EX:
    # Datum of the integral Kodiak belly and the optional deeper EX pod.
    fore,back=(4.83,6.81) if KOD else (3.26,6.78)
    width=.557 if KOD else .594
    bottom=.535 if KOD else .658
    top=a.belly+.019
    def pod_row(s,w,b,h):
        return ring(s,0,(b+h)/2,w,(h-b)/2,.56)
    nose=2.02 if KOD else 2.255
    tip=8.41 if KOD else 8.842
    fwd=[];aft=[]
    for k in range(27):
        t=k/26
        x=1-(1-t)**(3 if KOD else 2)
        fwd.append(pod_row(nose+(fore-nose)*t,width*(.11+.89*x**.55),
                           bottom+(a.belly-bottom+.006)*(1-x),top+.058*(1-x)))
        aft.append(pod_row(back+(tip-back)*t,width*(1-.91*t**1.6),
                           bottom+(a.belly-bottom+.232)*t**1.56,top+.259*t))
    loft('Ventral pod nose',fwd,'slate' if KOD else color,'fuselage')
    loft('Ventral pod tail',aft,'slate' if KOD else color,'fuselage')
    def arc(s,lo,hi):
        row=pod_row(s,width,bottom,top)
        return [row[i%32] for i in range(lo,hi+1)]
    # Cut out actual covers on the curved sides, with a recessed liner.
    paint='slate' if KOD else color
    for lo,hi in ((3,13),(19,29)):
        sheet('Locker surround',[arc(x,lo,hi) for x in (fore,back)],paint,'fuselage')
    box('Locker lining',P((fore+back)/2,0,(bottom+top)/2),(back-fore,.07,top-bottom-.026),'ink','fuselage')
    for side,tag in SIDES:
        c0=0 if side==1 else 16
        # Leave an uninterrupted fairing under the EX spring attachment.
        intervals=[(fore,5.79),(5.79,back)] if KOD else [(fore,4.59),(4.59,5.635),(5.635,back)]
        for n,(lo,hi) in enumerate(intervals):
            key=None
            if KOD or (side>0 and n!=1):
                key='locker_'+tag+str(n)
                joint(key,P(lo,side*(width+.012),(top+bottom)*.5+.371*(top-bottom)),(1,0,0),side*rad(58),'cargo_fwd','fuselage')
                bar('Locker grip',P(lo+.296,side*(width+.013),(top+bottom)/2),
                    P(lo+.42,side*(width+.013),(top+bottom)/2),.014,'chrome','fuselage',key)
            sheet('Locker cover' if key else 'Locker fairing',
                  [arc(x,c0-3,c0+3) for x in (lo+.009,hi-.009)],paint,'fuselage',key)

# Segmented wing boxes. At each flap, aileron or spoiler the matching
# portion of the fixed airfoil is omitted, including the upper skin.
Y0=0 if HIGH else W*.68
rootz=roof+.015 if HIGH else a.belly+.088
slope=(.0524 if KOD else .031 if SR or ID in ("pmentor","slingtsi") else .023 if HIGH else .068 if PA else .081)
kink=B*(.62 if KOD else .24 if CAR or DIA else .39)
def station(y):
    t=max(0,(y-kink)/(B-kink))
    chord=a.chord*(1-(1-a.taper)*t)
    lead=a.leading+(a.chord-chord)*(.35 if CAR else .56 if DIA else .61)
    return lead,chord,rootz+slope*max(0,y-Y0)
def surfpos(side,y,t,face):
    lead,chord,z=station(y)
    dz=(.004+.058*sin(pi*t**.72)**.78)*chord
    return P(lead+t*chord,side*y,z+dz*face+.025*chord*sin(pi*t)-.024*chord*t)
bent_tip=VEL or ID in ('slingtsi','p2010')
def tip_profile(t):
    if EXP:return -.115*t*t,1-.37*t**2.4,.174*t*t
    if VEL:return -.157*t*t,1-.28*t*t,.147*t*t
    if ID=='slingtsi':return .279*t*t,1-.913*t**1.66,.984*t**1.81
    return .071*t**2,1-.129*t**3,.096*t**3

def wing_panel(name,side,y0,y1,t0,t1,j=None,cut=False,part='wing',mat='white'):
    def section(y):
        def surf(t,f):
            point=surfpos(side,y,t,-.64 if cut and f==1 else .71 if name=='Roll spoiler' and f==-1 else f)
            if (KOD or SR) and y0>=split and t<.22:
                cuff=(1-t/.22)**2
                return Vector(point)+Vector((.09,0,-.031))*cuff
            return point
        steps=[t0+(t1-t0)*(.5-.5*cos(pi*i/17)) for i in range(18)]
        return [surf(t,1) for t in steps]+[surf(t,-1) for t in reversed(steps)]
    if name=='Tip cap' and bent_tip:
        # Sweep and bend the entire end rib from a common tangent at the
        # root. The light sits on the leading portion of the bend.
        rows=[]
        for k in range(25):
            t=k/24
            y=y0+(y1-y0)*t
            lead,ch,z=station(y)
            dz,scale,shift=tip_profile(t)
            rows.append([P(lead+ch*shift+(X(x)-lead)*scale,yy,z+dz+(zz-z)*(1-.83*t*t))
                         for x,yy,zz in section(y)])
        loft(name,rows,mat,part,j)
    elif REFINED and name=='Tip cap':
        # Elliptical tip wrap. The inboard section stays flush with the
        # wing and the moving aileron has its own straight end rib.
        rows=[]
        for k in range(13):
            t=k*pi/24
            y=y0+(y1-y0)*sin(t)
            lead,ch,z=station(y)
            rc=.95 if KOD else .91 if CAR else .78
            mid=X(lead+ch*.54)
            rows.append([(mid+(x-mid)*(rc+(1-rc)*cos(t)),yy,z+(zz-z)*(.16+.84*cos(t)))
                         for x,yy,zz in section(y)])
        loft(name,rows,mat,part,j)
    else:
        loft(name,[section(y) for y in [y0]+([kink] if y0<kink<y1 else [])+[y1]],mat,part,j)
def bind(n,p,q,ang,ch,part='wing',**kw):
    joint(n,p,Vector(q)-Vector(p),rad(ang),ch,part,**kw)
def flapmax():
    return 32 if KOD or SR else 40 if PA or TECNAM or ID=='c206' else 45 if ID=='da20' else 42 if ID=='da40' else 30
for side,tag in SIDES:
    start=W+(.696 if ID=='p2010' else .13 if HIGH else .085)
    cap=B-(.28 if DIA or ID=='slingtsi' else .232 if VEL else .182)
    split=B*(.685 if CAR or KOD else .75 if ID=='pmentor' else .66 if SR or ID=='p2010' else .635 if DIA else .596)
    f=.715 if CAR else .735
    wing_panel('Wing root',side,Y0,start,0,1)
    if VEL:
        if EXP:
            u,v=1.251,2.501
            wing_panel('Front spar',side,start,cap,0,.30)
            wing_panel('Rear box',side,start,cap,.419,.713)
            wing_panel('Inner panel',side,start,u,.30,.419)
            wing_panel('Outer panel',side,v,cap,.30,.419)
            wing_panel('Brake well',side,u,v,.30,.419,cut=True,mat='rim')
            key='speedbrake_'+tag
            joint(key,P(0,0,0),(1,0,0),0,'spoilers','wing')
            translate(key,(0,0,.137))
            for name,f0,f1,z0,z1,col in [('Brake cover',.311,.408,.78,.989,'pearl'),
                     ('Lift plate',.342,.361,-.48,.78,'red')]:
                loft(name,[[surfpos(side,y,t,z) for t,z in ((f0,z0),(f0,z1),(f1,z1),(f1,z0))]
                     for y in [u+.019,kink,v-.019]],col,'wing',key)
            for n,y in enumerate([1.341,2.216]):
                x=Vector(surfpos(side,y,.377,-.306))
                k='pushrod_'+tag+str(n)
                joint(k,x,(1,0,0),side*rad(72),'spoilers','wing')
                bar('Airbrake link',x,x+Vector((0,side*.167,0)),.008,'chrome','wing',k)
        else:wing_panel('Front spar',side,start,cap,0,.713)
        p=surfpos(side,start,.755,0)
        q=surfpos(side,cap,.755,0)
        j='flap_'+tag
        bind(j,p,q,-side*19,'flaps')
        bar('Flaperon axle',Vector(p).lerp(Vector(q),.01),Vector(q).lerp(Vector(p),.01),.009,'rim','wing',j)
        bind('aileron_'+tag,p,q,-15,'ailerons',parent=j)
        wing_panel('Flaperon',side,start+.012,cap-.016,.75,1,'aileron_'+tag)
    else:
        wing_panel('Front spar',side,start,split,0,.51 if CAR else f-.018)
        if CAR:
            boundary=split-1.32
            wing_panel('Inboard box',side,start,boundary,.51,f-.018)
            wing_panel('Spoiler well',side,boundary,split,.51,f-.018,cut=True,mat='rim')
            j='spoiler_'+tag
            p=surfpos(side,boundary,.525,1)
            # Positive roll lifts the right aileron and its associated spoiler.
            curve=[(-1,1),(-.25,0),(1,0)] if side==1 else [(-1,0),(.25,0),(1,1)]
            bind(j,p,surfpos(side,split,.525,1),side*40,'ailerons',motion=curve)
            wing_panel('Roll spoiler',side,boundary+.018,split-.016,.524,f-.054,j)
            for y in (boundary+.15,split-.24):
                bar('Spoiler jack',surfpos(side,y,.57,-.6),surfpos(side,y,.65,.26),.021,'chrome','wing')
        j='flap_'+tag
        p=surfpos(side,start,f,-.88)
        bind(j,p,surfpos(side,split,f,-.88),-side*flapmax(),'flaps')
        if KOD:translate(j,(-.16,0,-.048))
        wing_panel('Trailing flap',side,start+.016,split-.026,f,1,j)
        for pos in ((.13,.48,.89) if CAR else (.15,.86)):
            y=start+(split-start)*pos
            p=Vector(surfpos(side,y,f,-.9))
            q=Vector(surfpos(side,y,.598,-1))
            u=Vector(surfpos(side,y,.86,-1))
            # Articulated brackets below the hinge; end clear of the moving skin.
            bar('Fixed flap bracket',q,p+Vector((.04,0,-.067)),.016,'rim','wing')
            bar('Moving flap bracket',p+Vector((-.067 if DETAIL_GEAR else -.033,0,-.059)),u,.014,'chrome','wing',j)
            bar('Hinge pin',p+Vector((0,-.036,-.06)),p+Vector((0,.036,-.06)),.015,'rim','wing')
            if CAR or KOD:
                oval('Track nose',p+Vector((.203,0,-.107)),(.128,.047,.052),'pearl','wing')
                oval('Track tail',p+Vector((-.176,0,-.105)),(.151,.044,.044),'pearl','wing',j)
        wing_panel('Outboard box',side,split,cap,0,.737)
        j='aileron_'+tag
        bind(j,surfpos(side,split,.764,0),surfpos(side,cap,.764,0),-21,'ailerons')
        wing_panel('Aileron',side,split+.018,cap-.009,.758,1,j)
    wing_panel('Tip cap',side,cap,B,0,1,part='wingtip',mat='white' if VEL or ID=='p2010' else color)
    y=cap+.338*(B-cap) if bent_tip else B-.037
    tip=Vector(surfpos(side,y,.14,0))
    if bent_tip:
        dz,scale,shift=tip_profile(.338)
        tip+=Vector((-station(y)[1]*(shift+.14*(scale-1)),0,dz))
    oval('Position lamp',tip,(.067,.034,.032),'red' if side>0 else 'green','wingtip')
    if DIA:
        lead,ch,z=station(B)
        h=.39 if ID=='da40' else .116
        extrude('Upturned tip',[P(lead+ch*t,(B-.025)*side,z+r*h) for t,r in [(0,0),(.42,1),(.60,1),(.99,0)]],
                (0,.041,0),color,'wingtip')
    if HIGH and not VEL:
        bot=Vector(P(4.828 if KOD else (4.62 if EX else 4.105) if CAR else S-.126,side*(W-.042),floor-.019))
        y=B*(.546 if CAR or KOD else .503)
        top=Vector(surfpos(side,y,.33 if CAR or KOD else .095,-.75))
        if UTILITY:
            v=top-bot
            n=Vector((1,0,0)).cross(v).normalized()
            loft('Lift strut',[[bot+v*t+Vector((.089*cos(k*pi/12),0,0))+n*.031*sin(k*pi/12)
                    for k in range(24)] for t in (0,.02,.98,1)],'slate' if KOD else 'white','wing')
        else:bar('Lift strut',bot,top,.036,'white','wing')
        for loc in (bot,top):oval('Strut shoe',loc,(.114,.073,.068),'pearl','wing')
        if CAR:
            q=bot.lerp(top,.62)
            bar('Jury strut',q,surfpos(side,abs(q.y),.41,-1),.024,'white','wing')
    if side==1:
        lead,_,z=station(B*.7)
        bar('Pitot',P(lead+.136,B*.7,z-.16),P(lead+.136,B*.7,z),.013,'chrome','wing')
        bar('Pitot head',P(lead-.082,B*.7,z-.16),P(lead+.14,B*.7,z-.16),.013,'chrome','wing')
    lamp=Vector(surfpos(side,B*.71,.006,.083))
    if KOD or SR:lamp+=Vector((.085,0,-.029))
    oval('Landing light',lamp,(.035,.112,.038),'light','wing')

# Fixed fin, separate rudder. Piper stabilator pivots as a whole and
# carries the anti-servo tab. Diamond tailplane rides above the rudder.
zt=H-(.098 if TTAIL else .026)
zf=finish+.039 if UTILITY else finish-.07
u=L-(.291 if KOD else .515 if CAR else .35 if TTAIL else .37)
v=L-(.813 if KOD else 1.217 if CAR else .82 if VEL or TECNAM or SLEEK else 1.45 if HIGH else .537)
def foil(name,rows,mat,part,j=None,vertical=False):
    def cross(s,y,z,chord,r):
        return [P(s+chord*(1-cos(t*pi/15))/2,y+(r*sin(t*pi/15) if vertical else 0),
                  z+(0 if vertical else r*sin(t*pi/15))) for t in range(30)]
    loft(name,[cross(*row) for row in rows],mat,part,j)
from pitch_trim import TABS, tab_joint

def elevator_with_tab(key, side, rows, spec):
    # The elevator skin actually ends at the hinge. Preserve the ellipse
    # across the fixed inboard and outboard portions of the trailing edge.
    _, lo, hi, ratio, up, down=spec
    y=abs(rows[0][1])
    a,b=w*lo,w*hi
    outer=abs(rows[1][1])
    assert y < a < b < outer
    def xyz(t,f,face=0):
        u=(t-y)/(outer-y)
        s,_,height,chord,r=[l+(h-l)*u for l,h in zip(*rows)]
        half=r*2*(max(0,f*(1-f)))**.5
        return Vector(P(s+chord*f,side*t,height+face*half))
    cut=1-ratio
    def fraction(t):
        if CAR:
            return (chord*(.86597-.66346)-t*tan(rad(2.411)))/(trailing(t)-root)
        return cut
    if ID=='rv10':
        # Van's section 9, p.19. Measure along the slanted hinge itself.
        b=a+(b-a)*(.0254*35)/(xyz(b,cut)-xyz(a,cut)).length
        assert b<outer
    def section(t,end):
        if end!=1:end=fraction(t)-.013
        fs=[end*(.5-.5*cos(i*pi/22)) for i in range(23)]
        return [xyz(t,f,1) for f in fs]+[xyz(t,f,-1) for f in reversed(fs[1:-1] if end==1 else fs[1:])]
    for start,stop,end in [(y,a,1),(a,b,cut-.013),(b,outer,1)]:
        loft('Elevator',[section(t,end) for t in (start,stop)],'pearl','hstab',key)
    name='trim_'+key[-1]
    pin0,pin1=xyz(a,fraction(a)),xyz(b,fraction(b))
    tab_joint(name,pin0,pin1,key,up,down)
    # Rounded nose behind a narrow spanwise hinge gap. The pin stays on
    # the hinge axis even when elevator and tab are at opposite stops.
    def tab(t):
        v0,te=xyz(t,fraction(t)),xyz(t,1)
        height=(xyz(t,fraction(t),1)-v0)*.86
        return [v0+(te-v0)*(.5-.49*cos(theta*pi/16)) + height*sin(theta*pi/16)
                for theta in range(32)]
    loft('Elevator trim tab',[tab(t) for t in (a+.012,b-.012)],'white','hstab',name)
    c.rod('Tab hinge pin',pin0,pin1,.003,d.M['chrome'],'hstab',name,12)

def diamond_tail():
    # One full-width elevator, one central tab with a common straight axis.
    # The T-tail sits above the rudder, with a cut-back moving root.
    hinge=L-.392
    joint('elevator',P(hinge,0,z),(0,1,0),rad(21),'elevators','hstab',
          motion=[(-1,-17/21),(0,0),(1,1)])
    edge=L-.152
    limit=.72
    tab_joint('trim',P(edge,-limit,z),P(edge,limit,z),'elevator',39,12)
    foil('Center trim tab',[(edge+.004,y,z,.123,.012) for y in (-limit,limit)],
         'white','hstab','trim')
    c.rod('Tab hinge pin',P(edge,-limit,z),P(edge,limit,z),.003,d.M['chrome'],'hstab','trim')
    for sign in (1,-1):
        foil('Stabilizer',[(root-.74,0,z,hinge-root+.715,rch),(end-.51,sign*w,z,hinge-end+.49,.035)],
             'white','hstab')
        foil('Elevator spar',[(hinge,sign*t,z,edge-hinge-.008,.024) for t in (0,limit+.009)],
             'pearl','hstab','elevator')
        foil('Elevator tip',[(hinge,sign*(limit+.009),z,.362,.024),(hinge,sign*w,z,.276,.019)],
             'pearl','hstab','elevator')

# Fair the low dorsal fillet into the swept fin and round the tip.
if REFINED:
    top_chord=.517 if KOD else .562 if CAR else .437 if HIGH else .376
    finrows=[]
    for k in range(29):
        t=(1-cos(k*pi/28))/2
        end=v+t*(u-v)-.032
        root_chord=v-a.fin-.032
        knee=.26 if UTILITY else .205
        tip=top_chord+.085
        fillet=.74 if KOD else .66 if CAR else .72 if SR else .57
        chord=tip+(root_chord-tip)*(fillet*max(0,1-t/knee)**2+(1-fillet)*(1-t))
        chord-=.085*(max(0,(t-.95)/.05))**2
        finrows.append((end-chord,0,zf+(zt-zf)*t,chord,.090-.045*t-.022*t**24))
    foil('Dorsal fin',finrows,color,'vstab',vertical=True)
else:
    foil('Dorsal fin',[(a.fin,0,zf,v-a.fin-.032,.091),((a.fin+v)*.5,0,zf+.26*(zt-zf),.5*(v-a.fin)+.26*(u-v)-.032,.09),
                       (u-(.614 if HIGH else .45),0,zt,.57 if HIGH else .42,.046)],color,'vstab',vertical=True)
# Trim the hinge line at the tailplane without changing its sweep.
r0=zf+(.296 if ID=="pmentor" else .128 if UTILITY else .156 if SLEEK or TECNAM else .27 if not TTAIL else 0)
r1=zt-(.032 if VEL else .16 if DIA else 0)
u0=v+(u-v)*(r0-zf)/(zt-zf)
u1=v+(u-v)*(r1-zf)/(zt-zf)
bind('rudder',P(u0,0,r0),P(u1,0,r1),23 if ID=='slingtsi' else 26,'rudder','vstab')
if UTILITY:
    # The Kodiak trailing edge tapers aft from a substantially wider root.
    foil('Rudder',[(u0+(u1-u0)*t,0,r0+(r1-r0)*t,
         L-(u0+(u1-u0)*t)-(.358 if KOD else .56)*(1-t)**1.35,.059-.026*t)
         for t in (0,.12,.32,.61,.79,.93,.992,1)],'white','vstab','rudder',True)
else:foil('Rudder',[(u0,0,r0,L-u0-.11 if SLEEK or TECNAM or KOD or VEL else .52 if HIGH else .485,.061),(u1,0,r1,L-u1,.042)],'white','vstab','rudder',True)
oval('Tail beacon',P(u-.143,0,zt),(.053,.032,.025),'red','vstab')
for side,tag in SIDES:
    w=a.tail_width*.5
    root=L-(1.01 if KOD else 1.106 if CAR else .595 if TTAIL else .565 if PA or TECNAM else .67 if SLEEK else 1.19)
    end=L-(.833 if KOD else .958 if CAR else .88 if HIGH and not VEL and not TECNAM else .384)
    rch=.077 if CAR or KOD else .049
    z=a.tail_z
    endz=z+(.022 if not TTAIL else -.01)
    if CAR:
        # 208 Maintenance Manual §6: 20.50 ft span, AR 6, taper .577,
        # 6.45° LE and unswept elevator hinge. Keep the existing tail datum.
        w=123*.0254
        chord=2*w/6*2/(1+.577)
        le=root-.66346*chord
        def leading(y):return le+y*tan(rad(6.45))
        def trailing(y):return le+chord-y*tan(rad(3.765))
        cap=.155+9.65*.3048
        foil('Stabilizer',[(leading(t),side*t,z,root-leading(t)-.011,.074-.029*t/w)
                          for t in (0,.5,1.55,cap)],'white','hstab')
        foil('Stabilizer tip',[(leading(t),side*t,z,trailing(t)-leading(t)-delta,r)
             for t,delta,r in ((cap+.006,0,.044),(w-.018,.027,.035),(w,.054,.017))],'white','hstab')
        j='elevator_'+tag
        joint(j,P(root,0,z),(0,1,0),rad(22 if EX else 18),'elevators','hstab',
              motion=[(-1,-20/(22 if EX else 18)),(0,0),(1,1)])
        rows=[(root,side*t,z,trailing(t)-root,r) for t,r in ((.324,.035),(cap,.021))]
        elevator_with_tab(j,side,rows,TABS[ID][0])
    elif ID=='da40':
        if side==1:diamond_tail()
    elif PA or TECNAM:
        j='stabilator_'+tag
        joint(j,P(root-.30,0,z),(0,1,0),rad(15),'elevators','hstab')
        foil('Stabilator',[(root-.73,side*(.414 if ID=='pmentor' else .315),z,1.021,rch),(root-.73,side*w,z,1.021,.038)],'white','hstab',j)
        tab='antiservo_'+tag
        joint(tab,P(root+.31,0,z),(0,1,0),rad(12),'trim','hstab',j)
        foil('Anti-servo tab',[(root+.31,side*(.414 if ID=='pmentor' else .315),z,.161,.017),(root+.31,side*w,z,.161,.014)],color,'hstab',tab)
    else:
        y0=.338 if GULL or ID in ('rv14','sling2') else .349 if KOD else .245 if TTAIL else .13
        # Clear the taper of each tailcone over the entire elevator sweep.
        y0={'c172':.169,'c182':.18,'c182t':.18,'c206':.202}.get(ID,y0)
        if UTILITY:
            chords=(.82,.741) if KOD else (.935,.647)
            rows=[]
            for t in (0,.18,.42,.79,.93,.963,.982,.994,1):
                chord=chords[0]+(chords[1]-chords[0])*t-.124*t**65
                rows.append((root+(end-root)*t-chord-.032,side*w*t,z+(endz-z)*t,chord,rch-.035*t-.018*t**22))
            foil('Stabilizer',rows,'white','hstab')
        else:
            foil('Stabilizer',[(root-.74,0,z,.71,rch),(end-.51,side*w,endz,.48,.035)],'white','hstab')
        j='elevator_'+tag
        bind(j,P(root,0,z),P(end,side*w,endz),side*24,'elevators','hstab')
        rows=[(root+(end-root)*y0/w,side*y0,z,.534 if HIGH and not VEL else L-root-.13,.038),
              (end,side*w,endz,.323 if HIGH and not VEL else L-end-.064,.024)]
        spec=next((r for r in TABS.get(ID,[]) if tag in r[0]),None)
        if spec:elevator_with_tab(j,side,rows,spec)
        else:foil('Elevator',rows,'pearl','hstab',j)

# Fixed undercarriage. The fork swivels, the spat follows it and the
# wheel spins inside. No retract, no well doors and no truck pitch.
# Fork hardware and brake plumbing in metres. All brake carriers stay on
# the axle, not the spinning hub. The nose fork follows steering.
# Keep the Turbo Skylane steering collar below the intake. The dimensions
# of this exposed section are illustrative, not strut service dimensions.
strut_base=axis-(.615 if ID=='c182t' else .48)
def gear_fittings():
    def lug(q,radius,half,mat='pearl',pivot=None):
        bar('Cross pin',q-Vector((0,half,0)),q+Vector((0,half,0)),radius,mat,'gear',pivot)
    if nose:
        x=p.x+FORK_TRAIL
        z=1.71*r+r
        q=Vector((x,0,z))
        # Fork crown, bushes and axle fasteners clear the turning tyre.
        lug(q,.033,.049,'pearl',j)
        for sy in (-1,1):
            u=p+Vector((0,sy*fork_width,0))
            lug(u,.031,.018,'pearl',j)
            lug(u,.017,.023,'rim',j)
            lug(u,.010,.026,'chrome',j)
            tube('Fork web',[u,u+Vector((.033,0,.83*r)),q],.012,'white','gear',j)
        t=Vector((x,0,strut_base))
        shock=CAR or ID in ('c172','c182','c182t','c206','kodiak900','slingtsi')
        if shock:
            # The T182T collar turns the lower piston via both torque links.
            # Keep their end pins on the same steering pivot as the fork.
            steer_joint=j if ID=='c182t' else None
            b=.103 if CAR else .060
            for h,m,rr in ((0,'rim',1.07),(.024,'pearl',1.15),(.081,'rim',1.04)):
                collar=steer_joint if h==.024 else None
                bar('Steering collar' if collar else 'Gland',t+Vector((0,0,h)),t+Vector((0,0,h+.014)),b*rr,m,'gear',collar)
            root=t+Vector((-b*(1.28 if steer_joint else .88),0,.036))
            end=q+Vector((-.022,0,0))
            knee=root.lerp(end,.5)+Vector((-b*1.82,0,0))
            for a0 in (root,end,knee):
                lug(a0,b*.24,b*.66,pivot=steer_joint)
                lug(a0,b*.135,b*.78,'rim',steer_joint)
            for i in (-1,1):
                delta=Vector((0,i*b*.42,0))
                tube('Torque scissors',[root+delta,knee+delta,end+delta],b*.142,'pearl','gear',steer_joint)
            for i in range(3):
                a0=root.lerp(knee,(i+1)/4)
                lug(a0,b*.095,b*.525,'rim',steer_joint)
        else:
            # Free caster and spring leg, no exposed hydraulic scissors.
            for h in (0,.019,.038):
                bar('Caster bush',q+Vector((0,0,h)),q+Vector((0,0,h+.015)),.046,'rim' if h==.019 else 'pearl','gear',j)
            if VEL:
                for sy in (-1,1):
                    arm=q+Vector((.009,sy*.081,.055))
                    bar('Steering horn',q+Vector((0,0,.052)),arm,.010,'pearl','gear',j)
                    lug(arm,.008,.012,'chrome',j)
                bar('Shimmy damper',t+Vector((-.113,0,.052)),t,.014,'slate','gear')
            if ID in ('rv10','rv14'):
                for i in range(4):
                    b=t+Vector((0,0,.024*i))
                    bar('Elastomer ring',b,b+Vector((0,0,.019)),.067,'rubber','gear')
        return
    # Inboard fixed caliper and line ending at the torque plate.
    inward=Vector((0,-side*r,0))
    hub=p+.526*inward
    lug(hub,.30*r,.021*r,'rim')
    if ID!='pa28':
        # Caliper carrier and the hub spacer leave an axial gap for the lug heads.
        lug(p+.439*inward,.197*r,.035*r,'chrome')
        for angle in range(8):
            u=angle*tau/8
            lug(hub+Vector((.256*r*cos(u),0,.256*r*sin(u))),.015*r,.025*r,'ink')
    block=hub+Vector((-.27*r,0,.15*r))
    box('Brake caliper',block,(.21*r,.096*r,.22*r),'slate','gear')
    lug(block,.056*r,(.061 if ID=='pa28' else .037)*r,'chrome')
    for a0 in range(6):
        angle=pi*a0/3
        lug(hub+Vector((.213*r*cos(angle),0,.213*r*sin(angle))),.024*r,.029*r,'chrome')
    fitting=block+.086*inward
    bar('Hydraulic union',block,fitting,.034*r,'chrome','gear')
    bar('Bleed screw',fitting,fitting+Vector((0,0,.091*r)),.017*r,'rim','gear')
    if UTILITY:
        pts=[base.lerp(foot,k/14)+Vector((-(.24 if KOD else .146)*(1-.68*k/14),side*.142*sin(pi*k/14),.06*sin(pi*k/14))) for k in range(15)]
    else:
        pts=[q+Vector((-.049,0,0)) for q in (base,bend,foot)]
    tube('Brake hose',pts[:-1]+[fitting],.0055 if CAR else .004,'rubber','gear')
    for u in (.21,.59,.83):
        q0=pts[int((len(pts)-1)*u)] if UTILITY else base.lerp(bend,u*2) if u<.5 else bend.lerp(foot,u*2-1)
        if not UTILITY:q0.x-=.049
        bar('Line clip',q0,q0+Vector((.021,0,0)),.009,'chrome','gear')
    if not UTILITY:
        # Streamlined spring fairing instead of two bare straight rods.
        stations=[]
        for n in range(17):
            u=n/16
            mid=base.lerp(bend,2*u) if u<.5 else bend.lerp(foot,(u-.5)*2)
            chord=(.103 if SR or SLEEK else .083)*(1-.39*u)
            stations.append([mid+Vector((chord*cos(j*pi/12),side*.026*sin(j*pi/12),.052*sin(j*pi/12))) for j in range(24)])
        loft('Gear fairing',stations,'pearl' if VEL else 'white','gear')
for side,tag in (*SIDES,(0,'N')):
    nose=side==0
    s=a.front if nose else a.main
    y=side*a.track/2
    r=a.tyre*(5/6 if nose else 1)
    p=Vector(P(s,y,r))
    j=None
    if nose:
        j='fork'
        fork_width=.59*r if ID=='pa28' else .416*r+.018 if DETAIL_GEAR else .46*r
        joint(j,P(s-FORK_TRAIL,0,r),(0,0,1),rad(STEER_ANGLE),'steer','gear')
        for sy in (-1,1):
            tube('Nose fork',[p+Vector((0,sy*fork_width,0)),p+Vector((.037,sy*fork_width,r*1.07)),p+Vector((FORK_TRAIL,0,r*1.71))],.016,'pearl','gear',j)
        piston_top=strut_base+.008 if ID=='c182t' else axis-.10
        barrel_top=axis-(.22 if ID=='c182t' else .07)
        bar('Oleo',p+Vector((FORK_TRAIL,0,1.6*r)),P(s-FORK_TRAIL,0,piston_top),.036 if not CAR else .067,'chrome','gear',j if ID=='c182t' else None)
        bar('Trunnion',P(s-FORK_TRAIL,0,strut_base),P(s-FORK_TRAIL,0,barrel_top),.06 if not CAR else .103,'white','gear')
    else:
        base=Vector(P(s-(.31 if CAR else .15),y*.88 if PA else side*W*.43,a.belly+.11))
        foot=p+Vector((0,-side*r*(.724 if ID=='pa28' else max(.628,.49+.05/r) if DETAIL_GEAR else .456),.0))
        bend=foot.lerp(base,.53)+Vector((0,0,.074))
        if UTILITY:
            base=Vector(P(s+(.15 if CAR else -.215),side*W*.90,floor-.044))
            rows=[]
            for k in range(15):
                t=k/14
                q=base.lerp(foot,t)+Vector((0,side*.142*sin(pi*t),.06*sin(pi*t)))
                chord=(.24 if KOD else .146)*(1-.68*t)
                thick=.092*(1-.63*t)
                rows.append([q+Vector((chord*cos(j*pi/12),side*thick*sin(j*pi/12),.49*thick*sin(j*pi/12))) for j in range(24)])
            loft('Spring leg',rows,'slate' if KOD else 'pearl','gear')
            oval('Leg fillet',base,(.448 if KOD else .324,.215,.121),'slate' if KOD else 'white','gear')
        else:
            bar('Spring leg',base,bend,.052,'pearl','gear')
            bar('Axle leg',bend,foot,.047,'pearl','gear')
        bar('Stub axle',foot,p,min(.144*r,.031) if DETAIL_GEAR else .044,'rim','gear')
        oval('Leg root',base,(.147,.107,.095),'pearl','gear')
    if REFINED and not CAR and (not VEL or EXP) and not K100:
        # U-shaped, hollow wheel spats. Cross sections reduce toward the
        # nose and trailing tip independently. Keep the tyre swept volume.
        rows=[]
        for k in range(37):
            u=-cos(k*pi/36)
            width=.681*(1-.93*abs(u)**3)**.5
            depth=1.526*(1-.968*abs(u)**2.5)**.5
            pant_s=s+r*((2.18 if EXP else 1.86)*u+.29*u*u)
            baseline=.828-.132*u+.206*u*u
            rows.append([P(pant_s,y+r*width*cos(t*pi/24),
                       r*(baseline+depth*sin(t*pi/24)**.61)) for t in range(25)])
        sheet('Wheel pant crown',rows,'slate' if KOD else 'white','gear',j)
        for k in (0,-1):
            edge=[row[k] for row in rows]
            sheet('Spat cheek',[[v,(v[0],y+(v[1]-y)*.96,v[2]-.115*r),
                (v[0],y+(v[1]-y)*.84,v[2]-.206*r)] for v in edge],'slate' if KOD else 'white','gear',j)
            sheet('Spat flash',[[(row[i][0],y+(row[i][1]-y)*1.018,row[i][2]) for i in (k,1 if k==0 else -2)] for row in rows],'pearl' if KOD else color,'gear',j)
        for row in (rows[0],rows[-1]):
            mesh('Spat end',row,[tuple(range(len(row)))],'slate' if KOD else 'white','gear',j)
    elif not CAR and not VEL and ID not in ('c206','kodiak100'):
        # Inverted U fairing with a hollow well.
        rows=[]
        for t in range(25):
            u=pi*t/24
            rows.append([P(s+r*(1.49*cos(u)+.32*cos(u)**2),y+r*.553*v,r*(.85+1.44*sin(u)-.23*cos(u)))
                         for v in (-1,1)])
        sheet('Wheel pant crown',rows,'white','gear',j)
        for k in (0,1):
            sheet('Spat cheek',[[row[k],(row[k][0],row[k][1],r*(.74-.16*cos(t*pi/24)))] for t,row in enumerate(rows)],'white','gear',j)
            tube('Spat flash',[(row[k][0],row[k][1]+(.003 if k else -.003),r*1.11) for row in rows[4:21]],.012,color,'gear',j)
    if DETAIL_GEAR:gear_fittings()
    key='wheel_'+tag
    joint(key,p,(0,1,0),tau*(6 if nose else 5),'wheels','gear',j)
    def turn(name,profile,mat):
        tyre=DETAIL_GEAR and name.startswith("Tyre")
        if DETAIL_GEAR and name=='Bead lip':profile=profile+[profile[0]]
        if tyre:profile=profile+[profile[0]]
        loft(name,[[p+Vector((r*radial*cos(t*pi/24),r*lat,r*radial*sin(t*pi/24))) for t in range(48)] for lat,radial in profile],mat,'gear',key,caps=not tyre and not (DETAIL_GEAR and (name in ('Bead lip','Brake disc') or ID=='pa28' and name in ('Rim','Bearing'))))
    if DETAIL_GEAR:
        if not nose and ID!='pa28':
            turn('Brake disc',[(side*d,w) for d,w in [(-.456,.211),(-.476,.211),(-.476,.40),(-.456,.40),(-.456,.211)]],'rim')
        turn('Tyre '+tag,[(-.33,.47),(-.347,.68),(-.318,.829),(-.24,.94),(-.156,.993),(-.09,1),(-.08,.976),(-.06,.976),(-.053,1),(.053,1),(.06,.976),(.08,.976),(.09,1),(.156,.993),(.24,.94),(.318,.829),(.347,.68),(.33,.47)],'rubber')
        for v in (-1,1):
            turn('Bead lip',[(v*.349,.48),(v*.372,.49),(v*.377,.439)],'chrome')
            turn('Bearing cap',[(v*.395,.166),(v*.405,.12)],'red' if VEL else 'pearl')
            for n in range(5):
                t=(n+.5)*tau/5
                q=p+Vector((.319*r*cos(t),v*.377*r,.319*r*sin(t)))
                bar('Rim relief',q,q+Vector((0,v*.003,0)),.071*r,'rim','gear',key)
    else:turn('Tyre '+tag,[(-.33,.47),(-.34,.76),(-.24,.94),(-.117,1),(.117,1),(.24,.94),(.34,.76),(.33,.47)],'rubber')
    turn('Rim',[(-.36,.44),(-.326,.53),(.326,.53),(.36,.44)],'pearl')
    turn('Bearing',[(-.394,.214),(.394,.214)],'rim')
    for v in (1,-1):
        for t in range(5):
            q=p+Vector((.35*r*cos(t*tau/5),v*.364*r,.35*r*sin(t*tau/5)))
            bar('Hub stud',q,q+Vector((0,v*.008,0)),r*.048,'ink','gear',key)

# Demonstration uses the same linked and differential travels as the web rig.
def demo():
    def wave(t,begin,duration,bipolar=False):
        v=(t-begin)/duration
        return sin(v*pi*(2 if bipolar else 1)) if 0<v<1 else 0
    for name,r in d.RIG.items():
        ob=r['object'];ch=r['channel']
        base=ob.location.copy()
        ob.animation_data_clear()
        ob['control']=ch or 'engine-speed'
        for frame in range(1,242,2):
            t=frame-1
            if 'rpm' in r:
                value=min(122,t)*r['rpm']*tau/(60*24)
            else:
                v=wave(t,0,90,True) if ch in ('elevators','ailerons','rudder','trim','steer') else wave(t,12,94) if ch=='flaps' else min(1,t/54) if ch=='wheels' else wave(t,74,42) if ch=='pitch' else wave(t,124,40) if ch=='reverse' else wave(t,171,68)
                if PEDAL_LINK and ch=='steer':v=-v
                if 'motion' in r and ch=='elevators':
                    v=v if v>=0 else -v*r['motion'][0][1]
                elif 'motion' in r and ch!='trim':
                    v=max(0,((-v if name.endswith('L') else v)-.25)/.75)
                value=r['angle']*v
                if name in TRAVEL:
                    ob.location=base+TRAVEL[name]*v
                    ob.keyframe_insert('location',frame=frame)
            ob.rotation_axis_angle=(value,*r['axis'])
            ob.keyframe_insert('rotation_axis_angle',frame=frame)
    return 241
labels=dict(flaps=('襟翼','Flaps','フラップ'),ailerons=('副翼與滾轉擾流板','Ailerons & roll spoilers','補助翼・ロールスポイラー') if CAR else ('副翼','Ailerons','補助翼'),
            elevators=('全動平尾','Stabilator','全遊動式水平尾翼') if PA or TECNAM else ('升降舵','Elevators','昇降舵'),
            trim=('反伺服配平片','Anti-servo trim tab','アンチサーボタブ'),rudder=('方向舵','Rudder','方向舵'),
            steer=('前輪自由偏轉','Caster angle','前輪の首振り') if DIA or SR or ID in ('rv10','rv14') else ('前輪轉向','Nose steering','前輪操向'),
            wheels=('機輪旋轉','Wheel rotation','車輪の回転'),pitch=('槳距','Blade pitch','プロペラピッチ'),
            reverse=('螺旋槳反推','Reverse pitch','逆ピッチ'),
            engine_access=('引擎檢查蓋','Inspection hatch','点検ハッチ'),
            cabin_doors=('座艙罩','Canopy','キャノピー') if DIA or ID in ('rv14','sling2','pmentor') else ('客艙門','Cabin door','乗降口'),
            service_door=('後座艙門','Rear door','後部ドア'),crew_door=('駕駛艙門','Crew doors','操縦席ドア'),
            cargo_fwd=('機腹行李艙','Belly lockers','床下収納扉'),
            cargo_aft=('貨艙門','Cargo doors','貨物扉') if CAR or KOD or ID=='c206' else ('行李艙門','Baggage hatch','手荷物扉'))
if EXP:
    labels.update(spoilers=('翼面減速板','Air brakes','エアブレーキ'),flaps=('襟副翼下偏','Flaperon droop','フラッペロン下げ'),ailerons=('襟副翼滾轉','Flaperon roll','フラッペロン操舵'))
if ID=='velise':
    labels.update(flaps=('襟副翼下偏','Flaperon droop','フラッペロン下げ'),ailerons=('襟副翼滾轉','Flaperon roll','フラッペロン操舵'),
                  engine_access=('馬達檢查蓋','Motor inspection cover','モーター点検口'))
if DETAIL_GEAR:
    deg=f'±{STEER_ANGLE:g}°'
    if ID=='c182t':
        labels['steer']=('腳蹬轉向 · 行程示意','Pedal steering · illustrative travel','ペダル操向・動作例')
    elif ID in PEDAL_LIMITS:
        pedal=PEDAL_LIMITS[ID][0]
        labels['steer']=(f'腳舵 ±{pedal}° · 含差動煞車 {deg}',f'Pedals ±{pedal}° · with brakes {deg}',f'ペダル ±{pedal}° · 差動ブレーキ併用 {deg}')
    elif ID=='da40':
        labels['steer']=('前輪自由偏轉 · 地面移動 ±30°','Caster · ground handling ±30°','前輪の首振り · 地上移動 ±30°')
    elif ID=='kodiak900':
        labels['steer']=('前輪腳舵 ±17° · 超出後自由偏轉','Pedals ±17° · free caster beyond','前輪ペダル ±17° · 以遠は自由旋回')
    elif ID in ('rv10','rv14','slingtsi','velise'):
        ref=('單主輪樞轉','Inner wheel pivot','片輪旋回') if not PEDAL_LINK else ('腳舵轉向 · 半翼展半徑','Pedals · half-span radius','ペダル · 半翼幅半径')
        labels['steer']=tuple(f'{title} ±{STEER_ANGLE:.1f}° ({demo})' for title,demo in zip(ref,('示意','demo','参考')))
    else:
        labels['steer']=tuple(f'{a} {deg}' for a in labels['steer'])
controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','trim','rudder','steer') else 0) for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
anchors=dict(engine=P(lip,0,axis),wing=surfpos(1,B*.51,.73,1),wingtip=surfpos(1,B-.11,.24,1),fuselage=P(E-.28,W,belt),
 cockpit=P(S+.28,W,belt+.27),windshield=P((F+S)/2,0,(roof+belt)/2),gear=P(a.main,a.track/2,a.tyre),
 vstab=P((u0+u1)/2-.16,0,(zf+zt)/2),hstab=P(root,w*.65,z))
if EXP or SL2 or K100:
    from airframe_parts import prepare_skin
    prepare_skin()
else:
    d.recalc_normals()
meta=dict(wheelRadius=a.tyre*c.SCALE,wheelCycleTurns=5,fixedGear=True,takeoffFlaps=(9/19 if VEL else .625 if KOD else .33 if HIGH else 0 if PA else .36),
          propellerBlades=a.blades,flapDoorLock=ID=='c206',betaProp=CAR or KOD,
          rollSpoilers=CAR,flaperons=VEL)
if PEDAL_LINK:meta['pedalSteering']=True
for name,delta in TRAVEL.items():d.RIG[name]['travel']=delta
if DETAIL_GEAR:
    for ob in d.OBJECTS:ob['modelLabel']=True
lo,hi=d.export_model(ID,ID,'SKY ARCHIVE / '+a.variant,controls,anchors,demo,takeoff=meta)
assert max(abs(hi[0]-lo[0]-L),abs(hi[1]-lo[1]-2*B),abs(hi[2]-H),abs(lo[2]))<.041,(lo,hi)
