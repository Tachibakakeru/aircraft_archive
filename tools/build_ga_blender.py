"""Sky Archive single-engine GA. blender -b -P tools/build_ga_blender.py -- c172
Metric lofts in nose stations. Drawing fits, not maintenance dimensions.
"""
import sys
from pathlib import Path
from math import sin, cos, pi, tau, radians as rad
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
 'c208':Airframe(11.45,15.88,4.52,.845,1.03,3.04,2.20,3.17,7.46,1.15,4.51,3.55,.34,1.63,1.34,3,3.23,2.18,.69,6.20,1.99,8.32,'slate','208 Caravan 675'),
 'c208b':Airframe(12.67,15.88,4.71,.845,1.03,3.04,2.20,3.17,8.68,1.15,5.12,3.55,.34,1.63,1.34,4,3.84,2.18,.69,6.20,2.02,9.54,'red','208B Grand Caravan EX'),
 'archerlx':Airframe(7.30,10.8,2.20,.579,.64,1.98,1.50,2.08,3.92,.92,2.93,3.05,.201,1.15,.965,2,1.99,1.64,.63,3.81,1.02,5.34,'navy','PA-28-181 Archer LX'),
 'archerdx':Airframe(7.30,10.8,2.20,.579,.64,1.98,1.51,2.08,3.92,.95,2.93,3.05,.201,1.15,.935,3,1.99,1.64,.63,3.81,1.02,5.34,'blue','PA-28-181 Archer DX'),
 'da20':Airframe(7.24,10.89,2.16,.568,.694,1.88,1.35,2.20,3.16,.914,2.40,1.90,.175,1.11,.75,2,1.93,1.25,.53,2.91,2.105,5.83,'red','DA20-C1'),
 'da40':Airframe(8.06,11.63,1.97,.628,.676,1.90,1.45,2.31,4.00,1.16,2.80,2.88,.192,1.16,.95,3,2.21,1.34,.48,3.21,1.92,6.37,'green','DA40 NG')
}
ID=sys.argv[-1]
a=TYPES[ID]
L,B,H,W=a.length,a.span/2,a.height,a.radius
CAR=ID in ('c208','c208b')
DIA=ID.startswith('da')
PA=ID.startswith('archer')
HIGH=ID.startswith('c')
TURBO=ID in ('c206','c182t','archerdx','da40')
PROP_FIXED=ID in ('c172','archerlx','da20')
F,S,E=a.firewall,a.screen_end,a.cabin_end
floor=a.belly+(.22 if CAR else .269 if PA else .145)
roof=a.cabin_top
belt=floor+(.85 if CAR else .64 if HIGH else .50)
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
hub=.39 if CAR else .28 if DIA else .32
rot=c.rotor('propeller',P(hub,0,axis),-139)
d.revolve('Spinner',P(0,0,axis),[(hub*s,hub*r) for s,r in ((0,.025),(.08,.15),(.27,.287),(.56,.40),(1,.453),(1.31,.45))],
          'chrome' if CAR else 'white','engine',rot,48,True)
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
        if CAR:
            parent='beta_'+str(b)
            joint(parent,pivot,radial,rad(-33),'reverse','engine',rot)
            bar('Pitch sleeve',pivot+radial*.165,pivot+radial*.241,.067,'chrome','engine',parent)
        joint(j,pivot,radial,rad(53 if CAR else 28),'pitch','engine',parent)
    def section(r,chord,twist):
        v=pivot+radial*(a.prop*r)-tangent*(a.prop*.035*r**3)
        m=Matrix.Rotation(rad(twist),3,radial)
        return [v+m@(tangent*cos(t*pi/8)+Vector((.16*sin(t*pi/8),0,0)))*(chord*a.prop/2) for t in range(16)]
    rows=[section(*k) for k in ((.093,.078,44),(.21,.146,39),(.4,.159,27),(.76,.116,14),(.926,.09,11),(.966,.085,10),(1,.065,9))]
    loft('Twisted blade',rows[:5],'ink','engine',j)
    loft('Blade marking',rows[4:6],'light','engine',j)
    loft('Blade tip',rows[5:],color,'engine',j)

