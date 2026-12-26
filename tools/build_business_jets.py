"""Parametric business aircraft. Build with Blender -b -P tools/build_business_jets.py -- g700.
Manufacturer dimensions in metres. Shared mechanical templates use local jig
coordinates, converted (meshes, pivots and translations together) before export.
"""
import sys
from pathlib import Path
from math import sin,cos,pi,tau
import bpy
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_widebody_c909 as rig
from build_widebody_c909 import air,c,d,panels,jets,rad,UP,DOWN,SIDES

# Overall length, span, height, fuselage scale, root station ratio, LE slope,
# windows per side, engine, nominal fan diameter, axial scaling, display vanes.
SPECS={
    'g400':(26.29,26.31,7.72,.77,.51,.69,5,'PW812GA',1.17,.705,20),
    'g800':(30.40,31.39,7.78,.79,.52,.73,8,'Pearl 700',1.30,.79,24),
    'cl3500':(20.90,21.00,6.10,.660,.47,.59,6,'HTF7350',.998,.613,22),
    'global8000':(33.80,31.70,8.20,.804,.522,.68,14,'Passport',1.32,.815,18),
    'g500':(27.79,26.31,7.77,.77,.526,.69,7,'PW814GA',1.27,.75,20),
    'g600':(29.29,28.70,7.70,.77,.527,.69,7,'PW815GA',1.32,.78,20),
    'g700':(33.48,31.39,7.75,.79,.517,.73,10,'Pearl 700',1.30,.79,24),
    'global5500':(29.50,28.70,7.80,.795,.524,.65,11,'Pearl 15',1.22,.755,24),
    'global6500':(30.30,28.70,7.80,.795,.527,.65,13,'Pearl 15',1.22,.755,24),
    'global7500':(33.80,31.70,8.20,.804,.522,.68,15,'Passport',1.32,.815,18),
    'cl650':(20.86,19.61,5.84,.773,.514,.50,6,'CF34-3B',1.12,.72,28),
}
ID=sys.argv[-1]
GULF=ID in ('g400','g500','g600','g700','g800')
CH350=ID=='cl3500'
LARGE_BD=ID in ('global7500','global8000')
NEW=ID in ('g400','g800','cl3500','global8000')
GLOBAL=ID.startswith('global')
CL=ID=='cl650'
length,span,height,S,base,sweep,windows,engine_type,diameter,axial,blades=SPECS[ID]
L,TIP,FIN=length/S,span/(2*S),height/S
Z=2.86
X=lambda s:L/2-s
NLG=3.10 if not CL else 2.98
MID=L*base
inlet=L*.723 if not CL else L*.695
out=1.91+diameter/S*.70
ez=3.86 if not CL else 3.58
NOSE=(NLG-1.92,NLG+.41,.47)
class Truck(rig.Gear):
    # One transverse twin-wheel axle on each leg. The offset upright
    # on the Global meets a trailing link, not a tandem bogie.
    trailing=GLOBAL or CH350
kit=Truck()
MAIN=(MID-kit.depth,MID+kit.depth,kit.outer)
nose=5.65 if GULF else 4.92 if GLOBAL else 4.11
HULL=[(u*nose,r*1.67,Z+dz,1.785*h) for u,r,dz,h in
      [(0,.012,-.38,.015),(.073,.25,-.335,.229),(.209,.51,-.243,.444),
       (.395,.756,-.16,.665),(.56,.91,-.06,.91),(.76,.984,0,.992),(1,1,0,1)]]
last=L-(2.32 if GLOBAL else 2 if GULF else 1.77)
HULL += [(inlet-.44,1.67,Z,1.785),(inlet+1.63,1.53,2.99,1.633),
         (inlet+(last-inlet)*.64,.99,3.37,1.065),(last-.81,.434,3.60,.484),(last,.188,3.64,.201)]
BELLY=[(MID+s-17.1775,y,z,h) for s,y,z,h in rig.BELLY]

