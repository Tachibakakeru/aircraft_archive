"""Second pass on the 24 legacy aircraft. Positions here are Blender metres.
Keep this pass before both the v2 encoder and creation of the Blender timeline.
"""
import math
from mathutils import Vector
from airframe_parts import c,d,rod,strip,span

WIDE={'b762','b763','b764','b772','b773','b788','b789','crj700','crj900'}
NARROW={'b736','b737','b738','b739','e170','e190'}
QUADS={'a343','a346','a380','b744','b752'}

def bounds(ob):
    low,high=zip(*[(min(x),max(x)) for x in zip(*(v.co for v in ob.data.vertices))])
    return Vector(low),Vector(high)

def cabin_panel(ob,kind):
    lo,hi=bounds(ob)
    side=1 if lo.y+hi.y>0 else -1
    w,h=hi.x-lo.x,hi.z-lo.z
    y=min(abs(lo.y),abs(hi.y))
    if h<.32 or w<.27 or y<.15:return
    def pt(x,z,off):
        return Vector((lo.x+x*w,side*(y+off),lo.z+z*h))
    def plate(name,x,z,width,height,depth,radius,mat):
        # Radiused corners and a small bevel on the front face
        def rim(inset,off):
            row=[]
            for a,b,phase in [(1,1,0),(-1,1,1),(-1,-1,2),(1,-1,3)]:
                for t in span(phase*math.pi/2,(phase+1)*math.pi/2,5):
                    row.append(pt(x+(a*(w*width/2-radius)+(radius-inset)*math.cos(t))/w,
                                  z+(b*(h*height/2-radius)+(radius-inset)*math.sin(t))/h,off))
            return row
        strip(name,[rim(0,depth-.006),rim(0,depth-.002),rim(.002,depth)],mat,'fuselage',None,True,True)
    if kind=='hold':
        for i in range(5):
            u=.10+.20*i
            rod('Restraint rail',pt(u,.08,.009),pt(u,.91,.009),.009,'liner','fuselage')
        for t in (.07,.92):
            plate('Cargo lock strip',.5,t,.95,.044,.017,.007,'graphite')
            for x in (.1,.3,.5,.7,.9):
                plate('Pallet stop',x,t,.057,.032,.026,.004,'liner')
        return
    # Doorway depth and frame size follow each aperture rather than a
    # full-width generic wall. All fittings stay behind the handrails.
    cols=2 if w>.86 else 1
    for i in range(cols):
        x=.5+(.41*(i-.5) if cols==2 else 0)
        width=.392 if cols==2 else .78
        plate('Trolley recess',x,.31,width,.548,.007,.021,'graphite')
        plate('Service cart',x,.31,width-.023,.529,.015,.018,'liner')
        for t in (.12,.21,.30,.39,.48):
            plate('Drawer return',x,t,width-.07,.009,.022,.003,'graphite')
        plate('Cart latch',x,.535,.087,.035,.024,.01,'lock')
        plate('Oven rim',x,.739,width,.263,.009,.022,'liner')
        plate('Oven glazing',x,.756,width-.062,.15,.017,.013,'graphite')
        for j in range(3):
            plate('Control key',x+(j-1)*.053,.644,.032,.018,.021,.006,'lock' if j==0 else 'graphite')
    plate('Worktop edge',.5,.593,.88,.017,.023,.005,'graphite')

