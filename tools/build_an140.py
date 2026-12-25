"""An-140-100 52-place regional aircraft in metres. See README for fitted stations.
Anchors are shared with the An-140-specific wheel bay and high wing.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import regional_gear as g
from regional_gear import *
from build_an72 import contour
# Circular passenger section, slightly raised APU outlet and upswept keel.
F=4.051
FT=14.448
Z0=1.555
Z1=3.336
LAST=16.411
NY=1.51
AFT=[(LAST,1.41,CENTRE,1.238,3.782),(17.317,1.304,2.485,1.431,3.772),
     (18.424,1.108,2.592,1.743,3.743),(19.612,.846,2.742,2.020,3.679),
     (20.545,.575,2.844,2.318,3.554),(21.172,.411,2.896,2.478,3.366),(21.570,.304,2.941,2.642,3.247)]
# Height and half-width at the flight-deck waist.
BOW=[(0,.012,1.529,1.518,1.544),(.015,.087,1.534,1.441,1.616),
 (.065,.192,1.553,1.374,1.711),(.178,.318,1.584,1.302,1.819),
 (.43,.503,1.661,1.209,1.993),(.743,.647,1.738,1.114,2.156),
 (1.008,.784,1.816,1.005,2.306),(1.51,.941,1.977,1.005,2.523),
 (2.209,1.166,2.16,1.005,2.747),(2.772,1.302,2.282,1.005,3.174),
 (3.358,1.387,2.357,.976,3.705),(F,1.41,CENTRE,BELLY,3.782)]
@lru_cache(None)
def bow(s):return c.profile(BOW,s)
def cabin(s,z,j,h=0):
    bot=BELLY+.276*ease01((s-FT)/(LAST-FT))
    r=CENTRE-(bot if z<CENTRE else BELLY)
    y=1.41*math.sqrt(max(0,1-((z-CENTRE)/r)**2))
    return P(s,j*(y+h),z)
def box(name,s1,s2,y1,y2,z1,z2,m,k=None,part='fuselage'):
    strip(name,[[P(s,y,z) for y,z in [(y1,z1),(y2,z1),(y2,z2),(y1,z2)]] for s in (s1,s2)],m,part,k,True,True)
def wingmark(s,z,j,fn,k=None):
    for h,dy,col in [(.007,.011,'brass'),(.005,-.028,'ocean'),(.007,-.066,'brass')]:
        strip('Waist stripe',[[fn(a,z(a)+dy+dz,j,h) for dz in (0,.039 if col=='ocean' else .008)] for a in s],col,'fuselage',k)

def fore(j):
    # Lower nose has a shallow flattened chin locally, to match the seam of
    # the two sets of doors. Their aperture goes through both shell layers.
    def lo(s,u):
        w,m,b,top=bow(s)
        y=w*sin(u)
        z=m-(m-b)*cos(u)
        f=ease01((s-.45)/(g.N0-.45))*(1-ease01((s-g.N1)/.696))
        z=mix(z,g.nose_bottom(s,y),f*(1-ease01((y-NW)/.357)))
        return P(s,j*y,z)
    for a,b,n in [(0,.178,19),(.178,1.008,33),(1.008,2.772,40),(2.772,F,26)]:
        def cross(s):
            p=math.asin(NW/bow(s)[0]) if a==N0 else 0
            return [lo(s,u) for u in span(p,pi/2,44)]
        strip('Chin', [cross(s) for s in span(a,b,n)],'white','fuselage')
    # The lower windshield rail dives towards a short low radome in profile.
    # Boundary stations and the corner post are shared by three separate
    # windscreen panes per side, with a true centre mullion.
    def hood(s,u):
        w,m,b,t=bow(s)
        return P(s,j*w*sin(u),m+(t-m)*cos(u))
    for a,b,n in [(0,.43,32),(.43,.853,17),(.853,NY,18)]:
        strip('Radome',[[hood(s,u) for u in span(0,pi/2,44)] for s in span(a,b,n)],'white','fuselage')
    pts=[lo(0,u) for u in span(0,pi/2,44)]+[hood(0,u) for u in span(pi/2,0,44)[1:]]
    mesh('Radome tip',pts,[tuple(range(len(pts)))],'white','fuselage',None,False)
    rail('Radome break',[fn(.853,a) for fn,aa in ((lo,span(0,pi/2,43)),(hood,span(pi/2,0,43)[1:])) for a in aa],.0045,'steel')
    # Loft from the nose arch up to the cowl below the windscreen.
    bottom=[(1.622,0,2.553),(1.859,.792,2.577),(2.368,1.163,2.579),(3.121,1.364,2.614)]
    top=[(2.186,0,3.106),(2.363,.687,3.107),(2.579,1.025,3.117),(3.130,1.221,3.132)]
    widths=[0,.763,1.041,1.31]
    def edge(row,i,t):
        v=Vector(row[i]).lerp(Vector(row[i+1]),t)
        return P(v.x,j*v.y,v.z)
    def fore_w(i,t,v,h=0):
        p=edge(bottom,i,t).lerp(edge(top,i,t),v)
        return p+Vector([(.83,.319*j,.432),(.46,.83*j,.332),(.126,.951*j,.255)][i])*h
    for i in range(3):
        def base(u):
            if i==0:return hood(NY,u*1.027)
            if i==1:return hood(NY,1.027+(pi/2-1.027)*u)
            s=mix(NY,bottom[3][0],u)
            return P(s,j*bow(s)[0],bow(s)[1])
        strip('Nose cheek',[[base(t).lerp(edge(bottom,i,t),u) for u in span(0,1,12)] for t in span(0,1,34)],'white','cockpit')
        # Explicit transparent glazing recessed in a double sill.
        for a,b,u,v,mat in [(0,.038,0,1,'white'),(.964,1,0,1,'white'),(.038,.964,0,.067,'white'),(.038,.964,.935,1,'white'),
                             (.038,.964,.067,.935,'deckglass')]:
            strip('Windscreen' if mat=='deckglass' else 'Cab post',
              [[fore_w(i,t,z) for z in span(u,v,7)] for t in span(a,b,9)],mat,'windshield')
        pts=[fore_w(i,a,b,.002) for a,b in [(.038,.067),(.964,.067),(.964,.935),(.038,.935),(.038,.067)]]
        rail('Window gasket',pts,.013,'graphite','windshield')
        def crown(u):
            return P(F,j*1.41*sin(u),CENTRE+1.41*cos(u))
        def roof(t,u):
            p=edge(top,i,t)
            a=mix(widths[i],widths[i+1],t)
            q=crown(a)
            # Pull the deck out into an arch that flattens towards the cabin.
            q.y*=.897
            q.z=CENTRE+1.41*math.sqrt(1-(q.y/1.41)**2)
            v=p.lerp(q,u)
            v.z=mix(p.z,q.z,1-(1-u)**2.6)
            return v
        strip('Eyebrow',[[roof(t,u) for t in span(0,1,21)] for u in span(0,1,27)],'white','cockpit')
        if i==0:
            rail('Wiper blade',[fore_w(0,t,.117+.025*t,.032) for t in span(.127,.886,12)],.012,'gasket','windshield')
            rail('Wiper arm',[fore_w(0,.943,.026,.015),fore_w(0,.622,.121,.039),fore_w(0,.468,.13,.039)],.009,'steel','windshield')
    # Close the quarter behind the aft cockpit post, respecting the true
    # two different longitudinal positions of the upper and lower corners.
    phi=math.asin(.897*sin(widths[-1]))
    def side(u):
        z=bow(mix(bottom[-1][0],F,u))
        a=P(mix(bottom[-1][0],F,u),j*z[0],z[1])
        b=roof(1,u)
        row=[]
        for t in span(0,1,32):
            p=P(bottom[-1][0],j*bow(bottom[-1][0])[0],bow(bottom[-1][0])[1]).lerp(edge(bottom,2,1).lerp(edge(top,2,1),clamp((t-.29)/.71)),clamp(t/.29))
            q=crown(pi/2-(pi/2-phi)*t)
            v=p.lerp(q,u)
            v+= (1-t)*(a-P(bottom[-1][0],j*bow(bottom[-1][0])[0],bow(bottom[-1][0])[1]).lerp(crown(pi/2),u))
            v+= t*(b-edge(top,2,1).lerp(crown(phi),u))
            row.append(v)
        return row
    strip('Aft post', [side(u) for u in span(0,1,27)],'white','cockpit')
    # Side pinstripe follows the lower lobe from the radome break.
    def waist(s):
        w,m,b,t=bow(s)
        return mix(m-.062,2.075,ease01((s-.853)/(F-.853)))
    def skin(s,z,j,h):
        w,m,b,t=bow(s)
        return P(s,j*(w*math.sqrt(1-((z-m)/(m-b))**2)+h),z)
    wingmark(span(.853,F,76),waist,j,skin)
    for x,r in [(2.757,.031),(2.821,.018)]:
        y=bow(x)[0]+.013
        rod('Static port',P(x,j*(y-.039),2.21),P(x,j*y,2.21),r,'steel','fuselage')
    rail('Pitot tube',[P(2.829,j*1.217,2.006),P(2.772,j*1.382,1.973),P(2.494,j*1.382,1.973)],.012,'chrome','cockpit')

def lower(j):
    def key(s,u):
        bot=BELLY+.276*ease01((s-FT)/(LAST-FT))
        a=math.asin((Z0-CENTRE)/(CENTRE-bot))
        return P(s,j*1.41*cos(mix(-pi/2,a,u)),CENTRE+(CENTRE-bot)*sin(mix(-pi/2,a,u)))
    def row(s):
        a=ease01((s-8.294)/(M0-8.294))*(1-ease01((s-M1)/(14.216-M1)))
        curve=[]
        for u in span(0,1,21):
            pt=P(s,j*u*OUT,BOTTOM)
            curve.append(key(s,u*.567).lerp(pt,a))
        for u in span(0,1,40)[1:]:
            y,z=g.curve(u)
            curve.append(key(s,.567+u*.33).lerp(P(s,j*y,z),a))
        for u in span(0,1,17)[1:]:
            pt=P(s,j*ARCH,TOP).lerp(key(s,1),u)
            pt.z+=.065*sin(pi*u)
            curve.append(key(s,.897+u*.103).lerp(pt,a))
        return curve
    def lid(s):
        p=key(s,1)
        return [P(s,j*ARCH,TOP).lerp(p,u)+Vector((0,0,.065*sin(pi*u))) for u in span(0,1,17)]
    strip('Sponson crown',[lid(s) for s in span(M0,M1,14)],'ice','fuselage')
    for a,b,n in [(F,6.042,6),(7.054,8.294,5),(8.294,M0,33),(M1,14.216,45),(14.216,LAST,25)]:
        strip('Wing root belly' if b==M0 or a==M1 else 'Lower lobe',[row(s) for s in span(a,b,n)],'ice' if b==M0 or a==M1 else 'white','fuselage')
    # Port underfloor hatch opens inward into a tub with a floor lip.
    a,b=6.042,7.054
    u0,u1=.539,.916
    if j==1:
        for u,v in [(0,u0),(u1,1)]:
            strip('Hold shoulder',[[key(s,t) for t in span(u,v,30)] for s in (a,b)],'white','fuselage')
        k='bag_lid'
        h=key(a,u1)
        joint(k,h,XAX,rad(-18),'lower_hold','fuselage')
        d.RIG[k]['travel']=(0,-.491,-.033)
        strip('Baggage hatch',[[key(s,t) for t in span(u0+.004,u1-.004,16)] for s in (a+.004,b-.004)],'control','fuselage',k)
        for s in (a,b):
            strip('Hold station',[[key(s,t),P(s,.01,key(s,t).z)] for t in span(u0,u1,24)],'liner','fuselage')
        for u in [u0,u1]:
            pt=key(a,u)
            strip('Hold sill',[[key(s,u),P(s,0,pt.z)] for s in (a,b)],'slate','fuselage')
        box('Hold inboard bulkhead',a,b,-.01,.01,key(a,u0).z,key(a,u1).z,'graphite')
        pt=key(a+.4,u0+.071)
        rod('Bag latch',pt,P(b-.4,pt.y,pt.z),.01,'steel','fuselage',k)
    else:strip('Belly station',[row(s) for s in (a,b)],'white','fuselage')
    for s,z,r in [(9.15,1.302,.036),(12.02,1.266,.037),(12.527,1.26,.042)]:
        path=row(s)
        depth=max(j*(a.y+(b.y-a.y)*(z-a.z)/(b.z-a.z)) for a,b in zip(path,path[1:]) if a.z<=z<b.z)
        rod('Service cover',P(s,j*(depth-.029),z),P(s,j*(depth+.009),z),r,'steel','fuselage')

def aft(j):
    def q(s,u,h=0):
        w,m,b,t=c.profile(AFT,s)
        return P(s,j*(w+h)*cos(u),m+((t-m if u>0 else m-b)+h)*sin(u))
    for a,b in [(LAST,19.38),(19.38,21.57)]:
        strip('Tail cone',[[q(s,t) for t in span(-pi/2,pi/2,92)] for s in span(a,b,44)],'white','fuselage')
        for f,k,m in [(0,.039,'ocean'),(.039,.008,'brass'),(-.038,.008,'brass')]:
            strip('Rising cheatline',[[q(s,math.asin((-.325+v)/1.134),.006) for v in (f,f+k)] for s in span(a,b,44)],m,'fuselage')
    for s in (19.784,20.234):
        for x in span(s,s+.239,7):
            strip('APU vent',[[q(u,t,.006) for t in span(.14,.39,7)] for u in (x,x+.016)],'graphite','fuselage')
    for x0,x1,r0,r1,m in [(21.569,21.663,.306,.27,'alloy'),(21.663,21.688,.27,.248,'steel'),(21.688,21.222,.248,.218,'graphite')]:
        strip('APU exhaust',[[P(s,j*r*cos(t),2.941+r*sin(t)) for t in span(-pi/2,pi/2,34)] for s,r in ((x0,r0),(x1,r1))],m,'fuselage')
    rod('Exhaust recess',P(21.215,0,2.941),P(21.226,0,2.941),.219,'gasket','fuselage',None,48) if j==1 else None

def panels(j):
    # Composite panel with unbroken skins around real apertures.
    def sheet(name,a,b,c,e,m='white',k=None,ns=2,nz=17,h=0):
        if b-a<1.e-5 or e-c<1.e-5:return
        strip(name,[[cabin(s,z,j,h) for z in span(c,e,nz)] for s in span(a,b,ns)],m,'fuselage',k)
    def stripe(a,b,k=None):
        wingmark(span(a,b,5),lambda s:2.075,j,cabin,k)
    def port(a,b,w,z,k=None,lo=Z0,hi=Z1,h=.405):
        # Keep the rounded glass and its recess with the moving door.
        s=(a+b)*.5
        p,q=s-w/2,s+w/2
        l,u=z-h/2,z+h/2
        for x,y,z0,z1 in [(a,p,lo,hi),(q,b,lo,hi),(p,q,lo,l),(p,q,u,hi)]:
            sheet('Pressure shell',x,y,z0,z1,'white',k)
        v=contour(p,q,l,u,.076,8)
        def loop(f,r):
            return [cabin(s+(x-s)*f,z+(y-z)*f,j,r) for x,y in v]
        # Match the rectangle around a curved window to the rounded corners.
        rect=[(s+dx*a1,z+dz*a1) for x,y in v for dx,dz in [(x-s,y-z)] for a1 in [1/max(abs(2*dx/w),abs(2*dz/h))]]
        strip('Window corners',[[cabin(x,y,j,0) for x,y in rect],loop(1,0)],'white','fuselage',k,True)
        strip('Window seal',[loop(f,r) for f,r in [(1,0),(.971,.004),(.916,.002),(.91,-.026),(.924,-.038)]],'graphite','fuselage',k,True)
        strip('Cabin glazing',[loop(f,-.009+.01*(1-f*f)) for f in (.916,.87,.69,.45,.22,.01)],'deckglass','fuselage',k,True,True)
        stripe(a,b,k)
    # Pairs of apertures at staggered frame intervals (manual fig. 2.1).
    wins=[5.898,6.466,7.396,7.978,8.895,9.49,10.368,11.208,12.318,12.911,13.852,14.458]
    w0,w1=4.688,5.673
    d0,d1=15.216,16.13
    bounds=[w1]+[(x+y)*.5 for x,y in zip(wins,wins[1:])]+[14.903]
    for a,b,s in zip(bounds,bounds[1:],wins):
        r=min(s-a,b-s)-.003
        if s-r>a:sheet('Frame',a,s-r,Z0,Z1);stripe(a,s-r)
        port(s-r,s+r,.298,2.745)
        if s+r<b:sheet('Frame',s+r,b,Z0,Z1);stripe(s+r,b)
    def door(a,b,lo,hi,key):
        sheet('Spandrel',a,b,hi,Z1)
        sheet('Sill',a,b,Z0,lo)
        for z in (lo,hi):
            strip('Frame sill',[[cabin(s,z,j,v) for v in (0,-.072)] for s in span(a,b,5)],'graphite','fuselage')
        for s in (a,b):
            strip('Door jamb',[[cabin(s,z,j,v) for v in (0,-.072)] for z in span(lo,hi,28)],'graphite','fuselage')
        x,y,l,u=a+.008,b-.008,lo+.01,hi-.01
        for z in (l,u):
            strip('Door edge',[[cabin(s,z,j,v) for v in (0,-.035)] for s in span(x,y,6)],'alloy','fuselage',key)
        for s in (x,y):
            strip('Door edge',[[cabin(s,z,j,v) for v in (0,-.035)] for z in span(l,u,32)],'alloy','fuselage',key)
        if key in ('entry','service'):
            port(x,y,.202,2.964,key,l,u,.218)
            latch=(x+.191,2.453)
        else:
            port(x,(x+y)/2,.276,2.745,key,l,u)
            port((x+y)/2,y,.276,2.745,key,l,u)
            latch=(y-.192,2.286)
        s,z=latch
        rail('Recess',[cabin(t,z,j,.007) for t in span(s-.073,s+.073,4)],.023,'slate','fuselage',key)
        rail('Handle',[cabin(t,z+.006,j,.023) for t in span(s-.072,s+.043,4)],.013,'chrome','fuselage',key)
    # Exterior hinges on the leading edge of the large door and trailing
    # edge of the service door. Extend both links before swinging the door.
    def swing(key,s,sign,ch):
        arm='elbow_'+key
        arm0=s-.349*sign
        arm1=s+.042*sign
        a=P(arm0,-1.461,2.344)
        b=P(arm1,-1.461,2.344)
        angle=sign*rad(36)
        seq=[(0,0),(.42,1),(1,1)]
        joint(arm,a,ZAX,angle,ch,'fuselage',motion=seq)
        joint(key,b,ZAX,1,ch,'fuselage',arm,motion=[(0,0),(.42,-angle),(1,sign*rad(99)-angle)])
        for z in (2.232,2.484):
            ax=P(arm0,-1.461,z)
            end=P(arm1,-1.461,z)
            rod('Bay bearing',ax,cabin(arm0,z,-1,-.011),.021,'alloy','fuselage')
            rod('Gate link',ax,end,.012,'steel','fuselage',arm)
            rod('Gate attachment',end,cabin(arm1,z,-1,-.003),.019,'ice','fuselage',key)
    sheet('Forward cabin',F,w0,Z0,Z1);stripe(F,w0)
    if j==1:
        port(w0,5.198,.285,2.745)
        port(5.198,w1,.29,2.745)
        for s in (w0,5.198):
            sheet('Exit decal',s,s+.015,2.032,3.218,'ice',h=.003)
        for z in (2.032,3.218):
            sheet('Exit decal',w0,5.198,z,z+.015,'ice',h=.003)
    else:
        swing('freight',w0,1,'cargo_fwd')
        door(w0,w1,1.873,3.163,'freight')
    if j==1:
        stairs(d0,d1)
        door(d0,d1,1.59,3.27,'entry')
    else:
        d0,d1=15.362,15.984
        swing('service',d1,-1,'service_door')
        door(d0,d1,1.874,3.164,'service')
    sheet('Frame',14.903,d0,Z0,Z1);stripe(14.903,d0)
    sheet('Frame',d1,LAST,Z0,Z1);stripe(d1,LAST)
    strip('Cabin crown',[[P(s,j*1.41*sin(t),CENTRE+1.41*cos(t)) for t in span(0,math.acos((Z1-CENTRE)/1.41),32)]
          for s in span(F,LAST,54)],'white','fuselage')

def stairs(a,b):
    k='entry'
    p=P(a,1.179,1.585)
    theta=rad(151)
    joint(k,p,XAX,-theta,'cabin_doors','fuselage')
    # Individual treads counter-rotate inside their own joint, so the
    # stepping surface is level when extended. Both rails use parallel links.
    for i in range(6):
        z=1.758+i*.249
        y=.972
        key=f'tread{i}'
        joint(key,P(a,y,z),XAX,theta-pi/2,'cabin_doors','fuselage',k,motion=[(0,0),(.41,0),(.821,1),(1,1)])
        box('Step',a+.123,b-.123,y-.014,y+.014,z-.11,z+.11,'slate',key)
        box('Noseline',a+.123,b-.123,y-.016,y+.014,z+.096,z+.111,'gold',key)
        rod('Step pin',P(a+.07,y,z),P(b-.07,y,z),.014,'steel','fuselage',k)
    for i,s in enumerate((a+.087,b-.087)):
        box('Stringer',s-.021,s+.021,.936,1.008,1.669,3.197,'steel',k)
        for z0 in [1.824,2.26,2.34]:
            rod('Pad',P(s,.962,z0),cabin(s,z0,1,-.012),.021,'control','fuselage',k)
        s+=.023*(2*i-1)
        for n,z in enumerate([2.347,3.135]):
            key=f'arm{i}_{n}'
            y=.875
            joint(key,P(s,y,z),XAX,-(pi-theta),'cabin_doors','fuselage',k)
            rod('Baluster',P(s,y,z),P(s,y,z-.66),.014,'chrome','fuselage',key)
            rod('Rail pivot',P(s-.018,y,z),P(s+.018,y,z),.018,'alloy','fuselage',k)
            sx=s+.041*(2*i-1)
            rod('Rail link pin',P(s,y,z-.66),P(sx,y,z-.66),.014,'steel','fuselage',key)
            if n:continue
            bar=f'rail{i}'
            joint(bar,P(s,y,z-.66),XAX,pi-theta,'cabin_doors','fuselage',key)
            rod('Handrail',P(sx,y,z-.681),P(sx,y,z+.238),.019,'graphite','fuselage',bar)
    # Nested stay slides down the edge of the stair after
    # the door clears the header; the roller just touches the tarmac.
    mid=a+.104
    edge=P(mid,.789,2.544)
    local=P(mid,.789,3.02)
    extend=p.z+(.041-p.z+sin(theta)*(edge.y-p.y))/cos(theta)-local.z
    k2='roller_arm'
    joint(k2,edge,XAX,0,'cabin_doors','fuselage',k,motion=[(0,0),(.42,0),(.95,1),(1,1)])
    d.RIG[k2]['travel']=(0,0,extend)
    for z in (2.616,2.916):
        rod('Roller mount',P(mid,.995,z),P(mid,.813,z),.015,'alloy','fuselage',k)
    rod('Roller tube',P(mid,.789,2.396),P(mid,.789,2.963),.025,'steel','fuselage',k)
    rod('Roller support',P(mid,.789,2.415),local,.017,'chrome','fuselage',k2)
    rod('Stair wheel',local-Vector((.022,0,0)),local+Vector((.022,0,0)),.041,'rubber','fuselage',k2,32)

def interior():
    def cushion(name,s,y,z,w,h,length,tilt,m='slate'):
        r=min(.038,h*.55,w*.53,length*.5)
        def hoop(a,zp):
            return [P(s+tilt*(v-z)+a,y+u,v) for u,v in contour(-w+zp,w-zp,z-h+zp,z+h-zp,r-zp,4)]
        strip(name,[hoop(a,q) for a,q in ((-length,r*.77),(-length+.012,0),(length-.012,0),(length,r*.77))],m,'fuselage',None,True,True)
    def seat(s,y,z):
        cushion('Seat bottom',s-.205,y,z+.414,.219,.054,.216,0)
        cushion('Seat back',s,y,z+.715,.221,.336,.05,.117)
        cushion('Headrest',s+.033,y,z+1.093,.199,.083,.063,.117,'ice')
        rod('Seat leg',P(s-.217,y,z),P(s-.145,y,z+.389),.029,'alloy','fuselage')
    for j,side in SIDES:
        for i in range(13):
            s=5.346+i*.78
            for y in (.457,.911):seat(s,j*y,FLOOR)
            for y in (.225,.686,1.143):
                box('Arm rest',s-.397,s,j*y-.018,j*y+.018,2.181,2.219,'graphite')
        strip('Hat rack',[[P(s,j*y,z) for y,z in [(.647,3.376),(.625,3.261),(.647,3.192),(.702,3.14),(.788,3.122),(1.124,3.109),(1.11,3.16)]]
              for s in (5.712,14.871)],'ice','fuselage',None,False,True)
        seat(3.757,j*.518,1.776)
    # The lower lobe rises aft of row 13. Follow the reduced cross-section
    # to the pressure partition, including the underside of the floor.
    strip('Cabin floor',[[cabin(s,z,j,-.023) for z,j in
           [(FLOOR,1),(FLOOR,-1),(FLOOR-.042,-1),(FLOOR-.042,1)]]
           for s in [4.093,FT,*span(FT,16.388,26)[1:]]],'dusk','fuselage',None,True,True)
    box('Aisle',4.093,16.16,-.238,.238,FLOOR,FLOOR+.006,'slate')
    strip('Aft partition',[[cabin(s,z,j,-.029) for j in [1,-1] for z in span(FLOOR,3.22,30)[::j]]
             for s in [16.34,16.393]],'ice','fuselage',None,True,True)
    box('Galley',16.172,16.346,-.926,-.068,FLOOR,3.156,'alloy')
    box('Front bulkhead',4.143,4.209,-1.119,1.119,FLOOR,3.199,'ice')
    box('Flight deck door',4.127,4.232,-.296,.296,FLOOR,3.298,'slate')
    def deck(n,a,b,y,v,z,h,m):box(n,a,b,y,v,z,h,m,None,'cockpit')
    deck('Deck',2.808,4.142,-.95,.95,1.706,1.776,'graphite')
    deck('Instrument hood',2.386,2.799,-.821,.821,2.487,2.545,'graphite')
    deck('Main panel',2.487,2.77,-.803,.803,2.154,2.49,'slate')
    deck('Throttle quadrant',2.796,3.61,-.167,.167,1.773,2.234,'dusk')
    for j,side in SIDES:
        y=j*.497
        rod('Yoke stem',P(3.06,y,1.772),P(3.09,y,2.301),.022,'steel','cockpit')
        rail('Wheel rim',[P(3.09,y+v,2.301+q) for v,q in [(-.148,.088),(-.147,0),(-.128,-.062),(0,-.009),(.126,-.062),(.147,0),(.148,.088)]],.015,'graphite','cockpit')
        for i in range(3):
            t=j*(.222+.226*i)
            deck('EFIS display',2.767,2.779,t-.097,t+.097,2.301,2.469,'gasket')
            deck('Flight director',2.779,2.782,t-.079,t+.079,2.381,2.452,'sky')
            deck('Horizon',2.779,2.782,t-.079,t+.079,2.313,2.381,'brass')
            for x in range(2):
                a=P(2.771,t-.056+x*.112,2.256)
                rod('Dial',a,a+Vector((-.026,0,0)),.036,'gasket','cockpit',None,20)
        for i in range(2):
            a=P(2.879,j*(.038+.063*i),2.232)
            b=a+Vector((.021,0,.148))
            rod('Throttle',a,b,.012,'steel','cockpit')
            rod('Grip',b-Vector((0,.027,0)),b+Vector((0,.027,0)),.018,'graphite','cockpit')
    for s,z in [(3.89,3.74),(13.797,3.763)]:
        d.extrude('VHF aerial',[P(s,0,z),P(s+.12,0,z+.238),P(s+.169,0,z+.23),P(s+.189,0,z)],(0,.024,0),'white','fuselage')

LABEL=dict(LABELS,cabin_doors=('後登機梯','Rear airstair','後部タラップ扉'),
           cargo_fwd=('前貨門','Forward freight door','前方貨物扉'),service_door=('後服務門','Service door','後部サービス扉'),
           lower_hold=('地板下行李艙','Underfloor baggage hatch','床下手荷物扉'))

def body():
    d.M['deckglass']=c.material('Deck glass',(.012,.055,.082),.24)
    gl=d.M['deckglass']
    gl.diffuse_color[3]=.687
    gl.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.687
    for j,_ in SIDES:
        fore(j)
        lower(j)
        panels(j)
        aft(j)
    interior()

def build():
    setup('--stage' in sys.argv)
    g.gear()
    body()
    import regional_wing as wing
    wing.tail()
    wing.wing()
    import regional_power as engine
    engine.geometry()
    LABEL.update(wing.LABEL_WING,reverse=('地面反槳','Ground reverse pitch','地上リバースピッチ'))
    anchors=dict(engine=P(7.57,4.45,3.652),wing=P(9.467,6.648,3.98),wingtip=P(9.02,12.633,4.03),vstab=P(20.37,0,6.153),hstab=P(20.491,2.709,3.19),cockpit=P(3.158,0,3.434),windshield=P(2.069,.619,2.882),fuselage=P(8.27,1.41,2.717),gear=P(MAIN,TRACK,.556))
    finish(anchors,LABEL)
if __name__=='__main__':build()