# Station estimates in metres, from the side and frontal references in README.
# Nose axle, wheelbase, overall width across main tyres, inlet x/y/z,
# airstair x/width, first/last cabin lights, baggage access x, tailcone setback.
# FAA ACD publishes wheelbase for GA5C, GA6C and GL7T. GL5T/GLEX are proxies.
STATIONS={
 # G400 and G800: wheelbase and longitudinal locations estimated from
 # N400G and N824GA. Challenger 3500 and Global 8000: Bombardier public side elevations.
 'g400':(2.20,11.45,5.243,15.17,2.35,3.23,4.34,.87,6.48,11.81,12.56,1.81),
 'g800':(2.44,13.05,5.34,20.04,2.58,3.58,4.88,.95,6.52,15.80,18.68,1.61),
 'cl3500':(2.04,7.56,3.902,12.38,1.95,2.76,3.82,.79,5.58,9.71,11.36,2.36),
 'global8000':(2.63,14.79,4.877,21.93,2.53,3.39,4.30,.96,6.10,17.98,20.48,3.94),
 'g500':(2.34,13.716,5.243,18.52,2.38,3.40,4.48,.88,6.36,16.54,17.10,1.68),
 'g600':(2.39,13.716,5.258,19.96,2.42,3.42,4.53,.88,6.61,17.94,18.55,1.76),
 'g700':(2.79,15.75,5.34,23.83,2.58,3.58,5.01,.95,6.96,21.85,22.48,1.48),
 'global5500':(2.61,14.752,4.877,20.09,2.31,3.23,4.15,.86,6.85,16.97,18.82,1.67),
 'global6500':(2.61,15.149,4.877,20.90,2.31,3.23,4.15,.86,6.04,17.94,19.64,1.67),
 'global7500':(2.86,13.472,4.877,23.66,2.53,3.39,4.57,.93,6.69,20.34,22.32,2.19),
}
# Span carried by the canted tip, rise, swept offset, tip chord fraction,
# root x ahead of main axle, horizontal tail semi-span, fin-root chord start from aft.
PLAN={
 'g400':(.55,1.33,1.68,.18,6.14,4.61,7.58),
 'g800':(1.27,1.26,2.38,.15,6.43,5.31,8.41),
 'cl3500':(1.16,1.10,1.65,.30,1.80,3.62,6.47),
 'global8000':(1.39,1.25,2.04,.24,5.47,4.84,10.12),
 'g500':(.55,1.33,1.68,.18,6.34,4.61,7.51),
 'g600':(1.05,1.14,1.80,.17,6.36,5.22,7.58),
 'g700':(1.27,1.26,2.38,.15,6.78,5.31,8.41),
 'global5500':(.55,1.43,1.61,.30,7.06,4.88,8.02),
 'global6500':(.55,1.43,1.61,.30,7.06,4.88,8.02),
 'global7500':(1.39,1.25,2.04,.24,4.36,5.22,9.07),
}
# Upper and lower contours are separate. First two share a GVII forebody;
# the two original BD-700 variants likewise share a flight deck.
GVII=[(0,.01,1.98,1.95),(.14,.25,2.10,1.84),(.65,.59,2.36,1.62),
      (1.47,.95,2.72,1.32),(1.94,1.11,2.91,1.16),(2.70,1.23,3.425,.98),
      (3.41,1.285,3.57,.86),(4.36,1.285,3.58,.855)]
GVIII=[(0,.012,1.95,1.915),(.16,.251,2.07,1.80),(.86,.66,2.39,1.51),
       (1.75,1.01,2.74,1.24),(2.32,1.207,2.95,1.06),(3.06,1.34,3.48,.94),
       (3.91,1.352,3.65,.86),(4.86,1.352,3.68,.86)]
BD=[(0,.014,1.70,1.66),(.15,.27,1.875,1.55),(.77,.637,2.31,1.32),
    (1.47,.98,2.77,1.11),(1.71,1.086,2.89,1.04),(2.41,1.247,3.437,.943),
    (3.07,1.338,3.596,.881),(4.02,1.343,3.61,.873)]
BD2=[(0,.012,1.754,1.71),(.14,.27,1.91,1.599),(.77,.61,2.28,1.36),
     (1.74,.99,2.785,1.116),(1.99,1.16,2.91,1.04),(2.74,1.273,3.453,.934),
     (3.50,1.349,3.627,.873),(4.42,1.35,3.65,.87)]
# Lower and upper ends of each window mullion, plus glass belt height.
BD100=[(0,.018,1.61,1.54),(.18,.29,1.78,1.421),(.76,.635,2.11,1.201),
       (1.52,.914,2.487,1.064),(2.11,1.067,2.875,.993),(2.71,1.162,3.314,.967),
       (3.39,1.187,3.43,.955),(3.72,1.191,3.443,.955)]
