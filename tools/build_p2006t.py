"""Tecnam P2006T NG, metric station lofts. EASA.A.185 §B, I-EASC walkaround.
X forward, starboard negative Y. Windshield, door and gear openings use the
actual edges of the hull. Numbers in metres unless marked as degrees.
"""
from functools import lru_cache
from airframe_parts import *
from transport_parts import braked_wheel,animate

L,B,H=8.7,11.4,2.85
SIDES=((1,'L'),(-1,'R'))
def X(s):return L/2-s
def P(s,y,z):return Vector((X(s),y,z))
def ease(a,b,n):return [a+(b-a)*(.5-.5*cos(x)) for x in span(0,pi,n)]
def sp(t,g):return math.copysign(abs(t)**g,t)
F,M=.88,3.78
N0,N1,NW=.19,1.151,.15
M0,M1=3.509,4.051
END=8.418
S=[(0,.009,.699,.721),(.033,.091,.638,.785),(.168,.231,.581,.866),
   (.467,.322,.541,1.001),(.966,.422,.503,1.212),(1.366,.485,.479,1.372),
   (1.796,.534,.461,1.548),(2.205,.564,.45,1.737),(2.673,.593,.45,1.843),
   (3.362,.6,.45,1.875),(3.905,.58,.45,1.854),(4.257,.554,.453,1.811),
   (4.736,.505,.475,1.711),(5.245,.424,.508,1.617),(6.159,.332,.607,1.501),
   (6.939,.251,.718,1.443),(7.528,.19,.848,1.403),(8.151,.117,1.02,1.337),
   (8.343,.073,1.09,1.259),(END,.02,1.164,1.209)]
@lru_cache(None)
def ring(s):
    w,b,t=c.profile(S,s)
    g=max(0,min(1,(s-.088)/.102,(1.506-s)/.355))
    p=2.16+1.33*min(1,max(0,s/1.462),max(0,(6.11-s)/1.82))
    return w,b+g*(.551-.061*(s-N0)-b),t,p
def width(s,z):
    w,b,t,p=ring(s)
    return w*max(0,1-abs((2*z-t-b)/(t-b))**p)**(1/p)
def keel(s,y):
    w,b,t,p=ring(s)
    return (b+t-(t-b)*max(0,1-(abs(y)/w)**p)**(1/p))*.5
def pt(s,z,side,h=0):return P(s,(width(s,z)+h)*side,z)
def hoop(s,t,side,h=0):
    w,b,z,p=ring(s)
    return P(s,side*(w+h)*sp(sin(t),2/p),(z+b)/2+((z-b)/2+h)*sp(cos(t),2/p))
def theta(s,z):
    w,b,t,p=ring(s)
    return math.acos(sp(max(-1,min(1,(2*z-t-b)/(t-b))),p/2))

def lightning(s):
    # angular gold and ink chevrons on the demonstrator, held across doors
    return c.profile([(.498,.847,.002),(1.698,.925,.022),(2.884,.945,.096),
                      (3.504,.977,.113),(4.372,1.046,.153),(5.054,1.169,.088),
                      (5.718,1.323,.005)],s)
def flash(side,a,b,key=None):
    a,b=max(a,.498),min(b,5.718)
    if a>=b:return
    for lo,hi,m in [(-1,-.67,'ink'),(-.67,.72,'ochre'),(.72,1,'ink')]:
        strip('Cheatline',[[pt(s,z+h*t,side,.003) for t in (lo,hi)]
               for s in span(a,b,math.ceil((b-a)/.019))
               for z,h in [lightning(s)]],m,'fuselage',key)
    a=max(a,3.174);b=min(b,5.36)
    if b>a:
        for sign,mat in [(-1,'ink'),(1,'ochre')]:
            strip('Arrow',[[pt(s,.801+.134*abs(s-4.06)+h,side,.006) for h in
                  [sign*.019,sign*.019+.035*min(1,(s-3.174)*2,(5.36-s)*3)]]
                  for s in span(a,b,29)],mat,'fuselage',key)

# On the right the aft entry is a separate door. The small access hatch
# further aft, below the quarter window, opens on its own.
def bays(side):
    return [(1.796,2.421,1.262,2,'windshield'),
            (2.421,3.094,.624,1.594,'crew' if side>0 else 'instructor'),
            (3.176,3.978,.756 if side<0 else 1.137,1.579,'passengers' if side<0 else 'fixed'),
            (4.093,4.557,1.191,1.539,'quarter')]+([] if side>0 else [(4.59,5.114,.741,1.319,'bag')])
def body(side):
    cuts=sorted({0,END,N0,N1,M0,M1,1.436,5.718,6.78,7.659}|{x for b in bays(side) for x in b[:2]})
    for a,b in zip(cuts,cuts[1:]):
        mid=.5*(a+b)
        hole=next((q for q in bays(side) if q[0]<mid<q[1]),None)
        def bottom(s):
            return keel(s,NW) if N0<mid<N1 else (.693 if M0<mid<M1 else ring(s)[1])
        for i in range(2 if hole and hole[-1]!='windshield' else 1):
            rows=[]
            for s in span(a,b,max(7,math.ceil((b-a)/.021))):
                lo,hi=bottom(s),ring(s)[2]
                if hole:
                    if i:lo=hole[3]
                    else:hi=hole[2]
                rows.append([hoop(s,t,side) for t in span(theta(s,hi),theta(s,lo),51)])
            strip('Aluminium skin',rows,'white','fuselage')
        if not hole or hole[-1] in ('fixed','quarter','windshield'):
            flash(side,a,b)
    for s in [0,END]:
        strip('End shell',[[hoop(s,x,side),P(s,0,hoop(s,x,side).z)] for x in span(0,pi,35)],'white','fuselage')
    for a,b,low,high,k in bays(side):
        if k=='windshield':
            def wind(s,u):
                ang=theta(s,low)
                return hoop(s,u*ang,side)
            for lo,hi,mat in [(a,a+.026,'rubber'),(a+.026,b-.026,'clear'),(b-.026,b,'rubber')]:
                for start,end,m in [(0,.971,mat),(.971,1,'rubber')]:
                    strip('Front screen',[[wind(s,t) for t in span(start,end,43)]
                          for s in span(lo,hi,32)],m,'windshield')
            continue
        door(side,a,b,low,high,k)
    tube('Radome seam',[hoop(1.436,t,side,.002) for t in span(0,pi,49)],.0026,'alloy','fuselage')
    for t in span(.037,2.99,18):
        p=hoop(1.436,t,side,.004)
        oval('Screw',p,(.004,.004,.004),'steel','fuselage')
    patch('Rear fillet',lambda s,t,h:hoop(s,t,side,.002),6.58,7.642,.012,.583,'white','fuselage')

