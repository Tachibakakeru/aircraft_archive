"""Passenger 747-8. Boeing D6-58326-3, Rev E sections 2, 4, 7.
Dimensions in metres. The body leg folding linkage is illustrative."""
from classic_transport import *
from classic_fans import front
import sys
import airliner_detail as detail

LCF=sys.argv[-1]=='dreamlifter'
SHORT=sys.argv[-1]=='b744' or LCF
# Offsets for centre wing box and aft barrel relative to the stretched type.
DM,DL=(-2.52,-5.59) if SHORT else (0.,0.)
L,N,MID=(76.25+DL),7.74,(35.86+DM)
HULL=[(0,.03,5.34,.04),(.167,.611,5.358,.464),(.626,1.379,5.367,1.04),
 (1.589,2.112,5.39,1.63),(2.913,2.596,5.387,2.044),(3.75,2.786,5.445,2.276),
 (4.53,2.91,5.638,2.676),(5.41,3.047,5.892,3.163),(7.2,3.185,5.996,3.561),
 (10.19,3.25,5.826,3.915),(19.571,3.25,5.823,3.926),(23.705,3.25,5.739,3.842),
 (27.25,3.25,5.506,3.615),(30.83,3.25,5.212,3.323),(32.917,3.25,5.138,3.25),
 ((51.078+DL),3.25,5.138,3.25),((55.799+DL),3.24,5.241,3.151),((61.942+DL),3.129,5.65,2.741),
 ((65.933+DL),2.712,6.251,2.184),((69.146+DL),1.866,6.837,1.539),((72.536+DL),.803,7.47,.803),
 ((73.978+DL),.353,7.813,.397),((74.22+DL),.224,7.89,.281)]
if SHORT:
    # Shorter upper deck crown and dorsal transition.
    HULL=[(s-3.98 if 19<s<35 else s,r,z,h) for s,r,z,h in HULL]
R=.6604
class Gear(QuadTruck):
    reach=.72
    tilt=45
    bar_scale=1.306
    main_pair=(.595,.5334)
    nose_pair=(.455,.508)
    nose_hinge=3.494
    split=.861
    partition=(.777,3.416,5.24)
    outer=6.377
    base=1.822
    slope=.274
    def underside(self,y):return self.base+.037*min(y,3.416)**2+self.slope*max(0,y-3.416)
    crown=4.341
    roof_h=4.81
