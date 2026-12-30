"""SKY ARCHIVE: 787-10, 777-9, 777F, 767-300F and C909.
Blender -b --factory-startup -P tools/build_widebody_c909.py -- b78x
Longitudinal stations from nose, metres. See models/blender/README.md.
"""
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build_c919_a35k_blender as air
from build_c919_a35k_blender import d,c,jets,panels,rad,UP,DOWN,SIDES

ID=sys.argv[-1] if __name__=='__main__' else 'c909'
import airliner_detail as detail
MODEL=ID
CCF=MODEL=='c909f'
if CCF:ID='c909'
# ACAP 2.2 / CRJ APM 00-02. Type, envelope, wheelbase, engine inlet,
# passenger cutouts and lower hold stations (metres from nose).
RANGES={'b772er':'777-200ER','b77l':'777-200LR','b77w':'777-300ER'}
SHORT_CRJ=MODEL in ('crj100','crj200')
RAKED=MODEL in ('b77l','b77w')
VARIANTS={
 # Boeing D6-58329 Rev E and D6-58329-2 Rev G §2.2 / §2.5, GE engine options.
 'b772er':('b77f',63.73,60.93,18.51,25.88,20.42,[6.13,17.71,38.85,51.65],9.64,43.32),
 'b77l':('b77f',63.73,64.80,18.59,25.89,20.42,[6.13,17.71,38.85,51.65],9.64,43.32),
 'b77w':('b77f',73.86,64.80,18.59,31.22,25.76,[6.13,20.7,32.21,45.23,61.87],9.64,51.07),
 'b762':('b763f',48.51,47.57,15.85,19.69,15.47,[5.17,36.17],8.20,31.2),
 'b763':('b763f',54.94,47.57,15.85,22.76,18.54,[5.17,15.81,42.68],8.54,34.37),
 'b764':('b763f',61.37,51.92,16.87,26.20,21.90,[5.17,18.91,38.96,49.11],8.54,37.7),
 'b772':('b77f',63.73,60.93,18.51,25.88,20.42,[6.13,17.71,38.85,51.65],9.64,43.32),
 'b773':('b77f',73.86,60.93,18.51,31.22,25.82,[6.13,20.7,32.21,45.23,61.87],9.64,51.07),
 'b788':('b78x',56.72,60.12,16.92,22.78,17.76,[5.86,14.45,33.56,42.95],8.86,36.58),
 'b789':('b78x',62.81,60.12,17.02,25.83,20.8,[5.86,17.5,39.41,49.09],8.86,42.68),
 # CSP A-020 Fig 2. Second station locates the end of the window run.
 'crj100':('c909',26.77,21.23,6.20,11.40,16.89,[4.27,15.59],0,16.12),
 'crj200':('c909',26.77,21.23,6.20,11.40,16.89,[4.27,15.59],0,16.12),
 'crj700':('c909',32.48,23.25,7.51,15.01,21.77,[3.97,20.24],9.94,21.995),
 'crj900':('c909',36.24,24.85,7.35,17.37,25.51,[3.97,23.94],11.83,25.74),
 # CSP D-020 §00-02-02. Baseline airframe without optional aft service door.
 'crj1000':('c909',39.13,26.17,7.47,18.80,28.60,[4.16,27.48],10.34,27.84)
}
NEW=MODEL in VARIANTS
if NEW:ID=VARIANTS[MODEL][0]
opening=detail.door if NEW else jets.opening_door
DREAM=ID=='b78x'
X9=ID=='b779'
TWIN=ID in ('b779','b77f')
FREIGHT=CCF or not NEW and ID in ('b77f','b763f')
REG=ID=='c909'
SMALL=ID=='b763f'
# Boeing ACAP 2.2, 7.2 and COMAC 02-02 / 07-02. Body length excludes
# projecting tailplane tips. Ground heights and stance represent one load.
#             length,span,fin,w,h,centre,nose,base,track,tyre radii
L,SPAN,FIN,W,H,Z,NLG,BASE,TRACK,R,N={
 'b78x':(68.30,60.12,17.02,5.77,5.94,5.18,5.41,28.88,9.8,.6858,.508),
 'b779':(76.73,71.76,19.53,6.20,6.20,5.44,5.89,32.33,10.82,.686,.546),
 'b77f':(63.73,64.80,18.59,6.20,6.20,5.44,5.89,25.89,10.97,.6604,.546),
 'b763f':(54.94,47.57,15.85,5.03,5.41,4.73,4.55,22.76,9.30,.5842,.47),
 'c909':(33.46,27.29,8.44,3.34,3.61,2.86,2.30,14.8775,4.68,.508,.305)
}[ID]
if NEW:
    old=L,BASE
    _,L,SPAN,FIN,BASE,lip,entries,fwd,aft=VARIANTS[MODEL]
    dl,dm=L-old[0],BASE-old[1]
    if REG:
        W,H,Z,NLG,TRACK,R,N=2.69,2.79,2.57,2.15,4.01,.4572,.26035
