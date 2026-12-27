"""Antonov An-124-100, UR-82029 in the blue-tailed cargo livery.
Metres. Stations increase aft, port y positive, z measured from the apron.
Background Blender: -P tools/build_an124.py -- --stage (isolated assembly).
Dimensions, photo references and estimated mechanisms: models/blender/README.md.
"""
from pathlib import Path
import sys
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parent))
import ruslan_gear as g
from ruslan_gear import P,X,L,B,H,MAIN,FLOOR,phase,rail,SIDES,XAX,YAX,ZAX
from airframe_parts import *
from build_an8 import LABELS

# Rows are radius at the shoulder, shoulder height, keel and crown.
# A fixed foredeck sits over a U-shaped cut in the movable fairing.
J=8.058
JOIN=7.775
CUT=5.58
DECK=9.98
END=DECK+36.5
RUMP=53.68
TUBE=[
 (0,.03,4.871,4.835,4.908),(.02,.245,4.87,4.63,5.134),
 (.103,.572,4.854,4.317,5.445),(.38,1.067,4.810,3.799,5.886),
 (.827,1.557,4.781,3.384,6.269),(1.46,2.013,4.752,3.135,6.566),
 (2.56,2.572,4.745,2.987,6.957),(3.8,3.016,4.83,2.787,7.35),
 (CUT,3.426,4.973,2.435,JOIN),(6.65,3.578,5.067,2.186,8.44),
 (7.52,3.69,5.14,2.065,9.32),(J,3.748,5.19,2.035,9.781),
 (10.6,3.821,5.27,1.893,9.862),(13.86,3.84,5.31,1.698,9.877),
 (18.7,3.84,5.31,1.591,9.877),(27.,3.84,5.31,1.417,9.877),
 (31,3.84,5.31,1.355,9.877),(37,3.84,5.31,1.363,9.877),
 (41.9,3.84,5.31,1.61,9.877),(END,3.839,5.344,1.953,9.877),
 (50.46,3.687,5.696,2.584,9.869),(RUMP,3.451,6.008,3.199,9.864),
 (57.,3.087,6.495,4.05,9.795),(61.1,2.493,7.103,5.22,9.717),
 (64.85,1.59,7.822,6.556,9.616),(67.76,.67,8.452,7.835,9.529),
 (68.76,.259,8.808,8.462,9.25),(L,.026,8.957,8.928,8.983)]
@lru_cache(None)
def dims(s):
    return c.profile(TUBE,s)
def fade(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)
def block(name,a,b,l,r,z,h,m='steel',part='fuselage',key=None):
    mesh(name,[P(s,y,t) for s in (a,b) for y,t in ((l,z),(r,z),(r,h),(l,h))],
         grid_faces(2,4),m,part,key,False)
def path(name,pts,r,color,part='fuselage',key=None):
    rail(name,[P(*v) for v in pts],r,color,part,key)
def plate(name,coords,mat,key=None,part='fuselage'):
    mesh(name,[P(*v) for v in coords],[tuple(range(len(coords)))],mat,part,key,False)
def pin(name,a,b,r,mat='steel',key=None,part='fuselage',n=14):
    rod(name,P(*a),P(*b),r,mat,part,key,n)
def vals(a,b,step,knots=()):
    rows=sorted(set([a,b]+[s for s in knots if a<s<b]))
    return [x for u,v in zip(rows,rows[1:]) for x in span(u,v,math.ceil((v-u)/step))[:-1]]+[b]
def station(a,b,step=.23):
    return vals(a,b,step,[row[0] for row in TUBE])
def power(s):
    return 2+(3.157+3.36*fade((s-5.1)/2.8)*(1-fade((s-9.12)/2.84)))*fade((s-2.3)/5.2)*fade((60-s)/8)
def top(s,y):
    w,z,b,t=dims(s)
    return z+(t-z)*math.sqrt(max(0,1-(y/w)**2))
def under(s,y):
    w,z,b,t=dims(s)
    return z-(z-b)*math.sqrt(max(0,1-abs(y/w)**power(s)))
def breadth(s,h):
    w,z,b,t=dims(s)
    if h>=z:return w*math.sqrt(max(0,1-((h-z)/(t-z))**2))
    return w*max(0,1-((h-z)/(z-b))**2)**(1/power(s))
def wall(s,z,j,ds=.0):
    return P(s,j*(breadth(s,z)+ds),z)

def configure():
    from build_an70 import configure as base
    base()
    c.SCALE=12/L
    d.X=X
    for k,rgb in dict(primer=(.247,.302,.171),ramp=(.21,.32,.153),letters=(.026,.146,.425),
                      sky=(.045,.332,.728),fairing=(.823,.876,.923),crown=(.826,.873,.92),
                      liner=(.461,.457,.401),orange=(.89,.207,.038),window=(.016,.065,.103),
                      seal=(.019,.026,.042),decal=(.932,.961,.987)).items():
        d.M[k]=c.material(k,rgb,.19)

def stencil(text,project,color,part='fuselage',key=None):
    """Map the built-in Blender typeface into skin-local coordinates."""
    font=bpy.data.curves.new('Stencil','FONT')
    font.body=text
    font.resolution_u=3
    ob=bpy.data.objects.new('Stencil',font)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.update()
    tmp=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    src=tmp.to_mesh()
    x,y=zip(*[v.co.xy for v in src.vertices])
    x0,y0=min(x),min(y)
    dx,dy=max(x)-x0,max(y)-y0
    mesh('Identity '+text,[project((a-x0)/dx,(b-y0)/dy) for a,b in zip(x,y)],
         [tuple(p.vertices) for p in src.polygons],color,part,key,False)
    tmp.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(font)

def mark(text,s,z,width,height,j,ink='letters',key=None):
    stencil(text,lambda u,v:wall(s+j*((u-.5)*width+.14*height*v),z+height*v,j,.026),ink,key=key)

# Match the visual stripe datum on the blue-tail UR-82029 photograph.
def belt(s):
    return c.profile([(0,4.326,.057),(.1,4.319,.067),(.45,4.384,.086),
        (1.5,4.471,.118),(4.5,4.579,.129),(8.,4.6,.126),
        (44.,4.6,.126),(49.,4.681,.126),(55.,5.327,.117),(60.,6.369,.094) ],s)
def surface(s,z,j,pad=0):
    return wall(s,z,j,pad)
def band(a,b,j,k=None):
    ss=station(a,b,.15 if b<11 else .37)
    for lo,hi,color in [(-1.6,-1.15,'decal'),(-1,1,'letters'),(1.13,1.58,'decal')]:
        strip('Waist stripe',[[surface(s,z+dy*dz,j,.012) for dy in (lo,(lo+hi)*.5,hi)]
            for s in ss for z,dz in [belt(s)]],color,'fuselage',k)

# At the visor the lower and upper decks split. The cockpit is fixed;
# the airframe under the centre windshield is a separate rotating shell.
def fore(s,j,a,h=0):
    w,z,b,t=dims(s)
    if a<0:
        y=w*cos(a)
        if s>4.5 and y<2.7:
            mix=fade((s-4.5)/3.02)*fade((2.7-y)/.916)
            z1=under(s,y)*(1-mix)+g.chin(s,y)*mix
        else:z1=under(s,y)
    else:
        stop=pi/2 if s<=CUT else math.asin(min(1,(JOIN-z)/(t-z)))
        y=w*cos(a*stop)
        z1=z+(t-z)*sin(a*stop)
    return P(s,j*(y+h*cos(a if a<0 else a*pi/2)),z1+h*sin(a if a<0 else a*pi/2))
def edge(s,j,y):
    return fore(s,j,-math.acos(min(1,y/dims(s)[0])))
def split(s,j):
    return fore(s,j,1)
def crown(u,h,j,margin=0):
    w,z,_,t=dims(J)
    a=(h-JOIN)/(t-JOIN)
    # Horizontal slices. The canopy grows out of the deck cut rather than
    # a second, intersecting ellipsoid over the cargo nose.
    y0=breadth(J,h)
    ab=math.sqrt(max(.0,1-a*a))
    s=J-(J-CUT)*(1-.26*a)*ab*cos(u)
    y=y0*sin(u)
    if a<.48:
        side=split(J-(J-CUT)*cos(u),1).y
        y+=(side-breadth(J,JOIN)*sin(u))*(1-fade(a/.48))
    return P(s-margin*cos(u),j*(y+margin*sin(u)),h)
