"""An-72 series swept T-tail in metres. See models/blender/README.md.
Reconstructed airfoils, angular limits, hinge fittings and markings, not CAD.
X nose, Y port, Z up. Axes remain straight through the swept outer skins.
"""
from airframe_parts import *
from coaler_gear import P,L,H,XAX,YAX,ZAX,SIDES,phase
from build_an8 import rail,ease

STING=25.436  # pressurised body ends ahead of the top fairing
Z0=4.194
Z1=7.855
ZH=8.298
K=.734
HS=4.977
E=.099
def vLE(z):return 19.889+K*(z-Z0)
def v1(z):return vLE(z)+2.627
def v2(z):return vLE(z)+3.327
def vTE(z):return vLE(z)+4.013+max(0,1-(z-Z0)/1.65)*.453
def hLE(y):return 23.327+.386*y
def hAX(y):return 25.627+E*y
def hTE(y):return 26.765-.011*y
def hTAB(y):return hTE(y)-.202
def vZ(z,s,y=0):return P(s,y,z)
def flange(fn,w,axis,side):
    # The mouth of the stationary piece wraps around the rotating nose.
    # Slope of the hinge changes the apparent radius in a station cut.
    return [fn(-w*math.hypot(1,axis)*cos(t),side*w*sin(t)) for t in span(pi/2,-pi/2,16)]
def sweep_pin(tag,a,b,r,part,key):
    rod(tag,a,b,r,'chrome',part,key,18)

def vthick(u):
    return c.profile([(0,.0015),(.018,.056),(.054,.091),(.135,.138),(.364,.201),(.752,.256),
        (1.161,.267),(1.802,.236),(2.257,.194),(2.627,.159),(3.327,.092),(4.013,.006)],u)[0]
def vs(z,u,j,h=.004):return P(vLE(z)+u,j*(vthick(u)+h),z)

def segment(name,rows,part,key,start=True,end=True):
    # Isolate end faces from swept skins so fan triangulation cannot
    # distort the interpolated leading and trailing edge normals.
    strip(name,rows,'white',part,key,True)
    for row,cap in [(rows[0],start),(rows[-1],end)]:
        if cap:mesh(name,row,[tuple(range(len(row)))],'white',part,key,False)

