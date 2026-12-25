"""EC135 T3H proportions from Airbus 23.ACH.01 E, fig 2.1–2.3.
High skids, air ambulance interior and short twin sliders. The large rear
opening uses a continuous section across each door, not a hatch decal.
"""
from h125_frame import (QA,F,Y,U,quad,sheet,glazed,edge,sill,facing,hang,
                        badge,rail,pad,boom_text,SIDES,init)
from airframe_parts import *
from functools import lru_cache

D,R,H,M=12.26,5.20,3.90,3.19
def P(s,y,z):return Vector((D/2-R+M-s,y,z))
def setup(stage,length=D):
    init(stage,length)
    for k,v in dict(enamel=(.959,.969,.957),saffron=(.98,.565,.006),ruby=(.789,.009,.017),
         calf=(.143,.214,.286),hazel=(.433,.16,.09),linen=(.67,.758,.805),hems=(.028,.231,.437),
         kevlar=(.033,.039,.05),band=(.98,.809,.063),seal=(.254,.265,.281)).items():
        d.M[k]=c.material(k,v,.12)
    d.M['tint'].diffuse_color[3]=.41
    d.M['tint'].node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.41

# Raised skid option, 310 mm change with respect to the standard landing gear.
BODY=[(0,.009,1.496,1.521,2),(.028,.198,1.398,1.598,2.08),(.109,.396,1.294,1.716,2.18),
      (.254,.518,1.161,1.851,2.38),(.498,.642,1.037,2.011,2.506),(.761,.721,.911,2.18,2.84),
      (1.153,.783,.788,2.338,3.129),(1.59,.817,.743,2.458,3.544),
      (1.961,.83,.731,2.51,3.639),(2.41,.83,.72,2.553,3.742),(3.06,.827,.709,2.572,3.64),
      (3.556,.796,.727,2.537,3.55),(3.991,.769,.793,2.477,3.16),
      (4.438,.746,1.091,2.414,2.93),(4.946,.618,1.479,2.344,2.762),
      (5.411,.439,1.747,2.296,2.236),(5.87,.226,1.847,2.29,2)]
@lru_cache(maxsize=4096)
def section(s):return c.profile(BODY,s)
def point(s,t,j,e=0):
    w,z,h,n=section(s)
    y=max(0,1-abs(sin(t))**n)**(1/n) if abs(t)<pi/2-.000001 else 0
    return P(s,j*(w+e)*y,(z+h)/2+((h-z)/2+e)*sin(t))
def surface(j,a,b,lo,hi):
    def fn(u,v,d=0):
        t=lo+(hi-lo)*v
        start=a(t) if callable(a) else a
        end=b(t) if callable(b) else b
        return point(start+(end-start)*u,t,j,d)
    return fn
def band(fn,key=None,part='fuselage'):
    for l,h,cl in [(.115,.165,'ruby'),(.167,.192,'enamel')]:
        sheet('Rescue stripe',quad(lambda u,v,d:fn(u,v,.004),0,1,l,h),cl,part,key,21,3)