def cockpit(j):
    # A broad windshield, the angled intermediate glass and rear quarter.
    fn=lambda u,h,pad:crown(u,h,j,pad)
    strip('Flight deck crown',[[fn(u,JOIN+.017+(dims(J)[3]-JOIN-.017)*sin(q),0)
          for u in span(0,pi/2,56)] for q in span(0,pi/2,44)],'white','cockpit')
    strip('Brow gasket',[[fn(u,h,0) for u in span(0,pi/2,56)]
         for h in (JOIN+.017,JOIN+.046)],'slate','cockpit')
    for corners in [
       [(.026,8.698),(.402,8.669),(.379,9.174),(.032,9.204)],
       [(.452,8.661),(.603,8.626),(.581,9.157),(.422,9.169)],
       [(.646,8.61),(.903,8.51),(.922,9.08),(.628,9.146)]]:
        pane('An-124 windscreen',fn,corners,'windshield',radius=.107,off=.014,color='window')
    rail('Blade arm',[fn(u,h,pad) for u,h,pad in [(.089,8.619,.026),(.066,8.76,.036),(.084,9.085,.034)]],
           .012,'steel','windshield')
    rail('Wiper blade',[fn(.087,h,.036) for h in span(8.732,9.13,7)],.014,'seal','windshield')
    y=.633*j
    oval('Flight seat',P(7.54,y,8.387),(.383,.32,.112),'slate','cockpit')
    oval('Backrest',P(7.92,y,8.674),(.118,.33,.477),'slate','cockpit')
    if j>0:
        block('Upper deck',6.507,10.45,-1.52,1.52,7.915,7.977,'dusk','cockpit')
        block('Glareshield',6.24,6.87,-1.273,1.273,8.03,8.552,'ink','cockpit')
        block('Forward ceiling',6.9,9.84,-1.411,1.411,7.23,7.37,'primer')
        for i in range(8):
            y=-1.05+.3*i
            block('Instrument group',6.872,6.9,y-.114,y+.114,8.269,8.47,'glass','cockpit')

def visor(j):
    k='visor'
    # The chin, ring frames and forward wheel wells move together.
    ss=station(0,J-.006,.106)
    rows=vals(0,J-.006,.12,[0.02,.053,.103,.154,.24,.36,CUT,g.N0])
    strip('Upper visor',[[fore(s,j,a) for a in span(0,1,35)] for s in rows],'white','fuselage',k)
    strip('Upper lining',[[fore(s,j,a,-.044) for a in span(0,1,23)]
                  for s in rows if s>.24],'liner','fuselage',k)
    strip('Brow return',[[fore(s,j,1,h) for h in (-.047,0)] for s in station(CUT,J-.006,.05)],
          'steel','fuselage',k)
    for a,b,m in [(0,g.N0-.01,'white'),(g.N0-.01,J-.006,'white')]:
        ss=vals(a,b,.133,[.02,.053,.103,.155,.24,.38,.56,1,3,6,7])
        strip('Chin skin',[[fore(s,j,t) for t in span(-math.acos(1.78/dims(s)[0]) if a else -pi/2,0,36)]
                     for s in ss],m,'fuselage',k)
        strip('Chin lining',[[fore(s,j,t,-.048) for t in span(-math.acos(1.83/dims(s)[0]) if a else -pi/2,0,24)]
                     for s in ss if s>.24],'primer','fuselage',k)
    strip('Divider',[[P(s,j*y,g.chin(s,y)) for y in span(0,.234,4)] for s in span(g.N0-.01,g.N1,12)],
             'fairing','fuselage',k)
    if j>0:
        pin('Radome centre',(0,0,4.871),(.027,0,4.871),.048,'white',k)
        pin('Structural beam',(.45,0,4.53),(.45,0,5.092),.182,'liner',k)
    for s in (1.1,1.65,2.23,2.88,3.54,4.283,5.037,5.77,6.54,7.252,7.731):
        a=-pi/2 if s<g.N0-.04 else -math.acos(1.851/dims(s)[0])
        rail('Visor ring',[fore(s,j,t,-.085) for t in span(a,0,19)[:-1]+span(0,1,20)],
             .048,'primer','fuselage',k)
    for a in (-.473,-.18,.22,.477,.74):
        rail('Frame stringer',[fore(s,j,a,-.079) for s in station(.86,J-.105,.25)],
             .026,'steel','fuselage',k)
    rail('Nose cap seam',[fore(.824,j,t,.004) for t in span(-pi/2,0,36)[:-1]+span(0,1,36)],.007,'alloy','fuselage',k)
    for a in (.085,.397,.721,.999):
        rail('Lightning diverter',[fore(s,j,a,.004) for s in span(.064,.815,20)],.006,'silver','fuselage',k)
    # Radome stripe crosses the centreline. Use the inverse lower
    # section so no centre patch floats in front of the radome.
    def face(u,h):
        a,b=0.,.384
        for _ in range(23):
            s=(a+b)*.5
            z,dz=belt(s)
            if dims(s)[2]>z+h*dz:a=s
            else:b=s
        s=b+(.384-b)*u*u
        z,dz=belt(s)
        return P(s-.011*(1-u),j*(breadth(s,z+h*dz)*min(1,60*u)+u*.012),z+h*dz)
    for lo,hi,color in [(-1.6,-1.15,'decal'),(-1,1,'letters'),(1.13,1.58,'decal')]:
        strip('Radome ribbon',[[face(u,v) for v in span(lo,hi,3)] for u in span(0,1,16)],color,'fuselage',k)
    band(.384,J-.008,j,k)
    for s in (2.22,2.83):
        z=5.115
        q=wall(s,z,j)
        rail('Probe',[q,q+Vector((.144,j*.256,0)),q+Vector((.481,j*.338,.031))],
             .018,'steel','fuselage',k)
    oval('Chin lamp',fore(3.191,j,-1.015),(.113,.137,.066),'control','fuselage',k)

def hinge():
    # Hinge and arms sit along the foredeck brow. Re-check the swept
    # volume of both wheel well shells after every change to their mount.
    joint('visor',VAX,YAX,VANG,'loading','fuselage',
          motion=[*phase(0,17,170),(1,1)])
    for j,t in SIDES:
        visor(j)
        cockpit(j)
        lifting(j,t)
        g.nose(t,j,'visor')


# The upright forward pressure ramp unfolds into a bridge above the two
# kneeling nose units. A pair of leaves then concertinas down to the apron.
def phase1(a,b):
    return [(0,0),*phase(a,b)]+([(1,1)] if b<60 else [])