# Cowling cross sections. A service lid replaces a patch of skin.
lip=hub+.214 if CAR else hub+.183
under=axis-(.41 if CAR else .38)
upper=belt+.065
def engine_ring(s):
    u=(s-lip)/(F-lip)
    return ring(s,0,(under*(1-u)+a.belly*u+axis*(1-u)+.24*(1-u)+upper*u)/2,
                W*(.74+.26*u**.56),((axis+.24-under)*(1-u)+(upper-a.belly)*u)/2,.73)
cs=[lip,lip+.08,lip+.17,F-.19,F-.07,F]
rows=[engine_ring(s) for s in cs]
joint('oil_access',rows[2][6],Vector(rows[3][6])-Vector(rows[2][6]),rad(-64),'engine_access','engine')
for k,(u,v) in enumerate(zip(rows,rows[1:])):
    for lo,hi in [(0,2),(2,6),(6,32)]:
        lid=k==2 and lo==2
        sheet('Oil inspection lid' if lid else 'Cowl',[ (q+[q[0]])[lo:hi+1] for q in (u,v)],'pearl' if lid else 'white','engine','oil_access' if lid else None)
mesh('Front plate',rows[0],[tuple(range(32))],'white','engine')
bar('Prop shaft',P(hub,0,axis),P(lip+.05,0,axis),.068,'rim','engine',rot)
for sign,tag in SIDES:
    if not CAR:
        oval('Intake bezel',P(lip,sign*W*.46,axis+.01),(.046,W*.241,.099),'rim','engine')
        oval('Cooling inlet',P(lip-.018,sign*W*.46,axis+.01),(.042,W*.21,.077),'ink','engine')
    # Caravan exhaust exits the right cowl.
    if TURBO or sign==-1:
        s=F-.34 if not CAR else lip+.69
        p=P(s,sign*W*.64,under+.075)
        q=P(s+.16,sign*W*1.01,under-.12)
        bar('Exhaust',p,q,.135 if CAR else .046,'rim','engine')
        bar('Exhaust opening',q,Vector(q)+(Vector(q)-Vector(p))*.04,.123 if CAR else .035,'ink','engine')
if CAR or TURBO or PA:
    oval('Lower air scoop',P(lip+.225,0,under+.035),(.24,W*.45,.139),'white','engine')
    oval('Induction opening',P(lip+.039,0,under+.025),(.077,W*.365,.087),'ink','engine')
for s in [F-.07,F-.026]:
    ringpts=engine_ring(s)
    tube('Firewall seam',ringpts+[ringpts[0]],.004,'rim','engine')

# Cabin keel, matching bulkheads and aft loft. The glazed roof and doors
# occupy actual openings: no continuous opaque tube behind the cabin.
sill=belt if DIA else floor
def lower(s):
    return [P(s,W*cos(i*pi/16),sill-(sill-a.belly)*sin(i*pi/16)**.61) for i in range(17)]
def arch(s,z,w=W):
    k=.72 if DIA else .30
    return [P(s,-w*cos(i*pi/16),sill+(z-sill)*sin(i*pi/16)**k) for i in range(17)]
def hoop(s,z):
    return lower(s)[:-1]+arch(s,z)[:-1]
sheet('Keel',[lower(s) for s in (F,E)],'white','fuselage')
def match_ring(row):return [row[0]]+row[:0:-1]
loft('Fire seal',[match_ring(rows[-1]),hoop(F,upper)],'pearl','fuselage')
aftroof=belt+.18 if DIA else roof-.15 if CAR else belt+.24
finish=a.tail_z if not DIA else 1.14 if ID=='da40' else 1.02
# Keep the final tail point inside the fin and tailplane silhouette.
ceiling=roof-.084
def roofrow(s):
    return [P(s,W*cos(i*pi/24),ceiling+.084*sin(i*pi/24)) for i in range(25)]
def tail_ring(t):
    s=E+t*(L-(.832 if HIGH and not CAR else .23)-E)
    u=.5*(a.belly+aftroof)
    if DIA:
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
if DIA:
    tailrows=[match_ring(hoop(E,aftroof))]
else:
    post=[P(E,W,sill+(ceiling-sill)*i/4) for i in range(4)]
    frame=post+roofrow(E)[::3]+[(x,-y,z) for x,y,z in reversed(post)]
    tailrows=[frame+lower(E)[-2:0:-1]]
    # Ease the square shoulders into the narrower oval aft section.
    for m in range(1,4):
        row=tail_ring(m/18)
        tailrows.append([(x,b+(y-b)*m/4,c0+(z-c0)*m/4)
                         for (x,y,z),(_,b,c0) in zip(row,tailrows[0])])
