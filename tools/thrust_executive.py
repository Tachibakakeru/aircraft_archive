"""Executive engine controls. World coordinates in metres, idle pose at zero.
See models/blender/thrust-executive.md for the individual aircraft evidence.
"""
from math import sin, cos, radians, tau
import numpy as np
from executive_interiors import Parts, SPECS, arc
from thrust_geometry import add


# Fractions describe handle travel only. An engine rating band (for example
# the printed Phenom index) does not imply a mechanical notch or an N1 limit.
_FULL = ((0,'IDLE'),(1,'TO'))
_EASY = ((0,'IDLE'),(.82,'MAX CLB'),(1,'TO'))
_PHENOM = ((0,'IDLE'),(.54,'MAX CRZ'),(.72,'CON/CLB'),(.88,'TO/GA'),(1,'MAX'))
_CIT = ((0,'IDLE'),(.59,'CRU'),(.8,'CLB'),(1,'TO'))
_CH350 = ((0,'IDLE'),(.68,'CLB'),(.88,'TO'),(1,'APR'))
_PRAETOR = ((0,'IDLE'),(.72,'CON/CLB'),(.875,'TO/GA'),(1,'MAX'))
# model : selection, reverse mechanism, lever indices, commanded takeoff stroke
_CONTROLS = {
    'cj1': ('ga','none',_FULL,None),
    'cj2': ('ga','none',_FULL,None),
    'cj3': ('button','none',_CIT,1),
    'cj4': ('button','none',_CIT,1),
    'g400': ('button','lift',_FULL,1),
    'g500': ('button','lift',_FULL,1),
    'g600': ('button','lift',_FULL,1),
    'g700': ('button','lift',_FULL,1),
    'g800': ('button','lift',_FULL,1),
    'cl3500': ('button','latch',_CH350,.88),
    'cl650': ('button','lift',((0,'IDLE'),(1,'MAX')),.94),
    'global5500': ('button','latch',_FULL,1),
    'global6500': ('button','latch',_FULL,1),
    'global7500': ('button','latch',_FULL,1),
    'global8000': ('button','latch',_FULL,1),
    'f2000lxs': ('ga','lift',_EASY,None),
    'f900lx': ('ga','lift',_EASY,None),
    'f6x': ('button','lift',_EASY,1),
    'f8x': ('button','lift',_EASY,1),
    'phenom100ex': ('ga','none',_PHENOM,None),
    'phenom300ev': ('button','none',_PHENOM,.88),
    'praetor500e': ('button','latch',_PRAETOR,.875),
    'praetor600e': ('button','latch',_PRAETOR,.875),
    'citationm2': ('button','none',_CIT,1),
    'citationcj3': ('button','none',_CIT,1),
    'citationcj4': ('button','none',_CIT,1),
    'citationxls': ('ga','lift',_CIT,None),
    'citationlat': ('button','latch',_FULL,1),
    'c750': ('button','latch',_FULL,1),
    'c750p': ('button','latch',_FULL,1),
    'citationlong': ('button','latch',_FULL,1),
}


# A small stroke alphabet on the curved end cheeks. No decals or textures.
_STROKES = {
    'I':('1434','2420','1030'),
    'D':('0004','0424','2433','3331','3120','2000'),
    'T':('0444','2420'),
    'O':('0103','0314','1434','3443','4341','4130','3010','1001'),
    'C':('4414','1403','0301','0110','1040'),
    'R':('0004','0434','3443','4332','3202','2240'),
    'L':('0400','0040'),
    'M':('0004','0422','2244','4440'),
    'X':('0044','0440'),
    'A':('0024','2440','1232'),
    'P':('0004','0434','3443','4332','3202'),
    'V':('0420','2044'),
}
_CODE={'IDLE':'ID','MAX CRZ':'CR','CRU':'CR','CON/CLB':'CL','CLB':'CL',
       'MAX CLB':'CL','TO/GA':'TO','TO':'TO','APR':'AP','MAX':'MX','REV':'RV'}


def _dial(a,x,t,label):
    # t increases aft. Local vertical is toward the nose.
    def point(i,u,v):
        ang=t+(.00275-int(v)*.001375)/.069
        return (x+(i-.5)*.0071+(int(u)-2)*.00128,.46+.069*cos(ang),-.17+.069*sin(ang))
    for i,c in enumerate(_CODE[label]):
        for p,q,r,s in _STROKES[c]:
            a.rod('fog',point(i,p,q),point(i,r,s),.00052,6)


def _track(a,x,w,t0,t1,r,mat,base=.455):
    # Segment the drum radially. The sidewalls sink into the pedestal,
    # leaving an actual opening down to the dark floor under each arm.
    n=max(1,round((t1-t0)*15))
    a.loft(mat,[[(x+dx,y,-.17+r*sin(t)) for dx,y in
                 ((-w/2,base),(w/2,base),(w/2,.46+r*cos(t)),(-w/2,.46+r*cos(t)))]
                for t in (t0+(t1-t0)*j/n for j in range(n+1))])