def refine(model):
    if model not in WIDE|NARROW|QUADS|{'citation','pa28','ask21'}:return
    for key,col in [('liner',(.51,.60,.67)),('graphite',(.037,.057,.078)),('lock',(.92,.313,.044))]:
        d.M[key]=c.material('Cabin '+key,col,.26)
    if model in WIDE|NARROW|QUADS:carriage(model)
    if model=='a380':
        # Last three degrees of the original inward plug sweep cut the upper sill.
        d.RIG['lower_hold']['angle']=math.radians(64)
    if model in NARROW:
        if model.startswith('b73'):
            mount=d.RIG['well_arc_L']['pivot'][0]+.132
            drop,run,depth=.038,1.36,.10
        else:
            mount,drop=(-.21,.40) if model=='e170' else (-.36,.235)
            run,depth=1.54,.61
        # The outer arc must drop below the edge of the short forward
        # aperture before the carriage moves forward. Parent travel is in
        # airframe axes. Keep the existing pivot and the two end stops.
        for tag,side in [('L',1),('R',-1)]:
            key='well_arc_'+tag
            stage='arc_drop_'+tag
            r=d.RIG.pop(key)
            d.joint(stage,(0,0,0),(1,0,0),0,'gear','gear',
                    motion=[(0,0),(.026,1),(.974,1),(1,0)])
            d.RIG[stage]['travel']=(0,0,-drop)
            r['object'].parent=d.RIG[stage]['object']
            r.update(parent=stage,travel=(run,0,-depth+drop),
                     motion=[(0,0),(.026,0),(.14,1),(.83,1),(.974,0),(1,0)])
            d.RIG[key]=r
            # The fixed ram is attached on the inner side of the jamb.
            rod('Arc guide',(mount,side*.12,1.986),(mount,side*.12,2.49),
                .018,'liner','gear',stage)
            rod('Arc guide socket',(mount,side*.12,1.88),(mount,side*.12,2.765),
                .028,'graphite','gear')
    for ob in list(d.OBJECTS):
        name=ob.name.split('.')[0]
        joint=ob.get('joint','')
        if joint.startswith('main_door_leg_') and model in ('a343','a346'):
            lo,hi=bounds(ob)
            x=(lo.x+hi.x)/2
            for v in ob.data.vertices:v.co.x=x+(v.co.x-x)*.986
        if joint.startswith('main_door_leg_') and model in WIDE and model.startswith('b'):
            lo,hi=bounds(ob)
            edge=min((lo.y,hi.y),key=abs)
            gap=.010 if model.startswith('b78') else .032
            x=(lo.x+hi.x)*.5
            for v in ob.data.vertices:
                v.co.y=edge+(v.co.y-edge)*(1-gap/(hi.y-lo.y))
                v.co.x=x+(v.co.x-x)*.976
        if joint.startswith('nose_door_fwd_') and model.startswith('crj'):
            lo,hi=bounds(ob)
            mid=(lo.x+hi.x)*.5
            for v in ob.data.vertices:v.co.x=mid+(v.co.x-mid)*.991
        if name.startswith('Wheel rim outer') and model in ('b737','e190'):
            # Split annulus. Leave a fine clearance at the two radial seams.
            sign=1 if joint.endswith('_L') else -1
            for i in (0,32,64,96):ob.data.vertices[i].co.y+=sign*.0018
        if name=='Piston nose' and model in NARROW:
            # The lower portion of the steering pin runs between two wheels.
            for v in ob.data.vertices:v.co.y*=.70
        if name.startswith('Door hinge arm ') and joint.endswith('_arm'):
            # A small outward plug displacement clears the frame when the
            # rear arm swings past a narrowing tail cone.
            d.RIG[joint]['travel']=(0,.058 if joint.endswith('_L_arm') else -.058,0)
        if model in WIDE and name=='Wheel bay shoulder return':
            # Offset the closeout beyond the swept envelope. Bridge it back
            # to the original roof and sill; do not delete the end wall.
            row=[v.co.copy() for v in ob.data.vertices]
            sign=1 if row[0].y>0 else -1
            tag='L' if sign>0 else 'R'
            hinge='main_door_hinge_'+tag
            from airliner_detail import set_pivot
            if model.startswith('crj'):
                side,drop=.23,.05
                set_pivot('main_door_inner_'+tag,(0,-sign*.36,-.36))
                d.RIG[hinge]['travel']=(0,0,-.14)
                # Close the long nose leaf before the aft leaf starts in.
                d.RIG['nose_door_fwd_'+tag]['motion']=[(0,0),(.14,1),(.83,1),(.921,0),(1,0)]
                d.RIG['nose_door_leg_'+tag]['motion']=[(0,1),(.923,1),(1,0)]
            else:
                side,drop=(.14,.18) if model.startswith('b78') else (.23,.24)
                d.RIG[hinge]['angle']=sign*.92
            set_pivot(hinge,(0,sign*side,-drop))
            dist=.136 if model.startswith('b77') else .122
            for v in ob.data.vertices:v.co.y+=sign*dist
            for i in [0,1]:
                strip('Jamb fold',[[row[j]+Vector((0,sign*.005,0)),ob.data.vertices[j].co]
                                   for j in [i,i+2]],'liner','wing')
        if name=='Vestibule' or name.startswith(('Inner liner ','Hold lining')):
            cabin_panel(ob,'hold' if name.startswith('Hold') or 'cargo' in name else 'entry')
        if name=='Recess cabin_doorsL' and model=='citation':
            cabin_panel(ob,'entry')
        if name.startswith('Recess cargo') and model=='citation':
            cabin_panel(ob,'hold')
        if name.startswith('Oil filter') and name=='Oil filter':
            # Serviceable filter end, retaining bands and safety-wire bosses.
            lo,hi=bounds(ob)
            r=(hi.z-lo.z)/2
            if r<.016:continue
            mid=(hi+lo)*.5
            def point(f):return Vector((lo.x+(hi.x-lo.x)*f,mid.y,mid.z))
            for f in (.15,.78):
                rod('Filter clamp',point(f),point(f+.053),r*(1.008 if model in {"crj700","crj900","e170","e190"} else 1.055),'liner','engine',None,28)
            rod('Filter nut',point(.96),point(1.061),r*.52,'graphite','engine',None,6)
    for ob in d.OBJECTS:ob['modelLabel']=True

