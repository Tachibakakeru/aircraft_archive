"""A330-343, Trent 700. Airbus AC Dec 2025 2-2-0 / 2-7-0 / 7-2-0.
Stations in metres from radome tip; aperture details are illustrative."""
import build_belugaxl as xl
from build_belugaxl import air,panels,jets
from build_a220 import settings
from classic_shell import bd,window,pressure
from airframe_parts import *

L=63.67
MAIN=32.05
NLG=6.67
P=bd.P
class Wing(xl.XLWing):
    shift=MAIN-30.37
    fence_span=1.122
    fence_sweep=41.46-(19.24+shift+.632*29)
    fence_taper=1-.76/(32.28+.062*29+.286*(29-9.23)-19.24-.632*29)

def body():
    belly=jets.loft('Wing body fairing',air.BELLY,'white')
    panels.open_wheel_bay(belly,*air.MAIN,air.ROOF)
    for f,tag in air.SIDES:
        cuts=[]
        for i,x in enumerate(air.DOORS):
            w=.412 if i==2 else .536
            z=4.73+.087*i
            cuts.append(('entry'+str(i+1),x-w,x+w,z,z+(1.63 if i==2 else 2.016)))
        if f<0:
            cuts.extend([('cargo_fwd',8.18,10.88,2.807,4.493),('cargo_aft',43.,45.72,2.896,4.584),
                         ('lower_hold',46.73,47.97,3.108,4.376)])
        pressure(f,tag,62.89,cuts,[(*air.NOSE,4.975),(*air.MAIN[:2],0,5.067)])
        air.windows(f,(5.77,.784,[(2.54,3.148),(3.69,3.995),(4.678,4.45)]))
        for start,end,n in [(7.13,16.26,16),(19.097,35.,27),(36.95,49.638,22)]:
            for x in span(start,end,n-1):window(x,5.867+.006*x,f,.152,.204)
        for x in (1.36,1.8):
            rod('Static probe',bd.wall(x,4.339,f,.01),bd.wall(x-.2,4.364,f,.24),.031,'steel','cockpit')
        for x,col,width in [(52.42,'blue',.502),(53.42,'gold',.124)]:
            patch('Tail ribbon',lambda s,t,h:bd.section(s,2.493-.352*(s-x)+t,f,h),
                  x,x+6.94,.003,width,col,'fuselage',off=.021,ns=80,nt=5)
        tube('Radome join',[bd.section(1.415,t,f,.006) for t in span(0,pi,68)],.012,'steel','cockpit')
    for x in (10.75,18.911,47.283):
        z=bd.ring(x)[2]
        foil('VHF antenna',[(P(x,0,z-.052),.275),(P(x+.25,0,z+.352),.086)],(-1,0,0),(0,1,0),'white','fuselage')
    d.revolve('APU nozzle',P(62.65,0,7.35),[(0,.352),(.517,.266),(.523,.225),(.25,.211)],'steel','fuselage')
    foil('Fin root fillet',[(P(48.62,0,7.75),6.75),(P(52.67,0,8.64),3.48),
         (P(54.47,0,9.78),.96)],(-1,0,0),(0,1,0),'blue','vstab',tc=.066)

def build():
    base=air.a330_geometry(False)
    hull=base['HULL'][:-1]+[(62.89,.32,7.35,.33)]
    stations=[(x,r,z-h,z+h) for x,r,z,h in hull]
    bd.materials(L)
    for mat,rgb in dict(blue=(.036,.196,.328),navy=(.055,.12,.23),mask=(.876,.914,.947),
                        gold=(.65,.441,.194)).items():
        d.M[mat]=c.material(mat,rgb,.092)
    cfg={k:v for k,v in base.items() if hasattr(air,k)}
    cfg.update(NEO=True,WIDE=True,L=L,HULL=hull,FIN=16.83,BASE=25.38,TRACK=10.68,ROOF=5.055,
            NOSE=(2.83,7.48,.731),MAIN=(MAIN-1.874,MAIN+1.874,6.04))
    with settings((air,cfg),(bd,dict(L=L,ST=stations)),(xl,dict(L=L,NLG=NLG,MAIN=MAIN,LOW=hull)),
          (d,dict(X=bd.X,FOLDING_DOOR_TRAVEL=[(0,1),(.83,1),(1,0)])),
          (jets,dict(X=bd.X,HULL=hull)),(panels,dict(station_x=bd.X,UPDATED=True))):
        body()
        for f,tag in air.SIDES:
            Wing().build(f,tag)
            xl.trent(f,tag,21.28,9.37,1.253)
            # Close the side of the trunnion box up to the lower wing skin.
            strip('Shoulder return',[[P(MAIN+u,f*(6.75+.37*t*t),2.87+.32*(u/1.94)**8+1.74*t)
                  for t in span(0,1,16)] for u in span(-1.94,1.94,42)],'white','gear')
        xl.undercarriage(.161)
        air.tail()
        anchors=dict(windshield=P(2.28,1.06,6.12),cockpit=P(4.13,2.31,6.096),
            fuselage=P(14.76,2.812,5.5),gear=P(MAIN,5.34,.7),engine=P(21.84,9.37,2.61),
            wing=P(33.27,15.4,5.94),wingtip=P(40.245,30.07,7.89),
            hstab=P(61.45,7.57,7.64),vstab=P(58.812,0,13.92))
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    labels=dict(bd.LABELS,trim=('水平安定面配平','Stabilizer trim','水平安定板トリム'),
        lower_hold=('散裝貨艙門','Bulk cargo door','バルク貨物扉'),
        reverse=('翻門式反推','Pivoting reverser doors','反転ドア式逆噴射'))
    controls=[(a,tr(*t),-1 if a in ('steer','ailerons','rudder','elevators','trim') else 0) for a,t in labels.items()]
    d.export_model('a333','a333','SKY ARCHIVE / A330-343 / Trent 700',controls,anchors,bd.demo,
        takeoff=dict(batch=429,revision=1,concept=False,engines=2,bogiePitch=14,
        wheelRadius=.70*c.SCALE,unloadGear=.065,viewExtent=6.342))
if __name__=='__main__':build()