if SHORT_CRJ:NLG,TRACK=2.19,4.04
if MODEL=='crj1000':NLG,TRACK=2.23,4.07
TIP=SPAN/2
MID=NLG+BASE
name={'b78x':'Boeing 787-10','b779':'Boeing 777-9','b77f':'Boeing 777F',
      'b763f':'Boeing 767-300F','c909':'COMAC C909'}[ID]
if CCF:name='COMAC C909 ARJ21-700CCF'
X=lambda station:L/2-station
# Inlet station, lateral station, centre height, fan diameter, nacelle scale, blades.
ENGINE={
 'b78x':(23.85,9.905,2.77,'GEnx-1B',2.82,1.46,18),
 'b779':(25.6,10.735,3.11,'GE9X',3.404,1.68,16),
 'b77f':(20.00,10.765,2.91,'GE90',3.251,1.52,22),
 'b763f':(18.54,7.92,2.26,'CF6-80C2',2.362,1.19,38),
 'c909':(20.65,2.9,4.04,'CF34-10A',1.346,.855,24)
}[ID]
if NEW:
    name='Bombardier '+MODEL.upper() if REG else 'Boeing 7'+MODEL[2]+'7-'+MODEL[3]+('' if DREAM else '00')
    if MODEL in RANGES:name='Boeing '+RANGES[MODEL]
    ENGINE=((lip,2.11,3.25,'CF34-8C',1.173,.877,28) if REG else
            (lip,9.61,2.91,'GE90',3.251,1.52,22) if RAKED else
            (lip,9.61,2.72,'GE90',3.124,1.46,22) if TWIN else (lip,*ENGINE[1:]))
if SHORT_CRJ:ENGINE=(lip,2.24,3.03,'CF34-3A1' if MODEL=='crj100' else 'CF34-3B1',1.118,.718,28)
# Curved crown meets the 787 four-window flight deck. Earlier Boeings and
# C909 have a separate quarter window; do not wrap them in a black mask.
nose_length=4.91 if REG else 6.4 if SMALL else 7.72 if TWIN else 7.95
nose_data=[(0,.012,-.29,.018),(.045,.237,-.285,.215),(.13,.424,-.24,.394),
           (.255,.62,-.16,.56),(.39,.766,-.087,.75),(.55,.9,-.026,.91),(.77,.978,0,.984),(1,1,0,1)]
if DREAM:
    nose_data=[(0,.012,-.286,.014),(.032,.19,-.28,.186),(.125,.422,-.21,.405),
               (.235,.595,-.148,.575),(.43,.792,-.07,.774),(.63,.929,-.011,.932),(1,1,0,1)]
if REG:
    nose_data=[(0,.012,-.18,.018),(.07,.33,-.19,.28),(.22,.587,-.131,.527),
               (.4,.791,-.105,.715),(.58,.92,-.035,.894),(.82,.985,0,.988),(1,1,0,1)]
tail_length=9.1 if REG else 12.8 if SMALL else 16.6 if DREAM else 17.21
last=30.91 if REG else 67.48 if DREAM else 75.21 if X9 else 62.94 if TWIN else 54.03
if NEW:last+=dl
HULL=[(s*nose_length,r*W/2,Z+dz*H/2,h*H/2) for s,r,dz,h in nose_data]
if TWIN:
    # Side profiles, 777F ACAP 2.2.3 and preliminary 777-9 ACAP 2.2.1.
    # Nose tip, half-breadth, waterline, half-height (m). Preserve the
    # break in slope where the radome shoulder meets the front panes.
    HULL=[(0,.025,4.84,.035),(.07,.33,4.85,.285),(.27,.64,4.87,.515),(.60,.88,4.90,.76),
          (1.08,1.17,4.95,1.02),(1.80,1.53,5.075,1.46),(2.21,1.70,5.15,1.71),
          (3.00,2.01,5.24,2.00),(4.26,2.45,5.33,2.38),(6.15,2.82,5.41,2.76),
          (8.57,3.04,5.44,3.01),(10.7,3.10,5.44,3.10)]
HULL += [(last-tail_length*(1-s),r*W/2,Z+dz*H/2,h*H/2) for s,r,dz,h in
         [(0,1,0,1),(.25,.931,.068,.922),(.55,.65,.247,.663),(.8,.34,.421,.339),(.961,.128,.48,.136),(1,.065,.486,.081)]]
if REG:
    HULL=[q for q in HULL if q[0]<22]+[(24,1.57,2.96,1.705),(27,1.33,3.25,1.329),
          (29.22,.82,3.48,.86),(30.91,.224,3.68,.275)]
if NEW and REG:
    HULL=HULL[:len(nose_data)]+[(L-a,r,z,h) for a,r,z,h in
        [(9.7,1.345,Z,1.395),(7.6,1.23,2.67,1.265),(5.9,1,2.82,1.02),(4.65,.71,3.05,.72),(2.74,.115,3.26,.17)]]
