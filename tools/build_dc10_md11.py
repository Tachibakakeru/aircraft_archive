"""DC-10-10/-30/-40 and MD-11 passenger versions. Boeing ACAP 2.2, 2.3, 2.7, 7.2.
Global X is forward. Body centre gear folds toward the nose independently
of the wing gear. Unlike the 727 there is no S-bend in engine number 2.
"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
from classic_fans import front
from build_b707 import rounded

ID=sys.argv[-1]
MD=ID=='md11'
SHORT=ID=='dc1010'
PW=ID=='dc1040'
NEW=SHORT or PW
if NEW:
    import dc10_series as series
    import boeing_classic as skin
L=61.62 if MD else 55.55 if SHORT else 55.54 if PW else 55.35
N=8.5
M=N+(24.61 if MD else 22.07 if NEW else 22.06)
R=.6858 if MD else .6604
F=.5334 if MD else .521
DZ=.093 if MD else 0
TOP=17.60 if MD else 17.53 if SHORT else 17.55
S=25.985 if MD else 23.675 if SHORT else 25.195
E=(23.15 if MD else 19.86)
T=47.19 if MD else 41.106
END=58.60 if MD else 52.99
HEIGHT=9.145 if MD else 9.07 if SHORT else 9.12

HULL=[(s,r,z+DZ,h) for s,r,z,h in [
    (0,.041,4.858,.04),(.117,.467,4.887,.361),(.542,.951,4.982,.744),
    (1.143,1.423,5.049,1.028),(1.876,1.824,5.137,1.361),
    (2.711,2.157,5.332,1.905),(3.552,2.418,5.389,2.208),(5.572,2.864,5.322,2.743),
    (8.41,3.001,5.283,2.983),(11.174,3.01,5.272,3.01),(END-15.894,3.01,5.272,3.01),
    (END-11.165,2.971,5.325,2.955),(END-9.595,2.825,5.477,2.782),
    (END-7.317,2.559,5.729,2.394),(END-4.549,1.908,6.069,1.779),
    (END-1.718,1.022,6.458,1.034),(END-.527,.427,6.751,.486),(END,.12,6.902,.175)]]

class Gear(QuadTruck):
    center_width=0 if SHORT else .924
    reach=.8128
    tilt=6.4
    main_pair=(.686,F)
    nose_pair=(.3175,.394)
    bar_scale=1.273
    split=.831
    nose_hinge=3.461+DZ
    base=1.929+DZ
    slope=.286
    partition=(1.081,3.426,5.105)
    outer=6.242
    def underside(self,y):
        return self.base+.0381*min(y,self.partition[1])**2+self.slope*max(0,y-self.partition[1])
    crown=4.537+DZ
    roof_h=5.239+DZ

kit=Gear()
if NEW:
    # Round off the two tips of the loft before sampling the pressure shell.
    HULL[1:1]=[(.011,.156,4.862,.12),(.046,.306,4.874,.239)]
    HULL[-1:-1]=[(END-.19,.278,6.847,.307),(END-.049,.183,6.891,.223)]
NOSE=(4.678,9.31,.734)
MAIN=M-1.737,M+1.745,kit.outer
CENTER=M-3.426,M+1.741,kit.center_width

def centre():
    # Footprint: tire centres 37.5 in apart, 30 in aft of main truck centre.
    a,b,w=CENTER
    pt=P(M+.762,0,R)
    key='gear_center'
    pv=P(M+.81,0,3.479+DZ)
    joint(key,pv,(0,1,0),rad(-94),'gear','gear',motion=d.GEAR_TRAVEL)
    rod('Centre oleo',pv,pv.lerp(pt,.614),.178,'trim','gear',key)
    rod('Piston',pv.lerp(pt,.597),pt,.122,'steel','gear',key)
    tube('Scissor joint',[pv.lerp(pt,.362),pv.lerp(pt,.569)+Vector((.288,0,0)),pv.lerp(pt,.762)],.057,'silver','gear',key)
    rod('Axle',pt-Vector((0,.48,0)),pt+Vector((0,.48,0)),.094,'steel','gear',key)
    joint('wheel_center',pt,(0,1,0),tau,'wheels','gear',parent=key)
    z=4.97+DZ
    def low(s,y):return kit.base+.0381*y*y
    for f,tag in air.SIDES:
        d.wheel('center',pt+Vector((0,f*.47625,0)),'wheel_center',R,F)
        rod('Brace',pv+Vector((.068,f*.592,0)),pv.lerp(pt,.563),.068,'trim','gear',key)
        for x in (a,b):
            strip('Centre gear station',[[P(x,f*y,low(x,y)),P(x,f*y,z)] for y in span(0,w,20)],'bay','gear')
        strip('Centre well',[[P(x,0,z),P(x,f*w,z),P(x,f*w,low(x,w))] for x in (a,b)],'bay','gear')
        for i,(u,v) in enumerate(((a+.012,M+.143),(M+.169,b-.012))):
            k=f'center_door_{tag}_{i}'
            panels.bay_panel(k,u,v,.012,w-.017,f,low,-f*88,hinge_outside=True)
            if not i:d.RIG[k]['motion']=[(0,0),(.14,1),(.83,1),(1,0)]
            hinge_offset(k,-.073)

def door(name,a,b,lo,hi,f,tag,ex,angle):
    if name.startswith('cargo'):
        bd.door(name,a,b,lo,hi,f,tag,False,dict(cargo_fwd=135,cargo_aft=158,cargo_bulk=152)[name])
        if NEW:series.hold(name,a,b,lo,hi,f)
        return
    # Slide up under the crown. Two stages: pull inwards, then roll overhead.
    key=name+'_'+tag
    post=key+'_track'
    h=bd.ring((a+b)/2)
    center=P((a+b)/2,0,(h[1]+h[2])/2)
    joint(post,center,(1,0,0),f*rad(48),'cabin_doors','fuselage',motion=[(0,0),(.204,0),(1,1)])
    # Give the parent pivot a physical roller.
    rod('Roller',center+Vector((-.091,2.314*f,.29)),center+Vector((.091,2.314*f,.29)),.033,'trim','fuselage',post)
    slide(key,'cabin_doors','fuselage',(0,-f*.226,0),post,[(0,0),(.184,1),(1,1)])
    def side(x,z,o):return bd.wall(x,z,f,o)
    for s in (a,b):
        strip('Entry jamb',[[side(s,z,0),side(s,z,-.071),P(s,f*.56,z)] for z in span(lo,hi,28)],'steel','fuselage')
    strip('Step',[[side(s,lo,0),P(s,f*.56,lo),P(s,f*.56,hi)] for s in span(a,b,12)],'sand','fuselage')
    strip('Sill top',[[side(s,hi,0),side(s,hi,-.065)] for s in span(a,b,12)],'trim','fuselage')
    for j in (0,1):
        strip('Entry seal' if not j else 'Entry skin',[[side(s,z,m)
            for m,g in [(.006*j,1),(-.041+j*.034,-1)] for z in span(lo+.016+j*.017,hi-.023-j*.013,32)[::g]]
            for s in span(a+.017+j*.017,b-.017-j*.017,14)],'white' if j else 'trim','fuselage',key,True,True)
    x=(a+b)/2
    pane('Porthole',side,[(x-.102,lo+1.073),(x+.102,lo+1.073),(x+.102,lo+1.299),(x-.102,lo+1.299)],
         'fuselage',key,radius=.482)
    if NEW:
        for u in (-.105,.105):
            rod('Handle post',side(x+u,lo+.797,.005),side(x+u,lo+.797,.057),.015,'trim','fuselage',key)
        tube('Pull handle',[side(x+u,lo+.797,.058) for u in span(-.123,.123,4)],.018,'steel','fuselage',key)
    else:
        rod('Pull handle',side(x-.121,lo+.797,.024),side(x+.121,lo+.797,.024),.027,'steel','fuselage',key)

def fuselage():
    belly=fairing([(M-9.576,1.383,3.65,.279),(M-7.681,2.372,3.66,1.205),
       (M-4.735,3.104,3.618,1.648-DZ),(M-2.013,3.408,3.63,1.724-DZ),
       (M+1.971,3.429,3.649,1.741-DZ),(M+3.969,2.973,3.642,1.452-DZ),
       (M+5.279,1.721,3.539,.793)])
    if not SHORT:panels.open_wheel_bay(belly,CENTER[0],MAIN[0]+.04,CENTER[2],5.331)
    barrel=skin.Barrel(.216) if NEW else None
    for f,tag in air.SIDES:
        entries=[5.08,14.66,29.01 if MD else 26.47,47.32 if MD else 41.66]
        cuts=[('entry'+str(i),x-.406,x+.406,z+DZ,z+DZ+1.931)
              for i,(x,z) in enumerate(zip(entries,[4.832,4.802,4.75,4.799]))]
        if NEW:
            # ACAP §2.4, 32 in forward, 42 in at the other three doors.
            cuts=[(nm,a-.127*i,b+.127*i,lo,lo+1.93)
                  for i,(nm,a,b,lo,hi) in zip((0,1,1,1),cuts)]
        if f<0:
            x=43.90 if MD else 39.93
            cuts+=[('cargo_fwd',16.71,19.35,2.791+DZ,4.471+DZ),
                   ('cargo_aft',x-.89,x+.89,2.701+DZ,4.381+DZ)]
        else:
            x=48.92 if MD else 43.27
            cuts+=[('cargo_bulk',x-.38,x+.38,3.28+DZ,4.194+DZ)]
        bays=[(*NOSE,5.052),(*MAIN[:2],0,5.21)]
        if not SHORT:bays.insert(1,(CENTER[0],MAIN[0],0,5.167))
        pressure(f,tag,END,cuts,bays,door=door,barrel=barrel)
        if NEW:
            series.livery(f,tag,cuts,PW,END)
            if -f in barrel.halves:
                d.BY_NAME['Pressure shell'].data.materials[0]=d.M['white' if PW else 'alloyskin']
            continue
        air.windows(f,(6.07+DZ,.765,[(1.974,2.686),(2.76,3.285),(3.635,3.794)]))
        # Fourth pane at the aft edge of the Douglas flight deck.
        pane('Rear side glass',lambda s,z,o:bd.wall(s,z+DZ,f,o),[(3.719,5.842),(4.172,5.759),
              (4.084,6.714),(3.865,6.823)],'cockpit',radius=.112)
        pitot(f,1.742,5.031+DZ)
        for x,y,n in zip(entries,entries[1:],[15,23 if MD else 18,29 if MD else 24]):
            row(x+.945,y-.938,n,5.879+DZ,f,.147,.209)
        for j,col in enumerate(['blue','gold']):
            patch('Tail ribbon',lambda x,t,o:bd.section(x,2.372-.174*(x-END+10.5)+t,f,o),
                   END-9.113,END-1.189,.322*j,.302+.104*j,col,'fuselage',off=.022,ns=58,nt=7)

class Wing:
    extra_stations=[2.925,3.156,3.241]
    stroke=(-.944,0,-.079)
    def geometry(self):
        le=lambda y:M-11.16+.791*y
        te=lambda y:M+3.303+.14*y+.316*max(0,y-9.716)
        h=lambda y:3.92+DZ+.0627*y
        tc=lambda y:.132-.00163*y
        self.spans=[(3.657,6.181),(6.292,9.597),(11.516,13.356),(13.451,15.28),(15.343,17.212),(17.317,19.38)]
        tip=25.253 if MD else 23.105 if SHORT else 24.624
        q=span(8.769,tip-.277,6)
        slats=[(3.721,5.334),(5.397,7.542)]+[(a+.026,b-.026) for a,b in zip(q,q[1:])]
        flaps=[(3.746,9.576,.843,(6.878,9.108)),(11.506,19.476,.781,(12.352,15.753,18.504))]
        return le,te,h,tc,3.609,9.716,tip,None,slats,flaps,[(9.76,11.353),(19.664,tip-.256)]
    def cut(self,ob):
        for v in ob.data.vertices:
            y=abs(v.co.y)
            if y<4.012:v.co.z=min(v.co.z,4.632+DZ+.527*max(0,y-3.161))
        panels.open_wheel_bay(ob,*MAIN,kit.crown+.058)
        panels.open_wheel_bay(ob,*MAIN[:2],3.29,kit.roof_h)
    def finish(self,w,f,tag):
        if NEW:
            tip=23.105 if SHORT else 24.624
            rounded(w,f,tip,S,.571,.394)
            skin.wing_lines(w,tip-.05,[6.19,9.655,11.435,15.314,19.53,tip-.105],root=3.68)
        elif not MD:rounded(w,f,24.624,S,.571,.394)
        else:
            x=w.le(25.253)
            z=w.height(25.253)
            # Upper and lower fins are different profiles.
            for sign,up,run in ((1,1.9342,2.172),(-1,.9369,.331)):
                rows=[]
                for t in span(0,1,23):
                    y=25.247+(.708 if sign==1 else .538)*(.346*sin(t*pi/2)+.654*t)
                    s=x+run*t-(.347 if sign<0 else 0)
                    ch=(w.te(25.253)-x)*(1-(.77 if sign>0 else .598)*t)
                    rows.append([P(s+r*ch,f*(y+m*max(.002,d.naca(r,.09)*ch)),z+up*t*sign)
                        for m in (1,-1) for r in span(0,1,29)[::m]])
                strip('Upper winglet' if sign>0 else 'Lower winglet',rows,'navy','wingtip',None,True,True)
            oval('Position lamp',P(x+.415,25.289*f,z),(.22,.096,.069),'red' if f>0 else 'green','wingtip')
        for y in [9.679,11.432,19.539]:
            w.solid('Junction',[y-.028,y+.028],.701,.749,'white','wing')

def engine(f,tag):
    if NEW:return series.trijet(f,tag,PW,E,T,HEIGHT,L)
    wing=bool(f)
    r=1.18 if MD else 1.098
    outer=1.479 if MD else 1.426
    z=(2.537 if MD else 2.338) if wing else HEIGHT+.554
    y=8.18
    x=E if wing else T
    loc,rev,shell=front(P(x,y*f,z),tag,38,r,r+.116,outer,outer-.008,1.652,'white',True,0 if f else 38)
    if wing:
        foil('CF6 pylon',[(loc(1.924,0,1.18),2.293),(loc(2.56,0,1.72),3.11),
            (loc(3.493,0,2.217),3.433),(loc(5.299,0,2.436),2.996)],
             (-1,0,0),(0,1,0),'white','engine',tc=.119)
        rev('Free turbine',[(1.684,.752),(2.638,.894),(3.743,.913),(4.691,.713),
            (4.729,.639),(4.686,.58),(4.458,.413)],'trim')
        rev('Core exhaust',[(4.398,.529),(4.818,.47),(5.852,.073),(5.884,.035)],'graphite')
        sleeve=[(1.671,outer-.013),(2.49,outer-.036),(3.106,outer-.088),(3.575,outer-.147)]
        rev('Fan barrel',[(1.682,r+.077),(2.481,r+.058),(3.494,r-.083),(3.505,r-.138)],'bay')
        shell('Fan spine',sleeve,-16,16,'white')
        slide('sleeve_'+tag,'reverse','engine',(-.61,0,0))
        shell('Reversing sleeve',sleeve,16.33,343.67,'white','sleeve_'+tag,76)
        for u in span(1.697,2.229,16):
            rev('Stationary vanes',[(u,r+.076),(u+.014,r+.118)],'steel')
    else:
        # Straight-through fin-mounted core with fixed front and rear saddles.
        end=L-T
        rear=end-3.406
        def ring(x,r):return [loc(x,r*cos(a),r*sin(a)-.049*x) for a in span(0,tau,88)[:-1]]
        strip('Tail engine case',[ring(s,w) for s,w in [(1.673,outer-.002),(2.48,1.521),
            (4.947,1.562),(rear-2.61,1.499),(rear,1.397),(rear+.885,1.18),
            (end-.659,.845),(end,.65),(end,.611),(end-.683,.52),(end-.812,.014)]],
            'white','engine',None,True)
        for s in span(rear-1.788,rear-.157,18):
            strip('Tail cascade',[ring(s,1.571),ring(s+.041,1.571)],'steel','engine',None,True)
        key='sleeve_C'
        slide(key,'reverse','engine',(-.596,0,-.029))
        for sign in (1,-1):
            rows=[]
            for s in span(rear-1.903,rear+.097,12):
                rows.append([loc(s,sign*r0*sin(a),r0*cos(a)-.049*s)
                    for r0,g in [(1.601,1),(1.582,-1)] for a in span(.516,pi-.516,44)[::g]])
            strip('Tail reverse sleeve',rows,'white','engine',key,True,True)

def empennage():
    u=58.03 if MD else 51.38
    v=60.18 if MD else 53.912
    base=10.226
    t=lambda z:(z-base)/(TOP-base)
    fin=d.Surface(lambda z:T+2.655+(u-T-2.655)*t(z),lambda z:T+9.048+(v-T-9.048)*t(z),
            lambda z:0,lambda z:.124-.037*t(z),d.UP,(0,1,0))
    if NEW:series.fin_cap(fin,PW,TOP,base)
    else:fin.solid('Tail fin',span(base,TOP,19),0,.619,'blue','vstab',nf=19)
    seam=.637 if NEW else .62
    fin.solid('Tail shoe',[base,11.505],seam,1,'blue' if PW else 'white','vstab')
    fin.solid('Tail cap',[TOP-.146,TOP],seam,1,'blue','vstab')
    ranges=((11.566,14.444),(14.478,TOP-.225)) if NEW else ((11.693,14.41),(14.511,TOP-.314))
    for j,(a,b) in enumerate(ranges):
        if NEW:series.rudder(fin,j,a,b,PW)
        else:fin.hinged('rudder_'+str(j),a,b,.665,rad(24),'rudder','vstab','control',(0,1,0))
    # The lower fillet terminates inside the duct wall. In particular
    # it must not cut across the spinner in an axial view.
    if NEW:
        foil('Base fin',[(P(T+3.446,0,7.153),7.151),(P(T+3.36,0,7.824),7.673),
          (P(T+3.544,0,8.212),7.843),(P(T+3.673,0,8.738),7.784)],(-1,0,0),(0,1,0),
          'white','vstab',tc=.138)
    else:
        foil('Base fin',[(P(T+3.446,0,7.333),7.151),(P(T+3.205,0,8.516),7.785),
          (P(T+3.083,0,9.995),7.941),(P(T+3.835,0,10.854),6.491)],(-1,0,0),(0,1,0),
          'white','vstab',tc=.141)
    for f,tag in air.SIDES:
        tip=9.015 if MD else 10.845
        x=END-(9.987 if MD else 10.754)
        y=END-(1.67 if MD else 1.212)
        off=lambda a:a/tip
        stab=d.Surface(lambda a:x+(.723 if MD else .689)*a,lambda a:y+.231*a,
            lambda a:5.852+DZ+.181*a,lambda a:.119-.031*off(a),(0,1,0),d.UP,f)
        key='trim_'+tag
        joint(key,stab.point(.621,.313),(0,1,0),rad(4.02),'trim','hstab')
        edge=.666 if NEW else .637
        stab.solid('Horizontal stabilizer '+tag,span(.384,tip,18) if NEW else [.384,tip],0,edge,'white','hstab',key,nf=28 if NEW else 24)
        stab.solid('Stabilizer root sleeve',[.421,1.888],edge+.001,1,'white','hstab',key)
        if NEW:
            series.elevators(stab,tag,tip,key)
        else:stab.hinged('elevator_'+tag,2.04,tip-.073,.689,rad(22),'elevators','hstab','control',d.DOWN,parent=key)
        stab.solid('Closure',[tip-.039,tip],edge+.001,1,'white','hstab',key)

def build():
    with setup(L,HULL,NOSE,MAIN,N,M,10.67,R,.508,3.41+DZ,kit.roof_h):
        if NEW:series.setup_finish(PW)
        fuselage()
        gear(kit,.151)
        for f,tag in air.SIDES:
            d.RIG['nose_door_fwd_'+tag]['angle']=rad(-f*92)
        if not SHORT:centre()
        if NEW:series.gear_dress(M,N,kit,PW)
        empennage()
        engine(0,'C')
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            engine(f,tag)
        anchors=dict(windshield=P(2.6,1.58,6.566),cockpit=P(3.597,2.22,6.181),fuselage=P(9.422,3,5.49),
            wing=P(M+.777,13.986,5.141),wingtip=P(M+10.197,S-.148,5.435),gear=P(M,5.335,R),
            hstab=P(END-2.83,6.703,7.21),vstab=P(T+7.72,0,14.817),engine=P(E+.671,8.18,3.387))
        if NEW:anchors['wingtip']=P(M+(8.85 if SHORT else 10.197),S-.148,5.41)
    name={ 'dc1010':'DC-10-10 / CF6-6D','dc1040':'DC-10-40 / JT9D-20',
        'dc10':'DC-10-30 / CF6-50','md11':'MD-11 / CF6-80C2D1F'}[ID]
    save(ID,name,anchors,3,6.44,R,kit.tilt,revision=526 if NEW else 1,
         extra=dict(cargo_bulk=('後段散裝貨艙門','Aft bulk cargo','後部バルク貨物扉'),
          cargo_aft=('中段貨艙門','Center cargo door','中央貨物扉'),cabin_doors=('內滑式客艙門','Upward sliding doors','上方スライド式客室扉')))
    if NEW:
        path=d.ROOT/'models'/f'{ID}.json'
        model=json.loads(path.read_bytes())
        skin.clear_collapsed_triangles(model)
        path.write_bytes(json.dumps(model,separators=(',',':')).encode())

if __name__=='__main__':build()