GLASS={
 'g400':(2.91,.44,[(2.51,3.01),(3.41,3.88)]),
 'g800':(2.94,.49,[(2.95,3.45),(4.16,4.23)]),
 'cl3500':(2.563,.495,[(2.19,2.62),(3.26,3.24)]),
 'global8000':(2.94,.48,[(2.63,3.09),(3.85,3.79)]),
 'g500':(2.91,.44,[(2.51,3.01),(3.41,3.88)]),
 'g600':(2.91,.44,[(2.51,3.01),(3.41,3.88)]),
 'g700':(2.94,.49,[(2.95,3.45),(4.16,4.23)]),
 'global5500':(2.88,.46,[(2.38,2.82),(3.51,3.39)]),
 'global6500':(2.88,.46,[(2.38,2.82),(3.51,3.39)]),
 'global7500':(2.94,.48,[(2.63,3.09),(3.85,3.79)]),
}
LONG=ID in ('g700','g800') or LARGE_BD
if not CL:
    nl,wb,outer_width,ix,out,ez,door,dw,first,final,hold,setback=STATIONS[ID]
    cant,rise,tip_sweep,taper,lead,tailspan,finroot=PLAN[ID]
    NLG,MID,inlet,out,ez,door,dw,hold=[v/S for v in (nl,nl+wb,ix,out,ez,door,dw,hold)]
    nose=door-.13
    last=L-setback/S
    front=(GVIII if LONG else GVII) if GULF else (BD100 if CH350 else BD2 if LONG else BD)
    HULL=[(s/S,r/S,(top+bottom)/(2*S),(top-bottom)/(2*S)) for s,r,top,bottom in front]
    radius,Z,H=HULL[-1][1:]
    HULL += [(inlet-.18,radius,Z,H),(inlet+1.53,radius*.955,Z+.10,H*.918),
             (last-3.0,radius*.656,Z+.52,H*.629),(last-1.18,.57,Z+.91,.58),
             (last,.215,Z+(.93 if GULF else .96),.22)]
    # Maintain the lateral clearances relative to the trunnion and to each tyre.
    track=outer_width/S-2*kit.main_pair[0]-kit.main_pair[1]
    shift=track/2-2.34
    kit.outer+=shift
    kit.partition=tuple(y+shift for y in kit.partition)
    prior=kit.underside
    kit.underside=lambda y:prior(max(0,y-shift))
    NOSE=(NLG-1.92,NLG+.41,.47)
    MAIN=(MID-kit.depth,MID+kit.depth,kit.outer)
    BELLY=[(MID+s-17.1775,y,z,h) for s,y,z,h in rig.BELLY]
    # Fade out the upper shoulder of the belly fairing under the aft hatch.
    # The lower skin and the well perimeter under the cutout do not move.
    BELLY=[(s,r,z-.5*max(0,z+h-2.06),h-.5*max(0,z+h-2.06)) for s,r,z,h in BELLY]
    # Match the planform of the leading edge to the intake and tailplane.
    sweep=dict(g400=.769,g800=.804,cl3500=.592,global8000=.792,g500=.769,g600=.774,g700=.804,global5500=.694,global6500=.694,global7500=.792)[ID]