kit=Gear()
NOSE=(3.667,8.543,1.059)
MAIN=((34.363+DM),(37.357+DM),kit.outer)
BODY=((37.39+DM),(40.64+DM),3.153)
def body_truck(f,tag,strut=None):
    # Mounted behind wing gear. The trunnion rotates forward as the
    # leg shortens, and a parallel link keeps the truck horizontal.
    key='gear_body_'+tag
    slider,level,steer=('body_'+a+'_'+tag for a in ('telescope','level','steer'))
    y=f*1.92
    origin=P((40.313+DM),y,4.218)
    center=P((38.93+DM),y,R)
    angle=rad(39.65)
    delta=origin-center
    d.joint(key,origin,(0,1,0),-angle,'gear','gear',motion=d.GEAR_TRAVEL)
    if strut is None:
        rod('Body upper barrel',origin,origin-.179*delta,.179,'trim','gear',key)
        for i in (.084,.115,.15):
            rod('Body torque collar',origin-i*delta,origin-(i+.017)*delta,.201,'steel','gear',key)
    # Motion synchronized to fore-aft travel to keep the front tyres clear
    # of the transverse diaphragm throughout the swing.
    seq=[(0,0),(.15,0),(.28,.443),(.407,.779),(.60,.956),(.8,1),(1,1)]
    slide(slider,'gear','gear',tuple(.589*delta),key,seq)
    if strut:strut(origin,delta,key,slider,tag,seq)
    else:rod('Sliding leg',center,center+.46*delta,.134,'steel','gear',slider)
    d.joint(level,center,(0,1,0),angle,'gear','gear',parent=slider,motion=d.GEAR_TRAVEL)
    oval('Body knuckle',center,(.197,.181,.187),'steel','gear',level)
    d.joint(steer,center,d.UP,rad(-13),'steer','gear',parent=level,
         motion=[(-1,-1),(-20/70,0),(0,0),(20/70,0),(1,1)])
    rod('Body beam',center-Vector((.72,0,0)),center+Vector((.72,0,0)),.159,'trim','gear',steer)
    for sign in (-1,1):
        a=center+Vector((sign*.72,0,0))
        wheel='wheel_body_'+tag+('_front' if sign>0 else '_aft')
        d.joint(wheel,a,(0,1,0),tau,'wheels','gear',parent=steer)
        rod('Axle',a-Vector((0,.595,0)),a+Vector((0,.595,0)),.108,'steel','gear',steer)
        for g in (-1,1):
            pos=a+Vector((0,g*.595,0))
            d.wheel('body_'+tag,pos,wheel,R,.5334)
            rod('Brake hub',pos+Vector((0,g*.254,0)),pos+Vector((0,g*.285,0)),.133,'trim','gear',wheel)
    x0,x1,w=BODY
    def low(s,y):return 2.426+.015*y*y
    for x in (x0,x1):
        strip('Body wheel bulkhead',[[P(x,f*t,h) for h in (low(x,t),4.71)] for t in span(0,w,32)],'bay','gear')
    strip('Body well',[[P(x,0,4.71),P(x,f*w,4.71),P(x,f*w,low(x,w))] for x in (x0,x1)],'bay','gear')
    strip('Body edge',[[P(x,f*t,low(x,t)) for t in (w-.229,w)] for x in (x0,x1)],'white','gear')
    strip('Body keel',[[P(x,f*t,low(x,t)) for t in (0,.791)] for x in (x0,x1)],'white','gear')
    for section,a,b,out in [('inner',.805,1.872,False),('outer',1.902,w-.241,True)]:
        for loc,s,t in [('forward',x0+.014,(39.201+DM)),('rear',(39.219+DM),x1-.014)]:
            k='body_door_'+section+'_'+loc+'_'+tag
            panels.bay_panel(k,s,t,a,b,f,low,(-f if out else f)*(91 if out else 102),hinge_outside=out)
            if loc=='rear':
                strip('Door gasket',[[P(x,f*t,low(x,t)-.039) for t in span(a+.042,b-.042,20)] for x in ((39.191+DM),(39.242+DM))],'trim','gear',k)
            d.RIG[k]['motion']=[(0,0),(.138,1),(.83,1),(1,0)] if loc=='forward' else d.FOLDING_DOOR_TRAVEL

def engine(f,tag,i):
    x,y,z=[(23.11,11.93,2.589),(31.80,21.18,3.768)][i]
    name=tag+str(i+1)
    if SHORT:
        x,y,z=[(21.06,11.44,2.67),(30.44,21,3.77)][i]
        pos=P(x,f*y,z)
        jets.engine(f,installation=(pos,'CF6-80C2',2.362,1.19,38,
            [(1.07,z+1.39),(2.46,z+1.79),(7.72,z+2.96),(6.72,z+1.63),(4.3,z+1.14)]),suffix=str(i+1))
        detail.plumbing(pos,1.19,2.362/1.8542)
        return
    loc,rev,shell=front(P(x,f*y,z),name,18,1.32969,1.475,1.666,1.638,2.23,'white')
    rev('Bypass duct',[(2.26,1.506),(2.89,1.447),(3.63,1.339),(4.26,1.223),(4.28,1.108),
                        (3.84,1.06),(3.59,.899),(3.31,.818)],'trim')
    rev('GEnx core',[(3.211,.909),(4.661,.847),(5.36,.729),(5.751,.589),
                       (5.771,.559),(5.13,.47),(4.982,.02)],'graphite')
    rev('Centerbody',[(4.966,.444),(5.686,.396),(6.23,.186),(6.46,.005)],'steel')
    for u in span(2.34,2.814,13):
        rev('Cascade lamella',[(u,1.517),(u+.027,1.535)],'steel')
    key='sleeve_'+name
    slide(key,'reverse','engine',(-.552,0,0))
    profile=[(2.269,1.637),(2.876,1.59),(3.853,1.488),(4.209,1.421)]
    shell('Pylon cap',profile,-15.43,15.43,'white')
    shell('GEnx sleeve',profile,15.83,344.17,'white',key,n=80)
    def serration(a):
        t=(1+cos(18*a))*.5
        return [loc(x,r*sin(a),r*cos(a)) for x,r in [(4.201,1.421),(4.493+.266*t,1.342-.045*t),
                   (4.493+.266*t,1.33-.045*t),(4.201,1.391)]]
    strip('Nozzle chevrons',[serration(a) for a in span(rad(15.83),rad(344.17),220)],'steel','engine',key,True,True)
    foil('Strut fairing',[(loc(2.464,0,1.462),1.93),(loc(2.809,0,1.938),3.83),
        (loc(4.49,0,2.367),5.71),
        (loc(6.22,0,2.623),6.226),(loc(8.228,0,2.813),6.467)],(-1,0,0),(0,1,0),'white','engine',tc=.104)