tailrows+=[tail_ring(t/18) for t in range(len(tailrows),19)]
tailrows.append(ring(L-(.69 if HIGH and not CAR else .08),0,finish,.036,.04))
loft('Tail fairing',tailrows,'white','fuselage')
bar('Floor spar',P(F,0,sill),P(E,0,sill),.015,'rim')
box('Cabin floor',P((F+E)/2,0,sill-.014),(E-F,W*1.89,.028),'seat','cockpit')
# Diamond fuselage cross section reaches the window rail, so lower
# its floor and seating before the canopy is fitted.
if DIA:
    for ob in d.OBJECTS[-2:]:
        for v in ob.data.vertices:v.co.z-=.32;v.co.y*=.8
    floor=sill-.295
for sign,tag in SIDES:
    for offset,width,mat in ([(0,.069,color),(.093,.017,'gold')] if DIA else [(.115,.098,color),(.242,.022,'gold')]):
        stripe=[]
        for r in tailrows:
            pt=Vector(r[0 if sign==1 else 16])
            pt.y+=.008*sign
            pt.z+=offset*(pt.y/W)*sign
            stripe.append([pt,pt+Vector((0,0,width*abs(pt.y/W)))])
        sheet('Tail pinstripe',stripe,mat,'fuselage')
    seat_rows=1 if ID=='da20' else 5 if ID=='c208b' else 4 if CAR else 3 if ID=='c206' else 2
    for n in range(seat_rows):
        s=S+.37+(.86 if CAR else .75)*n
        if s+.20>E:continue
        y=sign*W*.45
        box('Seat cushion',P(s,y,floor+.13),(.38,.355,.115),'seat','cockpit')
        box('Seat back',P(s+.175,y,floor+.32),(.093,.355,.408),'seat','cockpit')
        oval('Headrest',P(s+.186,y,floor+.564),(.064,.14,.084),'seat','cockpit')
box('Instrument console',P(F+.22,0,belt-.119),(.28,1.59*W,.213),'ink','cockpit')
for y in (-.24,.24):
    box('Flight display',P(F+.365,y,belt-.115),(.012,.209,.138),'glass','cockpit')
    for z in (-.04,.035):box('Display tape',P(F+.374,y,belt-.115+z),(.003,.17,.009),'blue','cockpit')
