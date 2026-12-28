"""Regional Antonovs. Independent local coordinates in metres, nose -Z.

See models/blender/arc-regional.md for the photographed configurations.
"""
from math import sin, cos, tau, pi, radians
from typing import NamedTuple

from executive_interiors import Parts, PALETTE, arc
from rotor_interiors import shoulder_webbing

PALETTE.update(
    arGraphite=(.033,.044,.05), arGun=(.087,.099,.109), arSoot=(.009,.012,.015),
    arSpruce=(.036,.107,.086), arSea=(.166,.265,.224), arPatina=(.236,.345,.32),
    arAir=(.168,.335,.433), arGlacier=(.364,.513,.652), arLime=(.432,.529,.176),
    arMineral=(.145,.24,.283), arIvory=(.75,.729,.624), arMetal=(.334,.369,.389),
    arKhaki=(.265,.264,.134), arStone=(.328,.273,.211), arWeb=(.102,.084,.058),
    arOxide=(.475,.102,.051), arRuby=(.815,.022,.016), arGold=(.94,.515,.018),
    arAqua=(.33,.585,.655), arFog=(.606,.69,.741), arLinen=(.857,.866,.818),
    arSlate=(.064,.089,.116), arBark=(.192,.096,.044), arBerry=(.354,.047,.043),
    arMint=(.036,.387,.265), arMarine=(.043,.105,.206), arFern=(.124,.161,.074),
    arCocoa=(.241,.134,.083), arLilac=(.249,.224,.277), arSage=(.288,.342,.278))

X,Y,Z=(1,0,0),(0,1,0),(0,0,1)
LR=(-1,1)
DARK,FACE,RIM='arSoot','arGraphite','arMetal'
RED,GOLD,WHITE='arRuby','arGold','arLinen'
P=-.69                      # face of the instrument panel
A=3.0                       # passenger section, front bulkhead


class Cell(NamedTuple):
    deck: str
    suite: str
    engines: int
    w: float                # half cockpit beam
    h: float
    track: float            # half spacing at control wheels
    post: float
    rake: float
    hood: float
    depth: float            # cockpit rear partition
    panel: str
    lining: str
    chair: str
    beam: float             # cabin clear width
    height: float
    section: float          # station length of window module
    lights: int
    port: tuple             # width, height, corner, centre above floor
    seats: int


COLT=Cell('An-2','ASh-62IR',1,.849,1.69,.406,.366,.231,1.029,.724,
          'arGraphite','arIvory','arCocoa',1.65,1.85,.683,4,(.355,.355,.177,1.094),14)
UKRAINE=Cell('An-10','AI-20',4,1.479,2.057,.647,.58,.476,1.175,1.621,
             'arGraphite','arSage','arLilac',3.9,2.59,1.061,7,(.384,.384,.191,1.162),47)
BEE=Cell('An-14A','AI-14RF',2,.761,1.612,.362,.333,.377,.953,.574,
         'arPatina','arIvory','arBark',1.53,1.6,.85,3,(.429,.38,.094,1.044),8)
COKE=Cell('An-24','AI-24',2,1.239,1.861,.535,.501,.426,1.113,1.539,
          'arSpruce','arSea','arSlate',2.76,1.91,.903,11,(.303,.303,.15,1.045),52)
CASH=Cell('An-28','TVD-10B',2,.901,1.704,.419,.338,.379,1.041,.677,
          'arGlacier','arFog','arMineral',1.74,1.6,.919,5,(.462,.392,.071,.927),19)
STRETCH=Cell('An-38-100','TPE331-14GR',2,.922,1.744,.426,.376,.397,1.055,.715,
             'arMineral','arIvory','arMarine',1.74,1.70,.873,7,(.437,.372,.087,.958),28)
CENTURY=Cell('An-140-100','TV3-117VMA-SBM1',2,1.161,1.835,.508,.46,.505,1.109,.881,
             'arAir','arFog','arMarine',2.6,1.9,.802,13,(.298,.396,.112,1.057),54)
CELLS=dict(an2=COLT,an10=UKRAINE,an14=BEE,an24=COKE,an28=CASH,an38=STRETCH,an140=CENTURY)


def seq(a,b,n):
    return [a+(b-a)*i/n for i in range(n+1)]