def cabin(j,tag):
    l,h=-.77,.68
    a=lambda t:facing(.714,1.314,l,h,t)
    b=1.868
    e=2.882
    centre=lambda t:facing(.045,.004,-.14,1.532,t)
    for v,w in [(-pi/2,l),(l,-.049),(-.049,pi/2)]:
        sheet('Nose bridge',surface(j,0,centre,v,w),'saffron',nu=13,nv=22)
    sheet('Belly bow',surface(j,centre,a,-pi/2,l),'ruby',nu=18,nv=22)
    glazed('Chin light',surface(j,centre,a,l,-.049),[(.032,.296),(.937,.116),(.947,.966),(.016,.918)],'saffron',r=.171)
    def bow(u,v,d=0):
        t=-.049+v*(pi/2+.049)
        if t>h:
            f=(t-h)/(pi/2-h)
            t=h+(pi/2-h)*(1-(1-f)**1.54*(1+.54*f))
        return point(centre(t)+(a(t)+.122*max(t-h,0)-centre(t))*u,t,j,d)
    glazed('Windscreen',bow,[(.012,.019),(.981,.028),(.961,.981),(.018,.986)],'saffron',r=.116)
    rail('Wiper shaft',edge(bow,.721,.965,.167,.806,d=.023),.006,'steel','windshield')
    rail('Wiper blade',edge(bow,.066,.76,.756,.89,d=.016),.009,'sole','windshield')
    sheet('Roof cap',surface(j,lambda t:a(t)+.122*(t-h),e,h,pi/2),'saffron',nu=22,nv=29)
    for lead,back,crew in ((a,b,True),(b,e,False)):
        part='cockpit' if crew else 'fuselage'
        key=('pilot_' if crew else 'passenger_')+tag
        sheet('Belly floor',surface(j,lead,back,-pi/2,l),'ruby',nu=17,nv=24)
        fn=surface(j,lead,back,l,h)
        sill(fn,'Aperture '+key,part,None)
        window=quad(fn,.018,.982,.017,.982)
        if crew:
            hang(window,key,j,'crew_door',angle=69)
            glass=[(.066,.394),(.951,.43),(.933,.931),(.043,.89)]
            for v in (.535,.883):rail('Rail',edge(window,.227,v,.823,v,d=-.02),.005,'steel',part,key)
            for u in (.239,.491):rail('Vent',edge(window,u,.535,u,.883,d=-.014),.005,'silvergrey',part,key)
        else:
            glass=[(.054,.427),(.925,.455),(.943,.901),(.054,.948)]
            track='runner_'+tag
            slide(track,'cabin_doors',part,(0,j*.148,0),motion=[(0,0),(.156,1),(1,1)])
            rod('Carriage '+tag,window(.86,.061,-.037),window(.92,.061,-.037),.01,'steel',part,track)
            slide(key,'cabin_doors',part,(-1.004,0,0),track,motion=[(0,0),(.174,0),(1,1)])
            for t in (l-.034,h+.045):
                rail('Slider groove',[point(s,t,j,.009) for s in span(e,3.919,24)],.011,'silvergrey',part)
        sill(window,'Door frame '+tag,part,key)
        glazed('Pilot '+tag if crew else 'Sliding light '+tag,window,glass,'saffron',part,key,.148)
        band(window,key,part)
        badge(window,.762 if crew else .083,.353,part,key)
        rail('Armrest',edge(window,.325,.34,.68,.351,d=-.039),.016,'kevlar',part,key)
    for v,w,col in [(-pi/2,l,'ruby'),(l,h,'saffron'),(h,pi/2,'saffron')]:
        fn=surface(j,e,3.926,v,w)
        if v==l:
            glazed('Rear light',fn,[(.119,.469),(.511,.467),(.861,.839),(.153,.915)],col,'fuselage',r=.236)
            band(fn)
        else:sheet('Rear deck',fn,col,nu=21,nv=19)
    rod('Fuel rim',point(3.678,.031,j),point(3.678,.031,j,.019),.076,'seal','fuselage',None,24)
    rod('Filler',point(3.678,.031,j,.019),point(3.678,.031,j,.025),.059,'steel','fuselage',None,24)
    clamshell(j,tag)