def door(side,a,b,lo,hi,k):
    key=None if k in ('quarter','fixed') else k
    def wall(s,z,h=0):return pt(s,z,side,h)
    x1,x2=a,b
    bot,top=lo,hi
    radius=.055 if k=='bag' else .089
    def roundoff(s,l,r,h):
        dx=max(0,h-min(s-l,r-s))
        return h-math.sqrt(max(0,h*h-dx*dx))
    def bounds(s):
        bend=roundoff(s,x1,x2,radius-delta) if key else 0
        return bot+bend,top-bend
    if key:
        pos=ring(a)[0]+.029
        p=P(a,pos*side,lo)
        joint(key,p,(0,0,1),rad((-72 if k=='bag' else (-53 if k=='passengers' else -64))*side),
              {'crew':'crew_door','instructor':'service_door','passengers':'cabin_doors','bag':'cargo_aft'}[k],'fuselage')
        delta=.012
        x1,x2=a+delta,b-delta
        bot,top=lo+delta,hi-delta
        # Cut the corner radii out of both the door and the aperture.
        # Shared arcs avoid square holes behind radiused door skins.
        for s in (a,b):
            strip('Post',[[wall(s,t,h) for h in (0,-.033)] for t in span(lo+radius,hi-radius,29)],'trim','fuselage')
        for z,sign in ((lo,1),(hi,-1)):
            strip('Stop',[[wall(s,z+sign*roundoff(s,a,b,radius),h) for h in (0,-.026)]
                          for s in ease(a,b,77)],'trim','fuselage')
            for x,j in ((a,1),(b,-1)):
                strip('Corner',[[wall(s,z+sign*roundoff(s,a,b,radius)*f) for f in (0,1)]
                      for s in ease(x,x+j*radius,18)],'white','fuselage')
        for x in (x1,x2):
            strip('Door return',[[wall(x,t,h) for h in (0,-.021)] for t in span(*bounds(x),31)],'trim','fuselage',key)
        for i in (0,1):
            strip('Door rib',[[wall(x,bounds(x)[i],h) for h in (0,-.019)] for x in ease(x1,x2,77)],'white','fuselage',key)
        for v in (.184,.765):
            z=bot+(top-bot)*v
            mid=P(a,side*pos,z)
            rod('Vertical pin',mid-Vector((0,0,.031)),mid+Vector((0,0,.031)),.009,'steel','fuselage')
            rod('Hinge',mid,wall(a+.061,z),.01,'white','fuselage',key)
            rod('Foot',mid,wall(a-.044,z),.011,'white','fuselage')
        z=lo+.422*(hi-lo) if k=='bag' else 1.067
        rod('Door handle',wall(b-.168,z,.015),wall(b-.052,z,.015),.014,'steel','fuselage',key)
        oval('Backing',wall(b-.107,z,.003),(.061,.013,.023),'alloy','fuselage',key)
        rod('Latch',wall(b-.165,z,-.022),wall(b-.062,z,-.025),.014,'charcoal','fuselage',key)
        flash(side,x1,x2,key)
    if k=='bag':
        for label,h,m in (('Baggage hatch',0,'white'),('Hatch lining',-.021,'trim')):
            strip(label,[[wall(s,z,h) for z in span(*bounds(s),29)]
                 for s in ease(x1,x2,60)],m,'fuselage',key)
        return
    driver=k in ('crew','instructor')
    aa=x1+.061
    bb=x2-.049
    for x,y in [(x1,aa),(bb,x2)]:
        strip('Window post',[[wall(s,z) for z in span(*bounds(s),33)] for s in ease(x,y,14)],'white','cockpit',key)
    def arc(x,r):return r-math.sqrt(max(0,r*r-max(0,r-x)**2))
    def profile(s):
        f=(s-aa)/(bb-aa)
        bend=arc(f,.14)+arc(1-f,.22)
        lower=(1.153 if driver else (1.24 if k=='quarter' else 1.183))+.353*bend
        upper=top-.059-.357*bend-(.252*(1-f)**2.1 if driver else .016*f)
        return bounds(s)[0],lower,lower+.023,upper-.023,upper,bounds(s)[1]
    for i,mat,name in [(0,'white','Lower door'),(1,'ink','Window sill'),
                    (2,'clear','Glazing'),(3,'ink','Window seal'),(4,'white','Upper door')]:
        strip(name,[[wall(s,z) for z in span(*profile(s)[i:i+2],16)]
                   for s in ease(aa,bb,34)],mat,'cockpit',key)
    for x in (aa,bb):
        v=profile(x)
        strip('Seal',[[wall(s,z,.002) for z in span(v[1],v[4],19)] for s in (x-.012,x+.012)],'ink','cockpit',key)
    if driver:
        tube('Vent',[wall(bb-.127+.078*sp(cos(t),.53),1.339+.088*sp(sin(t),.53),.004)
                       for t in span(0,tau,24)],.003,'alloy','cockpit',key)

