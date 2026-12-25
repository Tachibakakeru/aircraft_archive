"""Boeing 707-320B / JT3D-3B, passenger version, D6-58322."""
from classic_transport import *
from classic_fans import front

L=46.61
N=5.30
MID=23.28

def nose(dz=0):
    return [(x,r,z+dz,h) for x,r,z,h in [
        (0,.024,2.903,.033),(.094,.327,2.926,.231),(.445,.713,3.003,.462),
        (1.092,1.076,3.179,.732),(1.814,1.384,3.303,.961),(2.093,1.461,3.341,1.031),
        (2.843,1.648,3.524,1.483),(3.947,1.823,3.591,1.871),(5.936,1.88,3.619,1.992)]]
HULL=nose()+[(30.442,1.88,3.619,1.992),(34.995,1.854,3.687,1.924),
       (37.122,1.751,3.796,1.816),(39.545,1.392,4.106,1.483),(42.261,.773,4.719,.866),
       (43.739,.318,5.151,.385),(44.35,.078,5.33,.095)]

def cockpit(f,dz=0):
    air.windows(f,(4.129+dz,.59,[(1.965,2.546),(2.675,2.911),(3.658,3.435)]))
    for pts in [[(2.591,4.652),(2.896,4.649),(2.933,4.878),(2.796,4.823)],
                [(2.972,4.648),(3.371,4.625),(3.119,4.881),(3.012,4.917)]]:
        pane('Eyebrow',lambda x,z,h:bd.wall(x,z+dz,f,h),pts,'cockpit',radius=.168)
    pitot(f,1.74,3.329+dz)

class Gear(QuadTruck):
    reach=.62
    tilt=9
    bar_scale=.951
    main_pair=(.376,.337)
    nose_pair=(.272,.268)
    nose_hinge=2.68
    split=.645
    partition=(.267,2.092,3.169)
    outer=4.042
    base=1.366
    slope=.267
    crown=3.003
    roof_h=3.54
kit=Gear()
NOSE=(2.329,5.97,.531)
MAIN=(MID-1.391,MID+1.391,kit.outer)

def leading(w,tag,edges):
    for n,(a,b,total) in enumerate(edges):
        ends=span(a,b,total)
        for i,(u,v) in enumerate(zip(ends,ends[1:])):
            k=f'krueger_{tag}_{n}_{i}'
            u+=.052
            v-=.052
            p,q=[w.point(y,.016,-1,-.044) for y in (u,v)]
            d.joint(k,p,q-p,rad(121),'slats','wing',
                probe=w.point((u+v)/2,.117,-1),want=d.DOWN)
            skin=[[w.point(y,t,-1,z) for z,s in [(-.029,1),(-.058,-1)] for t in span(.016,.129,14)[::s]]
                  for y in span(u,v,7)]
            strip('Krueger leaf',skin,'control','wing',k,True,True)

def rounded(w,f,start,end,sweep,frac):
    rows=[]
    for t in span(0,1,29):
        y=start+(end-start)*sin(t*pi/2)
        a=w.le(start)+sweep*t
        c=(w.te(start)-w.le(start))*(1-frac*t*t)
        rows.append([P(a+x*c,f*y,w.height(y)+m*max(.001,d.naca(x,.092)*c))
                for m in (1,-1) for x in span(0,1,23)[::m]])
    strip('Rolled wingtip',rows,'white','wingtip',None,True,True)
    oval('Wing light',rows[17][6],(.14,.047,.052),'red' if f>0 else 'green','wingtip')

class Wing:
    stroke=(-.602,0,-.063)
    def geometry(self):
        le=lambda y:13.65+.803*y
        te=lambda y:26.39+.068*y+.409*max(0,y-7.12)
        h=lambda y:2.634+.115*y
        tc=lambda y:.134-.00211*y
        self.spans=[(3.112,5.353),(5.449,7.052),(7.189,9.32),(9.483,11.731),(11.817,14.294),(14.398,16.915)]
        flaps=[(2.552,7.061,.915,(5.347,)),(9.405,16.936,.805,(10.597,13.887,16.205))]
        return le,te,h,tc,2.552,7.12,21.56,None,[],flaps,[(7.216,9.28),(17.112,21.441)]
    def cut(self,ob):
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.052)
        if ob.name.startswith(('Wing torsion','Root trailing')):
            panels.open_wheel_bay(ob,*MAIN[:2],1.867,kit.roof_h)
    def finish(self,w,f,tag):
        leading(w,tag,[(7.281,8.582,1),(10.053,14.336,3),(15.911,21.404,4)])
        rounded(w,f,21.56,22.21,.997,.512)

