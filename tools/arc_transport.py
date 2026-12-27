"""Antonov transports and mission variants. Metres, X right, Y up, -Z nose.
The flight deck and the cabin section have independent end bulkheads.
Sources and reconstructed features: models/blender/arc-transport.md.
"""
from math import sin, cos, pi, radians, tau
from typing import NamedTuple

import numpy as np

from executive_interiors import Parts, PALETTE, arc
from rotor_interiors import shoulder_webbing


PALETTE.update(
    atMetal=(.223,.262,.278), atIce=(.502,.612,.633), atSage=(.207,.361,.333),
    atOcean=(.108,.279,.301), atBlue=(.132,.234,.336), atDark=(.019,.027,.031),
    atBlack=(.006,.009,.012), atSlate=(.066,.078,.091), atPale=(.607,.668,.654),
    atTan=(.411,.282,.177), atKhaki=(.204,.221,.132), atGrey=(.318,.366,.39),
    atGold=(.88,.518,.033), atPumpkin=(.75,.211,.025), atRed=(.671,.028,.016),
    atGrass=(.087,.397,.244), atCanvas=(.343,.369,.251), atDenim=(.04,.094,.196),
    atCord=(.187,.148,.101), atPine=(.07,.166,.13), atTeal=(.052,.124,.128),
    atLinen=(.792,.697,.494), atCream=(.657,.581,.443), atLeather=(.527,.383,.219),
    atMap=(.363,.487,.498), atPhosphor=(.057,.254,.207), atAqua=(.174,.426,.548),
    sgPaperAT=(.881,.859,.764))
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
SIDES=(-1,1)
PROPS=('an26','an30','an32','an132')
LEGACY=PROPS[:3]
FLOOR=3.0


class Spec(NamedTuple):
    deck: str
    suite: str
    seat: float            # pilot lateral station
    face: float            # instrument panel station
    post: float            # first windshield corner
    roof: float
    panel: str
    liner: str
    cloth: str
    width: float           # cabin section maximum beam
    height: float
    end: float             # cabin section back wall
    windows: tuple


TYPES={
    'an26':Spec('An-26','AI-24VT / analogue',.546,-.725,.665,1.831,
                'atDark','atGrey','atCanvas',2.74,1.82,11.94,(4.6,6.02,7.44,8.86,10.28)),
    'an30':Spec('An-30','Raised deck / optical survey',.528,-.694,.61,1.797,
                'atDark','atPine','atTan',2.64,1.89,12.53,(3.75,4.71,5.67,8.83,9.79,10.75)),
    'an32':Spec('An-32B','AI-20 / analogue',.559,-.741,.68,1.863,
                'atBlue','atIce','atDenim',2.78,1.84,12.62,(4.55,5.98,7.41,8.84,10.27)),
    'an132':Spec('An-132D','Primus Epic / UR-EXK',.586,-.763,.71,1.889,
                 'atSlate','ivory','atGrey',2.75,1.81,12.33,(4.82,7.58,10.34)),
    'an71':Spec('An-71','D-436K / test installation',.571,-.727,.741,1.95,
                'atSage','atGrey','atKhaki',2.68,2.09,11.63,()),
    'an72':Spec('An-72','D-36 / transport',.571,-.727,.741,1.95,
                'atOcean','atSage','atBlue',2.74,2.19,13.84,(4.48,6.18,8.38,10.58)),
    'an74':Spec('An-74','D-36 / executive cabin study',.571,-.727,.741,1.95,
                'atSage','atIce','atTan',2.63,2.02,13.51,(4.89,10.18,11.17))
}


def block(a,m,p,size,r=.011,axis=2):
    """Short rounded extrusion, for instruments and hard trim."""
    i,j=(axis+1)%3,(axis+2)%3
    rows=[]
    for side in SIDES:
        row=[]
        for u,v in arc(size[i],size[j],r,3):
            vtx=list(p)
            vtx[i]+=u
            vtx[j]+=v
            vtx[axis]+=side*size[axis]/2
            row.append(vtx)
        rows.append(row)
    a.loft(m,rows)


def path(a,m,r,pts,n=7):
    for p,q in zip(pts,pts[1:]):
        a.rod(m,p,q,r,n)


def repeat(o,a,name,stations):
    start=len(o.meshes)
    o.save(a,name)
    for e in o.meshes[start:]:
        e['repeatZ']=list(stations)


def rounded_strip(a,m,path2d,z0,z1,t):
    # Each pair of rows forms a narrow, solid, full-length lining strip.
    for (x,y),(u,v) in zip(path2d,path2d[1:]):
        d=np.hypot(x-u,y-v)
        dx,dy=t*(v-y)/d,t*(x-u)/d
        a.loft(m,[[(x,y,z),(u,v,z),(u+dx,v+dy,z),(x+dx,y+dy,z)] for z in (z0,z1)])


def glass_frame(a,m,corners,r):
    path(a,m,r,corners+corners[:1],10)


def opening(a,x,y,z,w,h,interval,bottom,top,wall,trim,r):
    """Cut an actual radiused aperture in a planar sidewall. Four corner
    webs meet the flat sill and header. The lip is a continuous reveal."""
    lo,hi=interval
    sign=1 if x>0 else -1
    for l,u,b,t in ((lo,z-w/2,bottom,top),(z+w/2,hi,bottom,top),
                    (z-w/2,z+w/2,bottom,y-h/2),(z-w/2,z+w/2,y+h/2,top)):
        if u>l and t>b:
            a.box(wall,(x+sign*.018,(b+t)/2,(l+u)/2),(.036,t-b,u-l))
    r=min(r,w*.487,h*.487)
    for j,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        corner=(y+sy*h/2,z+sz*w/2)
        pts=[(corner[0]+r*(cos(t)-sy),corner[1]+r*(sin(t)-sz))
             for t in np.linspace(j*pi/2,(j+1)*pi/2,8)]
        # Each corner is concave on the pane side. A fan from the square
        # corner doubles back through the arc near both tangencies.
        for p,q in zip(pts,pts[1:]):
            outline=[p,q]
            for v,d in (q,p):
                if abs(v-corner[0])>1e-6:
                    outline.append((corner[0],d))
            a.loft(wall,[[(xx,b,d) for b,d in outline] for xx in (x,x+sign*.036)])
    # The surface of a recess faces into the aperture.
    fs=a.groups[trim][1]
    start=len(fs)
    a.loft(trim,[[(xx,y+u,z+v) for u,v in arc(h+2*dr,w+2*dr,r+dr,8)]
                 for xx,dr in ((x+sign*.032,0),(x,0),(x-sign*.017,.014),
                               (x-sign*.021,.038),(x,.059))],False)
    fs[start:]=[(u,c,b) for u,b,c in fs[start:]]


def flight_shell(o,k,s):
    a=Parts()
    prop=k in PROPS
    w=1.172 if prop else 1.252
    h=s.roof
    nose=s.face-.656
    lip=1.052 if k!='an30' else 1.099
    cut=.482 if prop else .584
    a.box('atSlate',(0,-.029,(nose+2.355)/2),(2*w,.058,2.355-nose))
    a.box(s.liner,(0,lip/2,nose),(2*w,lip,.043))
    a.box(s.liner,(0,1.574,2.312),(2*w,.76,.065))
    a.box('atMetal',(0,.608,2.302),(2*w,1.216,.077))
    block(a,'atDark',(0,.858,2.249),(.629,1.718,.035),.095)
    block(a,s.liner,(0,.858,2.222),(.582,1.682,.027),.081)
    a.pin('chrome',.224,.962,2.173,.023,.043)
    a.pin('atDark',.087,.962,2.178,.013,.154,0)
    # Roof crown is faceted along the perimeter, leaving the glazing open.
    contour=[(w*cos(t),h-.28+.28*sin(t)) for t in np.linspace(0,pi,23)]
    rounded_strip(a,s.liner,contour,nose+.39,2.354,.04)
    for i in SIDES:
        a.box(s.liner,(i*w,lip*.5,(nose+2.35)/2),(.052,lip,2.35-nose))
        if k in ('an26','an32') and i<0:
            opening(a,i*w,1.301,1.442,.463,.424,(cut,2.35),lip,h-.28,
                    s.liner,'atDark',.208)
        else:
            a.box(s.liner,(i*w,(lip+h-.28)/2,(cut+2.35)/2),(.056,h-.28-lip,2.35-cut))
        a.box(s.liner,(i*(w-.132),.323,.139),(.257,.641,2.572))
        # Unequal top and bottom lines of the front windows. The jet
        # pair has a small triangular pane over the side light.
        low=[(0,lip,nose),(i*s.post,lip+.025,nose+.139),
             (i*(w-.047),lip-.022,nose+.602),(i*w,lip-.022,cut)]
        high=[(0,h-.164,nose+.383),(i*(s.post-.07),h-.145,nose+.494),
              (i*(w-.154),h-.196,nose+.801),(i*w,h-.28,cut)]
        for j in range(3):
            p,q,r,v=low[j],low[j+1],high[j+1],high[j]
            glass_frame(a,'atDark',[p,q,r,v],.047 if j<2 else .036)
            a.rod(s.liner,p,v,.041 if j else .034,10)
            # Fill the opaque eyebrow above each separate pane.
            a.loft(s.liner,[[(x,y,z),(x,h+.02,z),(x,h+.02,z+.098),(x,y,z+.055)]
                            for x,y,z in (v,r)])
            a.loft(s.liner,[[(x,y+.006,z),(x,y-.125,z),(x,y-.125,z-.095),(x,y,z-.095)]
                            for x,y,z in (p,q)])
        if not prop:
            path(a,s.liner,.021,[np.array(high[2])*.64+np.array(low[2])*.36,
                                  np.array(high[3])*.93+np.array(low[3])*.07])
        else:
            a.rod('atMetal',(i*(w-.052),lip-.011,.055),(i*(w-.104),h-.235,.055),.024)
        a.rod('atDark',(i*.126,lip+.026,nose+.089),(i*.492,lip+.19,nose+.29),.009)
        a.rod('rubber',(i*.278,lip+.112,nose+.191),(i*.571,lip+.222,nose+.344),.012)
        a.rod(s.liner,(i*(w-.068),lip-.041,cut),(i*(w-.068),h-.239,cut),.055,12)
        for j in range(3):
            a.box('atMetal',(i*(w-.14),.649,-.498+.24*j),(.212,.022,.223))
            for n in range(5):
                a.box('atDark',(i*(w-.14),.666,-.57+j*.24+n*.037),(.161,.016,.017))
        a.box('atMetal',(i*.543,.018,-.445),(.535,.028,1.023))
        for j in SIDES:
            a.box('atDark',(i*s.seat+.181*j,.022,.34),(.037,.033,.731))
    o.save(a,'Flight shell and windscreens')


