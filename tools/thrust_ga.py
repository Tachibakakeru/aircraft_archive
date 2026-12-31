"""GA throttle quadrants, gate hardware and actuators for fresh GA interiors.

Metres, +X right, +Y up, -Z forward.  The cockpit and the exterior have
separate coordinate systems. See models/blender/thrust-ga.md for evidence,
aircraft options, and the distinction between guidance and autothrottle.
"""
from math import atan2, cos, sin, radians, hypot, tau
from executive_interiors import Parts
from thrust_geometry import add

# Travel positions are normalized visual stations, not percentages of N1.
# Only documented stops have a notch. Takeoff is not always a TOGA mode.
JETS = {
    'citation': ('ga', 'lift', [(0,'IDLE'),(.62,'CRU'),(.82,'CLB'),(1,'TO')]),
    'hondajet': ('ga', 'none', [(0,'IDLE'),(.83,'MCT'),(1,'TO')]),
    'pc24': ('button','none',[(0,'IDLE'),(.81,'MCT'),(1,'TO')]),
    'f10x': ('detent','lift',[(0,'IDLE'),(1,'TOGA')]),
    'acj220': ('button','latch',[(0,'IDLE'),(1,'MAX')]),
    'visionjet': ('ga','none',[(0,'IDLE'),(.79,'MCT'),(1,'T/O')]),
}
# Pivot to centre of each head. Alignment follows ga_jet.quadrant.
HEADS = {
    'citation': (.026,.118,.012), 'acj220': (.029,.144,.012),
    'pc24': (.019,.112,.012), 'hondajet': (.021,.102,.012),
    'f10x': (0,.132,.012), 'visionjet': (0,.083,.023),
}
# Height, radius of grip, aft rotation past the idle stop, lift stroke.
BETA = {'dhc6-400':(.154,.018,-19,.014), 'c408':(.138,.018,19,.013),
        'l410ng':(.146,.018,21,.011), 'denali':(.160,.020,17,.012)}
SIDES=(-1,1)


def mount(m,kit,base,name):
    """Rigid fittings that are part of the existing control, not another joint."""
    start=len(m['meshes'])
    add(m,kit,name)
    for e in m['meshes'][start:]:
        e['joint']=base['id']


def focus(m,words,eye,at,fov=40):
    m['views'].append(dict(eye=list(eye),target=list(at),fov=fov))
    m['labels'].append(words.split('|'))


def press(m,j,name,p,axis=0,side=-1,r=.008):
    """Recessed momentary cap, concentric socket and short axial travel."""
    case,cap=Parts(),Parts()
    def face(d):
        q=list(p)
        q[axis]+=side*d
        return tuple(q)
    case.pin('alloy',*face(-.003),r*1.39,.005*side,axis)
    # Annular rim around a moving centre. Keep the piston captive at rest.
    for i in range(16):
        def rim(t):
            return [tuple(v+(0 if a==axis else radius*(cos(t) if a==(axis+1)%3 else sin(t)))
                          for a,v in enumerate(face(d)))
                    for radius,d in ((r*.66,.0018),(r*1.21,.0018),(r*1.21,.006),(r*.66,.006))]
        case.loft('ink',[rim(tau*i/16),rim(tau*(i+1)/16)])
    cap.pin('grey',*face(.0055),r*.53,.005*side,axis)
    cap.pin('charcoal',*face(.0095),r,.007*side,axis)
    cap.pin('fog',*face(.0165),r*.75,.001*side,axis)
    cap.pin('bezel',*face(.0175),r*.53,.0009*side,axis)
    if j:mount(m,case,j,name+' bezel')
    else:add(m,case,'Flight instruments '+name+' bezel')
    delta=[0,0,0]
    delta[axis]=-.003*side
    add(m,cap,name,'toga',face(.01),slide=delta,parent=j and j['id'])


def radial(c,r,t):
    return (c[0],c[1]+r*cos(t),c[2]+r*sin(t))


def segment(a,mat,c,w,lo,hi,t0,t1,n=12):
    # Rectangle extruded along a circular arc. Independent outer/inner
    # radii prevent a flat face between successive notches on the drum.
    x,y,z=c
    rows=[]
    for i in range(n+1):
        t=t0+(t1-t0)*i/n
        rows.append([radial((x+d,y,z),r,t)
                     for d,r in ((-w/2,lo),(w/2,lo),(w/2,hi),(-w/2,hi))])
    a.loft(mat,rows)


