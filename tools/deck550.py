"""v550. Cabin-specific mechanisms in metres. See docs/deck550.md for evidence limits."""
from math import sin, cos, pi, tau
import numpy as np
from executive_interiors import Parts, PALETTE
from thrust_geometry import add
from airlift_equipment import unpack
from deck548 import gear_handle

X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
BOTH=(-1,1)
LIFTS={'an26':(7.15,.856,0),'an32':(5.28,.856,1.8),'an72':(7.5,1.12,0),
       'an74':(7.26,1.14,0),'an132':(3.173,.856,6.73)}
PALETTE.update(tangerine550=(.86,.215,.022),pearl550=(.64,.68,.65),
               ocean550=(.035,.156,.235),charcoal550=(.017,.023,.031),
               teal550=(.035,.29,.32),azure550=(.032,.143,.48))
K,A,O,W='charcoal550','alloy','tangerine550','pearl550'


def view(m,words,eye,target,fov=54):
    m['labels'].append(words.split('|'))
    m['views'].append(dict(eye=eye,target=target,fov=fov))


def overhead(o,k,s):
    """One travel axis with one or two spaced carriages. Cable scales from its head."""
    travel,drop,spacing=LIFTS[k]
    h=s.height
    for i,z in enumerate([3.876,3.876+spacing] if spacing else [3.876]):
        if not i or k=='an132':a=Parts()
        if i and k=='an132':travel=-2.53
        for d in BOTH:
            a.pin('atDark',-.129,h-.123,z+d*.102,.034,.258,0)
            a.pin('atMetal',-.135,h-.123,z+d*.102,.016,.27,0)
            a.pad('atMetal',(d*.107,h-.148,z),(.021,.092,.293),.018,0)
        a.pad('atPumpkin' if k in ('an72','an74') else 'atGold',(0,h-.145,z),(.187,.099,.348),.024)
        a.pin(K,-.108,h-.213,z,.038,.216,0)
        a.pin('atTeal',.116,h-.205,z,.047,.107,0)
        for j in range(6):
            a.pin(A,.14+.012*j,h-.205,z,.048,.004,0)
        cable=Parts()
        for side in BOTH:
            cable.pin('chrome',side*.028,h-.252,z,.004,-.096,1)
        o.joint(cable,'Cabin reeving '+str(i+1),'hoist',(0,h-.252,z),Y,0)
        o.rig[-1].update(bridgeZ=travel,payout=drop/.096)
        hook=Parts()
        hook.pin('atGold',-.048,h-.389,z,.04,.096,0)
        hook.pin('atDark',-.053,h-.389,z,.018,.106,0)
        hook.pin('chrome',0,h-.429,z,.011,-.022,1)
        pts=[(0,h-.488+.041*cos(t),z+.039*sin(t)) for t in np.linspace(0,pi*1.65,23)]
        hook.line('atMetal',.01,*pts)
        hook.rod('atRed',pts[-1],pts[0],.004)
        o.joint(hook,'Cabin hook '+str(i+1),'hoist',(0,h-.389,z),Y,0)
        o.rig[-1].update(bridgeZ=travel,drop=drop)
        if k=='an32' and not i:continue
        o.joint(a,'Cabin travelling hoist'+(' aft' if i and k=='an132' else ''),'crane',
                (0,h-.145,3.876 if k=='an32' else z),Z,0,(0,0,travel))


def lounge_exhibit(o,s,words):
    # Keep the D interior as a separate unconnected cutaway. Keep all five original views.
    from arc_transport import cabin_shell,executive,cameras
    from archive_interiors import Archive
    r=Archive('an74')
    cabin_shell(r,'an74',s,lounge=True)
    executive(r,s)
    original=cameras(r,'an74',s)
    for mesh in r.meshes:
        mesh['name']='D lounge '+mesh['name']
        mesh.pop('joint',None)
        mesh['qo'][0]+=18
        o.meshes.append(mesh)
    for i in (5,6,7,8,9,15):
        v=r.views[i]
        for a in ('eye','target'):
            v[a]=list(v[a])
            v[a][0]+=18
        o.views.append(v)
        words.append(['74D · '+t for t in original[i]])
    for i,words3,eye,target in [
        (5,'可轉換貨艙|Convertible deck|貨物仕様',(0,1.38,3.39),(0,.86,8)),
        (6,'前艙壁|Forward partition|前方隔壁',(-.27,1.48,12.3),(0,1,3.21)),
        (7,'頂部吊運軌道|Cargo hoist|天井ホイスト',(.48,1.02,5.27),(0,1.75,3.88)),
        (8,'收折側椅|Folded seats|収納席',(.48,1.27,5.7),(-1.19,.6,6.6)),
        (9,'後部載貨區|Rear loading area|後部荷役室',(-.21,1.12,9.73),(0,.61,13.44)),
        (15,'雙排滾軌|Roller tracks|ローラートラック',(.01,.9,5.23),(.47,.04,6.3))]:
        words[i]=words3.split('|')
        o.views[i]=dict(eye=eye,target=target,fov=69)


