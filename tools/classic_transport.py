"""Shared geometric builders. All aircraft supply their own SI stations."""
from contextlib import contextmanager
from airframe_parts import *
from build_a220 import settings,bd
from classic_shell import pressure,window
from build_belugaxl import air,panels,jets,wheel_profile
P=bd.P

@contextmanager
def setup(length,hull,nose,main,nlg,mid,track,wheel,nwheel,pivot,roof,wide=True):
    bd.materials(length)
    d.M['mask']=d.M['white']
    d.M['navy']=d.M['blue']
    stations=[(s,r,z-h,z+h) for s,r,z,h in hull]
    cfg=dict(L=length,NEO=False,WIDE=wide,HULL=hull,NLG=nlg,BASE=mid-nlg,MAIN=main,NOSE=nose,
             TRACK=track,NOSE_Z=nwheel,WHEEL_Z=wheel,PIVOT=pivot,ROOF=roof)
    with settings((air,cfg),(bd,dict(L=length,ST=stations)),
        (d,dict(X=bd.X,FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)],wheel=wheel_profile)),
        (jets,dict(X=bd.X,HULL=hull)),(panels,dict(station_x=bd.X,UPDATED=True))):
        yield

def hinge_offset(name,dz):
    r=d.RIG[name]
    o=r['object']
    o.location.z+=dz
    r['pivot']=tuple(o.location)
    bpy.context.view_layer.update()
    for child in o.children:child.matrix_parent_inverse=o.matrix_world.inverted()

def animation():
    end=bd.demo()
    for ob in d.OBJECTS:
        if 'slide' in ob and d.RIG[ob['joint']]['channel']=='reverse':
            ob.animation_data_clear()
            for frame,v in ((1,0),(140,0),(162,1),(171,1),(192,0),(301,0)):
                ob.location=Vector(ob['slide'])*v
                ob.keyframe_insert('location',frame=frame)
    return end

def save(k,variant,anchors,engines,extent,radial,pitch=0,extra=None,show=animation,**kw):
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(bd.LABELS,trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'),
        lower_hold=('散裝貨艙門','Bulk cargo door','バルク貨物扉'))
    if extra:labels.update(extra)
    used={s['channel'] for s in d.RIG.values() if 'rpm' not in s}
    controls=[(k,tr(*v),-1 if k in ('steer','elevators','ailerons','rudder','trim') else 0)
              for k,v in labels.items() if k in used]
    info=dict(batch=429,revision=kw.pop('revision',1),engines=engines,wheelRadius=radial*c.SCALE,
            viewExtent=extent,concept=False,**kw)
    if pitch:info.update(unloadGear=.065,bogiePitch=pitch)
    d.export_model(k,k,'SKY ARCHIVE / '+variant,controls,anchors,show,takeoff=info)

def tail(fin,stabilizer,foot=.463,cap=.063):
    z,top,x,te,u,v=fin
    t=lambda h:(h-z)/(top-z)
    vert=d.Surface(lambda h:x+(u-x)*t(h),lambda h:te+(v-te)*t(h),lambda h:0,
        lambda h:.111-.035*t(h),d.UP,(0,1,0))
    vert.solid('Fin',span(z,top,15),0,.662,'navy','vstab',nf=21)
    vert.solid('Fin foot',[z,z+foot],.663,1,'navy','vstab')
    vert.hinged('rudder',z+.517,top-cap-.034,.699,rad(26),'rudder','vstab','control',(0,1,0))
    vert.solid('Fin cap',[top-cap,top],.663,1,'navy','vstab')
    a,b,ta,tb,w,rise,base,gap=stabilizer
    for f,tag in air.SIDES:
        t=d.Surface(lambda y:a+(ta-a)*y/w,lambda y:b+(tb-b)*y/w,lambda y:base+rise*y,
           lambda y:.118-.037*y/w,(0,1,0),d.UP,f)
        key='trim_'+tag
        joint(key,t.point(.452,.375),(0,1,0),rad(4.25),'trim','hstab')
        t.solid('Horizontal stabilizer '+tag,[.284,gap,w],0,.654,'white','hstab',key,nf=21)
        for i,j in [(.298,gap-.063),(w-.115,w)]:
            t.solid('Stabilizer root sleeve' if i<.301 else 'Tip return',[i,j],.655,1,'white','hstab',key)
        t.hinged('elevator_'+tag,gap,w-.18,.694,rad(23),'elevators','hstab','control',d.DOWN,parent=key)

