"""A300-600ST. Based on Airbus rescue chart pages 1,4,11,13, A300
airport planning Ch 2.2, 7 and French STAC bogie data. Metres, nose aft.
The inner shapes of the cargo hold, links and travel are illustrative."""
from airframe_parts import *
from build_a220 import settings,bd
import build_belugaxl as xl
from build_belugaxl import air,panels,jets

L=56.15
N=8.01
MID=N+18.60
P=bd.P
D=5.09
H=12.28
# Low glazed nose transitions into the cargo deck at a dropped sill.
HULL=xl.LOW[:11]+[(11.93,2.82,5.09,2.744),(16.1,2.82,5.09,2.74),
   (20.13,3.18,5.09,3.01),(24.15,3.41,5.09,3.28),(29.05,3.36,5.09,3.27),
   (32.68,2.82,5.09,2.684),(38.59,2.82,5.09,2.58),(41.25,2.76,5.09,2.26),
   (43.62,2.53,5.128,1.96),(47.62,2.028,5.70,1.597),(51.24,1.23,6.262,1.08),
   (54.41,.429,6.911,.391),(54.85,.243,6.963,.276)]
FORE=[(D,2.329),(5.75,2.719),(7.43,3.814),(8.82,4.904),(9.79,5.841),
      (10.78,6.982),(11.62,8.176),(12.07,9.356),(H,10.697)]
AFT=[(10.697,H),(32.89,H),(35.34,12.081),(37.85,11.66),
    (41.68,10.756),(45.9,9.717),(49.76,8.653),(52.62,7.866),(54.85,7.239)]

class Truck:
    axles=2
    reach=.8385
    tilt=10
    main_pair=(.6985,.475)
    nose_pair=(.335,.355)
    bar_scale=1.262
    split=.71
    nose_hinge=3.048
    partition=(.903,2.64,4.61)
    outer=5.525
    def underside(self,y):return 1.844+.045*min(y,2.64)**2+.424*max(0,y-2.64)
    def roof(self,y):
        h=max(4.306,5.019-10*max(0,y-2.399))
        return min(h,self.underside(y)+max(.2,(self.outer-y)*1.73))
KIT=Truck()
NOSE=(N-3.84,N+.729,.674)
MAIN=(MID-1.678,MID+1.678,KIT.outer)

def barrel(s,t,f,inner=0):
    # ST's near-circular superstructure is substantially narrower than XL.
    radius,z,_=c.profile(HULL,s)
    peak=c.profile(AFT,s)[0]
    h=max(z,D)
    a=sin(t*pi/2)
    w=min(3.855,1.006*radius+.043+max(0,peak-h)*.141)
    y=w*math.sqrt(max(0,1-((a-.464)/.536)**2))
    y+=(xl.sill(s)-w*.5006)*max(0,1-3.09*a)**2
    # Blend the hump into an elliptical tail cone without a hard crease.
    v=min(1,max(0,(s-35.19)/19.66))
    blend=v*v*(3-2*v)
    y=y*(1-blend)+blend*radius*cos(t*pi*.5)
    return P(s,y*f*(1-inner),h+a*(peak-h)*(1-inner))