if DIA:
    kat=ID=='da20'
    cut=E if kat else 2.94
    joint('canopy',P(cut if kat else F+.08,0,sill if kat else upper+.056),(0,1,0),rad(-36 if kat else 45),'cabin_doors','cockpit')
    def dome(s):
        t=(s-F)/(E-F)
        return arch(s,belt+.065+(roof-belt-.065)*sin(pi*t)**.78+.115*t)
    for start,end,j,part in [(F,S,'canopy','windshield'),(S,cut,'canopy','cockpit')]+([] if kat else [(cut,E,None,'fuselage')]):
        strips=[dome(start+.012+(end-start-.024)*i/14) for i in range(15)]
        for h in range(3):
            # DA40 boarding hatch is on the left under the roof spine.
            k=j
            if not j and h==2:
                k='rear_hatch'
                joint(k,P(cut,.133,roof+.022),(-1,0,0),rad(-53),'service_door',part)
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
        f=t**.84
        return [P(s,W*cos(i*pi/24), (1-f)*(belt+(upper-belt)*sin(i*pi/24)**.53)
                  +f*(ceiling+.084*sin(i*pi/24))) for i in range(25)]
    strips=[hood(F+(S-F)*i/14) for i in range(15)]
    sheet('Windscreen',strips,'glass','windshield')
    if PA or CAR:tube('Center mullion',[r[12] for r in strips],.021,'white','windshield')
    for row in (strips[0],strips[-1]):tube('Windshield seal',row,.021,'rim','windshield')
    sheet('Crown',[roofrow(S),roofrow(E)],'white','cockpit')
    if not CAR and ID!='c206':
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
                h=min(ceiling-.061,belt+(.46 if CAR else .487))
                if lo>belt:continue
                def pane(m):
                    r=min(.092,span*.115)
                    pts=[]
                    for ux,uz,t in ((1,1,0),(0,1,90),(0,0,180),(1,0,270)):
                        for n in range(5):
                            angle=rad(t+n*22.5)
                            ds=.056+m+r+ux*(span-.112-2*r-2*m)+r*cos(angle)
                            z=belt+m+r+uz*(h-belt-2*r-2*m)+r*sin(angle)
                            if s1==E and not CAR and ID!='c206':ds-=((z-belt)/(h-belt))*.18*(ds/span)**2
                            pts.append(P(x+ds,side*(W+.015+m*.5),z))
                    return pts
                hatch('Cabin gasket',pane(0),'ink',part,j)
                hatch('Side window',pane(.022),'glass',part,j)
        hasdoor=side<0 if PA else (side>0 or ID!='c206')
        end=S+(.79 if CAR else .824 if PA else .885)
        j=None
        if hasdoor:
            j='entry_'+tag
            joint(j,P(S,side*(W+.019),belt),(0,0,1),-side*rad(59 if HIGH else 67),'crew_door' if CAR else 'cabin_doors','cockpit')
        bay(S,end,j,1,'cockpit')
        if CAR:
            cut=E-1.23
            bay(end,cut,None,4 if ID=='c208b' else 3)
            ch='cargo_aft' if side>0 else 'cabin_doors'
            mid=belt-.19
            joint('upper_'+tag,P(cut,W*side,ceiling),(1,0,0),side*rad(99),ch,'fuselage')
            joint('lower_'+tag,P(cut,W*side,sill),(1,0,0),-side*rad(124),ch,'fuselage')
            bay(cut,E,'upper_'+tag,1,lo=mid)
            bay(cut,E,'lower_'+tag,0,hi=mid)
            if side<0:
                for n in range(3):box('Airstair',P(cut+.6,-W+.072,sill+.116+.21*n),(.84,.124,.038),'rim','fuselage','lower_R')
        elif ID=='c206':
            mid=(end+E)*.5
            for idx,(p,q) in enumerate([(end,mid),(mid,E)]):
                j=None
                if side<0:
                    j='cargo_'+str(idx)
                    joint(j,P(p if not idx else q,-W-.016,belt),(0,0,1),rad(-68 if idx else 64),'cargo_aft','fuselage')
                bay(p,q,j)
        else:
            cargo=side==(-1 if PA else 1)
            bay(end,E,None,2 if PA else 1,lo=belt-.05 if cargo else sill)
            if cargo:
                joint('baggage',P(E-.64,side*W,belt-.05),(1,0,0),side*rad(72),'cargo_aft','fuselage')
                bay(end,E-.64,None,0,hi=belt-.05)
                bay(E-.64,E,'baggage',0,hi=belt-.05)
    if not PA:
        for i in (0,.41):
            bar('VHF antenna',P(S+.26+i,0,roof),P(S+.327+i,0,roof+.129),.012,'white','fuselage')

# Segmented wing boxes. At each flap, aileron or spoiler the matching
# portion of the fixed airfoil is omitted, including the upper skin.
Y0=0 if HIGH else W*.68
rootz=roof+.015 if HIGH else a.belly+.088
slope=(.023 if HIGH else .068 if PA else .081)
kink=B*(.39 if not DIA else .24)
def station(y):
    t=max(0,(y-kink)/(B-kink))
    chord=a.chord*(1-(1-a.taper)*t)
    lead=a.leading+(a.chord-chord)*(.35 if CAR else .56 if DIA else .61)
    return lead,chord,rootz+slope*max(0,y-Y0)
def surfpos(side,y,t,face):
    lead,chord,z=station(y)
    dz=(.004+.058*sin(pi*t**.72)**.78)*chord
    return P(lead+t*chord,side*y,z+dz*face+.025*chord*sin(pi*t)-.024*chord*t)
def wing_panel(name,side,y0,y1,t0,t1,j=None,cut=False,part='wing',mat='white'):
    def section(y):
        def surf(t,f):
            return surfpos(side,y,t,-.64 if cut and f==1 else .71 if name=='Roll spoiler' and f==-1 else f)
        steps=[t0+(t1-t0)*(.5-.5*cos(pi*i/17)) for i in range(18)]
        return [surf(t,1) for t in steps]+[surf(t,-1) for t in reversed(steps)]
    loft(name,[section(y) for y in [y0]+([kink] if y0<kink<y1 else [])+[y1]],mat,part,j)
