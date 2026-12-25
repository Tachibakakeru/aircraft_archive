"""AS350 B3e / H125 high skid civil configuration. Coordinates from Airbus
Ground Rescue Booklet H125 rev 1 p.3 orthographic views, in metres. The
dimension callouts take priority over minor differences between projections.
Door shapes and a red/blue finish follow the Airbus H125 brochure p.5.
"""
from pathlib import Path
from functools import lru_cache
from airframe_parts import *
from build_an8 import rail,SIDES
from an2_frame import pad
from build_an124 import stencil
from transport_parts import linear_gear_motion
QA=Path(__file__).resolve().parents[1]/'models_src/qa317/ecureuil'
D,R,H,M=12.94,5.345,3.14,3.335
F,Y,U=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def P(s,y,z):return Vector((D/2-R+M-s,y,z))
def init(stage,length=D):
    reset(length,'red')
    d.ROOT=QA if stage else QA.parents[2]
    (d.ROOT/'models/blender').mkdir(parents=True,exist_ok=True)
    for col,rgb in dict(flame=(.79,.015,.021),merlot=(.352,.007,.016),sea=(.029,.119,.432),
            whiteblue=(.841,.909,.982),silvergrey=(.182,.213,.267),tint=(.013,.044,.073),
            fabric=(.056,.064,.075),steel=(.28,.31,.333),stripe=(.928,.629,.017),
            ice=(.297,.584,.803),screen=(.022,.169,.195),sole=(.017,.018,.021)).items():
        d.M[col]=c.material(col,rgb,.51 if col in ('silvergrey','steel') else .14)
    pane=d.M['tint']
    pane.diffuse_color[3]=.51
    pane.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.51
    pane.surface_render_method='DITHERED'

# nose, transverse radius, keel, crown, section exponent
HULL=[(0,.012,.94,.96,2),(.039,.209,.851,1.089,2.02),(.14,.374,.788,1.212,2.16),
    (.32,.537,.692,1.336,2.27),(.63,.694,.569,1.59,2.48),(.95,.803,.488,1.851,2.65),
    (1.237,.857,.435,2.056,2.78),(1.62,.885,.401,2.15,2.85),(2.02,.898,.39,2.177,2.92),
    (2.82,.881,.405,2.133,2.8),(3.46,.812,.476,2.015,2.58),(4.13,.681,.595,1.885,2.32),
    (4.558,.546,.708,1.776,2.132),(4.96,.378,.856,1.607,2.024),(5.42,.345,.914,1.576,2)]
@lru_cache(maxsize=4096)
def sect(s):return c.profile(HULL,s)

def skin(j,s,t,d=0):
    w,b,h,n=sect(s)
    y=(max(0,1-abs(sin(t))**n))**(1/n) if abs(t)<pi/2-.000001 else 0
    return P(s,j*(w+d)*y,(b+h)/2+(.5*(h-b)+d)*sin(t))

def quad(fn,a,b,l,h):
    return lambda u,v,d=0:fn(a+(b-a)*u,l+(h-l)*v,d)
def sheet(name,fn,mat,part='fuselage',key=None,nu=12,nv=12):
    return strip(name,[[fn(u,v) for u in span(0,1,nu)] for v in span(0,1,nv)],mat,part,key)

def outline(fn,params,rad=.16,n=14,corner_steps=7):
    # rectangle and rounded glazing share corresponding edges, avoiding a
    # planar fan cutting across a double-curved windscreen.
    corners=list(map(Vector,params))
    out=[]
    for i,b in enumerate(corners):
        a=b.lerp(corners[i-1],rad)
        c=b.lerp(corners[(i+1)%4],rad)
        out.extend(fn(*a.lerp(b,t).lerp(b.lerp(c,t),t)) for t in span(0,1,corner_steps)[:-1])
        out.extend(fn(*b.lerp(corners[(i+1)%4],t)) for t in span(rad,1-rad,n)[:-1])
    return out