def cargo():
    # The almost vertical aft hood joint contrasts with the XL's oblique cut.
    key='nose_hatch'
    joint(key,P(10.697,0,H+.066),(0,-1,0),rad(61),key,'fuselage')
    def seam(t):return 7.85+2.847*min(1,sin(t*pi*.5)*2.507)
    for f,tag in xl.SIDES:
        ts=span(0,.99986,57)
        qs=span(0,pi/2,40)
        def hood(t,q,inside=0):
            p=barrel(seam(t),t,f)
            x=c.profile(FORE,p.z)[0]+.034
            return P(x+(seam(t)-x)*(1-cos(q))-.029+inside*(.139*cos(q)-.031),
                    p.y*sin(q)*(1-inside*.029),p.z+.021*(1-t)+inside*(.039-.145*t))
        for mat,j in [('white',0),('control',1)]:
            strip('Upper cargo hood' if not j else 'Cargo lining',[[hood(t,q,j) for q in qs] for t in ts],mat,'fuselage',key)
        for t in ts[3::10]:
            strip('Hatch stringer',[[hood(t+v,q,r) for v,r in ((0,1),(.002,1.58),(.009,1.58),(.011,1))]
                    for q in qs],'steel','fuselage',key)
        for q in span(.098,1.489,10):
            strip('Hatch hoop',[[hood(t,q+v,1.62) for v in (0,.022)] for t in ts],'silver','fuselage',key)
        for t in (0,.99986):
            strip('Sill',[[hood(t,q,j) for j in (0,1)] for q in qs],'seal','fuselage',key)
        strip('Hood aft seal',[[hood(t,pi/2,j) for j in (0,1)] for t in ts],'seal','fuselage',key)
        strip('Whale back',[[barrel(seam(t)+.018+(12-seam(t)-.018)*u,t,f) for u in span(0,1,14)]
                +[barrel(s,t,f) for s in xl.stations(12,54.85,.208)[1:]] for t in ts+[1]],'white','fuselage')
        strip('Freight lining',[[barrel(seam(t)+.025+(43.6-seam(t)-.025)*u,t,f,.056)
                for u in span(0,1,58)] for t in ts],'control','fuselage')
        strip('Freight end cap',[[barrel(43.6,t,f,.056),P(43.6,0,barrel(43.6,t,f,.056).z)] for t in ts],'bay','fuselage')
        for s in span(11.,43.4,32):
            strip('Main hoop',[[barrel(s+ds,t,f,dd) for ds,dd in [(0,.053),(.013,.067),(.089,.067),(.11,.054)]]
                   for t in ts[::2]],'trim','fuselage')
        strip('Freight deck',[[P(s,y*f,D-.016) for y in (0,xl.sill(s))] for s in xl.stations(2.319,43.6,.099)],
                'trim','fuselage')
        for y in (.657,1.972):
            y*=f
            d.extrude('Deck track',[P(x,y+v,D+.012) for x,v in ((5.72,-.14),(5.72,.14),(42.2,.14),(42.2,-.14))],
                      (0,0,.048),'ink','fuselage')
            for s in span(5.78,42.072,58):
                rod('Cargo roller',P(s,y-.118,D+.058),P(s,y+.118,D+.058),.05,'steel','fuselage',n=12)
    d.revolve('APU nozzle',P(54.78,0,6.966),[(0,.245),(.19,.211),(.19,.17),(0,.178)],'steel','fuselage')

def lower(f,tag):
    a,b,w=NOSE
    x,y=MAIN[:2]
    cuts=[('cargo_aft',34.49,36.646,2.965,4.635),('lower_hold',38.60,39.816,3.182,4.294)] if f<0 else []
    points=sorted(set([s for s,*_ in HULL]+[a,b,x,y,10.434,11.834]+[s for k,u,v,*_ in cuts for s in (u,v)]))
    for lo,hi in zip(points,points[1:]):
        xs=xl.stations(lo,hi,.057 if lo<6 else .158)
        part=next((p for p in cuts if p[1]<=lo and hi<=p[2]),None)
        width=w if a<=lo<b else .571 if 10.434<=lo<11.834 else 0
        def arc(s,top):
            r,z,h=c.profile(HULL,s)
            start,end=-math.acos(width/r),0
            if part:
                if top:start=math.asin((part[4]-z)/h)
                else:end=math.asin((part[3]-z)/h)
            return [xl.lower(s,t,f) for t in span(start,end,44)]
        if not x<=lo<y:
            strip('Pressure shell',[arc(s,False) for s in xs],'white','fuselage')
            if part:strip('Coaming',[arc(s,True) for s in xs],'white','fuselage')
        if lo<11.93:
            strip('Flight deck shoulder',[[xl.lower(s,t,f) for t in span(0,1,34)] for s in xs],
                   'white','cockpit' if lo<5.8 else 'fuselage')
        if 16.1<=lo<32.68 and not x<=lo<y:
            strip('Wing return',[[xl.lower(s,0,f),P(s,2.82*f,D)] for s in xs],'white','fuselage')
    for it in cuts:bd.door(*it,f,tag,False)
    if f<0:d.RIG['lower_hold']['angle']=rad(56)
    xl.window_set(f,tag)
    def p(s,y,h=0):return P(s,y,panels.lower_shell(HULL,s,y)+h)
    strip('Nose well',[[p(s,w*f),P(s,w*f,4.473),P(s,0,4.473)] for s in xl.stations(a,b)],'bay','gear')
    for s in (a,b):
        strip('Nose jamb',[[p(s,u),P(s,u,4.473)] for u in span(0,w*f,19)],'bay','gear')
    if f==1:
        joint('stairs',p(11.967,0,.034),(0,1,0),rad(85),'crew_door','fuselage')
        for h,key in [(0,'stairs'),(1.73,None)]:
            strip('Integral stair door',[[p(s,y,h) for y in span(-.551,.551,20)]
                for s in span(10.46,11.81,18)],'white' if key else 'bay','fuselage',key)
        for s in span(10.563,11.68,6):
            rod('Step',p(s,-.45,.104),p(s,.45,.104),.056,'silver','fuselage','stairs')

