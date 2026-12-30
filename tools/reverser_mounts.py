"""Fixed nozzle side beams, hinge bosses and moving ears for target doors.
Run from export_model, after per-aircraft nozzle rescaling. No geometry is
attached to a throttle, an RPM joint, or to the opposite moving door.
"""
from math import cos,sin,tau
from mathutils import Vector
import build_concorde_blender as c

NAMES=('Target door bucket_', 'Reverse deflector', 'Reverser bucket', 'Ejector bucket', 'Core reverser')
TARGETS='c750 c750p citation citationxls citationlat citationlong g400 g500 g600 g700 g800 cl3500 global5500 global6500 global7500 global8000'.split()
CLASSICS='b721 b721c b721qc b727 b722a b722f b701 b702 b703 b704 b701b b707 b703c b717 dc91 dc92 dc9 dc94 dc95 md81 md80 md83 md87 md88'.split()
MODELS=TARGETS+CLASSICS

def fit(k):
    if k not in MODELS:return
    leaves=[ob for ob in c.OBJECTS if ob.get('joint') and ob.name.startswith(NAMES)]
    assert len(leaves) in (4,6,8),(k,len(leaves))
    # The 717's old half-length stays and the business jets' loose rotating
    # stub pins are replaced by one continuous fixed structure per side.
    import bpy
    for ob in c.OBJECTS[:]:
        if ob.name.startswith('Bucket pin') or (k=='b717' and ob.name.startswith('Bucket hinge')):
            c.OBJECTS.remove(ob)
            bpy.data.objects.remove(ob,do_unlink=True)
    trim=c.material('Reverser bearing steel',(.27,.305,.348),.54)
    silver=c.material('Reverser pin face',(.64,.68,.71),.56)
    dark=c.material('Reverser recessed socket',(.052,.069,.09),.28)
    enamel=c.material('Reverser side fairing',(.77,.81,.86),.17)
    before=len(c.OBJECTS)
    for ob in leaves:
        j=ob['joint']
        joint=c.RIG[j]
        axis=Vector(joint['axis']).normalized()
        fwd=Vector((1,0,0))
        up=fwd.cross(axis)
        piv=Vector(joint['pivot'])
        sign=1 if joint['angle']<0 else -1
        v=[v.co-piv for v in ob.data.vertices]
        r=max(abs(p.dot(axis)) for p in v)
        nose=max(p.x for p in v)/r
        isjet=k in TARGETS
        douglas=ob.name.startswith('Reverser bucket') and k!='b717'
        # Use the actual separation of upper and lower pin axes (0 on 750).
        mate=next(a for a in leaves if a is not ob and
                  (Vector(c.RIG[a['joint']]['pivot'])-piv).length<r*.5)
        offset=(piv-Vector(c.RIG[mate['joint']]['pivot'])).dot(up)/(2*r)
        for side in (-1,1):
            def p(x,y,z=0):
                return piv+r*(x*fwd+side*y*axis+z*up)
            def cylinder(name,start,end,radius,material,leaf=None):
                c.rod('TR '+name,start,end,radius*r,material,'engine',leaf,20)
            if sign>0 and not douglas:
                # Oval fairing on the stationary nozzle. Buried forward root
                # flares out before the moving shell and encloses the pin.
                profile=[(nose+.38,.934,.023,.036),(nose+.241,1.007,.058,.081),
                         (nose+.095,1.057,.052,.087),(nose+.008,1.066,.052,.086),
                         (nose*.70,1.065,.055,.082),(.32,1.061,.051,.081),
                         (.096,1.061,.051,.105),(.003,1.06,.05,.109),
                         (-.074,1.06,.045,.077),(-.098,1.06,.021,.028)]
                n=24
                pts=[p(x,y+w*cos(tau*i/n),h*sin(tau*i/n)-offset)
                     for x,y,w,h in profile for i in range(n)]
                faces=[(a,a+n,b+n,b) if side>0 else (a,b,b+n,a+n)
                       for row in range(len(profile)-1) for i in range(n)
                       for a,b in [(row*n+i,row*n+(i+1)%n)]]
                caps=[list(range(n)),list(range(len(pts)-1,len(pts)-1-n,-1))]
                faces.extend(caps if side>0 else [z[::-1] for z in caps])
                c.mesh('TR carrier beam',pts,faces,enamel if isjet else trim,'engine')
                cylinder('jack housing',p(nose+.17,1.075,-offset),p(.57,1.076,-offset),.049,trim)
                cylinder('jack rod',p(.57,1.076,-offset),p(.077,1.076,-offset),.027,silver)
                cylinder('bearing',p(0,1.003,-offset),p(0,1.119,-offset),.104 if isjet else .113,trim)
                cylinder('bearing inset',p(0,1.118,-offset),p(0,1.126,-offset),.079,dark)
            if not douglas:
                if sign>0 or abs(offset)>.001:
                    cylinder('axle cap',p(0,1.124),p(0,1.136),.048 if isjet else .029,silver)
            # Carry the fork on the leaf. The outboard face runs against the
            # fixed side bearing with a small mechanical clearance. For DC-9
            # and MD-80 retain their original stang and canted hinge geometry.
            yend=(.933 if k.startswith("md") else .917) if douglas else .999
            x=max(min(z.x for z in v)/r+.052,.127)
            nearest=min((t for t in v if t.dot(axis)*side>0),
                        key=lambda t:(t.x/r-x)**2+(t.dot(up)/r-sign*.104)**2)
            foot=piv+nearest
            out=p(.081,yend-.026,sign*.102)
            bx=.039 if isjet else 0
            tip=p(bx,yend-.026,sign*(.032 if isjet else .012))
            cylinder('door fork',foot,out,.024,trim,j)
            cylinder('door lug',out,tip,.026,trim,j)
            cylinder('bush',p(bx,yend-.061,sign*(.032 if isjet else .012)),
                     p(bx,yend,sign*(.032 if isjet else .012)),.027,silver,j)
    for ob in c.OBJECTS[before:]:ob['modelLabel']=True
    bpy.context.view_layer.update()