# The door cutouts follow the local skin, including the main-deck opening
# aft of the wing on the 777F and ahead of it on the 767.
DOORS={'b78x':[5.86,20.63,44.94,54.41], 'b779':[6.19,22.91,49.65,61.43],
       'b77f':[6.13], 'b763f':[5.17], 'c909':[4.0,19.18]}[ID]
CARGO={'b78x':[(8.86,2.7,2.61,1.73),(47.64,2.7,2.63,1.72)],
       'b779':[(11.22,2.75,2.87,1.76),(52.42,2.75,2.89,1.76)],
       'b77f':[(10.52,2.75,2.91,1.7),(39.67,2.75,2.97,1.72)],
       'b763f':[(8.21,2.67,2.46,1.66),(34.71,2.67,2.47,1.65)],
       'c909':[(7.97,1.23,1.35,.92),(20.91,1.24,1.365,.91)]}[ID]
if NEW:
    DOORS=entries
    CARGO=([(fwd,1.06,1.51,.5),(aft,1.09,2.105,.84)] if REG else
           [(fwd,2.67 if not SMALL else 2.25,Z-2.2,1.56),(aft,2.68 if not SMALL else 1.77,Z-2.16,1.51)])
if SHORT_CRJ:CARGO=[(16.51,1.04,1.62,.86)]
class Gear:
    axles=3 if TWIN else 1 if REG else 2
    reach=1.463 if X9 else 1.397 if TWIN else .95 if DREAM else .71 if SMALL else 0
    tilt=13 if TWIN else -17 if SMALL else 11
    main_pair=(.70,.52) if TWIN else (.657,.492) if DREAM else (.57,.445) if SMALL else (.295,.305) if NEW else (.365,.3556)
    nose_pair=(.392,.425) if TWIN else (.366,.398) if DREAM else (.34,.35) if SMALL else (.20,.194)
    bar_scale=.8 if REG else 1.27 if SMALL else 1.43
    split=.41 if REG else .74
    nose_hinge=1.743 if REG else 3.23 if SMALL else 3.34
    pivot=1.69 if NEW and REG else 1.92 if REG else 3.54 if SMALL else 3.695 if DREAM else 4.05
    partition=(.156,1.422,1.911) if NEW and REG else (.223,1.422,2.18) if REG else (1.12,2.68,4.46) if SMALL else (1.06,2.79,4.65) if DREAM else (1.20,3.02,TRACK/2-.19)
    outer=TRACK/2+(.405 if REG else .69)
    depth=reach+R+(.275 if REG else .22)
    base=.936 if REG else 1.63 if SMALL else 1.86 if DREAM else 1.96
    crown=2.154 if SHORT_CRJ else 2.56 if REG else 4.09 if SMALL else 4.45 if DREAM else 4.81
    roof_h=2.286 if SHORT_CRJ else 2.77 if REG else 4.79 if SMALL else 4.995 if DREAM else 5.39
    def underside(self,y):
        lip=self.partition[1]
        return self.base+(.10 if REG else .048)*min(y,lip)**2+(.375 if REG else .431)*max(0,y-lip)
    def roof(self,y):
        return min(max(self.crown,self.roof_h-.02-12*max(0,y-self.partition[1]+.335)),
                   self.underside(y)+max(.13,(self.outer-y)*1.76))
kit=Gear()
MAIN=(MID-kit.depth,MID+kit.depth,kit.outer)
NOSE=(.38 if REG else NLG-3.83,NLG+kit.split,.47 if REG else .79)
BELLY=[(MID+s*W,r*W,kit.base+h*H,h*H) for s,r,h in
       [(-2.22,.246,.315),(-1.72,.501,.274),(-.74,.594,.251),(.395,.589,.251),(.95,.522,.284),(1.42,.2,.33)]]
# Fade the fairing into the skin before the nose and aft holds.
BELLY=[(s,r,z+(1-min(1,h/(.27*H)))*.09,h*(.16 if i in (0,5) else .74 if i in (1,4) else 1)) for i,(s,r,z,h) in enumerate(BELLY)]
if REG:
    BELLY=[(s if s<MID+2 else MID+2+(s-MID-2)*.51,r*(.73 if s>MID+2 else 1),z,h) for s,r,z,h in BELLY]

if SHORT_CRJ:
    # The 50-seat plug ends ahead of the wing. Keep the fairing out of
    # the forward cabin and blend its leading end into the belly.
    BELLY=[(min(MID-1.99,s+max(0,(MID-1.99-s)*.59)) if s<MID-1.99 else s,r,z,h)
           for s,r,z,h in BELLY]