def load_station(k,m):
    h=m['height']
    x,y,z=-m['width']/2+.169,1.048,3.738 if k in ('an26','an32','an132') else 4.278
    a=Parts()
    face={'an26':'atSage','an32':'atKhaki','an72':'atOcean','an74':'atSlate','an132':'atTeal'}[k]
    a.pad(face,(x-.082,y,z),(.154,.28,.382),.022,0)
    a.pad(K,(x,y,z),(.009,.243,.345),.015,0)
    for d in BOTH:
        a.pad(A,(x-.16,y+d*.089,z),(.058,.032,.277),.006)
        for t in BOTH:
            a.pin(A,x+.005,y+d*.111,z+t*.159,.005,.004,0)
        a.line(A,.009,(x,y-.072,z+d*.185),(x+.077,y-.072,z+d*.185),
               (x+.077,y+.095,z+d*.185),(x,y+.095,z+d*.185))
    for n,(ch,col) in enumerate([('crane',W),('hoist','atGold'),('load_panel','atRed')]):
        p=z+(n-1)*.107
        a.pin(A,x+.005,y,p,.036,.006,0)
        a.pin(K,x+.011,y,p,.032,.006,0)
        for j in range(7):
            t=-.83+j*.276
            a.pin(W,x+.005,y+.062*cos(t),p+.062*sin(t),.0025,.004,0)
        a.pin('atGrass',x+.006,y+.091,p,.008,.008,0)
        b=Parts()
        if n<2:
            b.pin('chrome',x+.034,y,p,.008,.05,0)
            b.pad(col,(x+.093,y,p),(.025,.029,.041),.009)
            add(m,b,'Cabin '+ch+' control',ch,(x+.032,y,p),-1.11 if n else 1.11,Z if n else Y)
        else:
            b.pin('atDark',x+.023,y,p,.028,.031,0)
            b.pad(col,(x+.064,y,p),(.024,.061,.016),.006,0)
            b.box(W,(x+.077,y+.016,p),(.003,.022,.004))
            add(m,b,'Cabin mode selector',ch,(x+.022,y,p),1.57,X)
    for i in range(10):
        a.box(O if i%2 else K,(x+.006,y-.093,z+(i-4.5)*.031),(.003,.018,.031))
    add(m,a,'Cabin '+k+' loading station')
    m['focus550']=len(m['views'])
    view(m,'吊車、吊鉤與選擇鈕|Trolley, hook and selector|走行・フック・切替', (x+.48,y+.061,z+.034),(x,y,z),55)
    m['views'][7]=dict(eye=(.76,h-.759,4.64),target=(0,h-.37,3.876),fov=70)
    view(m,'吊鉤全程|Hook travel|フック行程',(.67,h-.793,3.38),(0,h-.62,4.15),84)
    if k in ('an32','an132'):
        z=3.876+LIFTS[k][2]
        view(m,'後吊車|Aft carriage|後部トロリー',(-.694,h-.718,z-.91),(0,h-.36,z),73)
    if k=='an74':
        m['study']=['An-74 貨運配置 · 另附 74D 會客艙','Cargo fit · separate 74D lounge','貨物仕様・74D 展示室併設']

