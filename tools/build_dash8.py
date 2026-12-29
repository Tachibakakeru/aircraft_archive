"""DHC-8 basics, metres from the nose. Q200/Q300 APM figures 2-3 and 2-4.
Stations represent one 102, 202 and 311 layout. Do not shrink a 402: the
landing gear track, propeller plane and nacelle envelope are independent.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
import build_q400 as q
import antonov_power as pw
from build_b707 import rounded

K=sys.argv[-1]
L,S,N,BASE,PROP,tagline={
 'dh8a':(22.25,25.91,1.84,7.95,6.34,'102 / PW120A'),
 'dh8b':(22.25,25.89,1.84,7.95,6.34,'202 / PW123D'),
 'dh8c':(25.68,27.43,1.84,10.,8.17,'311 / PW123')
}[K]
M=N+BASE
Y=3.935
A,B=M-.636,M+3.136
D=L-22.25
HULL=q.HULL[:9]+[(12.45+D,1.345,2.162,1.313),(13.84+D,1.332,2.17,1.291),
    (15.05+D,1.241,2.256,1.148),(17.11+D,.912,2.513,.861),
    (19.88+D,.406,2.824,.394),(20.43+D,.253,2.894,.238),(20.78+D,.082,2.944,.071)]

def barrel():
    for f,tag in air.SIDES:
        doors=[('entry',4.56,5.33,1.392,2.972),('cargo_aft',12.78+D,14.22+D,1.235,2.854)] if f>0 else [('bag',4.62,5.35,1.448,2.911)]
        pressure(f,tag,HULL[-1][0],doors,[(*q.NOSE,2.222)],door=q.doors)
        air.windows(f,(2.282,.418,[(1.801,2.272),(2.273,2.572),(2.806,2.947)]))
        pitot(f,.887,1.627)
        # Narrow upright panes under the high wing; keep the exit window in its hatch.
        n=16 if D else 11
        for i in range(n):
            x=5.958+i*((6.14+D)/(n-1))
            # APM configuration drawings: exit opposite the wing on the
            # short bodies, aft of its trailing edge on the stretched -311.
            emergency=i==(12 if D else 5)
            if emergency:
                patch('Escape surround',lambda s,z,o:bd.wall(s,z,f,o),x-.265,x+.265,1.696,2.632,'steel','fuselage',off=.006)
                patch('Type III exit',lambda s,z,o:bd.wall(s,z,f,o),x-.254,x+.254,1.707,2.621,'white','fuselage',off=.011)
            window(x,2.202+.004*x,f,.127,.169)
        foil('Dorsal fin root',[(P(L-7.22,f*.012,3.341),2.48),(P(L-4.66,f*.012,3.87),.57)],
             (-1,0,0),(0,1,0),'white','vstab',tc=.018)
        patch('Tail stripe',lambda x,t,o:bd.section(x,t,f,o),L-6.71,L-1.79,1.42,1.56,
              'gold' if K=='dh8a' else 'blue','fuselage',off=.012,ns=37,nt=4)
    fairing=c.loft('Wing centre fairing',[(bd.X(x+M),r,z,h) for x,r,z,h in c.sampled([
      (-2.85,.18,3.37,.105),(-1.99,1.10,3.412,.241),(-.4,1.303,3.438,.375),
      (.712,1.05,3.441,.28),(1.63,.21,3.402,.102)],.11)],d.M['white'],'fuselage',sides=64)

    # The fairing sits on the crown. Its hidden lower lip must not extend
    # below the pressure shell into the cabin liner and overhead bins.
    for v in fairing.data.vertices:
        v.co.z=max(v.co.z,3.376-.22*max(0,abs(v.co.y)-.42))
    fairing.data.update()

class Wing:
    stroke=(-.223,0,-.112)
    def geometry(self):
        tip=S/2-.216
        end=tip-3.38
        le=lambda y:M-2.112+.067*y
        te=lambda y:M+1.10-.054*y-.047*max(0,y-4.74)
        h=lambda y:3.495+.04366*y
        tc=lambda y:.156-.0028*y
        self.spans=[(4.841,6.876),(6.972,end-.053)]
        return le,te,h,tc,1.415,4.756,tip,None,[],[(1.416,3.173,.744,(2.325,)),
          (4.764,end,.741,(5.572,7.074,end-.391))],[(end+.094,tip-.046)]
    def cut(self,ob):pass
    def finish(self,w,f,tag):
        w.solid('Nacelle saddle',[3.188,4.735],.702,.978,'white','wing')
        rounded(w,f,S/2-.216,S/2,.29,.314)

def power(f,tag):
    y=Y*f
    s=PROP
    z=2.924
    d.M['gasket']=d.M['ink']
    pw.rotor(tag,s,y,z,True,True,classic=True)
    # The early PW100 has a shorter power section and a high exhaust.
    def shell(x,t,r,w,h):
        return P(x,y+w*cos(t),r+h*sin(t))
    def duct(name,st,mat,key=None):
        strip(name,[[shell(x,t,r,w,h) for t in span(0,tau,48)[:-1]] for x,r,w,h in st],mat,'engine',key,True)
    duct('Reduction casing',[(s+.295,z,.333,.335),(s+.43,z,.432,.418),(s+.61,z,.501,.476)],'white')
    d.revolve('PW100 gas generator',P(s+.48,y,z),[(0,.194),(.33,.309),(1.181,.293),(1.652,.144)],'trim','engine')
    for j in range(6):
        d.revolve('Compressor band',P(s+.732+.186*j,y,z),[(0,.317),(.032,.332),(.059,.314)],'steel','engine')
    for g in (-1,1):
        key='cowl_'+tag+str(g)
        joint(key,P(s+.624,y+g*.184,z+.554),(1,0,0),rad(g*53),'fan_cowl','engine')
        strip('Hinged side access',[[shell(s+.624+.892*u,t if g>0 else pi-t,z+.026*u,
                    .501+.068*u-r,.476+.061*u-r) for r,step in [(0,1),(.012,-1)] for t in span(-.526,1.085,24)[::step]]
               for u in span(0,1,17)],'white','engine',key,True,True)
        for j in range(3):
            tube('Fuel manifold',[P(s+x,y+g*(.341+.018*j),z+.11*j-.116+h) for x,h in ((.735,-.107),(.918,.028),(1.68,.028),(1.879,-.016))],.014,'gold' if j==1 else 'silver','engine')
    for a,b in [(1.12,pi-1.12),(pi+.53,tau-.53)]:
        strip('Fixed cowl',[[shell(s+.614+.91*u,t,z+.026*u,.502+.068*u,.477+.061*u)for t in span(a,b,26)]for u in span(0,1,14)],'white','engine')
    duct('Aft service ring',[(s+1.523,z+.026,.57,.538),(s+1.941,z+.026,.57,.538)],'white')
    duct('Chin intake',[(s+.99,2.46,.31,.13),(s+.742,2.459,.317,.143),(s+.691,2.46,.355,.167),
            (s+.75,2.46,.377,.214),(s+2.042,2.484,.493,.34)],'white')
    oval('Intake',P(s+.836,y,2.459),(.03,.33,.159),'ink','engine')
    duct('Wing nacelle',[(s+1.94,z+.026,.57,.537),(s+2.18,2.955,.598,.785),(A,3.044,.656,.983)],'white')
    def low(x):return 2.061+.024*(x-A)
    # Carry the retracting wheels inside an open-bottomed shell.
    for g in (-1,1):
        def arc(x):
            u=(x-A)/(B-A)
            w=.656-.034*u
            bottom=low(x)
            top=4.027-.57*u
            # Round out from the sill. The former vertical face coincided
            # with the dark lining and flickered through the white nacelle.
            edge=-math.acos(.532/w)
            z1=(bottom+top+(top-bottom)*sin(edge))/2
            return [P(x,y+g*(.476+.056*u),bottom+.021+(z1-bottom-.021)*u**1.22)
                    for u in span(0,1,8)[:-1]]+[
                    P(x,y+g*w*cos(t),(bottom+top+(top-bottom)*sin(t))/2)
                    for t in span(edge,pi/2,32)]
        strip('Wheel well arch',[arc(x) for x in span(A,B,35)],'white','engine')
        # At each end the circular exhaust/duct section used to leave
        # a triangular opening below the narrower bay arch. Extend the
        # rounded lower quadrants up to the gear sill, outside the well.
        for x,w,top in ((A,.656,4.027),(B,.622,3.457)):
            bottom=low(x)
            mid=(top+bottom)/2
            edge=-math.acos(.532/w)
            def arcpoint(t):
                return P(x,y+g*w*cos(t),mid+(top-bottom)*sin(t)/2)
            rim=[arcpoint(t) for t in span(-pi/2,edge,23)]
            inner=arc(x)[:8]
            # Fill the well end rib in a transverse plane. The wheel
            # doors remain free between A and B.
            pts=rim+inner[-2::-1]+[P(x,y,bottom+.021)]
            d.mesh('Nacelle sill rib',pts,[tuple(range(len(pts)))],'white','engine')
        # Bevel the upper corners to stay inside the narrowing tail.
        strip('Well lining',[[P(x,y+g*.472,low(x)+.026),P(x,y+g*.472,3.128),
            P(x,y+g*.357,3.284),P(x,y+g*.243,3.352),P(x,y,3.352)]
            for x in span(A+.004,B-.004,18)],'bay','gear')
    duct('Tail cone',[(B,(low(B)+3.457)/2,.622,(3.457-low(B))/2),(B+.48,2.814,.453,.472),(B+.91,2.793,.156,.162)],'white')
    d.revolve('Exhaust lip',P(B+.884,y,2.793),[(0,.157),(.146,.156),(.155,.142),(.039,.134),(.03,.001)],'steel','engine')
    with settings((q,dict(M=M,Y=Y,A=A,B=B))):q.main_gear(f,tag)

def build():
    with setup(L,HULL,q.NOSE,(A,B,0),N,M,Y*2,.4064,.2794,2.823,3.34,False):
        barrel()
        q.nose_gear()
        tail((3.056,7.49,L-5.62,L-2.267,L-3.078,L-.542),(L-2.973,L-.31,L-2.462,L-.102,3.96,.006,7.304,.407),cap=.455)
        d.revolve('Tailplane bullet',P(L-3.195,0,7.281),[(0,.014),(.423,.154),(1.18,.182),(2.478,.13),(3.195,.018)],'white','vstab')
        for f,tag in air.SIDES:
            with settings((panels,dict(flap_fairing=q.tracks))):air.wing(f,tag,Wing())
            power(f,tag)
        anchors=dict(windshield=P(2.024,.629,2.523),cockpit=P(2.652,1.071,2.512),
          fuselage=P(7,1.323,2.202),gear=P(M,Y,.416),engine=P(PROP+.81,Y,3.14),wing=P(M,7,3.82),
          wingtip=P(M-1,S/2-.122,4.01),vstab=P(L-3.48,0,5.5),hstab=P(L-1.86,3.181,7.32))
    save(K,'DHC-8-'+tagline,anchors,2,max(6.44,S/L*6+.25),.4064,revision=511,
        extra=dict(pitch=('槳葉變距','Propeller pitch','プロペラピッチ'),reverse=('地面反槳','Reverse pitch','リバースピッチ'),
        cargo_fwd=('右前服務門','Forward service door','右前方サービス扉'),cargo_aft=('後行李艙門','Aft baggage door','後部手荷物扉'),
        cabin_doors=('前登機梯','Boarding stairs','搭乗用タラップ'),fan_cowl=('引擎檢修罩','Engine access panels','エンジン点検扉')),
        propellerBlades=4,betaProp=True,takeoffFlaps=15/35)
    from export_blender_glb import export
    export()
if __name__=='__main__':build()