class Wing:
    stroke=(-1.007,0,-.144)
    def geometry(self):
        le=lambda y:(21.819+DM)+.873*y
        te=lambda y:(40.692+DM)+.047*y+.524*max(0,y-11.39)
        h=lambda y:4.246+.111*y+.0046*max(0,y-24)**2
        tc=lambda y:.127-.00126*y
        self.spans=[(4.346,7.576),(7.662,11.26),(13.503,15.539),(15.647,17.641),
            (17.752,19.679),(19.77,21.721)]
        flaps=[(4.38,11.243,.861,(6.881,10.58)),(13.497,21.76,.788,(14.585,20.234))]
        return le,te,h,tc,4.38,11.39,29.516,None,[],flaps,[(11.423,13.346),(21.934,29.409)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.061)
        panels.open_wheel_bay(ob,*MAIN[:2],3.183,kit.roof_h)
        panels.open_wheel_bay(ob,*BODY,4.736)
    def leading(self,w,tag,extent,inner_end=11.24):
        for n,(a,b,total) in enumerate(((4.376,inner_end,3),(12.636,extent,5),(21.935,29.45,6))):
            ends=span(a,b,total)
            for i,(u,v) in enumerate(zip(ends,ends[1:])):
                k=f'krueger_{tag}_{n}_{i}'
                u+=.054
                v-=.054
                p,q=[w.point(y,.016,-1,-.044) for y in (u,v)]
                d.joint(k,p,q-p,rad(119 if not n else 126),'slats','wing',
                    probe=w.point((u+v)/2,.117,-1),want=d.DOWN)
                skin=[[w.point(y,t,-1,z) for z,s in [(-.029,1),(-.058,-1)] for t in span(.016,.129,14)[::s]]
                      for y in span(u,v,7)]
                strip('Krueger leaf',skin,'control','wing',k,True,True)
        for a,b in [(11.254,11.338),(13.401,13.475),(21.82,21.89)]:
            w.solid('Hinge cap',[a,b],.702,.735,'white','wing')

    def finish(self,w,f,tag):
        rows=[]
        for t in span(0,1,40):
            y=29.516+(34.20-29.516)*t
            s=w.le(29.516)+(55.196-w.le(29.516))*(.558*t+.442*t*t)
            chord=(w.te(29.516)-w.le(29.516))*(1-.404*t-.561*t*t)
            rows.append([P(s+x*chord,f*y,w.height(y)+u*max(.002,d.naca(x,.09)*chord))
                for u in (1,-1) for x in span(0,1,26)[::u]])
        if SHORT:
            rows=[]
            for y,q,r,ch,angle in [(29.516,0,0,1,0),(30.7,.08,.98,.79,.09),(31.57,.207,1.71,.66,.26),
                                   (31.75,.37,1.95,.6,1.15),(32.202,2.04,3.26,.253,1.32)]:
                chord=(w.te(29.516)-w.le(29.516))*ch
                rows.append([P(w.le(29.516)+r+x*chord,f*(y-u*d.naca(x,.066)*chord*sin(angle)),
                       w.height(29.516)+q+u*d.naca(x,.066)*chord*cos(angle))
                       for u in (1,-1) for x in span(0,1,26)[::u]])
        if LCF:
            # LCF has no upright 747-400 winglet. Roll the skins into a rounded cap.
            rows=[]
            for a in span(0,pi/2,30):
                t=sin(a)
                y=29.516+2.684*t
                chord=(w.te(29.516)-w.le(29.516))*(1-.439*t-.144*(1-cos(a)))
                rows.append([P(w.le(29.516)+2.252*t+.277*(1-cos(a))+x*chord,f*y,w.height(y)+u*max(.002,d.naca(x,.066)*chord*cos(a)))
                    for u in (1,-1) for x in span(0,1,26)[::u]])
        strip('LCF tip' if LCF else 'Winglet' if SHORT else 'Raked wingtip',rows,'white','wingtip',None,True,True)
        oval('Wing light',P(w.le(29.516)+2.312,f*32.021,w.height(32.021)) if LCF else P(46.93,f*31.52,7.83) if SHORT else P(54.666,f*33.96,w.height(33.96)),(.219,.085,.061),'red' if f>0 else 'green','wingtip')
        self.leading(w,tag,19.91 if SHORT else 20.34)
        if LCF:
            from transport456 import triple_slot
            triple_slot(w, tag, self.geometry()[9], self.stroke)
            return
        # Secondary flap segment, carried aft with the trailing surface.
        key='flap_'+tag+'_0'
        for ob in list(d.OBJECTS):
            if ob.get('joint')==key and ob.name.startswith('flap_'):
                for p in ob.data.vertices:
                    y=abs(p.co.y)
                    s=w.te(y)-.062*(w.te(y)-w.le(y))
                    if p.co.x<bd.X(s):p.co.x=bd.X(s)
        a,b=[w.point(y,.963) for y in (4.44,11.211)]
        k='tab_'+tag
        d.joint(k,a,b-a,rad(16),'flaps','wing',parent=key,
            probe=w.point(7.555,1),want=d.DOWN)
        ob=w.solid('Inboard flap aft element',[4.44,11.211],.964,1,'control','wing',k)
        for obj in d.OBJECTS:
            if obj.get('joint')==key and 'slide' in obj:del obj['slide']
        d.RIG[key]['travel']=self.stroke