def chair(a,x,z,cloth,style='pilot',yaw=0):
    """Local frame also used for the transverse mission crew stations."""
    b=Parts()
    aft=style in ('visitor','lounge')
    lounge=style=='lounge'
    span=.538 if lounge else .435 if aft else .466
    base=.439 if aft else .406
    b.box('atDark',(0,.059,0),(.348,.055,.357))
    block(b,'atMetal',(0,.22,0),(.295,.302,.291),.041,1)
    b.pad(cloth,(0,base,0),(span,.119,.451),.058,1,.032)
    # Rolled shoulders, separate headrest and a raked pan.
    b.loft(cloth,[[(u,y,d+v) for v,u in arc(t,w,.038,4)] for y,d,w,t in
                  ((base,.196,span,.113),(.616,.225,span,.127),
                   (.934,.281,span-.009,.108),(1.053,.306,span-.054,.087))])
    if style not in ('visitor','observer'):
        b.pad(cloth,(0,1.087,.29),(span*.748,.21,.149),.059,2,.028)
        for i in SIDES:
            path(b,'atMetal',.016,[(i*.185,.342,.108),(i*.185,.533,.31),
                                    (i*.185,1.012,.37),(i*.115,1.066,.37)])
    if lounge:
        for p in (.618,.811,.993):
            b.pad('atLinen',(0,p,.207+.14*(p-.618)),(.384,.177,.108),.033)
    for i in SIDES:
        if style in ('pilot','engineer'):
            shoulder_webbing(b,'atDark',[(i*.105,1.03,.337),(i*.105,1.053,.181),
                              (i*.094,.869,.165),(i*.082,.597,.127),(i*.061,.495,-.027)],.038,.006)
            b.box('chrome',(i*.062,.5,-.024),(.048,.008,.032))
        if style!='observer':
            b.rod('atMetal',(i*span*.509,.436,.16),(i*span*.509,.621,.16),.013)
            block(b,cloth if lounge else 'atDark',(i*span*.509,.63,.037),
                  (.077 if lounge else .04,.057,.332),.017,1)
        b.box('atDark',(i*.104,base+.063,-.112),(.181,.009,.042))
        b.box('alloy',(i*.032,base+.072,-.112),(.041,.011,.048))
    for m,(vs,fs) in b.groups.items():
        v,f=a.groups[m]
        n=len(v)
        v.extend((x+u*cos(yaw)+d*sin(yaw),y,z-u*sin(yaw)+d*cos(yaw)) for u,y,d in vs)
        f.extend((u+n,y+n,d+n) for u,y,d in fs)


def keys(a,x,y,z,n,m,step=.024,axis=2,color='atMetal',pattern=0):
    """Key banks on forward, horizontal and side-facing panels."""
    for i in range(n):
        for j in range(m):
            u=(i-(n-1)*.5)*step
            v=(j-(m-1)*.5)*step
            p=[(x,y+v,z+u),(x+u,y,z+v),(x+u,y+v,z)][axis]
            size=[.71*step,.71*step,.71*step]
            size[axis]=.009
            mat=color
            if pattern and (i+3*j)%pattern==0:
                mat=('atRed','ivory','atGold','atGrass')[i%4]
            a.box(mat,p,size)


def instrument(a,x,y,z,r,mode=0):
    """Thin metal retaining ring and clock face with major graduations."""
    a.rod('atBlack',(x,y,z-.003),(x,y,z+.012),r,22)
    a.rod('atMetal',(x,y,z+.012),(x,y,z+.014),r*.916,22)
    a.rod('atDark' if mode!=3 else 'atIce',(x,y,z+.014),(x,y,z+.016),r*.862,22)
    for j in range(12 if r>.034 else 8):
        t=tau*j/(12 if r>.034 else 8)
        mat='atRed' if j==4 and mode==1 else 'atBlack' if mode==3 else 'ivory'
        a.box(mat,(x+sin(t)*r*.74,y+cos(t)*r*.74,z+.017),
              (.0026+.002*abs(sin(t)),.0026+.002*abs(cos(t)),.0013))
    t=(.846,4.232,5.274,2.692)[mode]
    a.rod('ivory' if mode!=3 else 'atBlack',(x-.16*r*sin(t),y-.16*r*cos(t),z+.019),
          (x+.698*r*sin(t),y+.698*r*cos(t),z+.019),.0017,5)
    if r>.039:
        a.pin('alloy',x,y,z+.016,.005,.006)
        for i in SIDES:
            a.box('atGrey',(x+i*r*.42,y-r*.294,z+.017),(.015,.004,.001))


def display(o,a,kind,x,y,z,w,h=None):
    h=h or w
    block(a,'atDark',(x,y,z+.011),(w+.022,h+.022,.027),.009)
    a.box('ink',(x,y,z+.026),(w,h,.003))
    o.displays.append(dict(kind=kind,centre=[x,y,z+.0284],w=w,h=h))
    for i in SIDES:
        if w>.165:
            keys(a,x+i*(w/2+.006),y,z+.027,1,9,.018,color='atGrey')
        else:
            for j in SIDES:
                a.pin('alloy',x+i*w*.514,y+j*h*.51,z+.025,.0024,.003)


def panel_switch(o,a,name,ch,x,y,z,color,throw=-49):
    a.pin('chrome',x,y,z,.014,.008)
    a.pin('atDark',x,y,z+.008,.01,.006)
    b=Parts()
    b.rod('chrome',(x,y,z+.016),(x,y-.012,z+.046),.004)
    b.rod(color,(x,y-.011,z+.041),(x,y-.019,z+.059),.008)
    o.joint(b,name,ch,(x,y,z+.016),X,radians(throw))


def radar(a,z,h,body):
    block(a,body,(0,h,z-.052),(.259,.206,.204),.027)
    block(a,'atDark',(0,h+.015,z+.058),(.23,.149,.038),.026)
    block(a,'atMap',(0,h+.016,z+.081),(.184,.115,.012),.034)
    a.box('atBlack',(0,h+.018,z+.089),(.002,.081,.001))
    for i in (-1,0,1):
        a.pin('atBlack',.074*i,h-.078,z+.069,.014,.027)
    a.box('atMetal',(0,h-.111,z-.042),(.27,.031,.218))


# Optical stations (m), not screen texture variants. The early radar sits
# in a notch in the centre; the survey ship leaves a clear upper brow.
PANEL={
    # half-width, bottom, crown, panel step, lower edge, inner cluster span
    'an26':(.998,.553,1.071,.091,.562,.259),
    'an30':(.971,.588,1.10,.009,.593,.287),
    'an32':(1.03,.542,1.085,.097,.518,.242),
    'an132':(1.021,.61,1.049,.014,.595,.385),
    'an71':(1.106,.628,1.078,.035,.608,.324),
    'an72':(1.086,.625,1.057,.015,.622,.345),
    'an74':(1.086,.625,1.057,.015,.622,.345)
}