def bridge():
    p=P(DECK,0,FLOOR)
    a,b,h=4.19,3.95,3.77
    main='platform'
    joint(main,p,YAX,pi/2-g.ANGLE,'loading','fuselage',motion=phase1(45,51))
    joint('middle',p+Vector((-.007,0,a)),YAX,rad(188),'loading','fuselage',main,
          motion=[(0,0),*phase(51,58,64),(1,1)])
    joint('tread',p+Vector((-.105,0,a-b)),YAX,-pi,'loading','fuselage','middle',
          motion=[(0,0),*((t,u-.115*sin(pi*u)**2) for t,u in phase(51,58,64)),(1,1)])
    joint('toe',p+Vector((-.12,0,a-b+h)),YAX,0,'loading','fuselage','tread',motion=phase1(58,60))
    d.RIG['toe']['travel']=(0,0,.6256)

    def deck(k,direction,z,x,length,dy,width,deep):
        # Keep the pressure side smooth. Pressings, cross bars, wear
        # strips and locating pins belong to their own moving sections.
        def side(u):return DECK-x-direction*u
        def along(v):return FLOOR+z+direction*v
        def pad(name,l,r,u,v,top,bottom,mat):
            block(name,side(top),side(bottom),l,r,along(u),along(v),mat,key=k)
        pad('Load deck',-width,width,.046,length-.049,0,.023,'alloy')
        for j in (-1,1):
            for y in (.245,.66,1.13,1.64,2.23,2.69):
                pad('Skid',j*y,j*(y+.073),.05,length-.05,-.005,.005,'steel')
            pad('Edge stripe',j*(width-.134),j*width,.051,length-.051,-.005,.002,'orange')
        for y in span(-width+.041,width-.041,11):
            pad('Floor stiffener',y-.018,y+.018,dy,length-.06,.022,deep,'ramp')
        for u in span(dy,length-.104,8):
            pad('Floor beam',-width+.05,width-.05,u,u+.032,.018,deep-.004,'primer')
        for j in (-1,1):
            pad('Sill',j*width,j*(width-.04),dy,length-.053,.003,deep,'ramp')
            for u in span(.133,length-.133,7):
                pin('Stop lug',(side(.027),j*width,along(u)),(side(.027),j*(width+.026),along(u)),.021,'steel',k)
    deck(main,1,0,0,a,.454,3.142,.082)
    deck('middle',-1,a,-.014,b,.05,3.086,.048)
    deck('tread',1,a-b,-.196,h,.051,3.034,.044)
    # The extension slides under the last member before folding.
    for j in range(8):
        y=(j-3.5)*.749
        mesh('Ramp tongue',[P(DECK+u,v,FLOOR+a-b+h+dz)
             for v in (y-.359,y+.359) for u,dz in ((.118,-1.428),(.142,-1.428),(.144,-.7),(.126,-.011),(.112,-.011))],
             grid_faces(2,5),'steel','fuselage','toe',False)
        for v in [y-.366,y+.366]:
            block('Toe slide',DECK+.105,DECK+.162,v-.006,v+.006,
                    FLOOR+a-b+h-1.5,FLOOR+a-b+h-.055,'primer',key='tread')
        for x in (1.317,.374,.093):
            block('Keeper strap',DECK+.099,DECK+.108,y-.371,y+.371,
                  FLOOR+a-b+h-x-.026,FLOOR+a-b+h-x+.026,'steel',key='tread')
    for name,ax,z,k,w in [('Threshold',0,0,main,3.133),('Deck pin',.007,a,'middle',3.062),
                          ('Tread pin',.105,a-b,'tread',3.031)]:
        pin(name,(DECK+ax,-w,FLOOR+z),(DECK+ax,w,FLOOR+z),.036,'steel',k,n=24)
        for y in span(-w+.103,w-.103,8):
            pin('Ramp knuckle',(DECK+ax,y-.066,FLOOR+z),(DECK+ax,y+.066,FLOOR+z),.042,'ramp',k,n=22)
    # Recessed sill and ceiling
    block('Forward sill',DECK+.055,DECK+.62,-3.22,3.22,FLOOR-.04,FLOOR,'slate')
    block('Header',J+.186,DECK+1,-2.175,2.175,7.094,7.21,'primer')
    for side in (-1,1):
        path('Curtain guide',[(J+.19,2.126*side,7.047),(DECK+.98,2.126*side,7.047)],.029,'steel')
        # Moving roller at the edge of the main bridge.
        for y in (2.795,2.963):
            pin('Threshold roller',(DECK-.047,y*side,FLOOR+.946),
                  (DECK-.047,(y+.1)*side,FLOOR+.946),.043,'steel','platform')



# Lower lobe. Fair the double-bubble section out around the rotating
# shutters. Lower recesses are real gaps in the skin, not overlays.
FA=17.62
FB=44.42
def bulge(s):
    return fade((s-FA)/(g.M0-FA))*fade((FB-s)/(FB-g.M1))
def front_z(s,y):
    w=fade((2.7-abs(y))/.916)*(1-fade((s-g.F1-.022)/3.22))
    return under(s,y)*(1-w)+g.chin(s,y)*w
def apron(j):
    # Flush socket around each jack with a round hole for its pad.
    def shell(name,lo,hi,y0,y1):
        strip(name,[[P(s,y*j,front_z(s,y)) for y in span(y0,y1,14)]
              for s in station(lo,hi,.174)],'fairing','fuselage')
    lo,hi=10.221,10.925
    y0,y1=1.787,2.491
    shell('Cheek',J+.006,lo,y0,y1)
    shell('Keel',g.F1+.022,hi,0,y0)
    shell('Keel',g.N1+.014,g.F1+.022,0,.233)
    shell('Pad rear',hi,FA,0,y1)
    a,b=(lo+hi)/2,(y0+y1)/2
    def pad(u,r,h=None):
        s,y=a+r*cos(u),b+r*sin(u)
        return P(s,j*y,front_z(s,y) if h is None else h)
    def boundary(u):return .352/max(abs(sin(u)),abs(cos(u)))
    angles=span(0,tau,48)[:-1]
    strip('Pad socket',[[pad(u,.34+(boundary(u)-.34)*t) for u in angles]
          for t in (0,.5,1)],'fairing','fuselage',closed=True)
    strip('Pad sleeve',[[pad(u,.34,h) for u in angles] for h in (None,2.474)],
          'primer','gear',closed=True)
    strip('Pad hood',[[pad(u,r,2.474) for u in angles] for r in (.34,.158)],'slate','gear',closed=True)
    # Maintain tangent continuity into the sharply-rounded corner at the
    # outer face. Blend by height to avoid a crease at the plate joint.
    def end(s,h):
        a,b=2.7,dims(s)[0]
        for _ in range(22):
            y=(a+b)/2
            if front_z(s,y)<h:a=y
            else:b=y
        return (a+b)/2
    strip('Lower shoulder',[[P(s,j*y,front_z(s,y)) for y in span(y1,end(s,FLOOR),28)]
          for s in station(J+.006,FA,.132)],'fairing','fuselage')
    strip('Front sidewall',[[wall(s,z,j) for z in span(FLOOR,dims(s)[1],23)]
          for s in station(J+.006,9.91,.15)],'white','fuselage')

def shoulder(j,through):
    s0=9.91
    # Leave an opening for the fold-down entry stair on the left.
    windows=[(s0,through,FLOOR,None)]
    if j==1:
        windows=[(s0,11.1625,FLOOR,None),(11.1625,12.2375,4.505,None),
                 (12.2375,through,FLOOR,None)]
    for a,b,z0,z1 in windows:
        strip('Pressure shell',[[wall(s,z,j) for z in span(z0,dims(s)[1],23)]
              for s in station(a,min(FA,b),.225)],'white','fuselage')
    strip('Upper shell',[[P(s,w*j*cos(t),z+(cap-z)*sin(t)) for t in span(0,pi/2,47)]
          for s in station(J+.006,through,.308) for w,z,_,cap in [dims(s)]],'white','fuselage')
    if through>FA:pods(j)
    if j==1:
        band(J+.007,11.1625,j)
        band(12.2375,FA,j)
        patch('Stripe over sill',lambda s,z,h:wall(s,z,j,h),11.1625,12.2375,4.505,4.726,
              'letters','fuselage',off=.012,ns=10,nt=5)
    else:band(J+.007,FA,j)
    if through>FB:band(FB,through,j)

def pods(j):
    # Normal wall from the crown to a low crease, progressively widening
    # to clear the rolling shutters. Their shoulders pass BEHIND this wall.
    def side(s,u):
        w,z,_,_=dims(s)
        f=bulge(s)
        h=z+(FLOOR-z)*u
        y1,z1=c.profile([(0,3.84,5.31),(.145,4.117,4.977),(.35,4.894,4.633),
               (.49,5.167,4.209),(.721,5.317,3.413),(.88,5.295,2.882),
               (1.,g.EDGE+.043,g.ELEV-.009)],u)
        return wall(s,h,j).lerp(P(s,j*y1,z1),f)
    ss=vals(FA,END,.312,[g.M0,g.M1,FB])
    for a,b,mat in [(0,.357,'white'),(.357,1,'fairing')]:
        strip('Wheel blister',[[side(s,u) for u in span(a,b,23)] for s in ss],mat,'fuselage')
    # The stripe follows the curvature of the blister, even at its crest.
    for lo,hi,color in [(-1.6,-1.15,'decal'),(-1,1,'letters'),(1.13,1.58,'decal')]:
        def mark_at(s,dz):
            z,d=belt(s)
            a,b=0,1
            for _ in range(19):
                u=(a+b)/2
                if side(s,u).z>z+d*dz:a=u
                else:b=u
            return side(s,u)+Vector((0,.015*j,.009))
        strip('Pod stripe',[[mark_at(s,dz) for dz in span(lo,hi,7)] for s in ss if s<=FB],color,'fuselage')
    def inner(s,u):
        y=u*g.LOW
        return P(s,j*y,under(s,y)*(1-bulge(s))+(g.lower_z(g.LOW)+.061*(1-u**3))*bulge(s))
    strip('Belly',[[inner(s,u) for u in span(0,1,18)] for s in ss],'fairing','fuselage')
    def skirt(s,u):
        v=bulge(s)
        y=g.LOW+(breadth(s,FLOOR)-g.LOW)*u
        if u<.365:q=g.lower(j,s,g.LOW+u/.365*(g.JOIN-g.LOW))
        else:
            r=(u-.365)/.635
            q=g.roll(j,s,r*g.CUT)+Vector((0,j*.043,-.009))*r**5
        return P(s,y*j,under(s,y)).lerp(q,v)
    for a,b in [(FA,g.M0-.005),(g.M1+.005,END)]:
        strip('Blister keel',[[skirt(s,u) for u in vals(0,1,.018,[.365])]
               for s in vals(a,b,.232,[FB])],'fairing','fuselage')
    for s in (g.M0,g.M1):
        strip('Arch seal',[[P(u,j*y,z) for y,z in [(g.EDGE+.043,g.ELEV-.008),(g.EDGE+.074,g.ELEV+.08)]]
              for u in (s-.04,s+.04)],'dusk','fuselage')