def registration(side):
    # Project Bfont onto the fuselage in station coordinates. Resample the
    # long edges as short chords so e.g. the I does not sink into the skin.
    def letters(word,s0,z0,w,h,color,hinge=None,tilt=0,slant=0):
        import bmesh
        curve=bpy.data.curves.new('Registration layout','FONT')
        curve.body=word
        curve.shear=slant
        curve.resolution_u=6
        ob=bpy.data.objects.new('Layout',curve)
        bpy.context.collection.objects.link(ob)
        bpy.context.view_layer.update()
        bm=bmesh.new()
        layout=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bm.from_mesh(layout)
        bpy.data.meshes.remove(layout)
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.curves.remove(curve)
        bm.verts.ensure_lookup_table()
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        xs=[v.co.x for v in bm.verts]
        ys=[v.co.y for v in bm.verts]
        for v in bm.verts:
            x,y=v.co.x,v.co.y
            s=s0+side*w*((x-min(xs))/(max(xs)-min(xs))-.5)
            z=z0+(s-s0)*tilt+h*((y-min(ys))/(max(ys)-min(ys))-.5)
            v.co=(s,z,0)
        for _ in range(5):
            edges=[e for e in bm.edges if e.calc_length()>.047]
            if not edges:break
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.verts.index_update()
        mesh('Demonstrator '+word,[pt(v.co.x,v.co.y,side,.008) for v in bm.verts],
           [[v.index for v in f.verts] for f in bm.faces],color,'fuselage',hinge,smooth=False)
        bm.free()
    letters('I-EASC',6.312,1.115,1.169,.276,'dark',tilt=.05)
    letters('P2006T',4.844,1.135,.398,.085,'white','bag' if side<0 else None,.195,.27)
    if side<0:letters('EMERGENCY EXIT',3.58,1.145,.328,.029,'red','passengers')
    letters('NG',4.275,1.044,.202,.095,'ink',None,.157,.27)
    letters('P2006T NG',1.963,1.12,.24,.038,'ink',None,.015,.25)

def interior():
    for x in [1.846,4.583,5.146]:
        strip('Bulkhead',[[P(x,0,z),pt(x,z,side,-.007)] for side in (1,-1)
                     for z in (span(.721,ring(x)[2]-.007,36) if side==1 else span(ring(x)[2]-.007,.721,36))],
              'charcoal','cockpit')
    strip('Floor',[[pt(x,.713,side,-.049) for side in (-1,1)] for x in span(1.837,5.152,69)],'trim','cockpit')
    for side,tag in SIDES:
        for s in (2.773,3.655):
            y=.266*side
            oval('Seat pedestal',P(s,y,.797),(.193,.162,.112),'charcoal','cockpit')
            oval('Cushion',P(s,y,.881),(.212,.189,.061),'stone','cockpit')
            oval('Seat back',P(s+.177,y,1.104),(.068,.18,.261),'stone','cockpit')
            oval('Head pad',P(s+.229,y,1.332),(.071,.143,.117),'trim','cockpit')
            for offset in [.089,-.089]:
                rod('Headrest pin',P(s+.201,y+offset,1.208),P(s+.229,y+offset,1.356),.011,'steel','cockpit')
        rod('Steering column',P(2.055,.264*side,1.131),P(2.484,.264*side,1.086),.019,'charcoal','cockpit')
        tube('Yoke',[P(2.48,side*.264+.133*cos(a),1.102+.079*sin(a)) for a in span(-3.59,.394,17)],.012,'ink','cockpit')
        for w,m in [(.19,'dark'),(.165,'display')]:
            x=2.229-w*.096
            strip('Glass panel',[[P(x,.204*side+dy,z) for z in (1.169,1.353)]
                               for dy in (-w,w)],m,'cockpit')
        for i in range(4):
            z=1.196+.039*i
            rod('Keys',P(2.21,.387*side,z),P(2.234,.387*side,z),.01,'steel','cockpit')
    oval('Coaming',P(2.046,0,1.368),(.177,.51,.031),'charcoal','cockpit')
    oval('Centre console',P(2.594,0,.857),(.351,.09,.17),'ink','cockpit')
    for i,m in enumerate(('dark','dark','blue','blue')):
        y=(i-1.5)*.036
        p=P(2.523,y,1.11)
        rod('Lever',P(2.58,y,.957),p,.009,'steel','cockpit')
        oval('Lever grip',p,(.021,.015,.024),m,'cockpit')
    for x in (2.736,4.861):
        foil('Com',[(P(x,0,ring(x)[2]-.012),.087),(P(x+.051,0,ring(x)[2]+.125),.036)],
             (-1,0,0),(0,1,0),'white','fuselage',tc=.166)
    oval('Roof GPS',P(2.992,0,1.858),(.081,.076,.038),'red','fuselage')
    for x in (4.704,4.808,4.912):
        for y in (-.206,.206):
            oval('Tie down',P(x,y,.731),(.025,.026,.013),'steel','fuselage')

def wheel(tag,p,parent,r,w):
    k='wheel_'+tag
    joint(k,p,(0,1,0),tau*5,'wheels','gear',parent)
    braked_wheel(tag,p,k,r,w)
    if tag!='N':
        # Painted outboard hub cover on the photographed NG wheel.
        sign=1 if tag=='L' else -1
        oval('Hub fairing',p+Vector((0,sign*.095,0)),(.106,.023,.106),'white','gear',k)