def vertical(polar=None):
    part='vstab'
    axis=(-K,0,1)
    # The rudder runs on two distinct, parallel lines. Only the lower
    # second segment carries a trim tab. Its root has extra chord.
    joint('rudder_first',P(v1(Z0),0,Z0),axis,rad(11),'rudder',part)
    for n in ('upper','lower'):
        joint('rudder_'+n,P(v2(Z0),0,Z0),axis,rad(12 if n=='upper' else 16),
              'rudder',part,'rudder_first')
    joint('yaw_balance',P(v2(4.507)+.446,0,4.507),axis,-rad(17),
          'yaw_trim',part,'rudder_lower',motion=[(-1,-1),(0,0),(1,1)])
    def fin(z):
        pos=lambda u,y:P(vLE(z)+u,y,z)
        ss=ease(0,2.627,55)
        return ([pos(s,vthick(s)) for s in ss[:-1]]+
                flange(lambda x,y:pos(2.627+x,y),.159,K,1)+
                [pos(s,-vthick(s)) for s in ss[-2::-1]])
    strip('Dorsal spar',[fin(z) for z in span(3.92,ZH-.063,32)],'white',part,None,True,True)
    def fore(z):
        at=lambda x,y:P(v1(z)+x,y,z)
        us=span(0,.7,18)
        thick=lambda u:vthick(u+2.627)-.012*(1-u/.7)
        return ([at(u,thick(u)) for u in us[1:-1]]+
                flange(lambda x,y:at(.7+x,y),.092,K,1)+
                [at(u,-thick(u)) for u in us[-2:0:-1]]+flange(at,.147,K,-1))
    if polar:
        for lo,hi,coat in [(Z0,5.815,'polar'),(5.815,7.313,'white'),(7.313,Z1,'polar')]:
            rings=[fore(z) for z in span(lo,hi,14)]
            strip('Power rudder',rings,coat,part,'rudder_first',True)
            for row,cap in ((rings[0],lo==Z0),(rings[-1],hi==Z1)):
                if cap:mesh('Rudder edge',row,[tuple(range(len(row)))],coat,part,'rudder_first',False)
    else:
        strip('Power rudder',[fore(z) for z in span(Z0,Z1,27)],'control',part,'rudder_first',True,True)
    def leaf(z,trim):
        at=lambda x,y:P(v2(z)+x,y,z)
        length=vTE(z)-v2(z)
        us=span(0,.446 if trim else length,20)
        def skin(i):
            u=us[i]
            if u<.446:return .08-.044*u/.446
            return .036-.031*(u-.446)/(length-.446)
        edge=(flange(lambda x,y:at(.446+x,y),.036,K,1) if trim else
              [at(length,.005),at(length,-.005)])
        return ([at(us[i],skin(i)) for i in range(1,20)]+edge+
                [at(us[i],-skin(i)) for i in range(19,0,-1)]+flange(at,.080,K,-1))
    split=5.912
    for a,b,fl,k in [(Z0,4.49,False,'lower'),(4.49,5.572,True,'lower'),
                     (5.572,split-.009,False,'lower'),(split+.009,Z1,False,'upper')]:
        if polar and k=='upper':
            for lo,hi,coat in [(a,7.313,'white'),(7.313,b,'polar')]:
                rows=[leaf(z,fl) for z in span(lo,hi,14)]
                strip('Rear rudder upper',rows,coat,part,'rudder_upper',True)
                row=rows[0] if lo==a else rows[-1]
                mesh('Rudder edge',row,[tuple(range(len(row)))],coat,part,'rudder_upper',False)
        else:
            segment('Rear rudder '+k,[leaf(z,fl) for z in span(a,b,12)],part,'rudder_'+k,not fl,not fl)
    def trim(z):
        at=lambda x,y:P(v2(z)+.446+x,y,z)
        s=vTE(z)-v2(z)-.446
        return [at(s,.004),at(s,-.004)]+flange(at,.028,K,-1)
    strip('Rudder trim',[trim(z) for z in span(4.501,5.561,15)],'alloy',part,'yaw_balance',True,True)
    # Two small lands per segment; the pins bridge the concentric recesses.
    for z in (4.262,4.929,5.772,6.05,6.816,7.794):
        for p,key,r in ((v1,None,.026),(v2,'rudder_first',.019)):
            x=p(z)
            sweep_pin('Rudder bearing',P(x-r*10,0,z),P(x,0,z),r,part,key)
    for z in (4.548,5.495):
        x=v2(z)+.446
        sweep_pin('Tab journal',P(x-.066,0,z),P(x,0,z),.01,part,'rudder_lower')
    # Stationary fin carries the curved blue band, with white centre and
    # no airline logo or registration. Avoid the articulated trailing edge.
    for j,t in SIDES:
        strip('Dorsal boot',[[vs(z,u,j,.003) for u in ease(.0001,.398,20)]
              for z in span(4.104,8.119,18)],'control',part)
        for z in (4.871,6.968,7.746):
            strip('Fin lap',[[vs(z+u,v,j,.0035) for v in span(.42,2.565,46)]
                  for u in (-.005,.005)],'steel',part)
        for u in (.411,2.188):
            strip('Fin joint',[[vs(z,u+x,j,.005) for x in (-.004,.004)]
                  for z in span(4.136,7.957,34)],'alloy',part)
        if polar:
            polar.fin(j)
            continue
        def lobe(f,s):
            w=.486+.572*f
            return vs(5.895+w*sin(s),1.411+w*cos(s)-.357*w*sin(s),j,.009)
        strip('Sapphire arc',[[lobe(f,s) for s in span(-.39,pi+.3,70)]
              for f in span(0,1,14)],'midnight',part)
        strip('Sapphire band',[[vs(z,.442+u*(1.993-.91*(z-4.084)/1.384),j,.009)
             for u in span(0,1,32)] for z in span(4.084,5.468,24)],'midnight',part)
    # Fillet into the increasing radius of the aft fuselage.
    values=[(18.697,.012,3.889,3.888),(19.137,.132,3.937,3.875),
             (19.518,.285,4.054,3.882),(20.21,.405,4.311,3.868),
             (20.715,.398,4.379,3.926),(21.337,.354,4.339,3.979),
             (22.162,.267,4.221,3.998),(22.736,.137,4.109,4.02)]
    def root(s):
        w,a,b=c.profile(values,s)
        return [P(s,w*cos(t),b+(a-b)*sin(t)) for t in span(0,pi,22)]
    strip('Dorsal fillet',[root(s) for s in ease(values[0][0],values[-1][0],58)],'white',part)

