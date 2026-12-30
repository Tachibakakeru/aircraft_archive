"""Open the lower wing and centre body of the small retractable aircraft.
Blender coordinates in metres; no mesh booleans or runtime clipping masks.
"""
import bmesh
from mathutils import Vector
from math import cos, sin, pi, radians as rad


def recess(ob, lower, upper):
    # Bisect the source polygons at the jambs before removing the interrupted
    # portions. Test bounding boxes first: most loft strips are well away.
    lo, hi = Vector(lower), Vector(upper)
    bbox = ob.bound_box
    if any(max(v[i] for v in bbox) <= lo[i] or min(v[i] for v in bbox) >= hi[i]
           for i in range(3)):
        return
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for i in (0, 1, 2):
        normal = Vector((0, 0, 0))
        normal[i] = 1
        for bound in (lo, hi):
            if not min(v[i] for v in bbox) < bound[i] < max(v[i] for v in bbox):
                continue
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                                   dist=1e-6, plane_co=bound, plane_no=normal)
    def inside(p):
        return all(lo[i] < p[i] < hi[i] for i in range(3))
    cut = [f for f in bm.faces if inside(f.calc_center_median())]
    if cut:
        bmesh.ops.delete(bm, geom=cut, context='FACES')
        assert bm.faces, ob.name
        bm.to_mesh(ob.data)
        ob.data.update()
    bm.free()


def mouth(radius, track, height, wide):
    # Round tyres sweep an almost circular footprint inboard, leaving a
    # narrower slot out to the trunnion. Preserve the skin above both.
    hub = track/2 - height + radius
    inner = hub - radius - (.10 if wide else .059)
    outer = hub + radius + (.156 if wide else .126)
    end = track/2 + (max(.29,.736*radius+.036) if wide else .146)
    a = radius + .052
    b = .66*radius
    return inner,outer,end,a,b


def main_bay(objects, side, station, nose_station, radius, track, height, wide, wp, chord, mesh):
    inner,outer,end,a,b=mouth(radius,track,height,wide)
    roof = height + (.68 if wide else .298)*radius + .047
    for half, y0, y1 in ((a, inner, outer), (b, outer, end)):
        l, r = sorted((side*y0, side*y1))
        for ob in objects:
            recess(ob, (station-half, l, -1), (station+half, r, roof))
    top = [(a,inner),(a,outer),(b,outer),(b,end),(-b,end),(-b,outer),(-a,outer),(-a,inner)]
    verts = []
    faces = []
    for j, (x0,y0) in enumerate(top):
        x1,y1 = top[(j+1)%len(top)]
        for n in range(6):
            dx = x0+(x1-x0)*n/6
            y = y0+(y1-y0)*n/6
            lead,w,z = chord(y)
            f = (nose_station - dx - lead)/w
            assert 0 < f < 1
            keel = wp(y,f,side,-1).z
            verts.extend([(station+dx,side*y,keel),(station+dx,side*y,roof)])
    for i in range(0,len(verts),2):
        k=(i+2)%len(verts)
        faces.append((i,k,k+1,i+1))
    faces.append(tuple(range(1,len(verts),2)))
    mesh('Main wheel pocket',verts,faces,'dark','gear',smooth=False)