def nose():
    # Short forward bay with two longitudinal doors and a small nose cap.
    tr=P(.915,0,.676)
    axle=P(F,0,.164)
    joint('gear_N',tr,(0,1,0),rad(-93),'gear','gear',
          motion=[(0,0),(.049,0),(.621,1),(1,1)])
    rod('Pin',P(.915,-NW,.676),P(.915,NW,.676),.025,'steel','gear')
    rod('Ram',tr,tr.lerp(axle,.442),.034,'white','gear','gear_N',24)
    rod('Damper',tr.lerp(axle,.426),tr.lerp(axle,.551),.023,'steel','gear','gear_N',24)
    joint('steering',tr.lerp(axle,.62),axle-tr,rad(19),'steer','gear','gear_N')
    rod('Fork crown',tr.lerp(axle,.539),tr.lerp(axle,.611),.034,'alloy','gear','steering')
    rod('Axle',P(F,-.107,.164),P(F,.107,.164),.016,'steel','gear','steering')
    # The demonstrator has a short, transverse, forward-hinged leaf
    # ahead of the two longitudinal doors. It hangs below the nose.
    cut=.436
    key='nose_apron'
    hinge=P(N0,0,keel(N0,0)-.026)
    joint(key,hinge,(0,1,0),rad(-81),'gear','gear',
          motion=[(0,1),(.632,1),(.804,0),(1,0)])
    def leaf(x,y,h=0):return P(x,y,keel(x,y)+h)
    strip('Front apron',[[leaf(x,y,h) for j,h in ((1,0),(-1,.009))
                    for y in span(-NW+.004,NW-.004,32)[::j]]
                    for x in span(N0+.006,cut-.004,23)],'white','gear',key,True,True)
    # A return under the aft leaves seals the transverse door joint.
    strip('Apron return',[[leaf(x,y,h) for x,h in ((cut-.02,.007),(cut-.02,.023),
          (cut+.019,.023),(cut+.019,.019),(cut-.013,.019),(cut-.013,.007))]
          for y in span(-.127,.127,37)],'trim','gear',key,True,True)
    for y in (-.084,.084):
        eye=hinge+Vector((0,y,0))
        rod('Apron pin',eye-Vector((0,.018,0)),eye+Vector((0,.018,0)),.006,'alloy','gear')
        rod('Apron cheek',eye,leaf(N0+.03,y,.003),.006,'white','gear',key)
        rod('Forward stop',eye,leaf(N0-.029,y,.008),.007,'white','gear')
        rod('Apron rib',leaf(N0+.027,y,.009),leaf(cut-.023,y,.009),.007,'trim','gear',key)
    for a,b,mat in [(.281,.285,'red'),(.285,.331,'white'),(.331,.335,'red')]:
        strip('Service placard',[[leaf(x,y,-.0017) for y in span(-.064,.064,8)]
                        for x in span(a,b,4)],mat,'gear',key)
    for x in (.297,.307,.317):
        strip('Stencil',[[leaf(u,y,-.0023) for y in span(-.047,.047,8)]
                        for u in (x,x+.004)],'red','gear',key)
    for side,tag in SIDES:
        tube('Yoke',[tr.lerp(axle,.606),P(F,side*.11,.368),P(F,side*.11,.164)],.014,'white','gear','steering')
        def bottom(x,y,h=0):return P(x,y*side,keel(x,y)+h)
        a,b=[bottom(x,NW+.009,-.026) for x in (cut,N1)]
        k='nose_door_'+tag
        joint(k,a,b-a,-side*rad(92),'gear','gear',motion=[(0,1),(.816,1),(.97 if side>0 else 1,0)]+([(1,0)] if side>0 else []))
        strip('Front leaf',[[bottom(x,y,h) for i,h in ((1,0),(-1,.008)) for y in
                 span(.002,NW-.007,16)[::i]] for x in span(cut+.004,N1-.006,36)],'white','gear',k,True,True)
        if side>0:
            strip('Seal lip',[[bottom(x,y,h) for y,h in ((.012,.003),(.012,.014),(-.016,.014),(-.016,.011),(.006,.011),(.006,.003))]
                   for x in span(cut+.006,N1-.009,43)],'charcoal','gear',k,True,True)
        for f in (.135,.831):
            x=cut+(N1-cut)*f
            pin=a.lerp(b,f)
            rod('Leaf pin',a.lerp(b,f-.039),a.lerp(b,f+.039),.007,'steel','gear')
            rod('Hinge foot',pin,bottom(x,NW+.037,.01),.007,'alloy','gear')
            rod('Leaf arm',pin,bottom(x,NW-.028),.006,'alloy','gear',k)
        strip('Nose bay',[[bottom(x,NW),P(x,side*NW,ring(x)[2]-.089),P(x,side*.1,ring(x)[2]-.038),
              P(x,0,ring(x)[2]-.034)] for x in span(N0,N1,49)],'charcoal','gear')
        strip('Side rabbet',[[bottom(x,y,.017) for y in (NW-.022,NW+.003)] for x in span(N0,N1,45)],'trim','gear')
        for x in (N0,N1):
            strip('Door rabbet',[[bottom(x+j*dx,y,.016) for dx in [0,.015]]
                  for j in [1 if x==N0 else -1] for y in span(0,NW,29)],'trim','gear')
            strip('Front rib',[[bottom(x,y),P(x,y*side,ring(x)[2]-.054)] for y in span(0,NW,25)],'trim','gear')
    wheel('N',axle,'steering',.164,.121)