RECT=[(0,0),(1,0),(1,1),(0,1)]
def glazed(name,fn,points,mat,part='windshield',key=None,r=.18,*,edge_steps=14,rings=19,border_steps=11,corner_steps=7):
    base=outline(lambda a,b:Vector((a,b)),RECT,0.001,edge_steps,corner_steps)
    inner=outline(lambda a,b:Vector((a,b)),points,r,edge_steps,corner_steps)
    mid=sum(inner,Vector((0,0)))/len(inner)
    strip(name+' surround',[[fn(*a.lerp(b,t)) for a,b in zip(base,inner)] for t in span(0,1,border_steps)],mat,part,key,True)
    def ring(k,e):return [fn(*mid.lerp(v,k),e) for v in inner]
    strip(name+' rubber',[ring(k,e) for k,e in ((1,0),(.993,.005),(.951,.006),(.946,-.004),(.955,-.013),(1,-.008),(1,0))],'sole',part,key,True)
    strip(name+' glass',[ring(f,-.004) for f in span(.948,.001,26 if name=='Windscreen' else rings)],'tint',part,key,True,False)

def edge(fn,u,v,uu,vv,n=18,d=0):
    return [fn(u+(uu-u)*t,v+(vv-v)*t,d) for t in span(0,1,n)]
def loop(fn,d=0):
    return [p for a,b in zip(RECT,RECT[1:]+RECT[:1]) for p in edge(fn,*a,*b,16,d)[:-1]]
def sill(fn,name,part,key,mat='ink'):
    depth=.008 if name.startswith('Inner lip pilot') else .022
    strip(name,[loop(fn,o) for o in (0,-.004,-depth)],mat,part,key,True)
def facing(a,b,c,d,t):return a+(b-a)*max(0,min(1,(t-c)/(d-c)))
def cell(j,sa,sb,lo,hi,extra=0):
    def fn(u,v,d=0):
        t=lo+(hi-lo)*v
        a=sa(t) if callable(sa) else sa
        b=sb(t) if callable(sb) else sb
        return skin(j,a+(b-a)*u,t,d+extra)
    return fn

def badge(fn,u,v,part,key):
    rail('Door pull',[fn(u+t,v,.009+.026*sin(pi*t/.118)) for t in span(0,.118,11)],.009,'steel',part,key)
    oval('Lock',fn(u-.018,v,.008),(.013,.011,.013),'silver',part,key)

def windows(fn,tag,key,part):
    upper=quad(fn,0,1,.463,1)
    lower=quad(fn,0,1,0,.463)
    glazed('Pilot '+tag,upper,[(.055,.065),(.917,.119),(.954,.918),(.056,.89)],'flame',part,key,.21)
    glazed('Observation '+tag,lower,[(.073,.109),(.83,.189),(.916,.915),(.057,.871)],'flame',part,key,.28)
    # Sliding vent guides and latch are on the inner face of each crew window.
    for v in (.611,.86):
        rail('Vent rail',edge(fn,.266,v,.824,v,d=-.018),.004,'steel',part,key)
    for u in (.284,.60):rail('Vent stile',edge(fn,u,.61,u,.861,d=-.018),.005,'steel',part,key)
    badge(fn,.784,.464,part,key)
    rail('Door armrest',edge(fn,.253,.455,.804,.455,d=-.045),.021,'fabric',part,key)

def hang(fn,key,side,channel,aft=False,angle=68,part='cockpit'):
    front=1 if aft else 0
    p,q=[fn(front,t,.036) for t in (.127,.876)]
    if part=='cockpit' or channel=='cabin_doors':
        y=max(abs(fn(front,t).y) for t in span(0,1,35))+.039
        p.y=q.y=side*y
        if part=='cockpit':p.y-=side*.046
        for a in (p,q):a.x+=-.037 if aft else .061
    joint(key,p,q-p,rad(angle*side*(1 if aft else -1)),channel,part)
    for t in (.133,.859):
        z=p.lerp(q,t)
        ax=(q-p).normalized()
        rod('Hinge pin '+key,z-.034*ax,z+.034*ax,.012,'steel',part,key)
        rod('Hinge strap '+key,z,fn(.958 if aft else .052,t*.749+.127,.012),.011,'silvergrey',part,key)