def _gate(a,b,k,s,indices,reverse,travel):
    # Keep the slot, the index and the slider in the same angular system.
    # Explicit gaps in the outboard rail represent tactile stops. Printed
    # reference bands get a continuous rail with only a contrasting mark.
    n=s.engines
    width=n*.048
    end=.37 if reverse=='latch' else .20
    a.pad('charcoal',(0,.4558,-.177),(width+.053,.003,.124),.011,1)
    for i in range(n):
        x=(i-.5*(n-1))*.048
        a.box('ink',(x,.4576,-.177),(.034,.001,.104))
        # Narrow root and moving graduation integral to the lever.
        b.pin('dark',x-.012,.472,-.17,.011,.024,0)
        b.box('bezel',(x,.503,-.17),(.029,.009,.020))
        b.box('ivory',(x,.508,-.17),(.029,.002,.002))
    for i in range(1,n):
        _track(a,i*.048-width/2,.013,-.74,end,.049,'charcoal')
    tactile=k in ('cj3','cj4','cl3500','citationm2','citationcj3','citationcj4','citationxls','f6x')
    marks=[(travel*u,name) for u,name in reversed(indices)]
    if reverse=='latch':
        marks.append((.24,'REV'))
    for side in (-1,1):
        # Outboard end cheeks continue outside the handle shadow. Their
        # centre lines are concentric with the moving graduation.
        wall=side*(width/2+.005)
        edge=.096 if n==2 else .101
        inner=width/2+.016
        _track(a,wall,.023,-.74,end,.0535,'bay')
        _track(a,side*(inner+edge)*.5,edge-inner,-.74,end,.06855,'charcoal')
        _track(a,side*(edge-.001),.002,-.74,end,.070,'alloy')
        rib=side*(width/2-.002)
        last=-.74
        for t,name in marks:
            if tactile or name in ('IDLE','REV'):
                _track(a,rib,.004,last,t-.037,.0565,'alloy')
                last=t+.037
            _track(a,rib,.006,t-.012,t+.012,.057,'amber' if name=='REV' else 'ivory',.488)
            _track(a,wall+.003*side,.011,t-.012,t+.012,.0548,'fog',.493)
            _dial(a,side*(edge-.009),t,name)
        _track(a,rib,.004,last,end,.0565,'alloy')
        for t in [-.67,end-.06]:
            a.pin('alloy',wall,.489,-.17+.0535*sin(t),.002,.46+.0535*cos(t)-.488,1)
        # Bright vertical tang on the outboard arm follows the rail scale.
        x=side*(width/2-.014)
        b.box('fog',(x,.503,-.17),(.009,.012,.003))


def _attached(m,kit,name,parent):
    start=len(m['meshes'])
    add(m,kit,name)
    for mesh in m['meshes'][start:]:
        mesh['joint']=parent