def barrel(j,t,front):
    apron(j)
    through=FA if front else END
    shoulder(j,through)
    decor(j,through)



# Keep lift cylinders coplanar with the side pivots. The sleeve swings
# about the fixed aft pin, the piston eye follows the visor exactly.
VAX=P(5.716,0,8.406)
VANG=-rad(114)
def lifting(j,t):
    base=P(8.65,j*3.345,3.37)
    tip=P(7.986,j*3.345,5.81)
    v=tip-base
    e=v.normalized()
    swing,stroke=[],[]
    for u,f in phase(0,17,170):
        w=VAX+Matrix.Rotation(f*VANG,3,YAX)@(tip-VAX)-base
        swing.append((u,math.atan2(w.x*v.z-w.z*v.x,w.dot(v))))
        stroke.append((u,w.length-v.length))
    swing.append((1,swing[-1][1]))
    stroke.append((1,stroke[-1][1]))
    key='hoist_'+t
    joint(key,base,YAX,1,'loading','fuselage',motion=swing)
    k0=key
    for i in range(4):
        key=k0 if i==0 else k0+str(i)
        if i:
            joint(key,base,YAX,0,'loading','fuselage',k0,motion=stroke)
            d.RIG[key]['travel']=tuple(e*(i/3))
        ax=e.orthogonal().normalized()
        ay=e.cross(ax)
        r=.074-.016*i
        a,b=.119+.061*i,v.length-.52+.15*i
        strip('Lift cylinder',[[base+e*dq+(cos(u)*ax+sin(u)*ay)*rr for u in span(0,tau,20)[:-1]]
              for dq,rr in [(a,r-.011),(a,r),(b-.05,r),(b-.049,r+.009),(b,r+.009),(b,r-.011),(a,r-.011)]],
              ['primer','alloy','steel','chrome'][i],'fuselage',key,True)
    for name,p,s,k in [('Lift eye',base,8.65,k0),('Rod end',tip,7.986,key)]:
        rod(name,p-Vector(YAX)*.066,p+Vector(YAX)*.066,.084,'steel','fuselage',k,20)
        anchor='visor' if k==key else None
        y=3.345*j
        pin('Lift bearing',(s,y-j*.084,p.z),(s,y+j*.092,p.z),.036,'chrome',anchor)
        q=breadth(s,p.z)
        block('Side bracket',s-.056,s+.056,y+.075*j,j*(q-.05),p.z-.078,p.z+.078,'primer',key=anchor)
    # Recessed upper-deck brow and a radial rib attached to the rotating cap.
    rail('Visor hinge arm',[VAX+Vector((0,j*.222,0)),P(5.37,.222*j,7.666),P(5.09,.222*j,7.542)],
         .046,'steel','fuselage','visor')
    pin('Brow pin',(5.716,.009*j,8.406),(5.716,.361*j,8.406),.049,'slate','visor')
    pin('Brow socket',(5.716,.324*j,8.406),(6.24,.324*j,8.401),.043,'white')
    # The underside of the fixed bridge is visible with the nose raised.
    def deck(s):
        return c.profile([(5.84,.06,7.916),(6.28,1.119,7.783),(7.15,2.062,7.603),
            (8.059,2.76,7.437),(8.82,3.003,7.262),(10.28,3.123,7.186)],s)
    strip('Brow soffit',[[P(s,j*y*w,h+.125*y**4) for y in span(0,1,20)]
           for s in station(5.84,10.28,.132) for w,h in [deck(s)]],'primer','cockpit')
    strip('Brow skirt',[[P(s,j*w,z) for z in span(h+.125,8.175-.32*fade((s-7.33)/1.93),8)]
           for s in station(5.84,10.28,.132) for w,h in [deck(s)]],'primer','cockpit')
    for y in (.4,1.02):
        path('Ceiling girder',[(s,j*y,deck(s)[1]-.025) for s in span(6.57,10.22,14)],.035,'steel')
    path('Soffit edge',[(s,j*(deck(s)[0]-.054),deck(s)[1]+.09)
          for s in span(6.12,10.28,28)],.066,'slate')



def stair():
    # Port door B. Folding door and the separate sliding ladder described
    # in the airframe manual, not a solid hatch rotating through the skin.
    a,b=11.1745,12.2255
    pivot=P(11.7,3.346,FLOOR)
    k='crew'
    phi=rad(141)
    joint(k,pivot,XAX,-phi,'cabin_doors','fuselage',motion=[*phase(0,43),(1,1)])
    z0,z1=FLOOR+.041,4.49
    fn=lambda s,z,d:wall(s,z,1,d)
    for h,mat in [(0,'white'),(-.036,'primer')]:
        patch('Airstair skin',fn,a,b,z0,z1,mat,'fuselage',k,h,8,22)
    for x in (a,b):
        strip('Door edge',[[fn(x,z,h) for h in (0,-.036)] for z in span(z0,z1,22)],'steel','fuselage',k)
    for z in (z0,z1):
        strip('Door edge',[[fn(s,z,h) for h in (0,-.036)] for s in span(a,b,8)],'steel','fuselage',k)
    patch('Airstair stripe',fn,a,b,4.474,4.49,'letters','fuselage',k,.012,8,2)
    rail('Door rim',[fn(a,z,.008) for z in span(z0,z1,24)]+[fn(b,z,.008) for z in span(z1,z0,24)]
        +[fn(a,z0,.008)],.011,'steel','fuselage',k)
    rail('Hand latch',[fn(x,3.373,.033) for x in (11.92,12.096)],.023,'steel','fuselage',k)
    pin('Stair axis',(a,3.346,FLOOR),(b,3.346,FLOOR),.034,'slate',k)
    for s in (a-.012,b+.012):
        strip('Door reveal',[[P(s,y,z) for y in (3.044,breadth(s,z))] for z in span(FLOOR,4.505,25)],'primer','fuselage')
    block('Door lintel',a-.012,b+.012,3.046,3.774,4.505,4.55,'primer')
    # Rectangular treads are horizontal when the sill is lowered.
    def step(s,y,z,w,m,key):
        v=Vector((0,cos(phi),sin(phi)))*.073
        u=Vector((0,-sin(phi),cos(phi)))*.014
        mesh('Ladder step',[P(x,y,z)+i*v+e*u for x in (s-w,s+w) for i,e in
              [(-1,-1),(-1,1),(1,1),(1,-1)]],grid_faces(2,4),m,'fuselage',key,False)
    for side in (-1,1):
        s=11.7+side*.424
        path('Stair frame',[(s,3.294,2.704),(s,3.294,4.426)],.031,'primer',key=k)
        for z in (2.96,3.441,3.9,4.397):
            pin('Backing web',(s,3.294,z),(s,breadth(s,z)-.025,z),.025,'steel',k)
        path('Stair grab',[(s,3.265,2.85),(s,2.869,3.024),(s,2.869,4.151),
             (s,3.265,4.38)],.019,'gold',key=k)
    for z in span(2.89,4.356,6):
        step(11.7,3.317,z,.423,'alloy',k)
    q='extension'
    joint(q,pivot,XAX,0,'cabin_doors','fuselage',k,motion=phase1(43,60))
    ext=(FLOOR-.004-(3.153-pivot.y)*sin(phi))/(-cos(phi))-(4.435-FLOOR)
    d.RIG[q]['travel']=(0,0,ext)
    for side in (-1,1):
        s=11.7+.341*side
        block('Ladder runner',s-.016,s+.016,3.107,3.153,2.75,4.435,'steel',key=q)
        for z in (3.019,4.223):
            block('Runner stop',s-.033,s+.033,3.206,3.28,z-.028,z+.028,'primer',key=k)
    for z in span(2.917,4.353,6):step(11.7,3.129,z,.34,'steel',q)