def outline(label,s,mid,width,height,side,r,mat='trim',part='fuselage',joint=None,lift=.014):
    # Project a rounded rectangular seal/exit outline onto the local fuselage.
    rim=[]
    for k,(dx,dz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(9):
            a=(k+j/8)*pi/2
            for dr in (0,.021):
                station=s+(width/2-r)*dx+(r+dr)*cos(a)
                z=mid+(height/2-r)*dz+(r+dr)*sin(a)
                rim.append((station,z))
    verts=[]
    for idx in range(0,len(rim),2):
        for j in range(16 if idx%18==16 else 1):
            for edge in (idx,idx+1):
                q,b=rim[edge]
                v,t=rim[(edge+2)%len(rim)]
                station=q+(v-q)*j/16
                z=b+(t-b)*j/16
                y,base,h=c.profile(HULL,station)
                verts.append((X(station),side*(y*(1-((z-base)/h)**2)**.5+lift),z))
    n=len(verts)
    faces=[(i,i+1,(i+3)%n,(i+2)%n) for i in range(0,n,2)]
    d.mesh(label,verts,faces,mat,part,joint)

def details(side,tag):
    # Separate the radome break and the small static ports from the actual glazing.
    split=(1.30 if GULF and LONG else 1.06 if GULF else 1.02 if LONG else .92)/S
    # End the painted seam at the nose well cutout.
    angle=-90
    if split+.014>=NOSE[0]:
        while angle<0 and abs(jets.shell(split,angle,side,.006).y)<NOSE[2]+.035:angle+=1
    pts=[jets.shell(split+ds,angle+(90-angle)*j/60,side,.006) for j in range(61) for ds in (0,.014)]
    d.mesh('Radome seam '+tag,pts,d.grid_faces(61,2,False,False),'trim','fuselage')
    for i,s in enumerate((split+.48,split+.81)):
        p=jets.shell(s,-5-i*12,side,.018)
        c.rod('Probe base',p,p+Vector((0,side*.029,0)),.041,d.M['trim'],'cockpit')
        c.rod('Pitot',p,p+Vector((.22,side*.075,.018)),.015,d.M['steel'],'cockpit')
    # Window outlines follow constant physical stations. Include the exit surround.
    emergency=round((windows-1)*.57)
    if NEW:
        emergency={'g400':3,'g800':5,'cl3500':4,'global8000':6}[ID]
    for j in range(windows):
        s=(first+(final-first)*j/(windows-1))/S
        a,b=(.357,9.55) if GULF else (.245,12.0) if CH350 else (.258,11.10) if LONG else (.193,9.27)
        angle=12.1 if GULF else 13
        if (not CH350 or side<0) and (j==emergency or (GULF and j==emergency-1)):
            outline('Exit outline '+tag,s,Z-.062,1.049 if GULF else .86,1.78,side,.17)
        for mat,scale,offset in [('trim',1.105,.014),('glass',1,.021)]:
            pts=[jets.shell(s,angle,side,offset)]
            def profile(t):return t if GULF else (1 if t>0 else -1)*abs(t)**.555
            for k in range(40):
                q=tau*k/40
                pts.append(jets.shell(s+a*scale*profile(cos(q)),angle+b*scale*profile(sin(q)),side,offset))
            d.mesh('Cabin window '+tag,pts,[(0,k+1,(k+1)%40+1) for k in range(40)],mat,'fuselage')
    # The belt line stops at operable doors. Paint is illustrative.
    for start,end in [(door+dw+.04,hold-.05),(split+.08,door-.05)]:
        for off,band,material in [(0,1.34,'blue'),(-2.4,.48,'steel')]:
            pts=[jets.shell(start+(end-start)*i/72,-13+u+off+(8 if GULF else 4)*(i/72)**2,side,.01)
                 for i in range(73) for u in (0,band)]
            d.mesh('Belt '+tag,pts,d.grid_faces(73,2,False,False),material,'fuselage')
    sill,ht,posts=GLASS[ID]
    air.windows(side,(sill/S,ht/S,[(a/S,b/S) for a,b in posts]))

def revised_body(hull):
    sill=2.025 if CH350 else 1.78
    dh=(1.82 if CH350 else 1.91 if LONG else 1.838)/S
    bw=(.64 if CH350 else .98 if LONG else .915 if GLOBAL else .849)/S
    bh=(.796 if CH350 else 1.03 if GLOBAL else .941)/S
    for key,s,w,z,h in [('entrance',door,dw,sill,dh),('cargo_aft',hold,bw,2.29 if CH350 else 2.78 if ID in ('g400','g500') else 2.22,bh)]:
        jets.opening_door(hull,key,s,w,z,h,1,cargo=key=='cargo_aft',stairs=key=='entrance')
        outline(key+' seal',s+w*.5,z+h*.5,w-.096,h-.093,1,.148,joint=key)
    for side,tag in SIDES:details(side,tag)
    z=HULL[-1][2]
    d.revolve('APU lip',(X(last),0,z),[(-.12,.232),(.015,.215),(.046,.18),(.015,.159)],'steel','fuselage')
    d.revolve('APU flue',(X(last),0,z),[(.022,.161),(.021,.002)],'dark','fuselage')
    if NEW:
        # Low blades on the crown, not the rounded satcom installation of
        # other aircraft. No flight-test boom on the production-style G400.
        for st in {'g400':[8.06,12.13], 'g800':[8.95,15.20,18.61],
                   'cl3500':[6.05,10.43,11.05], 'global8000':[9.73,14.04,20.77]}[ID]:
            x=X(st/S)
            _,cz,h=c.profile(HULL,st/S)
            z=cz+h-.022
            d.extrude('Dorsal blade',[(x+u,-.018,z+v) for u,v in
                      [(0,0),(-.115,.203),(-.221,.203),(-.228,0)]],(0,.036,0),'white','fuselage')
        if ID!='global8000':return
    # Dorsal communications fairing, distinct from the fin root.
    centre=hold-(1.13 if LONG else .96)
    stations=[]
    for j in range(25):
        t=j/24
        s=centre+(t-.5)*(2.78 if LONG else 2.04)
        _,b,h=c.profile(HULL,s)
        f=sin(pi*t)**.68
        stations.append((X(s),.47*f+.017,b+h-.073,(.286 if LONG else .215)*f+.012))
    c.loft('Dorsal radome',stations,d.M['white'],'fuselage',sides=24)

def revised_tail():
    root=HULL[-1][2]-.27
    top=FIN-.39
    start=L-finroot/S
    # The leading edge blends into a dorsal fillet, the rudder stops below the T.
    top_le=L-(3.46 if CH350 else 5.17 if ID=='global8000' else 3.28 if LONG and GULF else 3.06 if GULF else 3.37 if LONG else 3.49)/S
    end=last-(.77 if CH350 else 1.06 if GULF else 1.27)/S
    def le(z):
        u=(z-root)/(top-root)
        return start+(top_le-start)*u-(.87 if GLOBAL else .38)*max(0,1-u*15)**2
    te=lambda z:end+(L-1.63/S-end)*(z-root)/(top-root)
    fin=d.Surface(le,te,lambda z:0,lambda z:.098,UP,(0,1,0))
    fin.solid('Vertical fin',[root,root+.32,root+.79,root+1.32,top],0,.679,'blue','vstab')
    lo,hi=root+.51,top-.39
    fin.solid('Rudder heel',[root,lo-.109],.695,1,'blue','vstab')
    fin.solid('Rudder cap',[hi+.090,top],.695,1,'blue','vstab')
    fin.hinged('rudder',lo,hi,.718,rad(25),'rudder','vstab','control',(0,1,0))
    # The aerodynamic cap wraps around the stabilizer root, above the elevator.
    cap=top_le-(.4 if GULF else .14)
    length_cap=L-.97-cap
    rings=[(X(cap+t*length_cap),r,top+dz,h) for t,r,dz,h in
           [(0,.018,.06,.016),(.16,.216,.07,.252),(.39,.244,.08,.31),
            (.62,.202,.04,.258),(.91,.113,.005,.123),(1,.024,0,.032)]]
    c.loft('T tail fairing',rings,d.M['white' if GULF else 'blue'],'vstab',sides=32)
    if GLOBAL:
        d.revolve('Fin ram air inlet',(X(le(root)-.06),0,root+.114),
                  [(0,.14),(.1,.175),(.63,.21)],'steel','vstab')
        d.revolve('Fin ram air throat',(X(le(root)-.06),0,root+.114),
                  [(0,.14),(-.004,.001)],'dark','vstab')
    for side,tag in SIDES:
        key='trim_'+tag
        span=tailspan/S
        hs=top_le+.094
        plane=d.Surface(lambda y:hs+(L-(.893 if GULF else .984)-hs)*y/span,
                        lambda y:L-1.68+1.68*y/span,
                        lambda y:top+(-.090 if CH350 else -.056 if ID=='global8000' else .009)*y,lambda y:.083,(0,1,0),UP,side)
        d.joint(key,plane.point(.52,.4),(0,1,0),rad(5),'trim','hstab')
        plane.solid('Horizontal stabilizer '+tag,[.079,1.,span],0,.676,'white','hstab',key)
        plane.hinged('elevator_'+tag,.61,span,.715,rad(22),'elevators','hstab','control',DOWN,parent=key)

def body():
    hull=jets.loft('Pressure shell',HULL,'white')
    belly=jets.loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(hull,*NOSE,2.70)
    for ob in (hull,belly):panels.open_wheel_bay(ob,*MAIN,kit.roof_h)
    if not CL:return revised_body(hull)
    door=nose+.12
    jets.opening_door(hull,'entrance',door,1.15,1.78,2.33,1,stairs=True)
    jets.opening_door(hull,'cargo_aft',inlet-1.78,1.11,1.86,1.16,1,True)
    front=nose*.35
    posts=[(front,front+.65),(front+.985,front+1.38)]
    if not GULF:posts.append((front+1.7,front+1.62))
    for side,tag in SIDES:
        air.windows(side,(3.105,.605,posts))
        # Large horizontal ovals on Gulfstream, round-cornered rectangular
        # reveals on Global and Challenger. Fan triangulation follows curvature.
        for j in range(windows):
            s=door+2.42+(inlet-door-4.90)*j/(windows-1)
            a,b=(.465,12.8) if GULF else (.225,9.2) if GLOBAL else (.249,9.8)
            for mat,scale,offset in [('trim',1.07,.015),('glass',1,.023)]:
                pts=[jets.shell(s,15,side,offset)]
                def profile(t):return t if GULF else (1 if t>0 else -1)*abs(t)**.64
                for k in range(40):
                    q=tau*k/40
                    pts.append(jets.shell(s+a*scale*profile(cos(q)),15+b*scale*profile(sin(q)),side,offset))
                d.mesh('Cabin window '+tag,pts,[(0,k+1,(k+1)%40+1) for k in range(40)],mat,'fuselage')
        # Thin swept belt well below the exit and clear of both moving door leaves.
        for start,end in [(door+1.23,inlet-1.86),(front+.09,door-.1)]:
            pts=[jets.shell(start+(end-start)*i/60,-8+u+4*(i/60)**3,side,.013)
                 for i in range(61) for u in (0,1.65)]
            d.mesh('Cheatline '+tag,pts,d.grid_faces(61,2,False,False),'blue','fuselage')
    d.revolve('APU exhaust',(X(last),0,3.64),[(-.01,.188),(.025,.16)],'dark','fuselage',caps=True)

class Wing(rig.Wing):
    stroke=(-.40,0,-.068)
    def geometry(self):
        root=2.025
        tip=TIP-(.68 if CL else cant/S)
        kink=4.49 if CH350 else 4.45 if CL else 5.57
        stop=.728*tip
        start=MID-(3.93 if CL else lead/S)
        le=lambda y:start+(y-root)*sweep
        te0=MID+(3.14 if CH350 else 1.59 if CL else 2.72 if GLOBAL else 2.28)
        te=lambda y:te0+.018*(y-kink)+(le(tip)+1.49-te0-.018*(tip-kink))*max(0,y-kink)/(tip-kink)
        h=lambda y:2.049+(.052 if CL else .071 if GULF else .047 if LONG else .036)*y
        tc=lambda y:.132-.0027*y
        def split(a,b,n):
            return [(a+(b-a)*i/n+.047,a+(b-a)*(i+1)/n-.047) for i in range(n)]
        self.spans=split(root+.22,kink,1 if CL else 2)+split(kink,stop,3 if LARGE_BD else 4 if GLOBAL else 2)
        leading=split(root+.24,tip,4 if LARGE_BD else 5) if GLOBAL else []
        tracks=[kink+(stop-kink)*f for f in (.24,.76)]
        flaps=[(root,kink-.06,.916,[kink-.89]),(kink+.056,stop,.82,tracks)]
        ailerons=[(stop+.11,tip-.119)] if CL else split(stop+.074,tip-.073,2 if LARGE_BD else 1)
        return le,te,h,tc,root,kink,tip,None,leading,flaps,ailerons
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.035)
        panels.open_wheel_bay(ob,*MAIN[:2],kit.partition[1]-.218,kit.roof_h)
    def finish(self,w,side,tag):
        le,te,h,tc,root,kink,tip,*_=self.geometry()
        up=1.44 if CL else rise/S
        verts=[]
        for i in range(29):
            f=i/28
            u=f if CH350 else f**.72 if CL else .32*sin(f*pi*.5)+.68*f
            z=h(tip)+up*f**(1.025 if CH350 else 1.22 if CL else 1.61 if GULF else 1.24 if LONG else 1.09)
            y=tip+.015+(TIP-tip-.015)*u
            chord=(te(tip)-le(tip))*(1-f*(.64 if CL else 1-taper))
            start=le(tip)+f*(1.04 if CL else tip_sweep/S)
            for sign in (1,-1):
                for j in range(15):
                    a=(1-sign*cos(j*pi/14))/2
                    r=sign*max(.004,d.naca(a,tc(y))*chord)
                    verts.append((X(start+chord*a),side*(y-r*sin(f*1.35)),z+r*cos(f*1.35)))
        ratio=(TIP-tip)/(max(abs(y) for x,y,z in verts)-tip)
        verts=[(x,side*(tip+(abs(y)-tip)*ratio),z) for x,y,z in verts]
        d.mesh('Swept raked tip '+tag,verts,d.grid_faces(29,30),'blue','wingtip')