def main(side,tag):
    k='gear_'+tag
    def v(y,z,x=M):return P(x,y*side,z)
    r=.219
    p=v(.861,.653)
    q=v(1,r)
    joint(k,p,(1,0,0),rad(-90*side),'gear','gear',
          motion=[(0,0),(.063,0),(.876,1),(1,1)])
    rod('Trunnion',v(.861,.653,M-.086),v(.861,.653,M+.086),.025,'steel','gear')
    rod('Barrel',p,v(.855,.419),.038,'white','gear',k,24)
    rod('Lower ram',v(.857,.436),v(.857,r),.024,'steel','gear',k,24)
    rod('Axle',v(.857,r),q,.022,'alloy','gear',k)
    tube('Torque link',[v(.846,.47),v(.856,.364,M+.091),v(.861,.275)],.012,'alloy','gear',k)
    tube('Hydraulic line',[v(.839,.59),v(.842,.404),v(.842,.229),v(.883,.218)],.006,'charcoal','gear',k)
    # Two coaxial telescoping members. One eye is fixed to the central beam,
    # the second follows the folding strut. Derive the two bearing angles
    # from the same pin locations throughout the main-gear arc.
    root=v(.18,.657,M-.119)
    link=v(.863,.406,M-.119)
    out=link-root
    axis=Vector((1,0,0))
    bearing='barrel_'+tag
    shaft='piston_'+tag
    def rotation(f):
        leg=-side*pi*.5*f
        arm=(p+Matrix.Rotation(leg,3,axis)@(link-p))-root
        t=math.atan2(out.cross(arm).x,out.dot(arm))
        return t,t-leg
    for j,id_,parent,pt_ in ((0,bearing,None,root),(1,shaft,k,link)):
        stop=rotation(1)[j]
        path=[(0,0)]+[(.063+.813*f,rotation(f)[j]/stop) for f in span(0,1,34)]+[(1,1)]
        joint(id_,pt_,axis,stop,'gear','gear',parent,motion=path)
    u=out.normalized()
    rod('Frame stay',root,v(.18,.692,M-.119),.023,'alloy','gear')
    rod('Frame pin',root-axis*.035,root+axis*.035,.017,'steel','gear')
    rod('Collar bearing',v(.863,.406,M+.011),link+axis*.025,.019,'alloy','gear',k)
    # Recess the rod into a true annular barrel. Closed caps on the gland
    # would slice the piston at all points in its stroke.
    def sleeve(name,lo,hi,r,rmin,mat):
        tangent=axis.cross(u)
        strip(name,[[root+u*t+radius*(axis*cos(phi)+tangent*sin(phi))
                    for t,radius in ((lo,r),(hi,r),(hi,rmin),(lo,rmin))]
              for phi in span(0,tau,28)],mat,'gear',bearing,True)
    sleeve('Lift cylinder',0,.368,.022,.015,'white')
    sleeve('Gland',.346,.369,.027,.014,'trim')
    rod('Lift shaft',link,link-.376*u,.012,'steel','gear',shaft,24)
    wheel(tag,q,k,r,.159)
    # A channel under the side fairing opens to the fuselage wheel pocket.
    # The tyre sidewall is visible from below when retracted.
    def section(y,t,h=0):
        width=.593-.165*((y-.487)/.424)**3
        z=.618-.011*(y-.478)
        return v(y,z+(h+.137*(1-.43*((y-.487)/.424)**2))*sp(sin(t),.78),
                 M+.012+width*sp(cos(t),.87))
    for a,b in [(.447,.55),(.55,.869),(.869,.903)]:
        strip('Sponson',[[section(y,t) for t in span(.048,pi-.048,39)]
               for y in span(a,b,19)],'white','gear')
        for i in [1,-1]:
            strip('Stub lip',[[section(y,t) for t in
                   (span(.052,-.959,22) if i>0 else span(pi-.052,pi+.959,22))]
                   for y in span(a,b,14)],'white','gear')
    def endwall(t):
        edge=section(.903,t)
        return [edge,v(.929,.621,M+.012+(X(edge.x)-M-.012)*.96)]
    strip('Stub end',[endwall(t) for t in span(-1.083,pi+1.083,84)],'white','gear')
    strip('Bracket seat',[[v(.927,z,x) for z in (.611,.624)] for x in span(M-.21,M+.201,24)],'trim','gear')
    # The fuselage tapers into the upper portion of the pod. Its lower
    # cutout must extend all the way to the slots on the two sides.
    # Preserve the keel between the separate wheel pockets. Follow the
    # inboard tyre envelope around the fore and aft ends of the cutout.
    def edge(x):
        dx=x-M
        return .42-math.sqrt(max(0,.265**2-dx*dx))
    samples=sorted(set([M0,M1]+[M+.265*cos(t) for t in span(0,pi,64)]))
    strip('Belly web',[[v(y,keel(x,y),x) for y in span(0,edge(x),23)]
                for x in samples],'white','fuselage')
    strip('Pocket return',[[v(edge(x),keel(x,edge(x))+h,x) for h in [0,.022]]
                for x in samples],'alloy','gear')
    strip('Central rib',[[v(.091,z,x) for z in (keel(x,.091),.693)]
                for x in span(M0,M1,21)],'trim','gear')
    for x in (M0,M1):
        strip('Well rib',[[v(y,keel(x,y),x),v(y,.696,x)]
               for y in span(0,width(x,.693),22)],'charcoal','gear')
    for i in (-1,1):
        strip('Side wall',[[section(y,t) for t in
              (span(-.958,-1.083,18) if i==1 else span(pi+.958,pi+1.083,18))]
              for y in span(.521,.902,21)],'white','gear')
    strip('Well roof',[[v(0,.692,x),v(.5,.702,x),v(.719,.708,x)]
                for x in span(M0,M1,32)],'charcoal','gear')
    door='shield_'+tag
    a,b=[v(.939,.605,x) for x in (M-.192,M+.161)]
    joint(door,a,b-a,-side*rad(114),'gear','gear',motion=[(0,1),(.59,1),(.863,.48),(1,0)])
    def leaf(y,t,h):
        return v(y,.591-.019*sin(t*pi)+h,M-.154+.284*t-.039*(.87-y))
    strip('Strut door',[[leaf(y,t,h) for j,h in ((1,0),(-1,.008)) for t in span(0,1,24)[::j]]
          for y in span(.784,.916,21)],'white','gear',door,True,True)
    for t in (.15,.83):
        rod('Door pin',a.lerp(b,t-.043),a.lerp(b,t+.043),.007,'alloy','gear')
        rod('Bracket',a.lerp(b,t),leaf(.879,t,.004),.008,'white','gear',door)

def signed(key,axis,p,pos,neg,ch,part,parent=None):
    angle=max(abs(pos),abs(neg))
    joint(key,p,axis,rad(angle),ch,part,parent,motion=[(-1,neg/angle),(0,0),(1,pos/angle)])

