"""Passenger quads. Airbus Aircraft Characteristics 2-2-0, December 2025.
Longitudinal stations are in metres from the nose. Maintenance details and
body-truck link motion are illustrative, not factory shop drawings."""
import sys, math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from classic_transport import *
from build_a333 import access
import airliner_detail as detail

ID=sys.argv[-1]
BIG=ID=='a380'
LONG=ID in ('a345','a346')
# Airbus AC 2-2-0. Plan lengths include the horizontal tail tip.
# -200/-500 have four entry pairs and different wing/fuselage stations.
SHIFT={'a342':-2.14,'a345':-5.30}.get(ID,0)
L,B,H,N,M,CL,track,ins,outs,fan,eyes,entries,freight={
 'a342':(59.42,60.30,16.90,6.67,29.91,30.91,10.68,(20.25,9.37,2.42),(26.83,19.27,3.53),
         ('CFM56-5C',1.836,1.067,36),5.77,[5.86,15.55,34.13,46.66],(8.18,38.73,42.46)),
 'a345':(67.93,63.45,17.38,6.58,34.16,34.91,10.68,(22.02,9.37,2.66),(28.66,19.27,3.68),
         ('Trent 500',2.474,1.285,26),5.77,[5.86,18.1,39.22,55.11],(8.18,45.05,48.81)),
 'a343':(63.69,60.30,16.85,6.67,32.05,33.04,10.68,(22.39,9.37,2.42),(28.96,19.27,3.53),
         ('CFM56-5C',1.836,1.067,36),5.77,[5.86,17.69,36.27,50.93],(8.18,43,46.73)),
 'a346':(75.36,63.45,17.22,6.58,39.46,40.21,10.68,(27.32,9.37,2.66),(33.95,19.27,3.68),
         ('Trent 500',2.474,1.285,26),5.77,[5.86,21.04,34.70,45.68,62.54],(8.18,52.48,56.24)),
 'a380':(72.73,79.75,24.09,4.97,33.58,36.85,12.46,(22.23,14.80,3.28),(29.94,25.70,4.27),
         ('Trent 900',2.9464,1.477,24),7.32,[6.51,16.70,29.01,42.50,54.22],(9.19,46.0,50.15))
}[ID]
R=.70 if BIG else .685
if BIG:
    hull=[(0,.031,5.46,.063),(.11,.58,5.52,.484),(.55,1.248,5.65,1.021),
        (1.51,1.919,5.86,1.724),(2.68,2.476,6.02,2.38),(4.45,3.02,6.208,3.16),
        (6.28,3.426,6.26,3.869),(9.2,3.57,6.245,4.192),(12,3.57,6.245,4.205),
        (46.08,3.57,6.245,4.205),(51.29,3.52,6.448,3.99),(55.14,3.3,6.89,3.46),
        (59.2,2.956,7.36,2.97),(63.07,2.202,8.175,2.167),(66.24,1.42,8.885,1.477),
        (69.28,.59,9.345,.721),(70.4,.411,9.53,.448)]
else:
    hull=[(x+(10.69 if LONG and x>20 else 0),r,z,h) for x,r,z,h in air.a330_geometry(False)['HULL']]
    if SHIFT:
        hull=[(x+(L-(75.36 if LONG else 63.69)) if x>20 else x,r,z,h)for x,r,z,h in hull]
    if LONG:hull[-1]=(L-1.90,.356,7.43,.364)

class Kit(QuadTruck):
    split_cheeks=BIG
    reach=.834 if BIG else .953
    tilt=11 if BIG else 14
    bar_scale=1.42
    main_pair=(.655,.487)
    nose_pair=(.367,.399)
    nose_hinge=3.41
    split=.758
    partition=(1.17,3.157,track/2-.224)
    outer=track/2+.762
    center_width=0 if BIG else 1.055
    base=1.815 if BIG else 1.96
    crown=4.651
    roof_h=5.28 if BIG else 5.027
    slope=.365
kit=Kit()
nose=(1.82 if BIG else 2.83,N+.79,.894 if BIG else .744)
main=(M-1.841,M+(1.583 if BIG else 1.716),kit.outer)
bodybay=(35.325,40.24,3.085) if BIG else (M-2.46,M+2.38,kit.center_width)
roof=5.33 if BIG else 5.027