def rescue(k,m):
    m['focus550']=len(m['views'])
    if k=='h225':
        # SAR fit, at the end of the coiled cord already present at the starboard door.
        a=Parts()
        x,y,z=.586,.813,4.209
        a.pin(K,x-.023,y,z-.057,.019,.046,0)
        for j in range(12):
            t=tau*j/12
            a.pin(A if j else W,x-.022,y+.019*cos(t),z-.057+.019*sin(t),.002,.044,0)
        add(m,a,'Cabin rescue thumbwheel','hoist',(x,y,z-.057),1.8,X)
        a=Parts()
        for i in BOTH:
            a.pad(K,(x+i*.032,y,z-.044),(.009,.055,.034),.004)
            a.box(W,(x+i*.032,y+.02,z-.062),(.007,.003,.002))
        add(m,a,'Cabin hoist guards')
        view(m,'絞車手控器|Winch pendant|ホイスト操作器',(.508,.84,3.952),(x,y,z),54)
        gear_handle(m,.318,.643,-.461)
        view(m,'起落架手柄|Landing gear lever|脚レバー',(.295,.72,-.174),(.318,.644,-.461),51)
    else:
        for side in BOTH:
            x=.48*side+.007
            parent='Cyclic '+('R' if side>0 else 'L')
            next(j for j in m['rig'] if j['id']==parent)['trimBias']=pi/36
            b=Parts()
            b.pin(K,x,.704,-.088,.011,.012)
            b.pad(W,(x,.704,-.075),(.022,.024,.011),.005)
            b.box(K,(x,.704,-.069),(.016,.003,.002))
            add(m,b,'Pitch trim hat '+str(side),'trim',(x,.704,-.083),-.39,X,parent=parent)
        view(m,'縱向配平開關|Longitudinal trim|縦方向トリム',(.414,.739,.085),(.476,.674,-.095),48)
        view(m,'左座配平開關|Left trim grip|左席トリム',(-.412,.739,.085),(-.476,.674,-.095),48)


def dial(a,x,y,z,r):
    a.pin(A,x,y,z,r,.008)
    a.pin(K,x,y,z+.008,.917*r,.005)
    for n in range(24):
        t=tau*n/24
        a.rod(W,(x+.8*r*cos(t),y+.8*r*sin(t),z+.014),
              (x+(.58 if n%3==0 else .71)*r*cos(t),y+(.58 if n%3==0 else .71)*r*sin(t),z+.014),.00075)
    a.rod(W,(x-.19*r,y-.12*r,z+.016),(x+.53*r,y+.35*r,z+.016),.0012)
    a.pin(O,x,y,z+.017,.003,.002)


def throttle(m,j,g2):
    # The sleeve turns around the sloping collective tube, not the cabin Z axis.
    x,y,z=j['pv']
    r=.021 if g2 else .0205
    slope=.056/.385
    c=1/(1+slope*slope)**.5
    def p(t,u,v):return x+u,y+t*slope+v*c,z-t+v*c*slope
    a=Parts()
    start=.245 if g2 else .229
    for n in range(16):
        t=n*tau/16
        a.rod(W if n==4 else K,p(start,r*cos(t),r*sin(t)),p(.343,r*cos(t),r*sin(t)),.0014,9)
    for t in [start,.342]:
        a.line('teal550' if g2 else A,.0013,*[p(t,r*cos(q),r*sin(q)) for q in np.linspace(0,tau,25)])
    add(m,a,'Twist throttle '+j['id'],'power',p(.262,0,0),1.73,(0,slope*c,-c),parent=j['id'])