def wing(side,tag):
    def le(y):return 3.073+.22*max(0,y-3.211)
    def te(y):return 4.527-.115*max(0,y-3.211)
    def level(y):return 1.765+.017455*(y-.566)
    w=d.Surface(le,te,level,lambda y:.153-.0068*y,(0,1,0),(0,0,1),side)
    for a,b,stop in [(.326,.637,1),(.637,3.211,.746),(3.211,5.483,.794),(5.483,5.519,1)]:
        if a==.637:
            for lo,hi,start in ((a,1.238,0),(1.238,1.962,.278),(1.962,b,0)):
                w.solid('Torque box',span(lo,hi,18),start,stop,'white','wing',nf=41)
        else:
            w.solid('Torque box',span(a,b,37),0,stop,'white','wing',nf=42)
    # Dark upper wing access covers and fuel fillers.
    for lo,hi in [(2.09,2.572),(2.59,3.077)]:
        patch('Tank panel',lambda y,t,h:w.point(y,t,1,h),lo,hi,.186,.592,'smoke','wing',off=.003)
        patch('Rib strap',lambda y,t,h:w.point(y,t,1,h),lo,hi,.364,.376,'alloy','wing',off=.005)
    p=w.point(2.795,.275,1,.009)
    rod('Fuel cap',p,p+Vector((0,0,.008)),.047,'steel','wing',n=24)
    for y in (2.43,2.77):
        p=w.point(y,.051,-1)
        oval('Taxi light surround',p,(.049,.089,.033),'silver','wing')
        oval('LED',p+Vector((.011,0,-.012)),(.043,.062,.031),'lamp','wing')
    k='flap_'+tag
    a,b=.66,3.193
    p,q=[w.point(y,.759,0,-.089) for y in (a,b)]
    joint(k,p,q-p,rad(40),'flaps','wing',probe=w.point(b,1),want=(0,0,-1))
    w.solid('Slotted flap',span(a,b,43),.757,1,'white','wing',k,nf=27)
    for y in (.812,1.105,2.14,3.083):
        v=p.lerp(q,(y-a)/(b-a))
        rod('Flap pin',v-Vector((0,.024,0)),v+Vector((0,.024,0)),.012,'steel','wing')
        rod('Fixed shoe',v,w.point(y,.699,0,-.038),.012,'trim','wing')
        rod('Arm',v,w.point(y,.857,0,-.015),.01,'silver','wing',k)
        strip('Actuator boot',[[v+Vector((-x,h*cos(t),h*sin(t)+dz)) for t in span(0,tau,16)[:-1]]
                for x,h,dz in c.sampled([(.013,.012,0),(.046,.017,.014),(.098,.011,.024),(.151,.004,.027)],.009)],
              'white','wing',k,True,True)
    a,b=3.235,5.461
    p,q=[w.point(y,.827) for y in (a,b)]
    k='aileron_'+tag
    signed(k,(q-p)*side,p,20 if side>0 else -17,-17 if side>0 else 20,'ailerons','wing')
    w.solid('Aileron',span(a,b,41),.816,1,'white','wing',k,nf=21)
    for y in (3.297,4.34,5.392):
        rod('Hinge bearing',w.point(y,.772),w.point(y,.81),.006,'silver','wing')
        rod('Roll spindle',w.point(y,.803),w.point(y,.884),.006,'trim','wing',k)
    # Circular blend into the hooked composite winglets.
    chord=te(5.519)-le(5.519)
    rows=[(0,5.519,0,0,chord,0,.114),(.066,5.584,.012,.024,.608,21,.109),
        (.152,5.647,.064,.07,.541,59,.102),(.253,5.664,.16,.124,.471,83,.094),
        (.501,5.683,.409,.261,.318,86,.078),(.583,5.69,.49,.32,.246,86,.062),
        (.62,5.692,.527,.361,.157,87,.044),(.641,5.693,.548,.436,.024,88,.029)]
    def section(t):
        y,z,dx,ch,phi,tc=c.profile(rows,t)
        out=[]
        for v in span(0,tau,53)[:-1]:
            f=.5-.5*cos(v)
            h=ch*d.naca(f,tc)*(1 if v<pi else -1)
            out.append(P(le(5.519)+dx+f*ch,side*(y-h*sin(rad(phi))),level(5.519)+z+h*cos(rad(phi))))
        return out
    strip('Winglet',[section(t) for t in span(0,.641,43)],'white','wingtip',closed=True,caps=True)
    light=P(le(5.519)+.105,5.57*side,level(5.519)+.008)
    oval('Tip lens',light,(.121,.129,.057),'ink','wingtip')
    oval('Position',light+Vector((.069,side*.041,0)),(.059,.062,.041),'red' if side>0 else 'green','wingtip')
    oval('Strobe',light+Vector((0,side*.103,0)),(.027,.027,.024),'lamp','wingtip')
    if side>0:
        tube('Pitot',[w.point(3.676,.395,-1),w.point(3.676,.345,0,-.15),w.point(3.676,.223,0,-.15)],
             .009,'steel','wing')

def tail():
    z0=1.115
    sta=7.981
    rod('Tail shaft',P(sta,-.389,z0),P(sta,.389,z0),.032,'steel','hstab')
    for side,tag in SIDES:
        w=d.Surface(lambda y:7.615,lambda y:8.425,lambda y:z0,lambda y:.11,(0,1,0),(0,0,1),side)
        k='stabilator_'+tag
        signed(k,(0,1,0),P(sta,0,z0),15,-4,'elevators','hstab')
        w.solid('Stabilator',span(.246,1.548,24),0,.759,'white','hstab',k,nf=33)
        w.solid('Cap',span(1.548,1.584,4),0,1,'white','hstab',k,nf=32)
        strip('Rounded tip',[[P(8.02-r*cos(t),side*y,z0+h*sin(t)) for t in span(0,tau,40)[:-1]]
              for y,r,h in c.sampled([(1.584,.405,.042),(1.63,.312,.032),(1.65,.176,.01)],.005)],
              'white','hstab',k,True,True)
        a=w.point(.266,.775)
        follow='anti_'+tag
        signed(follow,(0,1,0),a,5,-1.38,'elevators','hstab',k)
        rod('Anti-servo link',a,w.point(1.525,.775),.006,'alloy','hstab',follow)
        tab='tab_'+tag
        signed(tab,(0,1,0),a,2,-19,'trim','hstab',follow)
        w.solid('Trim',span(.268,1.523,32),.788,1,'white','hstab',tab,nf=14)
        for y in (.324,.751,1.396):
            rod('Tab arm',w.point(y,.741),w.point(y,.775),.004,'trim','hstab',k)
    def front(z):
        return c.profile([(1.294,5.753),(1.407,6.469),(1.481,6.849),(1.625,7.136),
                          (2.136,7.537),(2.628,7.938),(2.82,8.121),(H,8.19)],z)[0]
    def edge(z):return 7.984+.251*(z-1.354)
    def thick(z):return .087-.033*(z-1.298)
    def skin(z,f,side,h=0):
        return P(front(z)+(edge(z)-front(z))*f,side*(thick(z)*(.213+.793*math.sqrt(max(0,1-((f-.46)/.55)**2)))+h),z)
    strip('Fin',[[skin(z,f,side) for side in (1,-1) for f in ease(0,1,38)[::side]]
                 for z in span(1.294,H,87)],'white','vstab',closed=True,caps=True)
    top=2.802
    p=P(edge(1.384)+.028,0,1.384)
    q=P(edge(top)+.028,0,top)
    signed('rudder',q-p,p,26,-26,'rudder','vstab')
    rod('Rudder kingpin',p,q,.01,'alloy','vstab')
    def back(z):return c.profile([(1.374,8.551),(1.79,8.581),(1.833,8.554),(1.896,8.608),(top,8.7)],z)[0]
    def fin(z,f,side,h=0):
        x=edge(z)+.025
        return P(x+(back(z)-x)*f,side*(.031*(1-.83*f)+h),z)
    for a,b,e in [(1.39,1.701,1),(1.701,2.188,.655),(2.188,top,1)]:
        strip('Rudder',[[fin(z,f,side) for side in (1,-1) for f in span(0,e,12)[::side]]
              for z in span(a,b,31)],'white','vstab','rudder',True,True)
    a,b=fin(1.725,.697,0),fin(2.161,.697,0)
    signed('yawtab',b-a,a,20,-20,'yaw_trim','vstab','rudder')
    strip('Rudder trim',[[fin(z,f,i) for i in (1,-1) for f in span(.693,1,11)[::i]]
          for z in span(1.719,2.162,29)],'control','vstab','yawtab',True,True)
    for side,_ in SIDES:
        for a,b,m in [(0,.031,'ochre'),(.031,.132,'ink'),(.139,.163,'ink')]:
            strip('Tail pennant',[[skin(1.686+.292*f+h,f,side,.003) for h in [a,b]]
                  for f in span(0,1,24)],m,'vstab')
            strip('Rudder pennant',[[fin(1.978+.073*f+h,f,side,.002) for h in [a,b]]
                  for f in span(0,.65,17)],m,'vstab','rudder')
    oval('Beacon',P(8.267,0,2.832),(.043,.028,.018),'red','vstab')