def engine(f,side,i):
    tag=side+str(i)
    x,y,z=(16.906,9.54,1.82) if i==0 else (21.389,15.37,2.398)
    loc,rev,shell=front(P(x,y*f,z),tag,38,.645,.716,.839,.826,1.438,'white',False)
    rev('Fan duct',[(1.453,.753),(1.913,.689),(2.101,.661),(2.667,.619),(3.611,.588),
        (4.039,.554),(4.067,.484),(3.936,.437),(3.833,.124)],'trim')
    for x0 in span(1.469,1.862,8):
        rev('Fan cascade',[(x0,.748),(x0+.018,.762)],'steel')
    cowl=[(1.455,.822),(1.991,.794),(2.127,.765)]
    shell('Bypass crown',cowl,-16,16,'white')
    slide('sleeve_'+tag,'reverse','engine',(-.414,0,0))
    shell('Fan reverse ring',cowl,16.6,343.4,'white','sleeve_'+tag,n=76)
    rev('Gas generator',[(2.612,.644),(2.734,.647),(3.874,.599),(4.037,.555)],'steel')
    rev('Hot nozzle',[(3.988,.448),(4.742,.353),(4.759,.294),(4.519,.246),(4.458,.003)],'ink')
    for sign in (-1,1):
        k='clamshell_'+tag+str(sign)
        mid=90*(1-sign)
        joint(k,loc(4.983,0,.022*sign),(0,1,0),rad(-sign*57),'reverse','engine')
        shell('Core reverser',[(4.078,.554),(4.283,.533),(4.951,.444)],mid-86,mid+86,'trim',k)
    foil('Pylon',[(loc(1.641,0,.684),1.604),(loc(1.796,0,1.226),2.193),
                 (loc(3.34,0,1.726),3.41),(loc(4.761,0,2.115),2.698)],
        (-1,0,0),(0,1,0),'white','engine',tc=.121)
    if not (f==1 and i==1):
        d.revolve('Cabin air scoop',loc(.037,0,.887),[(.454,.009),(.204,.11),(0,.119),
            (.014,.143),(.613,.158),(1.572,.15),(2.453,.051)],'steel','engine')

def build():
    with setup(L,HULL,NOSE,MAIN,N,MID,6.73,.556,.374,2.391,kit.roof_h):
        fairing([(13.942,1.06,2.7,.169),(16.745,1.923,2.616,.869),(21.336,2.421,2.596,1.253),
            (25.059,2.514,2.641,1.302),(26.241,2.315,2.621,.861),(27.458,1.361,2.639,.251)])
        for f,tag in air.SIDES:
            x,y=(5.1,36.51) if f>0 else (7.304,36.16)
            doors=[('forward',x-.422,x+.422,3.142,4.991),('aft',y-.401,y+.401,3.154,4.994)]
            if f<0:doors+= [('cargo_fwd',10.25,11.47,1.764,3.034),('cargo_aft',27.87,29.09,1.772,3.016),
                            ('lower_hold',32.87,33.63,1.943,2.833)]
            pressure(f,tag,44.35,doors,[(*NOSE,3.818),(*MAIN[:2],0,kit.roof_h)],-49)
            cockpit(f)
            for a,b,n in [(x+.963,17.85,19 if f==1 else 16),(18.562,20.69,4),(21.344,35.101,22)]:
                row(a,b,n,4.171,f,.131,.185)
            for s in (18.562,20.69):seams(s,3.36,.319,1.143,f)
            for i,col in enumerate(('blue','gold')):
                patch('Tail ribbon',lambda x,u,h:bd.section(x,2.328-.263*(x-36.29)+u,f,h),
                    37.339,43.388,i*.317,.29+i*.222,col,'fuselage',off=.018,ns=38,nt=7)
            air.wing(f,tag,Wing())
            for i in range(2):engine(f,tag,i)
        gear(kit,.142)
        tail((5.523,12.80,36.523,42.886,42.861,45.437),
            (37.716,42.773,44.006,46.61,6.97,.107,4.978,1.684))
        foil('Dorsal fairing',[(P(33.877,0,5.561),5.491),(P(36.33,0,5.978),2.836),
            (P(37.836,0,6.894),1.998)],(-1,0,0),(0,1,0),'navy','vstab',tc=.056)
        rod('HF aerial',P(43.56,0,12.758),P(45.92,0,12.758),.034,'steel','vstab')
        anchors=dict(windshield=P(2.2,.941,4.46),cockpit=P(3.43,1.39,4.151),fuselage=P(9.47,1.84,3.596),
            wing=P(24.47,11.884,4.363),wingtip=P(32.18,22.07,5.1),gear=P(MID,3.365,.556),
            engine=P(17.621,9.54,2.226),hstab=P(43.266,4.892,5.516),vstab=P(41.025,0,9.65))
    save('b707','Boeing 707-320B / JT3D-3B',anchors,4,6.467,.556,9,
        extra=dict(slats=('克魯格襟翼','Krueger flaps','クルーガーフラップ')))
if __name__=='__main__':build()