def fairing(rows):
    ob=c.loft('Belly fillet',[(bd.X(s),r,z,h) for s,r,z,h in c.sampled(rows,.116)],
              d.M['white'],'fuselage',sides=68)
    panels.open_wheel_bay(ob,*air.MAIN,air.ROOF)
    return ob

def pitot(f,x,z):
    for u in (x,x+.282):
        rod('Static probe',bd.wall(u,z,f,.008),bd.wall(u-.179,z+.04,f,.149),.022,'steel','cockpit')
    tube('Radome join',[bd.section(x-.494,t,f,.007) for t in span(0,pi,60)],.011,'steel','cockpit')

class QuadTruck:
    axles=2
    def underside(self,y):
        lip=self.partition[1]
        return self.base+.048*min(y,lip)**2+self.slope*max(0,y-lip)
    def roof(self,y):
        h=max(self.crown,self.roof_h-.016-10*max(0,y-self.partition[1]+.244))
        return min(h,self.underside(y)+max(.186,(self.outer-y)*1.541))

def gear(kit,drop=.083,inner=79):
    m=air.NLG+air.BASE
    air.rolling_gear('nose',0,kit)
    for f,tag in air.SIDES:
        air.rolling_gear(tag,f,kit)
        air.bay(f,tag,kit)
        for ob in d.OBJECTS:
            if ob.name.startswith('Wheel bay shoulder return') and ob.data.vertices[0].co.y*f>0:
                for v in ob.data.vertices:v.co.y+=f*.224
        hinge_offset('nose_door_fwd_'+tag,-drop)
        hinge_offset('nose_door_leg_'+tag,-.051)
        d.RIG['main_door_inner_'+tag]['angle']=f*rad(inner)
        for sign in (1,-1):
            yy=f*(air.TRACK/2+sign*kit.main_pair[0]*getattr(kit,"tie_offset",.42))
            rod('Brake reaction tie',P(m-kit.reach,yy,air.WHEEL_Z*.785),
                P(m+kit.reach,yy,air.WHEEL_Z*.785),.032*kit.bar_scale,'trim','gear','bogie_'+tag)
        for j in range(3):
            a=P(m+.052,f*(air.TRACK/2-.048),air.PIVOT*.494+j*.138)
            rod('Oleo band',a,a+Vector((0,0,.044)),.148*kit.bar_scale,'silver','gear','gear_'+tag)
        side=kit.outer+.655
        lip=kit.underside(kit.partition[1])+.073
        strip('Outboard well return',[[P(m+u,f*(side+.26*t*t),lip+.16*(u/kit.reach*.46)**8+t*1.7)
             for t in span(0,1,16)] for u in span(-kit.reach-air.WHEEL_Z-.06,kit.reach+air.WHEEL_Z+.06,42)],'white','gear')

def row(s,t,n,z,f,r=.123,h=.169):
    for x in span(s,t,n-1):
        window(x,z,f,r,h)

def seams(x,z,w,h,f):
    for a,b in [(x-w,x+w)]:
        for s in (a,b):patch('Exit edge',lambda k,u,o:bd.wall(k,u,f,o),s,s+.013,z,z+h,
                             'trim','fuselage',off=.017,ns=2,nt=26)
        for u in (z,z+h):patch('Exit edge',lambda k,t,o:bd.wall(k,t,f,o),a,b,u,u+.012,
                              'trim','fuselage',off=.017,ns=7,nt=2)