class Wing:
    stroke=(-.795,0,-.094)
    def geometry(self):
        le=lambda y:17.535+.61*y
        te=lambda y:29.228+.003*y+.305*max(0,y-7.94)
        h=lambda y:4.133+.079*y
        tc=lambda y:.134-.00171*y
        root,kink,tip=3.524,7.94,22.42
        # The -600 deletes the outer ailerons. The only roll surfaces aft
        # of the spar between the two flap panels are at the thrust gate.
        edges=[3.61,5.46,7.27,9.21,12.31,15.315,18.325,21.19]
        self.spans=[(a+.013,b-.013) for i,(a,b) in enumerate(zip(edges,edges[1:])) if i!=2]
        slats=[(3.953,7.404)]+[(a+.018,b-.018) for a,b in zip(span(8.43,22.438,4),span(8.43,22.438,4)[1:])]
        flaps=[(root,7.257,.918,[6.715]),(9.265,21.21,.774,[9.96,13.595,17.084,20.17])]
        return le,te,h,tc,root,kink,tip,None,slats,flaps,[(7.311,9.173)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,4.37)
        if ob.name.startswith(('Wing torsion','Root trailing')):
            panels.open_wheel_bay(ob,*MAIN[:2],2.482,5.055)
    def finish(self,w,f,tag):
        w.solid('Fixed wing tip '+tag,[21.242,22.42],.701,1,'white','wingtip')
        for u,v in [(7.259,7.277),(9.214,9.26)]:
            w.solid('Thrust gate seal',[u,v],.701,.728,'white','wing')
        for i in range(2):
            d.RIG['flap_'+tag+'_'+str(i)]['angle']*=32.5/34
        # Low-speed bias about the same bearing as the differential input.
        s=d.RIG['aileron_'+tag+'_0']
        p,axis=s['pivot'],s['axis']
        bias='droop_'+tag
        joint(bias,p,axis,rad(7.45),'flaps','wing',probe=w.point(8.24,.98),want=d.DOWN)
        s['parent']=bias
        d.RIG['aileron_'+tag+'_0']=d.RIG.pop('aileron_'+tag+'_0')
        bpy.context.view_layer.update()
        hub=s['object']
        hub.parent=d.RIG[bias]['object']
        hub.matrix_parent_inverse=hub.parent.matrix_world.inverted()
        rod('Droop hinge',w.point(7.793,.72),w.point(8.93,.72),.038,'trim','wing',bias)
        for j in (1,-1):
            z=w.height(22.38)
            foil('Small fence '+tag,[(P(32.202,22.366*f,z),1.763),
                  (P(32.541,22.366*f,z+j*.242),1.166),(P(33.061,22.366*f,z+j*(.711 if j>0 else .42)),.254)],
                  (-1,0,0),(0,1,0),'navy','wingtip',tc=.053)
        oval('Navigation light',w.point(22.349,.211),(.099,.061,.054),'red' if f>0 else 'green','wingtip')

def tail():
    base=10.11
    ht=17.24
    t=lambda z:(z-base)/(ht-base)
    v=d.Surface(lambda z:44.612+6.848*t(z),lambda z:51.116+4.39*t(z),lambda z:0,
        lambda z:.103-.027*t(z),d.UP,(0,1,0))
    v.solid('Fin',[base,11.77,16.811,ht],0,.662,'navy','vstab',nf=23)
    v.hinged('rudder',base+.092,ht,.695,rad(26),'rudder','vstab','control',(0,1,0))
    foil('Dorsal extension',[(P(40.759,0,10.611),10.782),(P(45.09,0,11.95),4.19),
        (P(47.503,0,13.022),1.664)],(-1,0,0),(0,1,0),'navy','vstab',tc=.056)
    for f,tag in air.SIDES:
        h=d.Surface(lambda y:48.441+.554*y,lambda y:54.16+.211*y,lambda y:6.72+.121*y,
            lambda y:.119-.004*y,(0,1,0),d.UP,f)
        key='trim_'+tag
        joint(key,h.point(.087,.42),(0,1,0),rad(4),'trim','hstab')
        h.solid('Stabilizer '+tag,[.087,1.775,5.837,8.082],0,.648,'white','hstab',key,nf=19)
        for a,b in ((.084,1.729),(7.837,8.082)):
            h.solid('End fairing',[a,b],.649,1,'white','hstab',key)
        h.hinged('elevator_'+tag,1.799,7.747,.69,rad(23),'elevators','hstab','control',d.DOWN,parent=key)
        foil('Aft endplate '+tag,[(P(s,f*8.05,z),ch) for s,z,ch in [
             (52.07,6.66,1.08),(52.259,6.862,1.819),(52.836,7.569,4.15),
             (53.049,7.98,4.132),(53.959,10.682,2.89),(54.159,10.994,2.489)]],
             (-1,0,0),(0,1,0),'white','vstab',key,tc=.064)
        oval('Tail joint',P(54.063,f*8.012,7.693),(1.243,.217,.19),'control','hstab',key)