def hatch(s,z,w,h,j):
    # Inspection hatches and emergency exits are engraved, not false
    # swinging panels. An emergency exit on the far side has a porthole.
    corners=[(s-w/2,z),(s+w/2,z),(s+w/2,z+h),(s-w/2,z+h)]
    pp=[]
    for i,b in enumerate(corners):
        a,b,c=Vector(corners[i-1]),Vector(b),Vector(corners[(i+1)%4])
        u,v=b.lerp(a,.14),b.lerp(c,.14)
        pp.extend(u.lerp(b,t).lerp(b.lerp(v,t),t) for t in span(0,1,7))
        pp.extend(b.lerp(c,t) for t in span(.14,.86,6)[1:-1])
    rail('Access panel',[wall(x,t,j,.008) for x,t in pp+[pp[0]]],.009,'steel')
    rail('Latch',[wall(s+d,z+.258,j,.022) for d in (-.117,.046)],.017,'slate')
def port(s,z,j,r=.13,h=.13):
    strip('Cabin port',[[wall(s+r*size*cos(u),z+h*size*sin(u),j,.012)
          for u in span(0,tau,26)[:-1]] for size in (1,.65,.31,.033)],'window','fuselage',closed=True,caps=False)
    rail('Port gasket',[wall(s+r*cos(u),z+h*sin(u),j,.013) for u in span(0,tau,26)],.014,'steel')
def decor(j,end):
    if j==1:
        hatch(9.1,3.59,1.205,.80,j)
        port(9.1,4.033,j,.125,.132)
        port(11.7,8.256,j,.137,.105)
    else:
        hatch(11.70,7.432,1.4,.85,j)
        port(11.70,7.988,j)
    for dz,col in [(0,'gold'),(.19,'sky')]:
        patch('Flag',lambda s,z,h:wall(s,z,j,h),8.18,8.934,7.842+dz,8.032+dz,
              col,'fuselage',off=.014,ns=4,nt=5)
    for text,s,z,w,h in [('INTERNATIONAL  CARGO',11.25,7.126,5.415,.256),
                        ('TRANSPORTER',11.25,6.698,3.309,.272)]:
        mark(text,s,z,w,h,j)
    # The historic telephone numbers and address in the photographic
    # references are not intended as operative contact details.
    mark('ANTONOV 124-100',9.663,4.537,2.749,.124,j,'decal')
    mark('ANTONOV',11.544,5.736,2.435,.278,j)
    mark('DESIGN  BUREAU',11.544,5.43,2.427,.179,j)
    for r in (.245,.39):
        rail('Charter medallion',[wall(9.53+r*cos(u),5.71+r*sin(u),j,.024) for u in span(0,tau,34)],.013,'sky')
    mark('AN',9.53,5.631,.33,.151,j,'sky')
    for i in range(12):
        u=i*tau/12
        rail('Medallion ray',[wall(9.53+r*cos(u),5.71+r*sin(u),j,.024) for r in (.28,.347)],.017,'sky')
    patch('Safety code',lambda s,z,h:wall(s,z,j,h),14.39,14.963,5.785,6.09,'gold','fuselage',off=.015)
    for z,w in [(6.015,.311),(5.924,.442),(5.849,.38)]:
        rail('Caution line',[wall(14.675+x*w,z,j,.021) for x in (-.5,.5)],.021,'ink')
    for x in (14.082,14.452):
        for z in (4.757,4.934):
            pin('Pitot root',(x,j*3.808,z),(x-.031,j*4.01,z),.034,'steel')
            pin('Sensor',(x-.031,j*4.01,z),(x-.335,j*4.01,z),.017,'slate')
    if end<=FA:return
    for s in (23.21,30.492):
        port(s,5.863,j,.128,.125)
    hatch(38.57,7.844,.92,.51,j)
    port(38.57,8.132,j,.113,.086)
    port(44.28,8.125,j,.134,.128)
    port(46.117,5.81,j,.096,.215)
    if j>0:
        a,b=20.329,.301
        path('Dorsal hatch',[(a+ds,y,top(a+ds,y)+.008) for ds in (-b,b)
            for y in span(-.371*ds/b,.371*ds/b,12)]+[(a-b,.371,top(a-b,.371)+.008)],.015,'steel')
def chin_titles():
    # The underside stencil reads upright when the cargo nose is lifted.
    for text,s,width,h,color in [('ANTONOV',3.717,2.892,.391,'letters'),('DESIGN  BUREAU',4.226,2.29,.167,'sky'),
                 ('INTERNATIONAL  CARGO',4.902,2.973,.201,'letters'),('TRANSPORTER',5.193,1.871,.209,'letters')]:
        def proj(u,v):
            p=edge(s-h*v,1 if u>.5 else -1,width*abs(u-.5))
            return p+Vector((0,0,-.018))
        stencil(text,proj,color,key='visor')

def hold(through):
    if through==END:through-=.044
    # 6.40 m clear cargo floor and 4.40 m ceiling. The forward pressure
    # ramp folds into the first 240 mm of the bay, clear of cargo rails.
    block('Hold floor',DECK+.62,through,-3.20,3.20,FLOOR-.033,FLOOR,'alloy')
    start=10.253
    for j,t in SIDES:
        # The actual cargo hold is not a box. Shape both liners up and in
        # around the overhead crane tracks, as viewed from the nose.
        contour=[(3.22,2.65),(3.28,3.147),(3.338,4.468),(3.343,5.112),
                 (3.175,5.756),(2.881,6.302),(2.24,7.077)]
        for a,b in ((start,11.12),(12.28,through)) if j>0 else ((start,through),):
            strip('Side lining',[[P(s,j*y,z) for y,z in contour[:3]] for s in (a,b)],'primer','fuselage')
        for a,b in [(start,11.12),(11.12,12.28),(12.28,through)]:
            strip('Quilted liner',[[P(s,j*y,z) for y,z in contour[2:]] for s in (a,b)],'liner','fuselage')
        for s in span(start+.029,through-.154,round((through-start)/.97)):
            curve=contour[2:] if j>0 and 11.05<s<12.36 else contour
            path('Cargo rib',[(s,j*(y-.022),z) for y,z in curve],.027,'steel')
            if curve is contour:
                pin('Tie down',(s,3.239*j,2.858),(s,3.264*j,3.154),.047,'steel',n=8)
            if s<12.26:continue
            pin('Bay light',(s-.136,3.113*j,5.785),(s+.127,3.113*j,5.785),.049,'decal',n=8)
        for z in (5.163,5.238,5.313):
            path('Hydraulic line',[(start,j*3.147,z),(through,j*3.147,z)],.023,'seal')
        block('Beam',start,through,j*1.675,j*1.775,7.072,7.32,'steel')
        block('Hoist track',start,through,j*1.611,j*1.839,7.052,7.094,'primer')
        for y in (.446,1.481,2.495):
            block('Floor channel',start,through,j*(y-.083),j*(y+.083),2.645,2.658,'slate')
            block('Floor runner',start,through,j*(y-.057),j*(y+.057),2.655,2.671,'alloy')
        block('Edge line',start,through,j*3.021,j*3.091,2.647,2.657,'gold')
        for s in (13.71,through-2.16):
            if s<=12.92:continue
            # Two travelling hoists on each longitudinal rail, stowed.
            block('Hoist carriage',s-.43,s+.428,j*1.504,j*1.946,6.933,7.193,'orange')
            pin('Drum',(s,1.539*j,6.867),(s,1.779*j,6.867),.134,'slate',n=22)
            path('Hook',[(s+.07,1.696*j,6.81),(s+.071,1.696*j,6.68),
                  (s+.03,1.696*j,6.636),(s-.085,1.696*j,6.636),(s-.111,1.696*j,6.697)],.026,'steel')
            # Brake motor, flanged drum, reeving and guide wheels on both runway rails.
            for a in (-.285,.285):
                pin('Trolley roller',(s+a,j*1.48,7.011),(s+a,j*1.978,7.011),.073,'seal',n=24)
                for u in (1.47,1.99):
                    pin('Trolley axle',(s+a,j*(u-.02),7.011),(s+a,j*(u+.02),7.011),.041,'alloy')
            for u in (1.544,1.764):
                pin('Winch cheek',(s,j*(u-.012),6.867),(s,j*(u+.012),6.867),.151,'gold',n=28)
            pin('Hoist motor',(s,1.79*j,6.867),(s,2.043*j,6.867),.097,'primer',n=24)
            for u in span(1.565,1.748,9):
                pin('Rope winding',(s,u*j,6.867),(s,(u+.014)*j,6.867),.137,'steel',n=24)
            pin('Throat catch',(s-.111,j*1.696,6.697),(s+.063,j*1.696,6.72),.012,'orange')
        # Lashing sockets are recessed into the deck, not suspended above the floor.
        for s in span(12.88,through-.53,35):
            for u in (1.184,2.806):
                pin('Socket lip',(s,j*u,2.649),(s,j*u,2.654),.089,'seal',n=16)
                pin('Socket bar',(s-.066,j*u,2.656),(s+.066,j*u,2.656),.009,'alloy',n=8)
            path('Grab handle',[(s,j*y,z) for y,z in [(3.30,4.06),(3.241,4.06),
                 (3.241,4.242),(3.319,4.242)]],.016,'gold')
        for s in (14.4,25.6,36.8,through-3.14):
            block('Load control box',s-.192,s+.192,j*3.144,j*3.284,3.52,3.988,'primer')
            for y in range(3):
                for n,mat in enumerate(('orange','decal','seal')):
                    x=s-.1+n*.1
                    pin('Load switch',(x,j*3.14,3.638+.11*y),(x,j*3.115,3.638+.11*y),.026,mat,n=10)
    block('Hoist space',start,through,-2.266,2.266,7.301,7.428,'slate')
    for s in span(start,through-.078,round((through-start)/.712)):
        block('Crossmember',s,s+.06,-2.287,2.287,7.089,7.323,'primer')
        block('Floor join',s,s+.012,-3.16,3.16,FLOOR,FLOOR+.003,'steel')