def clamshell(j,tag):
    key='shell_'+tag
    # Loft the stern across the buttock lines. The middle of either leaf
    # is almost straight in side view and the edges turn into the shoulders.
    def gate(u,v,d=0):
        t=u*pi/4
        side=point(3.926,-.805+.984*v,j,d)
        mid=P(4.288+.94*v+d,0,1.069+.83*v)
        pt=side.lerp(mid,sin(t))
        pt.y=side.y*max(0,1-sin(t)**(3.24-1.11*v))**.38
        return pt
    def deck(u,v):
        a=point(3.926,.179+v*(pi/2-.179),j)
        b=gate(u*2,1)
        t=sin(u*pi/2)
        return Vector((b.x,a.y*b.y/gate(0,1).y,b.z+(a.z-gate(0,1).z)*(1-.341*t*t)))
    def lip(u,v):
        a=point(3.926,-.805-v*(pi/2-.805),j)
        b=gate(u*2,0)
        return Vector((b.x,a.y*b.y/gate(0,0).y,b.z+(a.z-gate(0,0).z)*(1-u*u)))
    sheet('Roof behind',deck,'saffron',nu=39,nv=22)
    sheet('Belly lip',lip,'ruby',nu=34,nv=18)
    def door(u,v,d=0):
        u=.054+.946*u if u<=1 else 1+(u-1)*.9989
        return gate(u,.023+v*.962,d)
    sheet('Door seat',quad(gate,0,.023,0,1),'saffron',nu=4,nv=22)
    for a,b in [(0,1),(1,2)]:
        sheet('Lower return',quad(gate,a,b,0,.012),'ruby',nu=21,nv=4)
        sheet('Upper return',quad(gate,a,b,.99,1),'saffron',nu=21,nv=4)
    p=P(3.921,j*.821,1.183)
    joint(key,p,U,rad(-j*92),'cargo_aft','fuselage')
    for n,shape in enumerate([quad(door,0,1,0,1),quad(door,1,2,0,1)]):
        sheet('Clamshell',shape,'saffron','fuselage',key,28,33)
        sheet('Clamshell lining',lambda u,v:shape(u,v,-.018),'linen','fuselage',key,16,17)
        for v in (0,1):
            strip('Lip', [edge(shape,0,v,1,v,28,w) for w in (0,-.018)],'sole','fuselage',key)
        strip('End lip',[edge(shape,n,0,n,1,29,w) for w in (0,-.018)],'sole','fuselage',key)
        sheet('Belt',quad(lambda u,v,d:shape(u,v,.004),0,1,.117,.189),'ruby','fuselage',key,23,4)
    for t in (.3,.76):
        pp=Vector((p.x,p.y,door(0,t).z))
        rod('Gate pin',pp-.037*U,pp+.037*U,.014,'silvergrey','fuselage',key)
        rod('Gate arm',pp,door(.161,t,.011),.011,'silvergrey','fuselage',key)
    for a in (.145,.811):
        rail('Gate bead',[door(u,a,-.033) for u in span(.05,1.97,39)],.011,'seal','fuselage',key)
    rail('Pull handle',[door(1.556,v,w) for v,w in ((.268,-.027),(.279,-.075),(.491,-.075),(.511,-.027))],
         .014,'steel','fuselage',key)
    for t in (.344,.732):
        badge(lambda u,v,d:door(1+u,v,d),.643,t,'fuselage',key)

def skids(j,tag):
    y=1.004*j
    pts=[P(.96+.51*u,y,.041+.135*(1-u)**2) for u in span(0,1,15)]
    pts+=[P(4.095,y,.041),P(4.166,y,.051)]
    rail('Skid tube',pts,.041,'kevlar','gear')
    for s in (1.531,3.557):
        # Curved, outward splayed struts with two skid shoe saddles.
        def bow(t):return P(s,j*(.512+.492*sin(t*1.57)),.063+.758*cos(t*1.57))
        rail('Cross tube',[bow(t) for t in span(0,1,24)],.04,'sole','gear')
        rod('Skid clamp',P(s-.095,y,.063),P(s+.095,y,.063),.04,'seal','gear')
        pad('Shoe',P(s,y,.019),F,Y,U,.132,.036,.019,'steel','gear')
        rod('Rise',P(s,j*.944,.448),P(s,1.167*j,.476),.021,'silvergrey','gear')
    rail('Step',[P(1.243,j*.983,.433),P(1.361,j*1.18,.441),P(3.71,j*1.18,.441),P(3.84,j*.977,.441)],.019,'sole','gear')
    pad('Boarding tread',P(2.558,j*1.087,.474),F,Y,U,1.186,.105,.018,'kevlar','gear')
    for s in (1.399,2.093,3.701):rod('Stripe',P(s,j*1.178,.443),P(s+.054,j*1.178,.443),.021,'band','gear')