def _reverse(m,b,k,s,x,index,parent):
    """A separate finger lift or a gated, long-stroke reverse handle.
    All clearances below are relative to the idle pose of the parent arm.
    """
    deck=s.deck
    q=Parts()
    latch=m['thrust']['reverse']=='latch'
    if deck in ('GVII','GVIII'):
        y,z=.557,-.210
        angle=52
        # Short offset neck and polished top slab above the nose of the grip.
        q.loft('alloy',[[(x+u,h+v,t) for u,v in arc(w,.012,.004,3)]
                        for h,t,w in ((y,z,.016),(.56,-.232,.019),(.58,-.251,.027))])
        q.pad('charcoal',(x,.582,-.255),(.042,.023,.029),.008,0)
        q.pad('chrome',(x,.591,-.255),(.042,.009,.026),.004,0)
        for j in (-1,1):
            q.box('bezel',(x,.596,-.255+j*.005),(.03,.002,.002))
    elif deck in ('DA','DAX'):
        # The trijets reverse the centre engine only. There are three red
        # fire repeaters on the stalks, not three reverse controls.
        centre=s.engines==3
        y,z=.550,-.216
        angle=54 if centre else 48
        for side in (-1,1):
            u=x+side*.011
            q.rod('alloy',(u,y,z),(u,.554,-.239),.004,8)
            q.rod('alloy',(u,.554,-.239),(u,.581,-.256),.0045,8)
        w=.044 if centre else .038
        if k=='f6x':
            q.pad('grey',(x,.581,-.26),(w,.022,.027),.008,0)
            q.box('charcoal',(x,.592,-.26),(.03,.003,.009))
        else:
            q.pin('bezel',x-w/2,.581,-.258,.013,w,0)
            q.pin('grey' if deck=='DAX' else 'bone',x-w/2+.003,.581,-.258,.014,w-.006,0)
            q.box('ink',(x,.595,-.258),(.022,.002,.005))
    elif k=='cl650':
        # Piggyback handle with a small trigger below its broad head.
        y,z=.557,-.223
        angle=55
        q.pad('alloy',(x,y,-.241),(.017,.015,.038),.006,0)
        q.loft('bezel',[[(x+u,h,t+v) for u,v in arc(w,.019,.005,3)]
                        for h,t,w in ((.55,-.257,.02),(.572,-.268,.027),(.588,-.267,.04))])
        q.pin('grey',x-.021,.586,-.267,.014,.042,0)
        q.box('fog',(x,.6,-.267),(.027,.002,.004))
        q.rod('chrome',(x,.56,-.244),(x,.546,-.252),.004)
        q.pin('rubber',x-.014,.546,-.252,.006,.028,0)
    elif k=='citationxls':
        y,z=.553,-.229
        angle=50
        q.rod('alloy',(x,y,z),(x,.576,-.266),.008)
        q.pad('bezel',(x,.58,-.271),(.041,.026,.039),.011,0)
        q.pin('alloy',x-.021,.588,-.279,.007,.042,0)
        for i in range(3):
            q.box('grey',(x,.594,-.277+i*.006),(.027,.002,.002))
    elif deck in ('CL','BD','BD7'):
        # Linear Bombardier quadrant. Lift the paddle to release the idle
        # stop. The travel indicated past it is represented by the latch.
        y,z=.551,-.224 if deck=='CL' else -.211
        angle=45 if deck=='BD' else 27
        q.pad('alloy',(x,y-.001,z-.017),(.021,.012,.035),.005,0)
        if deck=='BD7':
            # Raised lip of the newer Global finger recess.
            q.loft('bezel',[[(x+u,h+v,t) for u,v in arc(w,hg,.004,3)]
                            for t,h,w,hg in ((z-.024,y,.025,.013),(z-.039,.558,.042,.013),
                                             (z-.051,.568,.043,.022))])
            q.pin('chrome',x-.02,.572,z-.05,.006,.04,0)
        elif deck=='BD':
            q.pin('grey',x-.02,.562,z-.041,.013,.04,0)
            q.pin('bezel',x-.017,.562,z-.041,.014,.034,0)
            q.box('fog',(x,.576,z-.041),(.026,.002,.004))
        else:
            q.pad('bone',(x,.559,z-.038),(.04,.022,.028),.008,0)
            q.box('bezel',(x,.57,z-.038),(.034,.002,.007))
    elif deck=='E':
        y,z=.551,-.213
        angle=32
        q.rod('alloy',(x,y,z),(x,.564,-.244),.008)
        q.pad('alloy',(x,.568,-.25),(.04,.023,.033),.009,0)
        for j in (-1,1):
            q.pin('grey',x-.018,.578,-.25+j*.006,.003,.036,0)
    else:
        # Large Citation finger release. Side ears surround the centre web.
        y,z=.546,-.214
        angle=31
        for d in (-1,1):
            q.rod('alloy',(x+d*.012,y,z),(x+d*.012,.556,-.242),.0045,8)
        q.pad('grey',(x,.562,-.249),(.04,.019,.028),.008,0)
        q.pin('bezel',x-.021,.565,-.259,.009,.042,0)
        if k=='citationlong':
            q.box('fog',(x,.572,-.251),(.025,.003,.006))
    # Capture the pivot on a yoke screwed into the parent handle.
    b.rod('charcoal',(x,y,-.173 if k in ('cl650','citationlong') else -.190),(x,y,z),.009,10)
    b.pin('bezel',x-.018,y,z,.010,.036,0)
    q.pin('alloy',x-.019,y,z,.006,.038,0)
    name=('Reverse release ' if latch else 'Reverse handle ')+str(index)
    add(m,q,name,'reverse',(x,y,z),radians(angle),parent=parent)


