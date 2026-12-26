"""757-300, RB211-535. D6-58327 Rev H pp 2-11, 2-13, 2-25, 7-5.
Base configuration with the original 38.06 m wing."""
from classic_transport import *
from classic_fans import front
import sys
import airliner_detail as detail

SHORT=sys.argv[-1]=='b752'
# Offsets for centre wing box and aft barrel relative to the stretched type.
DM,DL=(-4.07,-7.11) if SHORT else (0.,0.)
L=(54.43+DL)
N=5.89
MID=(28.24+DM)
HULL=[(0,.024,4.064,.045),(.093,.329,4.077,.259),(.345,.654,4.094,.537),
      (.925,1.095,4.132,.801),(1.418,1.345,4.173,1.013),(2.222,1.585,4.248,1.449),
      (3.42,1.807,4.304,1.871),(5.366,1.871,4.341,2.033),(7.234,1.88,4.36,2.045),
      ((42.481+DL),1.88,4.36,2.045),((45.897+DL),1.836,4.416,1.971),((48.098+DL),1.672,4.693,1.626),
      ((50.312+DL),1.363,4.994,1.301),((52.49+DL),.728,5.479,.689),((53.768+DL),.318,5.591,.335),
      ((54.08+DL),.215,5.624,.235)]
class Gear(QuadTruck):
    reach=.57
    tilt=9.6
    bar_scale=1.031
    main_pair=(.43,.369)
    nose_pair=(.305,.33)
    nose_hinge=3.357
    split=.636
    partition=(.452,2.06,3.457)
    outer=4.326
    base=1.901
    slope=.348
    crown=3.547
    roof_h=4.17
kit=Gear()
NOSE=(2.076,6.57,.598)
MAIN=(MID-1.328,MID+1.328,kit.outer)

class Wing:
    stroke=(-.742,0,-.06)
    def geometry(self):
        le=lambda y:(19.67+DM)+.598*y
        te=lambda y:(30.373+DM)+.026*y+.274*max(0,y-6.5)
        h=lambda y:3.371+.102*y
        tc=lambda y:.144-.00258*y
        spans=[2.702,4.562,6.50,8.506,10.49,12.42,14.095]
        self.spans=[(a+.025,b-.025) for a,b in zip(spans,spans[1:])]
        slats=[(2.82,6.075)]+[(s+.032,t-.032) for s,t in zip(span(6.891,18.46,4),span(6.891,18.46,4)[1:])]
        flaps=[(2.568,6.441,.921,(5.08,)),(6.559,14.109,.783,(7.27,10.483,13.526))]
        return le,te,h,tc,2.568,6.50,18.46,None,slats,flaps,[(14.239,18.404)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.053)
        if ob.name.startswith(('Wing torsion','Root trailing')):
            panels.open_wheel_bay(ob,*MAIN[:2],1.891,kit.roof_h)
    def finish(self,w,f,tag):
        rows=[]
        for t in span(0,1,20):
            y=18.46+.57*sin(t*pi/2)
            le=w.le(18.46)+.411*t
            chord=(w.te(18.46)-w.le(18.46))*(1-.386*t*t)
            rows.append([P(le+x*chord,f*y,w.height(y)+sig*max(.0015,d.naca(x,.092)*chord))
                for sig in (1,-1) for x in span(0,1,23)[::sig]])
        strip('Rounded tip',rows,'white','wingtip',None,True,True)
        oval('Tip strobe',P((31.23+DM),f*18.829,5.289),(.186,.129,.084),'red' if f>0 else 'green','wingtip')
        w.solid('Flap junction',[6.45,6.549],.701,.769,'white','wing')
        w.solid('Aileron junction',[14.128,14.206],.701,.75,'white','wing')

def engine(f,tag):
    # RR common exhaust with long tapered barrel and independent reverse cowl.
    loc,rev,shell=front(P((20.90+DM),6.50*f,2.296),tag,22,.941,1.051,1.207,1.196,1.69,'white',SHORT)
    rev('Inner bypass',[(1.704,1.114),(2.3,1.055),(2.885,1.018),(3.713,.911),(4.043,.86),
         (4.168,.787),(4.162,.725),(3.718,.641),(3.45,.081)],'trim')
    rev('Mixing cone',[(3.491,.487),(3.794,.375),(4.241,.232),(4.53,.014)],'steel')
    rev('Cascade duct',[(1.714,1.128),(2.306,1.092)],'bay')
    for s in span(1.749,2.163,10):
        rev('Reverse vanes',[(s,1.114),(s+.014,1.126)],'steel')
    sleeve=[(1.712,1.191),(2.128,1.174),(2.926,1.118),(3.446,1.016)]
    shell('Pylon spine',sleeve,-15.9,15.9,'white')
    slide('sleeve_'+tag,'reverse','engine',(-.486,0,0))
    shell('RB211 sleeve',sleeve,16.3,343.7,'white','sleeve_'+tag,n=72)
    foil('Pylon',[(loc(1.973,0,1.121),1.783),(loc(2.231,0,1.426),2.804),
        (loc(3.256,0,1.785),3.252)],(-1,0,0),(0,1,0),'white','engine',tc=.098)