def tail():
    if not CL:return revised_tail()
    root=3.87
    span=TIP*(.39 if CL else .351)
    def line(a,b):return lambda z:L-a+(a-b)*(z-root)/(FIN-root)
    v=d.Surface(line(6.8 if CL else 8.07,3.54),line(2.67,1.49),lambda z:0,lambda z:.10,UP,(0,1,0))
    v.solid('Vertical fin',[root,root+.41,FIN-.34,FIN],0,.68,'blue','vstab')
    v.hinged('rudder',root+.61,FIN-.81,.707,rad(25),'rudder','vstab','control',(0,1,0))
    for side,tag in SIDES:
        key='trim_'+tag
        hs=L-(4.76 if CL else 5.47)
        plane=d.Surface(lambda y:hs+(L-1.09-hs)*y/span,lambda y:L-1.83+1.83*y/span,
                        lambda y:FIN-.36+.041*y,lambda y:.091,(0,1,0),UP,side)
        d.joint(key,plane.point(.52,.4),(0,1,0),rad(5),'trim','hstab')
        plane.solid('Horizontal stabilizer '+tag,[.029,1.,span],0,.676,'white','hstab',key)
        plane.hinged('elevator_'+tag,.54,span,.715,rad(22),'elevators','hstab','control',DOWN,parent=key)