TAIL=60.987
APRON=rad(22.4)
CLIMB=math.atan2(1.16,RUMP-END)
def rise(s):return FLOOR+(s-END)*math.tan(CLIMB)
def split_y(s):
    # The movable centre leaf narrows towards its aft pivot.
    if s<=RUMP:return 3.125-(s-END)*.057
    return 2.714-.184*(s-RUMP)
def sill(s):
    return 2.703+.311*(s-END)
def side_lip(s,j):
    return wall(s,sill(s),j)
def aft_side(j,t):
    # Separate outer skins end at the fixed sloping longeron.
    key='clamshell_'+t
    a=P(END,j*3.597,sill(END)-.013)
    b=P(TAIL,j*3.281,sill(TAIL)-.013)
    joint(key,a,a-b,j*rad(62),'cargo_aft','fuselage',motion=phase1(13,29))
    lo,hi=END+.019,TAIL-.068
    def edge(s,v,h=0):
        y=split_y(s)+.018
        z=under(s,y)
        p=wall(s,z+(sill(s)-.011-z)*v,j,-min(h*v*1.6,h))
        p.y=j*max(y,abs(p.y))
        return p+Vector((0,0,h*(1-v)))
    for h,color in [(0,'fairing'),(.046,'primer')]:
        strip('Side leaf',[[edge(s,u,h) for u in span(0,1,22)]
              for s in vals(lo,hi,.16,[RUMP])],color,'fuselage',key)
    for v in (0,1):
        strip('Leaf return',[[edge(s,v,h) for h in (0,.046)]
               for s in vals(lo,hi,.16,[RUMP])],'steel','fuselage',key)
    for s in (lo,hi):
        strip('Leaf edge',[[edge(s,u,h) for h in (0,.046)] for u in span(0,1,22)],'slate','fuselage',key)
    for s in span(END+.842,TAIL-.263,19):
        rail('Side former',[edge(s,u,.054) for u in span(.056,.927,15)],.019,'primer','fuselage',key)
    # External hinge barrels follow one inclined axis. The splayed ears
    # carry the hinge back to the curved side even at the tapered end.
    unit=(b-a).normalized()
    for x in (49.063,51.831,54.518,56.988):
        pivot=a.lerp(b,(x-END)/(TAIL-END))
        rod('Shell pin',pivot-unit*.199,pivot+unit*.199,.029,'slate','fuselage',key)
        rod('Shell sleeve',pivot-unit*.087,pivot+unit*.087,.055,'white','fuselage',key)
        rod('Shell ear',pivot,edge(x,.879,.017),.034,'steel','fuselage',key)
        for f in (-1,1):
            r=pivot+unit*(f*.16)
            s=X(r.x)
            rod('Shell pedestal',r,wall(s,sill(s)+.151,j,-.031),.041,'steel','fuselage')
    # Fixed upper skin spans the opening. Run the waist ribbon across
    # all three surfaces in the closed pose without bridging a cut.
    strip('Aft shoulder',[[wall(s,z,j) for z in span(sill(s),dims(s)[1],29)]
          for s in station(END,TAIL,.155) if dims(s)[1]>sill(s)],'white','fuselage')
    strip('Aft crown',[[P(s,j*w*cos(x),z+(h-z)*sin(x)) for x in
          span(math.asin(max(0,sill(s)-z)/(h-z)),pi/2,44)]
          for s in station(END,TAIL,.155) for w,z,_,h in [dims(s)]],'white','fuselage')
    # Small ring of visible structure at the edge of the aperture.
    rail('Sill beam',[wall(s,sill(s)+.078,j,-.064) for s in station(END,TAIL,.18)],.046,'primer')
    for i in (0,1):
        lo,hi=(END,TAIL)
        for v0,v1,mat in [(-1.6,-1.15,'decal'),(-1,1,'letters'),(1.13,1.58,'decal')]:
            rows=[]
            for s in station(lo,hi,.114):
                z,dz=belt(s)
                x,y=z+v0*dz,z+v1*dz
                if i==0:x=max(x,sill(s)+.004)
                else:y=min(y,sill(s)-.022)
                if y-x>.0002:
                    rows.append([wall(s,h,j,.013) for h in span(x,y,4)])
            strip('Aft ribbon',rows,mat,'fuselage',key if i else None)
    hatch(49.30,7.44,1.5,.85,j)
    port(49.30,7.946,j,.121,.126)
    mark('UR-82029',51.77,6.266,4.318,.562,j,'ink')
    for s in (52.897,53.556):
        port(s,7.666,j,.126,.079)
    strip('Tail cone',[[fore_aft(s,j,u) for u in span(-pi/2,pi/2,64)]
          for s in station(TAIL,L,.16)],'white','fuselage')
    if j==1:pin('Tail cap',(L-.034,0,8.956),(L,0,8.956),.034,'steel')

def fore_aft(s,j,u):
    w,z,b,h=dims(s)
    return P(s,j*w*cos(u),z+sin(u)*(h-z)) if u>=0 else P(s,j*w*cos(u),under(s,w*cos(u)))

def upper_hatch():
    key='rear_lid'
    joint(key,P(TAIL-.024,0,5.641),YAX,-rad(31),'cargo_aft','fuselage',motion=phase1(32,44))
    def pos(s,u,h=0):
        y=(split_y(s)-.014)*u
        return P(s,y,under(s,y)+h)
    for h,color in [(0,'fairing'),(.047,'primer')]:
        strip('Upper door shell',[[pos(s,u,h) for u in span(-1,1,50)] for s in station(RUMP+.026,TAIL-.03,.161)],
              color,'fuselage',key)
    for z in (-1,1):
        strip('Door lip',[[pos(s,z,h) for h in (0,.047)] for s in station(RUMP+.026,TAIL-.03,.161)],
              'steel','fuselage',key)
    strip('Door frame',[[pos(TAIL-.03,u,h) for h in (0,.047)] for u in span(-1,1,50)],'steel','fuselage',key)
    for y in (-1.006,1.006):
        pin('Rear spindle',(TAIL-.024,y-.183,5.641),(TAIL-.024,y+.183,5.641),.038,'steel',key)
        pin('Roof clevis',(TAIL-.024,y,5.641),(TAIL-.233,y,under(TAIL-.233,y)+.026),.058,'primer',key)
        for v in (y-.144,y+.144):
            pin('Roof lug',(TAIL-.024,v,5.641),(TAIL+.363,v,5.704),.042,'slate')
    for s in span(RUMP+.276,TAIL-.351,11):
        rail('Rear roof rib',[pos(s,u,.058) for u in span(-.929,.929,25)],.03,'primer','fuselage',key)
    for u in (-.733,-.311,.311,.733):
        rail('Rear roof beam',[pos(s,u,.064) for s in station(RUMP+.261,TAIL-.304)],.026,'steel','fuselage',key)