def sector(a,c,r,width,start,sweep,stops,reverse=0):
    """Open curved channel between raised cheeks, with notched outboard lips."""
    x,y,z=c
    base=sorted((start+sweep,start+reverse))
    # Curvature runs through idle and up to the actual max position.
    left,right=base[0]-.16,base[1]+.16
    sign=1 if cos(start)>0 else -1
    # Bed the curved drum on the deck (inverted on a Twin Otter).
    a.box('charcoal',(x,y+sign*r*.224,z),(width-.002,r*.56,r*.88))
    segment(a,'ink',c,width,.47*r,r-.003,left,right)
    marks=[start+sweep*v for v,_ in stops]
    if reverse:marks += [start+reverse*.34,start+reverse]
    marks.sort()
    for side in SIDES:
        q=(x+side*(width/4+.005),y,z)
        segment(a,'charcoal',q,width*.5-.01,r-.0035,r+.0005,left,right)
        p=(x+side*(width/2-.003),y,z)
        t0=left
        for t in marks:
            if t-.032>t0:
                segment(a,'alloy',p,.005,r,r+.004,t0,t-.032,4)
            segment(a,'amber' if reverse and (t-start)*reverse>0 else 'ivory',
                    q,width*.5-.012,r+.0003,r+.0019,t-.019,t+.019,2)
            t0=t+.032
        segment(a,'alloy',p,.005,r,r+.004,t0,right,3)
    for t in (left+.03,right-.03):
        segment(a,'bezel',c,width-.012,r,r+.005,t-.02,t+.02,2)


# Deliberately small line alphabet for the stamped witness plate. The
# characters follow the tangent of each stop and sit above the drum.
STROKES={'I':'012 147 678','D':'63015876','L':'0678','E':'210678 34',
         'T':'012 147','O':'012587630','M':'60428','A':'63158 345',
         'X':'048 246','V':'03752','R':'6302543 48','C':'2103678',
         'G':'210367854','U':'0367852','B':'630243 45876','/':'62'}