def trainer(k,m):
    g2=k=='cabrig2'
    if g2:
        # The G2 has a wider bubble, separate sticks, stroking seats and an EPM.
        scale=1.24/m['width']
        m.update(width=1.24,deck='Guimbal Cabri G2',suite='EPM · dual cyclic')
        m['meshes']=[e for e in m['meshes'] if not e['name'].startswith((
            'Flight instruments','Pedestal','Cabin seats','Display surround','Soft key','Cabin rear fittings'))]
        for e in m['meshes']:
            if e['name'].startswith(('Cabin canopy','Cabin front','Cabin controls','Left seat','Pilot LH','Pilot RH')):
                e['qs'][0]*=scale
                e['qo'][0]*=scale
            if 'collective' in e.get('joint',''):
                e['qo'][0]+=next(j['pv'][0] for j in m['rig'] if j['id']==e['joint'])*(scale-1)
        for j in m['rig']:
            if j['channel'] in ('crew_door','yaw','collective'):
                j['pv']=list(j['pv'])
                j['pv'][0]*=scale
        m['displays']=[]
        for i,e in enumerate(m['meshes']):
            if e['name'] in ('Gaiter','Stick','Grip','PTT','Trim'):
                e['name']='G2 '+str(i)+' '+e['name']
        a=Parts()
        # Curved binnacle, digital engine management, analogue flight instruments.
        a.pad(K,(0,.696,-.624),(.482,.312,.158),.063)
        a.pad('ocean550',(0,.696,-.543),(.45,.292,.01),.047)
        for x in (.042,.132):
            for y in (.646,.735):dial(a,x,y,-.536,.041)
        a.pad(K,(-.103,.704,-.531),(.167,.167,.024),.015)
        m['displays'].append(dict(kind='eng',centre=[-.103,.709,-.517],w=.138,h=.127))
        for i in range(7):
            a.box(W,(-.163+i*.02,.633,-.517),(.012,.005,.004))
        for j in range(9):
            a.box((K,O,'red')[j%3],(-.137+j*.034,.815,-.535),(.025,.013,.006))
        a.pad(K,(0,.274,-.586),(.19,.548,.196),.042,1)
        for i in range(3):
            y=.498-i*.062
            a.pad('bay',(0,y,-.473),(.18,.054,.048),.009)
            a.box('teal550',(0,y,-.447),(.11,.03,.004))
            for d in BOTH:a.pin(A,.073*d,y,-.45,.011,.018)
        a.pad(K,(0,.36,-.46),(.15,.052,.03),.01)
        for x in BOTH:
            a.loft(K,[[(x*.278+r*cos(t),y,-.164-r*sin(t)) for t in np.arange(32)*tau/32]
                     for y,r in ((.012,.071),(.172,.071),(.184,.065),(.202,.069),(.22,.049),(.229,.052),(.236,.04),(.236,.036),(.012,.036),(.012,.071))],False)
        add(m,a,'Pedestal G2 radio and EPM')
        for d in BOTH:
            x=d*.295
            s=Parts()
            for sign in BOTH:
                u=x+.131*sign
                s.pin(A,u,.05,.372,.019,.628,1)
                s.pin(K,u,.093,.372,.024,.211,1)
                s.rod(K,(u,.063,.067),(u,.284,.362),.017)
                s.pad('ocean550',(x+.164*sign,.576,.317),(.048,.51,.082),.021)
                s.line(K,.016,(x+.096*sign,.787,.299),(x+.105*sign,.678,.243),(x+.034*sign,.371,.221))
                s.line(K,.018,(x+.159*sign,.313,.171),(x+.03*sign,.373,.218))
            s.pad('ocean550',(x,.272,.202),(.366,.085,.368),.041,1,.021)
            s.pad(W,(x,.321,.202),(.31,.059,.348),.029,1,.017)
            s.pad(W,(x,.587,.326),(.295,.566,.115),.051,2,.028)
            s.pad(K,(x,.927,.358),(.241,.159,.099),.045,2,.017)
            s.pin(A,x,.373,.195,.031,.031)
            s.pin('red',x,.373,.222,.018,.009)
            add(m,s,'Cabin G2 stroking seat '+str(d))
        a=Parts()
        for d in BOTH:
            a.pin(K,d*.14,1.129,.132,.046,.045,1)
            a.pin(A,d*.14,1.128,.132,.033,.003,1)
            a.pin(K,d*.14,1.121,.132,.018,.011,1)
        a.pad('bay',(0,1.144,.11),(.158,.075,.322),.029,1)
        a.pin('red',-.058,1.082,.023,.016,.116,0)
        for j in range(6):
            a.box(K,(0,.17+.048*j,.552),(.32,.015,.027))
        add(m,a,'Cabin G2 roof brake and pocket')
        m['labels'][6]='吸能座架|Energy absorbing base|衝撃吸収脚'.split('|')
        m['labels'][7]='頭枕與後壁|Headrests|ヘッドレスト'.split('|')
        m['views'][7].update(eye=[-.17,1.01,-.13],target=[.27,.9,.4])
        m['views'][4].update(eye=[.047,.77,-.25],target=[0,.684,-.52],fov=75)
        m['views'][8].update(eye=[.224,.784,-.144],target=[0,1.147,.104])
    for j in m['rig'][:]:
        if j['channel']=='collective':throttle(m,j,g2)
    m['focus550']=0
    view(m,'總距與油門轉把|Collective and twist grip|コレクティブとスロットル',(.206,.562,-.1),(.056,.294,.058),51)
    view(m,'左座油門轉把|Left twist grip|左席スロットル',(-.302,.484,-.152),(-.508 if g2 else -.436,.224,.055),53)