def powerplant(side,tag):
    p=(X(inlet),side*out,ez)
    start_index=len(d.OBJECTS)
    jets.engine(side,installation=(p,engine_type,diameter/S,axial/S,blades,None),target=not CL)
    x,y,z=p
    if not CL:
        # Roll the metal intake lip into the fan barrel. Carry each latch strip
        # on its own leaf. Keep the fixed nozzle bands ahead of both buckets.
        radial=diameter/(2*.9271*S)
        a=axial/S
        for sign in (-1,1):
            key=f'cowl_{tag}_{sign}'
            for u in (.44,.78,1.13,1.51,1.81):
                r=(1.206+.064*(u-.2)/.45 if u<.65 else 1.27+.01*(u-.65)/.73 if u<1.38 else 1.28-.045*(u-1.38)/.655)*radial
                point=Vector((x-a*u,y+sign*r,z))
                c.rod('Fan latch',point-Vector((0,0,.062)),point+Vector((0,0,.062)),.015,d.M['trim'],'engine',key,8)
        d.revolve('Nozzle rim '+tag,p,[(a*3.908,radial*1.036),(a*3.984,radial*1.001)],'steel','engine')
        for sign in (1,-1):
            pos=Vector((x-5.48*a,y+sign*.89*radial,z))
            c.rod('Bucket pin',pos,pos+Vector((0,sign*.034,0)),.055,d.M['trim'],'engine','bucket_'+tag+'_1',16)
    if not CL:
        # Reprofile fixed downstream barrel and the two leaves together.
        # Ratios shape the nozzle, not the rotor or the hinge axis.
        mid,exit_r,lip=dict(g400=(.965,.882,1.02),g800=(1.027,.968,1.032),
            cl3500=(.974,.907,1.003),global8000=(1.042,.994,1.045),g500=(.986,.902,1.02),g600=(.986,.902,1.02),
            g700=(1.027,.968,1.032),global5500=(.990,.946,1.00),
            global6500=(.990,.946,1.00),global7500=(1.042,.994,1.045))[ID]
        for ob in d.OBJECTS[start_index:]:
            if ob.name.startswith(('Bypass duct','Target door','Nozzle rim','Bucket pin')):
                for v in ob.data.vertices:
                    u=(x-v.co.x)/a
                    f=1+(mid-1)*(u-2.06)/1.14 if u<3.2 else mid+(exit_r-mid)*min(1,(u-3.2)/2.28)
                    v.co.y=y+(v.co.y-y)*f
                    v.co.z=z+(v.co.z-z)*f
            elif 'inlet lip' in ob.name:
                for v in ob.data.vertices:
                    v.co.x=x+(v.co.x-x)*lip
    # Stub wing joins the fixed nacelle barrel, behind the moving fan covers.
    a=axial/S
    points=([(3.92,.74),(3.966,out-.055),(4.19,out-.028),(4.47,.62)] if CL else
            [(2.16,1.075),(2.50,out-.60),(3.11,out-.60),(3.62,.94)])
    if GULF:
        # The upper sidewall recedes towards the tail. Drop the inboard
        # attachment into the ellipse instead of ending beside the crown.
        mount=[]
        for j,(u,v) in enumerate(points):
            dz=0
            if j in (0,3):
                width,centre,r=c.profile(HULL,inlet+a*u)
                dz=min(0,centre+.50*r-z)
                v=.58*width
            mount.append((x-a*u,side*v,z+dz-.09))
    else:
        mount=[(x-a*u,side*v,z-.09) for u,v in points]
    d.extrude('Engine pylon '+tag,mount,(0,0,.16),'white','engine')
    for sign in (1,-1):
        d.RIG[f'cowl_{tag}_{sign}']['angle']=sign*rad((7 if CH350 else 11) if sign==-side else 52)