def bind(n,p,q,ang,ch,part='wing',**kw):
    joint(n,p,Vector(q)-Vector(p),rad(ang),ch,part,**kw)
def flapmax():
    return 40 if PA or ID=='c206' else 45 if ID=='da20' else 42 if ID=='da40' else 30
for side,tag in SIDES:
    start=W+(.13 if HIGH else .085)
    cap=B-(.28 if DIA else .182)
    split=B*(.685 if CAR else .635 if DIA else .596)
    f=.715 if CAR else .735
    wing_panel('Wing root',side,Y0,start,0,1)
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
    wing_panel('Trailing flap',side,start+.016,split-.026,f,1,j)
    for pos in ((.13,.48,.89) if CAR else (.15,.86)):
        y=start+(split-start)*pos
        p=Vector(surfpos(side,y,f,-.9))
        q=Vector(surfpos(side,y,.598,-1))
        u=Vector(surfpos(side,y,.86,-1))
        # Articulated brackets below the hinge; end clear of the moving skin.
        bar('Fixed flap bracket',q,p+Vector((.04,0,-.067)),.016,'rim','wing')
        bar('Moving flap bracket',p+Vector((-.033,0,-.059)),u,.014,'chrome','wing',j)
        bar('Hinge pin',p+Vector((0,-.036,-.06)),p+Vector((0,.036,-.06)),.015,'rim','wing')
        if CAR:
            oval('Track nose',p+Vector((.203,0,-.107)),(.128,.047,.052),'pearl','wing')
            oval('Track tail',p+Vector((-.176,0,-.105)),(.151,.044,.044),'pearl','wing',j)
    wing_panel('Outboard box',side,split,cap,0,.737)
    j='aileron_'+tag
    bind(j,surfpos(side,split,.764,0),surfpos(side,cap,.764,0),-21,'ailerons')
    wing_panel('Aileron',side,split+.018,cap-.009,.758,1,j)
    wing_panel('Tip cap',side,cap,B,0,1,part='wingtip',mat=color)
    tip=Vector(surfpos(side,B-.037,.14,0))
    oval('Position lamp',tip,(.067,.034,.032),'red' if side>0 else 'green','wingtip')
    if DIA:
        lead,ch,z=station(B)
        h=.39 if ID=='da40' else .116
        extrude('Upturned tip',[P(lead+ch*t,(B-.025)*side,z+r*h) for t,r in [(0,0),(.42,1),(.60,1),(.99,0)]],
                (0,.041,0),color,'wingtip')
    if HIGH:
        bot=Vector(P(S-.126 if not CAR else a.main-.11,side*(W-.042),floor-.019))
        y=B*(.546 if CAR else .503)
        top=Vector(surfpos(side,y,.33 if CAR else .095,-.75))
        bar('Lift strut',bot,top,.052 if CAR else .036,'white','wing')
        for loc in (bot,top):oval('Strut shoe',loc,(.114,.073,.068),'pearl','wing')
        if CAR:
            q=bot.lerp(top,.62)
            bar('Jury strut',q,surfpos(side,abs(q.y),.41,-1),.024,'white','wing')
    if side==1:
        lead,_,z=station(B*.7)
        bar('Pitot',P(lead+.136,B*.7,z-.16),P(lead+.136,B*.7,z),.013,'chrome','wing')
        bar('Pitot head',P(lead-.082,B*.7,z-.16),P(lead+.14,B*.7,z-.16),.013,'chrome','wing')
    lamp=Vector(surfpos(side,B*.71,.006,.083))
    oval('Landing light',lamp,(.035,.112,.038),'light','wing')

# Fixed fin, separate rudder. Piper stabilator pivots as a whole and
# carries the anti-servo tab. Diamond tailplane rides above the rudder.
zt=H-(.098 if DIA else .026)
zf=finish-.07
u=L-(.64 if CAR else .35 if DIA else .37)
v=L-(1.12 if CAR else 1.45 if HIGH else .537)
def foil(name,rows,mat,part,j=None,vertical=False):
    def cross(s,y,z,chord,r):
        return [P(s+chord*(1-cos(t*pi/15))/2,y+(r*sin(t*pi/15) if vertical else 0),
                  z+(0 if vertical else r*sin(t*pi/15))) for t in range(30)]
    loft(name,[cross(*row) for row in rows],mat,part,j)