def cabin(j,tag):
    # Windows on the aircraft right-hand crew door extend farther aft.
    low,high=-.665,.672
    a=lambda t:facing(.773,1.421,low,high,t)
    b=lambda t:facing(1.657 if j>0 else 1.985,1.913 if j>0 else 2.341,low,high,t)
    e=lambda t:facing(2.624,2.857,low,high,t)
    # Side window/windscreen boundary changes with the height of the jamb.
    for name,l,h in [('Belly',-pi/2,low),('Sill',low,-.029),('Brow',-.029,high),('Roof',high,pi/2)]:
        stop=lambda t:.264 if t>high else facing(.18,.264,-.029,high,t)
        fn=cell(j,0,stop,l,h)
        sheet('Nose '+name,fn,'flame',nu=16,nv=18)
        if name=='Brow':
            def screen(u,v,off=0):
                t=l+v*(pi/2-l)
                if t>high:
                    x=(t-high)/(pi/2-high)
                    t=high+(pi/2-high)*(1-(1-x)**1.55*(1+.55*x))
                nose=stop(t)
                return skin(j,nose+(a(t)-nose)*u,t,off)
            glazed('Windscreen',screen,[(.351,.041),(.949,.072),(.948,.996),(.119,.998)],'flame',r=.145)
        elif name=='Roof':continue
        elif name=='Sill':
            glazed('Chin light',cell(j,stop,a,l,h),[(.193,.058),(.917,.062),(.929,.92),(.197,.882)],'flame',r=.33)
        else:sheet('Toe',cell(j,stop,a,l,h),'flame',nu=16,nv=16)
    for name,lo,hi in [('Deck',-pi/2,low),('Crown',high,pi/2)]:
        for l,h in ((a,b),(b,e)):
            fn=cell(j,l,h,lo,hi)
            if name=='Crown' and l==a:
                glazed('Skylight',fn,[(.09,.14),(.782,.193),(.738,.864),(.129,.887)],'flame',r=.24)
            else:sheet(name,fn,'flame',nu=16,nv=19)
    def frame(key,aa,bb,channel,part):
        # Support seals sit on the aperture. Leave enough stand-off for
        # trim to pass by the curved roof on the running rail.
        fn=cell(j,aa,bb,low,high)
        tile=quad(fn,.019,.981,.011,.989)
        def q(u,v,d=0):
            if part=='cockpit':
                v+=.038*max(0,1-u/.107)**2*max(0,1-v/.082)**2
            return tile(u,v,d)
        sill(fn,'Reveal '+key,part,None)
        return q
    key='pilot_'+tag
    fn=frame(key,a,b,'crew_door','cockpit')
    hang(fn,key,j,'crew_door',angle=64)
    sill(fn,'Inner lip '+key,'cockpit',key)
    windows(fn,tag,key,'cockpit')
    key='passenger_'+tag
    fn=frame(key,b,e,'cabin_doors','fuselage')
    if j>0:
        slide('runner_L','cabin_doors','fuselage',(0,.177,0),motion=[(0,0),(.19,1),(1,1)])
        rod('Sliding carriage',fn(.918,.026,-.042),fn(.956,.026,-.042),.012,'steel','fuselage','runner_L')
        slide(key,'cabin_doors','fuselage',(-.91,0,0),'runner_L',motion=[(0,0),(.21,0),(1,1)])
        for t in (low-.034,high+.034):
            rail('Door guide',[skin(j,s,t,.022) for s in span(e(t),e(t)+1.017,26)],.012,'silvergrey','fuselage')
        glazed('Sliding light',quad(fn,0,1,.315,1),[(.068,.109),(.93,.12),(.926,.88),(.072,.906)],'flame','fuselage',key)
        sheet('Slide kick panel',quad(fn,0,1,0,.315),'flame','fuselage',key)
        badge(fn,.06,.35,'fuselage',key)
    else:
        hang(fn,key,j,'cabin_doors',True,64,'fuselage')
        glazed('Extension light',quad(fn,0,1,.392,1),[(.126,.089),(.911,.116),(.892,.96),(.115,.88)],'flame','fuselage',key,.27)
        sheet('Extension sill',quad(fn,0,1,0,.392),'flame','fuselage',key)
    sill(fn,'Inner lip '+key,'fuselage',key)
    return e,low,high