def body():
    ob=fairing([((24.091+DM),2.62,3.515,.417),((27.571+DM),3.78,3.389,1.262),((32.685+DM),4.214,3.345,1.57),
        ((39.733+DM),4.14,3.356,1.584),((42.81+DM),3.54,3.436,1.306),((45.535+DM),2.68,3.884,.226)])
    panels.open_wheel_bay(ob,*BODY,4.75)
    for f,tag in air.SIDES:
        doors=[('entry'+str(n),x-.535,x+.535,4.946,6.876) for n,x in enumerate((9.5,20.34 if SHORT else 22.9,(34.7+DM),(46.3+DL),(60.8+DL)))]
        doors.append(('upper',15.158,16.002,7.623,9.294))
        if f<0:
            doors.extend([('cargo_fwd',12.02,14.66,2.884,4.564),('cargo_aft',(49.25+DL),(51.89+DL),2.889,4.569),
                          ('lower_hold',(53.67+DL),(54.89+DL),3.195,4.615)])
        pressure(f,tag,(74.22+DL),doors,[(*NOSE,4.977),(*MAIN[:2],0,4.81),(*BODY[:2],0,4.711)],116)
        air.windows(f,(7.751,.704,[(4.971,5.562),(5.998,6.168),(6.83,6.738)]))
        pitot(f,2.072,5.057)
        for a,b,n in [(2.859,8.391,9),(10.548,19.32 if SHORT else 21.945,16 if SHORT else 20),(21.5 if SHORT else 23.88,33.456+DM,13 if SHORT else 17),
            (35.8+DM,(45.21+DL),11 if SHORT else 17),((47.351+DL),(59.811+DL),22),((61.941+DL),(64.874+DL),6)]:
            row(a,b,n,6.097,f,.137,.192)
        for a,b,n in [(8.71,14.535,11),(16.678,22.19 if SHORT else 26.264,10 if SHORT else 17)]:row(a,b,n,8.63,f,.121,.162)
        for j,col in [(0,'blue'),(1,'gold')]:
            patch('Tail ribbon',lambda x,t,h:bd.section(x,2.378-.169*(x-(62.465+DL))+t,f,h),
                  (62.445+DL),(73.65+DL),j*.429,.411+j*.134,col,'fuselage',off=.02,ns=78,nt=8)
    d.revolve('APU',P((74.197+DL),0,7.91),[(0,.24),(.198,.168),(.201,.149),(.065,.138)],'trim','fuselage')
    foil('Fin fillet',[(P((57.878+DL),0,8.087),6.398),(P((61.498+DL),0,8.899),4.06),
        (P((63.367+DL),0,10.277),3.56)],(-1,0,0),(0,1,0),'navy','vstab',tc=.088)
    for s in (18.327,(35.414+DM),(52.049+DL)):
        z=bd.ring(s)[2]
        foil('VHF blade',[(P(s,0,z-.03),.343),(P(s+.166,0,z+.442),.161)],(-1,0,0),(0,1,0),'white','fuselage')