def engine(side,tag):
    def local(s,y=0,z=0):return P(2.755+s,side*1.60+y,1.718+z)
    key='prop_'+tag
    hub=local(0)
    spin(key,hub,(1,0,0),271,'engine')
    d.RIG[key]['parkTurns']=8
    strip('Spinner',[[local(s,r*sin(t),r*cos(t)) for t in span(0,tau,43)[:-1]]
             for s,r in c.sampled([(-.311,.005),(-.274,.054),(-.135,.118),(-.009,.153),(.064,.157)],.008)],
             'white','engine',key,True,True)
    rod('Propeller shaft',local(.019),local(.256),.063,'steel','engine',key,24)
    for i,sign in enumerate((1,-1)):
        k=key+'_'+str(i)
        joint(k,hub,(0,0,sign),rad(63),'pitch','engine',key)
        rod('Collar',local(0,0,.106*sign),local(0,0,.204*sign),.039,'steel','engine',k,21)
        def blade(t):
            beta=rad(13+(1-t)**2*39)
            w=.048+.018*sin(pi*t)-.029*t**6
            return [local(-w*(sin(beta)*cos(q)+.118*sin(q)*cos(beta)),
                      sign*(w*(cos(beta)*cos(q)-.118*sin(q)*sin(beta))+.025*t**4),.89*sign*t)
                    for q in span(0,tau,19)[:-1]]
        for a,b,m in [(.193,.923,'ink'),(.923,.94,'white'),(.94,.956,'ink'),(.956,1,'white')]:
            strip('Blade',[blade(t) for t in span(a,b,24 if a<.9 else 3)],m,'engine',k,True,True)
        oval('Blade badge',local(-.021,0,sign*.283),(.006,.029,.036),'green','engine',k)
    sections=[(.13,.287,.247,-.056),(.208,.343,.324,-.089),(.328,.371,.362,-.11),
              (.682,.368,.354,-.118),(.818,.342,.307,-.108),(.995,.287,.202,-.078),
              (1.173,.217,.135,-.037),(1.357,.148,.072,-.022),(1.425,.096,.019,-.013)]
    def cow(s,a,h=0):
        w,r,dz=c.profile(sections,s)
        return local(s,(w+h)*sp(sin(a),.762),dz+(r+h)*sp(cos(a),.762))
    # I-EASC: two offset upper cheeks, two *stacked* openings beneath
    # the spinner and a projecting chin scoop. Use shared arc samples at
    # the borders of the four patches rather than floating black decals.
    fw,fr,dz=c.profile(sections,.196)
    def face(y,z):
        # All four bezels share a single continuous, domed face.
        # Use the same superellipse as the rim at station .196.
        p=2/.762
        radius=(abs(y/fw)**p+abs((z-dz)/fr)**p)**(1/p)
        return .107+.089*radius**3
    def throat(ring,yc,zc,w,h,power):
        def inlet(v,r=1,s=0):
            dy,dz=v.y-side*1.6-yc,v.z-1.718-zc
            scale=r/((abs(dy/w)**power+abs(dz/h)**power)**(1/power))
            y,z=yc+dy*scale,zc+dz*scale
            return local(face(y,z)+s,y,z)
        for name,mat,rows in [('Cooling lip','white',[(1,0),(.951,.009),(.91,.023)]),
                             ('Duct','charcoal',[(.91,.023),(.827,.097),(.05,.108)])]:
            strip(name,[[inlet(v,r,s) for v in ring] for r,s in rows],mat,'engine',closed=True)
        def panel(v,f):
            p=inlet(v).lerp(v,f)
            y,z=p.y-side*1.6,p.z-1.718
            return local(face(y,z),y,z)
        strip('Intake rim',[[panel(v,f) for v in ring] for f in span(0,1,10)],
              'white','engine',closed=True)
    def neck(t):return local(.113,.093*sin(t),.093*cos(t))
    def bridge(a,b):return [a.lerp(b,t) for t in span(0,1,36)[1:-1]]
    def cheek(j):return bridge(cow(.196,j*pi/2),neck(j*pi/2))
    for j in (1,-1):
        us=span(0,pi/2,39)
        contour=[cow(.196,a*j) for a in us]+cheek(j)+[neck(t*j) for t in us[::-1]]+bridge(neck(0),cow(.196,0))
        throat(contour,j*.216,.064,.067,.062,2.46)
    split=2.008
    band=bridge(cow(.196,split),cow(.196,-split))
    us=span(pi/2,split,22)
    upper=([cow(.196,t) for t in us]+band+[cow(.196,-t) for t in us[::-1]]
           +cheek(-1)+[neck(t) for t in span(pi*1.5,pi/2,35)]+cheek(1)[::-1])
    lower=[cow(.196,t) for t in span(split,tau-split,69)]+band[::-1]
    throat(upper,0,-.174,.121,.058,7)
    throat(lower,0,-.305,.182,.047,3.24)
    for mat,profiles in [('white',[(.26,.089,.051,-.414),(.158,.091,.047,-.417),
                                    (.131,.087,.043,-.417),(.126,.077,.039,-.416),(.127,.072,.033,-.415)]),
                         ('ink',[(.127,.072,.033,-.415),(.154,.067,.031,-.415),(.188,.041,.014,-.414)]),
                         ('white',[(.26,.089,.051,-.414),(.376,.108,.057,-.453),(.527,.093,.039,-.454),
                                    (.602,.049,.014,-.449)])]:
        strip('Chin scoop',[[local(x,r*cos(t),z+h*sin(t)) for t in span(0,tau,39)[:-1]]
               for x,r,h,z in profiles],mat,'engine',closed=True,caps=mat=='ink')
    lid='cover_'+tag
    slide(lid,'engine_access','engine',(0,0,.481))
    # Removable service lids forward of the high wing spar.
    def cap(name,k,lo,hi,left,right):
        strip(name,[[cow(x,a,h) for j,h in [(1,0),(-1,-.01)] for a in span(left,right,35)[::j]]
              for x in span(lo,hi,23)],'white','engine',k,True,True)
    cap('Engine cover',lid,.203,.698,-1.24,1.24)
    for j in (1,-1):
        cap('Lower cowl',None,.196,.706,j*1.259,j*pi)
        for x in (.253,.388,.521,.645):
            rod('Fastener',cow(x,j*1.136),cow(x,j*1.136,.006),.008,'steel','engine',lid)
        for i in range(5):
            s=.745+.028*i
            patch('Gills',cow,s,s+.017,j*1.792,j*2.066,'charcoal','engine',off=.003,nt=6)
    strip('Nacelle',[[cow(s,a) for a in span(0,tau,51)[:-1]] for s in span(.706,1.425,51)],
          'white','engine',closed=True,caps=True)
    # Geared, horizontally opposed four. The two banks are staggered.
    rod('Gearbox',local(.189),local(.314),.118,'alloy','engine',n=26)
    rod('Case',local(.273,0,-.028),local(.72,0,-.028),.107,'steel','engine',n=28)
    for j in (1,-1):
        for x in (.393+j*.021,.551+j*.021):
            rod('Cylinder',local(x,j*.056,-.031),local(x,j*.25,-.031),.074,'trim','engine',n=24)
            for y in span(.128,.198,6):
                rod('Fin',local(x,j*y,-.031),local(x,j*(y+.006),-.031),.079,'alloy','engine',n=22)
            oval('Cylinder head',local(x,j*.245,-.031),(.078,.035,.082),'steel','engine')
            tube('Intake runner',[local(x,j*.223,.024),local(x,j*.207,.092),local(x,j*.072,.151)],.022,'alloy','engine')
            tube('Exhaust manifold',[local(x,j*.225,-.092),local(x,j*.181,-.214),local(.681,j*.094,-.29)],.02,'bronze','engine')
            tube('HT lead',[local(x,j*.248,.012),local(x+.055,j*.235,.086),local(.639,j*.151,.112)],.005,'red','engine')
        rod('Fuel rail',local(.343,j*.174,.071),local(.631,j*.174,.071),.01,'steel','engine')
    rod('Plenum',local(.361,0,.137),local(.665,0,.137),.087,'ink','engine',n=28)
    rod('Exhaust stub',local(.682,.095,-.284),local(.959,.084,-.37),.033,'bronze','engine',n=24)
    rod('Exhaust mouth',local(.956,.084,-.369),local(.963,.084,-.372),.025,'ink','engine',n=24)
    for s in span(.388,.617,12):
        rod('Radiator grille',cow(s,-2.829,.007),cow(s,2.829,.007),.006,'ink','engine')