def cabin():
    belly=fairing([(M+x,r*(1.26 if BIG else 1),kit.base+z,y) for x,r,z,y in
        [(-13,1.38,1.91,.19),(-9,2.97,1.66,1.166),(-4,3.4,1.414,1.41),
         (2.8,3.51,1.45,1.46),(5.93,3.18,1.58,1.28),(9,1.47,1.93,.27)]])
    panels.open_wheel_bay(belly,*bodybay,roof)
    for f,tag in air.SIDES:
        cuts=[]
        decks=[(entries,5.61 if BIG else 4.811)]
        if BIG:decks.append(([21.2,40.58,49.08],8.143))
        for j,(doors,z) in enumerate(decks):
            for i,x in enumerate(doors):
                w=.481 if j else .536
                cuts.append((f'entry{j}_{i}',x-w,x+w,z,z+(1.844 if j else 1.996)))
            for i,(a,b) in enumerate(zip(doors,doors[1:])):
                if SHIFT:
                    # Constant frame pitch in each barrel bay. Leave both exit surrounds clear.
                    n=1+int((b-a-2.24)/.5334)
                    for r in range(n):
                        window((a+b)/2+(r-(n-1)/2)*.5334,z+1.128,f,.143,.201)
                else:
                    for x in span(a+1.12,b-1.12,round((b-a-2.24)/.615)):
                        window(x,z+1.168,f,.151,.209)
            if j:
                for x in span(9.9,19.94,16):window(x,z+1.168,f,.15,.211)
        if f<0:
            for i,(name,a) in enumerate(zip(('cargo_fwd','cargo_aft','lower_hold'),freight)):
                z=(3.112 if BIG else 2.835)+(.32 if i==2 else .164 if BIG and i==1 else 0)
                cuts.append((name,a,a+(1.23 if i==2 else 2.71),z,z+(1.22 if i==2 else 1.707)))
        pressure(f,tag,hull[-1][0],cuts,[(*nose,5.27),(*main[:2],0,roof),(*bodybay[:2],0,roof)],door=access)
        air.windows(f,(eyes,.888,[(3.06,3.87),(4.53,4.766),(5.73,5.56)]) if BIG else
                    (eyes,.784,[(2.54,3.148),(3.69,3.995),(4.678,4.45)]))
        pitot(f,1.584 if BIG else 1.6,5.359 if BIG else 4.357)
        for s in (L-13,L-12):
            patch('Tail ribbon',lambda x,t,h:bd.section(x,2.15-.19*(x-s)+t,f,h),s,s+7.1,
                  .01,.31 if s==L-13 else .092,'blue' if s==L-13 else 'gold','fuselage',off=.024,ns=66,nt=6)
    d.revolve('APU',P(hull[-1][0]-.1,0,hull[-1][2]),[(0,.272),(.225,.239),(.239,.211),(.1,.203)],'steel','fuselage')

class Wing:
    stroke=(-1.079,0,-.121) if BIG else (-.882,0,-.092)
    def geometry(self):
        root,kink,tip,stop=(4.43,14.8,39.41,27.44) if BIG else (3.51,9.37,30.58 if LONG else 29,21.35 if LONG else 20.6)
        start=(17.67 if BIG else 24.96 if LONG else 19.24)+SHIFT
        le=lambda y:start+(.737 if BIG else .632)*y
        te=lambda y:M+(3.20+.081*y+.515*max(0,y-kink) if BIG else 2.47+.062*y+.32*max(0,y-kink))
        h=lambda y:(5.127+.092*y if BIG else 4.48+.089*y)
        outer=outs[1]
        def split(a,b,n):
            t=span(a,b,n)
            return [(x+.05,y-.05) for x,y in zip(t,t[1:])]
        self.spans=split(root+.13,kink,3 if BIG else 2)+split(kink,stop,5 if BIG else 4)
        slats=split(root+.24,kink-.79,2)+split(kink+.79,outer-.74,3)+split(outer+.74,tip,3 if BIG else 2)
        flaps=[(root,kink-.05,.902,[7.84,11.8] if BIG else [7.45]),
               (kink+.05,stop,.822,[16.39,20.37,23.79,26.55] if BIG else [10.89,14.2,17.64])]
        ail=split(stop+.09,tip-.055,3 if BIG else 2)
        return le,te,h,lambda y:.132-.00139*y,root,kink,tip,None,slats,flaps,ail
    def cut(self,ob):
        panels.open_wheel_bay(ob,*main,4.659)
        panels.open_wheel_bay(ob,*main[:2],2.78,roof)
        panels.open_wheel_bay(ob,*bodybay,roof)
    def finish(self,w,f,tag):
        tip=self.geometry()[6]
        for sg in ((1,-1) if BIG else (1,)):
            rows=[]
            for t in span(0,1,27):
                y=tip+(B/2-tip)*t
                s=w.le(tip)+t*(1.92 if BIG else 1.86)
                chord=(w.te(tip)-w.le(tip))*(1-.723*t)
                rise=sg*(2.02 if sg>0 else 1.06)*t**(1.06 if BIG else 1.58)
                rows.append([P(s+chord*x,f*(y+u*min(B/2-y,d.naca(x,.092)*chord*t)),
                             w.height(tip)+rise+u*d.naca(x,.092)*chord*(1-.96*t))
                             for u in [1,-1] for x in span(0,1,20)[::u]])
            strip('Wingtip fence' if BIG else 'Winglet',rows,'blue','wingtip',None,True,True)
        if BIG:
            for i in (0,1):
                k='slat_'+tag+'_'+str(i)
                d.RIG[k]['angle']*=.63
                for ob in d.OBJECTS:
                    if ob.get('joint')==k and 'slide' in ob:ob['slide']=(.124,0,-.047)