foil('Dorsal fin',[(a.fin,0,zf,v-a.fin-.032,.091),((a.fin+v)*.5,0,zf+.26*(zt-zf),.5*(v-a.fin)+.26*(u-v)-.032,.09),
                   (u-(.82 if CAR else .614 if HIGH else .45),0,zt,.79 if CAR else .57 if HIGH else .42,.046)],color,'vstab',vertical=True)
# Trim the hinge line at the tailplane without changing its sweep.
r0=zf+(.27 if not DIA else 0)
r1=zt-(.16 if DIA else 0)
u0=v+(u-v)*(r0-zf)/(zt-zf)
u1=v+(u-v)*(r1-zf)/(zt-zf)
bind('rudder',P(u0,0,r0),P(u1,0,r1),26,'rudder','vstab')
foil('Rudder',[(u0,0,r0,.52 if HIGH else .485,.061),(u1,0,r1,L-u1,.042)],'white','vstab','rudder',True)
oval('Tail beacon',P(u-.143,0,zt),(.053,.032,.025),'red','vstab')
for side,tag in SIDES:
    w=a.tail_width*.5
    root=L-(1.22 if CAR else .595 if DIA else .565 if PA else 1.19)
    end=L-(.98 if CAR else .88 if HIGH else .384)
    rch=.077 if CAR else .049
    z=a.tail_z
    endz=z+(.022 if not DIA else -.01)
    if PA:
        j='stabilator_'+tag
        joint(j,P(root-.30,0,z),(0,1,0),rad(15),'elevators','hstab')
        foil('Stabilator',[(root-.73,side*.315,z,1.021,rch),(root-.73,side*w,z,1.021,.038)],'white','hstab',j)
        tab='antiservo_'+tag
        joint(tab,P(root+.31,0,z),(0,1,0),rad(12),'trim','hstab',j)
        foil('Anti-servo tab',[(root+.31,side*.315,z,.161,.017),(root+.31,side*w,z,.161,.014)],color,'hstab',tab)
    else:
        y0=.349 if CAR else .245 if DIA else .13
        foil('Stabilizer',[(root-(1.24 if CAR else .74),0,z,1.19 if CAR else .71,rch),(end-(.82 if CAR else .51),side*w,endz,.77 if CAR else .48,.035)],'white','hstab')
        j='elevator_'+tag
        bind(j,P(root,0,z),P(end,side*w,endz),side*24,'elevators','hstab')
        foil('Elevator',[(root+(end-root)*y0/w,side*y0,z,.534 if HIGH else L-root-.13,.038),(end,side*w,endz,.323 if HIGH else L-end-.064,.024)],'pearl','hstab',j)