def body():
    fairing([((19.49+DM),.92,3.161,.101),((21.69+DM),1.796,3.078,.766),((25.977+DM),2.442,3.046,1.163),
         ((30.156+DM),2.471,3.031,1.152),((32.433+DM),2.105,3.116,.844),((34.91+DM),1.226,3.319,.273)])
    for f,tag in air.SIDES:
        doors=[('entry'+str(j),x-w,x+w,z,z+h) for j,(x,w,z,h) in enumerate((
            (5.246,.412,3.864,1.86),(14.044,.412,3.889,1.86),((36.086+DL),.371,3.959,1.642),((45.36+DL),.416,3.998,1.842)))]
        if f<0:doors.extend([('cargo_fwd',10.438,11.838,2.516,3.596),('cargo_aft',(38.035+DL),(39.435+DL),2.52,3.66)])
        pressure(f,tag,(54.08+DL),doors,[(*NOSE,4.62),(*MAIN[:2],0,4.151)],115)
        air.windows(f,(4.817,.683,[(2.043,2.57),(2.949,3.154),(3.894,3.765)]))
        pitot(f,1.711,4.121)
        for a,b,n in [(6.303,12.853,14),(15.168,(23.909+DM),10 if SHORT else 18),((24.51+DM),(25.261+DM),2),
                        ((25.926+DM),(35.105+DL),13 if SHORT else 19),((37.414+DL),(44.118+DL),14)]:
            row(a,b,n,4.986,f)
        for x in ((24.51+DM),(25.261+DM)):seams(x,4.071,.286,1.191,f)
        for i,col in [(0,'blue'),(1,'gold')]:
            patch('Tail ribbon',lambda x,t,h:bd.section(x,2.378-.291*(x-(46.727+DL))+t,f,h),
               (46.83+DL),(53.324+DL),i*.575,.543+i*.113,col,'fuselage',off=.022,ns=76,nt=8)
    d.revolve('APU exhaust',P((54.069+DL),0,5.62),[(0,.226),(.351,.157),(.356,.131),(.223,.12)],'trim','fuselage')
    foil('Fin fillet',[(P((44.821+DL),0,6.238),4.131),(P((46.295+DL),0,6.813),2.661),
         (P((47.239+DL),0,7.643),1.981)],(-1,0,0),(0,1,0),'navy','vstab',tc=.082)
    if not SHORT:oval('Tail skid',P((47.673+DL),0,2.994),(.622,.136,.17),'trim','fuselage')
    for s in (11.935,34.865):
        foil('VHF aerial',[(P(s,0,6.367),.207),(P(s+.136,0,6.78),.098)],(-1,0,0),(0,1,0),'white','fuselage')

def build():
    with setup(L,HULL,NOSE,MAIN,N,MID,7.32,.508,.394,2.936,4.17):
        if SHORT:d.wheel=detail.wheel
        body()
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            engine(f,tag)
        gear(kit,.196)
        tail((6.253,13.56,(45.109+DL),(51.664+DL),(51.539+DL),(54.413+DL)),
             ((46.393+DL),(51.22+DL),(51.856+DL),(53.633+DL),7.61,.132,5.224,1.775))
        if SHORT:
            detail.hardware()
            for f,tag in air.SIDES:
                d.RIG['nose_door_fwd_'+tag].update(angle=-f*1.536,travel=(0,f*.325,-.06))
            detail.label()
        anchors=dict(windshield=P(2.05,.886,5.142),cockpit=P(3.695,1.384,4.986),
            fuselage=P(10.395,1.88,4.32),wing=P((28.62+DM),11.907,4.912),wingtip=P((32.242+DM),18.935,5.296),
            engine=P((21.73+DM),6.50,2.327),gear=P(MID,3.66,.508),hstab=P((51.485+DL),6.577,6.124),vstab=P((50.16+DL),0,10.326))
    save('b752' if SHORT else 'b753','Boeing 757-200 / RB211-535E4' if SHORT else 'Boeing 757-300 / RB211-535E4',anchors,2,6.281,.508,9.6)
if __name__=='__main__':build()