def triple_seven_glass(side):
    # Stations and elevations estimated from Boeing drawings and frontal
    # and side photos. Independent frames, not a continuous dark surround.
    # Each pair is the foot and head of a post, (station, elevation).
    posts=[((1.78,6.05),(2.23,6.66)),((2.43,5.83),(2.61,6.64)),
           ((3.045,5.89),(3.04,6.56))]
    def point(j,u,v,lift):
        def at(k):
            lo,hi=posts[k]
            return tuple(a+v*(b-a) for a,b in zip(lo,hi))
        s,z=at(j)
        if not j:
            # Solve the intersection of each row with the crown, preserving
            # the thin centre mullion and the slight V in the sill.
            _,cz,h=c.profile(HULL,s)
            ang=90-u*math.degrees(math.acos((z-cz)/h))
            z-=(1-u)*(.085-.038*v)
            lo,hi=.55,s
            for _ in range(18):
                s=(lo+hi)/2
                _,cz,h=c.profile(HULL,s)
                if cz+h*math.sin(rad(ang))<z:lo=s
                else:hi=s
        else:
            x,y=at(j-1)
            s,z=x+u*(s-x),y+u*(z-y)
            _,cz,h=c.profile(HULL,s)
            ang=math.degrees(math.asin((z-cz)/h))
        return jets.shell(s,ang,side,lift)

    for j,name in enumerate(('Front windshield','Sliding side window','Aft quarter window')):
        part='windshield' if not j else 'cockpit'
        surround='white' if X9 else 'steel'
        for suffix,mat,pad,lift in [(' frame',surround,.012,.008),(' seal','mask',.054,.014),('','glass',.073,.021)]:
            points=[]
            for row in range(17):
                v=row/16
                r=max(0,.16-min(v,1-v))**2
                # Window No. 3 has a visibly softer aft corner.
                a=pad*(.82 if j==0 else 1.16)+r*.9
                b=1-pad*(.90 if j==0 else 1.16)-r*(3.35 if j==2 else 1.1)
                for col in range(25):
                    points.append(point(j,a+(b-a)*col/24,pad+v*(1-2*pad),lift))
            d.mesh(('Surround '+name if mat==surround else name)+suffix,points,
                   d.grid_faces(17,25,False,False),mat,part)
    for name,start,end,radius,lift in [('Wiper blade',(.10,.13),(.91,.115),.014,.040),
                                      ('Wiper arm',(.025,-.04),(.49,.12),.010,.060)]:
        line=[point(0,start[0]+(end[0]-start[0])*i/14,start[1]+(end[1]-start[1])*i/14,lift) for i in range(15)]
        for a,b in zip(line,line[1:]):
            c.rod(name,a,b,radius,d.M['mask'],'windshield',sides=8)