def tail_ramp():
    # Sloping rear deck. Recess the lower lip around the threshold hinge.
    key='rear'
    joint(key,P(END,0,FLOOR),YAX,-APRON,'cargo_aft','fuselage',motion=phase1(26,43))
    def belly(s,u):
        y=u*(split_y(s)-.01)
        z=under(s,y)
        return P(s+.46*max(0,FLOOR-z)*max(0,1-(s-END)/1.7),y,z)
    def floor(s,u):
        return P(s,u*(split_y(s)-.05),rise(s))
    ss=station(END+.039,RUMP-.139,.168)
    for fn,color in [(belly,'fairing'),(floor,'alloy')]:
        strip('Rear ramp',[[fn(s,u) for u in span(-1,1,48)] for s in ss],color,'fuselage',key)
    for u in (-1,1):
        strip('Ramp stringer',[[belly(s,u),floor(s,u)] for s in ss],'primer','fuselage',key)
    for s in (ss[0],ss[-1]):
        strip('Pallet sill',[[belly(s,u),floor(s,u)] for u in span(-1,1,48)],'steel','fuselage',key)
    for j in (-1,1):
        for u in (.13,.515,.821,.951):
            strip('Trailer runway',[[floor(s,j*v)+Vector((0,0,.007)) for v in (u-.016,u+.016)] for s in ss],
                  'orange' if u>.9 else 'steel','fuselage',key)
    for s in span(END+.44,RUMP-.24,15):
        rail('Rear ramp lashing',[floor(s,u)+Vector((0,0,.002)) for u in span(-.988,.988,10)],.008,'slate','fuselage',key)
    pin('Ramp shaft',(END,2.967,FLOOR),(END,-2.967,FLOOR),.03,'steel',key)
    joint('lip',P(RUMP,0,3.212),YAX,0,'cargo_aft','fuselage','rear_lid',
          motion=phase1(4,14))
    d.RIG['lip']['travel']=(-.168,0,.044)
    strip('Pressure seal',[[P(s,y,under(s,y)+.025) for y in span(-2.597,2.597,40)]
                for s in (RUMP-.123,RUMP+.033)],'slate','fuselage','lip')
    # One split, radiused cover across the recessed bottom hinge.
    # The toe rolls over the fixed sill instead of swinging into the hold.
    for j in (-1,1):
        def seal(u,v):
            f=FLOOR-under(END,u*3.116)
            out=END+(.49*f+.039)*v
            return P(out,j*u*3.116,FLOOR-1.15*f-.055-.026*v)
        strip('Hinge lip',[[P(END,j*u*3.116,under(END,u*3.116)),seal(u,0)] for u in span(0,1,42)],'fairing','fuselage')
        strip('Hinge recess',[[seal(u,v) for u in span(0,1,42)] for v in (0,.55,1)],'fairing','fuselage')
    # Pressure leaf first lies along the inside of the deck. The side
    # leaves can now open and the central door can swing up above it.
    s,z=RUMP-.123,rise(RUMP-.123)+.061
    p=P(s,0,z)
    h='pressure'
    phi=pi/2+CLIMB
    joint(h,p,YAX,1,'cargo_aft','fuselage',key,
          motion=[*((x,v*phi) for x,v in phase(0,12)),
                  *((x,phi-pi*v) for x,v in phase(44,55)),(1,phi-pi)])
    pin('Pressure spindle',(s,-2.58,z),(s,2.58,z),.034,'steel',h)
    block('Pressure wall',s-.007,s+.031,-2.516,2.516,z+.038,z+3.046,'alloy',key=h)
    for j in (-1,1):
        for y in (.6,1.25,1.96,2.47):
            block('Pressure runner',s-.015,s+.014,j*(y-.04),j*(y+.04),z+.06,z+3.04,'orange' if y>2 else 'steel',key=h)
    for y in span(-2.455,2.455,9):
        block('Gate web',s+.027,s+.076,y-.024,y+.024,z+.064,z+3.04,'primer',key=h)
    for u in span(.095,2.95,9):
        block('Pressure frame',s+.03,s+.072,-2.492,2.492,z+u,z+u+.036,'primer',key=h)
    end='rear_toe'
    joint(end,p,YAX,0,'cargo_aft','fuselage',h,motion=phase1(55,60))
    # Distance to the apron measured along the deployed end tracks.
    beta=APRON-CLIMB
    level=FLOOR-(s-END)*sin(APRON)+(z-FLOOR)*cos(APRON)
    dz=(level-.094*cos(beta)-.004)/sin(beta)
    d.RIG[end]['travel']=(0,0,dz-3.021)
    for y in span(-2.136,2.136,7):
        for d0 in (-.299,.299):
            block('Track edge',s+.067,s+.128,y+d0-.006,y+d0+.006,z+1.038,z+3.021,'primer',key=h)
        for v in (1.261,2.327,2.911):
            block('Toe return',s+.132,s+.159,y-.304,y+.304,z+v,z+v+.028,'steel',key=h)
        mesh('Rear shoe',[P(s+x,yy,z+h) for yy in (y-.292,y+.292)
             for x,h in ((.085,1.065),(.128,1.065),(.094,3.021),(.083,3.021))],
             grid_faces(2,4),'steel','fuselage',end,False)
def stern():
    for j,t in SIDES:
        block('Rear crane track',END-.048,53.235,1.628*j,1.825*j,7.128,7.279,'primer')
        block('Crane beam',END-.048,53.235,1.593*j,1.872*j,7.089,7.137,'steel')
        for s in span(END+.193,53.196,13):
            path('Tail ring',[(s,j*y,z) for y,z in [(2.311,7.312),(2.868,6.743),(3.092,6.108),(3.186,5.733)]],
                .052,'primer')
    block('Upper-deck floor',END-.048,53.246,-2.318,2.318,7.313,7.409,'liner')
    for s in span(END+.052,53.222,17):
        block('Crane truss',s,s+.053,-2.274,2.274,7.143,7.316,'primer')
    for j,t in SIDES:aft_side(j,t)
    upper_hatch()
    tail_ramp()