def power(f,tag):
    for i,(s,y,z) in enumerate((ins,outs)):
        pos=P(s,f*y,z)
        model,diam,depth,n=fan
        top=Wing().geometry()[2](y)
        rad0=diam/1.8542
        pylon=[(.84*depth,z+rad0*1.14),(1.75*depth,z+rad0*1.31),
               (Wing().geometry()[0](y)-s+2.94,top+.06),
               (Wing().geometry()[0](y)-s+2.16,top-.43),(3.09*depth,z+rad0)]
        jets.engine(f,installation=(pos,model,diam,depth,n,pylon),suffix=str(i+1),reverse=not (BIG and i))
        detail.plumbing(pos,depth,rad0)

def body_leg(side):
    # Articulated stay retracts forward, with parallel truck levelling.
    # The A380 aft axle steers separately. Body bay shape is an approximation.
    tag='body_'+('L' if side>0 else 'R') if side else 'center'
    g='gear_'+tag
    r=.67 if BIG or LONG else .63
    y=side*1.974
    p=P(CL,y,r)
    pivot=P(CL+(1.52 if BIG else .066),y,4.11 if BIG else 3.89)
    delta=pivot-p
    angle=rad(6 if BIG else 67)
    joint(g,pivot,(0,1,0),-angle,'gear','gear',motion=d.GEAR_TRAVEL)
    if BIG:
        d.RIG[g]['travel']=(-1.06,0,0)
        d.RIG[g]['motion']=[(0,0),(.14,0),(.309,1),(1,1)]
    pl='shrink_'+tag
    stroke=Vector((-.026,0,2.941)) if BIG else .55*delta
    timing=[(0,0),(.15,0),(.44,.66),(.8,1),(1,1)]
    slide(pl,'gear','gear',tuple(stroke),g,timing)
    if BIG:
        # The offset trunnion carries the stay, not the barrel. Keep each
        # sliding stage coaxial with the piston and clear of the aft axle.
        def at(h):return p+stroke*((h-r)/stroke.z)
        for i,(low,high,radius) in enumerate(((3.96,5.00,.177),(2.92,4.03,.154),
                                              (1.84,3.00,.133),(.788,1.93,.108))):
            parent=(g,'sleeve1_'+tag,'sleeve2_'+tag,pl)[i]
            if i in (1,2):
                slide(parent,'gear','gear',tuple(stroke*(i/3)),g,timing)
            if i==3:
                rod('Body piston',at(low),at(high),radius,'steel','gear',parent)
                continue
            # Open bores and annular seals. A capped cylinder across the
            # bore intersects the next stage on every compression stroke.
            def bush(name,h0,h1,outer,inner,mat):
                steps=32
                circles=[(outer,h0),(outer,h1),(inner,h1),(inner,h0)]
                verts=[at(h)+Vector((r*cos(tau*n/steps),r*sin(tau*n/steps),0))
                       for r,h in circles for n in range(steps)]
                def ix(r,n):return (r%4)*steps+n%steps
                faces=[(ix(j,n),ix(j,n+1),ix(j+1,n+1),ix(j+1,n))
                       for j in range(4) for n in range(steps)]
                d.mesh(name,verts,faces,mat,'gear',parent)
            bush('Body oleo',low+.05,high,radius,radius-.007,'trim')
            bush('Body collar',low,low+.05,radius+.008,radius-.007,'steel')
            if i==0:
                for u in (-1,1):
                    off=Vector((.184,.062*u,0))
                    rod('Hydraulic line',at(low+.055)+off,at(high-.05)+off,.012,'steel','gear',parent)
        for u in (-1,1):
            rod('Drag strut',pivot+Vector((0,.21*u,0)),at(4.24)+Vector((0,.222*u,0)),.053,'steel','gear',g)
    else:
        # A340 centre leg: keep a continuous load path as the leg shortens.
        # Retract four nested stages before the four-wheel beam tips up.
        axis=delta.normalized()
        Y=Vector((0,1,0))
        X=Y.cross(axis)
        def ring(name,low,high,r,mat,key):
            rows=[]
            for h,rr in ((low,r),(high,r),(high,r-.009),(low,r-.009),(low,r)):
                rows.append([p+h*delta+rr*(X*cos(a)+Y*sin(a)) for a in span(0,tau,32)[:-1]])
            strip(name,rows,mat,'gear',key,True)
        for i in range(4):
            parent=g
            if i:
                parent='nested_center_'+str(i)
                slide(parent,'gear','gear',tuple(stroke*(i/4)),g,timing)
            lo=.829-i*.189
            radius=.192-i*.022
            ring('Body collar',lo,lo+.016,radius+.006,'steel',parent)
            ring('Body oleo',lo+.016,lo+.204,radius,'trim',parent)
        rod('Body piston',p,p+.28*delta,.105,'steel','gear',pl)
        for u in (-1,1):
            rod('Drag strut',pivot+Vector((.53,.203*u,-.01)),p+.897*delta+.232*u*Y,.053,'steel','gear',g)
            tube('Hydraulic line',[p+t*delta+.205*X+.041*u*Y for t in (.85,.92,1)],.016,'steel','gear',g)
    link='level_'+tag
    joint(link,p,(0,1,0),angle,'gear','gear',parent=pl,motion=d.GEAR_TRAVEL)
    if BIG:d.RIG[link]['motion']=d.RIG[g]['motion']
    offsets=[1.424,0,-1.448] if BIG else [.845,-.845] if LONG else [0]
    if LONG:
        # The rear of the beam sweeps past the sliding barrel when level.
        # Twin side cheeks provide a through slot for the stowed leg.
        for u in (-1,1):
            rod('Bogie cheek',p+Vector((offsets[0],u*.239,0)),
                p+Vector((offsets[-1],u*.239,0)),.055,'trim','gear',link,24)
        rod('Truck trunnion',p+Vector((0,-.251,0)),p+Vector((0,.251,0)),.109,'steel','gear',link)
    elif len(offsets)>1:
        rod('Bogie beam',p+Vector((offsets[0],0,0)),p+Vector((offsets[-1],0,0)),.163,'trim','gear',link)
    gap=.59 if LONG else .551 if BIG else .485
    for i,dx in enumerate(offsets):
        parent=link
        axle=p+Vector((dx,0,0))
        if BIG and i==2:
            parent='steer_'+tag
            joint(parent,axle,d.UP,-rad(5),'steer','gear',parent=link)
        key='wheel_'+tag+('_'+str(i) if len(offsets)>1 else '')
        joint(key,axle,(0,1,0),tau,'wheels','gear',parent=parent)
        rod('Body axle',axle-Vector((0,gap,0)),axle+Vector((0,gap,0)),.103,'trim','gear',parent)
        for u in (-1,1):
            d.wheel(tag,axle+Vector((0,gap*u,0)),key,r,.438)
            rod('Brake stack',axle+Vector((0,u*(.212 if BIG else .308 if LONG else .182),0)),axle+Vector((0,u*(gap-.2),0)),.218,'steel','gear',parent)