def body():
    hull=jets.loft('Pressure shell',HULL,'white')
    belly=jets.loft('Wing body fairing',BELLY,'white')
    panels.open_wheel_bay(hull,*((NOSE[0]-.026,NOSE[1]+.026,NOSE[2]+.027) if NEW else NOSE),2.7 if REG else 4.93)
    for ob in (hull,belly): panels.open_wheel_bay(ob,*MAIN,kit.roof_h)
    if REG:
        # Front bulkhead at the radome end of the NLG recess.
        s=NOSE[0]-.026 if REG and not NEW else NOSE[0]+.005
        verts=[(X(s),y,z) for y in (-.315,.315) for z in (1.904,2.515)]
        d.mesh('Wheel bay shoulder nose',verts,[(0,1,3,2)],'trim','gear')
    if TWIN:
        # Front jamb behind the forward doors. Match their curved sill, even
        # on a horizontal line of sight through the narrow door-to-skin seam.
        s=NOSE[0]+.006
        ys=[NOSE[2]*(j/24-1) for j in range(49)]
        wall=[(X(s),y,z) for y in ys for z in (panels.lower_shell(HULL,s,abs(y))+.002,4.70)]
        d.mesh('Wheel bay shoulder nose',wall,d.grid_faces(len(ys),2,False,False),'trim','gear')
    layout=((3.13,.626,[(1.60,2.03),(2.46,2.74),(3.15,3.02)]) if REG else
            (5.72,.91,[(2.57,3.54),(4.78,4.78)]) if DREAM else
            (5.07,.79,[(2.18,2.83),(3.17,3.58),(4.15,4.02)]) if SMALL else
            None)
    if NEW and REG:layout=(2.94,.466,[(1.66,2.33),(2.67,2.84),(3.28,3.27)])
    width=.815 if REG else .93 if SMALL else 1.1
    for side,tag in SIDES:
        if TWIN:triple_seven_glass(side)
        else:air.windows(side,layout)
        for j,s in enumerate(DOORS):
            if REG and j==1 and (NEW or side==1 or CCF):continue
            opening(hull,f'door{j}_{tag}',s,(.91 if side==1 else .61) if (MODEL=='crj1000' or SHORT_CRJ) else width,1.64 if SHORT_CRJ else 2.018 if NEW and REG else 2.49 if REG else Z+.30 if NEW and TWIN and j==2 and MODEL in ('b773','b77w') else Z-.36,1.22 if (MODEL=='crj1000' or SHORT_CRJ) and side!=1 else 1.78 if NEW and REG else 1.76 if REG else 1.995,side,stairs=NEW and REG and not j and side==1)
        if FREIGHT:continue
        # Representative exit layouts. The 767-300 uses the optional
        # extra forward doors plus one overwing pair. See legacy452.md.
        exits={'b762':[21.8],'b763':[24.86],'crj700':[14.32],'crj900':[16.03,16.83],'crj1000':[18.77,19.81]}.get(MODEL,[])
        if SHORT_CRJ:exits=[10.98]
        for station in exits:
            # Take the frame and glazing from the actual fuselage section.
            for half,offset,col in [(.291,.015,'trim'),(.267,.019,'white')]:
                points=[]
                for i in range(33):
                    h=(.483 if col=='trim' else .461)*math.sin(math.pi*(i/32-.5))
                    width_at_h=half-.066+math.sqrt(max(0,.066**2-max(0,abs(h)-.417)**2))
                    for sign in (-1,1):
                        points.append(jets.shell(station+sign*width_at_h,(5 if SHORT_CRJ else 20 if REG else 14)+
                            math.degrees(math.asin(h/(H*.5))),side,offset))
                d.mesh('Hatch frame',points,d.grid_faces(33,2,False,False),col,'fuselage')
            oval=[jets.shell(station+.117*math.cos(rad(a)),(5 if SHORT_CRJ else 21 if REG else 14)+
                  (5.8 if REG else 3.32)*math.sin(rad(a)),side,.028) for a in range(0,360,8)]
            d.mesh('Exit window',oval,[tuple(range(len(oval)))],'glass','fuselage')
        if SHORT_CRJ:
            # 13 apertures including the wing exit on the fifty-seat layout.
            for i in range(-7,6):
                if i:detail.cabin_pane(10.98+i*.747,side,5,.137,.151,.36)
            continue
        spacing=.747 if MODEL=='crj1000' else .49 if REG else .587
        s=DOORS[0]+width+.54
        while s<DOORS[-1]-.32:
            if all(not(q-.27<s<q+width+.28) for q in DOORS) and all(abs(s-e)>.48 for e in exits):
                detail.cabin_pane(s,side,21 if REG else 14,.173 if DREAM else .143,
                                  .160 if REG else .242 if DREAM else .206,.36 if REG else .418)
            s+=spacing
    if MODEL=='crj1000':
        # Two distinct lower hold doors on the left, CSP D-020 Fig 3.
        opening(hull,'hold_forward_2',13.53,1.07,1.515,.51,1,True)
        d.RIG['hold_forward_2']['channel']='cargo_fwd'
    for key,values in zip(('cargo_aft',) if SHORT_CRJ else ('cargo_fwd','cargo_aft'),CARGO):
        if NEW and REG:
            a,w,z,h=values
            opening(hull,key,a,w,z,h,1,True,inward=key=='cargo_aft')
            if key=='cargo_aft':
                # Plug hinges inside the upper sill. The cargo net is on
                # the far wall of the baggage compartment below the pylon.
                detail.plug(key,a,w,z,h)
                if SHORT_CRJ:
                    d.RIG[key]['angle']=rad(-64)
                    detail.set_pivot(key,(0,0,-.078))
        else:opening(hull,key,*values,-1,True)
    if CCF:
        from ccf import freight_conversion
        freight_conversion(hull,jets,c,d)
    elif FREIGHT:
        opening(hull,'main_cargo',*((10.12,3.4,4.39,2.49) if SMALL else (40.68,3.72,5.09,3.05)),1,True)
    d.revolve('APU exhaust',(X(last),0,HULL[-1][2]),[(-.01,HULL[-1][1]),(.016,HULL[-1][1]*.82)],'dark','fuselage',caps=True)