def hold_box(j,tag,key,fn,paint='flame',part='fuselage'):
    q=quad(fn,.031,.972,.042,.953)
    door=quad(q,.012,.988,.019,.981)
    for i,(a,b) in enumerate(zip(RECT,RECT[1:]+RECT[:1])):
        strip('Recess '+key,[edge(fn,*a,*b,23),edge(q,*a,*b,23)],paint,part)
    sill(q,'Aperture '+key,part,None)
    hang(door,key,j,'cargo_aft',True,72,part)
    sill(door,'Lip '+key,part,key)
    sheet('Baggage hatch '+key,door,paint,part,key,24,24)
    def inside(u,v,o=0):
        p=q(u,v)
        return Vector((p.x,p.y*.424,p.z))
    strip('Luggage box '+tag,[loop(q,-.027),loop(inside)],'silvergrey',part,None,True)
    sheet('Hold lining '+tag,inside,'fabric',part)
    for x in (.22,.51,.83):
        rail('Hold runner',[q(x,.02,-.041),inside(x,.02)],.009,'steel',part)
    badge(door,.093,.57,part,key)
    return door

def baggage(j,tag,front,low,high):
    # Separate starboard and port baggage spaces, plus the short aft
    # compartment on the port side. Follow the rising keel to the boom.
    for lo,hi in ((-pi/2,low),(low,.211),(.211,pi/2)):
        fn=cell(j,front,4.069,lo,hi)
        if lo==low:
            fn=hold_box(j,tag,'luggage_'+tag,fn)
            key='luggage_'+tag
        else:
            sheet('Tank surround',fn,'flame',nu=26,nv=28)
            key=None
        # Registered blue and silver diagonal stripes across opening hatches.
        for l,h,col in ((.437,.502,'whiteblue'),(.505,.715,'sea'),(.719,.748,'whiteblue')):
            def ribbon(u,v):
                t=lo+v*(hi-lo)
                k=l+(h-l)*u+.263*t
                return fn(k,v,.004)
            sheet('Livery',ribbon,col,'fuselage',key,3,29)
        q=cell(j,4.069,4.758,lo,hi)
        if j>0 and lo==low:hold_box(j,tag,'hold_L',q)
        else:sheet('Tail cone',q,'flame',nu=10,nv=24)
    sheet('Boom mount',cell(j,4.758,5.36,-pi/2,pi/2),'flame',nu=15,nv=34)
    p=skin(j,4.169,.371,.003)
    rod('Fuel cap',p,p+Y*j*.021,.046,'silvergrey','fuselage',None,27)

def block(name,s,y,z,l,w,h,col,part='cockpit',key=None,tilt=0):
    r=Matrix.Rotation(rad(tilt),3,Y)
    pad(name,P(s,y,z),r@F,Y,r@U,l*.5,w*.5,h*.5,col,part,key)