def belly_bay():
    a,b,w=bodybay
    for f,tag in air.SIDES:
        if BIG or f==1:body_leg(f if BIG else 0)
        def low(x,y):return kit.base+.018*y*y
        strip('Bay roof',[[P(x,f*y,roof) for x in (a,b)] for y in (0,w)],'bay','gear')
        for x in [a,b]:
            strip('Bay end',[[P(x,f*y,z) for z in (low(x,y),roof)] for y in span(0,w,20)],'trim','gear')
        if BIG:
            strip('BLG keel',[[P(x,f*y,low(x,y)) for y in span(0,1.022,20)] for x in [a,b]],'white','gear')
        for i,(s,t) in enumerate([(a+.02,CL-(1.041 if LONG else .855)),(CL-(1.019 if LONG else .833),b-.02)]):
            k='body_door_'+tag+str(i)
            if BIG:
                panels.bay_panel(k+'_in',s,t,1.05,2.005,f,low,f*91)
                hinge_offset(k+'_in',-.042)
            panels.bay_panel(k,s,t,2.027 if BIG else .012,w-.022,f,low,-f*91,hinge_outside=True)
            hinge_offset(k,-.072)
            if not i and not BIG and not LONG:d.RIG[k]['motion']=[(0,0),(.14,1),(.83,1),(1,0)]