class Wing:
    stroke=(-.46,0,-.056) if REG else (-.91,0,-.086)
    def geometry(self):
        # Inboard/outboard flaps straddle a flaperon on the Boeing types.
        root=W*.604
        kink=5.21 if REG else ENGINE[1]
        tip=12.98 if REG else 32.0295 if X9 else 29.78 if TWIN else 26.54 if DREAM else 22.93
        if NEW and REG:tip=10.03 if SHORT_CRJ else 10.28 if MODEL=='crj700' else 12.15 if MODEL=='crj1000' else 11.08
        start=MID-3.55 if NEW and REG else 13.1 if REG else ENGINE[0]-(.17 if SMALL else -.34)
        sweep=.44 if REG else .574 if SMALL else .655 if DREAM else .683
        le=lambda y:start+(y-root)*sweep
        z0=2.049 if REG else 3.98 if SMALL else 4.34 if DREAM else 4.67
        dh=.056 if REG else .093 if SMALL else .115 if DREAM else .108
        h=lambda y:z0+dh*y
        tc=lambda y:.14-.003*y if REG else .132-.00139*y
        end=MID+(1.44 if REG else 2.56 if SMALL else 2.92 if DREAM else 3.46)
        edge=20.24 if REG else 35.31 if SMALL else 44.71 if DREAM else 49.69 if X9 else 41.83
        if NEW:edge=(le(tip)+1.76 if REG else edge+dm)
        te=lambda y:end+.02*(y-kink)+(edge-end-.02*(tip-kink))*max(0,y-kink)/(tip-kink)
        width=.865 if REG else 1.64 if SMALL else 2.36
        inner=kink-width*.5
        outer=kink+width*.5
        stop=tip-2.43 if NEW and REG else 9.72 if REG else 16.88 if SMALL else 19.81 if DREAM else 23.52 if X9 else 21.58
        def split(a,b,n,g=.09):
            return [(a+(b-a)*i/n+g/2,a+(b-a)*(i+1)/n-g/2) for i in range(n)]
        self.spans=split(root+.24,inner,2)+split(outer,stop,2 if REG else 4 if SMALL else 5)
        if REG:
            self.spans=split(root+.23,kink,2)+split(kink,stop,2)
            inner=outer=kink
        slats=split(root+.245,tip,5) if REG else [(root+.37,kink-.46)]+split(kink+.51,tip,5 if SMALL else 6)
        if X9:
            # The outer slat ends inboard of the fixed wingtip-fold pin.
            slats[-1]=(slats[-1][0],tip-.125)
        if SHORT_CRJ:slats=[]  # Fixed, heated leading edge
        tracks=[3.82] if REG else [kit.outer+.44]
        f=.896 if not REG else (.936 if NEW else .909)
        flap_edges=[(root,inner-.05,f,tracks),(outer+.06,stop,.804,[outer+(stop-outer)*v for v in ((.22,.76) if REG else (.14,.52,.86))])]
        ailerons=[(stop+.11,tip-.115)]
        if not REG:ailerons.insert(0,(inner+.05,outer-.045))
        return le,te,h,tc,root,kink,tip,None,slats,flap_edges,ailerons
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.035)
        panels.open_wheel_bay(ob,*MAIN[:2],kit.partition[1]-.218,kit.roof_h)
    def finish(self,w,side,tag):
        le,te,h,tc,root,kink,tip,*_=self.geometry()
        key=None
        if X9:
            key='fold_'+tag
            d.joint(key,(X(le(tip)),side*(tip+.01),h(tip)+.192),(1,0,0),rad(90*side),'wing_fold','wingtip')
            c.rod('Fold hinge '+tag,(X(le(tip)+.05),side*(tip+.01),h(tip)+.192),
                  (X(te(tip)-.12),side*(tip+.01),h(tip)+.192),.085,d.M['steel'],'wingtip')
        # The raked tip is a thin continuation of the wing. Only C909 turns up.
        front=22.08 if REG else 33.83 if SMALL else 46.57 if DREAM else 50.9 if X9 else 43.16
        if NEW:
            front=le(tip)+(1.52 if REG else .65 if TWIN else 2.81 if MODEL=='b764' else .72) if not DREAM else front+dm
        if RAKED:front=43.17 if MODEL=='b77l' else 48.50
        verts=[]
        for i in range(25):
            t=i/24
            if SHORT_CRJ:
                u=t+.05*math.sin(math.pi*t)
            elif MODEL=='crj700':
                u=1-(1-t)**3
            elif MODEL=='crj1000':
                u=t+.054*math.sin(math.pi*t)
            elif MODEL=='crj900':
                u=.75*t+.25*math.sin(t*math.pi/2)
            else:u=math.sin(t*math.pi/2) if REG else t
            v=t*(1-.22*(1-t)**3) if MODEL=='crj1000' else 1-math.cos(t*math.pi/2) if REG else t*t
            y=tip+.019+(TIP-tip-.019)*u
            z=h(tip)+(.81*v if SHORT_CRJ else 1.21*v if REG else .12*u+.05*v)
            angle=rad(55*(1-(1-t)**6) if MODEL=='crj1000' else 88*(1-(1-t)**3) if MODEL=='crj700' else 48*(1-(1-t)**3) if MODEL=='crj900' else 79*t if REG else 0)
            l=le(tip)+(front-le(tip))*(.78*u+.22*v)
            chord=(te(tip)-le(tip))*(1-.83*t)
            for sign in (1,-1):
                for j in (range(15) if sign==1 else reversed(range(15))):
                    f=.5-.5*math.cos(math.pi*j/14)
                    thick=sign*max(.005,d.naca(f,tc(y))*chord)
                    verts.append((X(l+chord*f),side*(y-thick*math.sin(angle)),z+thick*math.cos(angle)))
        if REG:
            ratio=(TIP-tip)/(max(abs(y) for _,y,_ in verts)-tip)
            verts=[(x,side*(tip+(abs(y)-tip)*ratio),z) for x,y,z in verts]
        d.mesh('Swept raked tip '+tag,verts,d.grid_faces(25,30),'white','wingtip',key)