def cabin_floor():
    block('Cabin pan',1.751,0,.72,2.114,1.39,.074,'fabric')
    block('Backhead',2.695,0,1.284,.085,1.447,1.186,'silvergrey','fuselage')
    for row,s,ys in [('Flight',1.501,(-.408,.408)),('Bench',2.331,(-.521,-.171,.171,.521))]:
        part='cockpit' if row=='Flight' else 'fuselage'
        for y in ys:
            w=.439 if row=='Flight' else .325
            block(row+' seat base',s,y,.882,.413,w*.91,.257,'silvergrey',part)
            block(row+' seat cushion',s,y,1.011,.46,w,.087,'fabric',part)
            block(row+' seat back',s+.208,y,1.303,.113,w,.622,'fabric',part,tilt=-9)
            block(row+' headrest',s+.268,y,1.665,.125,w*.636,.151,'fabric',part,tilt=-9)
            for i in (-1,1):
                rail('Harness',[P(s+.238,y+i*w*.25,1.575),P(s+.102,y+i*w*.24,1.155),P(s+.021,y,1.058)],.009,'steel',part)
    block('Pedestal',1.17,0,1,.768,.256,.453,'silvergrey')
    block('Instrument coaming',.846,0,1.261,.313,.994,.365,'sole')
    for y in (-.269,.085,.325):
        w=.326 if y<.2 else .146
        block('Display bezel',1.009,y,1.282,.034,w,.229,'ink')
        block('Flight display',1.031,y,1.29,.018,w*.865,.181,'screen')
        block('Attitude bar',1.044,y,1.286,.008,w*.641,.007,'whiteblue')
        for n in range(5):rod('Key',P(1.022,y+w*(n-2)*.16,1.18),P(1.032,y+w*(n-2)*.16,1.18),.009,'steel','cockpit')
    for i in range(4):
        for side in (-1,1):
            rod('Control',P(1.098+i*.084,.081*side,1.211),P(1.098+i*.084,.081*side,1.239),.014,'ink','cockpit')
    rail('Cyclic',[P(1.166,-.402,.747),P(1.193,-.407,.961),P(1.26,-.407,1.201)],.018,'steel','cockpit')
    block('Grip',1.26,-.407,1.209,.072,.058,.121,'sole')
    rail('Collective',[P(1.51,-.149,.892),P(1.293,-.15,1.071)],.016,'ink','cockpit')
    for y in (-.32,-.52):
        block('Pedal',.883,y,.83,.086,.144,.03,'sole')
    for j,tag in SIDES:
        # Wipers on the two forward panes.
        glass=cell(j,lambda t:facing(.18,.264,-.029,.672,t),lambda t:facing(.773,1.421,-.665,.672,t),-.029,pi/2)
        rail('Wiper',edge(glass,.106,.846,.736,.691,d=.031),.006,'steel','windshield')
        rail('Blade',edge(glass,.389,.768,.922,.631,d=.018),.008,'sole','windshield')
        rod('Lamp socket',P(.303,.111*j,.745),P(.236,.111*j,.69),.057,'ink','cockpit',None,24)
        oval('Lamp lens',P(.237,.111*j,.687),(.041,.052,.041),'gold','cockpit')

def skids():
    for j,tag in SIDES:
        # High skids on sprung, bowed cross tubes with wear shoes.
        s=1.026*j
        path=[P(1.277+.632*t,s,.043+.26*(1-t)**1.74) for t in span(0,1,17)]
        path+=[P(4.405,s,.043),P(4.529,s,.058)]
        rail('Runner '+tag,path,.037,'silvergrey','gear')
        for u in (1.96,2.65,3.67,4.213):
            rod('Wear strip',P(u-.091,s,.022),P(u+.091,s,.022),.022,'sole','gear',None,20)
        for u,z in ((2.588,.491),(4.055,.715)):
            start=.046
            ys=span(.315,1.026,19)
            curve=[P(u,j*y,start+(z-start)*math.sqrt(max(0,1-((y-.315)/.713)**3.75))) for y in ys]
            rail('Cross tube '+tag,curve+[P(u,s,.055)],.039,'silvergrey','gear')
            rod('Saddle '+tag,P(u-.092,s,.063),P(u+.092,s,.063),.05,'steel','gear')
            rod('Saddle pin',P(u,s-.059,.077),P(u,s+.059,.077),.012,'ink','gear')
        for u in (1.713,2.588,3.556):
            rail('Step brace '+tag,[P(u,.416*j,sect(u)[1]+.115),P(u,.737*j,.326),P(u,1.002*j,.318)],.022,'steel','gear')
        block('Step '+tag,2.612,j*.988,.323,2.385,.168,.037,'sole','gear')
        for z in (.928,1.046):
            rod('Step trim',P(1.43,j*z,.341),P(3.798,j*z,.341),.007,'silver','gear')
        for x in (1.679,2.514,3.491):
            block('Grip tape',x,j*.987,.345,.284,.114,.007,'silvergrey','gear')

def boom_text(text,fn,colour):
    """Break up long glyph triangles before fitting text to a narrow cone."""
    import bmesh
    stencil(text,lambda u,v:(u,v,0),colour)
    ob=d.OBJECTS[-1]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    # Only slope along the short axis causes chords to dive below the skin.
    for _ in range(3):
        edges=[e for e in bm.edges if abs(e.verts[0].co.y-e.verts[1].co.y)>.25]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    for p in bm.verts:p.co=fn(*p.co.xy)
    bm.to_mesh(ob.data)
    bm.free()