def fairings(model,side,tag,x,r,track,z,wide,leg,wp,chord,M):
    """Strut shield, sliding lower panel or separate inner door, as fitted."""
    import build_dreamlifter_blender as d
    inner,outer,end,a,b=mouth(r,track,z,wide)
    hub=track/2-z+r
    paired=(wide and model!='pc24') or model=='hondajet'
    telescopes=model.startswith('tbm')
    def depth(y,dx=0):
        lead,w,_=chord(y)
        return z-wp(y,(M-dx-lead)/w,side,-1).z
    # Use a separate, parallel hinge under the lower skin. A rigid shield
    # rotating about the axle trunnion would sweep through the outer rib.
    off=max((.68 if wide else .298)*r+.053,
            max(depth(y,dx) for y in (inner,hub,outer,end) for dx in (-a,0,a))+.024)
    floor=z-off
    # Blend the curved lower skin into the door seat.  A flat lid needs
    # support all around its rim, especially on a thin double-wheel wing.
    # The ledge remains outside the aperture while the doors cycle.
    rim = []
    stations = [(a,inner,1,-1),(a,outer,1,1),(b,outer,1,1),(b,end,1,1),
                (-b,end,-1,1),(-b,outer,-1,1),(-a,outer,-1,1),(-a,inner,-1,-1)]
    for i,(dx0,y0,sx0,sy0) in enumerate(stations):
        dx1,y1,sx1,sy1 = stations[(i+1)%len(stations)]
        for n in range(10):
            t = n/10
            dx, y = dx0+(dx1-dx0)*t, y0+(y1-y0)*t
            sx, sy = sx0+(sx1-sx0)*t, sy0+(sy1-sy0)*t
            delta = max(.024,z-depth(y,dx)-floor)
            width = min(.215,delta*.88+.026)
            row=[]
            for m in range(10):
                # Quarter-round fillet tangential to the skin. Keep the
                # upper flange buried in the nominal wing by a few mm.
                u = pi*m/18
                shift = .003 + width*(1-cos(u))
                py = y + sy*shift
                px = dx + sx*shift
                lead,c,_ = chord(py)
                px = max(px,M-lead-.689*c) if dx<0 and dx>M-lead-.689*c else px
                px = min(px,M-lead-.012*c) if dx>0 and dx<M-lead-.012*c else px
                top = z-depth(py,px)+.009
                pos = floor + .005 + (top-floor-.005)*sin(u)
                row.append((x+px,side*py,pos))
            rim.append(row)
    d.mesh('Main wheel pocket cove '+tag,[v for ring in zip(*rim) for v in ring],
           d.grid_faces(len(rim[0]),len(rim),True,False),'white','gear')
    k='outer_shield_'+tag
    d.joint(k,(x,side*end,floor),(1,0,0),-side*rad(90),'gear','gear',
            motion=d.RIG[leg]['motion'])
    def shoe(name,key,rect,gap=0,shift=0):
        pts=[(x+dx,side*(end+gap),floor-(end-y)+shift) for dx,y in rect]
        d.extrude(name+' '+tag,pts,(0,.009,0),'control','gear',key)
    # 750: split the two leaves inboard of the inner tyre, for its full sweep.
    if model in ('c750','c750p'):outer=min(outer,track/2-1.08*r)
    toe=outer+.008 if paired or telescopes else max(hub+.51*r,end-floor+.073)
    top=end-.005
    rect=[(-b,top),(b,top),(b,toe),(-b,toe)]
    if model in ('cj1','cj2','cj3','cj4'):
        # A short, raked leg shield leaves most of the wheel visible.
        toe=max(toe,end-floor+.83*r)
        rect=[(-.49*b,top),(b,top),(.51*b,toe),(.04*b,toe+.236*r),
              (-.43*b,toe+.337*r),(-b,toe+.355*r)]
    shoe('Leg shield',k,rect)
    if paired:
        k='inner_door_'+tag
        d.joint(k,(x,side*inner,floor),(1,0,0),-side*rad(85),'gear','gear',
                motion=[(0,0),(.165,1),(.85,1),(1,0)])
        pts=[(x+dx,side*y,floor) for dx,y in [
            (-a,inner),(a,inner),(a,outer),(-a,outer)]]
        d.extrude('Sequenced inner door '+tag,pts,(0,0,.009),'control','gear',k)
    elif telescopes:
        travel=max(.84*r,end-inner-floor+.116)
        child='lower_shield_'+tag
        d.joint(child,(0,0,0),(1,0,0),0,'gear','gear',parent=k,
                motion=[(0,0),(.22,0),(.72,1),(1,1)])
        d.RIG[child]['travel']=(0,0,-travel)
        shoe('Sliding shield',child,[(-a,inner),(a,inner),(a,outer),(-a,outer)],.013,travel)
    else:
        # With an exposed tyre the wheel opening has a radiused lip.
        # Blend the rectangular spar cuts into a horseshoe in plan.
        rows=[]
        for n in range(37):
            u=pi*n/36
            cx,cy=cos(u),-sin(u)
            distance=min(a/max(abs(cx),.001),(hub-inner)/max(-cy,.001))
            rows.append([(x+cx*length,side*(hub+cy*length),z-off) for length in (r+.034,distance)])
        d.mesh('Wheel arch',[v for row in rows for v in row],
               d.grid_faces(len(rows),2,False,False),'control','gear')