def tail():
    base,front,back,leading,trailing,span,hs,ht,hz={
      'b78x':(6.71,52.9,63.73,62.56,66.11,9.98,55.9,62.2,6.86),
      'b779':(7.21,58.9,70.59,69.65,73.74,11.9,61.49,69.42,7.25),
      'b77f':(7.21,46.63,58.17,57.52,61.12,10.73,49.15,57.68,7.25),
      'b763f':(6.29,40.13,49.43,48.51,51.91,9.31,43.44,49.57,6.19),
      'c909':(3.91,25.26,29.57,30.04,31.96,5.25,29.44,31.97,8.12)
    }[ID]
    if NEW:
        front,back,leading,trailing,hs,ht=[s+dl for s in (front,back,leading,trailing,hs,ht)]
        if REG:base,front,back,leading,trailing,span,hs,ht,hz=3.42,L-8.52,L-3.32,L-4.1,L-1.97,4.27,L-4.56,L-1.84,FIN-.20
        if SHORT_CRJ:base,front,back,leading,trailing,span,hs,ht,hz=3.18,L-8.12,L-3.28,L-3.75,L-1.98,3.10,L-4.30,L-1.86,FIN-.17
    def ramp(a,b): return lambda z:a+(b-a)*(z-base)/(FIN-base)
    v=d.Surface(ramp(front,leading),ramp(back,trailing),lambda z:0,lambda z:.095,UP,(0,1,0))
    v.solid('Vertical fin',[base,base+.49,FIN-.34,FIN],0,.683,'blue','vstab')
    v.hinged('rudder',base+(.68 if REG else 1.21),FIN-(.68 if REG else .17),.702,rad(26),'rudder','vstab','control',(0,1,0))
    for side,tag in SIDES:
        key='trim_'+tag
        h=d.Surface(lambda y:hs+(L-(1.19 if REG else 1.85)-hs)*y/span,lambda y:ht+(L-ht)*y/span,
                    lambda y:hz+(.045 if REG else .101)*y,lambda y:.10,(0,1,0),UP,side)
        d.joint(key,h.point(.5,.4),(0,1,0),rad(5),'trim','hstab')
        h.solid('Horizontal stabilizer '+tag,[.071 if REG else .47,1.09,span],0,.679,'white','hstab',key)
        h.hinged('elevator_'+tag,.55 if REG else 1.98,span,.71,rad(22),'elevators','hstab','control',DOWN,parent=key)

def engine(side):
    s,y,z,model,diam,axial,n=ENGINE
    if REG:
        if NEW:
            d.extrude('Engine pylon aft',[(X(s+1.81),side*.78,z),(X(s+1.97),side*(1.77 if SHORT_CRJ else 1.286),z),
                      (X(s+2.86),side*(1.75 if SHORT_CRJ else 1.28),z),(X(s+3.19),side*.81,z)],(0,0,.155),'white','engine')
        else:d.extrude('Engine pylon aft',[(X(s+3.3),side*1.27,z),(X(s+3.685),side*(y-.43),z),
                (X(s+3.81),side*(y-.43),z),(X(s+3.97),side*1.27,z)],(0,0,.21),'white','engine')
        pylon=None
    else:
        r=diam/1.8542
        top=Wing().geometry()[2](y)
        pylon=[(.96*axial,z+1.054*r),(1.62*axial,z+1.296*r),(5.48*axial,top+.06),(4.08*axial,z+1.06*r)]
    jets.engine(side,installation=((X(s-.74 if X9 else s),side*y,z),model,diam,axial,n,pylon))

    if NEW:detail.plumbing((X(s),side*y,z),axial,diam/1.8542)