# Section 1.2 of the Ulyanovsk flight-school manual gives aspect ratios
# and gross areas rather than root chords for the horizontal plane.
SEMI=math.sqrt(166.7*4.05)/2
VHEIGHT=math.sqrt(95*1.3)
VROOT=H-VHEIGHT
class Tail:
    def __init__(self,j):
        self.j=j
        self.vert=j==0
        self.part='vstab' if self.vert else 'hstab'
        self.base=VROOT if self.vert else 0
        self.span=VHEIGHT if self.vert else SEMI
        self.sweep=math.tan(rad(40 if self.vert else 32))
        self.c0=190/VHEIGHT/(1+1/3.02) if self.vert else 9.55
        self.c1=self.c0/3.02 if self.vert else 166.7/SEMI-self.c0
        self.first,self.last=(.06,self.span-.344) if self.vert else (2.26,self.span-.285)
        self.mid=self.span*.503 if self.vert else 7.184
        self.cf=1-(24 if self.vert else 49.75/2)/((self.last-self.first-.022)*self.chord((self.last+self.first)*.5))
        self.axis=(self.at(self.last,self.cf)-self.at(self.first,self.cf)).normalized()
        self.front=Vector((1,0,0)) if self.vert else Vector((1,0,-math.tan(rad(1))))
        self.unit=(self.front-self.axis*self.axis.dot(self.front)).normalized()
        self.out=Vector((0,1,0)) if self.vert else self.unit.cross(self.axis).normalized()*j
    def chord(self,u):
        return self.c0+(self.c1-self.c0)*u/self.span
    def quart(self,u):
        return (53.07 if self.vert else 56.078)+self.c0*.25+u*self.sweep
    def at(self,u,f,h=0):
        dx=(f-.25)*self.chord(u)
        s=self.quart(u)+dx
        th=self.depth(u,f)*h
        return P(s,th,VROOT+u) if self.vert else P(s,self.j*u,8.255+dx*math.tan(rad(1))+th)
    def depth(self,u,f):
        return self.chord(u)*max(.00125,d.naca(f,.122-.026*u/self.span))
    def rad(self,u):
        return self.depth(u,self.cf)
    def drum(self,u,ang,gap=0):
        # Cut the cylindrical hinge at constant span. Nonplanar end caps
        # would intersect the adjacent split control when triangulated.
        along=self.front/self.unit.dot(self.front)
        return self.at(u,self.cf)+(self.out*sin(ang)+along*cos(ang))*(self.rad(u)+gap)
    def fixed(self):
        # Recess the full round leading edge of the movable section.
        # Both skins and the concave lip follow the same swept hinge.
        us=span(-1.096 if self.vert else .416,self.last+.085,59)
        def section(u):
            r=self.rad(u)
            f=self.cf-.54*r/(self.unit.dot(self.front)*self.chord(u))
            row=[self.at(u,f*(1-cos(v))*.5,1) for v in span(0,pi,35)]
            row.extend(self.drum(u,v,.089*r+.016) for v in span(1.14,-1.14,28))
            row.extend(self.at(u,f*(1-cos(v))*.5,-1) for v in span(pi,0,35)[:-1])
            return row
        strip('Fin spar' if self.vert else 'Tailplane spar',[section(u) for u in us],
              'letters' if self.vert else 'white',self.part,closed=True,caps=True)
        for side in (-1,1):
            strip('Leading-edge shield',[[self.at(u,f,side)+self.out*(side*.008)
                for f in span(.001,.048 if self.vert else .075,14)] for u in us],
                'white' if self.vert else 'silver',self.part)
        # Aft end ribs bridge the cut to the full-chord tip. Keep the
        # last ring of the spar and the first ring of the cap coincident.
        tip=us[-1]
        def root(u):
            return [self.at(u,f,h) for h in (1,-1)
                    for f in span(self.cf-.031,1,24)[::h]]
        strip('Root fairing',[root(u) for u in span(us[0],self.first-.114,12)],
              'letters' if self.vert else 'white',self.part,closed=True,caps=True)
        def cap(v):
            u=tip+(self.span-tip)*sin(v)
            width=max(.032,cos(v))
            a=.068*(1-width)
            return [self.at(u,a+(.5-.83*a)*(1-cos(x)),width*h) for h in (1,-1)
                  for x in span(0,pi,44)[::h]]
        strip('Anticollision tip',[cap(v) for v in span(0,pi/2,17)],
              'white' if self.vert else 'red',self.part,closed=True,caps=True)
        if self.vert:
            for j in (-1,1):
                # Printed on the fixed fin only; never spans the rudder gap.
                def legend(x,z,small=False):
                    q=x if j==1 else 1-x
                    # Orthogonal letter axes in elevation. Using constant
                    # fractions of root and tip chords sheared the logo.
                    y=(z-.5)*(.445 if small else 1.268)-(1.024 if small else 0)
                    u=1.52+q*8.252+.716*y
                    s=56.784+q*8.462-.698*y
                    f=.25+(s-self.quart(u))/self.chord(u)
                    assert .05<f<self.cf-.04,(u,f)
                    return self.at(u,f,j)+Vector((0,j*.014,0))
                stencil('ANTONOV',legend,'white',self.part)
                stencil('A I R L I N E S',lambda a,b:legend(a,b,True),'white',self.part)
            oval('Tail light',self.at(self.span-.034,.732),(.077,.046,.033),'lamp',self.part)
        else:
            oval('Tail light',self.at(self.span-.049,.899),(.067,.044,.035),'lamp',self.part)
    def control(self,a,b,n):
        key='rudder_'+str(n) if self.vert else 'elevator_'+('L' if self.j==1 else 'R')+str(n)
        p=self.at(a,self.cf)
        if self.vert:
            joint(key,p,self.axis,rad(25),'rudder',self.part)
        else:
            joint(key,p,self.axis*self.j,rad(30),'elevators',self.part,
                  motion=[(-1,-2/3),(0,0),(1,1)])
        def section(u):
            return ([self.at(u,f,1) for f in span(1,self.cf,25)[:-1]]+
                    [self.drum(u,v) for v in span(pi/2,-pi/2,35)]+
                    [self.at(u,f,-1) for f in span(self.cf,1,25)[1:]])
        strip('Split rudder' if self.vert else 'Split elevator',[section(u) for u in span(a,b,28)],
              'letters' if self.vert else 'control',self.part,key,True,True)
        for side in (-1,1):
            strip('Control seal',[[self.at(u,f,side)+self.out*side*.005
             for f in (self.cf+.004,self.cf+.011)] for u in span(a,b,18)],'slate',self.part,key)
            for u in span(a+.28,b-.28,5):
                rail('Service line',[self.at(u,f,side)+self.out*side*.003
                     for f in span(self.cf+.074,.907,10)],.004,'sky' if self.vert else 'steel',self.part,key)
        for u in (a+.357,b-.327):
            pin0=self.at(u,self.cf)
            rod('Hinge journal',pin0-self.axis*.11,pin0+self.axis*.11,.046,'steel',self.part,key)
    def build(self):
        self.fixed()
        self.control(self.first,self.mid-.011,0)
        self.control(self.mid+.011,self.last,1)

def empennage():
    Tail(0).build()
    for j,t in SIDES:Tail(j).build()


def mainplanes():
    from ruslan_wing import Wing
    from ruslan_d18 import D18
    for j,t in SIDES:
        w=Wing(j,t)
        w.build()
        for i in (0,1):D18(j,t,i).build(w)
        # Under the left wing the registration reads from root toward tip.
        if j==1:
            def glyph(u,h):
                return w.point(26.15+5.485*u,.43+(.5-h)*.153,-1,-.009)
            stencil('UR-82029',glyph,'ink','wing')
        # Flush cross-wing saddle blending the raised centre section
        # to the upper deck, clear of the crew access port.
        def hump(s,u):
            z=top(s,2.97*u)
            h=c.profile([(16.19,-.04,.04),(18.95,.069,.72),(20.384,.26,.93),
                 (23.14,.267,1),(26.6,.194,.964),(31.11,.094,.92),
                 (35.50,.065,.809),(38.38,.051,.357),(43.68,-.03,.029)],s)
            return P(s,2.97*u*j,z+(h[0]+.815*h[1]*u*u)*(1-u**7)-u**18*.095)
        strip('Wing-body fillet',[[hump(s,u) for u in span(0,1,27)]
             for s in station(16.19,43.68,.245)],'white','wing')
        for y in (9.9,17.7):
            oval('Landing light',w.point(y-.443,.019,-1,-.005),(.105,.15,.093),'lamp','wing')


def assemble(front=False):
    configure()
    hinge()
    bridge()
    stair()
    hold(FA if front else END)
    chin_titles()
    for j,t in SIDES:barrel(j,t,front)
    if not front:
        for j,t in SIDES:g.stow(j,t)
        stern()
        empennage()
        mainplanes()
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(LABELS,loading=('前艙裝載與機身前傾','Visor and kneeling ramp','機首上げ扉と荷役姿勢'),
        cargo_aft=('後貨門與折疊坡道','Rear doors and folding ramp','後部貨物扉と折畳ランプ'),
        cabin_doors=('登機門與伸縮梯','Airstair and ladder','搭乗扉と伸縮はしご'),
        steer=('前輪與兩排主輪轉向','Nose and main steering','前輪・主脚操向'),
        flaps=('三段單縫襟翼','Three-section Fowler flaps','三分割ファウラーフラップ'),
        slats=('前緣縫翼','Slats','前縁スラット'),spoilers=('擾流板','Spoilers','スポイラー'),
        reverse=('反推','Thrust reversers','逆噴射'),fan_cowl=('風扇整流罩','Fan cowls','ファンカウル'))
    ids=set(r['channel'] for r in d.RIG.values())
    controls=[(k,tr(*v),-1 if k in ('steer','ailerons','elevators','rudder') else 0)
              for k,v in labels.items() if k in ids]
    anchors=dict(gear=P(MAIN,4,.635),cockpit=P(7.45,.37,9.721),windshield=crown(.27,8.961,1),
        fuselage=P(14.85,3.84,5.22),engine=P(24.54,17.7,4.18),wing=P(35.4,23,7.64),
        wingtip=P(42.268,36.53,6.22),vstab=P(62,0,15),hstab=P(63,9.51,8.5))
    d.export_model('an124','an124','SKY ARCHIVE / An-124-100 UR-82029',controls,anchors,
        g.animate_ruslan,takeoff=dict(batch=312,revision=4,wheelRadius=.635*12/L,wheelCycleTurns=6,
             engines=4,takeoffFlaps=.75,tilt=g.TILT,kneelPivot=c.world(P(MAIN,0,.635)),kneelAngle=g.ANGLE,
             viewExtent=round(6.1*B/L,3),fixedGear=False,tailwheel=False,concept=False))

def build():
    before=d.X,d.ROOT
    try:
        if '--stage' in sys.argv:
            d.ROOT=Path(__file__).resolve().parents[1]/'models_src/qa317/airlift'
            (d.ROOT/'models/blender').mkdir(exist_ok=True,parents=True)
        if '--fore' in sys.argv and '--stage' not in sys.argv:
            raise SystemExit('A partial model must use --stage.')
        assemble('--fore' in sys.argv)
    finally:
        d.X,d.ROOT=before

if __name__=='__main__':build()