def demo():
    last=rig.demo()
    for r in d.RIG.values():
        if r['channel']=='reverse':
            r['object'].animation_data_clear()
            c.keyframe_joint(r,[(0,0),(228/60,0),(246/60,1),(282/60,1),(5,0)])
    return last

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    air.WIDE=False
    panels.UPDATED=True
    jets.X=d.X=panels.station_x=air.X=X
    jets.HULL=air.HULL=HULL
    air.NLG,air.BASE,air.TRACK,air.WHEEL_Z,air.NOSE_Z,air.PIVOT=NLG,MID-NLG,4.68 if CL else track,.508,.305,kit.pivot
    air.MAIN,air.NOSE=MAIN,NOSE
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.91,.949,.978),control=(.811,.86,.91),glass=(.021,.065,.107),
                        mask=(.018,.026,.041) if CL else (.155,.208,.255),trim=(.31,.41,.47),dark=(.033,.044,.057),
                        steel=(.46,.53,.59),blue=(.029,.125,.26) if GULF else (.046,.255,.312) if GLOBAL else (.31,.08,.069),
                        rubber=(.024,.027,.03)).items():
        d.M[key]=c.material(key,rgb,.54 if key=='steel' else 0)
    from airliner_detail import wheel
    d.wheel=wheel
    body()
    air.rolling_gear('nose',0,kit)
    for side,tag in SIDES:
        air.wing(side,tag,Wing())
        powerplant(side,tag)
        air.rolling_gear(tag,side,kit)
        air.bay(side,tag,kit)
    tail()
    d.recalc_normals()
    c.SCALE=12/length
    for r in d.RIG.values():
        r['pivot']=Vector(r['pivot'])*S
        r['object'].location*=S
    for ob in [r['object'] for r in d.RIG.values()]+d.OBJECTS:
        if ob.parent:ob.matrix_parent_inverse.translation*=S
    for ob in d.OBJECTS:
        ob.data.transform(Matrix.Scale(S,4))
        if 'slide' in ob:ob['slide']=Vector(ob['slide'])*S
    controls=[]
    for k,label,minimum in jets.jet_controls():
        if k=='cargo_fwd' or (k=='slats' and not GLOBAL):continue
        if k=='cargo_aft':label=c.tr('行李艙門','Baggage hatch','手荷物室扉')
        if k=='cabin_doors':label=c.tr('登機梯艙門','Airstair door','乗降用ステアドア')
        if k=='reverse' and not CL:label=c.tr('雙瓣反推門','Target reversers','バケット式逆推力装置')
        controls.append((k,label,minimum))
    le,te,h,tc,root,kink,tip,*_=Wing().geometry()
    anchors=dict(cockpit=(nose*.54,1.28,Z+.52),windshield=(nose*.30,.50,Z+.44),
                 fuselage=(L*.29,0,Z+1.785),wing=(le(TIP*.51)+1.52,TIP*.51,h(TIP*.51)+.22),
                 wingtip=(le(tip)+1,tip+.29,h(tip)+.25),hstab=(L-2,2.21,FIN-.29),
                 vstab=(L-4,0,FIN*.79),engine=(inlet+.71,out,ez+.3),gear=(MID,2.34,.508))
    anchors={k:(X(s)*S,y*S,z*S) for k,(s,y,z) in anchors.items()}
    opts=dict(wheelRadius=.508*S*c.SCALE)
    lo,hi=d.export_model(ID,ID,'SKY ARCHIVE / '+ID+' / '+engine_type,controls,anchors,demo,takeoff=opts)
    assert max(abs(b-a-v) for a,b,v in zip(lo,hi,(length,span,height)))<.04,(lo,hi)
    assert abs(lo[2])<.001

if __name__=='__main__':build()