def _press(m,b,parent,name,p,d,r,bright=False):
    # A collar, a captive plunger and a raised cap. The centre-line points
    # out of the handle; the switch retracts along it when actuated.
    size=sum(i*i for i in d)**.5
    def along(a):
        return tuple(v+a*w/size for v,w in zip(p,d))
    # The retaining lip has a real bore. Keep the stopper behind the
    # deepest stroke rather than letting the plunger enter a solid collar.
    b.rod('charcoal',along(-.021),along(-.0065),r+.003,14)
    normal=np.asarray(d)/size
    u=np.cross(normal,[0.,1.,0.])
    u/=np.linalg.norm(u)
    v=np.cross(normal,u)
    def ring(t,rad):
        return [np.array(along(t))+rad*(cos(h)*u+sin(h)*v) for h in np.arange(14)*tau/14]
    rim=[ring(t,rad) for t,rad in [(-.0065,r+.003),(.002,r+.003),(.003,r+.002),
                                     (.003,r*.83),(-.0065,r*.83)]]
    # A radial loop through the outer wall, front annulus and bore.
    # A planar annulus alone has zero sweep and ambiguous loft winding.
    points,tri=b.groups['alloy']
    first=len(points)
    for row in rim:
        points.extend(row)
    for j in range(len(rim)):
        for i in range(14):
            lo=first+j*14
            hi=first+(j+1)%len(rim)*14
            n=(i+1)%14
            tri.extend(((lo+i,lo+n,hi+n),(lo+i,hi+n,hi+i)))
    q=Parts()
    q.rod('bezel',along(-.002),along(.009),r*.66,12)
    q.rod('ivory' if bright else 'rubber',along(.008),along(.014),r,16)
    q.rod('bezel' if bright else 'fog',along(.014),along(.0148),r*.47,12)
    add(m,q,name,'toga',p,slide=[-.004*i/size for i in d],parent=parent)


def _buttons(m,b,k,s,parent):
    # EASy with wheels has its GA pushbutton on the wheel, not the barrel.
    for side in (-1,1):
        ident=' L' if side<0 else ' R'
        if s.deck=='DA':
            wheel='Captain' if side<0 else 'First officer'
            boss=Parts()
            crew=next(j['pv'][0] for j in m['rig'] if j['id']==wheel)
            _press(m,boss,wheel,'GA wheel'+ident,(crew+side*.129,.726,-.200),
                   (side*.38,.08,1),.0095)
            _attached(m,boss,'GA collar'+ident,wheel)
            continue
        x=side*(s.engines-1)*.024
        if s.deck in ('GVII','GVIII'):
            p=(x+side*.036,.58,-.146)
            d=(side,.39,.62)
            # Separate switch on the stem, below TO/GA.
            b.pin('bezel',x,.532,-.145,.008,.009)
            b.pin('grey',x,.532,-.136,.005,.003)
        elif s.deck=='DAX':
            p=(x+side*(.044 if k=='f6x' else .036),.568,-.166)
            d=(side,.26,.33)
        elif s.deck=='CL':
            p=(x+side*.036,.588,-.16)
            d=(side,.65,.46)
        elif s.deck in ('BD','BD7'):
            p=(x+side*.036,.58,-.147)
            d=(side,.73,.52)
            b.pin('bezel',x,.523,-.156,.008,.013)
            b.pin('fog',x,.523,-.143,.005,.003)
        elif s.deck=='E':
            p=(x+side*.036,.543,-.137)
            d=(side,.22,.78)
        elif s.deck=='P':
            p=(x+side*.036,.57,-.162 if k=='phenom100ex' else -.151)
            d=(side,.45,.74)
            if k=='phenom300ev':
                b.pad('bezel',(x,.538,-.144),(.019,.018,.012),.004)
                b.pin('grey',x,.538,-.14,.005,.004)
        else:
            if s.deck in ('CJ','CJ4') and side>0:
                continue
            p=(x+side*.036,.576,-.155)
            d=(side,.39,.54)
            if s.deck in ('LAT','LON'):
                b.pin('bezel',x+.011*side,.527,-.166,.011,.02)
                b.pin('alloy',x+.011*side,.527,-.146,.007,.004)
        if k in ('cl650','citationlong'):
            p=(x+side*.035,.582,-.165)
            d=(side,.22,.21)
        _press(m,b,parent,('GA' if m['thrust']['mode']=='ga' else 'TOGA')+ident,
               p,d,.011,s.deck in ('GVII','GVIII','CJ','CJ4','P','CL'))


def fit(k,m):
    mode,rev,indices,rated=_CONTROLS[k]
    s=SPECS[k]
    power,=[j for j in m['rig'] if j['channel']=='power']
    parent=power['id']
    m['thrust']=dict(mode=mode,gates=[list(p) for p in indices],reverse=rev)
    if rated is not None:
        m['thrust']['rated']=rated
    # Use the common exhibit deployment time, not an inferred actuator speed.
    a,b=Parts(),Parts()
    _gate(a,b,k,s,indices,rev,power['angle'])
    if rev!='none':
        for i in range(s.engines):
            if s.engines==3 and i!=1:
                continue
            _reverse(m,b,k,s,(i-.5*(s.engines-1))*.048,i+1,parent)
    _buttons(m,b,k,s,parent)
    add(m,a,'Pedestal thrust sector')
    _attached(m,b,'Throttle fittings',parent)
    # The quadrant view is high enough to see the finger lifts ahead of the
    # knobs. Keep lateral controls visible in the wide view too.
    m['views'][3].update(eye=[.023,1.014,-.051],target=[0,.531,-.171],fov=49)