def ring(k,m,x,y,z,r,b,t,n=24):
    # Annular bezel with bevelled inner and outer edges.
    profile=[(r-b,0),(r,0),(r,t*.62),(r-b*.24,t),(r-b*.78,t),(r-b,t*.63)]
    for i in range(4):
        k.loft(m,[[(x+h*cos(a),y+h*sin(a),z+v) for h,v in profile]
                  for a in seq(i*pi/2,(i+1)*pi/2,n//4)])


def ball(k,m,x,y,z,r):
    k.loft(m,[[(x+r*cos(t)*cos(a),y+r*sin(t),z+r*cos(t)*sin(a))
              for a in seq(0,tau,12)[:-1]] for t in seq(-1.43,1.43,8)])


def dial(o,k,x,y,r,kind=None,glass=DARK,z=P):
    if r>.041:
        k.pad(FACE,(x,y,z+.004),(r*2.056,r*2.056,.011),.012)
        for s in LR:
            for t in LR:
                k.pin(RIM,x+s*r*.828,y+t*r*.828,z+.009,.0022,.002)
    k.pin('arGun',x,y,z,r,.014,2)
    k.rod(glass,(x,y,z+.014),(x,y,z+.017),r*.895,28)
    if kind:
        # The site's disk is painted in an otherwise transparent square.
        ring(k,'arGun',x,y,z+.012,r,r*.091,.008,32)
        o.displays.append(dict(kind=kind,centre=[x,y,z+.0204],w=r*1.8,h=r*1.8))
        return
    count=18 if r>.037 else 11
    for i,t in enumerate(seq(-2.48,2.48,count)):
        a=.61 if i%3==0 else .716
        k.rod(RED if i==count-1 else WHITE,(x+a*r*sin(t),y+a*r*cos(t),z+.018),
              (x+.81*r*sin(t),y+.81*r*cos(t),z+.018),r*.024,5)
    angle=2.01*sin(13*x+41*y+z)
    k.rod('ivory',(x,y,z+.019),(x+.66*r*sin(angle),y+.66*r*cos(angle),z+.019),r*.036,6)
    k.pin(RIM,x,y,z+.017,r*.104,.004)
    k.box('arMetal',(x,y-r*.396,z+.0178),(.439*r,.064*r,.001))


def row(k,x,y,n,dx=.026,z=P,style='lever'):
    # Centred rack of annunciators, breakers or individual toggle switches.
    k.box('arGun',(x,y,z+.004),(n*dx,.028,.008))
    for i in range(n):
        a=x+(i-(n-1)/2)*dx
        if style=='light':
            k.box(('arOxide','arLime','arStone','arStone')[i%4],(a,y,z+.011),(dx*.864,.018,.006))
            k.box('arIvory',(a,y,z+.015),(dx*.45,.002,.001))
        elif style=='knob':
            k.pin(DARK,a,y,z+.007,.009,.018)
            k.box(WHITE,(a,y+.004,z+.026),(.002,.007,.002))
        else:
            k.pin(RIM,a,y,z+.007,.007,.005)
            k.rod('chrome',(a,y,z+.012),(a,y+.007,z+.029),.0026,6)
            k.pin(RED if i==0 else DARK,a,y+.007,z+.026,.004,.008)


def radio(k,x,y,w,z=P):
    k.pad(FACE,(x,y,z+.012),(w,.057,.026),.007)
    k.box(DARK,(x,y,z+.026),(w-.067,.032,.003))
    for i in range(6):
        a=x+(i-2.5)*(w-.091)/6
        for dy in (-.008,0,.008):
            k.box('arGold',(a,y+dy,z+.028),(.007,.0016,.001))
        k.box('arGold',(a+.004,y,z+.028),(.0015,.017,.001))
    for s in LR:
        k.pin('arGun',x+s*(w*.5-.017),y,z+.025,.011,.022)
        k.pin('alloy',x+s*(w*.5-.017),y,z+.047,.008,.002)


def instruments(o,c):
    k=Parts()
    # Each instrument table is laid out independently. Locations below
    # use panel coordinates, not the outside model's normalised axes.
    if c is COLT:
        shape=[(0,1.029),(.231,1.014),(.418,.975),(.616,.906),(.749,.776)]
    elif c is UKRAINE:
        shape=[(0,1.175),(.367,1.166),(.544,1.104),(.866,1.089),(1.118,.995)]
    elif c is BEE:
        shape=[(0,.953),(.219,.953),(.248,.913),(.459,.906),(.575,.868),(.685,.749)]
    elif c is COKE:
        shape=[(0,1.113),(.282,1.104),(.541,1.073),(.798,1.019),(.998,.859)]
    elif c is CASH:
        shape=[(0,1.041),(.334,1.041),(.548,1.002),(.688,.931),(.782,.832)]
    elif c is STRETCH:
        shape=[(0,1.055),(.421,1.055),(.572,1.027),(.729,.905),(.782,.836)]
    else:
        shape=[(0,1.109),(.633,1.109),(.819,1.066),(.988,.927)]
    contour=[(-x,y) for x,y in shape[:0:-1]]+shape
    base=.491 if c in (BEE,COLT,CASH,STRETCH) else .534
    k.loft(c.panel,[[(x,y,z) for y,z in [(base,P),(h,P),(h,-.998),(base,-.998)]] for x,h in contour])
    k.loft(FACE,[[(x,h+y,z) for y,z in [(-.004,-1.054),(-.004,-.628),(.007,-.618),
               (.023,-.622),(.032,-.634),(.032,-1.054)]] for x,h in contour])
    def gauges(x,y,items,r=.043,dx=.104,dy=.101):
        for i,line in enumerate(items):
            for j,t in enumerate(line):
                if t==' ':continue
                kind={'A':'attitude','H':'hsi','1':'engine1','2':'engine2','3':'engine3','4':'engine4'}.get(t)
                dial(o,k,x+dx*j,y-dy*i,r if t!='s' else r*.707,kind,'arLime' if t=='g' else DARK)
    if c is COLT:
        gauges(-.598,.836,['oAo','oHo','soo'],.049,.117,.115)
        gauges(.292,.862,['oo ','oAo','oHo'],.046,.111,.113)
        gauges(-.048,.788,['1oo','oos'],.043,.102,.104)
        for j in range(4):
            row(k,-.109,.973-.049*j,7,.027,style='lever' if j<3 else 'light')
        for j in range(3):
            row(k,.133,.956-.046*j,5,.036,style='knob')
        row(k,-.201,.579,5,.029)
        radio(k,.386,.567,.222)
        dial(o,k,-.188,.706,.042)
        k.pin('arIvory',-.688,.733,P,.023,.043)
    elif c is UKRAINE:
        # Four AI-20 sets across the centre stack, the navigator's access
        # passage runs underneath. Separate outer flight panels.
        for s in LR:
            k.pad('arGun',(s*.768,.803,P+.003),(.626,.529,.012),.026)
            gauges(s*.779-.19,1.004,['oAo ','oHoo','osso','ooss'],.049,.121,.119)
            row(k,s*.757,.567,12,.033)
            for y in (.657,.752,.847,.942):
                k.pin(DARK,s*1.054,y,P+.009,.022,.022)
                k.pin('ivory',s*1.054,y,P+.03,.01,.003)
        gauges(-.192,1.096,['oooo','ssso','1234','oooo','soos'],.053,.128,.124)
        for x in (-.338,.337):
            for j in range(4):
                row(k,x,1.046-j*.051,5,.029,style='light' if j%2 else 'lever')
            gauges(x-.046,.82,['ss','ss','ss'],.042,.093,.09)
        k.pad('arGun',(0,.469,P-.026),(.833,.168,.067),.017)
        for i in range(7):
            dial(o,k,(i-3)*.109,.475,.043,None,DARK,P+.01)
    elif c is BEE:
        gauges(-.586,.799,['oAo','oH '],.044,.111,.114)
        gauges(-.223,.812,['o12o','oooo'],.042,.098,.102)
        gauges(-.038,.614,['oss'],.037,.082)
        row(k,-.108,.539,9,.028)
        row(k,-.031,.899,6,.033,style='light')
        for x in (-.067,.041):
            k.pin(RED,x,.901,P+.02,.015,.021)
        k.pad('arGun',(.303,.8,P+.012),(.134,.164,.024),.014)
        dial(o,k,.298,.812,.037,None,DARK,P+.025)
        radio(k,.321,.651,.181)
        row(k,.315,.575,6,.029,style='knob')
        k.pad(FACE,(.536,.693,P+.046),(.175,.181,.094),.022)
        dial(o,k,.536,.697,.06,None,'arKhaki',P+.096)
        k.pad(c.panel,(.494,.334,-.757),(.425,.347,.049),.024)
        for x in (.39,.59):
            for s in LR:
                k.rod('arSea',(x-.079,.334+s*.094,-.728),(x+.079,.334-s*.094,-.728),.008)
        k.pad(c.panel,(.342,.992,-.738),(.123,.119,.072),.014)
        dial(o,k,.342,.993,.047,None,DARK,-.701)
    elif c is COKE:
        for s in LR:
            x=s*.568
            gauges(x-.203,.949,['oAo ','oHoo','osoo'],.051,.134,.129)
            row(k,x,.603,8,.034)
            row(k,x,.646,8,.034,style='light')
            k.pin('arFog',s*.896,.774,P,.026,.037)
            k.pin(DARK,s*.896,.774,P+.036,.018,.016)
            radio(k,s*.366,1.165,.225,-.823)
            k.box('arGun',(s*.366,1.145,-.837),(.237,.082,.029))
        gauges(-.06,1.01,['12','gg','oo','so'],.046,.12,.106)
        row(k,-.037,.595,12,.033)
        for x in (-.195,.195):
            gauges(x,.984,['s','s','s','s'],.038,.1,.095)
        k.pad('arSea',(0,1.227,-.784),(.257,.196,.162),.021)
        o.display(k,'nav',0,1.223,-.686,.188,.132)
    elif c is CASH:
        for s in LR:
            x=s*.455
            k.pad('arFog',(x,.754,P+.004),(.437,.373,.011),.025)
            gauges(x-.121,.876,['oAo','oHo','sos'],.045,.117,.112)
            row(k,x,.555,8,.03)
            for y in (.763,.674,.584):
                dial(o,k,s*.698,y,.033)
        gauges(-.157,.922,['o12o','oooo','osso'],.041,.105,.098)
        row(k,0,.983,8,.037,style='light')
        row(k,.003,.606,10,.031)
        radio(k,-.2,1.088,.172,-.764)
        k.pad('arGun',(0,1.109,-.802),(.25,.109,.084),.012)
        k.pin('arGun',0,1.171,-.726,.04,.062,1)
        k.pin('arIvory',0,1.214,-.724,.011,.033)
    elif c is STRETCH:
        for s in LR:
            x=s*.467
            gauges(x-.118,.859,['oAo',' Ho','sos'],.05,.122,.122)
            gauges(s*.286,.847,['o','o','g'],.04,.1,.11)
            row(k,x,.965,6,.036,style='light')
            row(k,x,.539,7,.029)
            k.pin(DARK,s*.69,.741,P,.028,.027)
            radio(k,s*.159,1.128,.191,-.756)
        for x in (-.212,.21):
            for y in (1.011,.97):
                k.box(RED,(x,y,P+.009),(.039,.031,.02))
        gauges(-.178,.892,['12','oo','oo','oo'],.039,.089,.093)
        o.display(k,'nav',.099,.817,P+.032,.164,.132)
        o.display(k,'keys',.099,.651,P+.031,.16,.086)
        k.pad(FACE,(0,1.126,-.791),(.54,.105,.079),.014)
        row(k,0,1.128,3,.029,-.747,'knob')
    else:
        for s in LR:
            x=s*.529
            gauges(x-.18,.923,['oAso','oHoo','ooss'],.05,.121,.122)
            row(k,x,1.041,9,.043,style='light')
            row(k,x,.598,9,.033)
            k.box('arGun',(s*.846,.779,P+.006),(.118,.252,.016))
            gauges(s*.846,.858,['o','o'],.04,.09,.099)
            for y in (.8,.978):
                k.pin(RIM,s*.733,y,P,.013,.023)
        gauges(-.062,1.016,['12','gg','gg','gg'],.045,.123,.106)
        for x in (-.18,.18):
            for y in seq(.68,.997,5):
                k.box('arStone',(x,y,P+.009),(.043,.032,.018))
        for x in (-.074,.074):
            k.pad(FACE,(x,.598,P+.014),(.111,.071,.032),.014)
        k.pad(FACE,(0,1.179,-.763),(.561,.106,.132),.014)
        radio(k,0,1.181,.248,-.697)
        row(k,-.194,1.18,4,.026,-.696,'knob')
        k.pad(WHITE,(.193,1.175,-.694),(.112,.055,.008),.007)
    o.save(k,'Flight instruments')


def wheel(o,c,side):
    k=Parts()
    floor=Parts()
    x=side*c.track
    # Half-rims run from the boss to each horn. The projecting hand grips,
    # button blocks and braking levers are in the wheel's moving frame.
    height,reach,arm,grip,mat,outline={
      COLT:(.72,-.351,42,.062,'arFog',[(0,0),(.061,-.022),(.147,-.044),(.178,-.028),(.189,.034),(.184,.094)]),
      UKRAINE:(.807,-.339,49,.081,'arIvory',[(0,0),(.036,-.049),(.11,-.086),(.174,-.069),(.209,-.019),(.212,.067),(.188,.128)]),
      BEE:(.692,-.374,43,.071,'arGun',[(0,0),(.056,-.019),(.135,-.031),(.162,-.021),(.167,.074),(.157,.119)]),
      COKE:(.776,-.338,44,.076,'arGraphite',[(0,0),(.046,-.006),(.144,-.051),(.181,-.044),(.191,-.026),(.19,.037),(.188,.103)]),
      CASH:(.724,-.349,41,.064,'arLinen',[(0,0),(.019,-.052),(.047,-.069),(.151,-.064),(.181,-.041),(.187,.015),(.188,.101)]),
      STRETCH:(.755,-.365,38,.072,'arFog',[(0,0),(.041,-.043),(.123,-.065),(.154,-.054),(.17,-.023),(.174,.088)]),
      CENTURY:(.802,-.325,47,.067,'arMetal',[(0,0),(.048,-.069),(.117,-.074),(.162,-.051),(.178,-.016),(.18,.092)])}[c]
    y,z=height,reach
    for sign in LR:
        path=[(x+sign*u,y+h,z+(.016 if h>.02 else 0)) for u,h in outline]
        k.line(mat,.016,*path)
        for a,b,d in path[1:-1]:
            ball(k,mat,a,b,d,.016)
        u,v,_=path[-1]
        k.rod('arIvory' if c is COLT else mat,path[-2],path[-1],.022,14)
        if c in (STRETCH,CENTURY,CASH):
            k.pad(mat,(u-sign*.01,v,z+.016),(.064,.046,.076),.018)
            k.pin(DARK,u-sign*.021,v,z+.05,.012,.016)
            k.pin(RED if sign<0 else RIM,u-sign*.021,v,z+.065,.007,.004)
        elif c is BEE:
            for j in range(6):
                k.pin('arGraphite',u+sign*.006,v-.055+j*.01,z+.017,.023,.005,1)
        elif c is COKE:
            k.pin(RED,u-sign*.02,v-.047,z+.008,.013,.024,0)
            k.pin(RIM,u,v,z+.016,.021,.008,1)
        if c is CENTURY and sign<0:
            k.box(RIM,(x,y+.026,z+.037),(.142,.015,.013))
            k.box(WHITE,(x,y-.012,z+.046),(.142,.094,.005))
    if c is COLT:
        k.line(RED,.009,(x+.087,y-.027,z+.03),(x+.13,y-.116,z+.044),(x+.149,y-.19,z+.041))
        k.pin('arRuby',x+.065,y-.013,z+.032,.018,.045,0)
    if c is COKE:
        for d in LR:
            k.pad('arFog',(x+d*.045,y-.113,z+.014),(.071,.084,.022),.021)
            for dx in (-.017,0,.017):
                k.box('arMetal',(x+d*.045+dx,y-.11,z+.028),(.002,.061,.006))
            k.rod('alloy',(x,y,z),(x+d*.042,y-.086,z+.015),.009)
    if c is CASH:
        k.rod('arGun',(x,y-.081,z),(x,y+.027,z),.028,12)
    k.pin(mat,x,y,z-.04,.047 if c is not STRETCH else .055,.076)
    k.pin('arGun',x,y,z+.035,.029,.007)
    if c is not CENTURY:
        k.pin('arIvory' if c is BEE else RIM,x,y,z+.041,.018,.004)
    if c in (BEE,STRETCH):
        # Photograph shows a shaft projecting directly out of the panel.
        k.pin('arMetal',x,y,z-.209,.023,.175)
        ring(floor,c.panel,x,y,P+.015,.044,.014,z-grip-.052-(P+.015))
    else:
        k.pin('alloy',x,y,z-.216,.024,.187)
        col=RIM if c is CENTURY else 'arFog' if c is CASH else 'arSage' if c is UKRAINE else mat
        floor.rod(col,(x,.087,z-.053),(x,y-.045,z-.171),.039,14)
        ring(floor,col,x,y,z-.208,.045,.014,.208-grip-.052)
        floor.pad('arGun',(x,.051,z-.061),(.152,.099,.184),.036,1)
        for p,r in ((.108,.055),(.139,.047),(.212,.042)):
            floor.pin('rubber',x,p,z-.053-.118*(p-.087)/(y-.132),r,.021,1)
    hand='L' if side<0 else 'R'
    o.save(floor,'Column '+hand)
    o.joint(k,'Wheel '+hand,'ailerons',(x,y,z),Z,radians(-arm),(0,0,grip))


def pedals(o,c,side):
    k=Parts()
    x=c.track*side
    spacing,width,y,z,travel={
        COLT:(.11,.13,.153,-.889, .071),UKRAINE:(.135,.166,.201,-.967,.092),
        BEE:(.097,.121,.114,-.872,.061),COKE:(.127,.143,.185,-.932,.087),
        CASH:(.113,.14,.143,-.908,.074),STRETCH:(.107,.13,.159,-.923,.082),
        CENTURY:(.123,.151,.19,-.953,.079)}[c]
    for d in LR:
        a=x+d*spacing
        name=('Left' if side<0 else 'Right')+(' inner' if side!=d else ' outer')
        p=Parts()
        if c is BEE:
            p.pin('arGun',a-width/2,y,z,.022,width,0)
            for u in seq(-.05,.05,12):
                p.pin('rubber',a+u,y,z,.024,.004,0)
            p.line('arSage',.011,(a-d*.064,y,z),(a-d*.064,.244,z-.073),(a-d*.039,.329,z-.089))
            # A short return carries the toe tube to the inboard crank.
            p.rod('arSage',(a-d*.064,.244,z-.073),(a-d*.037,y+.134,z-.06),.011)
            p.pin('arMetal',a-.041,y+.134,z-.06,.013,.082,0)
        elif c in (COLT,CASH):
            p.pin(RIM,a-width/2,y,z,.021,width,0)
            p.pad('arMetal',(a,y+.042,z-.02),(width,.117,.026),.016)
            for u in seq(-.042,.042,4 if c is COLT else 7):
                p.box(DARK,(a+u,y+.047,z-.004),(.006,.083,.007))
            if c is COLT:
                p.rod('arGun',(a+d*.053,y,z),(a+d*.04,.339,z-.068),.013)
            else:
                p.box('arFog',(a,.273,z-.059),(.034,.168,.033))
        elif c is UKRAINE:
            for u in LR:
                p.rod('arSage',(a+u*.072,y-.061,z+.026),(a+u*.072,y+.096,z-.054),.013)
                p.box('arSage',(a+u*.071,.114,z-.051),(.021,.133,.041))
            p.pin('arMetal',a-.079,y+.084,z-.046,.023,.158,0)
            p.pad('arGraphite',(a,y-.039,z+.017),(width-.027,.069,.022),.01)
        elif c is COKE:
            p.pin('arSea',a-width/2,y+.106,z-.019,.019,width,0)
            for u in LR:
                p.box('arSea',(a+u*.058,y,z),(.022,.215,.032))
            p.pin('rubber',a-.069,y-.073,z+.01,.027,.138,0)
        else:
            mat='arMetal' if c is CENTURY else 'arMineral'
            p.pad(mat,(a,y,z),(width,.161,.025),.017)
            p.pad('arGun',(a,y+.019,z+.012),(width-.027,.093,.017),.012)
            p.box(mat,(a,y-.075,z+.018),(width,.021,.042))
            for v in seq(.004,.049,3):
                if c is CENTURY:
                    p.box('alloy',(a,y+v,z+.021),(width-.04,.004,.003))
                else:
                    for u in (-.032,0,.032):
                        p.pin(DARK,a+u,y+v,z+.021,.005,.004)
            p.rod(mat,(a,y+.051,z-.021),(a,.364,z-.051),.016)
        k.pad('rubber',(a,.014,z+.102),(width+.021,.019,.33),.026,1)
        o.joint(p,name+' pedal','rudder',(a,y,z),X,d*.074,(0,0,-d*travel))
    o.save(k,'Heel plates '+('L' if side<0 else 'R'))


def wheel_trim(o,x,y,z,r,sign):
    # Flat handwheel transverse to the motion quadrant.
    m=Parts()
    for j in range(4):
        m.loft('arGun',[[ (x+dx,y+v*cos(t),z+v*sin(t))
               for dx,v in ((-.01,r-.011),(-.01,r),(.01,r),(.01,r-.011))]
               for t in seq(j*pi/2,(j+1)*pi/2,10)])
    for t in seq(0,tau,20)[:-1]:
        m.pin('arMetal',x-.011,y+r*cos(t),z+r*sin(t),.005,.022,0)
    for t in seq(0,tau,4)[:-1]:
        m.rod('alloy',(x,y,z),(x,y+r*cos(t),z+r*sin(t)),.005)
    m.pin('arGun',x-.014,y,z,.016,.028,0)
    m.pin(WHITE,x-.012,y+r-.009,z,.008,.024,0)
    o.joint(m,'Trim '+('L' if sign<0 else 'R'),'trim',(x,y,z),X,1.15)


def engine_controls(o,c):
    p=Parts()
    if c is UKRAINE:
        # Both pilots have their own bank of four power levers on the
        # outboard side, leaving room to enter the navigator's station.
        for side in LR:
            q=Parts()
            x=side*1.092
            p.pad('arGun',(x,.274,-.157),(.301,.548,1.082),.041,1)
            p.pad('arLilac',(x,.601,.102),(.231,.088,.431),.04,1)
            p.pad('arSage',(x,.546,-.332),(.247,.025,.362),.016,1)
            for j in range(4):
                a=x+(j-1.5)*.054
                p.box(DARK,(a,.56,-.352),(.017,.004,.261))
                q.rod('arSage',(a,.574,-.316),(a,.741,-.257),.01)
                q.pin('arIvory',a-.023,.741,-.257,.024,.046,0)
                q.pin('arMetal',a+.017,.741,-.257,.0244,.004,0)
                q.pin('arGun',a+.023,.741,-.257,.008,.002,0)
                q.pin('arGun',a-.015,.741,-.257,.0247,.003,0)
                for z in seq(-.461,-.248,7):
                    p.box('ivory',(a+.015,.561,z),(.008,.003,.002))
            o.joint(q,'Four throttles '+('L' if side<0 else 'R'),'power',(x,.574,-.316),X,-.697)
            wheel_trim(o,side*.918,.501,-.509,.087,side)
            p.pad(FACE,(side*1.269,.738,-.378),(.108,.194,.397),.021,0)
            for z in seq(-.54,-.23,5):
                p.pin(DARK,side*1.204,.739,z,.023,side*.03,0)
        p.box('arSage',(-.372,.36,-.62),(.108,.142,.102))
        p.pin(RED,-.372,.38,-.569,.053,.019)
        for t in seq(0,tau,7)[:-1]:
            p.pin(RED,-.372+.049*cos(t),.38+.049*sin(t),-.57,.013,.025)
        flap(o,p,c,.368,.421,-.56)
        gear(o,p,.478,.485)
    else:
        w,y,z,lever,rock={
           COLT:(.177,.511,-.362,.157,-.85),BEE:(.122,.385,-.54,.115,-.662),
           COKE:(.203,.477,-.391,.164,-.711),CASH:(.155,.452,-.44,.164,-.777),
           STRETCH:(.172,.464,-.422,.161,-.728),CENTURY:(.221,.484,-.356,.146,-.636)}[c]
        after=.34 if c in (CENTURY,COKE) else -.325 if c is BEE else .116
        p.loft(c.panel,[[ (dx,b,dz+(after-.729)/2) for dx,dz in arc(w*2,after+.729,.029,4)]
                         for b in (.019,y-.026,y)])
        p.pad('arGun',(0,y+.006,z),(w*1.84,.012,.253 if c is not BEE else .184),.017,1)
        q=Parts()
        if c is COLT:
            # A single throttle with a cross-grip, green propeller ball
            # and a red mixture knob alongside, not a turboprop quadrant.
            for a in (-.094,.017,.104):
                p.box(DARK,(a,y+.013,z),(.017,.004,.209))
            q.rod('arMetal',(-.094,y+.024,z+.026),(-.094,y+.178,z+.069),.011)
            for i in range(7):
                q.pin('arStone',-.128+i*.01,y+.181,z+.069,.0226,.002,0)
            q.pin('arIvory',-.148,y+.181,z+.069,.022,.106,0)
            for a in (-.142,-.052):
                q.pin(RIM,a,y+.181,z+.069,.023,.005,0)
            p.rod('alloy',(.104,y+.017,z),(.104,y+.086,z-.029),.008)
            ball(p,RED,.104,y+.086,z-.029,.022)
            prop=Parts()
            prop.rod('chrome',(.017,y+.024,z+.017),(.017,y+.132,z+.057),.007)
            ball(prop,'arLime',.017,y+.135,z+.057,.024)
            o.joint(prop,'Propeller control','pitch',(.017,y-.033,z),X,-.603)
            p.pin(DARK,-.13,y+.026,-.134,.019,.08,0)
            p.rod(RIM,(-.081,y,-.142),(-.081,y+.025,-.134),.011)
        else:
            step=.024 if c is BEE else .031 if c is CENTURY else .036
            for s in LR:
                a=s*step+(-.043 if c is BEE else 0)
                b=z+.047 if c is not BEE else z+.032
                p.box(DARK,(a,y+.013,z),(.016,.004,.157 if c is BEE else .216))
                q.loft('arMetal',[[ (a+u,yy,zz+v) for u,v in arc(.009,.016,.003,3)]
                            for yy,zz in [(y+.023,z+.013),(y+lever*.57,b-.019),(y+lever,b)]])
                for d in LR:
                    face={BEE:.018,COKE:.027,CASH:.025,STRETCH:.028,CENTURY:.0235}[c]
                    q.pin('arMetal',a+d*face,y+lever,b,.008,d*.002,0)
                    q.pin('arSlate',a+d*(face+.002),y+lever,b,.003,d*.001,0)
                if c is BEE:
                    q.pin('arIvory',a-.018,y+lever,b,.017,.036,0)
                    q.pin(FACE,a-.019,y+lever,b,.006,.038,0)
                elif c is COKE:
                    q.pin('arGun',a-.027,y+lever,b,.027,.054,0)
                    q.pin('arIvory',a-.021,y+lever,b,.0276,.006,0)
                    q.box(RED,(a,y+lever-.036,b+.014),(.023,.018,.029))
                elif c is CASH:
                    q.pad(GOLD,(a,y+lever,b),(.05,.047,.064),.015,0)
                    q.box(FACE,(a,y+lever,b+.032),(.029,.012,.004))
                    q.rod('arFog',(a,y+lever-.042,b),(a,y+lever-.042,b-.041),.009)
                elif c is STRETCH:
                    q.pin(GOLD,a-.028,y+lever,b,.026,.056,0)
                    for j in range(3):
                        q.pin('arOxide',a-.014+j*.012,y+lever,b,.027,.004,0)
                else:
                    q.pad(GOLD,(a,y+lever,b),(.047,.044,.053),.016)
                    q.rod('chrome',(a,y+lever-.01,b-.012),(a,y+lever+.049,b-.027),.006)
                    q.pin(GOLD,a-.018,y+lever+.05,b-.027,.011,.036,0)
                if c in (CASH,STRETCH):
                    p.rod(RIM,(s*.11,y+.003,z-.054),(s*.122,y+.171,z-.073),.009)
                    p.pin(RED,s*.122-.022,y+.168,z-.073,.021,.044,0)
                elif c is BEE:
                    p.box('arIvory',(.064,y+.025,z+.046*s),(.038,.034,.05))
            if c in (COKE,CENTURY):
                wheel_trim(o,-w-.022,y-.013,-.158,.084,-1)
                gear(o,p,.278 if c is CENTURY else .251,.482)
        o.joint(q,'Power levers','power',(0,y+.026,z+.013),X,rock)
        if c is BEE:
            p.pin('arGun',0,.291,-.333,.049,.021)
            ring(p,RIM,0,.291,-.313,.048,.006,.011)
            flap(o,p,c,.129,.43)
        else:
            for j in range(4 if c in (COKE,CENTURY) else 2):
                b=z+.171+.086*j
                for sign in LR:
                    a=sign*(w*.52)
                    p.pad(FACE,(a,y+.006,b),(w*.76,.014,.068),.009,1)
                    for u in LR:
                        p.pin('arGun',a+u*w*.223,y+.013,b,.015,.021,1)
                        p.box('ivory',(a+u*w*.223,y+.035,b),(.002,.002,.016))
                    for i in (-1,0,1):
                        p.box(('arLime' if i else 'arOxide'),(a,y+.015,b+i*.014),(.019,.003,.008))
            if c is CENTURY:
                p.box('arGun',(0,.489,.201),(.17,.019,.198))
                for x in seq(-.059,.059,4):
                    for b in seq(.154,.267,4):
                        p.box(RIM,(x,.503,b),(.019,.011,.017))
                p.box(RED,(-.137,.506,-.351),(.057,.036,.054))
            flap(o,p,c,w-.036 if c is not COLT else .117,y+.014,z+.19,top=True)
    o.save(p,'Pedestal')


def flap(o,k,c,x,y,z=P,top=False):
    m=Parts()
    if top:
        # Dedicated aft gate. Keep it clear of the two radio boxes.
        z={COLT:.029,CASH:-.046,STRETCH:-.044,COKE:.187,CENTURY:-.337}[c]
        k.pin('alloy',x,y-.015,z,.015,.021,1)
        h=.077 if c is CENTURY else .058 if c is COKE else .043
        m.rod('chrome',(x,y+.009,z),(x,y+h,z+.018),.005)
        if c is COLT:
            ball(m,DARK,x,y+h,z+.018,.014)
        elif c is CASH:
            m.pin('arFog',x-.019,y+h,z+.018,.009,.038,0)
        elif c is STRETCH:
            m.pad('arIvory',(x,y+h,z+.018),(.039,.014,.026),.006)
        else:
            m.pad(WHITE,(x,y+h,z+.018),(.056,.024,.036),.01)
        o.joint(m,'Flap gate','flaps',(x,y+.007,z),X,-.61)
    else:
        k.box(c.panel,(x,y,z-.037),(.061,.081,.076))
        k.pin('alloy',x,y,z,.015,.009)
        m.rod('chrome',(x,y,z+.013),(x,y+.012,z+.047),.005)
        if c is UKRAINE:
            m.pin('arGun',x-.026,y+.012,z+.047,.014,.052,0)
        else:
            m.box('arIvory',(x,y+.012,z+.047),(.019,.017,.022))
        o.joint(m,'Flap toggle','flaps',(x,y,z+.011),X,.702)


def gear(o,k,x,y):
    k.pad('arGun',(x,y,P-.014),(.076,.119,.042),.012)
    for d in (-.016,.016):
        k.pin('green',x+d,y+.035,P+.007,.008,.005)
    m=Parts()
    m.rod('chrome',(x,y,P+.014),(x,y-.034,P+.084),.007)
    m.pin(DARK,x-.014,y-.034,P+.084,.021,.028,0)
    m.pin('ivory',x-.015,y-.034,P+.084,.011,.03,0)
    o.joint(m,'Undercarriage selector','gear',(x,y,P+.013),X,-.967)


def overhead(o,c):
    k=Parts()
    h=c.h-.076
    w={COLT:.179,BEE:.114,UKRAINE:.419,COKE:.348,CASH:.261,STRETCH:.321,CENTURY:.381}[c]
    rows={COLT:2,BEE:1,UKRAINE:5,COKE:4,CASH:3,STRETCH:4,CENTURY:5}[c]
    n=int(w/.043)
    front=-.514
    k.pad(c.panel,(0,h+.036,front+.259),(2*w,.087,.57),.026,1)
    for j in range(rows):
        z=front+j*.079
        for s in LR:
            k.pad(FACE,(s*w*.504,h-.01,z),(w-.016,.016,.061),.007,1)
            for i in range(n):
                x=s*(.032+i*(w-.067)/max(1,n-1))
                k.pin('alloy',x,h-.018,z,.01,-.006,1)
                k.rod('chrome',(x,h-.025,z),(x,h-.047,z+.009),.0035,6)
                k.pin(RED if i==0 and j%2 else DARK,x,h-.046,z+.01,.006,-.015,1)
                k.box('arIvory',(x,h-.019,z-.018),(.022,.003,.005))
    for s,ch in zip(LR,('display','light')):
        x=s*.058
        z=-.087
        k.pad('arGun',(x,h-.01,z),(.083,.023,.083),.012,1)
        k.pin('chrome',x,h-.02,z,.019,-.009,1)
        m=Parts()
        m.rod('chrome',(x,h-.035,z),(x,h-.076,z+.014),.006)
        m.pad(RED if s<0 else WHITE,(x,h-.083,z+.017),(.034,.021,.023),.009)
        o.joint(m,'Bus '+ch,ch,(x,h-.034,z),X,.66)
        if w>.15:
            k.pin('arGun',s*(w-.041),h-.007,-.079,.031,-.026,1)
            k.pin('lamp',s*(w-.041),h-.033,-.079,.021,-.009,1)
    o.save(k,'Avionics ceiling')


def back(k,m,x,z,profile):
    k.loft(m,[[(x+u,h,z+rise+dz) for u,dz in arc(w,d,min(d*.44,.042),4)]
              for h,w,d,rise in profile])


def crewchair(k,c,x,z,base=0):
    w=min(.48,c.track*1.077)
    y=.41+base
    for s in LR:
        k.box('alloy',(x+s*w*.322,base+.031,z),(.044,.055,.601))
        k.box('arGun',(x+s*w*.32,base+.181,z),(.038,.289,.348))
        k.box('arSage',(x+s*w*.46,y+.058,z+.133),(.021,.253,.031))
        k.pad(c.chair,(x+s*w*.461,y+.181,z+.043),(.051,.048,.264),.021,1)
    k.pad(RIM,(x,y-.082,z),(w,.058,.43),.035,1)
    k.pad(c.chair,(x,y-.002,z-.012),(w,.124,.464),.06,1,.031)
    tall=c in (STRETCH,CASH,CENTURY)
    top=y+(.672 if tall else .542)
    back(k,c.chair,x,z+.187,[(y-.037,w*.96,.076,0),(y+.131,w,.116,.014),
              (top-.107,w*.898,.111,.082),(top-.027,w*.831,.091,.088),(top,w*.682,.056,.092)])
    if tall:
        k.pad('arFog' if c is CENTURY else c.chair,(x,top+.048,z+.28),(.282,.158,.116),.05)
    for s in LR:
        a=x+s*.093
        shoulder_webbing(k,'arWeb' if c is not CENTURY else 'arSlate',
            [(x+s*.022,y+.077,z-.05),(x+s*.077,y+.117,z+.096),
             (a,top-.088,z+.194),(a,top+.025,z+.214),(a,top+.024,z+.322),
             (a,top-.163,z+.341)],.044,.004)
        k.pad(RIM,(a,top-.14,z+.184),(.054,.041,.012),.006)
        k.box(FACE,(a,top-.14,z+.176),(.039,.024,.006))
    k.pad('chrome',(x,y+.077,z-.05),(.076,.017,.049),.009,1)
    k.pin(DARK,x,y+.087,z-.05,.018,.01,1)


def deck_shell(o,c):
    k=Parts()
    w,h=c.w,c.h
    sill=c.hood-.174
    rear=c.depth
    k.box('arSlate',(0,-.027,(rear-1.174)/2),(2*w,.054,rear+1.174))
    k.box(c.lining,(0,sill/2,-1.173),(w*2,sill,.037))
    # Posts are carried by a raked eyebrow and sills. The lateral windows
    # on the An-2 bulge outward below the side frame.
    for s in LR:
        px=c.post*s
        k.box(c.lining,(s*w,sill*.5,(rear-1.167)/2),(.046,sill,rear+1.167))
        k.box(c.lining,(s*w,(h+sill)/2,(rear+.317)/2),(.044,h-sill,rear-.317))
        lower=[(0,sill,-1.171),(px,sill,-1.156),(s*w*.847,sill,-.944),
               (s*(w+(.104 if c is COLT else 0)),sill,-.561),(s*w,sill,.329)]
        top=[(0,h-.072,-1.171+c.rake),(px*.90,h-.086,-1.143+c.rake),
             (s*w*.767,h-.15,-.921+c.rake*.83),(s*w*.907,h-.162,-.373),(s*w*.907,h-.162,.329)]
        k.line(c.lining,.031,*lower)
        k.line(c.lining,.034,*top)
        for j in range(0 if s>0 else 1,5):
            k.rod(c.lining,lower[j],top[j],.027 if j!=3 else .019)
            k.rod('rubber',lower[j],top[j],.029 if j!=3 else .021,8)
        if c is COLT:
            k.line('arIvory',.022,(s*w,.621,-.608),lower[3],(s*(w+.09),.849,-.082),
                   (s*w,.704,.088))
        if c in (UKRAINE,COKE):
            k.line('arSage',.016,(px*.65,h-.083,-1.11+c.rake),(s*w*.449,h-.03,-.42),
                   (s*w*.773,h-.06,-.331))
        k.line('arGun',.012,lower[1],(px*.524,sill+.198,-1.043),
               (px*.157,sill+.258,-1.017))
        # Deep corner fairings fill the area beyond the fascia.
        k.pad(c.lining,(s*(w-.054),.516,-.139),(.149,.288,1.226),.036,0)
        if c is not UKRAINE:
            for i in range(7 if c is CENTURY else 4):
                k.pin('arGun',s*(w-.085),.66,-.587+i*.062,.016,.017,1)
            k.pad('arMetal',(s*(w-.072),.675,-.037),(.103,.032,.237),.026,1)
        crewchair(k,c,s*c.track,.102 if c is not BEE else .061)
    k.pad(c.lining,(0,h+.01,(rear-.6)/2),(w*2,.058,rear+.688),.076,1)
    for s in LR:
        k.loft(c.lining,[[ (s*(w-.191+.19*sin(t)+d*sin(t)),h-.185+(.18+d)*cos(t),z)
                 for d,z in ((0,-.585),(.033,-.585),(.033,rear),(0,rear))]
                 for t in seq(0,pi/2,16)])
        k.box(c.lining,(s*(w+.243)*.5,h*.5,rear),((w-.243),h,.036))
    if c in (COKE,UKRAINE):
        # Two working stations behind the pilots, plus a separate glazed
        # nose for the navigator of the four-engine transport.
        for s in LR:
            x=s*(w-.601)
            crewchair(k,c,x,1.041)
            k.pad('arSea',(x,.673,.659),(.561,.063,.382),.016,1)
            k.box(c.panel,(x,1.041,.505),(.568,.689,.067))
            if c is UKRAINE and s<0:
                for j in range(7):
                    row(k,x,1.32-.078*j,11,.044,.54,'lever' if j%3 else 'light')
                dial(o,k,x-.152,.746,.046,None,DARK,.541)
                radio(k,x+.06,.754,.29,.54)
            elif (c is UKRAINE and s>0) or (c is COKE and s<0):
                for j in range(3):
                    radio(k,x-.082,1.274-.111*j,.291,.54)
                    dial(o,k,x+.159,1.274-.111*j,.049,None,DARK,.54)
                for y in (.914,.839,.776):row(k,x,y,10,.047,.54,'knob')
                k.box('arIvory',(x,.711,.71),(.297,.011,.216))
                k.rod('arGun',(x-.106,.718,.686),(x+.112,.718,.76),.005)
            else:
                for j in range(3):
                    for i in range(5):
                        dial(o,k,x+(i-2)*.102,1.27-.106*j,.043,None,DARK,.54)
                for j in range(4):row(k,x,.938-j*.062,13,.038,.54)
    o.save(k,'Flight deck structure')
    if c is UKRAINE:
        nose(o,c)


def nose(o,c):
    k=Parts()
    k.loft('arSea',[[ (x,y,z) for x,y in [(-w,-.509),(w,-.509),(w,-.451),(-w,-.451)]]
                        for z,w in [(-3.516,.339),(-3.004,.79),(-2.306,1.067),(-1.18,1.285)]])
    # Hooped nose light and radial stiffeners above and below the equator.
    ring(k,'arSage',0,.249,-3.518,.251,.026,.059,40)
    ring(k,'arSea',0,.249,-3.464,.232,.009,.013,40)
    for a in seq(0,tau,20)[:-1]:
        k.pin(RIM,.239*sin(a),.249+.239*cos(a),-3.464,.005,.009)
    for s in LR:
        k.line('arSage',.022,(s*.168,-.449,-3.366),(s*.139,.048,-3.485))
        k.line('arSage',.022,(s*.142,.451,-3.487),(s*.128,.839,-3.121),
               (s*.14,1.021,-1.602))
        k.line('arSage',.023,(s*.239,.249,-3.49),(s*.447,.249,-3.352))
        points=[(s*x,.249,z) for x,z in [(.447,-3.352),(.842,-2.966),(1.032,-2.532),(1.246,-1.659)]]
        for x,y,z in points:
            k.line('arSage',.021,(x*.692,-.466,z+.151),(x,y,z),(x*.814,.839,z+.401))
            k.rod('arSage',(x*.814,.839,z+.401),(s*.14,1.021,-1.602),.018)
        k.line('arSage',.026,*points)
        k.line('arSea',.02,*[(x*.814,.839,z+.401) for x,y,z in points])
    k.rod('arSage',(-.364,.839,-2.951),(.364,.839,-2.951),.022)
    k.pad('arStone',(0,.269,-2.798),(1.338,.061,.605),.121,1)
    crewchair(k,c,.011,-2.167,-.446)
    k.box('arIvory',(-.16,.304,-2.824),(.491,.005,.343))
    for i in range(7):k.box('arMetal',(-.16,.308,-2.954+i*.044),(.466,.002,.002))
    k.rod('arBerry',(-.327,.311,-2.949),(-.069,.311,-2.701),.004)
    k.box('arGun',(.401,.433,-2.966),(.391,.268,.115))
    for i in range(3):
        dial(o,k,.281+i*.114,.482,.049,None,DARK,-2.906)
    row(k,.404,.364,7,.038,-2.906)
    k.pad(FACE,(-.539,.447,-2.914),(.219,.264,.217),.032)
    ring(k,RIM,-.539,.447,-2.801,.096,.012,.019,36)
    k.pin('arFern',-.539,.447,-2.805,.087,.017)
    o.save(k,'Avionics navigator')


def repeat(o,k,name,zlist):
    first=len(o.meshes)
    o.save(k,'Cabin '+name)
    if len(zlist)>1:
        for e in o.meshes[first:]:
            e['repeatZ']=zlist


def crown(k,m,w,h,a,b,drop):
    k.box(m,(0,h+.018,(a+b)/2),(2*(w-drop),.036,b-a))
    for s in LR:
        k.loft(m,[[ (s*(w-drop+(drop+d)*sin(t)),h-drop+(drop+d)*cos(t),z)
              for d,z in ((0,a),(.036,a),(.036,b),(0,b))] for t in seq(0,pi/2,16)])


def lightwell(k,m,x,y,z,span,low,high,width,height,r):
    # Construct the reveal as a swept solid ring. Rays through the
    # opening meet no triangles. Split around the four quadrants so
    # the loft cap winding does not rely on the chord of a closed loop.
    s=1 if x>0 else -1
    for i,(sy,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        def quarter(t,inset):
            d=r-inset
            return (y+sy*(height/2-r)+d*cos(t),z+sz*(width/2-r)+d*sin(t))
        def section(t):
            a,b=quarter(t,0)
            return [(x+dx,a1,b1) for dx,a1,b1 in (
                (-s*.005,a,b),(-s*.006,*quarter(t,.012)),(s*.028,*quarter(t,.012)),(s*.028,a,b))]
        k.loft('arMetal' if m!='arKhaki' else 'arFern',[section(t) for t in seq(i*pi/2,(i+1)*pi/2,10)])
        j=(i+1)%4
        t=j*pi/2
        na=y+(1 if j in (0,3) else -1)*(height/2-r)+r*cos(t)
        nb=z+(1 if j<2 else -1)*(width/2-r)+r*sin(t)
        # Straight segments between adjacent corner quadrants.
        ya,za=quarter((i+1)*pi/2,0)
        k.loft('arMetal' if m!='arKhaki' else 'arFern',
               [[(x+dx*s,u-d*cos(t),v-d*sin(t)) for dx,d in ((-.006,0),(-.006,.012),(.028,.012),(.028,0))]
                for u,v in [(ya,za),(na,nb)]])
    # Two caps and two shaped end panels close the entire rectangular bay.
    for sign in LR:
        y0=y+sign*height/2
        y1=high if sign>0 else low
        k.box(m,(x+s*.015,(y0+y1)/2,z),(.03,abs(y1-y0),span))
        rows=[]
        for t in seq(-pi/2,pi/2,22):
            v=y+height/2*sin(t)
            h=abs(v-y)
            dist=width/2-r+(max(0,r*r-max(0,h-height/2+r)**2))**.5
            rows.append([(x+dx*s,v,z+sign*u) for dx,u in
                         [(0,dist),(.03,dist),(.03,span/2),(0,span/2)]])
        k.loft(m,rows)


def cabin_wall(o,c):
    length=c.lights*c.section
    span=c.section
    w,h=c.beam/2,c.height
    m={COLT:'arKhaki',BEE:'arIvory',CASH:'arFog',STRETCH:'arIvory',
       UKRAINE:'arIvory',COKE:'arFog',CENTURY:'arLinen'}[c]
    small=c in (COLT,BEE,CASH,STRETCH)
    drop=.162 if small else .347 if c is UKRAINE else .231
    end=A+length
    exit_len={COLT:1.624,BEE:.586,UKRAINE:1.419,COKE:1.41,
              CASH:1.035,STRETCH:1.76,CENTURY:1.47}[c]
    rear=end+exit_len
    width,height,r,centre=c.port
    q=Parts()
    for side in LR:
        lightwell(q,m,side*w,centre,A+span/2,span,0,h-drop,width,height,r)
        if c is COLT:
            q.box('arFern',(side*(w-.015),.826,A+.344),(.031,.039,span))
            q.box('arKhaki',(side*(w-.02),.77,A+.032),(.042,1.54,.048))
            q.rod('arKhaki',(side*(w-.031),1.505,A+.032),(side*(w-.23),1.757,A+.032),.017)
            for v in seq(.25,1.399,7):q.pin('arMetal',side*(w-.045),v,A+.032,.006,side*.011,0)
        elif c is UKRAINE:
            # Pleated curtains and an open parcel rack with a guard rail.
            for d in LR:
                for j in range(5):
                    q.pin('arStone' if j%2 else 'arSage',side*(w-.038-j%2*.015),
                          .878,A+span/2+d*(.204+j*.022),.013,.637,1)
            q.box('arStone',(side*(w-.282),1.67,A+span/2),(.574,.067,span))
            q.pin('arMetal',side*(w-.571),1.867,A,.016,span)
            q.rod('arMetal',(side*(w-.561),1.682,A+.02),(side*(w-.561),1.89,A+.02),.013)
            q.line('alloy',.014,(side*(w-.575),1.852,A+.023),(side*(w-.262),2.176,A+.023),
                   (side*(w-.036),2.202,A+.023))
        elif c is COKE:
            q.box('arIvory',(side*(w-.271),1.486,A+span/2),(.544,.042,span))
            q.pin('arAqua',side*(w-.536),1.53,A,.03,span)
            q.rod('arMetal',(side*(w-.529),1.523,A+.044),(side*(w-.387),1.887,A+.044),.009)
            q.pin('arMarine',side*(w-.032),1.352,A,.012,span)
            for i in range(4):
                q.pin('arMarine',side*(w-.036),.856,A+.219+i*.018,.012,.486,1)
        elif c is CENTURY:
            # Closed, scooped lids on the 140 instead of Soviet open racks.
            q.loft('arIvory',[[ (side*(w-x),y,z) for x,y in
                         [(.01,1.408),(.18,1.364),(.316,1.384),(.415,1.449),
                          (.481,1.524),(.522,1.64),(.515,1.856),(.151,1.878),(.01,1.632)]]
                         for z in (A+.005,A+span-.005)])
            q.pin('arMineral',side*(w-.415),1.456,A,.019,span)
            q.pin('arMetal',side*(w-.518),1.662,A+span/2,.048,side*.022,0)
            q.pin('arSlate',side*(w-.529),1.662,A+span/2,.033,side*.017,0)
            q.pad('lamp',(side*(w-.201),1.369,A+span/2),(.073,.01,span*.62),.01,1)
        else:
            if c is BEE:
                q.pin('alloy',side*(w-.074),1.36,A,.019,span)
                q.rod('arSea',(side*(w-.074),1.36,A+.061),(side*(w-.041),1.508,A+.061),.012)
            else:
                q.pad(m,(side*(w-.138),h-.207,A+span/2),(.289,.185,span-.004),.04,0)
                q.pin('arGun',side*(w-.291),h-.223,A+.292,.034,side*.014,0)
                q.pin('arMetal',side*(w-.295),h-.223,A+.292,.021,side*.01,0)
                for j in range(6 if c is CASH else 9):
                    q.box('arMetal',(side*(w-.162),h-.299,A+.354+j*.046),(.153,.005,.02))
                if c is STRETCH:
                    q.pin('alloy',side*.452,h-.051,A,.016,span)
            q.pin('lamp',side*(w-.064),h-.321,A+.127,.036,.017,1)
        # Open carriers on the first generation, louvered ducts on the
        # small commuters, recessed lights and air outlets on the An-140.
        if c is CENTURY:
            for t in LR:
                u=A+span*.5+t*.111
                q.pin(DARK,side*(w-.357),1.413,u,.036,.027,1)
                q.pin('arIvory',side*(w-.357),1.405,u,.027,.011,1)
                q.pin('arSlate',side*(w-.357),1.404,u,.018,.003,1)
        elif c in (COKE,UKRAINE):
            y=1.486 if c is COKE else 1.67
            for j in range(4):
                q.box('arMetal',(side*(w-.149-j*.081),y+.034,A+span*.5),(.015,.01,span-.006))
            q.pin('arStone',side*(w-.319),y-.037,A+.13,.043,.021,1)
            q.pin('lamp',side*(w-.319),y-.041,A+.13,.032,.009,1)
        elif c in (COLT,BEE):
            for u in LR:
                for d2 in LR:
                    q.pin('arMetal',side*(w-.052),centre+u*(height*.5+.014),
                          A+span*.5+d2*width*.314,.009,side*.034,0)
        else:
            for t in LR:
                q.pin('arSlate',side*(w-.292),h-.226,A+.29+t*.065,.012,side*.013,0)
                q.pin('arMetal',side*(w-.292),h-.226,A+.29+t*.065,.006,-side*.003,0)
        if c not in (CASH,STRETCH):
            q.pad('lamp',(side*w*.331,h-.01,A+span*.5),(.083,.023,span*.735),.027,1)
    repeat(o,q,'window sections',[i*span for i in range(c.lights)])
    k=Parts()
    carpet='arMarine' if c in (CENTURY,COKE) else 'arStone' if c is UKRAINE else 'arGun'
    k.box(carpet,(0,-.027,(A+rear)/2),(c.beam,.054,rear-A))
    crown(k,m,w,h,A,rear,drop)
    for side in LR:
        a=side*(w*.5+.119)
        k.box(m,(a,h*.5,A),(w-.238,h,.034))
        k.box('arMetal',(side*.241,h*.47,A+.018),(.017,h*.94,.036))
        if c is not COLT:
            x=(.2 if c in (CASH,STRETCH) else 0)
            k.box('arMetal',(x+side*(.148 if small else .242),.003,(A+end)/2),(.012,.006,length))
        if c is BEE:
            for x in (.261,.534):
                k.box('alloy',(side*x,.009,(A+end)/2),(.029,.018,length))
        if c is STRETCH:
            for x in (.409,.594):
                k.pin('chrome',side*x,.019,end,.011,exit_len-.106)
        if c is COLT:
            k.pin('arKhaki',side*.551,.801,A+.015,.037,.025)
    k.box(m,(0,h-.069,A),(.48,.138,.035))
    k.pad('arSlate' if c is not COKE else 'arAqua',(0,(h-.144)/2,A-.032),(.497,h-.144,.023),.06)
    if c in (BEE,CASH):
        for side in LR:
            k.box(m,(side*(w+.016),(h-drop)/2,(rear+end)/2),(.032,h-drop,exit_len))
    else:
        if c is COLT:
            for j in range(2):
                lightwell(k,m,w,centre,end+exit_len*(.25+.5*j),exit_len*.5,0,h-drop,width,height,r)
        else:
            k.box(m,(w+.016,(h-drop)/2,(rear+end)/2),(.032,h-drop,exit_len))
        k.box(m,(0,h/2,rear),(c.beam,h,.041))
    exits(o,c,k,end,rear,m,drop)
    if c is STRETCH:
        for s in LR:
            for y in (.511,.938):
                k.pad('arSlate',(s*.521,y,rear-.358),(.376,.027,.634),.039,1)
            for z in (rear-.666,rear-.1):
                k.rod('chrome',(s*.352,.517,z),(s*.637,1.489,z),.008)
            k.box('arMineral',(s*.449,.752,A+.058),(.323,1.387,.06))
            k.pad('arMarine',(s*.46,.549,A+.151),(.329,.402,.074),.036)
            k.box('arIvory',(s*.444,1.249,A+.103),(.231,.37,.024))
    if c is UKRAINE:
        for s,i in ((-1,2),(1,4)):
            a=s*(w-.271)
            z=A+span*(i+.5)
            k.pad('arCocoa',(a,1.827,z),(.377,.248,.611),.051,0)
            for d in LR:
                k.pad('arWeb',(a,1.827,z+d*.19),(.388,.257,.032),.045)
                k.box('alloy',(a-s*.197,1.81,z+d*.19),(.008,.051,.041))
            k.line('arBark',.015,(a,1.938,z-.071),(a,1.997,z-.057),
                   (a,1.997,z+.057),(a,1.938,z+.071))
    o.save(k,'Cabin structure')
    return end,rear


def exits(o,c,k,end,rear,m,drop):
    w,h=c.beam*.5,c.height
    if c is BEE:
        for s in LR:
            p=Parts()
            # Small aft-facing doors, viewed from inside. Axis in the
            # inclined rear plane so the leaves swing away from the aisle.
            p.loft('arPatina',[[ (s*x,y,rear+.363*y+d) for x,d in
                   [(.007,0),(wide,0),(wide,.034),(.007,.034)]]
                   for y,wide in ((.024,.706),(.907,.706),(1.336,.641),(1.534,.492))])
            for y in (.28,.689,1.072):
                p.box('arSea',(s*.353,y,rear+.363*y-.009),(.612,.031,.028))
            p.rod('arGun',(s*.097,.514,rear+.121),(s*.097,.765,rear+.213),.015)
            for y in (.514,.765):p.pin('alloy',s*.097,y,rear+.36*y-.064,.017,.074)
            o.joint(p,'Cabin rear leaf '+('L' if s<0 else 'R'),'cargo_aft',
                    (s*.723,.024,rear+.093),(0,.94,.341174442),s*1.596)
            k.loft(m,[[ (s*x,y,rear+.363*y+d) for x,d in
                 [(v,0),(w,0),(w,.031),(v,.031)]]
                 for y,v in ((0,.72),(.907,.72),(1.336,.665),(1.55,.519),(1.6,.502))])
        k.box(m,(0,1.58,rear+.589),(1.067,.044,.061))
        k.box(m,(0,1.616,rear+.29),(w*2,.031,.58))
        return
    if c is CASH:
        # Signed boarding/freight commands have different timings on the
        # external rig. Show the selector at the door, not two fictitious
        # symmetric opening trajectories.
        for s,(a,b) in zip(LR,((-.846,.298),(.309,.846))):
            k.loft('arFog',[[ (x,y,rear+.456*y+d) for x,d in
                   [(a,0),(b,0),(b,.041),(a,.041)]] for y in (.005,h)])
            for x in (a+.039,b-.039):
                k.rod('arMetal',(x,.023,rear-.009),(x,1.578,rear+.708),.024)
        for y in seq(.316,1.209,4):
            k.box('arMetal',(-.243,y,rear+.456*y-.077),(.444,.033,.108))
        for x in (-.464,-.029):
            k.rod('alloy',(x,.155,rear-.041),(x,1.34,rear+.494),.024)
        k.pin('arGun',.49,.851,rear+.321,.091,.092)
        latch=Parts()
        latch.rod(RED,(.49,.851,rear+.28),(.49,1.029,rear+.28),.013)
        latch.pin('alloy',.49,.851,rear+.268,.027,.045)
        o.joint(latch,'Cabin clamshell latch','cargo_aft',(.49,.851,rear+.28),Z,.954)
        for s in LR:
            k.loft(m,[[ (s*x,y,rear+d) for x,d in [(.85,0),(.884,0),(.884,.456*y),(.85,.456*y)]]
                       for y in (.011,h)])
        k.box(m,(0,h+.017,rear+.365),(2*w,.034,.731))
        return
    if c is COLT:
        u=end+.811
        # Nested door with the distinct round light. Animate the local
        # handle only: the full door is a sequenced two-joint mechanism.
        lightwell(k,m,-w,1.098,u,rear-end,0,h-drop,.361,.361,.18)
        for z in (end+.05,end+.395,end+1.211,end+1.563):
            k.box('arFern',(-w+.016,.816,z),(.038,1.592,.027))
        for y in (.076,1.5):
            k.box('arFern',(-w+.019,y,u),(.041,.036,1.52))
        k.pin('arGun',-w,.815,u+.29,.051,.047,0)
        handle=Parts()
        handle.pin(RIM,-w+.053,.815,u+.29,.031,.041,0)
        handle.rod(RED,(-w+.089,.815,u+.29),(-w+.089,.815,u+.104),.011)
        o.joint(handle,'Cabin combination latch','cargo_aft',(-w+.089,.815,u+.29),X,1.061)
        return
    width={UKRAINE:.791,COKE:.726,CENTURY:.819,STRETCH:.668}[c]
    lo=end+.169 if c is STRETCH else end+.27
    hi=lo+width
    y0=.039
    height=min(h-drop-.069,1.761 if c is CENTURY else 1.665 if c is UKRAINE else 1.477)
    for a,b in ((end,lo),(hi,rear)):
        k.box(m,(-w-.019,(h-drop)/2,(a+b)/2),(.038,h-drop,b-a))
    for a,b in ((0,y0),(height+y0,h-drop)):
        k.box(m,(-w-.019,(a+b)/2,(lo+hi)/2),(.038,b-a,width))
    d=Parts()
    mid=(lo+hi)*.5
    if c is STRETCH:
        lightwell(d,m,-w-.014,1.023,mid,width-.047,.065,height+y0-.024,.399,.353,.067)
        d.pin('arGun',-w-.014,.676,hi-.111,.038,.071,0)
        d.pin(RIM,-w+.056,.676,hi-.111,.013,-.163,2)
        o.joint(d,'Cabin boarding leaf','cabin_doors',(-w-.063,0,lo+.038),Y,-1.807)
    elif c is CENTURY:
        d.pad('arFog',(-w-.019,y0+height/2,mid),(.034,height-.043,width-.048),.055,0)
        for s in LR:
            d.box('arMineral',(-w+.044,y0+height/2,mid+s*.3),(.119,height-.102,.041))
        for y in seq(.245,height-.176,4):
            d.pad('arGun',(-w+.046,y,mid),(.116,.041,.566),.015,1)
            d.box('arMetal',(-w+.105,y,mid),(.004,.019,.511))
        o.joint(d,'Cabin stair door','cabin_doors',(-w-.056,.061,mid),Z,2.55)
    else:
        d.pad(m,(-w+.005,y0+height/2,mid),(.033,height-.046,width-.047),.069,0)
        d.pad('arStone' if c is UKRAINE else 'arFog',(-w+.027,.601,mid),(.022,.928,width-.149),.066,0)
        d.pin('arGun',-w+.041,.877,lo+.142,.044,.035,0)
        d.rod(RED,(-w+.077,.877,lo+.142),(-w+.077,.877,lo+.309),.014)
        d.box('arOxide',(-w+.025,1.239,mid),(.006,.063,.216))
        o.joint(d,'Cabin entrance','cabin_doors',(-w+.052,.05,hi-.047),Y,
                -2.131 if c is UKRAINE else -1.87)


def cloth_belt(k,x,z,y,width,mat):
    for s in LR:
        k.loft(mat,[[(x+s*u,y+v+dy,z+d+dz) for dy,dz in arc(.006,.046,.002,3)]
                    for u,v,d in ((.024,.009,-.008),(.118,.018,-.027),
                                  (width*.454,.027,.045),(width*.491,-.049,.099))])
        k.box('alloy',(x+s*.026,y+.012,z-.008),(.038,.013,.051))
    k.pad('chrome',(x-.01,y+.022,z-.009),(.047,.011,.047),.008,1)


def seat(k,c,x,z):
    # Per-family upholstered sections, from seat pan to crown. On the
    # folding An-38 seats the seat-back covers wrap around both faces.
    w,y,m,profile={
        BEE:(.399,.401,'arCocoa',[(.045,.955,.089,0),(.321,.94,.081,.021),(.543,.89,.078,.053),
                       (.598,.806,.066,.054),(.617,.738,.046,.054)]),
        UKRAINE:(.499,.439,'arBerry',[(0,1,.115,0),(.255,.975,.137,.052),(.49,.951,.151,.114),
                       (.611,.865,.132,.138),(.659,.68,.089,.144),(.673,.56,.058,.144)]),
        COKE:(.489,.442,'arMarine',[(.025,.974,.109,0),(.254,.978,.116,.041),(.518,.957,.119,.098),
                        (.596,.88,.105,.113),(.626,.779,.077,.117)]),
        CASH:(.373,.39,'arMineral',[(.017,.985,.083,0),(.36,.986,.091,.031),(.553,.95,.087,.065),
                       (.586,.919,.063,.071),(.598,.849,.054,.072)]),
        STRETCH:(.371,.401,'arStone',[(.019,1,.075,0),(.287,.974,.086,.036),(.546,.936,.088,.075),
                        (.608,.918,.066,.088),(.621,.845,.052,.089)]),
        CENTURY:(.467,.442,'arAqua',[(.014,.981,.111,0),(.225,.979,.119,.04),(.457,.933,.124,.084),
                        (.611,.844,.129,.101),(.708,.768,.105,.116),(.749,.634,.077,.112),(.757,.501,.061,.109)])
    }[c]
    for s in LR:
        b=x+s*w*.338
        if c in (BEE,CASH):
            for t in LR:
                k.rod('alloy',(b,.02,z+t*.147),(b,y-.092,z+t*.139),.014)
        elif c is STRETCH:
            k.line('arMetal',.012,(b,.022,z-.154),(b,y-.098,z+.073),(b,.021,z+.184))
            k.pin('chrome',b-.019,y-.071,z+.16,.026,.039,0)
        elif c is CENTURY:
            k.loft('arMineral',[[ (b+u,d,z+t+v) for u,v in arc(.034,width,.013,3)]
                for d,t,width in [(.02,.036,.292),(.117,.021,.148),(.304,-.021,.078),(.342,.009,.201)]])
        else:
            k.box('arGun',(b,.175,z),(.021,.313,.177))
            k.rod('arMetal',(b,.028,z-.157),(b,.29,z+.117),.022)
        k.pin('arGun',x+s*w*.474,y-.074,z-.185,.015,.355)
        arm=x+s*w*.49
        k.rod('alloy',(arm,y-.05,z+.12),(arm,y+.168,z+.087),.012)
        k.pad('arGun' if c is not UKRAINE else 'arCocoa',(arm,y+.184,z+.01),
              (.036,.043,.297 if c is not STRETCH else .236),.014,1)
    k.pad('arGun',(x,y-.091,z),(w-.016,.046,.381),.021,1)
    k.pad(m,(x,y-.036,z-.018),(w-.01,.098,.405 if c is not CENTURY else .449),.043,1,.024)
    back(k,m,x,z+.174,[(y+h,w*ratio,d,off) for h,ratio,d,off in profile])
    if c is BEE:
        for d in LR:
            k.pin('chrome',x+d*.103,y+.576,z+.236,.009,.09,1)
        k.pad('arStone',(x,y+.683,z+.234),(.303,.109,.081),.035)
        for h in (.128,.233,.338,.443):
            k.pin('arIvory',x-.151,y+h,z+.133+h*.091,.002,.302,0)
    elif c is UKRAINE:
        back(k,'arLinen',x,z+.174,[(.899,.382,.158,.11),(.988,.456,.164,.13),
           (1.064,.429,.146,.143),(1.103,.357,.102,.144),(1.121,.261,.069,.144)])
        k.pad('arCocoa',(x,.693,z+.277),(.36,.199,.049),.046)
        for u in seq(-.167,.167,6):
            k.rod('arOxide',(x+u,.55,z+.123),(x+u,.893,z+.208),.004)
    elif c is COKE:
        back(k,'arFog',x,z+.174,[(.49,.36,.056,-.042),(.757,.363,.063,.004),(.911,.33,.06,.029)])
        back(k,WHITE,x,z+.174,[(.877,.369,.131,.081),(.962,.469,.141,.097),
                 (1.039,.437,.126,.114),(1.071,.39,.094,.119),(1.079,.322,.069,.119)])
        k.pad('arGun',(x,.639,z+.296),(.341,.168,.04),.027)
        k.pin('alloy',x-.164,.729,z+.323,.007,.328,0)
    elif c is CENTURY:
        back(k,'arFog',x,z+.174,[(.884,.214,.045,.032),(.925,.347,.058,.026),
                       (1.131,.33,.072,.066),(1.176,.273,.044,.069)])
        k.pad('arFog',(x,.778,z+.332),(.362,.249,.029),.026)
        k.box('chrome',(x,.913,z+.343),(.057,.017,.018))
        for s in LR:k.pin('alloy',x+s*.149,.675,z+.35,.009,.007)
    elif c is CASH:
        for u in (-.132,-.066,0,.066,.132):
            k.rod('arSlate',(x+u,y+.071,z+.139),(x+u,y+.538,z+.19),.003)
        k.pad('arSlate',(x,.629,z+.262),(.298,.211,.057),.021)
        k.box('arMetal',(x,.712,z+.292),(.266,.015,.01))
    else:
        # Alternating nested textile motifs as geometry. No photographed
        # fabric map is loaded or embedded.
        for j in range(4):
            for i in range(3):
                a=x+(i-1)*.098
                h=.529+j*.128
                for face in LR:
                    zz=z+.174+.131*(h-.405)+face*.046
                    for layer in range(3):
                        k.box(('arOxide','arIvory','arFern','arBerry')[(i+j+layer)%4],
                              (a,h,zz+face*.0016*layer),(.089-layer*.022,.11-layer*.029,.002))
        k.pad('arWeb',(x,.62,z+.278),(.293,.174,.061),.018)
        k.box('arMetal',(x,.714,z+.303),(.287,.017,.011))
    cloth_belt(k,x,z-.031,y+.013,w,'arGun' if c is not CENTURY else 'arMineral')


def cabin_seats(o,c):
    if c is COLT:
        k=Parts()
        for s in LR:
            a=s*.554
            z=A+.254
            k.pad('arKhaki',(a,.406,z),(.413,.058,.365),.029,1)
            k.pad('arFern',(s*.767,.569,z),(.046,.339,.361),.026,0)
            for d in LR:
                k.rod('arMetal',(s*.748,.361,z+d*.165),(s*.356,.361,z+d*.165),.015)
                k.rod('arMetal',(s*.358,.021,z+d*.165),(s*.358,.363,z+d*.165),.012)
                k.rod('arWeb',(s*.405,.441,z+d*.159),(s*.681,.441,z+d*.032),.015)
            k.box('chrome',(s*.686,.445,z),(.044,.016,.066))
            k.pad(DARK,(s*.619,.435,z),(.078,.004,.029),.012,1)
        repeat(o,k,'inward facing slings',[i*.408 for i in range(6)])
        return
    plan={
        BEE:[((-.408,.408),3,.85,.417)],
        UKRAINE:[(( -1.564,-1.041,-.518,.518,1.041,1.564),7,1.061,.47)],
        COKE:[((-1.019,-.507,.507,1.019),12,.815,.439)],
        CASH:[((-.632,-.224),6,.789,.315),((.629,),5,.863,.407)],
        STRETCH:[((-.622,-.218),8,.694,.634),((.621,),10,.628,.315)],
        CENTURY:[((-.983,-.487,.487,.983),13,.802,.376)]
    }[c]
    n=0
    for i,(columns,count,pitch,lead) in enumerate(plan):
        k=Parts()
        for x in columns:
            seat(k,c,x,A+lead)
        repeat(o,k,'seats '+str(i+1),[j*pitch for j in range(count)])
        n+=len(columns)*count
    assert n+(5 if c is UKRAINE else 4 if c is COKE else 2)==c.seats


def views(o,c,end,rear):
    labels=[]
    def shot(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    high=c.hood+.224
    track=c.track
    shot((-track,high,.11),(-track*.683,c.hood-.125,P),63,
         '左座視野','Pilot view','左席の視界')
    shot((0,high+.046,.398),(0,c.hood-.205,P),71 if c in (UKRAINE,COKE,CENTURY) else 62,
         '駕駛艙全景','Flight deck','操縦室全景')
    shot((-.234 if c is BEE else -.039,c.hood-.039,-.142),
         (-.194 if c is BEE else 0,c.hood-.221,P),52,
         '發動機儀表與中板','Engine instruments','エンジン計器と中央パネル')
    if c is UKRAINE:
        shot((-.714,1.157,-.013),(-1.074,.611,-.351),57,
             '左舷四發油門台','Four port throttles','左舷の四連スロットル')
    else:
        shot((.137,.938,.074),(.008,.508,-.417),58,
             '中央動力控制台','Power controls','中央エンジン操作台')
    shot((-track+.126,.486,-.232),(-track,.227,-.875),59,
         '駕駛盤與腳蹬','Control wheel and pedals','操縦輪とペダル')
    aisle=.201 if c in (STRETCH,CASH) else 0
    level=min(c.height-.249,1.443)
    subject={
       COLT:['運輸艙與側向座位','Transport cabin','輸送室と横向き座席'],
       UKRAINE:['三加三中央客艙','Six-abreast saloon','中央客室の6列席'],
       BEE:['六席後艙','Six-seat cabin','後部の6席'],
       COKE:['雙排座與行李架','Four-abreast cabin','4列席と荷物棚'],
       CASH:['十七席客艙','Seventeen-seat cabin','17席の客室'],
       STRETCH:['二十六席客艙','Twenty-six-seat cabin','26席の客室'],
       CENTURY:['五十二席客艙','Fifty-two-seat cabin','52席の客室']}[c]
    shot((aisle,level,end+.276),(aisle,.883,A+min(2,(end-A)*.43)),67,*subject)
    shot((aisle,level-.067,A+.334),(aisle,.782,end-.195),64,
         '從前隔板向後看','Looking aft','前方隔壁から後方へ')
    x=.55 if c is COLT else .413 if c is BEE else c.beam/2-.33
    b=A+(c.section if c is not COLT else .408)
    shot((aisle-.099,level-.085,b-.211),(x,.626,b+.463),62,
         '座墊與繫帶','Seats and restraints','座面とベルト')
    shot((aisle+.067,level-.068,b+.268),(-c.beam/2,c.port[-1],b+.477*c.section),57,
         '窗框與側壁','Window reveal','窓枠と側壁')
    if c in (CASH,BEE):
        shot((-.063,1.229,end-.244),(.061,.695,rear+.291),72,
            '尾部對開門','Clamshell doors','後部観音開き扉')
    else:
        shot((c.beam*.249,1.282,end+.169),(-c.beam*.5,.814,end+(.451 if c is STRETCH else .671)),68,
            *(['內嵌客門與貨門','Nested passenger door','貨物扉内の乗降口'] if c is COLT else
              ['內置登機梯','Integral airstair','内蔵タラップ'] if c is CENTURY else
              ['客艙登機門','Boarding door','客室乗降口']))
    shot((.006,c.h-.514,.204),(0,c.h-.084,-.253),68,
         '頂板電門與照明','Overhead switches','天井の電源と照明')
    if c in (COKE,UKRAINE):
        for s in LR:
            x=s*(c.w-.601)
            engineering=(s<0)==(c is UKRAINE)
            shot((x*.614,1.146,1.094),(x,.993,.54),68,
                 *(['飛航工程師席','Flight engineer','航空機関士席'] if engineering else
                   ['通信操作台','Radio operator','通信士席'] if c is UKRAINE else
                   ['領航員桌','Navigator desk','航法士席']))
        if c is UKRAINE:
            shot((.053,.762,-2.135),(0,.396,-2.889),68,
                 '玻璃機鼻領航站','Glazed nose station','機首の航法士席')
    elif c is BEE:
        shot((.33,1.113,.092),(.428,.732,P),46,'右前座與電台','Front passenger and radios','右前席と無線機')
    elif c is STRETCH:
        shot((.012,1.245,end+.377),(.417,.767,rear-.202),61,'後部行李架','Baggage shelves','後部荷物棚')
    if o.id in ('an2','an28','an38'):
        gate=next(j['pv'] for j in o.rig if j['id']=='Flap gate')
        shot((-.135,.93,.194),gate,48,'襟翼手柄與定位槽','Flap gate','フラップレバーとゲート')
    return labels


def build(o,k):
    c=CELLS[k]
    deck_shell(o,c)
    instruments(o,c)
    for s in ((-1,) if c is BEE else LR):
        wheel(o,c,s)
        pedals(o,c,s)
    engine_controls(o,c)
    overhead(o,c)
    end,rear=cabin_wall(o,c)
    cabin_seats(o,c)
    return dict(suite=c.suite,deck=c.deck,engines=c.engines,width=c.beam,height=c.height,
                seats=c.seats,labels=views(o,c,end,rear))
