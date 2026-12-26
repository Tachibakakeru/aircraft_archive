"""Antonov An-158. UR-NTN exterior and factory single-class cabin example.

Use the published An-158 length. Keep the nose and wing box at their
existing stations. The remaining 0.80 m is allocated to the rear barrel
for illustration only. Its actual distribution is not documented.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from contextlib import contextmanager
import build_an148 as base
import an148_gear as g
import an148_wing as wing
import an148_power as power
from an148_gear import (c,d,Vector,span,strip,rod,oval,clamp,ease01,mix,
                       P,rail,SIDES,cos,sin,pi,FLOOR,MAIN,TRACK,MR)
from build_an148 import PZ,box,ring
from regional_wing import loft
from build_an8 import ease

FRONT=1.15
REAR=31.63-g.L-FRONT
AFT_OFFSET=REAR-.55
EXTRA=FRONT+REAR
L=g.L+EXTRA
H=8.20
END=base.AFT+EXTRA
# Door edges fitted to the prototype port and starboard views. The aft
# cabin services replace the upper bulk hold on this configuration.
GALLEY=(4.193,4.954,1.801,3.281)
EXIT=(20.756+AFT_OFFSET,21.569+AFT_OFFSET,1.824,3.654)
SERVICE=(20.754+AFT_OFFSET,21.557+AFT_OFFSET,1.824,3.309)
QA=g.QA.parent/'stretch'
FENCE=wing.HALF-.114

@contextmanager
def barrel_profile():
    # The cylinders are lengthened only between constant radius frames.
    # All frame and window coordinates inside the block are absolute.
    original=base.PROFILE
    base.PROFILE=[(x+EXTRA if x>=16.114 else x,*v) for x,*v in original]
    base.section.cache_clear()
    try:
        yield
    finally:
        base.PROFILE=original
        base.section.cache_clear()

def tip(j):
    # The little blue blade above the tip and the yellow ventral blade
    # are swept in opposite directions in projection (see UR-NTN).
    # The cap is progressively thinned where the blades meet.
    def rib(y):
        r=(y-wing.TIP)/(FENCE-wing.TIP)
        def point(f,u):
            v=wing.skin(j,y,f,u)
            v.z=mix(wing.pt(j,y,f).z,v.z,1-.69*r*r)
            v.x-=(1-f)*.107*r**3
            return v
        return [point(f,u) for u in [1,-1] for f in ease(0,1,38)[::u]]
    for a,b,col in [(wing.TIP,FENCE-.118,'white'),(FENCE-.118,FENCE,'cobalt')]:
        loft('Tip cuff',[rib(y) for y in ease(a,b,15)],col,'wingtip')
    light=wing.pt(j,FENCE-.102,.124)
    oval('Position lens',light,(.069,.057,.031),'red' if j==1 else 'green','wingtip')
    z0=wing.pt(j,FENCE,.48).z
    def blade(row):
        z,y,a,b,r=row
        def point(f,u):
            h=(.035+d.naca(f,.14)*13.1)*r
            return P(wing.le(FENCE)+mix(a,b,f),j*(FENCE+y+h*u),z0+z-.032*(f-.38))
        return [point(f,u) for u in [1,-1] for f in ease(0,1,29)[::u]]
    for k,rows,col in [
        ('Upper wing fence',[(-.006,-.014,.102,1.204,.031),(.054,.001,.235,1.218,.029),
            (.148,.023,.445,1.246,.026),(.482,.096,1.119,1.352,.014),
            (.548,.11,1.252,1.376,.004),(.559,.112,1.304,1.351,.002)],'cobalt'),
        ('Lower wing fence',[(.006,-.015,.198,1.201,.028),(-.072,-.013,.342,1.154,.029),
            (-.223,-.031,.648,1.109,.025),(-.44,-.054,.996,1.14,.009),
            (-.459,-.055,1.055,1.161,.005)],'sun')]:
        loft(k,[blade(row) for row in rows],col,'wingtip')
    for f in (.48,.73,.94):
        p=wing.pt(j,FENCE-.116,f)
        rod('Tip wick',p,p+Vector((-.125,j*.038,0)),.004,'slate','wingtip')

def cabin(seat,pad):
    # Antonov's 99-seat drawing, p. 15. 20 rows, 30 in pitch. The last
    # row on the three-seat side omits the seat at the aisle.
    for j,_ in SIDES:
        seat(3.474,j*.543,1.975,'cockpit')
        for i in range(20):
            s=5.904+i*.762
            rows=2 if j==1 or i==19 else 3
            outer=1.25-.074*ease01((i-16)/3)
            for n in range(rows):
                seat(s,j*(outer-.466*n),FLOOR)
            for n in range(rows+1):
                y=j*(outer+.233-.466*n)
                pad('Arm rest',s-.189,y,2.429,.022,.026,.195,.086,'graphite')
            box('Seat rail',s-.275,s-.184,j*(outer+.20-.466*rows),j*(outer+.089),2.146,2.175,'alloy')
        for i in range(10):
            u=5.305+i*1.524
            def rack(s):
                q=ease01((s-17.91)/2.61)
                return [P(s,j*(y-q*.134),z) for y,z in [(.663,3.656),(.649,3.558),(.691,3.411),
                    (.765,3.328),(.904,3.285),(1.237,3.281),(1.199,3.464),(1.088,3.657)]]
            strip('Overhead bin',[rack(s) for s in span(u,u+1.512,7)],'ice','fuselage',None,True,True)
            rail('Bin handle',[rack(s)[2] for s in span(u+.639,u+.845,4)],.012,'control','fuselage')
    def floor(x,z):
        return min(1.414,abs(PZ(x,z,1).y)-.089,1.43-.023*ease01((x-12-FRONT)/.4))
    strip('Cabin floor',[[P(s,j*floor(s,z),z) for z,j in [(FLOOR,1),(FLOOR,-1),(1.754,-1),(1.754,1)]]
           for s in span(base.FORE,23.417+AFT_OFFSET,155)],'dusk','fuselage',None,True,True)
    box('Aisle',4.074,21.672+AFT_OFFSET,-.117,.561,FLOOR,FLOOR+.006,'slate')
    for a,b,kind in [(3.893,3.951,'Flight deck bulkhead'),(23.365+AFT_OFFSET,23.415+AFT_OFFSET,'Aft divider')]:
        strip(kind,[[PZ(s,z,j,-.058) for j in (1,-1) for z in span(FLOOR,3.66,36)[::j]] for s in [a,b]],'ice','fuselage',None,True,True)
    box('Flight deck door',3.875,3.963,-.319,.319,FLOOR,3.562,'slate')
    box('Galley',22.664+AFT_OFFSET,23.323+AFT_OFFSET,-.857,.199,FLOOR,3.498,'alloy')
    for y in (-.81,-.482,-.154):
        box('Trolley',22.33+AFT_OFFSET,22.657+AFT_OFFSET,y,y+.29,FLOOR,2.694,'steel')
        rod('Grab bar',P(22.307+AFT_OFFSET,y+.045,2.502),P(22.307+AFT_OFFSET,y+.235,2.502),.014,'chrome','fuselage')
    box('Lavatory',21.916+AFT_OFFSET,23.314+AFT_OFFSET,.233,1.032,FLOOR,3.369,'ice')
    box('Jump seat',21.89+AFT_OFFSET,21.917+AFT_OFFSET,.326,.823,2.169,3.041,'graphite')
    rod('Lavatory pull',P(22.113+AFT_OFFSET,.219,2.608),P(22.113+AFT_OFFSET,.219,2.785),.014,'chrome','fuselage')

class BandedFan(power.D436):
    def cap(self,name,a,b,lo,hi,m,k=None,gap=0,n=14,cnt=32):
        if not name.endswith(' stripe'):
            return super().cap(name,a,b,lo,hi,m,k,gap,n,cnt)
        j=1 if lo>0 else -1
        def line(x,u):
            t=ease01((x-1.137)/.932)
            return self.skin(x,j*(1.477+.155*t+u),.004)
        for col,u,v in [('sun',-.054,-.01),('cobalt',0,.072)]:
            strip(name,[[line(x,w) for w in (u,v)] for x in span(a,b,37)],col,'engine',k)

def bands(a,b,j,k=None):
    # The paint follows the actual panels, including the open door skins.
    if b<=4.96:return
    a=max(a,4.96)
    def curve(s,t):
        h=ease01((s-4.96)/.678)
        return PZ(s,edge_pair(s,.057+(t-.057)*(.13+.87*h)),j,.005)
    for col,u,v in [('cobalt',.061,.134),('sun',0,.048)]:
        strip('Cabin ribbon',[[curve(s,t) for t in (u,v)] for s in span(a,b,max(15,int((b-a)*24)))],col,'fuselage',k)

# The two colours turn up separately and cross on the rudder. Each row
# gives the forward/upper and aft/lower edge of a transverse paint section
# (station, height). Segment lengths follow the photographs of UR-NTN.
def edge_pair(s,t):
    w=ease01((s-18.65)/6.45)
    q=ease01((s-13.58)/.802)
    return 2.086-.119*q+.321*w+t*(1+q*.64+w*.89)

def decorate():
    # Clip in port/starboard elevation, retaining each real triangle's
    # lateral coordinate and parent hinge. No decal can bridge the yaw gap.
    def clip(poly,a,b):
        x,z=a
        dx,dz=b[0]-x,b[1]-z
        def dist(v):return dx*(v.z-z)-dz*(g.ORIGIN-v.x-x)
        out=[]
        last=poly[-1]
        v=dist(last)
        for pt in poly:
            w=dist(pt)
            if (w<0)!=(v<0):out.append(last.lerp(pt,v/(v-w)))
            if w>=0:out.append(pt)
            last,v=pt,w
        return out

    def ribbons(hi,lo,rows):
        data=[(base.AFT,edge_pair(END,hi),base.AFT,edge_pair(END,lo)),*rows]
        def pair(t):
            a,b,c0,d0=c.profile([(i,*row) for i,row in enumerate(data)],t)
            return (a,b),(c0,d0)
        cells=[]
        a,b=pair(0)
        for t in span(0,len(data)-1,(len(data)-1)*7)[1:]:
            c0,d0=pair(t)
            quad=(a,b,d0,c0)
            xs,zs=zip(*quad)
            cells.append((min(xs),max(xs),min(zs),max(zs),list(zip(quad,quad[1:]+quad[:1]))))
            a,b=c0,d0
        return cells

    inks={
     'cobalt':ribbons(.134,.061,[
        (22.64,2.687,22.683,2.481),(23.18,2.881,23.35,2.697),
        (23.566,3.134,23.892,2.937),(23.769,3.462,24.258,3.316),
        (23.883,3.835,24.539,3.812),(24.116,4.227,24.941,4.203),
        (24.905,4.958,25.554,5.041),(25.955,5.893,26.303,5.975),
        (26.864,6.667,27.027,6.703),(27.233,7.035,27.32,7.059)]),
     'sun':ribbons(.048,0,[
        (22.66,2.434,22.67,2.309),(23.38,2.564,23.384,2.424),
        (24.066,2.746,24.236,2.633),(24.615,2.995,24.862,2.932),
        (24.855,3.345,25.217,3.298),(24.883,3.793,25.308,3.759),
        (24.765,4.207,25.191,4.209),(24.523,4.821,24.961,4.829),
        (24.531,5.259,25.038,5.217),(24.855,5.712,25.457,5.713),
        (25.757,6.328,26.156,6.369),(26.738,6.934,27.023,7.041),
        (27.369,7.343,27.537,7.456)])}
    for ob in list(d.OBJECTS):
        if ob.name.split('.')[0] not in ('APU cowl','Fin box','Fin trailing edge','Rudder heel'):continue
        src=ob.data
        cache=[v.co.copy() for v in src.vertices]
        painted={col:([],[]) for col in inks}
        for tri in src.loop_triangles:
            vertices=[cache[i] for i in tri.vertices]
            side=1 if sum(p.y for p in vertices)>0 else -1
            xs=[g.ORIGIN-p.x for p in vertices]
            zs=[p.z for p in vertices]
            l,r,bot,top=min(xs),max(xs),min(zs),max(zs)
            if r<base.AFT-.001 or l>27.55 or top<2.19 or bot>7.46:continue
            for col,cells in inks.items():
                vs,fs=painted[col]
                def transfer(v):
                    h=.0035 if col=='sun' else .0023
                    if ob.get('joint')=='yaw':
                        # A paint stand-off is only for depth precision.
                        # Feather to 1.4 mm in the recessed hinge pocket.
                        ref=23.5798944+.7136736*(v.z-3.85)
                        h=mix(.0014,h,ease01((g.ORIGIN-v.x-ref-.21)/.185))
                    return v+Vector((0,side*h,0))
                for x0,x1,z0,z1,edges in cells:
                    if l>x1 or r<x0 or bot>z1 or top<z0:continue
                    poly=vertices
                    for a,b in edges:
                        poly=clip(poly,a,b)
                        if len(poly)<3:break
                    for n in range(1,len(poly)-1):
                        a,b,c0=poly[0],poly[n],poly[n+1]
                        if (b-a).cross(c0-a).length<1.8e-6:continue
                        fs.append((len(vs),len(vs)+1,len(vs)+2))
                        vs.extend(map(transfer,(a,b,c0)))
        for col,(vs,fs) in painted.items():
            if fs:
                d.mesh('Tail ribbon '+col,vs,fs,col,ob['partId'],ob.get('joint'),False)

def build():
    stage='--stage' in sys.argv
    g.setup(False)
    if stage:
        d.ROOT=QA
        (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    c.SCALE=12/L
    for name,rgb in [('sun',(.943,.53,.009)),('cobalt',(.013,.085,.448))]:
        d.M[name]=c.material(name,rgb,.17)
    base.deck_glass()
    with g.datum(L):
        g.nose()
        base.stairs()
        base.swing(-1,'front_service',GALLEY,1,'service_door')
        for j,t in SIDES:
            base.nose(j,())
        anchors=dict(cockpit=P(2.56,0,3.66),windshield=P(2.005,.619,2.897),fuselage=P(6.552,1.675,2.5))
        with barrel_profile():
            base.interior(cabin)
            base.swing(1,'rear_entry',EXIT,1,'crew_door')
            base.swing(-1,'rear_service',SERVICE,-1,'service_door')
            for j,t in SIDES:
                from build_an124 import stencil
                stencil("UR-NTN",lambda u,v:PZ(19.28+AFT_OFFSET+j*(u-.5)*1.435,3.365+.235*v,j,.021),'cobalt')
                base.lower(j,FRONT,EXTRA)
                openings=({'entry':base.ENTRY,'rear_entry':EXIT} if j==1 else
                          {'front_service':GALLEY,'rear_service':SERVICE})
                # UR-NTN side photographs show a blank frame behind
                # the first seven windows, clear of the wing box.
                centres=[5.804+i*(.541+AFT_OFFSET/26) for i in range(27) if i!=7]
                base.skin_bays(j,centres,openings,END,bands,('entry','rear_entry','rear_service'))
    with g.datum(L,FRONT):
        for j,t in SIDES:
            g.leg(j,t)
            g.doors(j,t)
            wing.spar(j,t,tip)
            wing.leading(j,t)
            wing.spoilers(j,t)
            wing.flaps(j,t)
        power.install(BandedFan)
        anchors.update(gear=P(MAIN,TRACK,.651),wing=wing.skin(1,6.045,.324,1),
                       wingtip=wing.pt(1,FENCE,.5),engine=P(7.633,5.14,2.47))
    with g.datum(L,EXTRA):
        wing.tail(H,'cobalt')
        for j,t in SIDES:
            base.aft(j,())
        decorate()
        anchors.update(hstab=P(26.884,2.406,8.144),vstab=P(24.583,.249,6.075))
    g.finish(anchors,base.LABEL,model='an158',name='An-158',length=L)

if __name__=='__main__':build()