def carriage(model):
    """Fit the two fairings to their station, then measure the Fowler stroke
    at the front of the aft fairing. A steel slider remains captured at both
    ends. Each slider has its own travel, even on a common flap hinge.
    """
    from mathutils import Matrix
    from airframe_parts import slide
    def named(prefix):
        return [o for o in d.OBJECTS if o.name.startswith(prefix)]
    fixed=named('Fixed flap track fairing')
    moving=named('Moving flap track fairing tail')
    rails=named('Flap carriage rail')
    assert len(fixed)==len(moving)==len(rails)>0
    span=max(abs(bounds(o)[0].y) for o in fixed)
    factor={'a343':1.07,'a346':1.09,'a380':1.18,'b744':1.12,'b752':.94,
            'b76':1.01,'b77':1.095,'b78':1.04,'b73':.86,'e17':.72,
            'e19':.765,'crj':.685}
    def repack(ob,pts,faces):
        mesh=ob.data
        mesh.clear_geometry()
        mesh.from_pydata([tuple(pt) for pt in pts],[],faces)
        for poly in mesh.polygons:poly.use_smooth=len(poly.vertices)==4
        mesh.update()
    def lathe(ob,x,y,z,profile):
        pts=[(x+dx,y+r*math.cos(j*math.tau/40),z+r*math.sin(j*math.tau/40))
             for dx,r in profile for j in range(40)]
        repack(ob,pts,d.grid_faces(len(profile),40,caps=True))
    for i,aft in enumerate(moving):
        low,high=bounds(aft)
        x,y,z=high.x,(low.y+high.y)*.5,(low.z+high.z)*.5
        def nearest(pool):
            item=min(pool,key=lambda ob:abs(ob.data.vertices[0].co.y-y))
            pool.remove(item)
            return item
        fore,bar=nearest(fixed),nearest(rails)
        key=aft['joint']
        rig=d.RIG[key]
        rot=Matrix.Rotation(rig['angle'],3,Vector(rig['axis']))
        tip=Vector((x,y,z))
        pv=Vector(rig['pivot'])
        end=pv+rot@(tip-pv+Vector(aft.get('slide',(0,0,0))))+Vector(rig.get('travel',(0,0,0)))
        stroke=x-end.x
        assert .08<stroke<1.65,(key,stroke)
        # Cosine-spaced circular sections replace the coarse, straight cone.
        area=factor.get(model,factor.get(model[:3],1))*(1.092-.145*abs(y)/span)
        rscale=min(1.,area**.5)
        lathe(fore,x+.06,y,z,[(u*max(.86,area),r*rscale) for u,r in
              [(1.10,.016),(1.087,.045),(1.042,.079),(.968,.108),(.838,.143),
               (.675,.17),(.488,.19),(.343,.195),(.205,.192),(.089,.184),(0,.174)]])
        lathe(aft,x,y,z,[(-u*area,r*rscale) for u,r in
              [(0,.17),(.112,.177),(.226,.181),(.365,.18),(.517,.165),(.689,.141),
               (.87,.109),(1.012,.078),(1.124,.049),(1.187,.026),(1.21,.009)]])
        # Axis through the front pocket. Keep the rear tip well within the
        # tapered cover, even when the flap rises midway through the stroke.
        guide='rail_'+key+'_'+str(i)
        slide(guide,'flaps','wing',(-stroke,0,0))
        bar['joint']=guide
        bar.parent=d.RIG[guide]['object']
        bar.matrix_parent_inverse=bar.parent.matrix_world.inverted()
        zrail=z+(.012 if model=='b744' else .045)
        lathe(bar,x,y,zrail,[(stroke+.164,.026),(stroke+.144,.031),(-.105,.031),(-.119,.023)])
        # A hollow guide at the fixed end, with a separate retaining lip.
        d.revolve('Guide bush',(x,y,zrail),[(-.134,.054),(-.068,.055),(-.049,.046),
                  (-.049,.036),(-.134,.036),(-.134,.054)],'graphite','wing',sides=32)


def sync_tracks(model):
    """Keep telescoping rails, flap skins and entry hinges on the same timeline."""
    if model not in WIDE|NARROW|QUADS:return
    import bpy
    from transport_parts import linear_gear_motion
    scene=bpy.context.scene
    flap=[(1,0),(50,1),(97,.61),(135,0)] if model in QUADS else [(1,0),(61,1),(121,0)]
    doors=[(1,0),(121,0),(142,1),(160,1),(181,0)]
    for key,r in d.RIG.items():
        if r['channel'] not in ('flaps','cabin_doors'):continue
        ob=r['object']
        if 'travel' in r:
            for frame,value in (flap if r['channel']=='flaps' else doors):
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*value
                ob.keyframe_insert('location',frame=frame)
        linear_gear_motion(ob)
    for ob in d.OBJECTS:
        if 'slide' not in ob or d.RIG[ob['joint']]['channel']!='flaps':continue
        ob.animation_data_clear()
        for frame,value in flap:
            ob.location=Vector(ob['slide'])*value
            ob.keyframe_insert('location',frame=frame)
        linear_gear_motion(ob)
    scene.frame_set(1)