def interior():
    from h130_frame import seat
    for k,target in [('leather','calf'),('vanilla','linen')]:d.M[k]=d.M[target]
    pad('Medical floor',P(2.571,0,1.066),F,Y,U,1.751,.627,.032,'seal','fuselage')
    for y in (-.384,.384):seat('Crew',P(1.516,y,1.319),.426,'cockpit')
    seat('Attendant',P(3.306,-.397,1.322),.429,'fuselage')
    pad('Cabinet',P(2.082,-.352,1.259),F,Y,U,.167,.25,.17,'linen','fuselage')
    pad('Monitor housing',P(2.097,-.357,1.607),F,Y,U,.094,.213,.143,'sole','fuselage')
    pad('Monitor',P(2.193,-.357,1.607),F,Y,U,.008,.168,.109,'screen','fuselage')
    for s in (2.287,3.901):
        for y in (.166,.456):
            rod('Roller',P(s,y-.03,1.181),P(s,y+.03,1.181),.081,'sole','fuselage',None,18)
            rod('Frame',P(s,y,1.15),P(s,y,1.317),.016,'steel','fuselage')
    for y in (.082,.531):
        rod('Guide',P(1.968,y,1.114),P(4.103,y,1.114),.014,'steel','fuselage')
        rail('Stretcher rail',[P(s,y,z) for s,z in [(1.992,1.31),(1.963,1.269),(2.01,1.253),(4.136,1.253),(4.198,1.281),(4.14,1.312)]],.014,'stripe','fuselage')
    pad('Stretcher',P(3.081,.306,1.327),F,Y,U,1.024,.242,.072,'hems','fuselage')
    pad('Head pad',P(2.275,.306,1.446),F,Y,U,.197,.186,.052,'linen','fuselage')
    for s in (2.657,3.246,3.82):
        pad('Strap',P(s,.306,1.393),F,Y,U,.028,.238,.013,'kevlar','fuselage')
        pad('Buckle',P(s,.284,1.414),F,Y,U,.03,.031,.009,'steel','fuselage')
    pad('Instrument brow',P(.808,0,1.568),F,Y,U,.252,.536,.226,'kevlar','cockpit')
    pad('Console',P(1.224,0,1.298),F,Y,U,.457,.123,.192,'fabric','cockpit')
    for y in (-.326,0,.326):
        pad('LCD',P(1.069,y,1.576),F,Y,U,.015,.148,.131,'sole','cockpit')
        pad('Horizon',P(1.087,y,1.577),F,Y,U,.005,.125,.101,'screen','cockpit')
        rod('Flight director',P(1.095,y-.075,1.579),P(1.095,y+.075,1.579),.004,'band','cockpit')
    for j,_ in SIDES:
        rail('Cyclic stick',[P(1.142,j*.381,1.116),P(1.205,j*.38,1.452),P(1.259,j*.38,1.542)],.016,'sole','cockpit')
        rod('Collective',P(1.611,j*.38+.227,1.269),P(1.297,j*.38+.227,1.449),.018,'sole','cockpit')
        rod('Foot pedal',P(.945,j*.38-.083,1.18),P(.945,j*.38+.083,1.18),.019,'steel','cockpit')
    oval('Bow light',P(.033,0,1.514),(.034,.093,.081),'kevlar','cockpit')
    oval('Lens',P(.008,0,1.511),(.014,.058,.048),'whiteblue','cockpit')

def fit_pod(stage):
    setup(stage)
    for j,key in SIDES:
        cabin(j,key)
        skids(j,key)
    interior()
    return dict(cockpit=P(1.534,.81,1.729),windshield=P(.797,.51,1.994),
                fuselage=P(2.711,.808,1.352),gear=P(2.099,1.004,.056))