def demo():
    """Separate the static reverse run from retraction and maintenance."""
    jets.ground_demo()
    for ob in d.OBJECTS:
        if ob.name.startswith('Translating sleeve'):
            ob.animation_data_clear()
            for frame,amount in [(1,0),(229,0),(247,1),(283,1),(301,0)]:
                ob.location=Vector(ob['slide'])*amount
                ob.keyframe_insert('location',frame=frame)
    # Integrate fan speed. The fan never reverses direction or accelerates
    # during sleeve travel. Return to rest for the next play-through.
    keys=[(181,0),(200,.83),(206,.83),(226,.18),(247,.18),
          (260,.56),(268,.56),(282,.18),(301,.18),(313,0)]
    for r in d.RIG.values():
        if 'rpm' not in r:continue
        steps=[(3,110)]
        for (a,u),(b,v) in zip(keys,keys[1:]):
            for f in range(a+1,b+1):
                speed=u+(v-u)*(f-a-.5)/(b-a)
                steps.append(((f-1)/60,steps[-1][1]+speed))
        c.keyframe_joint(r,steps)
    return 313

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    c.SCALE=12/L
    jets.X=d.X=panels.station_x=air.X=X
    jets.HULL=air.HULL=HULL
    air.WIDE=not REG
    air.NLG,air.BASE,air.TRACK,air.WHEEL_Z,air.NOSE_Z,air.PIVOT=NLG,BASE,TRACK,R,N,kit.pivot
    air.MAIN,air.NOSE=MAIN,NOSE
    panels.UPDATED=True
    d.FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)]
    for key,rgb in dict(white=(.90,.94,.97),control=(.79,.85,.89),glass=(.035,.089,.135),
                        mask=(.015,.019,.031),trim=(.32,.40,.47),dark=(.045,.056,.072),
                        steel=(.43,.50,.54),blue=(.014,.163,.40) if not REG else (.03,.36,.39),
                        rubber=(.025,.028,.031)).items():
        d.M[key]=c.material(key,rgb,.50 if key=='steel' else 0)
    d.wheel=detail.wheel
    body()
    air.rolling_gear('nose',0,kit)
    for side,tag in SIDES:
        air.wing(side,tag,Wing())
        engine(side)
        air.rolling_gear(tag,side,kit)
        air.bay(side,tag,kit)
    tail()
    if NEW or CCF:
        detail.hardware(steering_links=CCF)
        detail.label()
        if REG:
            for tag in ('L','R'):
                if CCF:
                    # The outer hinge must clear the return on the way in without
                    # shifting the door skin away from the keel when stowed.
                    detail.set_pivot('main_door_hinge_'+tag,(0,.258 if tag=='L' else -.258,-.042))
                elif SHORT_CRJ:
                    detail.set_pivot('main_door_hinge_'+tag,(0,-.022 if tag=='L' else .022,-.022))
                d.RIG['nose_door_fwd_'+tag]['travel']=(.062 if CCF else -.04,0,-.45)
    if NEW or CCF:
        for ob in d.OBJECTS:
            if CCF and ob.name.startswith('Keel'):
                for v in ob.data.vertices:v.co.y*=.77
            if CCF and ob.name.startswith('Steering clevis'):
                cy=sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices)
                for v in ob.data.vertices:v.co.y=cy+.61*(v.co.y-cy)
            if REG and ob.name.startswith(('Moving flap track','Fixed flap track','Flap carriage')):
                for v in ob.data.vertices:v.co.z-=.062
            if (SHORT_CRJ or CCF) and ob.name.startswith('Wheel bay shoulder return'):
                for v in ob.data.vertices:v.co.y*=1.013
            if REG and ob.name.startswith('main_door_inner'):
                for v in ob.data.vertices:v.co.z-=.03
            if (MODEL in ('b772','b773') or MODEL in RANGES) and ob.name.startswith('Horizontal stabilizer'):
                # Stop the hidden inboard nose of the stabilizer aft of the
                # last vestibule. The exposed taper and outer tip stay fixed.
                cutoff=X(52.92 if MODEL in ('b772','b772er','b77l') else 63.14)
                for v in ob.data.vertices:
                    if v.co.x>cutoff:
                        v.co.x=cutoff+.028*(v.co.x-cutoff)
            if ob.name.startswith('Wing torsion') and MODEL in ('b773','b77w'):
                for v in ob.data.vertices:
                    if abs(v.co.y)<4.7:v.co.z=min(v.co.z,5.26)
            if ob.name.startswith('Entry light') and TWIN:
                for v in ob.data.vertices:v.co.z-=.215
            if SMALL and ob.name.startswith('Wheel bay shoulder'):
                for v in ob.data.vertices:v.co.z-=.032
    d.recalc_normals()
    controls=jets.jet_controls()
    if SHORT_CRJ:controls=[row for row in controls if row[0] not in ('slats','cargo_fwd')]
    if X9:controls.append(('wing_fold',c.tr('地面摺疊翼尖','Ground wingtip fold','地上での翼端折り畳み'),0))
    if FREIGHT:controls.append(('main_cargo',c.tr('主甲板貨艙門','Main deck cargo door','メインデッキ貨物扉'),0))
    le,te,h,tc,root,kink,tip,*_=Wing().geometry()
    s,y,z=ENGINE[:3]
    stations=dict(cockpit=(nose_length*.57,W*.385,Z+.19*H),windshield=(nose_length*.318,.46,Z+.155*H),
                  fuselage=(L*.26,0,Z+H*.5),wing=(le(TIP*.55)+1.7,TIP*.55,h(TIP*.55)+.29),
                  wingtip=(le(tip)+1,tip+.3,h(tip)+.15),hstab=(L*.92,TIP*.156,FIN-.14 if REG else Z+2),
                  vstab=(L*.89,0,FIN*.82),engine=(s+.71,y,z+.11),gear=(MID,TRACK/2,R))
    if TWIN:
        stations.update(cockpit=(2.59,1.58,6.19),windshield=(1.63,.57,6.29))
    anchors={k:(X(s),y,z) for k,(s,y,z) in stations.items()}
    opts=dict(wheelRadius=R*c.SCALE)
    if not REG:opts.update(unloadGear=.065,bogiePitch=kit.tilt,semiLever=MODEL=='b77w' or (not NEW and (DREAM or X9)))
    d.export_model(MODEL,MODEL,'SKY ARCHIVE / '+name,controls,anchors,demo,takeoff=opts)

if __name__=='__main__':
    build()
    if MODEL in RANGES or MODEL=='crj1000' or SHORT_CRJ:
        from export_blender_glb import export
        export()