# Fixed undercarriage. The fork swivels, the spat follows it and the
# wheel spins inside. No retract, no well doors and no truck pitch.
for side,tag in (*SIDES,(0,'N')):
    nose=side==0
    s=a.front if nose else a.main
    y=side*a.track/2
    r=a.tyre*(5/6 if nose else 1)
    p=Vector(P(s,y,r))
    j=None
    if nose:
        j='fork'
        joint(j,P(s-.077,0,r),(0,0,1),rad(24),'steer','gear')
        for sy in (-1,1):
            tube('Nose fork',[p+Vector((0,sy*.46*r,0)),p+Vector((.037,sy*.46*r,r*1.07)),p+Vector((.077,0,r*1.71))],.016,'pearl','gear',j)
        bar('Oleo',p+Vector((.077,0,1.6*r)),P(s-.077,0,axis-.10),.036 if not CAR else .067,'chrome','gear')
        bar('Trunnion',P(s-.077,0,axis-.48),P(s-.077,0,axis-.07),.06 if not CAR else .103,'white','gear')
    else:
        base=Vector(P(s-(.31 if CAR else .15),y*.88 if PA else side*W*.43,a.belly+.11))
        foot=p+Vector((0,-side*r*.456,.0))
        bend=foot.lerp(base,.53)+Vector((0,0,.074))
        bar('Spring leg',base,bend,.084 if CAR else .052,'pearl','gear')
        bar('Axle leg',bend,foot,.073 if CAR else .047,'pearl','gear')
        bar('Stub axle',foot,p,.044,'rim','gear')
        oval('Leg root',base,(.147,.107,.095),'pearl','gear')
    if not CAR and ID!='c206':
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
    key='wheel_'+tag
    joint(key,p,(0,1,0),tau*(6 if nose else 5),'wheels','gear',j)
    def turn(name,profile,mat):
        loft(name,[[p+Vector((r*radial*cos(t*pi/24),r*lat,r*radial*sin(t*pi/24))) for t in range(48)] for lat,radial in profile],mat,'gear',key)
    turn('Tyre '+tag,[(-.33,.47),(-.34,.76),(-.24,.94),(-.117,1),(.117,1),(.24,.94),(.34,.76),(.33,.47)],'rubber')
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
        ob.animation_data_clear()
        ob['control']=ch or 'engine-speed'
        for frame in range(1,242,2):
            t=frame-1
            if 'rpm' in r:
                value=min(122,t)*r['rpm']*tau/(60*24)
            else:
                v=wave(t,0,90,True) if ch in ('elevators','ailerons','rudder','trim','steer') else wave(t,12,94) if ch=='flaps' else min(1,t/54) if ch=='wheels' else wave(t,74,42) if ch=='pitch' else wave(t,124,40) if ch=='reverse' else wave(t,171,68)
                if 'motion' in r:
                    v=max(0,((-v if name.endswith('L') else v)-.25)/.75)
                value=r['angle']*v
            ob.rotation_axis_angle=(value,*r['axis'])
            ob.keyframe_insert('rotation_axis_angle',frame=frame)
    return 241
labels=dict(flaps=('襟翼','Flaps','フラップ'),ailerons=('副翼與滾轉擾流板','Ailerons & roll spoilers','補助翼・ロールスポイラー') if CAR else ('副翼','Ailerons','補助翼'),
            elevators=('全動平尾','Stabilator','全遊動式水平尾翼') if PA else ('升降舵','Elevators','昇降舵'),
            trim=('反伺服配平片','Anti-servo trim tab','アンチサーボタブ'),rudder=('方向舵','Rudder','方向舵'),
            steer=('前輪自由偏轉','Caster angle','前輪の首振り') if DIA else ('前輪轉向','Nose steering','前輪操向'),
            wheels=('機輪旋轉','Wheel rotation','車輪の回転'),pitch=('槳距','Blade pitch','プロペラピッチ'),
            reverse=('螺旋槳反推','Reverse pitch','逆ピッチ'),
            engine_access=('引擎檢查蓋','Inspection hatch','点検ハッチ'),
            cabin_doors=('座艙罩','Canopy','キャノピー') if DIA else ('客艙門','Cabin door','乗降口'),
            service_door=('後座艙門','Rear door','後部ドア'),crew_door=('駕駛艙門','Crew doors','操縦席ドア'),
            cargo_aft=('貨艙門','Cargo doors','貨物扉') if CAR or ID=='c206' else ('行李艙門','Baggage hatch','手荷物扉'))
controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','trim','rudder','steer') else 0) for k,v in labels.items() if any(r['channel']==k for r in d.RIG.values())]
anchors=dict(engine=P(lip,0,axis),wing=surfpos(1,B*.51,.73,1),wingtip=surfpos(1,B-.11,.24,1),fuselage=P(E-.28,W,belt),
 cockpit=P(S+.28,W,belt+.27),windshield=P((F+S)/2,0,(roof+belt)/2),gear=P(a.main,a.track/2,a.tyre),
 vstab=P((u0+u1)/2-.16,0,(zf+zt)/2),hstab=P(root,w*.65,z))
d.recalc_normals()
meta=dict(wheelRadius=a.tyre*c.SCALE,wheelCycleTurns=5,fixedGear=True,takeoffFlaps=(.33 if HIGH else 0 if PA else .36),
          propellerBlades=a.blades,flapDoorLock=ID=='c206',betaProp=CAR)
lo,hi=d.export_model(ID,ID,'SKY ARCHIVE / '+a.variant,controls,anchors,demo,takeoff=meta)
assert max(abs(hi[0]-lo[0]-L),abs(hi[1]-lo[1]-2*B),abs(hi[2]-H),abs(lo[2]))<.041,(lo,hi)