def build():
    with setup(L,hull,nose,main,N,M,track,R, .50 if BIG else .46,3.64 if BIG else 3.55,roof):
        d.wheel=detail.wheel
        cabin()
        for f,tag in air.SIDES:
            air.wing(f,tag,Wing())
            power(f,tag)
        gear(kit,.155)
        belly_bay()
        # Gear() has already adjusted the forward hinge offsets.
        detail.hardware(nose=False)
        if BIG:
            d.RIG['gear_nose']['travel']=(-.622,0,.331)

        for f,tag in air.SIDES:
            d.RIG['nose_door_fwd_'+tag]['travel']=(.011,0,-.05) if BIG else (0,0,-.04)
            if not BIG:d.RIG['bay_flank_'+tag]['angle']=-f*rad(32)
            if LONG or BIG:
                for i in [1,2]:
                    for s in [-1,1]:
                        d.RIG[f'cowl_{tag}{i}_{s}']['angle']=s*rad(36)
            if BIG:
                d.RIG['main_door_inner_'+tag].update(angle=f*.76,travel=(.44,f*.08,-.32))
        for ob in d.OBJECTS:
            if not BIG and ob.name.startswith('Cheek'):
                for v in ob.data.vertices:
                    v.co.y+=.156*(1 if v.co.y>0 else -1)
                    if abs(v.co.x-bd.X(M))<.8:
                        v.co.x+=math.copysign(.048*max(0,min(1,(abs(v.co.y)-4.7)/.55)),v.co.x-bd.X(M))
            if BIG and ob.name.startswith('main_door_inner_'):
                # The hinge end needs a short relief as the door moves
                # forward. Return the fixed edge above the retracted skin.
                for v in ob.data.vertices:
                    t=max(0,min(1,(v.co.x-4.10)/.51))
                    v.co.x-=t*.056
            if ob.name.startswith('Wing torsion'):
                for v in ob.data.vertices:
                    dy=abs(v.co.y)
                    limit=(5.102 if BIG else 4.414)+max(0,dy-(4.49 if BIG else 3.57))*.65
                    v.co.z=min(v.co.z,limit)
            if ob.name.startswith(('Wheel bay shoulder','Wheel bay shoulder jamb')):
                for v in ob.data.vertices:
                    if not BIG and 3.4<abs(v.co.y)<5.8:v.co.z=min(4.302,v.co.z)
        if BIG:
            tail((10.071,H,51.41,64.52,68.03,L),(57.13,65.6,66.83,70.55,15.185,.106,9.16,3.62),foot=.343)
        else:
            tail((7.84,H,L-15.8,L-6.8,L-5.75,L-2.14),(L-12.09,L-6.27,L-2.37,L,11.295 if LONG else 9.7,.112,6.83,2.74),foot=.395)
        anchors=dict(cockpit=P(4.448,2.455,eyes+.38),windshield=P(2.855,.67,eyes+.352),
            fuselage=P(12,2.89,6),gear=P(M,track/2,.74),engine=P(ins[0]+.9,ins[1],ins[2]),
            wing=P(M+.88,15.38,5.96),wingtip=P(L*.652,B/2-.11,8.44),
            vstab=P(L-7.15,0,H*.745),hstab=P(L-5,7.35,9 if BIG else 7.71))
    save(ID,{'a342':'Airbus A340-200','a345':'Airbus A340-500','a343':'Airbus A340-300','a346':'Airbus A340-600','a380':'Airbus A380-800'}[ID]+' / '+fan[0],
        anchors,4,6.76,R,kit.tilt,revision=2 if ID=='a343' else 1,
        rigidBatches=True,
        extra={'reverse':('翻門式反推','Pivoting reverser doors','反転ドア式逆噴射')} if ID in ('a342','a343') else None)
if __name__=='__main__':
    build()
    if SHIFT:
        from export_blender_glb import export
        export()
