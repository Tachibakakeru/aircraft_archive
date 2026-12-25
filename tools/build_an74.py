"""Polar An-74, early red-banded upper-surface blowing transport.
The sister ships share the production high-lift, D-36 and cargo/gear
mechanisms. Observation apertures, fittings, glazing, tip and paint are
constructed here. See models/blender/README.md for estimates and sources.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from airframe_parts import *
import build_an72 as a
from coaler_gear import P, SIDES, TYPES
from build_an72 import F,A,D,M,REAR,GL0,wall,block,blend,span
import coaler_tail as tail

# Window locations in the left shell, scaled from Jane's 1987 port view.
# Each is a through aperture. +Y in the editable source is aircraft left.
NAV=(4.692,2.805,.198,.192,.192)
ICE=(8.049,2.478,.229,.224,.225)
def section(point,s0,s1,z0,z1,cuts):
    levels=sorted(set(span(z0,z1,1+round((z1-z0)*36))+[z for z in cuts if z0<z<z1]))
    return [[point(s,z) for s in (s0,s1)] for z in levels]

def recess(label,loc,box,point,mat,part,cuts=()):
    """Loft a window ring onto the curved skin with no blind backing."""
    s,z,rx,rz,_=loc
    l,r,b,t=box
    x=rx*1.25
    h=rz*1.25
    for i,j,u,v in [(l,s-x,b,t),(s+x,r,b,t),(s-x,s+x,b,z-h),(s-x,s+x,z+h,t)]:
        strip(label,section(point,i,j,u,v,cuts),mat,part)
    rim=[]
    for side in range(4):
        for u in span(-1,1,24)[:-1]:
            dx,dz=((1,u),(-u,1),(-1,-u),(u,-1))[side]
            rim.append((dx,dz))
    def radial(f,u,v):
        k=blend(1/math.hypot(u,v),1.25,f)
        return point(s+rx*u*k,z+rz*v*k)
    strip(label+' annulus',[[radial(f,u,v) for u,v in rim] for f in span(0,1,8)],mat,part,None,True)

def observation(loc,inside,part):
    s,z,rx,rz,depth=loc
    theta=span(0,tau,96)[:-1]
    def ring(k,h):
        return [wall(s+rx*k*cos(t),z+rz*k*sin(t),1,h) for t in theta]
    def inner(k):
        return [inside(s+rx*k*cos(t),z+rz*k*sin(t)) for t in theta]
    strip('Observer return',[inner(1),ring(.91,-.041),ring(.91,0)],'dusk',part,None,True)
    for m,fr,to in [('steel',(1.108,.012),(.989,.019)),('gasket',(.99,.019),(.914,.022)),
                    ('alloy',(.914,.022),(.9,.042))]:
        strip('Bubble frame',[ring(*fr),ring(*to)],m,part,None,True)
    strip('Bubble glazing',[ring(.9*cos(t),.042+depth*sin(t)) for t in span(0,pi/2-.002,32)],
        'bubble',part,None,True)
    # Small crown cap only. Closing the other end would block the observer.
    mesh('Bubble crown',ring(.9*sin(.002),.042+depth*cos(.002)),[tuple(range(96))],'bubble',part)
    for t in span(0,tau,16)[:-1]:
        u,v=s+1.045*rx*cos(t),z+1.045*rz*sin(t)
        rod('Flange screw',wall(u,v,1,.011),wall(u,v,1,.021),.005,'graphite',part,n=8)

# Original stroke paths fitted to the shell. No airline logo or font asset.
# The early transport at Expo 86 carried CCCP-58642 on both aft cheeks.
def marking(text,h,j,point,colour,part='fuselage'):
    glyphs={
        '0':'06 17 57 66 61 50 10 01 06','3':'06 17 57 66 65 54 23 52 61 50 10 01','1':'15 37 30/10 50',
        'A':'00 37 60/12 52','H':'00 07/04 64/60 67','-':'13 53',
        '7':'07 67 20','4':'50 57 02 62','C':'66 57 17 06 01 10 50 61',
        'P':'00 07 57 66 64 53 03','5':'67 07 04 54 63 61 50 10 01',
        '8':'14 05 06 17 57 66 65 54 14 03 01 10 50 61 63 54',
        '6':'66 57 27 05 01 10 50 61 63 54 14 03','2':'05 06 17 57 66 65 00 60'}
    verts,faces=[],[]
    for i,ch in enumerate(text):
        for path in glyphs[ch].split('/'):
            q=[Vector((int(u)*.76+6.8*(i-(len(text)-1)*.5)-2.28,int(v)-3.5)) for u,v in path.split()]
            for l,r in zip(q,q[1:]):
                w=(r-l).normalized()
                normal=Vector((-w.y,w.x))
                for idx,t in enumerate(span(0,1,4)):
                    p=l.lerp(r,t)+w*((t-.5)*.72)
                    for k in (-.535,.535):
                        u,v=(p+normal*k)*h/7
                        verts.append(point(j*u,v))
                    if idx:
                        n=len(verts)
                        faces.append((n-4,n-3,n-1,n-2))
    mesh('Historical registration' if text.startswith('CC') else 'Type marking',verts,faces,colour,part)

class Polar:
    base=2.016
    length=TYPES['an74'].size[0]
    stage=a.g.QA/'polar'
    def materials(self):
        d.M['polar']=c.material('Polar vermilion',(.835,.046,.015),.12)
        glass=d.M['bubble']=c.material('Observation blister',(.032,.123,.157),.21)
        glass.diffuse_color[3]=.52
        glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.52
    def apertures(self):
        for l,r,b,loc,part in [(F,A,M,NAV,'cockpit'),(D,a.g.M0,self.base,ICE,'fuselage')]:
            z=3.23
            recess('Observer skin',loc,(l,r,b,z),wall,'white',part)
            phi=math.asin((z-M)/(a.T-M))
            strip('Spine',[[P(s,a.W*cos(t),M+(a.T-M)*sin(t)) for t in span(phi,pi/2,32)]
                for s in (l,r)],'white',part)
        observation(NAV,lambda s,z:wall(s,z,1,-.103),'cockpit')
        observation(ICE,lambda s,z:P(s,1.25 if z<2.656 else 1.25-(z-2.656)*.046/.165,z),'fuselage')
    def lining(self,lo,hi,skin):
        # Remove the flat liner only between two existing frames.
        l,r=7.908-.26,8.53
        for m,n in ((lo,l),(r,hi)):
            strip('Liner',[[P(s,y,z) for y,z in skin] for s in (m,n)],'dusk','fuselage')
        def inside(s,z):
            for (v,u),(y,w) in zip(skin,skin[1:]):
                if z<=w+.0001:return P(s,blend(v,y,(z-u)/(w-u)),z)
            raise ValueError(z)
        recess('Survey liner',ICE,(l,r,skin[0][1],skin[-1][1]),inside,'dusk','fuselage',[z for y,z in skin])
    def instruments(self):
        # A map shelf behind the captain and a second work station facing
        # the port wall. Fittings and cabinet sizes reconstructed.
        block('Map ledge',4.226,4.941,.996,1.332,2.408,2.45,'dusk','cockpit')
        block('Chart',4.393,4.788,1.031,1.301,2.45,2.451,'white','cockpit')
        for i in range(7):
            s=4.426+.049*i
            block('Map meridian',s,s+.003,1.044,1.287,2.451,2.4516,'slate','cockpit')
        for i in range(5):
            y=1.064+.051*i
            block('Map parallel',4.395,4.783,y,y+.003,2.451,2.4516,'slate','cockpit')
        for s in (4.31,4.87):
            rod('Chart support',P(s,1.029,2.408),P(s,1.478,2.106),.014,'steel','cockpit')
        s=ICE[0]
        block('Observer bench',s-.367,s+.379,.897,1.243,1.966,2.001,'control')
        for u in (s-.322,s+.322):
            rod('Desk support',P(u,.93,1.966),P(u,1.197,1.677),.02,'steel','fuselage')
        block('Ice survey console',s+.159,s+.347,.92,1.18,2.001,2.108,'dusk')
        for u in (s+.2,s+.252,s+.304):
            rod('Selector',P(u,.976,2.107),P(u,.976,2.13),.017,'graphite','fuselage')
            block('Console lamp',u-.015,u+.015,1.059,1.089,2.108,2.111,'green')
        for r,lo,hi,m in ((.137,1.171,1.21,'graphite'),(.063,1.208,1.492,'steel'),(.157,1.483,1.568,'graphite')):
            rod('Observer post',P(s,.715,lo),P(s,.715,hi),r,m,'fuselage',n=22)
        a.cushion('Observer seat',s,.715,1.613,.211,.059,.21,0,part='fuselage')
    def escape_hatch(self,j):
        # The photographed starboard hatch has continuous colour across
        # the door. Use a thin perimeter seal over the two painted bands.
        def seal(w):
            return [wall(s,z,j,.014) for s,z in a.rounded(14.91+w,15.426-w,1.945+w,2.858-w,.186-w)]
        strip('Hatch perimeter',[seal(0),seal(.016)],'gasket','fuselage',None,True)
        rod('Hatch release',wall(15.018,2.345,j,.015),wall(15.118,2.345,j,.015),.013,'graphite','fuselage')
    def cabin(self,cheek):
        self.instruments()
        # The port frame is between the cockpit light and the entry door.
        recess('Navigator surround',NAV,(F,5.16,M,3.21),lambda s,z:wall(s,z,1,-.103),'dusk','cockpit')
        for j,tag in SIDES:
            for lo,hi in ((2.346,2.603),(2.197,2.229)):
                # Intersect a plane of constant height with the lofted
                # windshield sill. Let the stripe turn around the brow.
                def sill(i,u,z):
                    s,y=a.station(i,u,a.BOT)
                    w,m,_,_=a.dims(s)
                    q=(z-m)/(GL0-m)
                    return P(s,j*(math.sqrt(w*w*(1-q*q)+y*y*q*q)+.006),z+.005*(1-u) if i==0 else z)
                if lo>M:
                    def typeface(u,v):
                        s=3.414+u
                        i=1 if s<3.22 else 2
                        return sill(i,(s-a.BOT[i][0])/(a.BOT[i+1][0]-a.BOT[i][0]),2.475+v)+Vector((0,.006*j,0))
                    marking('AH-74',.159,j,typeface,'white')
                # Continue both flashes across the curved top of the
                # radome where it wraps in front of the windshield.
                def nose(z,t):
                    l,r=.44,a.BOT[0][0]
                    for _ in range(19):
                        p=(l+r)/2
                        if a.dims(p)[3]<z:l=p
                        else:r=p
                    s=blend(p,1.93,t*t)
                    w,m,b,h=a.dims(s)
                    y=w*math.sqrt(max(0,1-((z-m)/(h-m))**2))
                    return P(s-.004*(1-t),j*(y+.006)*min(1,t*28),z+.005)
                strip('Nose flash',[[nose(z,t) for t in span(0,1,40)]
                         for z in span(lo,hi,20)],'polar','fuselage')
                for i in range(4 if lo>M else 3):
                    # Lower pinstripe runs below the spring line at frame F.
                    if i==2 and lo<M:break
                    strip('Brow stripe',[[sill(i,u,z) for z in span(lo,hi,16)]
                          for u in span(0,1,32)],'polar','cockpit')
                start=F if lo>M else a.BOT[2][0]
                def band(l,r,key=None,left=None,right=None):
                    lfn=left or (lambda z:l)
                    rfn=right or (lambda z:r)
                    strip('Door flash' if key else 'Polar stripe',[
                        [wall(s,z,j,.0064 if key else .005) for s in span(lfn(z),rfn(z),max(2,round((r-l)*11)))]
                        for z in span(lo,hi,32)],'polar','fuselage',key)
                def edge(loc,j):
                    s,z,rx,rz,_=loc
                    return lambda h:s+j*rx*math.sqrt(max(0,1.08**2-((h-z)/rz)**2))
                def notched(l,r,loc):
                    # Clip only the portion inside the elliptical gasket.
                    s,z,rx,rz,_=loc
                    if lo>z+1.08*rz or hi<z-1.08*rz:band(l,r)
                    else:
                        band(l,s,right=edge(loc,-1))
                        band(s,r,left=edge(loc,1))
                if j==1:
                    notched(start,A,NAV)
                    notched(D,14.965,ICE)
                    band(14.965,REAR)
                    if lo>M:
                        band(A+.027,(A+D)*.5,'entry_L',right=edge(((A+D)/2,2.51,.103,.103,0),-1))
                        band((A+D)*.5,D-.027,'entry_L',left=edge(((A+D)/2,2.51,.103,.103,0),1))
                    else:band(A+.027,D-.027,'entry_L')
                else:
                    for l,r in [(start,A),(A,D),(D,14.974),(14.974,REAR)]:band(l,r)
                # The line climbs on the fixed cheeks, clear of the moving ramp.
                from functools import lru_cache
                @lru_cache(None)
                def profile(s,u):
                    return cheek(s,j,u).z
                def aft(s,z):
                    u=(s-REAR)/(22.87-REAR)
                    target=2.475+1.075*u+(z-2.475)*(1-u*.92)
                    x,y=0.,1.
                    for _ in range(17):
                        f=(x+y)/2
                        if profile(s,f)<target:x=f
                        else:y=f
                    return cheek(s,j,f)+Vector((0,.007*j,.002))
                if lo>M:
                    marking('CCCP-58642',.257,j,lambda u,v:aft(18.415+u,2.871+.015*u+v)+Vector((0,.007*j,0)),'ink')
                strip('Swept flash',[[aft(s,z) for z in span(lo,hi,7)] for s in span(REAR,22.87,69)],'polar','fuselage')
    def fin(self,j):
        # High visibility fields on the fixed fin. Rudder colour follows
        # the individual blades, with no static overlay across a hinge.
        for l,r,b,t in ((.33,2.62,4.152,5.815),(.33,2.62,7.313,8.044),
                        (1.438,2.538,6.143,6.988)):
            strip('Polar tail mark',[[tail.vs(z,u,j,.008) for u in span(l,r,46)]
                for z in span(b,t,12)],'polar','vstab')
    def finish(self):
        for ob in d.OBJECTS:
            name=ob.name.split('.')[0]
            if name in ('Rear rudder lower','Rudder trim','Tail box','Inverted slat','Elevator horn','Elevator','Servo tab','Elevator trim','T fairing'):
                ob.data.materials[0]=d.M['polar']
        for j,t in SIDES:
            motor=a.jet.Jet(j,t)
            for side in (-1,1):
                key='bonnet_'+t+('_in' if side*j<0 else '_out')
                for l,r,k in ((.268,a.jet.OPEN-.014,None),(a.jet.OPEN+.002,a.jet.END-.002,key),
                          (a.jet.END+.017,4.486,None)):
                    motor.wrap('Nacelle flash',l,r,side*1.531,side*1.681,'polar',k,.005,30,7)

if __name__=='__main__':
    old_root,old_x,old_length=d.ROOT,d.X,a.g.L
    nose=a.ROWS[:]
    # More rounded chin and blunt high-contrast radome cap in the
    # contemporary factory starboard photo. Match the common glazing sill.
    a.ROWS[1:7]=[(.012,.116,1.576,1.492,1.671),(.061,.233,1.589,1.388,1.782),
        (.216,.424,1.618,1.26,1.963),(.443,.551,1.65,1.162,2.073),
        (.798,.732,1.727,1.085,2.221),(1.255,.929,1.772,1.009,2.391)]
    a.dims.cache_clear()
    try:
        a.g.L=Polar.length
        a.build(Polar())
    finally:
        a.ROWS[:]=nose
        a.dims.cache_clear()
        d.ROOT,d.X,a.g.L=old_root,old_x,old_length