def scale(a,p,r,width,t,roll,stops,back):
    x,y,z=p
    x-=width*.5+.012
    angles=[(t+roll*v,name) for v,name in stops]
    if back:angles.append((t+back,'REV'))
    low=min(q[0] for q in angles)-.12
    high=max(q[0] for q in angles)+.12
    segment(a,'bezel',(x,y,z),.024,.41*r,r+.001,low,high,22)
    for angle,label in angles:
        # Read right-side-up when facing a suspended quadrant.
        sign=1 if cos(t)>0 else -1
        def pt(index,n):
            h=(int(index)//3-1)*.0023*sign
            u=(n-(len(label)-1)/2)*.0055+(int(index)%3-1)*.00185
            return radial((x+u,y,z),r+.0014,angle+h/r)
        for n,letter in enumerate(label):
            for line in STROKES[letter].split():
                for i,j in zip(line,line[1:]):
                    a.rod('amber' if label=='REV' else 'ivory',pt(i,n),pt(j,n),.00041,5)


def finger(m,j,c,t,span,stroke,tag,depth=.026):
    """Sliding lock under a power knob. The separate fork straddles the stem."""
    a=Parts()
    x,y,z=c
    def pt(dx,u,v):
        return (x+dx,y+u*cos(t)-v*sin(t),z+u*sin(t)+v*cos(t))
    for side in SIDES:
        u=side*.0095
        a.rod('alloy',pt(u,0,-.002),pt(u,.003,-depth),.0027)
        a.rod('bezel',pt(u,-.013,0),pt(u,.003,0),.003)
    a.rod('alloy',pt(-span,0,-depth),pt(span,0,-depth),.005)
    a.rod('charcoal',pt(-span+.002,0,-depth),pt(span-.002,0,-depth),.0065)
    for n in (-1,0,1):
        a.rod('grey',pt(-span+.004,-.006,n*.003-depth),
              pt(span-.004,-.006,n*.003-depth),.00085)
    add(m,a,tag,'reverse',c,slide=(0,stroke*cos(t),stroke*sin(t)),parent=j['id'])


def buckets(m,j,centre,wide=False):
    """Separate hinged reverse control on the XLS+ pair or 10X smart lever."""
    x,y,z=centre
    k=Parts()
    side=1 if x>0 else -1
    w=.046 if wide else .019
    # Forward curved bail pivots forward of (and clear of) the palm pad.
    d=.056 if wide else .045
    q=(x,y-.026,z-d)
    seat=Parts()
    for u in (-w*.62,w*.62):
        seat.rod('charcoal',(x+u,y-.017,z-.018),(x+u,y-.026,z-d+.009),.004)
        k.rod('alloy',(x+u,q[1],q[2]),(x+u,y-.012,z-d-.018),.003)
        k.rod('alloy',(x+u,y-.012,z-d-.018),(x+u,y-.004,z-d-.035),.0035)
    k.pin('grey',x-w,q[1],q[2],.005,2*w,0)
    k.pin('bezel',x-w,y-.004,z-d-.035,.01,2*w,0)
    for i in SIDES:
        k.pin('alloy',x+i*(w-.004),y-.004,z-d-.035,.0103,.002*i,0)
    tag='Smart reverse' if wide else ('XLS reverse L' if side<0 else 'XLS reverse R')
    mount(m,seat,j,tag+' cheeks')
    add(m,k,tag,'reverse',q,radians(43 if wide else 41),parent=j['id'])


def jet(k,m,j):
    # Replace the original one-piece handles (which included fixed TR bars)
    # with the articulated assemblies. Keep the original forward pivot.
    m['meshes'][:]=[e for e in m['meshes'] if e.get('joint')!=j['id']]
    a,b=Parts(),Parts()
    _,y,z=j['pv']
    spacing,h,dz=HEADS[k]
    t=atan2(dz,h)
    roll=j['angle']
    r={'visionjet':.032,'hondajet':.04,'f10x':.057,'acj220':.063}.get(k,.049)
    back=radians(21) if k=='acj220' else 0
    if back:m['thrust']['aft']=-back/roll
    if k=='pc24':m['thrust']['rated']=1
    if k=='acj220':m['thrust']['rated']=.94
    for side in (SIDES if spacing else (0,)):
        label='L' if side<0 else 'R'
        x=side*spacing
        p=(x,y,z)
        sector(a,p,r,.036 if spacing else .057,t,roll,m['thrust']['gates'],back)
        if side<=0:scale(a,p,r,.036 if spacing else .057,t,roll,m['thrust']['gates'],back)
        top=radial(p,hypot(h,dz),t)
        # Slot follower and radial blade meet the movable head on the axis
        # of the curved quadrant, with a small gap over the black shadow.
        b.rod('alloy',radial(p,r+.0065,t),top,.005 if spacing else .009)
        b.pin('grey',x-.008,*radial(p,r+.013,t)[1:],.007,.016,0)
        u,v,w=top
        if k=='citation':
            b.pad('charcoal',top,(.048,.052,.068),.018,0)
            b.pin('alloy',u+side*.022,v,w,.009,side*.004,0)
            buckets(m,j,top)
            if side<0:press(m,j,'XLS GA',(u-.026,v,w))
            else:b.pad('bezel',(u+.012,v+.018,w+.016),(.015,.019,.014),.004)
        elif k=='acj220':
            b.pad('bone',top,(.051,.055,.066),.017,0)
            b.pin('charcoal',x+side*.025,v,w,.009,side*.006,0)
            press(m,j,'BD500 TOGA '+label,(x,v,w+.033),2,1)
            finger(m,j,radial(p,.096,t),t,.023,.011,'BD500 lift '+label,.031)
        elif k=='pc24':
            b.pin('alloy',side*.003,v,w,.031,side*.052,0)
            b.pin('jetMilk',side*.005,v,w,.029,side*.043,0)
            b.pin('bezel',side*.055,v-.009,w+.01,.006,side*.004,0)
            press(m,j,'ACE TOGA '+label,(side*.055,v+.007,w-.009),0,side,.0073)
        elif k=='hondajet':
            b.pad('charcoal',(side*.032,v,w),(.059,.038,.068),.014,0)
            b.box('fog',(side*.032,v+.019,w),(.042,.003,.005))
            # A cutoff gate is not reverse thrust. Model the finger trigger
            # as part of the grip; engine shutdown is outside the viewer.
            b.rod('alloy',(u,v-.035,w),(u,v-.027,w-.023),.004)
            b.pin('bezel',u-.014,v-.027,w-.023,.005,.028,0)
            press(m,j,'HA420 TOGA '+label,(side*.061,v,w),0,side)
        elif k=='visionjet':
            b.pad('jetMilk',top,(.083,.047,.062),.018,1)
            b.pin('charcoal',-.042,v,w,.012,-.007,0) # AT disconnect
            press(m,j,'SF50 underside TOGA',(-.024,v-.023,w+.009),1,-1,.008)
        else:
            b.pad('jetIron',(0,v-.033,w),(.064,.055,.054),.017,1)
            b.pad('jetIce',top,(.144,.057,.09),.024,1)
            for d in SIDES:
                b.pad('bezel',(.054*d,v-.009,w+.042),(.025,.026,.016),.006)
                for q in (-.006,.006):
                    b.box('fog',(.054*d,v-.009+q,w+.05),(.009,.002,.002))
            buckets(m,j,top,True)
    mount(m,b,j,k+' power grips')
    add(m,a,'Pedestal '+k+' quadrant')
    # Side-on access to the end buttons, with extra clearance for the column.
    if k=='visionjet':
        focus(m,'推力桿底部按鈕|Under the thrust grip|推力レバー下面',
              (-.159,y+.04,z+.134),(0,y+.057,z-.006),43)
    elif k=='f10x':
        focus(m,'單桿反推|Smart throttle reverse|単一レバーと逆推力',
              (-.19,y+.286,z-.256),(0,y+.102,z-.067),41)
    elif k=='acj220':
        focus(m,'指提鎖與起飛鍵|Finger lifts and TOGA|リフトと離陸ボタン',
              (-.153,y+.145,z+.24),(0,y+.114,z),48)
    else:
        focus(m,'推力定位與按鈕|Thrust stops and switches|推力位置とスイッチ',
              (-.184,y+.194,z+.091),(0,y+.086,z-.029),51)
    if k in ('hondajet','pc24'):
        focus(m,'右側起飛重飛鍵|Right TO/GA switch|右側の離陸復行スイッチ',
              (.19,y+.165,z+.072),(.04,y+.087,z-.019),46)
    if k=='citation':
        focus(m,'反推拉桿|Reverse levers|逆推力レバー',
              (.079,y+.276,z-.227),(0,y+.097,z-.061),45)


def turboprop(k,m,power):
    length,_,degrees,lift=BETA[k]
    ceiling=k=='dhc6-400'
    y,z=power[0]['pv'][1:]
    a=Parts()
    for i,j in enumerate(power):
        x=j['pv'][0]
        axis=j['pv']
        swing=j['angle']
        t=(radians(180) if ceiling else 0)-swing/2
        m['thrust']['aft']=-radians(degrees)/swing
        r=.052 if k in ('denali','dhc6-400') else .047
        width=.04 if k=='c408' else .045
        sector(a,axis,r,width,t,swing,m['thrust']['gates'],radians(degrees))
        if i==0:scale(a,axis,r,width,t,swing,m['thrust']['gates'],radians(degrees))
        b=Parts()
        b.rod('chrome',radial(axis,r+.0065,t),radial(axis,length,t),.005)
        _,v,w=radial(axis,length,t)
        if k=='denali':
            b.pad('cmPearl',(x,v,w),(.064,.041,.043),.016,1)
            b.pin('alloy',x-.034,v,w,.014,.068,0)
            b.box('cmSlate',(x,v+.02,w),(.046,.004,.005))
        else:
            size={'dhc6-400':.042,'l410ng':.048,'c408':.04}[k]
            b.pin('bezel' if k=='l410ng' else 'rubber',x-size/2,v,w,.018,size,0)
            for d in SIDES:
                b.pin('cmBottle' if k=='l410ng' else 'alloy',
                      x+size*.385*d,v,w,.0186,.002*d,0)
        m['meshes'][:]=[e for e in m['meshes'] if e.get('joint')!=j['id']]
        mount(m,b,j,k+' quadrant arm '+str(i))
        tag=k+' idle latch '+str(i)
        if k=='l410ng':
            # Retractable guide pin and parallel operating rods (Let 143a).
            q=Parts()
            for d in SIDES:
                offset=(x+d*.01,y,z)
                q.rod('alloy',radial(offset,.064,t),radial(offset,.101,t),.003)
            _,v1,w1=radial(axis,.101,t)
            q.pad('charcoal',(x,v1,w1),(.043,.012,.029),.005,1)
            q.pin('cmBottle',x-.022,v1,w1-.01,.006,.044,0)
            add(m,q,tag,'reverse',(x,v1,w1),slide=(0,lift*cos(t),lift*sin(t)),parent=j['id'])
        else:
            finger(m,j,radial(axis,length-.049,t),t,.018 if k=='c408' else .021,
                   lift,tag,-.025 if ceiling else .026)
        if i==0 and not ceiling:
            reach={'c408':.02,'denali':.034,'l410ng':.024}[k]
            press(m,j,k+' go around',(x-reach,v,w))
    add(m,a,'Pedestal '+k+' ground range')
    if ceiling:
        focus(m,'頂部慢車解鎖|Overhead idle latches|頭上のアイドルロック',
              (-.153,y-.243,z-.17),(-.113,y-.102,z+.018),49)
        # Series 400 SOP: the GA switch rides the wheel and follows both
        # the roll axis and the fore-aft motion of the column.
        wheel=next(q for q in m['rig'] if q['id']=='Yoke L')
        u,v,w=wheel['pv']
        end=(u+.139,v+.074,w+.0765)
        press(m,wheel,'Viking GA',end,2,1,.007)
        focus(m,'操縱盤重飛按鍵|Yoke go-around button|操縦輪の復行ボタン',
              (u+.105,v+.177,w+.331),end,37)
    else:
        x=sum(j['pv'][0] for j in power)/len(power)
        focus(m,'慢車鎖與反槳區|Idle stops and reverse|アイドルと逆ピッチ',
              (x-.152,y+.233,z+.17),(x,y+.1,z+.029),53)
        focus(m,'地面範圍解鎖|Ground range release|地上域の解除',
              (x+.113,y+.17,z-.184),(x,y+.086,z+.018),48)


def guidance(k,m,j):
    x,y,z=j['pv']
    if k=='explorer':
        # POH 7-28 / 7-31: next to the lights, not a throttle switch.
        press(m,None,'Explorer TOGA',(-.084,.462,-.606),2,1)
        focus(m,'飛行指引按鍵|Flight director switch|飛行指示ボタン',
              (-.125,.537,-.352),(-.084,.462,-.583),39)
        return
    if k in ('p2012','p2012stol'):
        v,w=radial(j['pv'],.136,-j['angle']/2)[1:]
        x-=.0145
    else:
        v,w=radial(j['pv'],.159 if k=='p2006t' else .142,.619)[1:]
        x-={'p2006t':.015,'p2010':.044,'pmentor':.025}[k]
    press(m,j,k+' flight director',(x,v,w))
    focus(m,'油門指引開關|Throttle guidance switch|スロットルの指示ボタン',
          (x-.171,y+.186,z+.14),(x,y+.113,z+.009),51)


def fit(k,m):
    """Configure one aircraft. Pure gliders and the electric sailplane have no TOGA."""
    if k in ('ask21','ask21b','arcus','ventus3','as33me'):
        return
    power=[j for j in m['rig'] if j['channel']=='power' and 'needle' not in j['id'].lower()]
    assert power and 'thrust' not in m,k
    mode,reverse='manual','none'
    stops=[(0,'IDLE'),(1,'FULL')]
    if k in JETS:
        mode,reverse,stops=JETS[k]
    elif k in BETA:
        mode='ga'
        reverse='beta'
        stops=[(0,'IDLE'),(1,'MAX')]
    elif k in ('p2012','p2012stol','pmentor','p2010','p2006t','explorer'):
        mode='ga'
    elif k=='velise':stops=[(0,'ZERO'),(1,'MAX')]
    m['thrust']=dict(mode=mode,gates=[list(v) for v in stops],reverse=reverse)
    if k in JETS:jet(k,m,power[0])
    elif k in BETA:turboprop(k,m,power)
    elif mode=='ga':guidance(k,m,power[0])