def panel(o,k,s):
    a=Parts()
    w,base,top,notch,heel,c=PANEL[k]
    z=s.face
    modern=k=='an132'
    prop=k in PROPS
    rows=[(0,heel,top-notch),(.135,heel,top-notch),(.16,heel,top),
          (c,base,top),(w*.732,base,top),(w*.9,base+.023,top-.026),
          (w,base+.059,top-.107)]
    if modern:
        rows=[(0,heel,top),(.897,base,top),(w,base+.037,top-.031)]
    shape=[(-x,y,u) for x,y,u in rows[:0:-1]]+rows
    a.loft(s.panel,[[(x,y,z),(x,y,z-.317),(x,u,z-.317),(x,u,z)] for x,y,u in shape])
    a.loft('atDark',[[(x,u,z+.066),(x,u+.037,z+.066),(x,u+.019,z-.34),(x,u-.016,z-.34)]
                     for x,y,u in shape])
    for i in SIDES:
        a.box(s.panel,(i*(w+.037),.556,z-.171),(.102,.806,.316))
        if not modern:
            block(a,s.panel,(i*(c+(w-c)/2),.806,z+.003),(w-c-.03,.385,.012),.023)
        a.box('atBlack',(i*c,(top+base)/2,z+.009),(.006,top-base-.024,.008))
    if modern:
        # UR-EXK: side-by-side PFD / map | standby | systems / PFD.
        for i in SIDES:
            display(o,a,'pfd',i*.708,.843,z,.399,.325)
            display(o,a,'nav' if i<0 else 'eng',i*.269,.843,z,.389,.325)
        display(o,a,'standby',0,.923,z,.079,.086)
        # Space below the standby display belongs to the gear switch on UR-EXK.
        block(a,'atSlate',(0,1.038,z+.064),(1.262,.109,.093),.016)
        for i in SIDES:
            keys(a,i*.424,1.036,z+.116,10,3,.024,color='atGrey')
        for i in range(-3,4):
            a.pin('atBlack',i*.065,1.034,z+.11,.019,.016)
            a.pin('atGrey',i*.065,1.034,z+.126,.013,.006)
    else:
        # Positions relative to the wheel centre, outer instruments first.
        for i in SIDES:
            x=i*s.seat
            y=.895 if prop else .866
            if k=='an30':y=.925
            display(o,a,'attitude',x,y,z+.01,.112 if prop else .135)
            display(o,a,'hsi',x,y-.146,z+.01,.099 if prop else .11)
            for j in SIDES:
                for n in range(3 if prop else 2):
                    u=x+j*(.135 if prop else .149)
                    instrument(a,u,y+.07-.11*n,z+.011,.044 if prop else .046,(n+(j>0))%3)
            if prop:
                for n in range(4):
                    instrument(a,x+i*(.221+(n%2)*.087),.74+.104*(n//2),z+.009,.039,n%3)
                for n in range(5):
                    instrument(a,x+i*(.084*n-.143),base+.062,z+.007,.033,(n+1)%3)
                keys(a,x+i*.284,.943,z+.017,4,2,.022,color='atMetal',pattern=7)
            else:
                instrument(a,x+i*.276,.882,z+.012,.053,2)
                instrument(a,x+i*.267,.751,z+.012,.048,1)
                keys(a,x+i*.374,.816,z+.018,3,6,.025,color='atDark',pattern=8)
                keys(a,x,.977,z+.018,5,1,.028,color='atMetal')
        if k in ('an26','an32'):
            radar(a,z,top-notch+.149,'atBlack' if k=='an26' else 'atMetal')
            for i in SIDES:
                display(o,a,'engine'+str(1 if i<0 else 2),i*.059,.886,z,.087)
                for j in range(2):
                    for n in range(2):
                        instrument(a,i*(.053+j*.097),.667+n*.094,z,.042,2-j)
                for j in range(3):
                    a.box('atRed',(i*(.164+j*.026),.89,z+.017),(.013,.039,.028))
            if k=='an32':
                for i in SIDES:
                    block(a,'atBlue',(i*.408,1.149,z-.09),(.113,.122,.108),.014)
                    instrument(a,i*.408,1.15,z-.036,.042,1)
                keys(a,0,.588,z+.012,8,1,.022,color='atGrey',pattern=5)
            else:
                keys(a,0,.59,z+.013,8,1,.025,color='atDark',pattern=6)
        elif k=='an30':
            # No central hood. Reference card next to the warning matrix.
            keys(a,-.128,1.001,z+.009,8,3,.027,color='atRed',pattern=8)
            a.box('atIce',(.112,.998,z+.016),(.158,.135,.007))
            for j in range(11):
                a.box('atMetal',(.112,.948+j*.009,z+.021),(.142,.0015,.002))
            for i in SIDES:
                display(o,a,'engine'+str(1 if i<0 else 2),i*.061,.858,z,.083)
                instrument(a,i*.164,.861,z,.046,1)
            for j in range(5):
                instrument(a,(j-2)*.1,.705,z,.042,j%3)
            a.pin('atBlack',-.292,1.11,z-.084,.055,.091,1)
            instrument(a,-.292,1.158,z-.033,.044,1)
        else:
            for i in SIDES:
                display(o,a,'engine'+str(1 if i<0 else 2),-.075+i*.061,.93,z,.086)
                instrument(a,-.075+i*.061,.813,z,.052,3)
                instrument(a,-.075+i*.061,.699,z,.044,1)
                instrument(a,i*.263,.945,z,.039,2)
                keys(a,i*.253,.815,z+.011,3,3,.025,color='atMetal',pattern=5)
            keys(a,.137,.951,z+.011,4,3,.028,color='atPale',pattern=7)
            if k=='an71':
                instrument(a,.131,.808,z,.051,1)
                block(a,'atRed',(.139,.716,z+.013),(.098,.047,.022),.007)
            elif k=='an72':
                keys(a,.134,.804,z+.013,4,3,.027,color='atIce',pattern=4)
                instrument(a,.133,.704,z,.038)
            else:
                for j in range(2):
                    instrument(a,.081+.092*j,.794,z,.041,j)
                keys(a,.122,.705,z+.012,5,2,.018,color='atDark',pattern=7)
            block(a,'atSlate',(0,1.092,z-.012),(.764,.123,.189),.019)
            if k=='an72':
                # Top-mounted receiver and two differently equipped wings
                # of the brow in the transport with both clipboards.
                block(a,'atBlack',(0,1.197,z-.008),(.245,.083,.166),.009)
                block(a,'atMap',(-.028,1.197,z+.081),(.164,.057,.014))
                a.pin('atMetal',.086,1.197,z+.073,.022,.031)
                block(a,'atGrey',(-.272,1.092,z+.089),(.189,.101,.019))
                keys(a,-.272,1.104,z+.1,4,2,.03,color='atDark')
                keys(a,.286,1.097,z+.09,3,2,.037,color='atGold',pattern=4)
                for j in range(4):
                    u=(j-1.5)*.091
                    a.pin('atBlack',u,1.095,z+.081,.031,.018)
                    a.pin('atMetal',u,1.095,z+.099,.022,.017)
                for i in SIDES:
                    block(a,'atMetal',(i*.36,1.678,-.871),(.578,.162,.032),.008)
                    a.box('atBlue',(i*.36,1.604,-.858),(.559,.018,.03))
                    path(a,'atRed',.009,[(i*.452,1.601,-.868),(i*.427,1.542,-.868),
                                        (i*.297,1.542,-.868),(i*.272,1.601,-.868)])
            else:
                for i in SIDES:
                    block(a,'atBlack',(i*.262,1.092,z+.084),(.194,.086,.019))
                    keys(a,i*.261,1.112,z+.096,7,1,.022,color='atGrey')
                    for j in SIDES:
                        a.pin('atMetal',i*.26+j*.064,1.071,z+.094,.015,.015)
                keys(a,0,1.087,z+.087,7,3,.028,color='atMetal',pattern=6)
    # Two site switches below the pilot's outside instrument stack.
    block(a,'atSlate',(-.77,base-.027,z+.017),(.221,.071,.051))
    panel_switch(o,a,'Instrument master','display',-.826,base-.028,z+.044,'atRed')
    panel_switch(o,a,'Flood lighting','light',-.722,base-.028,z+.044,'ivory')
    o.save(a,'Flight instruments '+s.deck)


def sleeve(a,x,y,d0,d1,r):
    """Hollow guide for the sliding pitch tube."""
    for j in range(16):
        t,u=j*tau/16,(j+1)*tau/16
        a.loft('atMetal',[[(x+rr*cos(b),y+rr*sin(b),d)
                            for b,rr in ((t,r),(u,r),(u,r+.006),(t,r+.006))]
                           for d in (d0,d1)])


def wheel(o,k,s,i):
    pilot='Captain' if i<0 else 'First officer'
    a,b=Parts(),Parts()
    x=i*s.seat
    jets=k not in PROPS
    modern=k=='an132'
    y=.811 if jets else .84 if modern else .785
    z=-.195 if jets else -.214
    # Upright posts on the high-wing jets and 132 demonstrator. Raked
    # wheels of the earlier family ride on a fore-and-aft torque tube.
    if jets or modern:
        block(a,'atMetal',(x,.078,-.348),(.195,.08,.483),.04,1)
        a.pin('atDark',x,.118,-.282,.086,.051,1)
        a.rod('atMetal' if modern else 'atIce',(x,.162,-.282),(x,y-.145,z-.274),.046,16)
        path(a,'atDark',.038,[(x,y-.156,z-.274),(x,y-.076,z-.274),(x,y,z-.274)])
        for j in range(5):
            a.pin('atDark',x,y-.156+j*.025,z-.274,.051,.017,1)
        a.pin('atDark',x,y,z-.29,.044,.045)
        sleeve(a,x,y,z-.25,z-.112,.037)
        b.pin('atMetal',x,y,z-.176,.031,.166)
        if modern:
            # Cables routed alongside the demonstrator's two columns.
            path(a,'atBlack',.008,[(x-i*.049,.207,-.266),(x-i*.059,.507,z-.211),
                                   (x-i*.054,.68,z-.24),(x-i*.048,.811,z-.246)])
    else:
        a.pin('atBlack',x,y,s.face+.02,.047,.132)
        a.pin('atGrey',x,y,s.face+.146,.049,.018)
        sleeve(a,x,y,s.face+.16,z-.153,.041)
        b.pin('atDark',x,y,s.face+.264,.029,z-s.face-.264)
        for j in range(3):
            b.pin('atMetal',x,y,z-.102+j*.023,.037,.009)
    if modern:
        block(b,'atSlate',(x,y,z),(.396,.043,.051),.006)
        for j in SIDES:
            b.rod('atDark',(x+j*.176,y,z),(x+j*.207,y+.152,z+.014),.023)
            b.pin('atBlack',x+j*.207,y+.146,z+.004,.031,.033)
        b.pin('atMetal',x,y,z-.042,.103,.098)
        b.pin('atGold',x,y,z+.056,.076,.004)
        for n in range(8):
            t=n*pi/4
            b.pin('atDark',x+.09*cos(t),y+.09*sin(t),z+.055,.003,.003)
        for sign in SIDES:
            b.pin('atRed',x+.205*sign,y+.163,z+.031,.010,.011)
    elif jets:
        # Rounded lower U and coiled column boot. The observer's clipboard
        # and the tall central pad are installation-specific.
        path(b,'atDark',.025,[(x+.185*cos(t),y+.082+.151*sin(t),z)
                              for t in np.linspace(pi,tau,23)],9)
        for j in SIDES:
            b.rod('atDark',(x+j*.185,y+.066,z),(x+j*.185,y+.147,z),.025)
            b.pin('atMetal',x+j*.185,y+.123,z,.026,.008,1)
        block(b,'atSlate',(x,y,z),(.137,.172,.095),.054)
        block(b,'atMetal',(x,y+.022,z+.049),(.049,.034,.008))
        if k=='an72':
            block(b,'atBlack',(x,y+.026,z+.071),(.146,.19,.026),.018)
            block(b,'sgPaperAT',(x,y+.042,z+.088),(.127,.158,.006))
        if k=='an71':
            b.pin('atBlack',x,y+.029,z+.051,.044,.014)
            b.pin('atGrey',x,y+.029,z+.065,.029,.005)
        if k=='an74':
            b.box('atBlack',(x,y+.009,z+.058),(.032,.058,.011))
            b.pin('chrome',x,y+.02,z+.063,.009,.003)
    else:
        for j in SIDES:
            pts=[(0,0),(.069,-.016),(.143,-.046),(.174,-.037),(.188,-.013),(.192,.076),(.184,.105)]
            path(b,'atDark',.024,[(x+u*j,y+v,z+.009*abs(u)) for u,v in pts],10)
            b.pin('atMetal',x+j*.187,y+.078,z,.024,.009,1)
        if k=='an32' and i<0:
            b.loft('atSlate',[[(x+u,y+t,z+d) for u,d in arc(w,.091,.017,3)]
                              for t,w in ((-.083,.044),(.033,.133),(.065,.077))])
        else:
            b.pin('atDark',x,y,z-.047,.067,.096)
            b.pin('atMetal',x,y,z+.049,.049,.005)
            b.pin('atBlack',x,y,z+.054,.045,.003)
            path(b,'atPale',.003,[(x+u,y+v,z+.059) for u,v in
                                 ((-.043,0),(-.022,0),(-.015,-.018),(-.006,.029),(.005,-.027),(.016,.001),(.042,.001))])
        if k=='an30':
            b.box('atMetal',(x-i*.135,y-.033,z+.02),(.058,.047,.019))
            b.pin('atRed',x-i*.136,y-.033,z+.028,.013,.008)
    b.pin('atRed',x+i*(.209 if modern else .184),y+(.149 if modern or jets else .095),z+.019,.008,.012)
    # Keep the post upright under roll, representing pitch with a short slide.
    o.joint(b,pilot+' wheel','ailerons',(x,y,z),Z,radians(62 if jets else 55),
            (0,0,.058 if modern or jets else .087))
    o.save(a,'Pedestal '+pilot+' column support')


def footwell(o,k,s,i):
    a=Parts()
    name='Left' if i<0 else 'Right'
    for j in SIDES:
        x=i*s.seat+j*(.124 if k in LEGACY else .134)
        y=.113 if k in ('an26','an32') else .131
        d=s.face-.046
        block(a,'atDark',(x,.071,d),(.174,.044,.351),.018,1)
        a.pin('atMetal',x-.064,y-.01,d-.084,.012,.128,0)
        b=Parts()
        pv=(x,y,d)
        b.pin('chrome',x-.061,y,d,.013,.122,0)
        if k in LEGACY:
            # Narrow cast frames on the An-24 derivatives.
            for edge in SIDES:
                b.rod('atMetal',(x+edge*.053,y,d),(x+edge*.067,y+.194,d-.043),.011)
            if k=='an26':
                b.pin('atDark',x-.076,y+.191,d-.043,.024,.152,0)
                b.box('atMetal',(x,y+.063,d-.012),(.118,.033,.018))
                for n in range(6):
                    b.pin('atGrey',x-.06+n*.023,y+.191,d-.043,.025,.005,0)
            elif k=='an30':
                block(b,'atMetal',(x,y+.165,d-.031),(.151,.083,.026),.017)
                for n in range(4):
                    b.box('atDark',(x,y+.137+n*.017,d-.016),(.122,.007,.008))
            else:
                for n in range(3):
                    b.pin('atDark',x-.071,y+.127+n*.035,d-.026-n*.009,.016,.142,0)
                block(b,'atGrey',(x,y+.043,d-.009),(.112,.052,.047),.008)
        else:
            # Open six-light pedal casting with a tubular heel stop.
            w=.14 if k=='an132' else .155
            for col in (-1,0,1):
                u=x+col*w*.452
                b.rod('atDark',(u,y,d),(u,y+.194,d-.035),.011)
            for row in range(4):
                b.pin('atDark',x-w/2,y+.065*row,d-.01167*row,.013,w,0)
            b.pin('atMetal',x-w/2,y-.008,d+.012,.012,w,0)
            if k=='an132':
                for col in SIDES:
                    b.rod('atMetal',(x+col*.068,y,d),(x+col*.076,y+.19,d-.035),.009)
            elif k=='an71':
                b.box('atGrey',(x,y+.192,d-.024),(.157,.039,.012))
                for n in range(6):
                    b.box('atDark',(x-.059+n*.023,y+.192,d-.016),(.01,.032,.004))
        o.joint(b,name+(' port' if j<0 else ' starboard')+' pedal','rudder',
                pv,X,radians(-j*15))
    o.save(a,'Pedestal '+name+' footwell')


def jet_equipment(o,a,k,s,h):
    """Centre-stack equipment seen on different D-36 installations.
    The early test airframe uses an inferred analogue monitor and radios."""
    if k=='an71':
        # No civil navigation terminal assumed on the AEW prototype.
        block(a,s.panel,(0,.632,-.573),(.381,.146,.184),.017)
        instrument(a,-.113,.633,-.479,.055,2)
        keys(a,.077,.652,-.477,6,2,.026,color='atGrey',pattern=5)
        for i in range(4):
            a.pin('atDark',.011+.043*i,.602,-.477,.016,.024)
        for i in SIDES:
            block(a,'atDark',(i*.121,h+.011,.151),(.144,.021,.32),.015,1)
            for j in range(3):
                d=.053+j*.094
                a.pin('atMetal',i*.113,h+.021,d,.035,.018,1)
                a.pin('atBlack',i*.113,h+.039,d,.024,.016,1)
                a.box('atIce',(i*.113,h+.057,d),(.01,.005,.041))
        return
    # Right numeric keypad, with a narrower portable unit and paper chart
    # at left on the An-72, deep hooded CRT on the An-74-200.
    block(a,'atBlack',(.101,.625,-.582),(.159,.152,.205),.012)
    display(o,a,'keys',.101,.64,-.478,.128,.103)
    if k=='an72':
        block(a,'atDark',(-.139,.637,-.56),(.102,.171,.153),.016)
        block(a,'atTeal',(-.139,.613,-.479),(.079,.079,.014),.008)
        keys(a,-.139,.685,-.478,4,3,.017,color='atMetal')
        a.box('sgPaperAT',(-.032,.628,-.535),(.092,.076,.006))
        for j in range(4):
            a.box('atGrey',(-.032,.606+j*.016,-.531),(.071,.004,.003))
        for i in SIDES:
            keys(a,i*.111,h+.011,.189,4,4,.029,1,'atMetal',5)
            block(a,'atBlue',(i*.106,h+.018,.037),(.126,.037,.086),.008,1)
            a.box('atRed',(i*.109,h+.039,.048),(.09,.011,.029))
        # Draped headset lead and chart on the right sill.
        block(a,'atCord',(1.077,.736,.666),(.309,.043,.512),.046,1)
        a.box('atLinen',(1.045,.763,.63),(.229,.011,.276))
        path(a,'atBlack',.007,[(1.137,.764,.469),(1.164,.871,.309),
                               (1.143,1.059,.261),(1.057,1.106,.153)])
    else:
        block(a,'atSlate',(-.092,.621,-.589),(.174,.151,.211),.013)
        display(o,a,'nav',-.092,.634,-.482,.128,.101)
        a.box('atDark',(-.092,.712,-.459),(.184,.019,.116))
        for i in SIDES:
            a.box('atDark',(-.092+i*.085,.66,-.459),(.014,.102,.116))
        # Four covered switch banks and the separate raised aft tray.
        for j in range(4):
            d=.063+.062*j
            block(a,'atIce',(.143,h+.019,d),(.103,.036,.054),.009,1)
            a.box('atRed',(.143,h+.039,d),(.069,.008,.019))
        keys(a,-.128,h+.014,.124,3,4,.034,1,'atMetal',6)
        block(a,'atGrey',(0,h-.054,.399),(.266,.096,.139),.011,1)
        a.box('atPale',(.039,h+.003,.396),(.152,.021,.115))
        for i in range(3):
            x=-.009+i*.047
            a.box('atDark',(x,h+.017,.396),(.021,.008,.078))
            a.box('atRed' if i==1 else 'ivory',(x,h+.033,.389),(.028,.026,.034))
        for x,d in ((-.109,.255),(.014,.265),(-.088,.392)):
            a.box('atRed',(x,h+.018,d),(.076,.035,.036))
            for j in range(4):
                a.rod('ivory',(x-.035+.018*j,h+.037,d-.017),
                      (x-.022+.018*j,h+.037,d+.017),.004)


def power_stand(o,k,s):
    a=Parts()
    modern=k=='an132'
    classic=k in LEGACY
    w=.192 if classic else .237 if modern else .212
    h=.525 if classic else .531 if modern else .562
    end=.274 if classic else .357
    depth=end-s.face
    a.pad(s.panel,(0,.265,(end+s.face)/2),(w*2,.504,depth),.036,1,.01)
    block(a,'atSlate' if classic else s.panel,(0,h-.031,(end+s.face)/2),(w*2+.006,.062,depth),.027,1)
    if classic:
        for i in SIDES:
            a.rod('atBlack',(i*(w+.017),h+.051,-.497),(i*(w+.017),h+.064,-.103),.022)
            for j in range(3):
                d=-.464+j*.158
                a.pin('atMetal',i*(w+.017),h-.017,d,.012,.068,1)
                a.pin('atDark',i*(w+.017),h+.055,d,.028,.015)
        a.box('atBlack',(0,h+.008,.14),(.327,.016,.199))
        keys(a,0,h+.024,.095,7,3,.031,1,'atMetal',9)
        # Two red brake handles at the aft end of the centre stand.
        for i in SIDES:
            path(a,'atMetal',.012,[(i*.041,.332,.276),(i*.051,.393,.311),
                                    (i*.095,.44,.309),(i*.095,h+.029,.31)])
            a.pin('atRed',i*.086-.073,h+.029,.312,.022,.146,0)
        if k=='an30':
            a.box('sgPaperAT',(-.144,h+.012,-.301),(.042,.006,.203))
            for j in range(6):
                a.box('atSlate',(-.144,h+.016,-.39+.025*j),(.036,.003,.006))
        if k=='an32':
            block(a,'atBlue',(0,h+.021,-.602),(.319,.04,.112),.014,1)
            keys(a,0,h+.047,-.602,9,3,.028,1,'atGrey',7)
    elif modern:
        for i in SIDES:
            x=i*.119
            block(a,'atDark',(x,h+.022,-.552),(.195,.044,.231),.017,1)
            keys(a,x,h+.048,-.545,8,8,.02,1,'atMetal',15)
            a.pin('atDark',x,h+.008,.033,.046,.039,1)
            a.pin('atMetal',x,h+.047,.033,.039,.012,1)
    else:
        jet_equipment(o,a,k,s,h)
    # Throw measured at the hand grip. Keep each pair on a common shaft.
    b=Parts()
    d=-.31 if classic else -.194 if modern else -.243
    high=.152 if classic else .124 if modern else .136
    for i in SIDES:
        x=i*(.039 if classic else .028)
        a.box('atBlack',(x,h+.005,d-.041),(.037,.009,.214))
        for j in range(7):
            a.box('ivory',(x+i*.021,h+.009,d+.048-j*.031),(.007,.005,.003))
        if classic:
            b.rod('chrome',(x,h+.022,d),(x,h+high,d-.029),.008)
            b.pin('ivory',x-.024,h+high,d-.029,.022,.048,0)
            b.pin('atBlack',x-.006,h+high+.013,d-.029,.006,.013,1)
            if k=='an32':
                b.box('atGrey',(x,h+.087,d-.016),(.021,.089,.014))
            if k=='an30':
                b.pin('atMetal',x-.016,h+high-.038,d-.02,.014,.032,0)
        elif modern:
            block(b,'atBlack',(x,h+.076,d),(.032,.104,.04),.008,0)
            block(b,'atGold',(x,h+high,d),(.045,.047,.068),.009,0)
        else:
            b.loft('atDark',[[(x+u,h+y,d+v+off) for v,u in arc(length,.025,.008,3)]
                             for y,off,length in ((.039,0,.068),(.072,-.014,.079),
                                                   (high,-.026,.038))])
            block(b,'atGold' if k=='an74' else 'ivory' if k=='an72' else 'atIce',(x,h+high,d-.026),
                  (.046,.056,.055),.008,0)
            if k=='an72':
                b.pin('atMetal',x,h+high+.027,d-.026,.007,.015,1)
            elif k=='an74':
                b.box('atDark',(x,h+high,d+.002),(.026,.009,.003))
            else:
                b.pin('atRed',x,h+high,d-.004,.009,.014)
        # Shaped end caps and a mechanical pivot pin on the real handle.
        # Keep the narrow air gap between the two moving levers.
        cy=h+high
        cz=d-.029 if classic else d if modern else d-.026
        if classic:
            b.pin('atMetal',x+i*.023,cy,cz,.014,i*.0023,0)
            b.pin('atDark',x+i*.025,cy,cz,.005,i*.0015,0)
        elif modern:
            for n in range(3):
                b.pin('atDark',x-.013,cy+.023,cz+.013*(n-1),.0014,.026,0)
        else:
            b.pin('atMetal',x-.009,h+.056,d-.006,.011,.018,0)
            b.pin('atDark',x+i*.009,h+.056,d-.006,.006,i*.003,0)
    o.joint(b,'Twin power levers','power',(0,h+.023,d),X,radians(-31 if classic else -28))
    if modern:
        b=Parts()
        for i in SIDES:
            x=.094+i*.026
            a.box('atBlack',(x,h+.006,-.199),(.028,.011,.189))
            b.box('atBlack',(x,h+.067,-.223),(.025,.089,.03))
            b.box('atGold',(x,h+.114,-.223),(.033,.031,.049))
            b.box('atBlack',(x,h+.112,-.197),(.021,.003,.005))
        o.joint(b,'Propeller condition pair','pitch',(.094,h+.03,-.223),X,radians(38))
    elif classic:
        a.pin('chrome',.107,h,-.297,.007,.129,1)
        block(a,'ivory',(.107,h+.13,-.297),(.04,.036,.052),.01,0)
    else:
        for i in SIDES:
            a.pin('atDark',i*.089,h,-.279,.008,.128,1)
            a.box('atRed',(i*.089,h+.136,-.28),(.041,.03,.053))
    # Detented high-lift handle and local pitch trim.
    x=-.104 if classic else .187 if modern else -.159
    d=-.205 if classic else .116 if modern else -.248
    a.box('atDark',(x,h+.005,d),(.037,.01,.159))
    b=Parts()
    b.rod('chrome',(x,h+.02,d),(x,h+.115,d-.014),.006)
    if classic:
        b.pin('atGold',x,h+.1,d-.014,.02,.033,1)
    else:
        if modern:
            # The demonstrator has a dark low-profile lever in a long gate.
            block(b,'atBlack',(x,h+.113,d-.013),(.048,.023,.077),.009,0)
            for mark in (-1,0,1):
                b.box('atGrey',(x,h+.125,d-.013+.014*mark),(.041,.002,.004))
        else:
            block(b,'ivory',(x,h+.121,d-.014),(.063,.028,.068),.011,0)
    o.joint(b,'High lift selector','flaps',(x,h+.021,d),X,radians(33))
    tx=.144 if classic else 0
    tz=-.039 if classic else .14
    a.pin('atDark',tx,h,tz,.038,.012,1)
    b=Parts()
    b.pin('atRed' if classic else 'atBlack',tx,h+.014,tz,.033,.028,1)
    b.box('ivory',(tx,h+.044,tz-.018),(.005,.005,.023))
    o.joint(b,'Pitch trim','trim',(tx,h+.021,tz),Y,radians(89))
    # Gear switch on the centre console (An-26 and An-30 TU-11, p.148).
    # UR-EXK: centre strip below standby. D-36 installation is approximate.
    # These are travelling visual selectors, not an operational procedure.
    switch=Parts()
    if classic:
        x=.119 if k=='an30' else .133
        z=-.163 if k!='an32' else -.152
        block(a,'atDark',(x,h+.012,z),(.072,.024,.121),.011,1)
        a.box('atBlack',(x,h+.025,z),(.018,.003,.077))
        for side in SIDES:
            a.box('ivory',(x+side*.022,h+.025,z),(.003,.002,.082))
        switch.rod('chrome',(x,h+.032,z),(x,h+.086,z+.023),.006)
        switch.pin('atRed',x-.023,h+.086,z+.023,.013,.046,0)
        origin=(x,h+.032,z)
    else:
        x,y,z=(0,.773,s.face+.024) if modern else (.292,.585,s.face+.022)
        block(a,'atSlate',(x,y,z),(.099,.121,.037),.012)
        a.box('atBlack',(x,y,z+.019),(.027,.096,.005))
        for u in (-.025,0,.025):
            a.pin('atDark',x+u,y+.048,z+.02,.009,.004)
            if modern:
                # Three annunciator lenses in the central strip seen at Paris.
                a.box('atGrass',(x+u,y+.048,z+.025),(.016,.008,.003))
        switch.rod('atMetal',(x,y,z+.029),(x,y-.038,z+.094),.009)
        switch.pin('atBlack' if modern else 'atRed',x-.023,y-.038,z+.094,.024,.046,0)
        switch.pin('alloy',x-.024,y-.038,z+.094,.011,.048,0)
        origin=(x,y,z+.029)
    o.joint(switch,'Undercarriage selector','gear',origin,X,-radians(51 if classic else 59))
    o.save(a,'Pedestal '+s.deck+' console')


def overhead(o,k,s):
    a=Parts()
    h=s.roof-.132
    modern=k=='an132'
    width=.943 if modern else 1.028 if k in PROPS else 1.154
    block(a,s.liner,(0,h+.067,-.167),(width,.136,1.031),.038,1)
    count=4 if modern or k in ('an72','an74') else 3
    dx=width/count
    for j in range(count):
        x=dx*(j-(count-1)/2)
        block(a,s.panel,(x,h-.012,-.182),(dx-.015,.028,.937),.014,1)
        for n in range(3):
            d=-.454+.287*n
            a.box('atDark',(x,h-.032,d),(dx-.033,.012,.247))
            keys(a,x,h-.046,d-.061,5,2,.031,1,'atMetal',3+j)
            for t in (-1,0,1):
                a.pin('atGrey',x+t*.054,h-.052,d+.058,.016,.015,1)
                if (j+n+t)%3:
                    a.pin('ivory',x+t*.054,h-.084,d+.058,.005,.032,1)
                else:
                    block(a,'atRed',(x+t*.054,h-.062,d+.058),(.027,.022,.054),.005,1)
    if k in LEGACY:
        for i in SIDES:
            x=i*.779
            a.rod('atMetal',(x,h+.046,-.384),(x,h-.102,-.361),.014)
            a.pin('atDark',x,h-.11,-.409,.034,.067)
            for j in range(3):
                t=tau*j/3
                a.rod('atBlack',(x,h-.11,-.343),(x+.089*cos(t),h-.11+.089*sin(t),-.347),.019)
    else:
        for i in SIDES:
            a.pin('atMetal',i*.381,h-.027,.348,.044,.031,1)
            a.pin('cream',i*.381,h-.032,.348,.031,.005,1)
    for i in SIDES:
        a.box('atBlack',(i*.267,h+.006,-.693),(.398,.115,.046))
        for n in range(6):
            a.box('atMetal',(i*.267,h-.034+n*.014,-.668),(.371,.005,.008))
    o.save(a,'Avionics overhead racks')


def side_rack(a,x,z,w,h,n,m,face,large=False):
    """Panel facing inboard, built on a local XY plane and turned as a unit."""
    b=Parts()
    block(b,face,(0,h,0),(w,.643,.153),.028)
    for j in range(n):
        u=(j-(n-1)/2)*w/n
        b.box('atDark',(u,h,.08),(w/n-.013,.574,.019))
        if large:
            instrument(b,u,h+.163,.091,.067,j%4)
            keys(b,u,h-.04,.096,4,3,.037,color='atGrey',pattern=4)
        else:
            keys(b,u,h+.132,.096,4,m,.042,color='atMetal',pattern=7)
        for i in SIDES:
            b.pin('atMetal',u+i*.043,h-.172,.092,.022,.032)
            b.pin('atBlack',u+i*.043,h-.172,.123,.018,.012)
            b.box('atIce',(u+i*.043,h-.24,.097),(.059,.009,.004))
    sign=1 if x>0 else -1
    for mat,(v,f) in b.groups.items():
        target,faces=a.groups[mat]
        start=len(target)
        target.extend((x-sign*d,y,u*sign+z) for u,y,d in v)
        faces.extend(tuple(start+i for i in tri) for tri in f)


def crew(o,k,s):
    a=Parts()
    for i in SIDES:
        chair(a,i*s.seat,.283,s.cloth)
    count=2
    if k=='an132':
        # Port and starboard headset cradles and the flight-test station.
        for i in SIDES:
            x=i*1.018
            path(a,'atBlack',.017,[(x,.739,.147),(x,.886,.132),(x,.922,.256),(x,.755,.324)])
            for d in (.147,.317):
                a.pin('atKhaki',x-.042,.744,d,.063,.08,0)
                a.pin('atPale',x-.028,.744,d,.055,.049,0)
        block(a,'atSlate',(.929,.79,1.657),(.369,1.521,.966),.02,0)
        side_rack(a,.75,1.657,.897,1.168,4,3,'atMetal')
        block(a,'atGrey',(.73,.748,1.657),(.493,.043,.961),.013,1)
        chair(a,-.736,1.751,'atGrey','observer')
        count+=1
    else:
        # Engineer's folding centre seat and a panel of flight systems.
        chair(a,0,1.056,s.cloth,'engineer')
        count+=1
        if k in LEGACY:
            # Left navigator's writing shelf and right radio desk.
            for i in SIDES:
                x=i*.907
                block(a,'atCord',(x,.721,1.338),(.482,.043,1.19),.047,1)
                if i>0 or k!='an30':
                    chair(a,i*.52,1.522,s.cloth,'observer',-i*pi/2)
                    count+=1
                if i>0:
                    side_rack(a,1.049,1.394,1.077,1.104,4,4,s.panel,k=='an32')
                    block(a,'atDark',(.82,.748,1.023),(.162,.019,.203),.012,1)
                    keys(a,.82,.761,1.023,4,5,.031,1,'atMetal',6)
                else:
                    side_rack(a,-1.062,.921,.514,1.082,2,3,s.panel,True)
                    if k=='an30':
                        side_rack(a,-1.062,1.683,.676,1.082,3,3,s.panel)
                    else:
                        a.box('sgPaperAT',(-.921,.745,1.56),(.363,.005,.464))
                        for j in range(9):
                            a.box('atGrey',(-.921,.749,1.42+j*.036),(.287,.001,.002))
                        a.rod('atDark',(-1.05,.74,1.81),(-.93,1.16,1.79),.009)
                        a.pin('atDark',-.93,1.163,1.751,.047,.064)
            # Additional avionics rack aft of the radio operator.
            a.box(s.panel,(.924,.916,2.093),(.39,1.421,.217))
            keys(a,.93,1.018,1.979,6,12,.048,color='atDark',pattern=8)
        else:
            # Right console extends back from the first officer's window.
            side_rack(a,1.13,1.029,.898,.967,3,3,s.panel,True)
            block(a,'atCord' if k=='an72' else s.panel,(.985,.695,1.071),(.492,.066,1.213),.034,1)
            if k=='an74':
                # Stowed corrugated glare screen above the right seat.
                for j in range(8):
                    path(a,'atCream',.014,[(.407,1.745-j*.016,-.867),
                                            (.68,1.737-j*.016,-.814),
                                            (1.019,1.682-j*.016,-.564)])
                block(a,s.panel,(1.046,.694,-.24),(.224,.044,.775),.02,1)
                keys(a,1.044,.723,-.282,4,9,.039,1,'atDark',5)
            else:
                block(a,s.panel,(1.027,.799,-.134),(.205,.306,.361),.026)
                block(a,'atBlack',(1.021,.854,.06),(.171,.174,.056))
                block(a,'atMap',(1.021,.874,.092),(.127,.109,.012))
                keys(a,1.02,.747,.094,4,2,.026,color='atMetal')
            side_rack(a,-1.13,1.432,1.209,1.112,4,4,s.panel,k=='an71')
            a.box(s.panel,(-1.039,.51,1.494),(.367,.954,1.24))
            if k!='an71':
                chair(a,.594,1.568,s.cloth,'observer',-pi/2)
                count+=1
                a.box('sgPaperAT',(.912,.733,1.392),(.301,.008,.291))
            else:
                side_rack(a,1.129,1.887,.662,1.088,3,3,'atSlate')
                block(a,'atMetal',(.95,.337,1.781),(.48,.66,.653),.017)
    o.save(a,'Avionics crew stations')
    return count


def entry_latch(o,k,s,a):
    # The isolated scene models the inner handle. The full door leaf,
    # pressure seal and external folding stairs belong to the exterior.
    sign=1 if k in ('an26','an32','an132') else -1
    z=s.end-.726 if k=='an30' else FLOOR+.561
    x=sign*(s.width/2-.098)
    y=.785
    p=(x-sign*.055,y,z+.136)
    block(a,'atMetal',(x,.813,z),(.061,1.489,.742),.072,0)
    block(a,'atPale',(x-sign*.031,.819,z),(.022,1.429,.684),.07,0)
    for j in range(5):
        block(a,'atGrey',(x-sign*.044,.213+j*.211,z-.04),(.013,.157,.428),.03,0)
    a.pin('atDark',min(x-sign*.043,x-sign*.053),y,z+.136,.067,.01,0)
    block(a,'atRed',(x-sign*.047,1.297,z),(.02,.083,.216),.006,0)
    for i in SIDES:
        a.pin('chrome',min(x-sign*.064,x),.642+.35*i,z-.278,.021,.067,0)
    a.pin('chrome',x-sign*.064,.279,z-.278,.015,.739,1)
    b=Parts()
    b.pin('atMetal',min(p[0],p[0]-sign*.066),y,p[2],.026,.066,0)
    b.rod('atDark',(x-sign*.116,y,p[2]),(x-sign*.116,y,p[2]-.194),.018)
    b.rod('atRed',(x-sign*.116,y,p[2]-.123),(x-sign*.116,y,p[2]-.219),.023)
    o.joint(b,'Cabin entry handle','cabin_doors',p,X,radians(74))


def cabin_shell(o,k,s):
    a=Parts()
    w=s.width*.5
    h=s.height
    last=s.end
    cargo=k in ('an26','an32','an72','an132')
    lining={'an71':'atMetal','an72':'atGrey','an74':'shell','an30':'atPale',
            'an32':'atCanvas','an132':'ivory','an26':'atPale'}[k]
    floor='atSlate' if k not in ('an74','an32') else 'atCream' if k=='an74' else 'atKhaki'
    mid=(FLOOR+last)/2
    if k!='an30':
        a.box(floor,(0,-.039,mid),(w*2,.078,last-FLOOR+.014))
    belt=h*.76
    crown=[(w*cos(t),belt+(h-belt)*sin(t)) for t in np.linspace(0,pi,31)]
    rounded_strip(a,lining,crown,FLOOR,last,.045)
    for i in SIDES:
        if not s.windows:
            a.box(lining,(i*(w+.018),belt/2,mid),(.036,belt,last-FLOOR))
        else:
            windows=s.windows
            bounds=[FLOOR]+[(x+y)/2 for x,y in zip(windows,windows[1:])]+[last]
            for z,low,high in zip(windows,bounds,bounds[1:]):
                tall=k=='an74'
                opening(a,i*w,h*.556,z,.334 if tall else .358,.427 if tall else .349,
                        (low,high),0,belt,lining,'atGrey' if cargo else 'ivory',.095 if tall else .17)
        a.box('atMetal',(i*(w-.061),.088,mid),(.127,.176,last-FLOOR))
        a.box('atMetal',(i*(w-.021),belt-.038,mid),(.046,.058,last-FLOOR))
        if k not in ('an71','an74'):
            a.pin('alloy',i*(w-.054),belt-.079,FLOOR,.013,last-FLOOR)
        a.box('atMetal' if cargo else lining,(i*.604,h-.081,mid),(.254,.119,last-FLOOR))
    # Solid station bulkheads with a rounded crown, and a rear closure
    # carrying the reinforcing ribs of the closed ramp or luggage door.
    for z in (FLOOR,last):
        a.loft(lining,[[(w,0,d)]+[(x,y,d) for x,y in crown]+[(-w,0,d)]
                        for d in (z-.014,z+.014)])
    block(a,'atGrey',(0,.807,FLOOR+.03),(.754,1.602,.033),.091)
    block(a,lining,(0,.799,FLOOR+.053),(.678,1.522,.014),.073)
    block(a,'atMetal',(0,1.248,FLOOR+.064),(.281,.222,.02),.063)
    block(a,'atTeal',(0,1.248,FLOOR+.076),(.235,.177,.016),.052)
    entry_latch(o,k,s,a)
    if cargo:
        block(a,'atMetal',(0,.772,last-.052),(2.16,1.527,.07),.094)
        for i in range(8):
            z=last-.098
            a.box(lining,((i-3.5)*.252,.764,z),(.195,1.401,.033))
        for y in (.231,.796,1.326):
            a.box('atGrey',(0,y,last-.131),(2.15,.054,.047))
        a.box('atDark',(0,.017,last-.184),(2.14,.033,.056))
    o.save(a,'Cabin pressure liner and entry')
    a=Parts()
    if cargo:
        # Floor rails, yellow centre marks and paired recessed lashing points.
        lanes={'an26':(.404,),'an32':(.382,.889),'an72':(.57,),
               'an132':(.302,.776)}[k]
        b=Parts()
        for lane in lanes:
            for i in SIDES:
                a.box('atDark',(i*lane,.005,mid),(.068,.009,last-FLOOR))
                for j in SIDES:
                    a.box('atMetal',(i*lane+j*.029,.014,mid),(.009,.013,last-FLOOR))
                b.pin('alloy',i*lane-.021,.012,0,.01,.042,0)
                b.pin('alloy',i*lane-.021,.012,.181,.01,.042,0)
        if k=='an26':
            b.loft('atGold',[[(.041*cos(t),y,.069*sin(t)) for t in np.arange(4)*pi/2]
                             for y in (.001,.003)])
        elif k=='an132':
            b.box('atGold',(.577,.006,0),(.025,.004,.319))
        for i in SIDES:
            b.pin('alloy',i*.966,.002,0,.047,.005,1)
            b.pin('atDark',i*.966,.007,0,.033,.002,1)
            b.pin('atMetal',i*.966-.03,.012,0,.007,.06,0)
        repeat(o,b,'Cabin cargo locks',np.arange(FLOOR+.266,last-.36,.393).tolist())
    b=Parts()
    for i in SIDES:
        b.box('atDark',(i*.605,h-.146,0),(.157,.027,.474))
        block(b,'cream',(i*.605,h-.164,0),(.107,.012,.403),.022,1)
        if cargo:
            for j in range(3):
                b.box('atDark',(i*.89,h-.178-j*.014,0),(.071,.009,.202))
        # A ceiling rail and countersunk light fittings in the upper strip.
        for sign in SIDES:
            b.pin('atMetal',i*.605,h-.161,sign*.221,.008,.011,1)
        if not cargo:
            # Mission/civil fit. Keep the centre clear of the chart desk.
            b.pin('atDark',i*.491,h-.14,0,.038,.014,1)
            b.pin('atMetal',i*.491,h-.149,0,.029,.012,1)
            b.pin('atBlack',i*.491,h-.151,0,.017,.004,1)
    repeat(o,b,'Cabin ceiling light pairs',np.arange(FLOOR+.557,last-.341,1.12).tolist())
    if cargo:
        # Travelling trolley with fixed short reeving, clear of the loads.
        a.box('atMetal',(0,h-.033,mid),(.155,.063,last-FLOOR))
        for i in SIDES:
            a.box('atDark',(i*.062,h-.071,mid),(.042,.018,last-FLOOR))
        b=Parts()
        z=FLOOR+.876
        block(b,'atPumpkin' if k=='an72' else 'atGold',(0,h-.126,z),(.24,.078,.344),.022,1)
        for i in SIDES:
            b.pin('atDark',-.126,h-.122,z+i*.087,.033,.252,0)
            b.pin('chrome',i*.033,h-.278,z,.005,.118,1)
            for side in SIDES:
                b.pin('chrome',side*.126,h-.122,z+i*.087,.016,side*.006,0)
            b.pin('atMetal',i*.044,h-.269,z,.028,i*.008,0)
            b.pin('atDark',i*.051,h-.269,z,.011,i*.003,0)
        b.pin('atGold',-.043,h-.269,z,.038,.086,0)
        path(b,'atMetal',.012,[(0,h-.337+.043*cos(t),z+.04*sin(t))
                              for t in np.linspace(0,1.66*pi,15)])
        o.joint(b,'Cabin travelling hoist','crane',(0,h-.126,z),Z,0,(0,0,last-z-.539))
    o.save(a,'Cabin cargo floor and rails')


def benches(o,k,s):
    # Flight-ready side benches in the An-26, stowed seats on UR-EXK.
    a=Parts()
    folded=k=='an132'
    w=s.width/2
    stations={
        'an26':[4.443+j*.557 for j in range(12)],
        'an72':[4.563+j*.611 for j in range(13)],
        'an132':[4.492+j*.551 for j in range(13)],
        'an32':[4.493+j*.574 for j in range(5)]}[k]
    for i in ((-1,) if k=='an32' else SIDES):
        if folded:
            block(a,'atMetal',(i*(w-.083),.632,0),(.057,.491,.481),.033,0)
            block(a,'atPale',(i*(w-.137),.639,0),(.076,.433,.426),.026,0)
            for j in SIDES:
                path(a,'chrome',.014,[(i*(w-.099),.348,j*.22),(i*(w-.183),.411,j*.22),
                                       (i*(w-.183),.787,j*.22),(i*(w-.141),.853,j*.22)])
            a.box('atSlate',(i*(w-.184),.388,0),(.024,.046,.198))
        else:
            color={'an26':'atAqua','an72':'atDenim','an32':'atKhaki'}[k]
            cx=i*(w-.282)
            block(a,'atMetal',(cx,.354,0),(.471,.031,.49),.033,1)
            a.pad(color,(cx,.398,0),(.466,.063,.501),.025,1,.009)
            for j in SIDES:
                a.rod('atMetal',(cx-i*.157,.348,j*.169),(cx+i*.098,.06,j*.169),.016)
                a.box('atDark',(cx,.434,j*.101),(.044,.009,.203))
                a.box('chrome',(cx,.442,j*.044),(.053,.008,.048))
            if k!='an26':
                block(a,color,(i*(w-.048),.631,0),(.074,.381,.479),.024,0)
                for j in SIDES:
                    a.box('atMetal',(i*(w-.088),.631,j*.219),(.018,.339,.017))
    repeat(o,a,'Cabin folded seats' if folded else 'Cabin side benches',stations)
    return 0 if folded else len(stations)*(1 if k=='an32' else 2)


def freight(o,k,s):
    count=benches(o,k,s)
    a=Parts()
    if k=='an26':
        # Heat ducts and a pair of black rear bulkhead grilles.
        for i in SIDES:
            a.pin('atMetal',i*1.168,.536,FLOOR+1.148,.071,7.48)
            a.pin('atDark',i*.734,1.209,s.end-.164,.13,.042)
            for n in range(5):
                a.box('atGrey',(i*.734,1.128+n*.04,s.end-.168),(.182,.007,.009))
    elif k=='an32':
        # Asymmetric cargo training load: two skids, cases and webbing.
        for x,z,w,d,h in ((.406,6.364,1.364,1.875,1.103),(-.357,9.494,1.487,1.893,.872)):
            block(a,'atMetal',(x,.087,z),(w+.126,.129,d+.127),.026,1)
            for i in SIDES:
                for j in SIDES:
                    cx=x+i*w*.25
                    cz=z+j*d*.25
                    a.pad('atCanvas' if i==j else 'atKhaki',(cx,.152+h*.5,cz),
                          (.486*w,h,.489*d),.061,1,.03)
                    a.box('atDark',(cx,.16+h*.77,cz+j*.247*d),(.237,.074,.02))
                    a.pin('atMetal',cx-.083,.169+h*.77,cz+j*.261*d,.011,.166,0)
            for j in range(5):
                u=z+(j-2)*d*.214
                path(a,'atGold',.014,[(x-w/2-.058,.136,u),(x-w/2,.16+h,u),
                                     (x+w/2,.16+h,u),(x+w/2+.058,.136,u)])
            for j in range(4):
                u=x+(j-1.5)*w*.301
                path(a,'atCord',.016,[(u,.077,z-d/2-.05),(u,h+.186,z-d/2),
                                      (u,h+.186,z+d/2),(u,.077,z+d/2+.05)])
    elif k=='an72':
        # Inspection aisle remains clear except for the rear pallet.
        for i in SIDES:
            a.box('atTan',(i*1.295,.927,7.982),(.103,.158,7.811))
            a.pin('atMetal',i*1.176,1.668,3.399,.021,9.951)
            path(a,'atPumpkin',.021,[(i*1.217,1.876,4.099),(i*.964,1.989,4.099),
                                      (i*.326,2.041,4.099)])
        block(a,'atMetal',(0,.101,12.495),(1.872,.152,1.313),.027,1)
        a.pad('atKhaki',(0,.653,12.495),(1.648,.955,1.22),.128,1,.062)
        for i in range(-3,4):
            x=i*.235
            path(a,'atCanvas',.018,[(x,.154,11.836),(x,1.139,11.902),
                                    (x,1.139,13.07),(x,.154,13.14)])
    else:
        for i in SIDES:
            for n in range(6):
                z=4.507+n*1.336
                block(a,'atGrey',(i*1.336,1.307,z),(.036,.195,.618),.011,0)
                for j in range(3):
                    a.pin(('atRed','atGold','atGrass')[j],i*1.301-.012,1.303,z+.058*(j-1),.019,.032,0)
                a.box('lamp',(i*1.294,.206,z),(.019,.046,.156))
    o.save(a,'Cabin '+s.deck+' load fittings')
    return count


def partition(a,s,z,mat,aperture=.71):
    w=s.width*.5
    for i in SIDES:
        a.box(mat,(i*(w*.5+aperture*.25),s.height*.41,z),
              (w-aperture*.5,s.height*.82,.068))
        a.box('atMetal',(i*aperture*.5,s.height*.41,z),(.038,s.height*.82,.077))
    a.box(mat,(0,s.height*.908,z),(s.width*.702,s.height*.179,.078))


def executive(o,s):
    # RA-74048-inspired section, with separate wood-trimmed club and
    # four-abreast blue seating. Does not claim to show the whole aircraft.
    a=Parts()
    partition(a,s,9.408,'atCream')
    a.box('atCord',(0,.009,6.256),(1.988,.015,6.213))
    for i in SIDES:
        a.box('atLeather',(i*1.268,.691,6.253),(.066,.106,6.317))
        a.box('atCream',(i*1.162,1.619,6.257),(.237,.218,6.287))
        a.box('cream',(i*1.081,1.505,6.264),(.044,.016,6.241))
    # Fit a pair of adjacent chairs on the port side in each direction.
    for i in SIDES:
        for d in SIDES:
            for x in ((-.951,-.314) if i<0 else (.776,)):
                chair(a,x,5.723+d*.861,'atLeather','lounge',0 if d>0 else pi)
        cx=-.662 if i<0 else .751
        tw=1.047 if i<0 else .707
        block(a,'walnut',(cx,.701,5.723),(tw,.057,.713),.079,1)
        block(a,'atCream',(cx,.732,5.723),(tw-.093,.008,.623),.061,1)
        a.pin('atMetal',i*.751,.024,5.723,.045,.643,1)
        for j in SIDES:
            a.pin('atCord',i*.967,.738,5.723+j*.189,.051,.006,1)
    # Port settee opposite two more chairs on the aircraft diagram.
    a.pad('atLeather',(-.956,.318,8.125),(.56,.26,1.921),.075,1,.036)
    for j in (-1,0,1):
        d=8.125+j*.622
        a.pad('atLinen',(-.931,.474,d),(.55,.114,.605),.054,1,.024)
        a.pad('atLeather',(-1.183,.73,d),(.162,.604,.606),.053,0,.024)
        a.box('atDark',(-.93,.538,d),(.043,.01,.488))
        a.box('chrome',(-.93,.551,d+.064),(.058,.019,.067))
    for d in SIDES:
        chair(a,.766,8.121+d*.694,'atLeather','lounge',0 if d>0 else pi)
    block(a,'walnut',(.96,.697,8.121),(.415,.057,.418),.049,1)
    a.pin('atMetal',.96,.024,8.121,.04,.646,1)
    block(a,'walnut',(.997,.722,3.731),(.561,1.431,.971),.067,1)
    block(a,'atTeal',(.712,1.062,3.731),(.019,.537,.801),.036,0)
    for row in range(3):
        block(a,'atCord',(.712,.219+.217*row,3.731),(.022,.193,.814),.014,0)
        a.pin('champagne',.687,.246+.217*row,3.671,.009,.12)
        a.box('atCream',(.695,.877+row*.195,3.731),(.026,.016,.81))
    o.save(a,'Cabin club and settee')
    b=Parts()
    for i in SIDES:
        for x in (.506,.992):
            chair(b,i*x,0,'atBlue','visitor')
        b.box('atCream',(i*.91,1.673,0),(.303,.118,.562))
        b.pin('cream',i*.91,1.594,0,.036,.024,1)
    repeat(o,b,'Cabin four abreast seats',[10.473,11.419])
    a=Parts()
    for i in SIDES:
        for x in (.506,.992):
            block(a,'atCream',(i*x,.795,9.467),(.423,.418,.037),.046)
            a.pin('atMetal',i*x-.159,.614,9.489,.014,.318,0)
            a.box('atGrey',(i*x,.976,9.492),(.081,.024,.021))
        for z in (10.18,11.17):
            block(a,'atTeal',(i*1.315,1.274,z),(.016,.124,.308),.028,0)
            a.pin('atPale',i*1.289-.006,1.219,z,.014,.034,0)
    for i in SIDES:
        block(a,'atMetal',(i*.806,.715,13.387),(.933,1.416,.19),.031)
        for j in range(3):
            y=.119+.433*j
            a.box('atCream',(i*.806,y,13.164),(.937,.038,.404))
            for x in (.587,1.022):
                block(a,'atSlate' if j==1 else 'atBlue',(i*x,y+.183,13.162),
                      (.405,.321,.311),.039)
                a.pin('atDark',i*x-.086,y+.246,12.993,.011,.172,0)
    block(a,'atCream',(-.853,.716,12.274),(.791,1.408,.648),.04,1)
    for j in range(4):
        block(a,'atLinen',(-.444,.216+j*.314,12.274),(.025,.287,.571),.021,0)
        a.pin('atCord',-.423,.301+j*.314,12.197,.01,.154)
    o.save(a,'Cabin tray tables and luggage shelves')
    return 19


def survey(o,s):
    # Nose section ahead of the separate elevated cockpit. The observer
    # looks through the lower panes and the optical head towards -Z.
    a=Parts()
    a.box('atPine',(0,.017,-3.966),(1.666,.064,1.879))
    a.box('atPine',(0,.852,-3.029),(1.659,1.679,.07))
    rings=[]
    for y,x,z in ((.08,.824,-4.993),(.636,.973,-5.481),
                  (1.239,.93,-5.397),(1.689,.712,-4.956)):
        ring=[(x*sin(t),y,z+.976*(1-cos(t))) for t in np.linspace(-pi/2,pi/2,9)]
        path(a,'atPine',.032,[(ring[0][0],y,-3.064)]+ring+[(ring[-1][0],y,-3.064)])
        rings.append(ring)
    for p,r in zip(rings,rings[1:]):
        for j in range(0,9,2):
            a.rod('atPine',p[j],r[j],.026)
            a.rod('atMetal',tuple(np.array(p[j])+[.009,0,.019]),
                  tuple(np.array(r[j])+[.009,0,.019]),.011)
        for i in SIDES:
            a.rod('atPine',(p[0][0]*i,p[0][1],-3.734),(r[0][0]*i,r[0][1],-3.734),.032)
    a.loft('atPine',[[(x,y,z) for x,_,z in rings[-1]]+[(.712,y,-3.039),(-.712,y,-3.039)]
                     for y in (1.682,1.739)])
    path(a,'atPale',.042,[(-.964,.735,-4.233),(-.475,.718,-4.731),(.633,.718,-4.731),
                          (.966,.732,-4.219)])
    a.pin('atMetal',0,.086,-4.733,.044,.836,1)
    a.pin('atDark',0,.726,-4.733,.082,.147,1)
    a.pin('atMetal',0,.936,-4.923,.098,.259)
    for i in SIDES:
        a.pin('atDark',i*.066,.963,-4.699,.039,.136)
        a.pin('atMetal',i*.066,.963,-4.563,.029,.009)
        a.pin('atBlack',i*.066,.963,-4.554,.021,.004)
        a.pin('atDark',i*.183,.928,-4.746,.024,.097)
    block(a,'atMetal',(0,1.241,-5.299),(.336,.163,.117),.019)
    for i in SIDES:
        instrument(a,i*.081,1.246,-5.235,.062,1 if i>0 else 3)
    block(a,'walnut',(.646,.734,-4.203),(.477,.049,.79),.052,1)
    a.box('sgPaperAT',(.62,.762,-4.192),(.342,.009,.48))
    for j in range(8):
        a.box('atBlue',(.619,.77,-4.367+j*.042),(.279,.002,.002))
    a.pin('atMetal',.672,.072,-4.2,.034,.65,1)
    side_rack(a,-.764,-3.796,.819,.929,3,3,'atPine',True)
    chair(a,-.128,-3.825,'atCanvas','observer')
    for vs,_ in a.groups.values():
        vs[:]=[(x,y-.85,z) for x,y,z in vs]
    o.save(a,'Cabin glazed navigator nose')
    # Three vertical camera stations plus two oblique positions. The
    # floor panel and its actual apertures are laid out on a local grid.
    a=Parts()
    for i in SIDES:
        a.box('atMetal',(i*.883,.085,6.214),(.117,.131,4.46))
    for lo,hi in ((FLOOR,4.702),(8.65,s.end)):
        a.box('atSlate',(0,-.039,(lo+hi)/2),(s.width,.078,hi-lo))
    bed=Parts()
    for x,z in ((-.515,5.36),(.515,5.36),(-.515,6.676),(.515,6.676),(0,7.992)):
        opening(bed,.001,x,z,.563,.563,(z-.658,z+.658),
                -s.width*.5 if x<=0 else 0,s.width*.5 if x>=0 else 0,
                'atSlate','atMetal',.09)
        for i in SIDES:
            a.box('atMetal',(x+i*.313,.026,z+.307),(.036,.053,1.234))
        b=Parts()
        block(b,'atPine',(x,.047,z),(.579,.022,.578),.087,1)
        b.box('atGrey',(x,.062,z-.211),(.336,.012,.059))
        o.joint(b,'Cabin camera shutter '+str(len(o.rig)),'photo_ports',
                (x,.047,z),X,0,(0,0,.61))
    for vs,_ in bed.groups.values():
        vs[:]=[(y,-x,z) for x,y,z in vs]
    o.save(bed,'Cabin survey aperture frames')
    side_rack(a,-1.151,5.465,1.096,.987,4,3,'atPine',True)
    a.box('atMetal',(-1.104,.578,5.452),(.321,.07,1.21))
    for j in SIDES:
        a.box('atGrey',(-1.127,.287,5.454+j*.505),(.078,.566,.073))
    # Survey notes, clamp and the pencil along the navigator's desk.
    a.box('atCream',(-1.095,.616,5.866),(.217,.006,.292))
    a.box('atMetal',(-1.166,.622,5.866),(.022,.009,.147))
    for i in range(6):
        a.box('atSlate',(-1.134+i*.018,.6193,5.858),(.002,.001,.186))
    a.pin('atGold',-1.012,.622,5.739,.004,.152)
    chair(a,-.493,4.404,'atCanvas','observer',-pi/2)
    partition(a,s,8.91,'atPale')
    o.save(a,'Cabin mapping cameras and recording desk')
    a=Parts()
    for i in SIDES:
        for x in (.502,.997):
            chair(a,i*x,0,'atTan','visitor')
    repeat(o,a,'Cabin survey crew seats',[9.739,10.56])
    return 10


def mission(o,s):
    a=Parts()
    partition(a,s,7.417,'atGrey')
    # On the prototype, displays and operators are on the starboard side.
    for n,z in enumerate((4.357,5.502,6.647)):
        face=('atPine','atMetal','atSage')[n]
        block(a,face,(1.082,.973,z),(.497,1.707,1.076),.047,0)
        a.box('atDark',(.822,1.219,z),(.035,.562,.863))
        # Recessed schematic CRT with a sparse non-operational graticule.
        block(a,'atPhosphor',(.794,1.246,z-.082),(.038,.422,.541),.101,0)
        for j in range(-3,4):
            a.box('atSage',(.773,1.246+.054*j,z-.082),(.002,.002,.424))
            a.box('atSage',(.773,1.246,z-.082+.063*j),(.002,.352,.002))
        keys(a,.787,1.245,z+.304,3,7,.049,0,'atGrey',6)
        block(a,'atMetal',(.752,.756,z),(.507,.082,.933),.026,1)
        keys(a,.646,.805,z-.115,6,8,.035,1,'atDark',7)
        a.pin('atBlack',.633,.796,z+.204,.062,.023,1)
        a.pin('atPale',.633,.819,z+.204,.035,.037,1)
        chair(a,.163,z,'atKhaki','engineer',-pi/2)
    for i in (-1,1):
        for n in range(6):
            y=.67+n*.189
            a.box('atMetal',(i*.804,y,9.923),(.897,.107,.038))
            for j in range(6):
                a.box('atDark',(i*(.44+.143*j),y,9.891),(.101,.066,.018))
    for j in range(16):
        a.box('atGrey',((j-7.5)*.143,1.008,10.13),(.011,1.921,.016))
    for j in range(14):
        a.box('atGrey',(0,.161+j*.134,10.132),(2.247,.011,.016))
    a.box('atDark',(0,.19,10.875),(1.86,.31,1.14))
    for i in SIDES:
        a.box('atMetal',(i*.416,.897,10.863),(.733,1.071,1.006))
        a.pin('atDark',i*.416,1.003,10.317,.257,.061)
    o.save(a,'Cabin three mission consoles and aft test racks')
    a=Parts()
    block(a,'atMetal',(-1.098,.951,0),(.468,1.759,.879),.022,0)
    for row in range(5):
        y=.322+row*.312
        block(a,'atSlate',(-.853,y,0),(.038,.273,.819),.009,0)
        for j in range(6):
            a.box('atGrey',(-.831,y-.082+j*.031,-.088),(.006,.01,.419))
        keys(a,-.826,y,.237,3,3,.037,0,'atMetal',6)
    repeat(o,a,'Cabin equipment cabinets',[4.66,5.572,6.484,7.992,8.906])
    return 3


def cameras(o,k,s):
    words=[]
    def view(p,t,f,zh,en,ja):
        o.view(p,t,f)
        words.append([zh,en,ja])
    x=-s.seat
    d=s.face
    view((x,1.204,.226),(-.237,.86,d),62,'機長視野','Captain view','機長席の視界')
    view((0,1.338,.519),(0,.872,d),65,'主儀表台全景','Flight deck panorama','主計器盤全景')
    view((-.292,1.186,.113),(.008,.654,-.182),55,'動力與襟翼控制','Power and flaps','出力とフラップ')
    view((.274,1.212,.288),(-.041,s.roof-.16,-.224),74,'頂板電氣開關','Overhead switches','頭上スイッチ')
    view((.042,1.327,.907),(.964,.907,1.413 if k!='an132' else 1.663),62,
         '試飛設備架' if k=='an132' else '機組系統操作台',
         'Test equipment' if k=='an132' else 'Crew systems desk',
         '試験機器ラック' if k=='an132' else '乗員用システム卓')
    if k=='an30':
        view((.221,1.543,3.515),(0,.431,6.503),66,'測繪設備艙','Survey cabin','航空測量室')
        view((.023,.404,-3.724),(0,.101,-4.83),74,'機鼻領航員','Glazed navigator nose','機首航法席')
        view((-.581,.544,-3.503),(.423,-.079,-4.536),61,'觀測儀與圖板','Optics and charts','光学機器と図板')
        view((.546,1.597,4.538),(-.15,.081,6.191),64,'機腹攝影窗','Camera ports','機腹カメラ窓')
        view((0,1.369,11.911),(0,.829,9.41),62,'測繪人員座席','Survey team seats','測量員席')
    elif k=='an71':
        view((-.559,1.522,3.493),(.498,1.126,5.556),70,'預警任務艙','Mission cabin','早期警戒室')
        view((-.224,1.457,5.551),(.812,1.152,5.538),61,'顯示與記錄席','Operator station','表示記録卓')
        view((.397,1.46,6.93),(-.888,1.04,5.789),60,'左側機櫃','Port equipment racks','左舷機器棚')
        view((.234,1.54,7.782),(0,.912,10.391),62,'後部試驗隔間','Aft test compartment','後部試験区画')
        view((-.339,1.39,7.143),(.467,1.038,5.511),65,'三席配置回望','Three operator positions','三つの操作席')
    elif k=='an74':
        view((0,1.427,3.496),(0,.941,6.513),67,'前段會客艙','Forward lounge','前部ラウンジ')
        view((.189,1.366,6.789),(-.692,.774,5.49),59,'對座與桌板','Club table','対面席とテーブル')
        view((.159,1.379,7.214),(-.924,.661,8.21),62,'側向沙發','Side settee','横向きソファ')
        view((.007,1.397,9.58),(0,.793,11.517),68,'後段四座椅列','Four abreast cabin','後部四列席')
        view((.084,1.312,11.625),(-1.304,1.193,11.131),53,'座椅與舷窗','Window and seat','座席と窓')
    else:
        view((0,1.301,3.503),(0,.821,8.547),71,'運輸艙全景','Cargo hold','輸送室全景')
        view((-.412,1.417,s.end-.489),(0,.718,5.48),66,'回望前隔板','Forward bulkhead','前方隔壁')
        view((-.634,1.008,4.938) if k=='an32' else (.113,.824,5.781),
             (0,s.height-.11,4.013),53,'頂部吊運軌道','Travelling hoist','天井ホイスト')
        if k=='an132':
            view((.048,1.202,5.113),(-1.303,.578,6.52),61,'收折側椅','Stowed side seats','収納した側席')
        elif k=='an32':
            view((-.764,1.483,5.221),(.231,.75,6.503),62,'貨盤與綁帶','Pallet restraints','パレットの固定帯')
        else:
            view((.146,1.179,4.119),(-1.019,.525,5.605),54,'側向座椅與腰帶','Side seats and belts','側席と腰ベルト')
        view((.062,1.419,s.end-3.384),(0,.649,s.end-.238),62,'貨艙後段','Aft cargo bay','貨物室後部')
    view((x,.419,-.232) if k in LEGACY else (x,.36,-.465),(x,.215,d-.048),58,
         '方向舵踏板','Rudder pedals','方向舵ペダル')
    view((.453,1.187,-.046),(.413,.874,d),51,'副駕駛儀表','First officer instruments','副操縦席の計器')
    view((-.112 if k not in LEGACY else .025,1.372,1.297),
         (-.909,1.039,1.293) if k!='an132' else (-.816,.807,1.841),62,
         '左側機組席','Port crew area','左舷乗員区画')
    sign=1 if k in ('an26','an32','an132') else -1
    d=s.end-.726 if k=='an30' else FLOOR+.561
    view((.239*sign,1.204,d+.308),(sign*(s.width/2-.122),.871,d),68,
         '艙門內把手','Entry handle','出入口ハンドル')
    if k=='an132':
        view((.274,1.212,.288),(-.722,.582,-.703),36,
             '機長側照明面板','Pilot lighting panel','機長側照明パネル')
    view((-.167,1.338,-.291),(-s.seat,.703,.435),62,
         '機長座椅與肩帶','Pilot harness and seat','機長席と肩ベルト')
    if k=='an74':
        view((.034,1.412,11.836),(-.341,.794,13.22),69,
             '行李架與收納櫃','Baggage shelves','荷物棚と収納庫')
    elif k=='an71':
        view((-.247,1.17,9.402),(0,.958,10.857),63,
             '後艙網隔板','Aft mesh partition','後部の網仕切り')
    elif k=='an30':
        view((.293,1.26,5.243),(-1.109,.881,5.457),58,
             '測繪記錄台','Survey recorder','測量記録卓')
    else:
        view((-.254,.578,4.168),(.068,.027,5.274),54,
             '地板軌道與繫留點','Cargo rails and tie-downs','貨物レールと固定金具')
    return words


def build(o,k):
    s=TYPES[k]
    flight_shell(o,k,s)
    panel(o,k,s)
    for side in SIDES:
        wheel(o,k,s,side)
        footwell(o,k,s,side)
    power_stand(o,k,s)
    overhead(o,k,s)
    seats=crew(o,k,s)
    cabin_shell(o,k,s)
    if k=='an30':
        seats+=survey(o,s)
    elif k=='an74':
        seats+=executive(o,s)
    elif k=='an71':
        seats+=mission(o,s)
    else:
        seats+=freight(o,k,s)
    return dict(suite=s.suite,deck=s.deck,engines=3 if k=='an71' else 2,
                width=s.width,height=s.height,seats=seats,labels=cameras(o,k,s))