def build():
    with setup(L,HULL,NOSE,MAIN,N,MID,11,R,.635,3.677,4.81):
        if SHORT:d.wheel=detail.wheel
        body()
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            for i in (0,1):engine(f,tag,i)
        gear(kit,.284)
        d.RIG['steer_nose']['angle']=rad(70)
        for f,tag in air.SIDES:body_truck(f,tag)
        tail((8.237,19.35,(60.687+DL),(70.833+DL),(72.112+DL),(76.25+DL)),
             ((63.091+DL),(70.481+DL),(73.173+DL),(76.013+DL),10.995,.129,7.418,3.122))
        for ob in d.OBJECTS:
            if ob.name.startswith('Wing torsion box'):
                for v in ob.data.vertices:
                    # Taper the upper root into the door 3 sill.
                    x=L/2-v.co.x
                    if v.co.z>4.79 and abs(v.co.y)<4.4 and 28<x<38.5:
                        v.co.z=min(v.co.z,4.79+.093*(v.co.z-4.79))
            if ob.name.startswith('Fin foot'):
                for v in ob.data.vertices:v.co.z=min(v.co.z,8.563)
        if SHORT:
            detail.hardware()
            for f,tag in air.SIDES:
                d.RIG['nose_door_fwd_'+tag].update(angle=-f*1.536,travel=(0,f*.26,-.06))
            detail.label()
        anchors=dict(windshield=P(4.441,.702,7.983),cockpit=P(6.101,2.416,8.078),
            fuselage=P(12.006,3.25,5.261),wing=P((40.36+DM),16.315,6.39),wingtip=P(48.34 if SHORT else 54.497,31.9 if SHORT else 33.67,8.535),
            engine=P((23.8+DM),11.93,2.6),gear=P(MID,5.5,R),hstab=P((71.073+DL),7.768,8.532),vstab=P((68.651+DL),0,14.345))
    save('b744' if SHORT else 'b748','747-400 / CF6-80C2' if SHORT else '747-8 Intercontinental / GEnx-2B',anchors,4,6.43,R,45,extra=dict(
        slats=('克魯格襟翼','Krueger flaps','クルーガーフラップ'),
        steer=('前輪及機腹主輪轉向','Nose & body steering','前脚と胴体脚の操向')))
if __name__=='__main__':build()