def move(m,name,where):
    j=next(t for t in m['rig'] if t['id']==name)
    delta=np.subtract(where,j['pv'])
    j['pv']=list(where)
    for e in m['meshes']:
        if e.get('joint')==name:e['qo']=np.add(e['qo'],delta).tolist()


def treadles(m,x,seat):
    for d in BOTH:
        c=x+d*.082
        a=Parts()
        for side in BOTH:
            a.rod(A,(c+.041*side,.03,-.492),(c+.041*side,.164,-.468),.008)
        a.pad(K,(c,.171,-.464),(.122,.088,.023),.012)
        for i in range(5):
            a.box(A,(c,.141+i*.015,-.45),(.098,.004,.003))
        a.pin(A,c-.064,.212,-.463,.009,.128,0)
        add(m,a,seat+(' left pedal' if d<0 else ' right pedal'),'rudder',(c,.023,-.49),-d*.155)


def door(m,name,channel,x,y,z):
    sign=np.sign(x)
    a=Parts()
    a.pad(K,(x+sign*.017,y,z),(.023,.083,.175),.024,0)
    a.pin(A,x+sign*.006,y,z,.023,-sign*.014,0)
    add(m,a,name+' plate')
    b=Parts()
    b.pin(A,x-sign*.014,y,z,.015,-sign*.022,0)
    b.rod(K,(x-sign*.035,y,z),(x-sign*.035,y,z+.112),.012)
    b.pin(O,x-sign*.035,y,z+.086,.013,.021)
    add(m,b,name,channel,(x,y,z),-1.04,X)


def prop(m,x,y,z):
    b=Parts()
    b.pin(A,x,y+.013,z,.006,.083,1)
    b.pad('azure550',(x,y+.103,z),(.022,.032,.043),.008)
    b.box(W,(x,y+.12,z),(.015,.002,.004))
    add(m,b,'Propeller lever','pitch',(x,y,z),.558)


def elevator_trim(m,x,y,z):
    a=Parts()
    a.pad(K,(x+.026,y-.043,z),(.029,.117,.154),.014,0)
    if m['id']=='at802f':a.box(A,(x-.006,y-.084,z),(.06,.017,.103))
    a.pin(A,x+.012,y,z,.009,.019,0)
    add(m,a,'Trim shaft')
    b=Parts()
    b.pin(K,x-.01,y,z,.066,.02,0)
    b.pin(A,x-.011,y,z,.039,.022,0)
    for i in range(30):
        t=tau*i/30
        b.pin(W if not i else K,x-.011,y+.067*cos(t),z+.067*sin(t),.004,.022,0)
    add(m,b,'Elevator trim wheel','trim',(x,y,z),1.48)


