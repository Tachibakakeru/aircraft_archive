"""Blender utilities shared by the rotor and sailplane display models."""
import math
from math import pi, tau, sin, cos, radians as rad
import bpy
from mathutils import Vector, Matrix
import build_dreamlifter_blender as d
from build_dreamlifter_blender import joint, c, mesh, grid_faces, tr

def span(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]

def reset(length,paint):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d.RIG.clear()
    d.OBJECTS.clear()
    d.BY_NAME.clear()
    d.M.clear()
    c.SCALE = 12/length
    palette=dict(white=(.903,.938,.97), silver=(.43,.51,.58),gold=(1,.65,.08),
                 ink=(.038,.065,.105),dark=(.012,.018,.024),glass=(.025,.115,.178),
                 smoke=(.043,.081,.124),red=(.92,.027,.02), green=(.025,.48,.29),
                 amber=(1,.45,.012),blue=(.035,.215,.52),coral=(.71,.046,.058))
    palette['paint']=palette[paint]
    for k,v in palette.items():
        d.M[k]=c.material(k,v,.6 if k=='silver' else .24 if k=='glass' else .08)

def rod(name,a,b,r,mat,part,key=None,n=14):
    return c.rod(name,a,b,r,d.M[mat],part,key,n)

def strip(name,rows,mat,part,key=None,closed=False,caps=False):
    return mesh(name,[v for row in rows for v in row],grid_faces(len(rows),len(rows[0]),closed,caps),mat,part,key)

def oval(name,center,r,mat,part,key=None):
    x,y,z=center
    return strip(name,[[(x+r[0]*sin(t),y+r[1]*cos(t)*cos(a),z+r[2]*cos(t)*sin(a))
                  for a in span(0,tau,28)[:-1]] for t in span(-1.55,1.55,18)],mat,part,key,True,True)

def tube(name,pts,r,mat,part,key=None):
    for a,b in zip(pts,pts[1:]):
        rod(name,a,b,r,mat,part,key)

def tire(name,pt,r,w,key,part='gear',sides=32):
    x,y,z=pt
    strip(name,[[(x+r*s*cos(a),y+w*f,z+r*s*sin(a)) for a in span(0,tau,sides)[:-1]]
                for s,f in [(1,0),(.987,.29),(.88,.49),(.61,.51),(.49,.47),
                            (.48,-.47),(.61,-.51),(.88,-.49),(.987,-.29),(1,0)]],
          'dark',part,key,True)
    rod('Wheel hub',(x,y-w*.51,z),(x,y+w*.51,z),r*.54,'silver',part,key,24)
    rod('Wheel axle',(x,y-w*.57,z),(x,y+w*.57,z),r*.22,'ink',part,key)

def foil(name,stations,along,up,mat,part,key=None,tc=.115):
    # Section definitions: quarter-chord point, chord. Rounded leading edge.
    us=span(0,tau,28)[:-1]
    def section(p,ch,t):
        f=.5-.5*cos(t)
        h=max(.002,d.naca(f,tc)) if abs(sin(t))>1e-6 else 0
        return Vector(p)+Vector(along)*(ch*(f-.25))+Vector(up)*(ch*h*(1 if t<pi else -1))
    strip(name,[[section(p,ch,t) for t in us] for p,ch in stations],mat,part,key,True,True)

def patch(name,fn,s0,s1,t0,t1,mat,part,key=None,off=0,ns=12,nt=12):
    return strip(name,[[fn(s,t,off) for t in span(t0,t1,nt)] for s in span(s0,s1,ns)],mat,part,key)

def pane(name,fn,quad,part,key=None,color='glass',radius=.14,off=.017):
    """Rounded corners on a curved surface; seal and inner glazing share the hinge."""
    q=list(map(Vector,quad))
    center=sum(q,Vector((0,0)))/len(q)
    loop=[]
    for i,b in enumerate(q):
        a=b.lerp(q[i-1],radius)
        e=b.lerp(q[(i+1)%len(q)],radius)
        loop.extend(a.lerp(b,t).lerp(b.lerp(e,t),t) for t in span(0,1,5))
        loop.extend(b.lerp(q[(i+1)%len(q)],t) for t in span(radius,1-radius,8)[1:-1])
    for sign in ([1,-1] if key else [1]):
        for suffix,material,rings in [(' rim','ink',[(1,off-.004),(.91,off+.002)]),
                        (' pane',color,[(k,off+.004) for k in (.92,.82,.68,.52,.36,.2,.08,.001)])]:
            strip(name+suffix,[[fn(*center.lerp(v,f),sign*h) for v in loop] for f,h in rings],material,part,key,True)

def spin(key,center,axis,rpm,part):
    joint(key,center,axis,0,None,part)
    d.RIG[key]['rpm']=rpm
    d.RIG[key]['object']['demo_rpm']=rpm

def slide(key,channel,part,delta,parent=None,motion=None):
    joint(key,(0,0,0),(0,0,1),0,channel,part,parent=parent,motion=motion)
    d.RIG[key]['travel']=delta

def demo():
    bpy.context.scene.render.fps=60
    for k,r in d.RIG.items():
        ob=r['object']
        ob.animation_data_clear()
        ch=r['channel']
        if 'rpm' in r:
            # keyframe_joint converts rpm to radians per second at 60 fps.
            # Index the electric prop vertically before retracting the arm.
            track=[(0,0),(1,60/abs(r['rpm'])),(4,60/abs(r['rpm']))] if k=='prop' else [(0,0),(3,3),(4,3)]
        elif ch=='mast':
            steps=r['motion']
            track=[(0,steps[0][1])]+[(1.1+t,v) for t,v in steps]+[(3.9-t,v) for t,v in reversed(steps)]
        elif ch in ('cabin_doors','crew_door','service_door','cargo_aft','canopy'):
            track=[(0,0),(3,0),(3.5,1),(4,0)]
        elif ch=='gear':
            steps=r.get('motion',[(0,0),(1,1)])
            track=steps+[(2.5-t,v) for t,v in reversed(steps)]
        else:
            track=[(0,0),(.8,1),(1.9,-1 if ch in ('yaw','ailerons','elevators','rudder') else .4),(2.7,0)]
        c.keyframe_joint(r,track)
        if 'travel' in r:
            for t,v in track:
                ob.location=Vector(r['pivot'])+Vector(r['travel'])*v
                ob.keyframe_insert('location',frame=1+60*t)
    return 241

def finish(id,src,anchors,labels,opts):
    prepare_skin()
    ctrls=[(k,tr(*val),-1 if k in ('yaw','ailerons','elevators','rudder') else 0) for k,val in labels.items()
           if any(r['channel']==k for r in d.RIG.values())]
    return d.export_model(id,id,'SKY ARCHIVE / '+src,ctrls,anchors,demo,takeoff=opts)


def prepare_skin():
    # Merge only co-located points inside each component. Never weld across
    # door boundaries, bearing surfaces or material boundaries.
    import bmesh
    for ob in d.OBJECTS:
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.000003)
        bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.000002)
        assert bm.faces, ob.name
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        bm.to_mesh(ob.data)
        bm.free()
