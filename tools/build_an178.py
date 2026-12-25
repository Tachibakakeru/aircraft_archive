"""An-178 prototype UR-EXP, grey show scheme without test boom.
Reference stations are in metres. Antonov cargo brochure pp. 5, 9, 13,
and port/starboard/underside and loading photographs. Demonstration geometry.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contextlib import contextmanager
from an178_gear import *
import an178_load as loading
import build_an148 as family
from build_an124 import stencil
from regional_wing import loft
import an148_wing as wing
import an148_power as engines
from build_an158 import tip,FENCE

OFFSET=NOSE-shared.NOSE
START=family.FORE+OFFSET
LO=family.LO
HI=family.HI
SILL=loading.SILL
POD=(10.23,17.787)
# The cargo barrel is 3.90 m in diameter. The lower lobe is faired
# separately into the main pods and the ramp threshold.
SHAPE=[
    (START,1.601,2.488,.836,3.994),(4.865,1.676,2.511,.838,4.141),
    (5.936,1.823,2.648,.859,4.441),(7.325,1.935,2.781,.884,4.758),
    (8.649,1.95,2.829,.885,4.819),(10.823,1.95,2.846,.885,4.914),
    (13.965,1.95,2.846,.885,4.914),(16.312,1.95,2.835,.885,4.855),
    (SILL,1.95,2.824,.932,4.857)]
def shape(s):return c.profile(SHAPE,s)
def point(j,s,z,h=0):
    w,m,b,t=shape(s)
    return P(s,j*(w*math.sqrt(max(0,1-((z-m)/(t-m if z>m else m-b))**2))+h),z)
def shell(j,s,phi):
    w,m,b,t=shape(s)
    return P(s,j*w*sin(phi),m+(t-m if phi<pi/2 else m-b)*cos(phi))
def floor_box(name,a,b,u,v,lo,hi,col,k=None):
    strip(name,[[P(s,y,z) for y,z in ((u,lo),(v,lo),(v,hi),(u,hi))] for s in (a,b)],col,'fuselage',k,True,True)

@contextmanager
def front():
    profile=family.PROFILE
    # Same forward cockpit and stair hinges as An-148. Fair the rear edge
    # of the deck into the freighter's wider and higher pressure shell.
    family.PROFILE=[row for row in profile if row[0]<family.FORE]+[(s-OFFSET,*r) for s,*r in SHAPE]
    family.section.cache_clear()
    try:
        with shared.datum(L,OFFSET):yield
    finally:
        family.PROFILE=profile
        family.section.cache_clear()

def front_cabin(seat,pad):
    for j,_ in SIDES:seat(3.474,j*.543,1.975,'cockpit')
    family.box('Flight deck bulkhead',3.873,3.929,-1.016,1.016,1.926,3.493,'dove')
    family.box('Flight deck door',3.921,3.945,-.41,.235,1.93,3.476,'graphite')
    family.box('Threshold',3.925,4.07,-.478,.313,shared.FLOOR,1.935,'alloy')
    family.box('Radio rack',4.152,4.899,-1.193,-.836,1.804,3.509,'dove')
    for z in span(2.38,3.31,6):
        family.box('Avionics',4.18,4.855,-.841,-.802,z,z+.143,'slate')
        for h in (.031,.082,.127):
            rod('Toggle',shared.P(4.23+h,-.798,z+.052),shared.P(4.23+h,-.786,z+.052),.008,'lamp','cockpit')
    for x in [4.23,4.701]:
        family.box('Seat base',x-.17,x+.17,-.806,-.473,2.171,2.215,'slate')

def flightdeck():
    family.deck_glass()
    start=len(d.OBJECTS)
    with front():
        family.interior(front_cabin)
        family.stairs()
        for j,_ in SIDES:family.nose(j,())
        family.frame(1,family.ENTRY,'entry',lambda *args:None)
        a,b,lo,hi=family.ENTRY
        # Painted outline only, interrupted below the hinge attachment.
        for sign,x in ((-1,a),(1,b)):
            strip('Entry surround',[[family.PZ(x+sign*r,z,1,.003) for r in (.017,.037)]
                for z in span(lo+.152,hi-.128,53)],'milk','fuselage')
            strip('Entry surround',[[family.PZ(x+sign*((.128+r)*cos(t)-.128),hi-.128+(.128+r)*sin(t),1,.003)
                for r in (.017,.037)] for t in span(0,pi/2,23)],'milk','fuselage')
        strip('Entry surround',[[family.PZ(x,hi+r,1,.003) for r in (.017,.037)]
            for x in span(a+.128,b-.128,21)],'milk','fuselage')
        rail('Rain gutter',[family.PZ(x,hi+.071,1,.014) for x in span(a-.037,b+.053,20)],.013,'nose','fuselage')
    # Preserve the measured nose-to-wheel distance while retaining the
    # original well opening and glazing. Only the solid radome changes.
    for ob in d.OBJECTS[start:]:
        if ob.data.materials and ob.data.materials[0]==d.M['white']:ob.data.materials[0]=d.M['mist']
        if ob.name.startswith(('Radome','Nose cap')):
            for vert in ob.data.vertices:
                x=vert.co.x
                vert.co.x+=OFFSET*ease01((x-X(shared.N0+OFFSET))/shared.N0)
        if ob.name.startswith('Taxi '):
            for vert in ob.data.vertices:vert.co.x+=.02
    for j,_ in SIDES:
        # Flag and prototype markings at the 2015 salon, no airline livery.
        for col,z in [('sun',2.926),('flag',2.989)]:
            strip('Flag',[[family_point(s,v,j) for v in (z,z+.063)] for s in span(3.698,3.996,8)],col,'fuselage')
        stencil('ANTONOV-178',lambda u,v:family_point(3.402+j*(u-.5)*.999,2.289+.137*v,j),'ice','cockpit')
    for j,_ in SIDES:
        for s,z in [(6.867,2.104),(9.721,2.49),(16.941,2.51),(17.598,2.922)]:
            strip('Warning label',[[point(j,x,r,.004) for r in (z,z+.041)]
                for x in (s,s+.067)],'sun','fuselage')
        disc=family_point(3.859,2.519,j)
        rod('Rescue marking',disc,disc+Vector((0,j*.004,0)),.086,'milk','fuselage')
        rod('Rescue latch',disc+Vector((0,j*.005,0)),disc+Vector((0,j*.008,0)),.042,'nose','fuselage')
    loft('Dorsal antenna',[[P(x+u*.099,y,z) for x,y in [(5.665,-.014),(5.757,-.014),(5.757,.014),(5.665,.014)]]
        for u,z in ((0,4.317),(1,4.558))],'fog','fuselage')
    for label,s,z,w,h in [('197',5.511,2.863,.512,.453),('UR-EXP',17.753,3.466,1.179,.246)]:
        for j,_ in SIDES:stencil(label,lambda u,v:point(j,s+j*(u-.5)*w,z+v*h,.019),'nose')
    # A vertical external latch and inspection plate on the stair leaf.
    rod('Latch',point(1,4.532,2.112,.005),point(1,4.532,2.253,.025),.023,'nose','fuselage','entry')
    for z in (2.166,2.318):
        rail('Access stencil',[point(1,s,z,.011) for s in span(4.315,4.427,5)],.004,'nose','fuselage','entry')

def family_point(s,z,j):
    with front():return family.PZ(s-OFFSET,z,j,.021)

def hull_side(j):
    # Glaze actual circular openings. The lower forward porthole on the
    # starboard side takes the place of the crew door.
    def sheet(a,b,lo=LO,hi=HI):
        if a>=b or lo>=hi:return
        strip('Cargo shell',[[point(j,s,z) for z in span(lo,hi,max(3,int((hi-lo)*27)))]
                            for s in span(a,b,max(3,int((b-a)*11)))],'mist','fuselage')
    last=START
    if j==1:
        a,b,lo,hi=family.ENTRY
        sheet(last,a+OFFSET)
        last=b+OFFSET
    for x in ([9.432,17.249] if j==1 else [4.833,9.432,17.249]):
        z=2.758
        R=.118
        sheet(last,x-R)
        sheet(x-R,x+R,LO,z-R)
        sheet(x-R,x+R,z+R,HI)
        for i in range(4):
            a=pi/2*i
            edge=point(j,x+R*(1 if i in (0,3) else -1),z+R*(1 if i<2 else -1))
            rim=[point(j,x+R*cos(u),z+R*sin(u)) for u in span(a,a+pi/2,16)]
            mesh('Porthole corner',[edge]+rim,[(0,h,h+1) for h in range(1,len(rim))],'mist','fuselage')
        def ring(r,q):
            return [point(j,x+r*cos(u),z+r*sin(u),q) for u in span(0,2*pi,64)[:-1]]
        strip('Porthole rim',[ring(r,h) for r,h in [(.118,0),(.114,.007),(.103,.007),(.099,-.049)]],'graphite','fuselage',None,True)
        strip('Porthole', [ring(r,h) for r,h in [(.10,-.012),(.088,-.01),(.04,-.009),(.001,-.009)]],'deckglass','fuselage',None,True,True)
        last=x+R
    sheet(last,SILL)
    def hoop(s):
        w,m,b,t=shape(s)
        return [shell(j,s,u) for u in span(0,math.acos((HI-m)/(t-m)),32)]
    strip('Crown',[hoop(s) for s in span(START,SILL,138)],'mist','fuselage')

def lower(j):
    def bottom(s,u):
        w,m,b,t=shape(s)
        return shell(j,s,pi-u*math.acos((m-LO)/(m-b)))
    def lid(s,u):
        a=P(s,j*ARCH,TOP)
        v=a.lerp(bottom(s,1),u)
        v.z+=.047*sin(pi*u)
        return v
    def pod(s):
        f=1-(1-ease01((s-POD[0])/(M0-POD[0]))*(1-ease01((s-M1)/(POD[1]-M1))))**1.5
        result=[bottom(s,.522*u).lerp(P(s,j*RIM*u,BOTTOM),f) for u in span(0,1,26)]
        result.extend(bottom(s,.522+.379*u).lerp(P(s,j*y,z),f)
                      for u in span(0,1,44)[1:] for y,z in [curve(u)])
        result.extend(bottom(s,.901+.099*u).lerp(lid(s,u),f) for u in span(0,1,16)[1:])
        return result
    for a,b in [(POD[0],M0),(M1,POD[1])]:
        strip('Belly fairing',[pod(s) for s in span(a,b,48)],'dove','fuselage')
    strip('Pod shoulder',[[lid(s,u) for u in span(.327,1,12)] for s in span(M0,M1,12)],'mist','fuselage')
    for a,b in [(START,POD[0]),(POD[1],SILL)]:
        strip('Lower lobe',[[bottom(s,t) for t in span(0,1,52)] for s in span(a,b,78)],'mist','fuselage')
    # Recessed light in each forward pod.
    p=pod(M0-.472)[29]
    oval('Lamp bezel',p,(.141,.098,.121),'graphite','fuselage')
    oval('Lamp glass',p+Vector((.048,.026*j,-.018)),(.119,.089,.102),'lamp','fuselage')


# The An-178 has an extra centre section and moves the engine stations
# outward as well. Avoid stretching the propulsive or control mechanisms.
SEMI=(B-shared.B)/2
WING=1.017
ROOT_Z=4.712

class FM(engines.D436):
    def __init__(self,j,side):
        super().__init__(j,side)
        self.Y=5.175*j

    def loc(self,x,y=0,z=0):
        return P(7.436+x,self.Y+y,2.887+z)

    def pylon(self):
        start=len(d.OBJECTS)
        super().pylon()
        # Extend the pylon only at the wing attachment, keeping cowl
        # cutouts and the two engine suspension points clear.
        for ob in d.OBJECTS[start:]:
            for v in ob.data.vertices:
                v.co.z+=.221*ease01((v.co.z-3.872)/.248)

def empennage():
    with shared.datum(L,L-shared.L):
        wing.tail(shared.H,'mist',H-shared.H)
    # Tail carried on the raised ramp cone. Blend the root and the
    # rudder heel into the narrower aft station, clear of the shutter.
    rows=[(4.896,20.295,28.105,.19),(5.132,21.298,28.397,.25),
          (5.298,22.345,28.501,.184),(5.327,22.428,28.517,.114)]
    loft('Dorsal root',[[P(mix(a,b,f),j*.183*d.naca(f,.114)*17,z)
        for j in (1,-1) for f in ease(0,1,28)[::j]]
        for z,a,b in [(4.822,19.853,24.658),(5.102,20.611,24.32),(5.396,21.526,23.913)]],'mist','vstab')
    loft('Fin root',[[P(mix(a,b,t),j*r*d.naca(t,.136)*14,z)
          for j in (1,-1) for t in ease(0,1,30)[::j]] for z,a,b,r in rows],'mist','vstab')

def planes():
    base_z=wing.ROOT_Z
    root_slat=wing.SLAT[0]
    wing.SLAT=(5.175-SEMI+.237,*wing.SLAT[1:])
    previous={m:d.M[m] for m in ('white','ice','ocean','sun')}
    d.M.update(white=d.M['mist'],ocean=d.M['dove'],ice=d.M['mist'],sun=d.M['nose'],cobalt=d.M['nose'])
    wing.ROOT_Z=ROOT_Z
    try:
        empennage()
        with shared.datum(L,WING,SEMI):
            for j,t in SIDES:
                wing.spar(j,t,tip)
                wing.leading(j,t)
                wing.spoilers(j,t)
                wing.flaps(j,t)
            def underside(u,v):
                y=6.612+3.38*u
                return wing.skin(1,y,.437-(v-.5)*.21,-1,-.003)
            stencil('UR-EXP',underside,'graphite','wing')
            anchors=dict(wing=wing.skin(1,6.045,.324,1),wingtip=wing.pt(1,FENCE,.5))
        engines.install(FM)
    finally:
        wing.ROOT_Z=base_z
        wing.SLAT=(root_slat,*wing.SLAT[1:])
        d.M.update(previous)
    def shoulder(x):
        w,b,t=c.profile([(8.336,.614,4.227,4.765),(9.586,1.351,4.287,4.864),
            (10.672,1.59,4.29,5.161),(11.872,1.615,4.328,5.156),
            (13.331,1.659,4.248,5.024),(14.919,1.448,4.044,4.917),
            (16.128,1.076,4.264,4.892),(17.13,.453,4.472,4.779)],x)
        return [P(x,w*sin(a),b+(t-b)*(.5+.5*cos(a))) for a in span(0,tau,60)[:-1]]
    loft('Carry through',[shoulder(x) for x in span(8.336,17.13,87)],'mist','wing')
    anchors.update(hstab=P(29.963,2.406,9.487),vstab=P(27.656,.241,7.387),
                   engine=P(8.52,6.125,2.902))
    return anchors

def build():
    setup('--stage' in sys.argv)
    d.M['sun']=c.material('sun',(.91,.5,.004),.08)
    d.M['flag']=c.material('flag',(.025,.23,.73),.08)
    gear()
    flightdeck()
    for j,_ in SIDES:
        hull_side(j)
        lower(j)
    loading.install()
    anchors=planes()
    finish(dict(**anchors,gear=P(MAIN,TRACK,.65),fuselage=P(6.44,1.784,2.5),
        cockpit=P(2.56,0,3.69),windshield=P(2.19,.665,2.955)),family.LABEL)

if __name__=='__main__':build()