def tanker(m):
    # Single-seat configuration. Retain just the tested moving hardware, not
    # the two-seat Caravan fuselage, passenger ceiling, or instrument cluster.
    m.update(engine='PT6A-67AG',width=.976,height=1.368,ports=[],deck='AT-802F',stick=True,
             controller='stick',suite='FRDS Gen III · AT-802F',views=[],displays=[],labels=[],cabinViews=[])
    m['meshes']=[e for e in m['meshes'] if e.get('joint') and not e['joint'].endswith(' pedal') and e['name']!='Release switch']
    move(m,'Left hand',(0,.17,-.097))
    for name in ('Throttle','Reverse finger catch','Flight director TO GA'):
        j=next(s for s in m['rig'] if s['id']==name)
        move(m,name,np.add(j['pv'],(-.336,0,.081)))
    move(m,'Flap handle',(.359,.443,-.151))
    a=Parts()
    # Cage, framed windscreen, side glazing openings, anti-glare top and rear bulkhead.
    a.pad(K,(0,-.034,-.041),(.976,.065,1.46),.043,1)
    a.pad('bay',(0,.674,.617),(.98,1.348,.049),.048)
    a.pad(K,(0,1.366,.051),(.84,.042,1.054),.043,1)
    for d in BOTH:
        x=d*.475
        a.pad('bay',(x,.28,-.016),(.026,.56,1.25),.012,0)
        a.line(K,.023,(x,.546,.554),(.405*d,1.35,.52),(.402*d,1.35,-.379),(x,.568,-.668),(x,.546,.554))
        a.rod('tangerine550',(d*.236,1.31,-.392),(d*.273,.85,-.568),.013)
        a.rod(K,(d*.425,.591,.532),(d*.197,1.32,.512),.023)
        a.pad(K,(x*.754,.207,-.133),(.191,.417,.406),.026,1)
        a.pad('bay',(x*.754,.418,-.144),(.183,.009,.335),.014,1)
        a.pin(K,.298*d,1.343,.044,.05,-.025,1)
        a.pin(A,.298*d,1.318,.044,.041,-.006,1)
        move(m,'Air vent '+str(d),(.298*d,1.281,.044))
        for n in range(4):a.pin(A,x*.754+.029*(n-1.5),.424,-.28,.006,.019,1)
    a.pin('red',-.284,.445,-.217,.013,.068,1)
    a.pin('red',-.284,.509,-.217,.021,.024,1)
    a.pad(K,(0,.514,-.642),(.954,.807,.177),.074)
    a.pad('bay',(0,.71,-.545),(.884,.354,.034),.055)
    a.pad(K,(0,.912,-.558),(.946,.032,.277),.015,1)
    for x in [-.364,-.278,.343]:
        for y in [.67,.764]:dial(a,x,y,-.523,.041)
    for i in range(12):
        a.box(O if i<2 else K,((i-5.5)*.043,.864,-.522),(.033,.019,.009))
    for kind,x,y,w,h in [('pfd',-.112,.736,.18,.135),('nav',.102,.737,.17,.134)]:
        a.pad(K,(x,y,-.516),(w+.029,h+.023,.028),.014)
        m['displays'].append(dict(kind=kind,centre=[x,y,-.501],w=w,h=h))
    a.pad(K,(.263,.649,-.485),(.113,.183,.074),.013)
    a.box('teal550',(.263,.691,-.446),(.091,.063,.006))
    for i in range(3):
        for j in range(2):
            a.pin(O if i==0 else A,.232+i*.031,.599+.031*j,-.447,.011,.016)
    for d in BOTH:
        move(m,'Master' if d<0 else 'Cabin light',(.385*d,.585,-.492))
        a.pad(K,(.385*d,.585,-.522),(.063,.064,.025),.009)
    add(m,a,'AT802 instrument shroud and reinforced cab')
    a=Parts()
    a.pad(K,(0,.182,.296),(.436,.355,.446),.057,1)
    a.pad('ocean550',(0,.38,.276),(.486,.111,.446),.054,1,.02)
    a.pad('ocean550',(0,.771,.47),(.491,.739,.149),.072,2,.027)
    a.pad(K,(0,1.18,.493),(.316,.214,.138),.063)
    for d in BOTH:
        a.line(K,.032,(d*.151,1.165,.472),(d*.14,1.058,.375),(d*.041,.49,.324))
        a.line(K,.028,(d*.219,.381,.206),(d*.043,.492,.32))
    a.pin(A,0,.484,.275,.047,.034)
    a.pin('red',0,.484,.267,.027,.012)
    add(m,a,'Cabin AT802 harness seat')
    # Seat the stick in its own floor socket. Keep both trigger supports
    # on the stick, with a moving orange paddle between them.
    a=Parts()
    a.pad(K,(0,.065,-.097),(.122,.132,.13),.027,1)
    for i in range(4):a.pin(K,0,.13+i*.008,-.097,.052-i*.006,.009,1)
    add(m,a,'Stick floor mount')
    a=Parts()
    for d in BOTH:
        a.rod(K,(d*.012,.645,-.1),(d*.023,.646,-.12),.006)
        a.rod(K,(d*.023,.646,-.12),(d*.023,.646,-.141),.004)
        a.pin(A,d*.02,.646,-.141,.005,d*.008,0)
    start=len(m['meshes'])
    add(m,a,'FRDS grip clevis')
    for e in m['meshes'][start:]:e['joint']='Left hand'
    b=Parts()
    b.pin(A,-.0195,.646,-.141,.004,.039,0)
    b.pad(O,(0,.619,-.142),(.032,.052,.011),.005)
    add(m,b,'FRDS stick trigger','fire_gate',(0,.646,-.141),-.21,X,parent='Left hand')
    treadles(m,0,'Captain')
    prop(m,-.324,.429,-.207)
    elevator_trim(m,-.249,.467,-.09)
    door(m,'Cockpit latch','crew_door',.407,.561,.163)
    for words,eye,to,fov in [
        ('駕駛艙|Cockpit|操縦室',(0,1.119,.213),(0,.651,-.348),82),
        ('飛行儀表|Flight instruments|計器',(-.104,.823,-.147),(-.176,.717,-.518),65),
        ('投放面板|Fire gate panel|投下パネル',(.14,.757,-.159),(.26,.643,-.474),48),
        ('動力與反槳|Power and beta|出力・逆ピッチ',(-.138,.83,.045),(-.35,.492,-.156),60),
        ('襟翼與艙門|Flap and door|フラップ・ドア',(.084,.805,.236),(.376,.537,-.064),74),
        ('投放扳機|Gate trigger|投下トリガー',(.162,.732,-.304),(0,.616,-.12),42),
        ('束帶座椅|Harness|座席',(0,1.108,-.236),(0,.636,.446),86),
        ('雙出風口|Twin vents|送風口',(0,.79,.225),(0,1.28,.044),81),
        ('操縱桿|Control stick|操縦桿',(.117,.909,.192),(0,.53,-.119),58),
        ('方向舵腳蹬|Rudder pedals|ペダル',(0,.34,-.162),(0,.151,-.479),65),
        ('升降舵配平|Elevator trim|昇降舵トリム',(-.123,.689,.154),(-.27,.467,0),52)]:
        view(m,words,eye,to,fov)
    m['focus550']=5


