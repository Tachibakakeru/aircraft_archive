"""Commuter, utility and executive cabins. See models/blender/ga-commute.md.

All dimensions in metres. Front panel faces +Z. The crew bulkhead is at
z=.72, with the cabin stations measured aft of it. No image textures.
"""
from math import pi, sin, cos, radians, tau
from typing import NamedTuple

from executive_interiors import Parts, PALETTE, arc

PALETTE.update(
    cmCloud=(.815,.856,.883), cmSlate=(.116,.136,.158),
    cmMarine=(.044,.105,.216), cmSky=(.108,.249,.413),
    cmHide=(.469,.211,.071), cmCoal=(.041,.042,.047),
    cmCream=(.772,.674,.544), cmTaupe=(.538,.429,.332),
    cmFlax=(.643,.608,.538), cmPutty=(.407,.4,.365),
    cmBottle=(.108,.213,.154), cmOchre=(.93,.335,.031),
    cmCobalt=(.03,.105,.444), cmParchment=(.848,.807,.739),
    cmTruffle=(.153,.143,.152), cmPearl=(.6,.579,.547),
    cmGin=(.332,.41,.473), cmChestnut=(.102,.052,.037))

SIDES=(-1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
OT='dhc6-400'
SK='c408'
LT='l410ng'
TR='p2012'
ST='p2012stol'
DE='denali'
TEC=(TR,ST)
B=.72


class Section(NamedTuple):
    deck: str
    avionics: str
    w: float                 # half beam
    h: float
    length: float
    roof: float              # flat central ceiling half width
    shoulder: float          # height at the start of the coving
    pilot: float
    cap: float               # glare shield crown
    rake: float
    trim: str
    seat: str
    floor: str


SECTIONS={
    OT: Section('Twin Otter 400','Primus Apex',.875,1.50,5.61,.544,1.205,.397,1.025,.246,'ivory','cmMarine','suede'),
    SK: Section('408 Freighter','G1000 NXi',.98,1.80,7.11,.788,1.744,.439,1.065,.424,'cmCloud','cmTaupe','rubber'),
    LT: Section('L 410 NG','G3000',.935,1.65,6.24,.435,1.221,.452,1.098,.325,'cmParchment','cmTaupe','cmCoal'),
    TR: Section('Traveller Lycoming','G1000 NXi',.735,1.27,4.43,.485,1.082,.351,.883,.31,'shell','cmHide','charcoal'),
    ST: Section('STOL Continental','G1000 NXi',.735,1.27,4.43,.485,1.082,.351,.883,.31,'shell','cmHide','charcoal'),
    DE: Section('Denali Executive','G3000',.8,1.47,5.11,.37,1.093,.38,1.016,.388,'cmCloud','cmTruffle','cmCoal'),
}


def block(a,m,p,size,r=.009,axis=2):
    """Short radiused extrusion. Use pad for the deeper, upholstered parts."""
    i,j=(axis+1)%3,(axis+2)%3
    rings=[]
    for sign in SIDES:
        ring=[]
        for u,v in arc(size[i],size[j],r,3):
            pt=list(p)
            pt[i]+=u
            pt[j]+=v
            pt[axis]+=sign*size[axis]*.5
            ring.append(pt)
        rings.append(ring)
    a.loft(m,rings)


def tube(a,m,points,r,n=8):
    for p,q in zip(points,points[1:]):
        a.rod(m,p,q,r,n)


def ring(a,m,point,r1,r2,axis=2,n=20,half=.004):
    """Open bore with rolled edge, used for columns and air nozzles."""
    rows=[]
    for i in range(n+1):
        t=i*tau/n
        row=[]
        for rad,d in ((r1,-half),(r1,half),(r2,half),(r2,-half)):
            p=list(point)
            p[axis]+=d
            p[(axis+1)%3]+=rad*cos(t)
            p[(axis+2)%3]+=rad*sin(t)
            row.append(p)
        rows.append(row)
    # Adjacent rings are sections of a closed path, not a linear extrusion.
    # Kit.loft determines winding from end caps, so build the strip explicitly.
    strip(a,m,rows)


def strip(a,m,rows,flip=False):
    vs,fs=a.groups[m]
    start=len(vs)
    n=len(rows[0])
    for i,row in enumerate(rows):
        vs.extend(row)
        if i:
            for j in range(n):
                u=start+(i-1)*n+j
                v=start+(i-1)*n+(j+1)%n
                if flip:
                    fs.extend(((u,v+n,v),(u,u+n,v+n)))
                else:
                    fs.extend(((u,v,v+n),(u,v+n,u+n)))


def repeat(o,a,name,stations):
    start=len(o.meshes)
    o.save(a,'Cabin '+name)
    if len(stations)>1:
        for mesh in o.meshes[start:]:
            mesh['repeatZ']=[round(z-stations[0],6) for z in stations]


def port(a,s,side,z0,z1,y0,y1,width,height,r,mat=None,seal='edge'):
    """Open window with real returns. Rectangle webs share the aperture
    sampling, including a point at 45 degrees to reach each outer corner.
    Local +u is aft, +v is up. On the right +u cross +v points inboard.
    """
    w=s.w
    yc=(y0+y1)/2
    zc=(z0+z1)/2
    rings=[]
    for d,inc in ((.02,0),(-.012,0),(-.018,.01),(-.017,.021),(0,.042)):
        rings.append([(side*(w+d),yc+v,zc+u)
                      for u,v in arc(width+2*inc,height+2*inc,r+inc,5)])
    web=[]
    for n,(_,y,z) in enumerate(rings[-1]):
        i,j=divmod(n,5)
        xdir=1 if i in (0,3) else -1
        ydir=1 if i<2 else -1
        if (j<=2 if i%2==0 else j>=2):
            z=zc+xdir*(z1-z0)/2
        if (j>=2 if i%2==0 else j<=2):
            y=yc+ydir*(y1-y0)/2
        web.append((side*w,y,z))
    rings.append(web)
    # The moulded liner curls under the chrome strip. Both edges of the
    # return then share the same coordinate quantisation as the web.
    undercut=[(x+side*.001,y,z) for x,y,z in rings[2]]
    strip(a,mat or s.trim,[undercut,rings[3]],side>0)
    for i,material in enumerate((seal,seal,'chrome',mat or s.trim,mat or s.trim)):
        strip(a,material,rings[i:i+2],side>0)
        if i<4:
            # Give the weatherstrip and bright surround solid shoulders.
            # Quantisation is per material. A thin rolled edge bridges a
            # hairline between independently packed neighbouring contours.
            outer=rings[i+1]
            inside=[(x+side*.003, y+(y-yc)*.003, z+(z-zc)*.003) for x,y,z in outer]
            strip(a,material,[outer,inside],side>0)


def shell(o,k,s):
    """Quarter elliptical crown, shallow kick panels and a raked cockpit."""
    w,h=s.w,s.h
    a=Parts()
    end=B+s.length
    start=-.878+s.rake
    a.box(s.floor,(0,-.022,(end-.92)/2),(2*w,.044,end+.92))
    a.box(s.trim,(0,h+.016,(end+start)/2),(2*s.roof,.032,end-start))
    for side in SIDES:
        curve=[(side*(s.roof+(w-s.roof)*sin(j*pi/28)),
                s.shoulder+(h-s.shoulder)*cos(j*pi/28)) for j in range(15)]
        # One continuous rolled liner, inner and outer skins.
        rows=[]
        for x,y in curve:
            rows.append([(x,y,start),(x,y,end),(x+side*.025,y+.024,end),(x+side*.025,y+.024,start)])
        a.loft(s.trim,rows)
        for z in (B,end-.03):
            tube(a,'edge',[(x,y,z) for x,y in curve],.012)
        # Jamb to the cabin, and padded crew entry.
        a.box('cmSlate',(side*(w+.014),.303,(B+start)*.5),(.028,.606,B-start))
        port(a,s,side,start,B,.606,s.shoulder,B-start-.179,s.shoulder-.728,.073,s.trim,'rubber')
        a.line('charcoal',.028,(side*w,.59,start),(side*w,.59,B),(side*w,s.shoulder,B))
        block(a,'cmSlate',(side*(w-.042),.515,.02),(.076,.095,.422),.036,0)
        block(a,'alloy',(side*(w-.09),.547,-.056),(.025,.024,.173),.01,0)
        a.pin('bezel',side*(w-.049),.559,.151,.029,.006,1)
        # Tapered nose cheeks, each windswept post and the windshield sill.
        a.loft('charcoal',[
            [(side*(x-.018),0,z),(side*x,0,z),(side*x,y,z),(side*(x-.018),y,z)]
            for x,z,y in [(w,start,.606),(w*.89,-.802,s.cap-.132),(w*.77,-.932,s.cap-.07)]])
        p=(side*w,.606,start)
        q=(side*w*.79,s.shoulder+.088,start)
        a.line(s.trim,.044,p,q,(side*s.roof,h,start))
        a.line('bezel',.015,(side*(w-.036),.606,start),(side*(w*.79-.036),q[1],start),
               (side*(s.roof-.036),h,start))
        a.line('charcoal',.036,p,(side*w*.89,s.cap-.132,-.802),(side*w*.77,s.cap-.07,-.932),
               (0,s.cap-.052,-.958))
        # Seal the shoulder-to-header triangles above each corner post.
        points=[(x,y,start) for x,y in curve]+[(q[0],q[1],start)]
        a.loft(s.trim,[[(x,y,z+d) for x,y,z in points] for d in (-.024,0)])
        a.loft(s.trim,[[(x,y,z+d) for x,y,z in [p,q,(side*w,s.shoulder,start)]] for d in (-.024,0)])
        # Padded upper storage and doorway returns.
        if k!=SK:
            inner=.259 if k not in TEC else .172
            block(a,s.trim,(side*(w+inner)/2,h*.447,B),(w-inner,h*.894,.042),.09)
            a.box(s.trim,(side*(inner+.054),h*.898,B),(.122,h*.21,.04))
            a.box('cmSlate',(side*(inner+.034),h*.437,B-.03),(.043,h*.87,.019))
            block(a,'cmSlate',(side*(w+inner)/2,.595,B-.033),(w-inner-.135,.261,.026),.04)
    a.box('charcoal',(0,.414,-.941),(1.61*w,.835,.06))
    a.line(s.trim,.033,(0,s.cap-.065,-.944),(0,h,start))
    a.line('rubber',.014,(0,s.cap-.066,-.911),(0,h,start+.034))
    # A pair of upper sun visors on the freighter. The narrow overhead
    # strip follows the forward edge of the pilot's window.
    if k==SK:
        for side in SIDES:
            a.line('alloy',.009,(side*.726,h-.017,start),(side*.683,h-.064,start),
                   (side*.31,h-.064,start))
            block(a,'cmSlate',(side*.486,h-.043,start+.064),(.393,.031,.182),.031,1)
            a.pin('red',side*.525,h-.063,start+.116,.01,-.015,1)
    if k in (SK,DE):
        a.line('alloy',.012,(0,h-.063,start+.044),(0,s.cap+.105,-.788))
        for j in (-1,0,1):
            a.pin('amber' if j else 'bezel',j*.013,s.cap+.114,-.78,.005,.009)
    a.box(s.trim,(0,h-.018,start),(s.roof*2,.048,.055))
    a.box('edge',(0,h-.024,B),(s.roof*2,.051,.061))
    o.save(a,'Flight deck windshield and jambs')
    a=Parts()
    block(a,s.trim,(0,h*.49,end),(2*w,h*.995,.053),min(.35,w-s.roof))
    if k!=SK:
        block(a,'edge',(0,h*.49,end-.034),(.67,h*.84,.028),.079)
        block(a,'cmSlate' if k==DE else s.trim,(0,h*.49,end-.054),(.626,h*.806,.02),.067)
        block(a,'chrome',(.23,h*.48,end-.076),(.108,.024,.025))
        for j in range(6):
            a.box('suede',(0,h*.815+j*.011,end-.066),(.286,.005,.005))
    o.save(a,'Cabin aft lining')


def cabin_walls(o,k,s,openings,windows,light_y,win):
    """Upper hinged freight doors or a split hatch. Door gaps also isolate
    the fixed reveals from the hinge barrel at full travel.
    """
    w=s.w
    end=B+s.length
    for side in SIDES:
        a=Parts()
        spans=[(B,end)]
        if side<0:
            z0,z1,kind=openings
            spans=[(B,z0),(z1,end)]
            length=z1-z0
            z=(z0+z1)/2
            top=s.shoulder
            lower=kind in ('stairs','split')
            split=kind=='split'
            mid=.551 if split else top
            # Leave room below a raised cargo door in the crown return.
            for upper,low,high in ([(False,.033,mid-.009),(True,mid+.009,top-.025)] if split
                                   else [(not lower,.035,top-.022)]):
                door=Parts()
                y=(low+high)/2
                depth=high-low
                if split and upper:
                    port(door,s,-1,z0+.016,z1-.016,low,high,.423,.281,.131)
                else:
                    block(door,s.trim,(-w,y,z),(.035,depth,length-.036),.033,0)
                if upper:
                    for delta in SIDES:
                        zz=z+delta*(length/2-.077)
                        door.box('alloy',(-w+.023,y,zz),(.015,depth-.074,.02))
                        block(door,'cmSlate',(-w+.042,low+.107,zz),(.045,.117,.043),.01,0)
                    if not split:
                        door.box('cmBottle' if k==SK else 'edge',(-w+.022,depth*.65,z),(.015,.058,length-.061))
                        for n in range(3 if k==LT else 5):
                            zz=z0+.177+(length-.354)*n/(2 if k==LT else 4)
                            block(door,'rubber',(-w+.03,low+.115,zz),(.029,.044,.095),.017,0)
                            door.line('chrome',.01,(-w+.05,low+.115,zz-.03),(-w+.05,low+.115,zz+.03))
                    pivot=(-w-.027,high,z)
                    angle=-radians({SK:101,LT:87,TR:103,ST:103}[k])
                else:
                    count=2 if split else 4
                    for n in range(count):
                        yy=low+depth*(n+.5)/count
                        block(door,'alloy',(-w+.072,yy,z),(.122,.034,length-.152),.011,1)
                        door.box('rubber',(-w+.076,yy-.02,z),(.109,.008,length-.169))
                        for i in SIDES:
                            door.box('chrome',(-w+.075,yy+i*.016,z),(.113,.004,length-.167))
                    for i in SIDES:
                        door.box('cmSlate',(-w+.076,y,z+i*(length*.5-.077)),(.122,depth-.075,.032))
                    pivot=(-w-.027,low,z)
                    angle=radians(139 if split else (152 if k==OT else 143))
                channel='cargo_aft' if k==SK else 'cabin_doors'
                o.joint(door,'Cabin '+('raising hatch' if upper else 'boarding stair'),channel,pivot,Z,angle)
            for zz in (z0-.012,z1+.012):
                a.box('alloy',(-w+.004,top*.5,zz),(.036,top,.02))
            a.box('rubber',(-w+.004,top-.005,z),(.032,.012,length))
        width,height,r=win
        for start,stop in spans:
            a.box('edge',(side*(w-.01),.061,(start+stop)*.5),(.024,.098,stop-start))
            panes=[z for z in windows if start<z-width/2-.046 and z+width/2+.046<stop]
            if not panes:
                a.box(s.trim,(side*(w+.013),s.shoulder/2,(start+stop)/2),(.026,s.shoulder,stop-start))
                continue
            bottom=light_y-height/2-.06
            a.box(s.trim,(side*(w+.013),bottom/2,(start+stop)/2),(.026,bottom,stop-start))
            a.box('edge',(side*(w-.009),bottom-.019,(start+stop)/2),(.023,.033,stop-start))
            cuts=[start]+[(p+q)/2 for p,q in zip(panes,panes[1:])]+[stop]
            for p,q in zip(cuts,cuts[1:]):
                # Equal sill and lintel depth fixes the optical centre.
                top=2*light_y-bottom
                port(a,s,side,p,q,bottom,top,width,height,r)
                a.box(s.trim,(side*(w+.013),(top+s.shoulder)/2,(p+q)/2),
                      (.026,s.shoulder-top,q-p))
            if k==OT:
                for i in range(int((stop-start)/.057)):
                    a.box('grey',(side*(w-.005),bottom*.51,start+.028+i*.057),(.011,bottom-.138,.013))
        o.save(a,'Cabin '+('port' if side<0 else 'starboard')+' reveals')


def rotary(a,x,y,z,r=.01):
    a.pin('alloy',x,y,z,r*1.16,.005)
    a.pin('bezel',x,y,z+.004,r,.018)
    a.box('ivory',(x,y+r*.46,z+.023),(.002,r*.82,.002))


def array(a,x,y,z,n,m,step=.022,pitch=.022,kind='key'):
    for i in range(n):
        for j in range(m):
            u=x+step*(i-(n-1)/2)
            v=y+pitch*(j-(m-1)/2)
            if kind=='switch':
                a.pin('alloy',u,v,z,.007,.005)
                a.rod('chrome',(u,v,z+.005),(u,v+.006,z+.023),.003,7)
                a.box('ivory',(u,v-.01,z+.002),(.012,.002,.002))
            else:
                a.box('charcoal' if j or kind=='key' else 'cmSlate',(u,v,z+.004),(step*.81,pitch*.7,.008))
                a.box('ivory',(u,v,z+.008),(step*.41,.0016,.002))


def panel_screen(o,a,kind,x,y,z,w,h,keys=False):
    o.display(a,kind,x,y,z,w,h)
    if keys:
        for sign in SIDES:
            u=x+sign*(w/2+.022)
            a.box('bezel',(u,y,z-.015),(.025,h+.023,.028))
            for j in (-1,1):
                rotary(a,u,y+j*(h/2-.016),z-.002,.009)
            array(a,u,y,z-.002,1,5,.017,(h-.054)/5)
        array(a,x,y-h/2-.007,z-.002,11,1,w/11,.011)


def eyebrow(a,x,y,z,width):
    block(a,'bezel',(x,y,z-.004),(width,.052,.018))
    for i in (-.413,-.25,.25,.413):
        rotary(a,x+width*i,y,z+.005,.012)
    array(a,x,y,z+.005,5,2,width*.063,.019)
    for sign in SIDES:
        for n in range(2):
            a.box(('red','amber')[n],(x+sign*(width*.5+.027+n*.029),y,z),(.023,.025,.015))


def face(o,k,s):
    a=Parts()
    f=-.615
    c=s.pilot
    cap=s.cap
    top=cap-.137
    w={OT:.724,LT:.799,SK:.81,TR:.664,ST:.664,DE:.711}[k]
    panel='grey' if k==OT else 'charcoal'
    # The panel is an extrusion of its section from one chine to the other.
    profile=[]
    for u in range(-20,21):
        t=u/20
        y=cap-(.204 if k in (LT,SK) else .149)*abs(t)**4
        if k in TEC:
            y-=.046*min(1,max(0,(abs(t)-.247)*11))
        x=w*t
        profile.append((x,y))
    a.loft(panel,[[(x,.405,-.914),(x,y,-.914),(x,y,f),(x,.405,f)] for x,y in profile])
    a.loft('cmParchment' if k==LT else panel,
           [[(x,y-.113,-.832),(x,y,-.832),(x,y,f+.009),(x,y-.113,f+.009)] for x,y in profile])
    a.loft('rubber',[[(x,y-.008,-.908),(x,y+.012,-.908),(x,y+.012,f+.069),(x,y-.008,f+.069)]
                     for x,y in profile])
    tube(a,'bezel',[(x,y,f+.069) for x,y in profile],.011)
    z=f+.038
    from deck548 import variant, avionics
    if variant(o) in ('dhc6300g','l410uvp'):
        avionics(o,a,variant(o),c,f,z)
    elif k==OT:
        # Honeywell four-display T and the two independent radio strips.
        for side in SIDES:
            panel_screen(o,a,'pfd',side*c,cap-.193,z,.236,.171,True)
            block(a,'bezel',(side*c,cap-.064,f+.018),(.204,.051,.019))
            array(a,side*c,cap-.064,f+.028,9,2,.021,.018)
            array(a,side*c,.602,f,7,3,.041,.036,'switch')
            rotary(a,side*.643,.824,f,.024)
            # Paired lower radio/lighting knobs with an engraved index arc.
            for n in range(2):
                u=side*(.562+.057*n)
                a.pin('cmSlate',u,.623,f,.025,.009)
                rotary(a,u,.623,f+.009,.012)
                for j in range(7):
                    t=pi*(.12+j*.126)
                    a.rod('cmCloud',(u+.018*cos(t),.623+.018*sin(t),f+.01),
                          (u+.024*cos(t),.623+.024*sin(t),f+.01),.0013,5)
        panel_screen(o,a,'nav',0,cap-.181,z,.232,.164)
        panel_screen(o,a,'sys',0,cap-.383,z,.232,.164)
        panel_screen(o,a,'standby',-.187,.904,z,.064,.066)
        array(a,-.186,.734,f,2,4,.033,.039,'switch')
        block(a,'bay',(.185,.725,f+.006),(.067,.18,.023))
        array(a,.185,.726,f+.018,3,7,.017,.023)
        clock(a,.186,.9,f+.009,.038)
        eyebrow(a,0,cap-.045,f+.022,.244)
    elif k==LT:
        for side in SIDES:
            panel_screen(o,a,'pfd',side*c,top-.095,z,.282,.172)
            block(a,'bezel',(side*c,.732,f+.01),(.277,.058,.024))
            array(a,side*c,.732,f+.022,9,2,.027,.02)
            rotary(a,side*.671,.759,f,.022)
            array(a,side*.671,.6,f,3,3,.033,.04,'switch')
        panel_screen(o,a,'nav',0,top-.095,z,.28,.172)
        panel_screen(o,a,'standby',-.216,cap-.061,z+.006,.075,.071)
        clock(a,.215,cap-.063,f+.014,.041)
        eyebrow(a,0,cap-.06,f+.02,.256)
        a.box('cmSlate',(.233,.84,f+.009),(.098,.21,.016))
        for j in range(3):
            a.pin('green',.216+.018*j,.915,f+.017,.006,.005)
        block(a,'bezel',(.232,.813,f+.02),(.023,.102,.01))
        gear(o,.232,.775,f+.039)
        # The L 410 has a light brow interrupted by a dark clock and
        # standby recess. Separate the fasteners from the instrument faces.
        for side in SIDES:
            a.box('cmSlate',(side*.216,1.035,f+.01),(.116,.096,.012))
            for i in SIDES:
                for j in SIDES:
                    a.pin('alloy',side*.216+i*.049,1.035+j*.039,f+.016,.004,.006)
        for j in range(5):
            a.box('cmCloud',(.268,.824+j*.014,f+.019),(.019,.003,.004))
    elif k in TEC:
        for side in SIDES:
            panel_screen(o,a,'pfd',side*c,.681,z,.198,.143,True)
            a.pin('rubber',side*.566,.506,f,.046,.021)
            ring(a,'alloy',(side*.566,.506,f+.021),.031,.044)
            if side>0:
                array(a,side*.546,.657,f,3,3,.028,.023)
            # The engine-specific left switch bank replaces, rather than
            # sits on top of, the generic keypad at this station.
            for d in SIDES:
                a.box('alloy',(side*.566,.506+d*.011,f+.024),(.047,.004,.01))
            a.pin('bezel',side*.566,.506,f+.018,.009,.017)
            array(a,side*.362,.466,f,6,2,.029,.023,'switch')
        panel_screen(o,a,'nav',0,.667,z,.211,.171,True)
        panel_screen(o,a,'standby',-.177,.727,z,.045,.066)
        array(a,-.177,.631,f,2,3,.023,.022)
        array(a,.178,.682,f,2,7,.022,.021)
        eyebrow(a,0,.824,f+.02,.234)
        # EEC controls on the Lycoming installation. Conventional mixture
        # and air controls on the Continental model are mounted separately.
        if k==TR:
            block(a,'cmSlate',(-.493,.541,f+.006),(.098,.056,.024))
            block(a,'bezel',(-.553,.683,f+.011),(.11,.131,.019))
            for n in range(2):
                u=-.573+.043*n
                for j in range(3):
                    a.pin('green' if j==1 else 'alloy',u,.645+.026*j,f+.021,.007,.005)
                    a.box('ivory',(u,.635+.026*j,f+.022),(.017,.002,.002))
                block(a,'red',(u,.722,f+.026),(.022,.015,.009))
                for d in SIDES:
                    a.box('cmSlate',(u+d*.016,.722,f+.027),(.006,.031,.025))
                a.pin('alloy',u,.72,f+.029,.005,.013)
            for sign in SIDES:
                a.box('red',(-.493+sign*.023,.541,f+.024),(.025,.029,.018))
                a.pin('green',-.493+sign*.023,.572,f,.005,.009)
        else:
            # The Continental photo shows an outboard test cluster and
            # conventional engine controls, without the TEO check panel.
            block(a,'bezel',(-.535,.664,f+.01),(.089,.088,.022))
            for i in (0,1):
                a.pin('red',-.553+i*.039,.681,f+.022,.008,.007)
                rotary(a,-.553+i*.039,.647,f+.022,.009)
                rotary(a,-.471+.04*i,.529,f,.014)
                a.pin('cmSlate',-.553+i*.039,.681,f+.02,.014,.006)
                for j in range(3):
                    a.box('ivory',(-.471+.04*i,.562+.009*j,f+.003),(.025-j*.005,.003,.004))
                a.pin('chrome',-.553+i*.039,.704,f+.021,.003,.005)
                block(a,'red',(.158+.039*i,.578,f+.015),(.033,.029,.019))
    else:
        sky=k==SK
        dx=.397 if sky else .359
        width=.249 if sky else .298
        for i in (-1,0,1):
            panel_screen(o,a,'pfd' if i else 'nav',i*dx,cap-.222,z,width,.179,sky)
        for sign in SIDES:
            if sky:
                block(a,'bezel',(sign*.197,cap-.222,f+.009),(.052,.204,.023))
                array(a,sign*.197,cap-.219,f+.02,2,8,.019,.019)
                a.pin('red',sign*.197,cap-.309,f+.02,.006,.004)
            x=sign*(.652 if sky else .582)
            for j in range(2):
                a.pin('chrome',x+sign*.037*j,cap-.204-j*.071,f,.031,.02)
                a.pin('charcoal',x+sign*.037*j,cap-.204-j*.071,f+.02,.024,.004)
                ring(a,'alloy',(x+sign*.037*j,cap-.204-j*.071,f+.026),.014,.022)
            array(a,sign*.267,cap-.424,f,4,3,.033,.035,'switch')
            if sky:
                block(a,'cmSlate',(sign*.74,.292,-.398),(.086,.41,.449),.04,0)
                for i in range(8):
                    for j in range(6):
                        a.pin('bezel',sign*.699,.177+j*.038,-.541+i*.04,.01,-sign*.014,0)
        panel_screen(o,a,'standby',-.186,cap-.067,z+.004,.069,.061)
        eyebrow(a,0,cap-.064,f+.019,.193)
        if sky:
            # Guards and illuminated tabs flank the audio strips.
            for d in SIDES:
                for edge in SIDES:
                    a.rod('alloy',(d*.197+edge*.028,.751,f+.019),
                          (d*.197+edge*.028,.943,f+.019),.0035)
                for j in range(5):
                    a.box('cmCloud',(d*.197,.78+j*.038,f+.027),(.007,.003,.003))
                for j in range(4):
                    a.pin('alloy',d*(.611+j*.047),.622,f,.012,.008)
                    a.rod('chrome',(d*(.611+j*.047),.622,f+.009),
                          (d*(.611+j*.047),.639,f+.032),.004)
        else:
            # Denali switch strip and paired bezelled outlets.
            for d in SIDES:
                block(a,'bezel',(d*.565,.639,f+.005),(.116,.052,.015))
                for j in range(3):
                    u=d*(.531+.034*j)
                    block(a,'cmSlate',(u,.641,f+.017),(.026,.035,.015))
                    a.box('cmCloud',(u,.647,f+.026),(.017,.005,.003))
                for j in range(2):
                    u=d*(.582+j*.037)
                    a.pin('bezel',u,cap-.204-j*.071,f+.024,.014,.01)
                    a.box('cmCloud',(u,cap-.204-j*.071,f+.035),(.02,.003,.002))
        if not sky:
            a.box('bezel',(-.169,.569,f+.006),(.019,.115,.014))
            gear(o,-.169,.536,f+.034)
    # Two short pivoting switch bats. The pivot is clear of the escutcheon.
    for i,ch in enumerate(('display','light')):
        x=-w+.071+i*.05
        y=.461 if k in TEC else .563
        a.box('bezel',(x,y,f+.006),(.036,.057,.016))
        a.pin('alloy',x,y,f+.015,.012,.004)
        b=Parts()
        b.line('chrome',.005,(x,y,f+.026),(x,y+.009,f+.064))
        block(b,'cmCloud' if i else 'cmCobalt',(x,y+.009,f+.064),(.021,.015,.016))
        o.joint(b,'Selector '+ch,ch,(x,y,f+.026),X,.57)
    # Independent subpanels leave an exposed fastener line below the glass.
    for side in SIDES:
        if k==OT:
            for n in range(2):
                u=side*(.565+.056*n)
                rotary(a,u,.723,f,.016)
                for j in range(5):
                    t=.25*pi+j*.133*pi
                    a.box('bezel',(u+.022*cos(t),.723+.022*sin(t),f+.002),(.003,.005,.004))
            array(a,side*.18,.519,f,2,3,.025,.022)
            a.box('amber',(side*.613,.875,f+.003),(.024,.026,.012))
        elif k==LT:
            for j in range(3):
                block(a,'bezel',(side*.691,.872-j*.028,f+.008),(.089,.022,.017))
                a.box('ivory',(side*.691,.872-j*.028,f+.018),(.061,.003,.003))
            block(a,'bezel',(side*.344,.531,f+.007),(.186,.129,.017))
            for n in range(4):
                rotary(a,side*(.273+.046*n),.558,f+.016)
                a.box('cmCloud',(side*(.273+.046*n),.534,f+.018),(.025,.003,.002))
            array(a,side*.344,.494,f+.017,6,1,.028,.019)
        elif k in TEC:
            for j in range(4):
                a.pin('grey',side*(.471+.035*j),.611,f,.004,.01)
            for i in SIDES:
                a.box('ivory',(side*.293+i*.025,.537,f+.003),(.033,.004,.002))
                rotary(a,side*.293+i*.025,.521,f,.009)
        else:
            for j in range(3):
                u=side*((.48 if k==SK else .434)+.041*j)
                rotary(a,u,.55,f,.013)
                a.box('ivory',(u,.579,f+.003),(.018,.003,.002))
            array(a,side*.441,.468,f,6,2,.031,.032,'switch')
        for j in range(8):
            u=side*(.153+.059*j)
            a.pin('alloy',u,.415,f,.003,.004)
    o.save(a,'Flight instruments '+s.deck)


def clock(a,x,y,z,r):
    a.pin('bezel',x,y,z,r,.022)
    for i in range(12):
        t=tau*i/12
        a.pin('ivory',x+r*.82*cos(t),y+r*.82*sin(t),z+.022,.0017,.002)
    a.rod('ivory',(x,y,z+.024),(x+.015,y+.018,z+.024),.0017,6)
    a.rod('amber',(x,y,z+.025),(x-.019,y-.006,z+.025),.0013,6)


def gear(o,x,y,z):
    g=Parts()
    g.rod('chrome',(x,y,z),(x,y,z+.048),.006)
    g.pin('rubber',x-.012,y,z+.048,.017,.024,0)
    g.pin('alloy',x-.013,y,z+.048,.01,.026,0)
    o.joint(g,'Wheel selector','gear',(x,y,z),X,0,(0,.064,0))


def wheel(o,k,s):
    a=Parts()
    c=s.pilot
    y={OT:.657,SK:.639,LT:.68,TR:.525,ST:.525,DE:.598}[k]
    z=-.18 if k not in TEC else -.213
    travel={OT:.049,SK:.061,LT:.056,TR:.045,ST:.045,DE:.053}[k]
    span={OT:.139,SK:.153,LT:.148,TR:.133,ST:.133,DE:.144}[k]
    ivory=k in (LT,OT)
    hub='walnut' if k==LT else 'cmCloud' if ivory else ('bezel' if k in TEC else 'alloy')
    # Two stem receivers on a common Y for the Viking. The NG has two
    # separate columns. Keep the moving handwheels on their own roll axes.
    classic = getattr(o,'derivative','')=='dhc6300g'
    if k==OT:
        a.box('cmSlate',(0,.295,z-.111),(.11,.59,.09))
        block(a,'charcoal',(0,y-.128,z-.115),(.174,.194,.112),.026)
        # Classic 300-G has the shallow key shelf, while the 400 carries
        # the deeper Apex keypad on the face of the common column.
        if classic:
            block(a,'cmSlate',(0,y-.119,z-.052),(.168,.164,.027))
            block(a,'bezel',(0,y-.074,z-.029),(.179,.066,.033),.008)
            array(a,0,y-.074,z-.012,10,3,.0158,.017)
            block(a,'grey',(0,y-.155,z-.037),(.105,.029,.009),.004)
            block(a,'ink',(0,y-.157,z-.031),(.089,.014,.004),.003)
        else:
            block(a,'cmSlate',(0,y-.115,z-.05),(.164,.181,.031))
            block(a,'ink',(0,y-.125,z-.031),(.151,.151,.009))
            array(a,0,y-.142,z-.026,8,7,.017,.016)
            for i in SIDES:
                rotary(a,.049*i,y-.059,z-.026,.012)
        for i in SIDES:
            a.line(hub,.049,(0,y-.126,z-.149),(i*c,y,z-.262))
        # The diagonal caution plate is on the captain side only.
        u=(-.113,y-.111,z-.129)
        v=(-.236,y-.072,z-.164)
        a.rod('amber',u,v,.014,12)
        for j in range(9):
            px,py,pz=[start+(end-start)*(.065+j*.106) for start,end in zip(u,v)]
            a.rod('ink',(px-.001,py+.003,pz+.014),(px+.002,py-.005,pz+.014),.0012,6)
    for side in SIDES:
        x=side*c
        if k==LT:
            a.rod('cmSlate',(x,.041,z-.28),(x,y,z-.264),.047)
            a.rod('alloy',(x,.323,z-.273),(x,y,z-.264),.042)
            block(a,'rubber',(x,.038,z-.265),(.135,.071,.164),.027,1)
        if ivory:
            a.pin(hub,x,y,z-.265,.046,.062)
            ring(a,hub,(x,y,z-.149),.023,.039,half=.086)
            ring(a,'alloy',(x,y,z-.066),.021,.041)
            length=.137
        else:
            a.pin('bezel',x,y,-.614,.042,.026)
            ring(a,'cmSlate',(x,y,-.503),.021,.027,half=.088)
            ring(a,'charcoal',(x,y,-.582),.027,.051,half=.009)
            ring(a,'chrome',(x,y,-.419),.021,.03)
            length=.316
        b=Parts()
        b.pin('alloy',x,y,z-length,.017,length+.003)
        if ivory:
            b.pin(hub,x,y,z-.005,.034,.058)
            b.pin('cmSlate',x,y,z+.053,.024,.006)
        else:
            block(b,hub,(x,y-.017,z+.014),(.131,.104,.065),.042)
            block(b,'suede' if k in TEC else 'cmPearl',(x,y-.014,z+.052),(.102,.064,.017),.03)
            b.box('chrome',(x,y-.016,z+.063),(.052,.007,.004))
        for d in SIDES:
            if k==OT:
                path=([(0,-.008),(.031,-.021),(.122,-.071),(.138,-.062)] if classic else
                      [(0,-.015),(.033,-.042),(.061,-.054),(.113,-.071),(.13,-.071),(.143,-.06)])
            elif k==LT:
                path=([(0,-.006),(.041,-.046),(.105,-.057),(.131,-.054),(.146,-.039)]
                      if getattr(o,'derivative','')=='l410uvp' else
                      [(0,0),(.02,-.059),(.061,-.068),(.115,-.069),(.138,-.061),(.146,-.046)])
            elif k in TEC:
                path=[(0,-.033),(.084,-.045),(.12,-.04),(.133,-.015)]
            else:
                path=[(0,-.029),(.059,-.052),(.105,-.056),(span-.01,-.041),(span,-.021)]
            tube(b,hub,[(x+d*u,y+v,z+.022) for u,v in path],.017,10)
            u=x+d*span
            grip='rubber' if k!=LT else hub
            if classic:
                tube(b,grip,[(u,y-.065,z+.022),(u-.003*d,y-.032,z+.03),
                             (u-.009*d,y+.061,z+.047),(u-.013*d,y+.083,z+.049)],.019,16)
                b.pin('cmSlate',u-.015*d,y+.089,z+.079,.013,.003)
            else:
                b.rod(grip,(u,y+path[-1][1]-.005,z+.022),(u-.013*d,y+.083,z+.049),.021,16 if ivory else 12)
            block(b,hub,(u-.016*d,y+.082,z+.049),(.054,.045,.055),.018)
            b.pin('red' if d==side else 'bezel',u-.018*d,y+.088,z+.077,.008,.005)
            if k in (SK,DE):
                b.line('chrome',.004,(x+.034*d,y+.006,z+.064),(x+.078*d,y-.043,z+.043),
                       (x+.115*d,y-.052,z+.042))
                b.pin('charcoal',u-.007*d,y+.071,z+.076,.008,.005)
                b.pin('chrome',u-.018*d,y+.10,z+.054,.009,.014,1)
            if k in TEC:
                b.line('cmCoal',.012,(u-.017*d,y+.085,z+.023),(u-.048*d,y+.086,z+.02))
        if k==LT:
            block(b,'cmSlate',(x,y-.018,z+.072),(.103,.152,.024),.015)
            b.box('alloy',(x,y+.05,z+.085),(.086,.013,.009))
            if side>0 and getattr(o,'derivative','')!='l410uvp':
                b.box('ivory',(x,y-.017,z+.086),(.083,.118,.002))
                for j in range(7):
                    b.box('cmSlate',(x,y+.025-j*.014,z+.088),(.057,.002,.001))
        o.joint(b,'Yoke '+('L' if side<0 else 'R'),'ailerons',(x,y,z),Z,
                -radians({OT:62,LT:67,SK:74,TR:65,ST:65,DE:71}[k]),(0,0,travel))
    o.save(a,'Pedestal '+s.deck+' control supports')


def pedals(o,k,s):
    a=Parts()
    for side in SIDES:
        c=s.pilot*side
        if k==OT:
            # Suspended pedal frames, not floor-mounted arms. A central
            # housing fits between the two moving lower crossbars.
            block(a,'alloy',(c,.185,-.641),(.071,.369,.131),.031,0)
            a.pin('grey',c,.143,-.579,.013,.066)
            a.pin('alloy',c-.194,.381,-.698,.015,.388,0)
            for dx in (-.187,0,.187):
                a.box('cmSlate',(c+dx,.394,-.698),(.018,.039,.042))
        elif k==DE:
            block(a,'bezel',(c,.007,-.617),(.381,.014,.37),.044,1)
        for foot in SIDES:
            x=c+foot*(.084 if k in TEC else (.116 if k==OT else .102))
            z=-.647 if k==LT else -.613
            pivot=(x,.054,z)
            angle=-foot*20
            b=Parts()
            if k==OT:
                pivot=(x,.354,-.698)
                angle=foot*14
                for i in SIDES:
                    dx=x+i*.059
                    b.line('alloy',.01,(dx,.114,-.595),(dx,.179,-.611),(dx,.243,-.648))
                    b.rod('grey',(dx,.245,-.648),(dx,.354,-.698),.01)
                block(b,'grey',(x,.119,-.599),(.126,.065,.032),.014)
                block(b,'alloy',(x,.239,-.65),(.126,.037,.022),.009)
                for j in range(4):
                    b.box('chrome',(x,.097+j*.014,-.582),(.11,.005,.004))
                    b.box('grey',(x,.227+j*.008,-.637),(.108,.003,.003))
                b.pin('alloy',x-.065,.119,-.596,.02,.13,0)
            elif k==DE:
                # A black concertina boot around each short curved stem.
                block(a,'charcoal',(x,.019,z),(.088,.018,.177),.019,1)
                for j in range(4):
                    block(b,'rubber',(x,.052+j*.012,z),(.073-j*.008,.011,.084-j*.009),.009,1)
                b.line('cmCoal',.014,(x,.081,z),(x,.133,z-.017),(x,.201,z+.034))
                b.pin('alloy',x-.027,.149,z-.004,.011,.054,0)
                block(b,'bezel',(x,.202,z+.035),(.119,.068,.031),.016)
                for j in range(5):
                    b.box('cmSlate',(x,.179+j*.011,z+.052),(.106,.005,.006))
            elif k==LT:
                # Tall, separate rectangular pads straddling the yoke column.
                block(a,'cmSlate',(x,.015,z),(.115,.03,.31),.018,1)
                a.box('bezel',(x,.033,z),(.042,.007,.163))
                b.rod('alloy',(x,.059,z),(x,.167,z+.023),.016)
                block(b,'alloy',(x,.185,z+.021),(.098,.141,.031),.012)
                block(b,'charcoal',(x,.186,z+.039),(.08,.121,.014),.008)
                for i in SIDES:
                    for j in range(6):
                        b.box('cmSlate',(x+i*.019,.138+j*.019,z+.049),(.032,.009,.007))
                b.pin('chrome',x-.051,.123,z+.025,.009,.102,0)
            elif k==SK:
                block(a,'bezel',(x,.012,z),(.134,.024,.348),.016,1)
                a.pin('alloy',x-.055,.033,z,.009,.11,0)
                for sign in SIDES:
                    b.rod('charcoal',(x+.037*sign,.059,z),(x+.048*sign,.193,z+.029),.009)
                b.pin('rubber',x-.061,.2,z+.029,.017,.122,0)
                b.pin('chrome',x-.062,.2,z+.029,.01,.124,0)
                block(b,'cmSlate',(x,.147,z+.024),(.111,.042,.022))
            else:
                angle=-foot*15
                block(a,'alloy',(x,.009,z),(.123,.018,.291),.022,1)
                block(a,'bezel',(x,.022,z),(.103,.009,.253),.018,1)
                b.pin('alloy',x-.044,.054,z,.016,.088,0)
                for i in SIDES:
                    u=x+i*.036
                    b.rod('cmSlate',(u,.054,z),(u,.173,z+.033),.01)
                    b.pin('alloy',u-.008,.169,z+.033,.014,.016,0)
                b.rod('alloy',(x,.064,z-.013),(x,.182,z-.022),.012)
                b.rod('chrome',(x,.178,z-.021),(x,.216,z+.016),.006)
                block(b,'alloy',(x,.197,z+.026),(.115,.074,.023),.012)
                for j in range(4):
                    b.box('rubber',(x,.177+.014*j,z+.041),(.102,.008,.01))
                b.pin('charcoal',x-.056,.137,z+.024,.01,.112,0)
            o.joint(b,'Pedal '+str(side)+' '+str(foot),'rudder',pivot,X,radians(angle))
    o.save(a,'Pedestal pedal supports')


def lever(o,a,name,ch,x,y,z,h,size,sweep,finish,style='bar',down=False):
    """Slot, fixed graduations and lever in neutral. Overhead levers descend."""
    sign=-1 if down else 1
    a.box('ink',(x,y+sign*.002,z),(.016,.004,h*1.28))
    for i in range(5):
        a.box('ivory',(x+.012,y+sign*.003,z+h*.262*(i-2)),(.006,.003,.002))
    b=Parts()
    pivot=(x,y+.011*sign,z)
    t=-radians(sweep)*.5
    top=(x,y+sign*(.011+h*cos(t)),z+sign*h*sin(t))
    u,v,w=top
    b.rod('chrome',pivot,top,.005,8)
    if style=='bar':
        b.pin(finish,u-size*.5,v,w,.018,size,0)
        for i in SIDES:
            b.pin('cmBottle' if o.id==LT else 'alloy',u+i*size*.38,v,w,.0186,.002,0)
    elif style=='round':
        b.pad(finish,top,(size,.039,.04),.016,1,.011)
    elif style=='skid':
        block(b,finish,top,(size,.018,.048),.009,1)
        b.box('alloy',(u,v+.01*sign,w),(size*.73,.003,.006))
    else:
        block(b,finish,top,(size,.042,.026),.008,0)
        b.box('chrome',(u,v+sign*.021,w),(size*.73,.003,.004))
    if ch:
        o.joint(b,name,ch,pivot,X,radians(sweep))
    else:
        for material,(verts,faces) in b.groups.items():
            av,af=a.groups[material]
            base=len(av)
            av.extend(verts)
            af.extend(tuple(base+v for v in face) for face in faces)


def trim_wheel(o,x,y,z,r=.082):
    b=Parts()
    b.pin('rubber',x-.009,y,z,r,.018,0)
    for i in range(26):
        theta=i*tau/26
        b.pin('alloy',x-.01,y+r*cos(theta),z+r*sin(theta),.006,.02,0)
    for j in SIDES:
        b.pin('cmSlate',x+j*.009,y,z,r*.62,.004*j,0)
    o.joint(b,'Elevator trim '+str(x),'trim',(x,y,z),X,1.46)


def console(o,k,s):
    a=Parts()
    h=s.h
    # Roof switch field, including the port-side electrical box of the DHC.
    x=-.375 if k==OT else 0
    rows,cols={OT:(4,7),SK:(2,5),LT:(4,9),TR:(3,7),ST:(3,7),DE:(1,7)}[k]
    q=-.878+s.rake+.184
    block(a,'cmSlate',(x,h-.035,q),(.045*cols+.065,.081,.052*rows+.065),.017,1)
    block(a,'bezel',(x,h-.076,q),(.045*cols+.045,.008,.052*rows+.041),.012,1)
    for i in range(cols):
        for j in range(rows):
            u=x+.045*(i-(cols-1)/2)
            z=q+.052*(j-(rows-1)/2)
            a.pin('alloy',u,h-.079,z,.009,-.005,1)
            a.rod('chrome',(u,h-.084,z),(u,h-.107,z-.007),.004,7)
            a.box('cmCloud',(u,h-.082,z-.015),(.021,.003,.003))
            if i in (0,cols-1):
                a.pin('red' if k in TEC else 'bezel',u,h-.106,z-.007,.007,-.011,1)
    if k in TEC:
        # Separate fuel selectors at the aft edge of the SPACE switch panel.
        block(a,'charcoal',(0,h-.034,q+.19),(.32,.081,.131),.023,1)
        for d in SIDES:
            a.pin('bezel',d*.087,h-.072,q+.186,.046,-.011,1)
            a.pin('red',d*.087,h-.083,q+.186,.016,-.014,1)
            block(a,'red',(d*.063,h-.094,q+.186),(.086,.012,.014),.006,1)
            a.pin('alloy',d*.037,h-.077,q+.236,.011,-.017,1)
    if k==OT:
        y=h-.102
        block(a,'grey',(0,h-.049,-.122),(.41,.106,.773),.055,1)
        block(a,'cmSlate',(0,y+.007,-.214),(.37,.014,.326),.026,1)
        for i in range(2):
            lever(o,a,'Overhead throttle '+str(i),'power',-.135+i*.047,y,-.202,.154,.042,54,'rubber',down=True)
            lever(o,a,'Overhead propeller '+str(i),'pitch',-.024+i*.047,y,-.18,.12,.037,-39,'bezel','blade',True)
            lever(o,a,'','',.09+i*.04,y,-.173,.096,.034,0,'red','round',True)
        lever(o,a,'Overhead flap selector','flaps',.104,y,.098,.119,.066,-44,'ivory','skid',True)
        for j in range(7):
            a.box('cmCloud',(-.045,h-.105,.025+j*.021),(.108,.006,.004))
        block(a,'cmSlate',(0,.113,.132),(.149,.22,.286),.025,1)
        trim_wheel(o,-.091,.196,.155,.091)
        for j in (0,2):
            a.pin('rubber',0,.222,.087+j*.047,.017,.02,1)
        block(a,'cmSlate',(0,.226,.134),(.066,.011,.037),.005,1)
        rocker=Parts()
        block(rocker,'bezel',(0,.246,.134),(.052,.011,.031),.004,1)
        rocker.box('ivory',(0,.252,.134),(.003,.002,.018))
        o.joint(rocker,'Aileron trim rocker','roll_trim',(0,.245,.134),Z,-.25)
    else:
        cw,y,z,back={
            SK:(.33,.436,-.115,.33), LT:(.356,.482,-.121,.44),
            TR:(.216,.379,-.098,.286), ST:(.254,.379,-.098,.286),
            DE:(.218,.437,-.07,.283)}[k]
        # The console descends from the panel to a horizontal quadrant.
        a.loft('cmSlate' if k not in TEC else 'charcoal',
               [[(i*width,.005,zz) for i in SIDES]+[(i*width,yy,zz) for i in (1,-1)]
                for zz,width,yy in ((-.691,cw*.48,y+.23),(-.464,cw*.5,y+.21),
                                    (-.458,cw*.5,y),(.161,cw*.5,y),(back,cw*.39,y-.112))])
        block(a,'charcoal',(0,y+.11,-.445),(cw*.97,.213,.032),.018)
        if getattr(o,'derivative','')=='l410uvp':
            for i in SIDES:
                x=i*.081
                for j in range(3):
                    h=y+.045+j*.067
                    block(a,'bezel',(x,h,-.407),(.15,.061,.034))
                    block(a,'ink',(x,h+.008,-.386),(.075,.026,.009))
                    for d in SIDES:
                        rotary(a,x+.054*d,h-.006,-.389,.013)
                    array(a,x,h-.018,-.389,5,1,.012,.009)
        elif k in (LT,DE):
            x=.087 if k==LT else .051
            for sign in SIDES:
                panel_screen(o,a,'touch',sign*x,y+.122,-.402,.093 if k==LT else .069,.132 if k==LT else .111)
                for i in SIDES:
                    rotary(a,sign*x+i*.023,y+.031,-.424,.009)
            if k==LT:
                block(a,'red',(0,y+.118,-.409),(.033,.098,.033))
        else:
            block(a,'bezel',(0,y+.119,-.418),(.163,.14,.027),.013)
            array(a,-.023,y+.121,-.404,6,6,.015,.016)
            array(a,.05,y+.121,-.404,3,5,.015,.019)
            rotary(a,-.058,y+.067,-.404,.01)
            rotary(a,.056,y+.067,-.404,.009)
            array(a,0,y+.024,-.426,5,1,.034,.02,'switch')
        if k==DE:
            lever(o,a,'Catalyst single power','power',-.024,y,z,.16,.062,-53,'cmPearl','round')
            lever(o,a,'Flap gate','flaps',.066,y,z+.034,.083,.038,36,'cmCloud','skid')
            trim_wheel(o,-.125,y-.039,z,.089)
            for j in range(5):
                a.box('alloy',(-.066,y+.005,z+.143-.026*j),(.025,.011,.016))
        elif k==LT:
            for i in range(2):
                lever(o,a,'H85 power '+str(i),'power',-.109+.053*i,y,z,.146,.048,-42,'bezel')
                lever(o,a,'Propeller '+str(i),'pitch',.055+.049*i,y,z-.009,.119,.039,42,'bezel')
                trim_wheel(o,(-1 if i==0 else 1)*.195,y-.042,z,.118)
                block(a,'red',(-.106+.05*i,y+.012,z+.128),(.023,.023,.05))
            # The flap controller is on the right of the sloped aft switch
            # panel. Its short broad paddle is distinct from a Tecnam gate.
            block(a,'bezel',(.117,y+.007,.119),(.074,.017,.074),.009,1)
            for j in range(3):
                a.box('ivory',(.148,y+.017,.096+.021*j),(.012,.003,.004))
            flap=Parts()
            flap.pin('alloy',.094,y+.034,.119,.008,.036,0)
            flap.rod('alloy',(.113,y+.034,.119),(.113,y+.064,.095),.006)
            block(flap,'cmPearl',(.113,y+.064,.095),(.043,.037,.023),.009,0)
            flap.box('charcoal',(.113,y+.081,.095),(.009,.005,.018))
            o.joint(flap,'NG flap paddle','flaps',(.113,y+.034,.119),X,radians(74))
        elif k==SK:
            for i in range(2):
                lever(o,a,'PT6 power '+str(i),'power',-.112+i*.044,y,z,.138,.04,-55,'rubber')
                lever(o,a,'Propeller '+str(i),'pitch',-.009+i*.033,y,z,.121,.027,42,'bezel','blade')
                lever(o,a,'','',.084+i*.041,y,z+.018,.088,.035,0,'bezel','round')
            trim_wheel(o,-.182,y-.04,z+.02,.093)
            lever(o,a,'Aft flap selector','flaps',.054,y,.091,.072,.05,44,'ivory','skid')
            for i in SIDES:
                a.pin('cream',i*.117,y+.028,-.376,.012,.047,2)
        else:
            # Traveller TEO-540 is a four-lever aircraft. The STOL GTSIO
            # installation has an additional pair of red mixture controls.
            for i in range(2):
                left=-.087 if k==ST else -.064
                lever(o,a,'Throttle '+str(i),'power',left+.033*i,y,z,.136,.029,-50 if k==TR else -46,'rubber')
                lever(o,a,'Propeller '+str(i),'pitch',left+.071+.032*i,y,z,.12,.026,43,'cmCobalt','blade')
                if k==ST:
                    lever(o,a,'','',.062+.034*i,y,z+.044,.11,.03,0,'red','round')
            lever(o,a,'Electric flaps','flaps',.066,y,.093,.049,.036,36,'ivory','skid')
            trim_wheel(o,-cw/2-.017,y-.037,z,.086)
    if k in TEC:
        # White index ladder on the propeller gate. No mixture markings on
        # the Lycoming unit. The Continental red knobs have a separate gate.
        u=.024 if k==TR else .001
        block(a,'bezel',(u,y+.003,.035),(.053,.005,.063),.007,1)
        for j in range(5):
            a.box('cmCloud',(u,y+.007,.014+j*.01),(.037,.003,.004))
        if k==ST:
            for i in range(2):
                a.box('alloy',(.062+.034*i,y+.003,-.049),(.023,.005,.175))
                a.box('bezel',(.062+.034*i,y+.006,-.049),(.014,.003,.16))
    if k!=OT:
        # Fasteners and detents around the individual gates.
        for i in SIDES:
            for j in range(4):
                a.pin('alloy',i*(cw/2-.007),y,-.26+.127*j,.003,.003,1)
        if k in (LT,SK,DE):
            for sign in SIDES:
                x=sign*(cw*.31)
                block(a,'bezel',(x,y+.003,.121),(.047,.008,.026),.004,1)
                for j in range(2):
                    a.box('alloy',(x+j*.019-.009,y+.009,.121),(.014,.007,.018))
    o.save(a,'Pedestal '+s.deck+' switchgear')


def sling(a,m,path,width,vertical=False):
    """Section tangents of shoulder or lap webbing in the local seat frame."""
    rows=[]
    for i,(x,y,z) in enumerate(path):
        u,v=path[max(0,i-1)],path[min(len(path)-1,i+1)]
        dx,dz=v[0]-u[0],v[2]-u[2]
        d=width*.5/(dx*dx+dz*dz)**.5 if not vertical else width*.5
        row=[]
        for p,q in ((-1,-1),(1,-1),(1,1),(-1,1)):
            row.append((x+p*d,y,z+q*.0025) if vertical else
                       (x+p*d*dz,y+q*.0025,z-p*d*dx))
        rows.append(row)
    a.loft(m,rows)


def belt(a,x,y,z,w,tone):
    for sign in SIDES:
        sling(a,tone,[(x+sign*w*.46,y-.035,z+.081),
                      (x+sign*w*.393,y+.005,z+.049),
                      (x+sign*w*.223,y+.012,z-.034),(x+sign*.018,y+.009,z-.101)],.039)
    block(a,'chrome',(x,y+.015,z-.098),(.072,.019,.052),.006,1)
    a.box('charcoal',(x-.009,y+.026,z-.098),(.043,.008,.041))
    a.box('alloy',(x-.009,y+.032,z-.102),(.033,.006,.027))


def backrest(a,m,x,z,w,profile,radius=.042):
    """Vary both width and fore/aft thickness along the seat spine."""
    rings=[]
    for y,d,depth,scale in profile:
        rings.append([(x+u,y,z+d+v) for u,v in arc(w*scale,depth,radius,4)])
    a.loft(m,rings)


def crew(o,k,s):
    a=Parts()
    compact=k in TEC
    base=.348 if compact else .397
    w=.42 if compact else (.446 if k==OT else .456)
    tone={OT:'cmSky',LT:'cmSky',SK:'cmTaupe',TR:'cmCoal',ST:'cmCoal',DE:'cmCream'}[k]
    if getattr(o,'derivative','') in ('dhc6300g','l410uvp'):
        tone='cmPearl'
    for d in SIDES:
        x=s.pilot*d
        for side in SIDES:
            a.box('alloy',(x+side*.143,.023,.213),(.041,.046,.742))
            a.box('ink',(x+side*.143,.047,.213),(.013,.005,.722))
            block(a,'cmSlate',(x+side*.126,.203,.249),(.052,base-.084,.337),.047,0)
        a.pad(tone,(x,base,.224),(w,.122,.435),.077,1,.029)
        for j in SIDES:
            a.pad(tone,(x+j*w*.42,base+.035,.234),(.079,.111,.411),.038,1,.019)
        backrest(a,tone,x,.434,w,[(base,.0,.101,.815),(base+.13,0,.135,.987),
                                 (base+.44,.021,.129,.969),(base+.57,.044,.124,.87),
                                 (base+.608,.049,.102,.69)])
        a.pad(tone if k!=LT else 'cmParchment',(x,base+.286,.397),(w*.623,.474,.085),.064,2,.025)
        for j in SIDES:
            a.pin('alloy',x+.068*j,base+.593,.48,.011,.061,1)
        a.pad(tone,(x,base+.665,.451),(.269,.143,.148),.054,2,.022)
        for sign in SIDES:
            sling(a,'cmCoal' if not compact else 'cmGin',
                  [(x+sign*.104,base+.594,.414),(x+sign*.1,base+.551,.361),
                   (x+sign*.094,base+.422,.348),(x+sign*.067,base+.207,.342),
                   (x+sign*.026,base+.094,.269)],.043,True)
            block(a,'alloy',(x+sign*.096,base+.468,.343),(.054,.037,.014))
            a.box('bezel',(x+sign*.096,base+.468,.334),(.041,.019,.007))
        belt(a,x,base+.062,.256,w,'cmCoal' if not compact else 'cmGin')
        block(a,'cmSlate',(x,base+.266,.536),(.313,.183,.034),.024)
        block(a,'suede',(x,base+.269,.554),(.295,.14,.018),.019)
        a.line('alloy',.009,(x+d*.218,.182,.194),(x+d*.251,.227,.164),(x+d*.251,.298,.157))
        a.pin('bezel',x+d*.251,.298,.127,.019,.064)
    o.save(a,'Crew twin harness seats')


def commuter(a,k,s,x,z,rear=False):
    """Single commuter shell on trussed tubular legs or bulkhead brackets."""
    ot=k==OT
    w=.413 if ot else .442
    y=.421 if ot else .447
    for d in SIDES:
        if rear:
            u=x+d*.149
            a.line('alloy',.016,(u,.106,z+.247),(u,.285,z-.103),(u,y-.111,z+.243))
            a.pin('chrome',u,.31,z+.145,.025,.105,2)
        elif ot:
            u=x+d*.143
            a.line('alloy',.014,(u,y-.104,z+.155),(u,.024,z-.093),(u,.024,z+.12),(u,y-.104,z-.159))
            a.box('alloy',(u,.028,z),(.048,.032,.272))
        else:
            block(a,'charcoal',(x+d*.143,.176,z),(.047,.313,.274),.044,0)
            block(a,'cmSlate',(x+d*.143,.104,z),(.066,.111,.33),.034,0)
    block(a,'cmSlate',(x,y-.121,z),(w*.96,.036,.39),.043,1)
    a.pad(s.seat,(x,y-.053,z),(w,.112,.433),.047,1,.017)
    belt(a,x,y+.004,z,w,'cmSky' if ot else 'rubber')
    if ot:
        backrest(a,s.seat,x,z+.169,w,[(.388,0,.082,.9),(.501,.002,.105,1),
                 (.688,.021,.105,.919),(.965,.069,.112,.877),(1.011,.074,.09,.821),(1.023,.074,.072,.728)])
        for j in range(5):
            block(a,'cmSky',(x,.534+j*.092,z+.11+.014*j),(.254,.09,.027),.011)
        block(a,'cmMarine',(x,.746,z+.278),(.283,.238,.023),.025)
        a.box('ivory',(x,.824,z+.288),(.204,.093,.011))
        a.box('cmSky',(x,.851,z+.295),(.147,.008,.004))
        # Sewn lip, document visible in the pocket and tubular seat hinges.
        a.box('cmMarine',(x,.713,z+.295),(.271,.14,.013))
        tube(a,'cmSky',[(x-.131,.782,z+.301),(x,.76,z+.305),(x+.131,.782,z+.301)],.005)
        for d in SIDES:
            a.pin('alloy',x+d*.181,.39,z+.152,.027,d*.018,0)
            a.pin('cmSlate',x+d*.199,.39,z+.152,.012,d*.005,0)
    else:
        backrest(a,'cmCream',x,z+.167,w,[(.383,0,.091,.872),(.521,0,.117,.986),
                 (.799,.035,.119,.965),(1.029,.063,.139,.907),(1.097,.07,.116,.77),(1.12,.074,.089,.57)])
        a.pad('cmTaupe',(x,.977,z+.171),(w*.859,.246,.114),.088,2,.026)
        backrest(a,'cmTaupe',x,z+.095,w*.684,[(.451,.0,.066,.981),(.609,.016,.084,.999),
                  (.825,.056,.086,.94),(.867,.06,.083,.922)])
        tube(a,'cmCream',[(x-.127,.633,z+.072),(x-.073,.665,z+.074),
                          (x+.073,.665,z+.074),(x+.127,.633,z+.072)],.004)
        block(a,'cmTaupe',(x,.721,z+.269),(.281,.222,.02),.023)
        a.box('cmCream',(x,.801,z+.283),(.234,.014,.01))
        for d in SIDES:
            tube(a,'cmCream',[(x+d*.126,.948,z+.115),(x+d*.123,1.038,z+.115),
                 (x+d*.099,1.067,z+.118),(x+d*.064,1.079,z+.122),(x,1.08,z+.122)],.003)
            tube(a,'cmTaupe',[(x+d*.134,.809,z+.274),(x+d*.147,.733,z+.278),
                 (x+d*.129,.633,z+.276),(x+d*.098,.612,z+.273),(x,.608,z+.269)],.004)


def lights(o,k,s,zlist):
    a=Parts()
    y=s.h
    x=s.roof*.842
    z=zlist[0]
    for sign in SIDES:
        u=sign*x
        if k==DE:
            block(a,'cmParchment',(u,y-.014,z),(.104,.029,.501),.024,1)
        elif k in TEC:
            block(a,'cmSlate',(u,y-.017,z),(.102,.035,.288),.044,1)
        else:
            block(a,'edge',(u,y-.012,z),(.09,.025,.314),.04,1)
        a.pin('alloy',u,y-.026,z-.071,.032,-.013,1)
        a.pin('lamp',u,y-.038,z-.071,.025,-.006,1)
        a.pin('bezel',u,y-.033,z+.062,.03,-.011,1)
        ring(a,'chrome',(u,y-.045,z+.062),.014,.025,1,12)
        a.pin('cmSlate',u,y-.044,z+.062,.011,-.007,1)
        for j in range(2):
            a.box('charcoal',(u+.019*j-.01,y-.038,z+.002),(.014,.009,.025))
    repeat(o,a,'service lights and nozzles',zlist)


def airline(o,k,s):
    ot=k==OT
    pitch=.728 if ot else .76
    first=B+(.671 if ot else .702)
    stations=[first+pitch*n for n in range(7)]
    if ot:
        stations[-1]=B+5.302
    windows=([B+.314+.487*j for j in range(10)] if ot else
             [B+.353+.641*j for j in range(9)])
    cabin_walls(o,k,s,(B+4.004,B+4.946,'stairs') if ot else (B+4.464,B+5.714,'freight'),
                windows,.936 if ot else .956,(.27,.352,.089) if ot else (.368,.343,.078))
    xs=(-.596,.104,.553) if ot else (-.633,.092,.577)
    a=Parts()
    for x in xs:
        for d in SIDES:
            a.box('alloy' if ot else 'rubber',(x+d*.143,.009,B+s.length/2),(.036,.018,s.length))
    if ot:
        for x in (-.501,0,.501):
            commuter(a,k,s,x,stations[-1],True)
        commuter(a,k,s,xs[-1],stations[-2])
        # Fire extinguisher in the vestibule, with a strap and trigger.
        z=B+3.911
        a.pin('red',-.762,.095,z,.061,.313,1)
        a.pin('alloy',-.762,.408,z,.022,.036,1)
        a.pin('charcoal',-.762,.199,z,.063,.026,1)
        a.line('bezel',.01,(-.792,.197,z),(-.794,.445,z),(-.729,.445,z))
    else:
        # Compact rear emergency lavatory enclosure and baggage screen.
        a.pad('edge',(-.506,.688,B+5.969),(.736,1.366,.46),.089,1,.016)
        block(a,'cmParchment',(-.506,.678,B+5.726),(.674,1.263,.027),.033)
        block(a,'alloy',(-.279,.735,B+5.697),(.117,.022,.046))
        for j in range(7):
            a.box('cmTaupe',(-.51,.322+.022*j,B+5.709),(.318,.008,.006))
    o.save(a,'Cabin rails and aft fittings')
    for n,x in enumerate(xs):
        a=Parts()
        commuter(a,k,s,x,first)
        from deck548 import cabin_options
        cabin_options(o,a,x,first)
        repeat(o,a,'seat bank '+str(n),stations[:5] if ot or n==0 else stations)
    lights(o,k,s,stations)
    return 21


def traveller_seat(a,x,z):
    for side in SIDES:
        u=x+side*.151
        block(a,'cmSlate',(u,.163,z),(.049,.271,.283),.047,0)
        a.box('alloy',(u,.028,z),(.056,.043,.369))
    block(a,'charcoal',(x,.287,z),(.416,.065,.404),.039,1)
    a.pad('cmHide',(x,.35,z),(.467,.096,.442),.056,1,.018)
    a.pad('cmCoal',(x,.368,z-.012),(.288,.071,.427),.04,1,.014)
    backrest(a,'cmHide',x,z+.165,.457,[(.306,0,.094,.865),(.439,.0,.114,1),
             (.653,.019,.12,.837),(.888,.055,.129,.846),(.987,.08,.119,.935),
             (1.042,.085,.095,.825),(1.064,.081,.071,.687)])
    backrest(a,'cmCoal',x,z+.112,.29,[(.385,0,.063,.996),(.577,.012,.068,.741),
             (.736,.041,.067,.684),(.964,.071,.077,.931),(1.047,.094,.053,1)])
    for j in range(3):
        y=.479+j*.119
        v=z+.079+j*.015
        a.line('cmSlate',.006,(x-.095,y,v),(x,y+.081,v+.009),(x+.095,y,v))
    block(a,'cmSlate',(x,.681,z+.285),(.273,.253,.032),.041)
    block(a,'charcoal',(x,.703,z+.303),(.206,.121,.017),.018)
    block(a,'chrome',(x,.657,z+.315),(.18,.015,.016))
    # Inside edges of the seat-back telephone cradle, open to the top.
    for d in SIDES:
        block(a,'cmCoal',(x+d*.093,.705,z+.317),(.015,.109,.024),.005)
        a.pin('alloy',x+d*.093,.67,z+.329,.004,.003)
        tube(a,'cmHide',[(x+d*.135,.977,z+.148),(x+d*.098,.748,z+.118),
             (x+d*.104,.598,z+.09),(x+d*.137,.449,z+.081)],.004)
    for j in SIDES:
        a.box('cmCloud',(x+j*.034,.573,z+.305),(.025,.014,.01))
        a.box('bezel',(x+j*.034,.573,z+.312),(.018,.008,.005))
    for d in SIDES:
        u=x+d*.235
        a.pin('alloy',u-.012,.563,z+.11,.025,.024,0)
        block(a,'charcoal',(u,.564,z-.011),(.042,.054,.301),.023,0)
    belt(a,x,.407,z,.449,'charcoal')
    u=x+(.236 if x<0 else -.236)
    ring(a,'alloy',(u,.554,z-.193),.034,.042,1,14)
    a.line('alloy',.006,(u-.033,.553,z-.192),(u,.478,z-.193),(u+.033,.553,z-.192))


def tecnam(o,k,s):
    rows=[B+.599+.849*j for j in range(5)]
    cabin_walls(o,k,s,(B+3.459,B+4.345,'split'),[v-.134 for v in rows],
                .852,(.449,.302,.146))
    a=Parts()
    for sign in SIDES:
        for i in SIDES:
            a.box('alloy',(sign*.39+i*.151,.012,B+2.21),(.043,.024,4.388))
    o.save(a,'Cabin flush seat tracks')
    for sign in SIDES:
        a=Parts()
        if k==ST and sign<0:
            # Four independent combi boxes on the LH seat rail positions.
            z=rows[0]
            block(a,'cmSlate',(-.399,.052,z),(.509,.097,.738),.033,1)
            block(a,'cmFlax',(-.399,.436,z),(.501,.71,.715),.033,1)
            block(a,'cmPutty',(-.399,.784,z),(.524,.041,.735),.037,1)
            for i in SIDES:
                a.box('alloy',(-.139,.439,z+i*.333),(.021,.683,.032))
                block(a,'cmBottle',(-.398,.442,z+i*.215),(.535,.766,.042),.024)
                block(a,'chrome',(-.121,.541,z+i*.215),(.032,.084,.054),.006,0)
                a.box('rubber',(-.104,.534,z+i*.215),(.012,.044,.032))
            block(a,'charcoal',(-.143,.627,z),(.022,.071,.184),.023,0)
            a.line('alloy',.009,(-.127,.639,z-.072),(-.127,.639,z+.072))
            a.box('ivory',(-.142,.398,z),(.023,.137,.186))
            for i in range(7):
                a.box('bezel',(-.129,.389,z-.049+i*.016),(.005,.048,.009))
            for i in SIDES:
                # Bent strap keepers and the cam at the aisle edge of each case.
                dz=z+i*.215
                a.pin('alloy',-.093,.552,dz-.023,.009,.046)
                a.rod('cmSlate',(-.091,.552,dz),(-.078,.498,dz),.008)
                a.box('chrome',(-.079,.5,dz),(.009,.009,.04))
                a.rod('alloy',(-.145,.786,dz-.029),(-.145,.786,dz+.029),.008)
            repeat(o,a,'combi freight modules',rows[:4])
        else:
            traveller_seat(a,sign*.39,rows[0])
            repeat(o,a,'Traveller single '+str(sign),rows[:4] if sign<0 else rows)
    lights(o,k,s,rows)
    return 11 if k==TR else 7


def freighter(o,k,s):
    cabin_walls(o,k,s,(B+4.312,B+6.522,'freight'),[],0,(0,0,0))
    a=Parts()
    # Reinforced forward barrier with a blue webbing net and inspection port.
    block(a,'cmGin',(0,.883,B), (1.931,1.779,.072),.163)
    for j in range(8):
        a.box('cmSlate',(0,.127+j*.187,B+.046),(1.914,.019,.021))
    for i in range(9):
        a.box('cmSky',((i-4)*.209,.821,B+.061),(.028,1.543,.022))
    for j in (0,1):
        a.box('amber',(0,.38+j*.863,B+.077),(1.901,.047,.018))
    block(a,'bezel',(0,1.541,B+.052),(.302,.177,.047))
    block(a,'charcoal',(0,1.54,B+.079),(.259,.138,.017))
    block(a,'cmSlate',(0,.522,B-.048),(.592,.922,.053),.054)
    for j in range(2):
        a.box('alloy',(0,.225+.589*j,B-.082),(.538,.039,.022))
    for i in SIDES:
        a.box('cmBottle',(i*.973,1.107,B+2.15),(.02,.063,4.298))
        a.box('cmSlate',(i*.973,1.379,B+2.15),(.02,.035,4.298))
        a.box('cmSlate',(i*.751,1.775,B+3.55),(.024,.062,7.083))
        for j in range(3):
            z=B+.624+1.488*j
            a.box('cmPearl',(i*.963,.847,z),(.038,1.597,.038))
            for y in (.214,.842,1.318):
                block(a,'charcoal',(i*.938,y,z),(.026,.121,.046),.013,0)
                a.pin('chrome',i*.93,y,z,.01,-i*.013,0)
    a.box('cmBottle',(.965,1.107,B+5.699),(.035,.063,2.777))
    for j in range(4):
        z=B+1.466*j+.671
        a.box('cmPearl',(0,1.785,z),(1.515,.041,.044))
    for i in range(9):
        z=B+4.446+.229*i
        a.box('cmSlate',(-.874,.028,z),(.163,.056,.192))
        a.pin('alloy',-.871,.058,z,.056,.023,1)
        a.pin('chrome',-.871,.078,z,.039,.013,1)
    # Strong orange floor paint stops at the roller transfer area.
    a.box('cmOchre',(0,.006,B+2.176),(1.918,.012,4.293))
    a.box('cmSlate',(0,.006,B+5.716),(1.918,.012,2.742))
    for x in (-.654,-.447,-.155,.155,.447,.654):
        a.box('rubber',(x,.017,B+3.51),(.127,.022,6.845))
        for i in SIDES:
            a.box('chrome',(x+i*.061,.032,B+3.51),(.014,.037,6.855))
    o.save(a,'Cabin SkyCourier freight deck')
    a=Parts()
    z=B+.269
    for x in (-.654,-.447,-.155,.155,.447,.654):
        a.pin('alloy',x-.052,.053,z,.029,.104,0)
        a.pin('chrome',x-.045,.053,z,.03,.09,0)
        for i in SIDES:
            a.box('cmGin',(x+i*.049,.046,z),(.012,.054,.076))
    for i in SIDES:
        block(a,'red',(i*.771,.038,z),(.075,.052,.153),.013,1)
        block(a,'alloy',(i*.771,.064,z),(.05,.034,.104),.008,1)
        a.pin('charcoal',i*.771-.031,.067,z+.027,.011,.062,0)
        a.box('red',(i*.771,.085,z-.021),(.036,.012,.041))
        for d in SIDES:
            a.pin('chrome',i*.771,.062,z+d*.064,.006,.006,1)
    repeat(o,a,'load rollers and locks',[z+.271*j for j in range(25)])
    lights(o,k,s,[B+.558+1.153*j for j in range(6)])
    return 2


def club(a,x,z,reverse=False):
    # Build the cushions facing forward in seat coordinates. Turn both front
    # seats and their outboard three-point restraints to face the tables.
    start={m:len(v) for m,(v,_) in a.groups.items()}
    hand=1 if (x>0) != reverse else -1
    block(a,'cmCoal',(0,.152,0),(.377,.294,.392),.057,1)
    block(a,'cmPearl',(0,.276,0),(.42,.051,.419),.051,1)
    a.pad('cmTruffle',(0,.364,0),(.481,.154,.469),.084,1,.033)
    a.pad('suede',(0,.401,-.014),(.337,.094,.43),.075,1,.021)
    backrest(a,'cmTruffle',0,.168,.464,[(.306,0,.13,.88),(.486,0,.153,1),
              (.759,.029,.167,.912),(.987,.075,.159,.861),(1.081,.081,.117,.712)])
    for d in SIDES:
        a.pad('cmTruffle',(d*.174,.715,.144),(.094,.528,.15),.046,2,.031)
    a.pad('suede',(0,.788,.134),(.294,.36,.128),.073,2,.036)
    a.pad('cmTruffle',(0,.534,.104),(.304,.194,.131),.046,2,.033)
    a.pad('cmTruffle',(0,1.042,.134),(.302,.197,.182),.059,2,.037)
    a.pad('suede',(0,1.049,.084),(.232,.181,.102),.041,2,.021)
    # Adjustable headrest saddles and contrasting outline of the lumbar panel.
    for d in SIDES:
        a.pin('alloy',d*.093,.887,.129,.011,.114,1)
        tube(a,'cmPearl',[(d*.12,.661,.066),(d*.126,.829,.064),(d*.102,.923,.062),
             (d*.065,.952,.067),(0,.956,.072)],.003)
        tube(a,'cmPearl',[(d*.096,.994,.033),(d*.106,1.051,.032),
             (d*.077,1.12,.034),(0,1.128,.034)],.003)
    a.pin('chrome',-hand*.235,.61,.164,.04,-hand*.024,0)
    block(a,'cmTruffle',(-hand*.254,.613,.01),(.058,.071,.365),.033,0)
    belt(a,0,.451,0,.457,'cmCoal')
    sling(a,'cmCoal',[(hand*.168,1.017,.154),(hand*.213,.979,.078),
                       (hand*.218,.803,.057),(hand*.211,.497,.047),(hand*.192,.412,.026)],.041,True)
    block(a,'chrome',(hand*.215,.907,.059),(.053,.056,.014))
    a.box('bezel',(hand*.215,.909,.05),(.039,.031,.007))
    block(a,'cmCoal',(0,.696,.3),(.332,.26,.033),.043)
    block(a,'alloy',(0,.794,.321),(.189,.014,.009),.004)
    d=-1 if reverse else 1
    for m,(v,_) in a.groups.items():
        j=start.get(m,0)
        v[j:]=[(x+d*u,y,z+d*t) for u,y,t in v[j:]]


def denali(o,k,s):
    cabin_walls(o,k,s,(B+.082,B+.866,'stairs'),[B+1.264+.842*i for i in range(5)],
                .852,(.389,.348,.173))
    a=Parts()
    z=B+2.279
    for i in SIDES:
        x=i*.402
        for n,station in enumerate((1.522,3.063,4.091)):
            club(a,x,B+station,n==0)
        block(a,'cmSlate',(i*.743,.328,B+2.945),(.126,.636,3.949),.056,0)
        a.pad('cmChestnut',(i*.723,.636,B+2.945),(.14,.065,3.95),.046,1,.016)
        a.box('champagne',(i*.652,.645,B+2.945),(.006,.008,3.814))
        for n in range(3):
            for j in SIDES:
                zz=B+1.742+n*1.034+j*.041
                a.pin('bezel',i*.726,.668,zz,.037,.005,1)
                ring(a,'chrome',(i*.726,.672,zz),.032,.037,1,14)
        # Two fixed leaves per open table and a recessed folding support.
        a.line('alloy',.017,(i*.674,.313,z),(i*.471,.638,z),(i*.665,.688,z))
        a.pad('cmChestnut',(i*.431,.683,z),(.48,.037,.596),.061,1,.008)
        for j in SIDES:
            block(a,'cmPearl',(i*.43+j*.114,.705,z),(.226,.012,.578),.038,1)
        a.box('champagne',(i*.431,.707,z),(.004,.012,.544))
        block(a,'bezel',(i*.794,.697,z+.438),(.026,.034,.204),.013,0)
        for n in range(2):
            a.box('alloy',(i*.779,.697,z+.401+n*.051),(.008,.016,.036))
    # Starboard refreshment cabinet opposite the front airstair.
    block(a,'cmChestnut',(.573,.364,B+.444),(.401,.728,.749),.055,1)
    a.pad('cmParchment',(.573,.743,B+.444),(.418,.043,.758),.038,1)
    for j in range(3):
        block(a,'espresso',(.367,.155+j*.206,B+.444),(.033,.193,.636),.023,0)
        block(a,'chrome',(.342,.193+j*.206,B+.444),(.021,.026,.143),.011,0)
    for j in range(2):
        u=B+.317+j*.177
        a.pin('chrome',.611,.769,u,.06,.169,1)
        a.pin('cmCoal',.611,.936,u,.058,.032,1)
        a.line('cmCoal',.009,(.561,.798,u),(.512,.81,u),(.512,.911,u),(.561,.919,u))
    o.save(a,'Cabin Denali club and refreshments')
    lights(o,k,s,[B+.595+.931*j for j in range(5)])
    return 8


def cameras(o,k,s):
    labels=[]
    def view(name,eye,target,fov):
        labels.append(name.split('|'))
        o.view(eye,target,fov)

    c=s.pilot
    view('左座視野|Left seat|左席',(-c,s.cap+.181,.259),(-c*.52,s.cap-.193,-.637),72)
    view('雙座全景|Flight deck|操縦室全景',(0,s.h-.257,.57),(0,.693,-.473),78)
    view('主飛行儀表|Pilot instruments|主飛行計器',(-c*.758,s.cap-.058,-.119),
         (-c*.689,s.cap-.211,-.586),58)
    if k==OT:
        view('頂置動力與襟翼|Overhead quadrant|頭上のエンジンレバー',(.117,.93,.242),(0,1.41,-.108),65)
        view('中央操縱柱與鍵盤|Y column and keypad|中央操縦柱とキー',(.068,.976,.301),(0,.604,-.221),68)
    else:
        title={SK:'雙發操縱台|Twin PT6 quadrant|双発操作台',LT:'螺槳與動力桿|Propeller and power|プロペラと出力',
               DE:'單桿與觸控屏|Single lever and touch panels|単一レバーとタッチパネル',
               TR:'四桿與鍵盤|Four levers and keypad|4本のレバーとキー',
               ST:'六桿與混合比|Six levers and mixture|6本のレバーと混合比'}[k]
        view(title,(.047,.873 if k in TEC else .982,.245),(0,.477,-.175),59)
        view('方向舵腳蹬|Rudder pedals|ラダーペダル',(-c-.171,.384,-.341) if k==LT else (-c-.065,.365,-.099),
                 (-c,.177,-.632),66 if k==LT else 53)
    if k==SK:
        view('貨艙縱覽|Freight hold|貨物室全景',(0,1.27,7.527),(0,.711,2.65),76)
        view('後貨門|Cargo hatch|大型貨物扉',(.733,1.215,4.378),(-.882,.829,6.185),72)
        view('滾輪與鎖扣|Rollers and locks|ローラーとロック',(.334,.609,3.411),(-.471,.034,2.81),64)
        view('前隔網|Forward barrier net|前方の隔離ネット',(-.441,.97,2.378),(.074,.841,.825),72)
        view('貨門轉運區|Cargo transfer area|積み替え床',(-.102,1.177,7.26),(-.51,.073,5.891),65)
    elif k==DE:
        view('對坐會客區|Club cabin|対面席',(0,1.206,2.525),(0,.779,4.014),78)
        view('展開雙折桌|Folding tables|折り畳みテーブル',(-.052,1.171,3.334),(-.462,.67,2.921),61)
        view('前登機梯|Front airstair|前方乗降階段',(.146,1.044,1.589),(-.768,.482,1.165),78)
        view('茶點櫃|Refreshment centre|ドリンク収納',(-.43,1.026,1.54),(.544,.57,1.172),64)
        view('後排與肩帶|Rear seats and harnesses|後席と肩ベルト',(0,1.095,4.006),(.364,.744,4.824),66)
    elif k in TEC:
        title='九席客艙|Nine passenger seats|客室9席' if k==TR else '客貨混合艙|Combi cabin|貨客混載室'
        view(title,(0,1.104,.917),(0,.71,3.379),78)
        view('椅背收納與插座|Seatback storage and USB|背面収納とUSB',
             (.072,.929,2.998),(.365,.653,2.453),61)
        view('雙片登機門|Split boarding door|上下分割ドア',(.067,1.034,4.906),(-.681,.518,4.579),79)
        if k==ST:
            view('貨箱束帶|Combi box straps|貨物箱の固定帯',(.074,1.026,3.676),(-.392,.478,2.925),71)
        else:
            view('靠窗單座|Window seat|窓側の独立席',(-.028,1.027,2.475),(-.379,.713,3.105),69)
        view('右排杯架與腰帶|Cup holder and belt|カップホルダーとベルト',
             (.011,.852,3.451),(.288,.418,3.837),64)
    else:
        aisle=-.252
        view('十九席客艙|Nineteen-seat cabin|客室19席',(aisle,1.263,1.022),(aisle,.76,3.886),77)
        view('雙座與安全帶|Seat pair and belts|二人席とベルト',
             (aisle,1.124,2.594),(.342,.689,3.033),72)
        if k==OT:
            view('左側登機梯|Port airstair|左舷タラップ',(.018,1.187,4.943),(-.817,.69,5.24),77)
            view('後隔板三席|Rear bulkhead seats|最後部の3席',(-.221,1.183,5.299),(0,.618,6.105),81)
        else:
            view('上掀式貨門|Top-hinged door|上開き貨物扉',(-.137,1.236,4.962),(-.875,.747,5.885),81)
            view('後艙隔間|Rear compartment|後部仕切り',(-.263,1.161,5.151),(-.377,.728,6.445),68)
        view('舷窗與側壁|Window reveal|窓枠と側壁',(aisle,1.19,3.669),(-s.w,.91,3.483),68)
    return labels


def build(o,k):
    s=SECTIONS[k]
    shell(o,k,s)
    face(o,k,s)
    console(o,k,s)
    wheel(o,k,s)
    pedals(o,k,s)
    crew(o,k,s)
    cabin={OT:airline,LT:airline,SK:freighter,TR:tecnam,ST:tecnam,DE:denali}
    seats=cabin[k](o,k,s)
    return dict(suite=s.avionics,deck=s.deck,engines=1 if k==DE else 2,
                width=2*s.w,height=s.h,seats=seats,labels=cameras(o,k,s))