def gear():
    with settings((d,dict(wheel=xl.wheel_profile))):
        air.rolling_gear('nose',0,KIT)
        for f,tag in air.SIDES:
            air.rolling_gear(tag,f,KIT)
            air.bay(f,tag,KIT)
            for ob in d.OBJECTS:
                if ob.name.startswith('Wheel bay shoulder return') and ob.data.vertices[0].co.y*f>0:
                    # Keep the inner lining behind the swept limit of the short hinge leaf.
                    for v in ob.data.vertices:v.co.y+=f*.203
            for leaf in ('fwd','leg'):
                r=d.RIG['nose_door_'+leaf+'_'+tag]
                o=r['object']
                o.location.z-=.114 if leaf=='fwd' else .041
                r['pivot']=tuple(o.location)
                bpy.context.view_layer.update()
                for child in o.children:child.matrix_parent_inverse=o.matrix_world.inverted()
            d.RIG['main_door_inner_'+tag]['angle']=f*rad(79)
            for sign in (-1,1):
                rod('Brake reaction tie',P(MID-.821,f*4.8+sign*.238,.493),
                    P(MID+.821,f*4.8+sign*.238,.493),.039,'trim','gear','bogie_'+tag)
            strip('Shoulder return',[[P(MID+u,f*(6.183+.36*t*t),2.583+.263*(u/1.799)**8+1.88*t)
                for t in span(0,1,16)] for u in span(-1.799,1.799,39)],'white','gear')
            for j in range(3):
                a=P(MID+.042,4.75*f,1.75+j*.162)
                rod('Oleo band',a,a+Vector((0,0,.059)),.186,'silver','gear','gear_'+tag)

def demo():
    end=bd.demo()
    for ob in d.OBJECTS:
        if ob.name.startswith('Translating sleeve'):
            ob.animation_data_clear()
            for frame,v in ((1,0),(140,0),(162,1),(171,1),(192,0),(301,0)):
                ob.location=Vector(ob['slide'])*v
                ob.keyframe_insert('location',frame=frame)
    return end

def build():
    bd.materials(L)
    d.M['seal']=d.M['ink']
    d.M['navy']=c.material('Tail',(.027,.142,.411),.15)
    cfg=dict(L=L,NEO=True,WIDE=True,HULL=HULL,NLG=N,BASE=MID-N,MAIN=MAIN,NOSE=NOSE,
         TRACK=9.60,NOSE_Z=.465,WHEEL_Z=.636,PIVOT=3.657,ROOF=5.055)
    with settings((air,cfg),(bd,dict(L=L,ST=[(s,r,z-h,z+h) for s,r,z,h in HULL])),
            (xl,dict(L=L,LOW=HULL,NLG=N,MAIN=MID)),(d,dict(X=bd.X,FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)])),
            (jets,dict(X=bd.X,HULL=HULL)),(panels,dict(station_x=bd.X,UPDATED=True))):
        cargo()
        for f,tag in air.SIDES:
            lower(f,tag)
            air.wing(f,tag,Wing())
            jets.engine(f,installation=(P(17.98,7.94*f,2.258),'CF6-80C2',2.362,1.19,38,None))
            foil('CF6 pylon '+tag,[(P(20.61,f*7.94,3.737),2.355),(P(21.254,f*7.94,4.117),3.56),
                (P(23.51,f*7.94,4.884),4.228)],(-1,0,0),(0,1,0),'white','engine',tc=.11)
        gear()
        tail()
        anchors=dict(windshield=P(2.23,1.06,4.14),cockpit=P(3.66,2.22,3.948),fuselage=P(19,2.94,10.74),
          wing=P(28.33,13.75,5.312),wingtip=P(32.565,22.352,5.936),gear=P(MID,4.8,.636),
          engine=P(18.67,7.94,2.26),vstab=P(49.932,0,13.55),hstab=P(53.693,6.882,7.589))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels={k:v for k,v in bd.LABELS.items() if k not in ('cargo_fwd','cabin_doors')}
    labels.update(trim=bd.TRIM_LABEL,crew_door=('機腹登機梯','Integral stair door','内蔵乗降階段'),lower_hold=('散裝貨艙門','Bulk door','バルク貨物扉'),
         nose_hatch=('主貨艙上掀門','Cargo hood','主貨物扉'))
    controls=[(k,tr(*t),-1 if k in ('steer','elevators','ailerons','rudder','trim') else 0) for k,t in labels.items()]
    d.export_model('beluga','beluga','SKY ARCHIVE / A300-600ST · CF6-80C2A8',controls,anchors,demo,
        takeoff=dict(batch=429,revision=1,engines=2,bogiePitch=10,wheelRadius=.636*c.SCALE,
            unloadGear=.065,viewExtent=6.382,concept=False))
if __name__=='__main__':build()