def fairing(length=L):
    # Extended nose ahead of the T junction and teardrop equipment bay aft.
    stations=[(20.728,.008,8.231,.007),(20.914,.047,8.233,.037),
              (21.763,.088,8.237,.065),(22.388,.128,8.225,.103),
              (22.77,.199,8.201,.178),(23.361,.262,8.196,.289),
              (24.204,.309,8.257,.366),(24.986,.328,8.278,.373),
              (25.541,.319,8.261,.343),(26.334,.279,8.213,.282),
              (27.151,.191,8.167,.187),(27.873,.056,8.134,.055),(length,.009,8.132,.009)]
    def ring(s,o=0):
        w,z,r=c.profile(stations,s)
        return [P(s,(w+o)*cos(t),min(H,z+(r+o)*sin(t))) for t in span(0,tau,52)[:-1]]
    strip('T fairing',[ring(s) for s in ease(stations[0][0],length,123)],'white','vstab',None,True,True)
    for s in (21.41,22.164,23.136,26.891,27.617):
        strip('Joint sleeve',[ring(s+x,.004) for x in (-.005,.005)],'alloy','vstab',None,True)

def horizontal(j,t):
    part='hstab'
    key='elevator_'+t
    def point(y,s,h=0):return P(s,y*j,ZH+h)
    def depth(y):return .103-.011*y
    def xcut(y):return hLE(y)+.148*(hTE(y)-hLE(y))
    def profile(y,x,side):
        chord=hTE(y)-hLE(y)
        u=(x-hLE(y))/chord
        r=depth(y)
        # Inverted camber fades out at the elevator bearing line.
        advance=(x-hLE(y))/(hAX(y)-hLE(y))
        offset=-.016*chord*sin(pi*advance)**2
        peak=d.naca(max(0,u),.115)*chord
        w=advance**6
        return offset+side*(peak*(1-w)+r*w)
    def fixed(y,horn):
        end=hAX(y)-.281 if horn else hAX(y)
        xs=ease(xcut(y)+.011,end,31)
        at=lambda s,z:point(y,s,z)
        line=lambda side:[at(s,profile(y,s,side)) for s in xs[:-1]]
        edge=([at(end,profile(y,end,1)),at(end,profile(y,end,-1))] if horn else
              flange(lambda x,z:at(end+x,z),depth(y),E,1))
        return line(1)+edge+line(-1)[::-1]
    track=(.663,1.755,2.865,4.24)
    for a,b,h in [(.113,4.415,False),(4.415,4.801,True)]:
        strip('Tail box',[fixed(y,h) for y in span(a,b,36)],'white',part,None,False,True)
    # Leave real guide openings in the leading spar. The slat rails
    # move inwards slightly as they turn about the swept hinge.
    slots=[(y-.035,y+.034) for y in track]
    def hole(y,z,r=0):return point(y,xcut(y)+.011+r,z)
    for a,b in zip([.113]+[u for l,u in slots],[l for l,u in slots]+[4.801]):
        strip('Front spar',[[hole(y,profile(y,xcut(y)+.011,j)) for j in (-1,1)]
              for y in span(a,b,15)],'dusk',part)
    for a,b in slots:
        for sign,stop in ((-1,-.111),(1,.036)):
            strip('Guide cutout',[[hole(y,h) for h in (stop,profile(y,xcut(y)+.011,sign))]
                   for y in (a,b)],'dusk',part)
        row=[(a,-.111),(a,.036),(b,.036),(b,-.111)]
        strip('Guide channel',[[hole(y,z,r) for y,z in row] for r in (0,.335)],'ink',part,None,True)
        mesh('Track stop',[hole(y,z,.335) for y,z in row],[(0,1,2,3)],'ink',part)
    # Inverted high-lift device over the nose. Each arm slides forward
    # with a slight upward rotation and stays inside a fairlead at full travel.
    lead='deflector_'+t
    ax=(-.386,j,0)
    joint(lead,point(.429,hLE(.429)),ax,-j*rad(12),'flaps',part,motion=[(0,0),*phase(1,17),(1,1)])
    d.RIG[lead]['travel']=(.155,0,.082)
    def nose(y):
        xs=ease(hLE(y),xcut(y),30)
        return [point(y,x,profile(y,x,side)) for side in (1,-1)
                for x in (xs if side>0 else xs[:0:-1])]
    strip('Inverted slat',[nose(y) for y in span(.416,4.799,29)],'control',part,lead,True,True)
    for y in track:
        x=xcut(y)
        rod('Deflector track',point(y,x-.04),point(y,x+.291,-.013),.012,'chrome',part,lead)
    # Chord falls to a rounded red dielectric cap with a narrow rear land.
    def tip(y):
        f=(y-4.82)/(HS-4.82)
        q=math.sqrt(max(.001,1-f*f))
        x=hLE(y)+.153*(1-q)
        chord=hTE(y)-.108*(1-q)-x
        return [point(y,x+chord*(1-cos(v))*.5,q*chord*(d.naca(.5-.5*cos(v),.109)*
                 (1 if v<pi else -1)-.013*sin(v)**2)) for v in span(0,tau,60)[:-1]]
    strip('Ruby cap',[tip(y) for y in ease(4.82,HS,23)],'red',part,None,True,True)
    joint(key,point(.41,hAX(.41)),(-E,j,0),j*rad(26),'elevators',part,
          motion=[(-1,-.7),(0,0),(1,1)])
    def trailing(y,cut,horn):
        r=depth(y)-.009
        def edge(s,h):return point(y,hAX(y)+s,h)
        nose=flange(edge,r,E,-1)
        if horn:
            nose=flange(lambda x,z:edge(-.199+x,z),r*1.116,E,-1)
        tip=hTE(y)-hAX(y)
        x=tip-.202
        return ([edge(0,r)]+([edge(x,.027),edge(tip,.004),edge(tip,-.004),edge(x,-.027)] if not cut else
            flange(lambda s,h:edge(s+x,h),.027,-.011,1))+[edge(0,-r)]+(nose if horn else nose[1:-1]))
    def tab(y):
        pt=lambda s,h:point(y,hTAB(y)+s,h)
        return [pt(.202,.004),pt(.202,-.004)]+flange(pt,.021,-.011,-1)
    for a,b,k in [(.396,.87,''),(.87,2.222,'trim'),(2.222,2.717,''),(2.717,4.048,'servo'),
                  (4.048,4.437,''),(4.437,4.78,'horn')]:
        moving=k in ('trim','servo')
        segment('Elevator horn' if k=='horn' else 'Elevator',[trailing(y,moving,k=='horn')
              for y in span(a,b,14)],part,key,not moving,not moving and b!=4.437)
        if moving:
            tag=k+'_'+t
            joint(tag,point(a,hTAB(a)),(.011,j,0),-j*rad(15 if k=='trim' else 12),
                'trim' if k=='trim' else 'elevators',part,key,
                motion=[(-1,-.7),(0,0),(1,1)] if k=='servo' else [(-1,-1),(0,0),(1,1)])
            strip('Servo tab' if k=='servo' else 'Elevator trim',[tab(y) for y in span(a+.009,b-.009,17)],
                  'control',part,tag,True,True)
            for y in (a+.083,b-.084):
                sweep_pin('Tab pin',point(y,hTAB(y)-.052),point(y,hTAB(y)),.008,part,key)
    for y in (.589,1.669,2.529,3.197,4.201):
        s=hAX(y)
        sweep_pin('Elevator hinge',point(y,s-.146),point(y,s),.018,part,None)
    for y in (1.231,2.448,3.619):
        strip('Tailplane lap',[[point(y+b,x,profile(y+b,x,1)+.002)
               for x in span(xcut(y+b)+.02,hAX(y+b)-.045,24)]
               for b in (-.004,.004)],'alloy',part)

def build(polar=None):
    d.M['midnight']=c.material('Navy tail',(.006,.016,.108),.26)
    vertical(polar)
    fairing(polar.length if polar else L)
    for j,t in SIDES:horizontal(j,t)