LABELS={
'gear':('起落架','Landing gear','降着装置'),'wheels':('機輪','Wheels','車輪'),
'steer':('前輪轉向','Steering','前輪操向'),
'crew_door':('左前駕駛艙門','Pilot door','左操縦席ドア'),
'service_door':('右前駕駛艙門','Instructor door','右操縦席ドア'),
'cabin_doors':('右後客艙門','Rear passenger door','右後部ドア'),
'cargo_aft':('後行李艙','Baggage hatch','後部荷物室'),
'flaps':('襟翼','Flaps','フラップ'),'ailerons':('副翼','Ailerons','補助翼'),
'elevators':('全動平尾','Stabilator','全遊動式水平尾翼'),'rudder':('方向舵','Rudder','方向舵'),
'trim':('俯仰配平','Pitch trim','ピッチトリム'),'yaw_trim':('方向舵配平','Rudder trim','ラダートリム'),
'engine_access':('拆卸上整流罩','Remove engine covers','上部カウル取外し'),
'pitch':('槳距至順槳','Pitch to feather','プロペラピッチ・フェザー')}

def build():
    reset(L,'white')
    for k,rgb in dict(ochre=(.778,.493,.098),alloy=(.52,.536,.584),
                     stone=(.55,.538,.489),steel=(.464,.51,.566),control=(.827,.859,.923),
                     rubber=(.019,.023,.031),trim=(.245,.266,.281),bronze=(.31,.19,.126),
                     lamp=(.832,.932,.97),clear=(.018,.074,.123),charcoal=(.097,.099,.124),
                     display=(.068,.294,.446)).items():
        d.M[k]=c.material(k,rgb,.55 if k in ('steel','alloy') else .127)
    glass=d.M['clear']
    glass.diffuse_color[3]=.68
    glass.surface_render_method='BLENDED'
    glass.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.68
    save=d.X
    try:
        d.X=X
        for side,tag in SIDES:
            body(side)
            registration(side)
            main(side,tag)
            wing(side,tag)
            engine(side,tag)
        interior()
        tail()
        nose()
    finally:d.X=save
    for ob in d.OBJECTS:ob['modelLabel']=True
    prepare_skin()
    options=dict(batch=312,revision=3,wheelRadius=.219*12/L,wheelCycleTurns=5,
              engines=2,propellerBlades=2,parkPropsForEntry=True,takeoffFlaps=.375,viewExtent=round(6.1*B/L,3),
              fixedGear=False,tailwheel=False,concept=False)
    anchors=dict(cockpit=P(2.816,.6,1.384),windshield=P(2.183,.284,1.643),
             fuselage=P(4.479,.501,1.141),gear=P(M,1,.213),engine=P(3.191,1.782,1.855),
             wing=P(3.744,3.775,1.808),wingtip=P(3.978,5.663,2.165),
             vstab=P(8.157,.058,2.368),hstab=P(7.985,1.162,1.135))
    controls=[(k,tr(*v),-1 if k in ('ailerons','elevators','rudder','trim','yaw_trim','steer') else 0)
              for k,v in LABELS.items()]
    d.export_model('p2006t','p2006t','SKY ARCHIVE / Tecnam P2006T NG / EASA.A.185 B, Tecnam NG',
                   controls,anchors,animate,takeoff=options)
if __name__=='__main__':build()