def utility(k,m):
    if k=='at802f':
        tanker(m)
        return
    ex=k=='c208b'
    m['cabinViews']=[5,6,7,8]
    m['labels']=[s.split('|') for s in [
        '駕駛艙|Cockpit|操縦室','左座|Pilot|左席','右座|Copilot|右席','動力控制|Power quadrant|出力操作',
        '儀表板|Panel|計器盤','客艙|Cabin|客室','向前看|Forward|前方','出風口|Vents|吹出口','側窗|Window|側窓',
        '左座腳蹬|Pilot pedals|左席ペダル','右座腳蹬|Copilot pedals|右席ペダル']]
    prop(m,0,.429,-.275)
    elevator_trim(m,-.104,.425,-.134)
    door(m,'Cockpit latch','crew_door',-.763,.613,.136)
    door(m,'Cabin latch','cabin_doors',.74,.633,3.586 if ex else 2.895)
    m['focus550']=len(m['views'])
    view(m,'槳距與俯仰配平|Prop and trim|プロペラとトリム',(-.214,.667,-.02),(-.039,.466,-.216),60)
    view(m,'左座艙門|Left door|左側ドア',(-.421,.91,-.111),(-.758,.623,.191),55)
    view(m,'登機門|Passenger door|乗降扉',(.14,.939,3.52 if ex else 2.87),(.742,.622,3.677 if ex else 2.966),51)
    a=Parts()
    # Two example equipment fits, keeping the common three-screen flight deck.
    for i in range(5 if ex else 3):
        u=-.084+.036*i
        a.pad(K,(u,.604,-.444),(.03,.029,.021),.006)
        a.pin(A if ex else O,u,.604,-.436,.008,.018)
    add(m,a,'Avionics '+('EX auxiliary switches' if ex else 'utility bus switches'))



def refit(k,m):
    if k in LIFTS: load_station(k,m)
    elif k in ('h225','bell412'): rescue(k,m)
    elif k in ('cabrig2','r22'): trainer(k,m)
    elif k in ('at802f','c208','c208b'): utility(k,m)
    else: return
    m['deck550']=True
