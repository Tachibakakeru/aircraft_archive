"""Antonov heavy transports. See models/blender/arc-heavy.md.

The flight deck datum is the panel face, z=0. The hold is a separate
exhibit farther aft. +X starboard, +Y up, -Z forward. All lengths in m.
"""
from math import pi, tau, cos, sin, radians
from typing import NamedTuple
import numpy as np
from executive_interiors import Parts, PALETTE, arc

X, Y, Z = (1,0,0), (0,1,0), (0,0,1)
SIDES=(-1,1)
D, K, B, M, W = 'ahDark','ahBlack','ahBezel','ahSteel','ahWhite'
R, O, T, G = 'ahRed','ahGold','ahTeal','ahGreen'
F, C, L, H = 'ahFog','ahCanvas','ahLeather','ahCloth'
PALETTE.update(
    ahDark=(.046,.049,.053), ahBlack=(.009,.012,.016), ahBezel=(.023,.029,.033),
    ahSteel=(.354,.391,.412), ahWhite=(.824,.829,.773), ahRed=(.727,.03,.014),
    ahGold=(.952,.599,.028), ahTeal=(.083,.253,.302), ahGreen=(.121,.174,.076),
    ahFog=(.475,.506,.517), ahCanvas=(.493,.341,.151), ahLeather=(.095,.055,.033),
    ahCloth=(.137,.147,.123), ahCream=(.629,.561,.39), ahLime=(.065,.491,.216),
    ahRust=(.261,.056,.028), ahOrange=(.865,.209,.027), ahMint=(.153,.352,.41),
    ahAqua=(.189,.392,.451), ahSteelBlue=(.078,.187,.265), ahOlive=(.222,.22,.124),
    ahViolet=(.188,.079,.174), ahNight=(.026,.064,.105), ahPale=(.481,.551,.614),
    ahCRT=(.018,.122,.085), ahBlue=(.035,.093,.268), ahFloor=(.162,.18,.172),
    ahOak=(.229,.113,.044), ahWine=(.25,.035,.046), ahIce=(.292,.472,.554),
    ahBrass=(.533,.337,.09), ahSand=(.596,.46,.281), ahCoal=(.061,.078,.084))


class Type(NamedTuple):
    deck:str
    suite:str
    engines:int
    # Pilots' station: half width, ceiling, yoke offset, hub, column Z, deck aft
    w:float
    h:float
    x:float
    y:float
    z:float
    aft:float
    # Shoulder of windshield, upper sill and post geometry
    frame:float
    rake:float
    crown:float
    panel:str
    liner:str
    cushion:str
    # Freight compartment: indicated width, height, length, repeating stations
    width:float
    height:float
    length:float
    bays:int


TYPES={
 'an8':Type('An-8','AI-20D · twin analogue',2,1.36,1.94,.666,.887,.453,2.91,
            .365,.279,1.674,D,'ahOlive',L,3.60,2.90,11,10),
 'an12':Type('An-12BK','AI-20 · four banks',4,1.428,2.012,.715,.932,.478,3.21,
             .399,.313,1.702,'ahCoal','ahCream',H,3.50,2.60,13.5,12),
 'an22':Type('An-22A Antei','NK-12 · radar scope',4,1.617,2.144,.743,.891,.532,3.78,
             .358,.367,1.783,T,'ahMint','ahSand',4.4,4.4,33,22),
 'an70':Type('An-70','D-27 · six displays',4,1.575,2.075,.753,.874,.499,3.251,
             .463,.476,1.787,T,'ahPale',C,4.,4.1,19.1,16),
 'an124':Type('An-124-100 Ruslan','D-18T · four engines',4,1.801,2.21,.758,.944,.53,4.27,
              .55,.463,1.827,'ahAqua',F,'ahSand',6.4,4.4,36.5,25),
 'an225':Type('An-225 Mriya','D-18T · six engines',6,1.817,2.212,.78,.958,.537,4.71,
              .548,.46,1.828,'ahMint','ahPale',H,6.4,4.4,43.35,30)}


def tube(a,col,r,path,n=9):
    """Parallel transport along the centre line, including return bends."""
    path=np.array(path,float)
    q=np.diff(path,axis=0)
    q/=np.linalg.norm(q,axis=1)[:,None]
    verts,faces=a.groups[col]
    start=len(verts)
    for i,p in enumerate(path):
        t=q[max(0,i-1)]+q[min(len(q)-1,i)]
        t/=np.linalg.norm(t)
        if not i:u=np.eye(3)[np.argmin(abs(t))]
        u=u-t*(u@t)
        u/=np.linalg.norm(u)
        v=np.cross(t,u)
        end=len(verts)
        verts.extend([p+r*(cos(tau*j/n)*u+sin(tau*j/n)*v) for j in range(n)])
        if i:
            for j in range(n):
                b,c=end+j,end+(j+1)%n
                faces.extend(((b-n,c-n,c),(b-n,c,b)))
    for i in range(1,n-1):
        faces.extend(((start,start+i+1,start+i),(end,end+i,end+i+1)))


def bevel(a,col,p,size,r=.012,axis=2):
    x,y,z=p
    i,j=(axis+1)%3,(axis+2)%3
    a.loft(col,[[np.array(p)+u*np.eye(3)[i]+v*np.eye(3)[j]+d*np.eye(3)[axis]
                 for u,v in arc(size[i],size[j],r,3)] for d in (-size[axis]/2,size[axis]/2)])


def repeat(o,a,name,step,count):
    start=len(o.meshes)
    o.save(a,'Cabin '+name)
    for e in o.meshes[start:]:
        e['repeatZ']=[i*step for i in range(count)]


def face(o,a,kind,x,y,z,w,h):
    bevel(a,B,(x,y,z+.013),(w+.029,h+.028,.028),.008)
    a.box(K,(x,y,z+.028),(w+.005,h+.006,.005))
    o.displays.append(dict(kind=kind,centre=[x,y,z+.031],w=w,h=h))
    for s in SIDES:
        for i in range(3):
            a.box(M,(x+s*(w/2+.008),y+(i-1)*h*.29,z+.029),(.006,.011,.005))


def dial(a,x,y,z,r,angle=0,col=W):
    a.rod(B,(x,y,z),(x,y,z+.011),r,20)
    a.rod(M,(x,y,z+.011),(x,y,z+.014),r*.924,20)
    a.rod(K,(x,y,z+.014),(x,y,z+.017),r*.846,20)
    for j,t in enumerate(np.linspace(-2.29,2.29,13 if r>=.037 else 9)):
        rad=.625 if j%2==0 else .703
        a.rod(col if t<2.1 else R,(x+r*.796*sin(t),y+r*.796*cos(t),z+.018),
              (x+r*rad*sin(t),y+r*rad*cos(t),z+.018),.00112,4)
    a.rod(W,(x,y,z+.020),(x+r*.679*sin(angle),y+r*.679*cos(angle),z+.020),.0016,5)
    a.pin(M,x,y,z+.019,r*.096,.003)
    a.box(F,(x,y-r*.395,z+.018),(r*.49,.002,.001))


def live(o,a,kind,x,y,z,r):
    a.rod(B,(x,y,z),(x,y,z+.012),r,28)
    a.rod(M,(x,y,z+.012),(x,y,z+.014),r*.957,28)
    a.rod(K,(x,y,z+.014),(x,y,z+.017),r*.912,28)
    o.displays.append(dict(kind=kind,centre=[x,y,z+.018],w=1.81*r,h=1.81*r))


def annunciators(a,x,y,z,n,m,dx=.034,dy=.021):
    bevel(a,B,(x,y,z+.006),(n*dx+.007,m*dy+.006,.012),.003)
    for i in range(n):
        for j in range(m):
            a.box((F,M,M,'ahLime','ahRust',M)[(i+3*j)%6],
                  (x+(i-(n-1)/2)*dx,y+(j-(m-1)/2)*dy,z+.014),(dx*.863,dy*.68,.006))


def row(a,x,y,z,n,step=.039,axis=2):
    for i in range(n):
        xx=x+(i-(n-1)/2)*step
        a.pin(B,xx,y,z,.011,.01,axis)
        if axis==2:
            a.line(W,.003,(xx,y,z+.01),(xx,y+.006,z+.027))
            a.box(F,(xx,y-.017,z+.002),(.018,.002,.002))
        else:
            a.line(M,.003,(xx,y+.01,z),(xx,y+.03,z-.008))
            a.box(F,(xx,y+.002,z+.017),(.018,.002,.002))


def selector(o,a,label,ch,x,y,z,col,angle):
    bevel(a,B,(x,y,z+.006),(.044,.067,.015),.006)
    b=Parts()
    pivot=(x,y,z+.021)
    b.rod(M,pivot,(x,y,z+.059),.006)
    b.pin(col,x-.016,y,z+.058,.012,.032,0)
    b.pin(W,x-.003,y,z+.058,.0126,.006,0)
    o.joint(b,label,ch,pivot,X,radians(angle))


def keybank(a,x,y,z,n,m,dx=.026,dz=.024):
    bevel(a,D,(x,y+.003,z),(dx*n+.018,.01,dz*m+.016),.009,1)
    for i in range(n):
        for j in range(m):
            xx=x+(i-(n-1)*.5)*dx
            zz=z+(j-(m-1)*.5)*dz
            a.box(M if j==0 else B,(xx,y+.012,zz),(dx*.824,.01,dz*.811))
            a.box(W,(xx,y+.017,zz),(dx*.29,.001,dz*.094))


def gauge_strip(a,x,y,z,n,step,r,col=W):
    for i in range(n):
        dial(a,x+step*(i-.5*(n-1)),y,z,r,sin(i*2.17+y*57)*1.92,col)


def fascia(a,s,columns):
    # Curved brow. The knee relief and radio base vary independently.
    a.loft(s.panel,[[(x,b+.012,-.24),(x,b,-.021),(x,b+.012,0),(x,t-.014,0),
                     (x,t,-.017),(x,t-.018,-.264)] for x,b,t in columns])
    for off,r in ((0,.029),(-.245,.018)):
        tube(a,K,r,[(x,t,off) for x,b,t in columns])
    for x,b,t in columns:
        a.pin(M,x*.985,b+.022,0,.003,.003)


def early_panel(o,s,a):
    twelve=o.id=='an12'
    if twelve:
        fascia(a,s,[(-1.232,.612,1.014),(-1.071,.586,1.118),(-.679,.568,1.16),
                    (-.462,.535,1.173),(-.445,.296,1.175),(0,.274,1.192),
                    (.445,.296,1.175),(.462,.535,1.173),(.679,.568,1.16),(1.071,.586,1.118),(1.232,.612,1.014)])
        bevel(a,D,(0,.688,.008),(.865,.792,.022),.03)
        for j in range(4):
            xx=(j-1.5)*.112
            live(o,a,'engine'+str(j+1),xx,1.059,.02,.052)
            for i in (1,2,3,4):dial(a,xx,1.059-i*.108,.02,.045,1.53-j*.27+i*.079)
        for side in SIDES:
            xx=side*.326
            annunciators(a,xx,1.042,.021,4,3)
            for j in range(4):row(a,xx,.954-j*.061,.021,4)
            gauge_strip(a,xx,.654,.021,2,.086,.039)
            bevel(a,K,(side*.219,.394,.036),(.297,.157,.036))
            for j in range(6):a.box(F,(side*.219,.362+.014*j,.056),(.191,.002,.002))
        gauge_strip(a,0,.527,.021,7,.091,.037)
        dial(a,0,.388,.023,.057)
    else:
        fascia(a,s,[(-1.15,.574,.879),(-1.068,.559,1.02),(-.823,.545,1.091),
                    (-.352,.529,1.119),(-.338,.226,1.12),(.332,.227,1.118),(.348,.497,1.118),
                    (.776,.527,1.095),(1.001,.59,1.022),(1.128,.61,.84)])
        bevel(a,D,(0,.68,.007),(.645,.799,.02),.015)
        for i in range(2):
            x=(i-.5)*.113
            live(o,a,'engine'+str(i+1),x,.994,.018,.053)
            for j in range(5):dial(a,x,.889-j*.102,.018,.042,.52-j*.28+i)
        for i in range(3):
            row(a,-.213,.934-i*.069,.018,4)
            annunciators(a,.214,.974-i*.093,.018,4,3)
        for x in (-.251,-.168):a.pin(R,x,1.024,.018,.029,.04)
        for j in range(3):gauge_strip(a,-.216,.701-j*.098,.018,2,.093,.036)
        dial(a,.215,.634,.018,.062)
        row(a,.213,.512,.018,4)
        gauge_strip(a,0,.376,.018,5,.113,.045)
        row(a,0,.271,0,8,.055)
    for sign in SIDES:
        x=sign*s.x
        for j in range(3):
            for i in range(4):
                xx=x+sign*(i-1.5)*(.133 if twelve else .129)
                yy=(1.037 if twelve else .986)-j*(.145 if twelve else .135)
                if i==1 and j in (0,1):
                    live(o,a,'attitude' if j==0 else 'hsi',xx,yy,0,.062)
                elif i==0 and j==2:
                    annunciators(a,xx,yy,0,3,4)
                else:dial(a,xx,yy,0,.052,.26+sin(i*1.2+j*.85)*2)
        row(a,x,.621 if twelve else .601,0,8,.049)
        if twelve:
            a.pin(R,x-sign*.184,.63,.007,.018,.044)
            a.rod(R,(x-sign*.184,.63,.051),(x-sign*.11,.594,.067),.012)
            annunciators(a,sign*1.076,.852,0,4,6)
        else:
            for j in range(2):row(a,sign*1.014,.655+j*.09,0,3)
    o.save(a,'Flight instruments early')


def antei_panel(o,s,a):
    fascia(a,s,[(-1.354,.533,.907),(-1.178,.567,1.042),(-.806,.567,1.143),(-.325,.556,1.195),
                (-.308,.413,1.196),(0,.413,1.218),(.308,.413,1.196),(.325,.556,1.195),
                (.806,.567,1.143),(1.178,.567,1.042),(1.354,.533,.907)])
    bevel(a,D,(0,.81,.005),(.602,.736,.015),.023)
    for i in range(4):
        x=(i-1.5)*.141
        live(o,a,'engine'+str(i+1),x,1.095,.014,.061)
        for j in range(3):dial(a,x,.947-.148*j,.014,.058,.26*i+.18*j)
        row(a,x,.534,.014,3)
    for sign in SIDES:
        for i in range(4):
            for j in range(3):
                x=sign*(.417+i*.168)
                y=1.022-.151*j
                if i==0 and j==1:live(o,a,'attitude',x,y,0,.073)
                elif i==1 and j==2:live(o,a,'hsi',x,y,0,.062)
                elif (i,j)==(3,0):annunciators(a,x,y,0,4,2)
                else:dial(a,x,y,0,.059,-.32+1.4*sin(i+j))
        row(a,sign*.761,.613,0,10,.053)
        dial(a,sign*1.091,.893,0,.05,-1.27)
        for i in range(8):
            a.box((B,M,'ahLime')[i%3],(sign*(.311+i*.083),1.18-.016*i,.026),(.075,.021,.023))
    # Radar viewing hood with rubber eyecup, to port of the compass.
    a.pad(B,(-.21,1.318,-.121),(.278,.247,.266),.063)
    for d,r,col in [(-.052,.142,D),(.032,.134,M),(.051,.124,K),(.078,.098,'ahBrass')]:
        a.rod(col,(-.21,1.317,d),(-.21,1.317,d+.035),r,32)
    a.pin('ahOrange',-.21,1.317,.112,.074,.005)
    a.line(K,.003,(-.28,1.317,.119),(-.14,1.317,.119))
    for sign in SIDES:
        a.rod(K,(-.21+sign*.15,1.31,.02),(-.21+sign*.149,1.412,.02),.013)
    dial(a,-.467,1.268,-.016,.071,.16)
    o.save(a,'Flight instruments Antei')


def propfan_panel(o,s,a):
    fascia(a,s,[(-1.32,.54,.791),(-1.161,.526,.965),(-.862,.546,1.114),
                (-.297,.51,1.122),(0,.469,1.123),(.297,.51,1.122),(.862,.546,1.114),
                (1.161,.526,.965),(1.32,.54,.791)])
    for i,kind in enumerate(('pfd','nav','eng','sys','nav','pfd')):
        x=(i-2.5)*.284
        face(o,a,kind,x,.883,0,.231,.345)
        for j in range(5):a.box(D,(x+.036*(j-2),1.076,.01),(.024,.011,.014))
    for sign in SIDES:
        live(o,a,'attitude',sign*.941,.797,0,.066)
        dial(a,sign*1.124,.751,0,.057,-.45)
        annunciators(a,sign*.987,.94,0,2,2)
        annunciators(a,sign*.507,.623,0,5,3)
        face(o,a,'keys',sign*.194,.601,0,.168,.118)
        row(a,sign*.687,.592,0,4)
    face(o,a,'standby',0,.587,0,.142,.11)
    a.pad(T,(0,1.166,-.025),(.861,.139,.203),.021)
    for i in range(6):a.pin(B,(i-2.5)*.121,1.166,.076,.021,.031)
    for i in range(5):annunciators(a,(i-2)*.122,1.194,.076,2,1,.021)
    o.save(a,'Avionics An70')


def ruslan_panel(o,s,a):
    six=s.engines==6
    mid=.397 if six else .359
    fascia(a,s,[(-1.492,.567,.803),(-1.276,.577,1.095),(-1.129,.546,1.177),(-mid,.546,1.184),
                (-mid+.022,.338,1.184),(0,.31,1.188),(mid-.022,.338,1.184),
                (mid,.546,1.184),(1.129,.546,1.177),(1.276,.577,1.095),(1.492,.567,.803)])
    for sign in SIDES:
        for i in range(4):
            x=sign*(mid+.083+i*.178)
            for j in range(3):
                y=1.011-.159*j
                if i==1 and j<2:live(o,a,('attitude','hsi')[j],x,y,0,.077)
                elif (i,j) in ((1,2),(3,1),(0,2)):annunciators(a,x,y,0,4,3)
                else:dial(a,x,y,0,.063,1.32*cos(i*3+j))
        annunciators(a,sign*.735,1.123,0,9,2,.049,.017)
        annunciators(a,sign*.89,1.176,.032,5,2,.06,.019)
        for i in range(2):dial(a,sign*(1.215+i*.124),.751-.049*i,0,.05,.52)
        row(a,sign*.756,.592,0,8,.065)
    # Linear power tapes here, round instruments on the engineer's board.
    for j in range(s.engines):
        x=(j-(s.engines-1)/2)*(.054 if six else .064)
        bevel(a,B,(x,1.005,.01),(.047,.214,.021),.005)
        for i in range(11):
            a.box(W,(x-.011,.921+i*.016,.022),(.014 if i%5==0 else .007,.002,.002))
        a.box(F,(x+.008,1.004,.023),(.003,.174,.003))
        a.box(O,(x+.008,.982+.008*(j%2),.024),(.017,.009,.004))
    for side in SIDES:
        dial(a,side*(mid-.089),1.013,0,.055,.74)
        annunciators(a,side*(mid-.082),.873,0,3,2)
        bevel(a,B,(side*.115,.755,.015),(.211,.127,.034),.018)
        for i in range(3):a.box(M,(side*.115+.055*(i-1),.756,.034),(.007,.091,.004))
    a.pad(D,(0,1.235,-.028),(.766,.156,.218),.023)
    face(o,a,'standby',.205,1.233,.082,.236,.089)
    for i in range(4):a.pin(B,-.302+i*.091,1.226,.084,.025,.041)
    annunciators(a,-.142,1.274,.084,7,1)
    if six:
        bevel(a,K,(-.161,.518,.021),(.297,.246,.049))
        bevel(a,'ahCRT',(-.161,.518,.047),(.255,.209,.008),.031)
        for k in range(2):
            bevel(a,T,(.156,.45+.135*k,.023),(.246,.125,.044))
            for j in range(7):a.box(F,(.156,.399+.135*k+.015*j,.046),(.203,.002,.002))
    else:
        face(o,a,'nav',-.159,.521,.013,.247,.205)
        live(o,a,'hsi',.152,.522,.016,.128)
    o.save(a,'Flight instruments Mriya' if six else 'Flight instruments Ruslan')


def yoke(o,s,side):
    k=o.id
    label='Left' if side<0 else 'Right'
    x,y,z=side*s.x,s.y,s.z
    a,b=Parts(),Parts()
    col=K if k in ('an8','an12','an22') else M
    def point(u,v,d=0):
        return (x+u,y+v,z+d)
    def rim(path,r):
        tube(b,col,r,[point(u,v) for u,v in path],12)
    def arm(u,v):
        b.rod(col,point(0,0),point(u,v),.021)
    if k=='an8':
        rim([(-.159,.142),(-.181,.094),(-.188,.025),(-.165,-.065),(-.126,-.109),
             (-.067,-.137),(0,-.14),(.067,-.137),(.126,-.109),(.165,-.065),
             (.188,.025),(.181,.094),(.159,.142)],.015)
        for sign in SIDES:
            arm(sign*.178,.049)
            b.pin(D,x+.166*sign,y+.128,z-.019,.028,.039)
        arm(0,-.136)
        b.pin(M,x,y,z-.018,.057,.053)
        b.pin(W,x,y,z+.034,.041,.004)
        for t in (0,2.094,4.189):b.pin(B,x+.046*sin(t),y+.046*cos(t),z+.034,.005,.004)
    elif k=='an12':
        rim([(.18*sin(t),.141*(.295-cos(t))) for t in np.linspace(-2.01,2.01,23)],.017)
        for sign in SIDES:
            arm(sign*.177,.028)
            b.pin(B,x+sign*.159,y+.142,z-.017,.023,.037)
            for j in range(2):b.pin(R if j else M,x+sign*.154+j*.01,y+.142,z+.02,.004,.005)
        b.pin(D,x,y,z-.028,.047,.055)
        b.pin(L,x,y,z+.026,.043,.013)
    elif k=='an22':
        for sign in SIDES:
            rim([(0,0),(sign*.17,-.025),(sign*.194,-.018),(sign*.202,.01),
                 (sign*.195,.064),(sign*.184,.115)],.019)
            b.pad(B,point(sign*.183,.119),(.049,.078,.066),.016)
            b.box(R,point(sign*.181,.143,.034),(.029,.018,.009))
            b.pin(F,x+sign*.183,y+.115,z+.033,.008,.007)
        b.pin(B,x,y,z-.026,.055,.068)
        b.pin(T,x,y,z-.075,.048,.049)
    elif k=='an70':
        b.pad(M,point(0,-.056),(.288,.086,.071),.036)
        for sign in SIDES:
            rim([(.119*sign,-.053),(.15*sign,-.033),(.155*sign,.037),(.153*sign,.117)],.031)
            b.pad(D,point(sign*.139,.115),(.049,.057,.062),.016)
            b.pin(F,x+.132*sign,y+.114,z+.031,.01,.005)
            b.box(K,point(.078*sign,-.029,.036),(.036,.009,.003))
        b.pad(M,point(0,-.012,-.044),(.134,.107,.066),.02)
    else:
        six=k=='an225'
        for sign in SIDES:
            tube(b,K if not six else D,.019 if not six else .024,
                 [point(sign*.175*sin(t),.175*(.388-cos(t))) for t in np.linspace(0,1.398,13)],12)
            rim([(.172*sign,.032),(.174*sign,.099),(.163*sign,.164)],.022 if six else .019)
            b.pad(B if not six else D,point(sign*.161,.161),(.049,.058,.063),.016)
            b.pin(W,x+.166*sign,y+.166,z+.033,.007,.004)
            b.box(R,point(.139*sign,.18),(.014,.007,.017))
        b.pad(D,point(0,-.025),(.146,.195,.083),.054)
        b.pad(K if six else W,point(0,-.026,.041),(.121,.151,.015),.037)
        if six:b.pin(M,x,y,z+.048,.016,.004)
        else:
            for i in range(9):b.box(M,point(0,-.077+i*.013,.05),(.089,.0014,.002))
    slide={'an8':.047,'an12':.054,'an22':.061,'an70':.083,'an124':.067,'an225':.066}[k]
    if k=='an70':
        # Panel mounted, telescopic column.
        b.pin(D,x,y,z-.335,.036,.296)
        for i in range(8):b.pin(B,x,y,z-.293+.022*i,.047,.013)
        a.pin(K,x,y,.04,.052,.031)
    else:
        # Column and control head travel together on a fore/aft track.
        c={'an8':G,'an12':K,'an22':T,'an124':M,'an225':M}[k]
        radius={'an8':.039,'an12':.048,'an22':.067,'an124':.043,'an225':.048}[k]
        b.pin(B,x,y,z-.117,.027,.112)
        a.box(B,(x,.021,z-.245),(.186,.042,.396))
        a.box(K,(x,.044,z-.245),(.127,.006,.319))
        # A sliding bearing cap encloses the shaft. It stays clear of
        # the rolling wheel, whose grip must pass in front of the column.
        a.pin(c,x,.049,z-.249,radius,y-.089,1)
        a.pin(D,x,y-.088,z-.249,min(.058,radius*1.12),.065,1)
        a.pin(c,x,y-.048,z-.249,radius,.065,1)
        # Hollow guide sleeve for the two-axis head.
        guide=[]
        for t in np.linspace(0,tau,19):
            guide.append([(x+r*cos(t),y+r*sin(t),zz) for r,zz in
                          ((.032,z-.215),(.052,z-.215),(.052,z-.149),(.032,z-.149))])
        for p,q in zip(guide,guide[1:]):a.loft(B,[p,q])
        if k in ('an124','an225'):
            a.loft(D,[[ (x+r*cos(t),v,z-.249+r*sin(t)) for t in np.arange(18)*tau/18]
                      for v,r in ((.048,.116),(.081,.117),(.117,.104),(.149,.073),(.161,.047))])
            for j in range(12):
                a.pin(B,x,.467+j*.024,z-.249,.053,.014,1)
        else:
            for j in range(5):a.pin(L,x,.063+.024*j,z-.249,radius+.016-.002*j,.021,1)
            for h in (.239,.586):a.pin(M,x,h,z-.249,radius+.003,.022,1)
    o.joint(b,label+' wheel','ailerons',(x,y,z),Z,
            -radians({'an8':57,'an12':61,'an22':52,'an70':43,'an124':54,'an225':55}[k]),(0,0,slide))
    o.save(a,'Pedestal '+label+' column')


def pedals(o,s,side):
    k=o.id
    label='Captain' if side<0 else 'Copilot'
    width,height,spacing,travel,at,style={
        'an8':(.137,.098,.152,14,-.058,'tube'),
        'an12':(.128,.175,.158,16,-.072,'pan'),
        'an22':(.151,.187,.173,18,-.121,'cast'),
        'an70':(.126,.159,.161,13,-.083,'grid'),
        'an124':(.145,.168,.163,15,-.11,'square'),
        'an225':(.156,.152,.167,15,-.109,'skin')}[k]
    a=Parts()
    for sign in SIDES:
        x=side*s.x+sign*spacing
        h,z=.224,at
        b=Parts()
        ax=(x,.064,z-.075)
        a.box(K,(x,.018,z+.101),(width+.041,.029,.405))
        for i in range(7):a.box(D,(x,.034,z+i*.038),(width,.003,.009))
        for u in SIDES:
            xx=x+u*width*.59
            a.box(M,(xx,.037,z-.075),(.013,.068,.037))
            b.rod(G if k=='an8' else M,(x+u*width*.32,ax[1],ax[2]),(x+u*width*.4,h,z),.009)
        b.pin(D,x-width*.51,ax[1],ax[2],.015,width*1.02,0)
        if style=='tube':
            b.pin(B,x-width*.5,h,z,.024,width,0)
            b.pin(M,x-width*.45,h-.088,z-.038,.012,width*.9,0)
            for u in SIDES:b.rod(G,(x+u*.047,h,z),(x+u*.052,h-.088,z-.038),.009)
        elif style in ('grid','square'):
            # Through-apertures framed by two webs, a bridge and a heel bar.
            for j in (-1,0,1):
                b.box(D,(x+j*(width*.5-.009),h+.019,z),(.017,height*.732,.025))
                b.box(B,(x,h+.017+j*height*.34,z),(width,.019,.027))
            b.pin(M,x-width*.5,h-height*.482,z+.014,.012,width,0)
            if style=='grid':
                for u in SIDES:
                    b.box(B,(x+u*width*.385,h-.042,z+.009),(.019,.064,.022))
                for i in range(6):b.box(F,(x+(i-2.5)*.018,h+.072,z+.014),(.004,.017,.002))
            else:
                bevel(b,D,(x,h-.053,z+.011),(width,.048,.027))
                b.pin(B,x-.066,h-.08,z+.016,.015,.132,0)
        else:
            bevel(b,'ahBrass' if style=='skin' else M,(x,h,z),(width,height,.026),.02)
            bevel(b,'ahOak' if style=='skin' else K,(x,h+.018,z+.016),(width-.018,height-.057,.014),.011)
            b.pin(D,x-width*.42,h-height*.345,z+.025,.016,width*.84,0)
            if style=='cast':
                for i in range(6):b.box(D,(x,h-.024+i*.017,z+.024),(.101,.004,.004))
                for v in SIDES:b.pin(F,x+.061*v,h+.03,z+.013,.004,.004)
            elif style=='skin':
                for u in SIDES:b.rod(L,(x+u*.063,h-.013,z+.025),(x+u*.063,h+.065,z+.025),.004)
            else:b.rod(M,(x-.029,h+.09,z),(x+.029,h+.09,z),.009)
        o.joint(b,label+(' port pedal' if sign<0 else ' starboard pedal'),
                'rudder',ax,X,-sign*radians(travel))
    o.save(a,'Pedestal '+label+' floor')


def quadrant(o,s,a):
    k=o.id
    old=k in ('an8','an12')
    n=s.engines
    # Grip geometry and spacing from the column, engine group and grips
    # visible in each photograph. On the early transports each pilot has
    # an outboard bank, freeing the central access to the glazed nose.
    z,h,span,rise,rest,travel,col={
        'an8':(.754,.502,.064,.166,31,61,L),
        'an12':(.707,.531,.051,.152,30,60,K),
        'an22':(.593,.572,.049,.173,29,56,'ahCream'),
        'an70':(.537,.593,.057,.132,26,52,O),
        'an124':(.521,.574,.058,.19,34,64,W),
        'an225':(.546,.597,.05,.217,32,62,O)}[k]
    if old:
        bevel(a,s.panel,(0,.351,.132),(.591,.088,.26),.029,1)
        for side in SIDES:
            a.box(B,(side*.246,.192,.052),(.035,.292,.073))
            a.pad(s.panel,(side*(s.w-.216),.231,.658),(.301,.459,1.059),.039,1)
        if k=='an12':
            for side in SIDES:a.pad(B,(side*.148,.413,.183),(.245,.043,.132),.015,1)
    else:
        wide=.316 if n==6 else (.301 if k=='an70' else .287)
        far={'an22':1.146,'an70':1.326,'an124':1.474,'an225':1.552}[k]
        a.loft(s.panel,[[ (u,v+.259,q) for u,v in arc(2*wd,.506,.055)]
                        for q,wd in ((.049,wide*.89),(.341,wide),(.829,wide),
                                     (far-.13,wide*.934),(far,wide*.685))])
        for side in SIDES:
            a.rod(D,(side*(wide-.012),.479,.292),(side*(wide-.012),.479,far-.134),.018)
            keybank(a,side*.16,.512,.177,4,6)
        if k=='an70':
            for side in SIDES:
                a.pad(T,(side*.201,.531,.903),(.154,.101,.182),.065,1,.027)
                keybank(a,side*.194,.516,.445,3,6)
            for j in range(5):
                a.pin(O,(j-2)*.045,.516,.853,.013,.026,1)
            row(a,0,.513,1.077,9,.046,1)
            a.rod(M,(-.155,.527,1.273),(.155,.527,1.273),.024)
        elif k=='an22':
            keybank(a,0,.513,.942,9,5,.034)
            a.pin(R,.218,.514,.912,.022,.073,1)
            for j in range(4):a.box('ahCream',(.096+j*.049,.552,.38),(.026,.078,.034))
            a.pin(D,0,.513,.811,.026,.037,1)
        else:
            for j in range(n):
                x=(j-(n-1)/2)*span
                a.box(D,(x,.519,.881),(.037,.021,.058))
                a.box(O,(x,.533,.899),(.025,.02,.018))
            for i in range(4):
                a.box(W if n==6 else B,(.168,.54,.958+i*.061),(.105,.057,.047))
                a.box(R,(.168,.571,.958+i*.061),(.079,.006,.019))
            row(a,-.088,.514,1.066,6,.04,1)
            bevel(a,B,(-.062,.527,1.222),(.217,.026,.147),.019,1)
            a.pin('ahRust',-.086,.541,1.219,.045,.029,1)
            a.line(K,.011,(-.086,.57,1.219),(-.093,.606,1.198))
            a.pin(R,0,.367,far-.011,.027,.042)
    for side in SIDES if old else (0,):
        xc=side*(s.w-.211) if old else (-.046 if k=='an22' else 0)
        b=Parts()
        a.pad(D,(xc,h-.077,z),(n*span+.029,.091,.316),.022,1)
        for i in range(n):
            x=xc+(i-(n-1)/2)*span
            a.box(K,(x,h-.028,z),(.021,.007,.28))
            if i==0 or i==n-1:
                for j in range(9):a.box(W,(x+.019,h-.024,z+(j-4)*.03),(.011,.002,.002))
            angle=radians(rest)
            length=rise
            if n==6 and i in (0,5):length-=.036
            yy,zz=h+length*cos(angle),z+length*sin(angle)
            b.rod(M,(x,h,z),(x,yy,zz),.009 if n==6 else .011)
            b.pin(D,x-.015,h,z,.018,.03,0)
            if k=='an8':
                b.pad(col,(x,yy,zz),(.049,.036,.081),.014,0)
            elif k=='an12':
                b.pin(K,x-.019,yy,zz,.022,.038,0)
                b.pin('ahCream',x-.006,yy,zz,.023,.012,0)
                b.line(M,.005,(x,h+.032,z),(x,yy-.016,zz-.026))
            elif k=='an22':
                b.pad(col,(x,yy,zz),(.037,.041,.051),.008,0)
                b.box(G,(x,yy+.019,zz),(.01,.006,.015))
            elif k=='an70':
                b.pin(O,x-.024,yy,zz,.032,.048,0)
                b.pin('ahBrass',x-.01,yy,zz,.033,.006,0)
                b.box(M,(x,yy-.039,zz),(.027,.056,.023))
            else:
                b.pin(col,x-span*.405,yy,zz,.029,span*.81,0)
                b.pin(D,x-.013,yy,zz+.024,.005,.026,0)
                b.rod(B,(x,h+.03,z+.018),(x,yy-.026,zz+.006),.006)
            # End faces of the lever spindles. Four different sections:
            # early sleeve, squared Antei, D-27 and staggered D-18 banks.
            edge={'an8':.0245,'an12':.019,'an22':.0185,'an70':.024}.get(k,span*.405)
            for end in SIDES:
                b.pin(B,x+end*edge,yy,zz,.010,end*.0019,0)
                b.pin(M,x+end*(edge+.0018),yy,zz,.004,end*.0011,0)
            b.pin(M,x-.006,yy,zz,.031 if k=='an70' else .021,.012,0)
        o.joint(b,('Left ' if side<0 else 'Right ' if side else '')+'power bank','power',
                (xc,h,z),X,-radians(travel))
    # The raised flap gate is on the starboard portion of the pedestal.
    if old:
        if k=='an8':
            selector(o,a,'Flap switch','flaps',.276,.487,.041,W,48)
        else:
            # Covered lever on the starboard edge of the central board.
            a.box(B,(.388,.465,.036),(.064,.116,.025))
            b=Parts()
            b.rod(M,(.388,.47,.054),(.388,.494,.097),.006)
            b.pin('ahCream',.364,.494,.097,.013,.048,0)
            b.pin(D,.38,.494,.097,.014,.016,0)
            o.joint(b,'Flap switch','flaps',(.388,.47,.054),X,radians(61))
    else:
        # Round cream grip beside the Antei quadrant, low guarded
        # selector on the propfan, wide paddles on the two jet consoles.
        x,q,sweep={'an22':(.139,.589,41),'an70':(.195,.697,32),
                   'an124':(.196,.57,50),'an225':(.224,.62,52)}[k]
        b=Parts()
        pv=(x,.566,q)
        a.box(B,(x,.53,q),(.045,.035,.167))
        if k=='an22':
            b.rod(M,pv,(x,.714,q-.05),.009)
            b.pin('ahCream',x,.706,q-.05,.022,.037,1)
        elif k=='an70':
            b.rod(D,pv,(x,.641,q-.017),.008)
            b.pad(M,(x,.646,q-.017),(.094,.019,.05),.008,1)
            b.box(W,(x,.656,q-.017),(.078,.003,.019))
        else:
            grip=.718 if n==6 else .687
            b.rod(M,pv,(x,grip,q-.049),.009)
            b.pad(O if n==6 else W,(x,grip,q-.049),(.069 if n==6 else .105,.022,.043),.009,1)
            if n==6:b.pin(W,x-.013,grip,q-.05,.014,.026,0)
        o.joint(b,'Flap gate','flaps',pv,X,radians(sweep))
    o.save(a,'Pedestal '+s.deck.split()[0]+' quadrant')


def place(a,x,z,side):
    # Wall-mounted desks and swivel seats are built in their own frame.
    if not side:
        for verts,_ in a.groups.values():verts[:]=[(x+u,v,z+t) for u,v,t in verts]
    else:
        for verts,_ in a.groups.values():verts[:]=[(x-side*t,v,z+side*u) for u,v,t in verts]


def chair(o,s,x,z,side=0,role='pilot'):
    k=o.id
    a=Parts()
    pilot=role=='pilot'
    old=k in ('an8','an12')
    w=(.476 if old else .517) if pilot else .439
    h={'an8':.658,'an12':.681,'an22':.776,'an70':.821,'an124':.737,'an225':.808}[k]
    if not pilot:h*=.83
    col=s.cushion if pilot else ('ahCream' if old else H)
    y=.461 if pilot else .416
    if pilot:
        for sign in SIDES:
            a.box(D,(sign*.186,.036,0),(.057,.064,.708))
            a.box(M,(sign*.186,.074,0),(.031,.021,.659))
            for j in range(9):a.pin(B,sign*.186,.085,j*.064-.255,.007,.003,1)
            a.rod(M,(sign*.186,.086,-.143),(sign*.186,y-.128,.111),.026)
            a.rod(D,(sign*.186,.091,.147),(sign*.186,y-.121,-.148),.021)
    else:
        a.pin(M,0,.01,0,.179,.043,1)
        a.pin(D,0,.052,0,.063,y-.168,1)
    a.pad(B,(0,y-.112,0),(w+.013,.066,.478),.045,1)
    a.pad(col,(0,y-.041,-.016),(w,.104,.482),.065,1,.019)
    if old or k=='an22':
        a.pad(G if k=='an8' else D,(0,y+h*.458,.264),(w+.019,h,.052),.034)
    a.loft(col,[[(u,y+v*h,.192+v*.104+t) for u,t in arc(w*c,.133,.044)]
                for v,c in ((-.058,.943),(.121,.996),(.411,1),(.774,.95),(.954,.814),(1,.708))])
    if pilot:
        a.pad(s.cushion,(0,y+h+.015,.287),(.361,.183,.154),.053,2,.018)
        for sign in SIDES:
            xx=sign*(w*.5+.021)
            a.rod(M,(xx,y-.066,.134),(xx,y+.227,.112),.017)
            a.pad(B,(xx,y+.228,.006),(.058,.067,.354),.024,1)
            a.pad(M if old else W,(xx,y+.193,.024),(.052,.018,.303),.009,1)
            a.rod(D,(xx,y-.078,.198),(xx,y+h*.79,.32),.013)
    for sign in SIDES:
        # Webbing over the upholstery and lap sections, with metal slides.
        u=sign*.102
        path=[(u,y+h*.91,.217),(u,y+h*.793,.19),(u,y+h*.515,.151),
              (u*.84,y+.13,.065),(u*.31,y+.066,-.058)]
        rows=[]
        for xx,v,t in path:
            rows.append([(xx+i*.023,v,t+j*.004) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))])
        a.loft(F if k!='an70' else 'ahSand',rows)
        a.box(M,(u,y+h*.515,.145),(.057,.033,.007))
        a.box(D,(u,y+h*.515,.14),(.036,.019,.005))
        a.loft(B,[[(xx,yy+i*.004,zz+j*.024) for i,j in ((1,1),(-1,1),(-1,-1),(1,-1))]
                  for xx,yy,zz in ((sign*w*.493,y+.004,.034),(sign*.144,y+.044,-.036),
                                   (sign*.016,y+.062,-.064))])
    a.pin(M,0,y+.061,-.094,.036,.04)
    a.box(R,(0,y+.061,-.097),(.032,.019,.012))
    if k=='an225':
        for i in range(7):
            for j in range(5):
                t=.172+j*.128
                a.pin('ahSand',(i-3)*.055,y+t*h,.121+t*.104,.006,.006)
    elif k=='an124':
        for i in (-1,0,1):a.rod('ahCream',(i*.109,y+.048,.123),(i*.109,y+h*.819,.213),.004)
    elif k=='an70':
        a.pad('ahSteelBlue',(0,y+h*.379,.331),(w*.911,h*.876,.051),.061)
    elif k=='an8':
        a.pad(G,(0,y+h,.365),(.413,.26,.047),.051)
    place(a,x,z,side)
    o.chairs.append((x,z))
    o.save(a,'Station '+role+' '+str(len(o.chairs)))


def fan(a,x,y,z):
    a.pin(D,x,y,z-.112,.051,.121)
    for i in range(3):
        t=i*tau/3
        u,v=cos(t),sin(t)
        a.loft(K,[[(x+u*d-v*c,y+v*d+u*c,z+b) for c,b in
                   ((-r,-.006),(r,-.006),(r,.006),(-r,.006))]
                  for d,r in ((.016,.014),(.063,.032),(.107,.021),(.116,.006))])
    a.pin(B,x,y,z-.009,.031,.035)


def flight_shell(o,s):
    k=o.id
    old=k in ('an8','an12')
    a=Parts()
    w,h,end=s.w,s.h,s.aft
    shoulder=h-.289
    floor='ahFloor' if k not in ('an22','an225') else 'ahNight'
    a.box(floor,(0,-.045,(end-.615)*.5),(2*w,.09,end+.615))
    bevel(a,s.liner,(0,.548,-.588),(1.69*w,1.095,.078),.088)
    a.box(s.liner,(0,h+.016,(end+.059)*.5),(w*1.646,.061,end-.059))
    # Distinct trapezoidal front panes and swept corner panes.
    top=s.crown
    sill=1.104 if old else 1.132
    eyebrow=.27 if k=='an8' else .492 if old else .411 if k=='an22' else .648
    for side in SIDES:
        edge=side*(w-.017)
        for u,v in ((.776,.94),(.929,.971)):
            a.rod(B,(side*w*u,.158,-.369),(side*w*v,.179,.568),.011)
        a.loft(s.liner,[[ (side*(ww+d),v,zz) for v,d in ((.002,-.051),(.002,.018),
                          (yy,.018),(yy,-.051))] for ww,yy,zz in
                         ((w*.814,sill,-.587),(w-.02,.994,.094),(w,.98,1.42),(w,.98,end))])
        a.loft(s.liner,[[ (side*(w+d),y,zz) for d,y in
                          ((-.057,.936),(.004,.936),(.004,shoulder),(-.057,shoulder))]
                        for zz in (1.412,end)])
        # Three convex strips give the shoulder a closed front reveal.
        shoulder_rows=[(.955,shoulder-.014),(.912,shoulder+.107),(.862,h-.094),(.793,h-.018)]
        for (u,v),(uu,vv) in zip(shoulder_rows,shoulder_rows[1:]):
            a.loft(s.liner,[[(side*w*xx,yy,q) for xx,yy in
                              ((u,v),(u+.051,v+.021),(uu+.051,vv+.021),(uu,vv))]
                             for q in (.071,end)])
        a.rod(M,(edge,.966,.069),(edge,.966,1.427),.038)
        a.rod(s.liner,(edge,top,.079),(edge,shoulder,1.44),.043)
        for zz,lean in ((.087,.154),(.833 if old else .948,-.042),(1.397,.007)):
            a.rod(s.liner,(edge,.979,zz),(edge,top,zz+lean),.033)
            a.rod(D,(edge-side*.024,.979,zz),(edge-side*.024,top,zz+lean),.009)
        a.rod(D,(edge,.924,.207),(edge,.924,.87),.019)
        # Forward frame follows the sloping nose instead of a flat wall.
        def wind(u,d):
            return (side*w*u*(1-.082*d),sill+(top-sill)*d-.107*u**5,
                    -.571+s.rake*d+.671*u**5)
        for d in (0,1):
            tube(a,s.liner,.035,[wind(u,d) for u in np.linspace(0,1,16)])
        for u in ((s.frame,.754,.987) if old else (s.frame,.963)):
            a.rod(s.liner,wind(u,0),wind(u,1),.034)
            a.rod(K,wind(u-.019,0),wind(u-.019,1),.009)
        a.rod(s.liner,wind(.985,1),(edge,top,.249),.038)
        a.rod(s.liner,wind(.985,0),(edge,.972,.084),.041)
        # Inner overhead cheeks and pleated sun shades.
        a.loft(s.liner,[[ (side*w*u,y,zz) for u,y in
                          ((.319,top+.051),(.915,top-.054),(.945,top+.019),(.34,top+.207))]
                        for zz in (-.183,.239)])
        curtain='ahViolet' if k in ('an12','an22') else s.liner
        for i in range(6):
            a.rod(curtain,(side*(.751+i*.067),top-.002,.08),
                  (side*(.769+i*.069),top+.033,.487),.041)
        if not old:
            a.pad(s.panel,(side*(w-.218),.295,.554),(.349,.579,1.037),.047,1,.014)
            for i in range(4):
                xx=side*(w-.208)
                row(a,xx,.587,.249+i*.069,4,.049,1)
            keybank(a,side*(w-.213),.585,.747,5,4)
            a.pin(D,side*(w-.214),.588,.924,.053,.038,1)
            a.pin(M,side*(w-.214),.621,.924,.021,.081,1)
            if side<0:
                b=Parts()
                xx=side*(w-.218)
                zz=.569
                bevel(a,K,(xx,.591,zz),(.115,.012,.084),.009,1)
                b.pad(D,(xx,.615,zz),(.073,.016,.052),.006,1)
                for step in (-1,0,1):b.box(F,(xx,.624,zz+step*.012),(.048,.003,.004))
                o.joint(b,'Roll trimmer' if k=='an22' else 'Pitch trimmer',
                        'roll_trim' if k=='an22' else 'trim',(xx,.615,zz),
                        Z if k=='an22' else X,radians(12))
        else:
            # Sidewall trim handwheel behind the engine controls.
            a.pin(D,side*(w-.064)-.012,.612,1.023,.124,.024,0)
            b=Parts()
            xx=side*(w-.113)
            b.pin(K,xx-.018,.612,1.023,.12,.036,0)
            b.pin(M,xx-.02,.612,1.023,.026,.04,0)
            for i in range(8):
                b.pin(B,xx-.02,.612+.114*cos(i*pi/4),1.023+.114*sin(i*pi/4),.013,.04,0)
            b.box(W,(xx,.712,1.023),(.042,.024,.009))
            o.joint(b,'Trim '+('port' if side<0 else 'starboard'),'trim',(xx,.612,1.023),X,.84)
        if k in ('an12','an22','an124','an225'):
            fan(a,side*(.709 if k=='an22' else .371),top-.073,-.184)
        if k in ('an124','an225'):
            for i in range(6):
                a.rod('ahBlue',(side*(w-.247-i*.047),.833,1.488+.021*(i%2)),
                      (side*(w-.217-i*.059),h-.179,1.483+.021*(i%2)),.036)
        a.box('ahCoal',(side*(w*.5+.224),.936,end-.025),(w-.421,1.894,.063))
        a.box(s.liner,(side*.422,.978,end-.053),(.068,1.986,.086))
    a.rod(s.liner,(0,sill,-.571),(0,top,-.571+s.rake),.029)
    a.box(s.liner,(0,h-.105,end-.04),(2*w,.229,.086))
    a.box(D,(0,.938,end+.017),(.809,1.87,.047))
    a.box(M,(-.293,.874,end-.017),(.137,.034,.063))
    a.pad(s.panel,(0,top+.079,.007),(1.284,.154,.521),.053,1)
    a.pad(s.panel,(0,h-.159,.781),(1.173,.161,1.214),.064,1)
    for sign in SIDES:
        xx=sign*.39
        annunciators(a,xx,top+.036,.269,7,2,.043,.021)
        row(a,xx,top+.103,.269,7,.047)
    if k=='an12':
        gauge_strip(a,0,top+.076,.269,4,.089,.041)
    elif k=='an22':
        annunciators(a,0,top+.073,.269,8,4,.043)
    else:
        row(a,0,top+.077,.269,8,.042)
    for j in range(4 if old else 6):
        for i in range(9 if old else 12):
            xx=(i-(4 if old else 5.5))*.083
            zz=.419+j*.123
            a.box(B,(xx,h-.247,zz),(.057,.019,.081))
            a.pin(M,xx,h-.271,zz,.011,.019,1)
            if i%4==1:a.box(R,(xx,h-.26,zz-.027),(.042,.016,.013))
    o.save(a,'Flight deck frames')
    b=Parts()
    # Independent controls at the overhead switch bank.
    for i,(ch,col) in enumerate((('light',W),('display','ahLime'),('gear',M))):
        xx=(-.205+i*.205)
        b.box(B,(xx,top-.032,.271),(.178,.091,.053))
        selector(o,b,'Switch '+ch,ch,xx,top-.032,.299,col,-49)
    o.save(b,'Avionics overhead')


def crew_stations(o,s):
    k=o.id
    jets=k in ('an124','an225')
    old=k in ('an8','an12')
    # Build at a local wall with printed faces +Z, then rotate the assembly.
    for sign in SIDES:
        port=sign<0
        a=Parts()
        length=s.aft-1.75
        loc=1.617+length*.5
        x=sign*(s.w-.164)
        w=length/2
        bevel(a,s.panel,(0,1.186,-.051),(length,.953,.105),.042)
        bevel(a,'ahOak' if jets else s.panel,(0,.728,.2),(length,.064,.516),.034,1)
        for i in SIDES:
            a.box(D,(i*(w-.091),.351,.109),(.071,.703,.249))
            a.box(M,(i*(w-.022),1.201,.005),(.018,.893,.016))
        if port:
            n=3 if jets else 2
            for j in range(n):
                xx=(j-(n-1)/2)*length*.29
                for i in range(3 if not jets else 4):
                    yy=1.076+i*.137
                    bevel(a,D,(xx,yy,.032),(length*.264,.118,.063))
                    annunciators(a,xx,yy,.064,4,2,.024)
                    for u in SIDES:
                        a.pin(B,xx+u*length*.093,yy,.064,.026,.046)
                        a.pin(F,xx+u*length*.093,yy,.111,.007,.003)
                row(a,xx,.946,.004,5)
            a.box(C,(0,.762,.256),(.299,.006,.282))
            for j in range(9):a.box(H,(0,.766,.164+j*.022),(.233,.002,.0014))
            tube(a,B,.011,[(-.16,.761,.11),(-.214,.873,.079),(-.147,.899,.064),(-.078,.919,.049)])
            a.pin(M,-.08,.92,.046,.028,.067)
        elif jets:
            # Six engine lanes on Mriya, four on Ruslan. The aft portion
            # is the services desk rather than a duplicated engine panel.
            section=1.27 if s.engines==6 else 1.076
            x0=-w+section/2+.073
            pitch=section/s.engines
            for j in range(s.engines):
                xx=x0+(j-(s.engines-1)*.5)*pitch
                dial(a,xx,1.431,.004,.074,.682+j*.096)
                for i in range(4):dial(a,xx,1.258-i*.117,.004,.05,.81*sin(i+.271*j))
                annunciators(a,xx,1.563,.003,4,2)
                a.box(K,(xx,.774,.163),(.117,.027,.136))
                a.pin(R,xx,.785,.169,.026,.021,1)
                row(a,xx,.761,.331,3,.041,1)
            # Paired return at the forward end of the engineer station.
            # Its face is normal to Z, unlike the fixed gauges on the wall.
            strip=Parts()
            bevel(strip,s.panel,(x-.239,1.186,1.586),(.491,.829,.082),.034)
            for j in range(s.engines):
                xx=x-.239+(j%2-.5)*.199
                yy=1.42-(j//2)*.198
                live(o,strip,'engine'+str(j+1),xx,yy,1.628,.081)
            annunciators(strip,x-.239,.874,1.628,7,3,.052)
            o.save(strip,'Avionics engineer return')
            xx=x0+section*.5+(length-section)*.46
            for j in range(5):
                yy=.883+.142*j
                gauge_strip(a,xx,yy,.005,4,.139,.052)
                row(a,xx,yy+.064,.005,9,.056)
            keybank(a,xx,.762,.26,7,5,.043,.037)
        elif k=='an70':
            bevel(a,D,(0,1.302,.023),(.982,.423,.054))
            for j in SIDES:
                bevel(a,'ahNight',(j*.221,1.295,.057),(.391,.304,.019))
                annunciators(a,j*.221,1.111,.057,7,1)
                row(a,j*.217,.95,.003,7,.046)
                keybank(a,j*.203,.763,.217,7,5)
        else:
            n={'an8':3,'an12':4,'an22':5}[k]
            for i in range(n):
                xx=(i-(n-1)/2)*length*.82/n
                gauge_strip(a,xx,1.427,.002,2,.105,.043)
                for j in range(3):row(a,xx,1.285-j*.098,.003,4,.047)
                annunciators(a,xx,.949,.005,4,3)
                a.pin(B,xx,.766,.234,.041,.039,1)
                a.pin(M,xx,.805,.234,.017,.009,1)
                if old:a.box(R,(xx,.791,.118),(.074,.045,.053))
        place(a,x,loc,sign)
        o.save(a,'Avionics '+('navigation desk' if port else 'flight engineer'))
        for zz in ([loc-length*.237,loc+length*.237] if jets else [loc]):
            chair(o,s,x-sign*.828,zz,sign,'radio' if port else 'systems')


def glazed_nose(o,s):
    # Independent lower station forward of the pilot panel, offset in Y.
    k=o.id
    r={'an8':.826,'an12':.89,'an22':1.021}[k]
    z=-2.205 if k!='an22' else -2.478
    a=Parts()
    a.pad('ahFloor',(0,.029,z),(2*r,.065,1.786),.156,1)
    for side in SIDES:
        xx=side*r
        a.pad(s.liner,(xx,.636,z),(.062,1.202,1.785),.037,0)
        a.rod(M,(xx,1.202,z+.869),(xx*.78,1.602,z-.756),.039)
        a.pad(s.panel,(xx*.839,.423,z+.043),(.273,.849,1.543),.041,0)
        for j in range(3):keybank(a,xx*.824,.856,z-.508+j*.527,4,4)
    front=z-.825
    trim='ahRust' if k=='an12' else s.panel
    for h,v,depth in ((.788,r,front),(.788,r*.681,front-.368),(.788,r*.383,front-.557)):
        tube(a,trim,.027,[(v*cos(t),h+.765*v/r*sin(t),depth) for t in np.linspace(0,tau,40)])
    n={'an8':7,'an12':8,'an22':10}[k]
    for t in np.arange(n)*tau/n:
        tube(a,trim,.024,[(v*cos(t),.788+.765*v/r*sin(t),depth)
                          for v,depth in ((r,front),(r*.681,front-.368),(r*.383,front-.557))])
    a.rod(D,(-r,.402,front),(r,.402,front),.024)
    # Map table with shade and instruments to the navigator's left.
    a.pad(B,(-r*.556,.914,z-.629),(.635,.398,.142),.031)
    gauge_strip(a,-r*.556,1.002,z-.555,4,.135,.057)
    dial(a,-r*.384,.856,z-.552,.055,.47)
    row(a,-r*.645,.852,z-.552,5)
    a.pad(s.panel,(-r*.407,.686,z-.458),(.821,.061,.469),.022,1)
    a.box('ahCream',(-r*.317,.719,z-.415),(.341,.004,.23))
    a.rod(M,(r*.391,1.572,z-.621),(r*.391,1.203,z-.621),.036)
    a.pin(D,r*.391,1.183,z-.743,.086,.346)
    a.pin(K,r*.391,1.183,z-.408,.059,.052)
    a.pin('ahCRT',r*.391,1.183,z-.358,.041,.004)
    a.pad(s.liner,(0,1.633,z),(r*1.67,.078,1.722),.093,1)
    a.box(s.liner,(0,.823,z+.88),(r*1.956,1.624,.052))
    for side in SIDES:
        a.rod(M,(0,1.614,z-.791),(side*r*.78,1.614,z-.791),.029)
    first=len(o.meshes)
    o.save(a,'Avionics lower navigator')
    chair(o,s,.096,z+.268,0,'navigator')
    for e in o.meshes[first:]:e['qo'][1]-=.805
    return z


BULK=6.72


def porthole(a,m,x,y,z,hh,hw,r,side):
    # Solid wall panel with an actual through-hole. The outer points
    # follow the rectangle continuously, including its four corners.
    ts=sorted([i*tau/20 for i in range(20)]+
              [np.arctan2(j*hh,i*hw)%tau for i in SIDES for j in SIDES])
    rings=[]
    rim=[]
    for t in ts:
        dy,dz=sin(t),cos(t)
        reach=min(hh/max(abs(dy),1e-6),hw/max(abs(dz),1e-6))
        rim.append((x-side*.032,y+r*dy,z+r*dz))
        rings.append([(x+side*d,y+rad*dy,z+rad*dz) for d,rad in
                      ((-.026,r),(-.026,reach),(.046,reach),(.046,r))])
    for p,q in zip(rings,rings[1:]+rings[:1]):a.loft(m,[p,q])
    tube(a,M,.018,rim+rim[:1],7)


def shell_course(o,s):
    k=o.id
    w,h=s.width*.5,s.height
    step=s.length/s.bays
    z=BULK+step*.5
    a=Parts()
    low,high,belt,deck={
        'an8':(G,'ahOlive',.62,'ahFloor'),
        'an12':('ahRust','ahCream',.492,'ahFloor'),
        'an22':('ahFloor','ahCream',.591,'ahFloor'),
        'an70':('ahPale','ahPale',.529,'ahFloor'),
        'an124':(G,F,.488,'ahFloor'),
        'an225':('ahGreen','ahCream',.503,'ahFloor')}[k]
    shoulder=h*belt
    a.box(deck,(0,-.064,z),(2*w,.128,step))
    a.box(D,(0,.002,z-step*.487),(w*2,.004,.013))
    corners={'an8':.488,'an12':.496,'an22':.694,'an70':.449,'an124':.619,'an225':.627}
    crown=w*corners[k]
    if k=='an70':
        half=[(w,shoulder),(w*.984,h*.678),(w*.803,h*.887),(crown,h)]
    else:
        half=[(crown+(w-crown)*cos(t),shoulder+(h-shoulder)*sin(t))
              for t in np.linspace(0,pi/2,11)]
    curve=[(-x,y) for x,y in half]+list(reversed(half))
    # Closed, thin courses instead of triangle fans across a concave crown.
    for (x1,y1),(x2,y2) in zip(curve,curve[1:]):
        a.loft(high,[[(x1,y1,u),(x2,y2,u),(x2*1.017,y2+.052,u),(x1*1.017,y1+.052,u)]
                     for u in (z-step*.5,z+step*.5)])
    for side in SIDES:
        x=w*side
        if k in ('an8','an12','an22'):
            mid=shoulder*(.696 if k!='an22' else .645)
            porthole(a,low if k!='an22' else high,x,mid,z,.316,step*.5,
                     .204 if k=='an22' else .173,side)
            a.box(low,(x,(mid-.316)*.5,z),(.061,mid-.316,step))
            a.box(high,(x,(shoulder+mid+.316)*.5,z),(.064,shoulder-mid-.316,step))
        else:
            a.box(low,(x,shoulder*.29,z),(.085,shoulder*.58,step))
            a.box(high,(x,shoulder*.79,z),(.085,shoulder*.42,step))
        a.box(M,(x-side*.052,.088,z),(.046,.141,step))
        tube(a,high if k!='an225' else G,.042,
             [(side*(w-.044),.041,z-step*.467)]+[(side*(xx-.036),y-.022,z-step*.467) for xx,y in half])
        # Bolted tie-downs and ceiling lights.
        for v in (.24,.421,.863):
            xx=x*v
            a.pin(B,xx,.001,z,.055,.009,1)
            a.pin(M,xx,.01,z,.038,.006,1)
            a.box(K,(xx,.017,z),(.044,.002,.019))
        a.pad(B,(x*.868,h*(.686 if k=='an12' else .814),z),(.124,.093,.321),.028,1)
        a.box(W,(x*.868,h*(.686 if k=='an12' else .814)-.051,z),(.104,.013,.279))
        # Visible attachment straps on the longitudinal cable trays.
        # Keep the ceiling hoist envelope and the observation ports free.
        if k in ('an124','an225'):
            u=x*.931
            y=shoulder+.194
            a.box(M,(u,y,z),(.095,.241,step-.059))
            for j in range(3 if k=='an225' else 2):
                a.pin(B if j==0 else 'ahOlive',u-side*.061,y-.067+j*.066,z-step/2,.023,step)
            a.box(G if k=='an225' else F,(u-side*.088,y,z),(.018,.254,.058))
            for dy in (-.099,.099):a.pin(M,u-side*.097,y+dy,z,.009,-side*.008,0)
            # Longitudinal floor extrusions and worn tie-down caps.
            for j in (.291,.604,.776):
                a.box(D,(x*j,.003,z),(.022,.006,step-.022))
                for d2 in SIDES:
                    a.pin(M,x*j,.006,z+d2*step*.226,.033,.004,1)
                    a.box(B,(x*j,.011,z+d2*step*.226),(.033,.003,.012))
        elif k=='an70':
            for j in range(5):
                zz=z+(j-2)*step*.181
                for u in (-.084,.084):a.pin(B,x*.377+u-.007,.028,zz,.019,.014,0)
            a.box('ahOrange',(x*.954,1.955,z),(.054,.091,step-.019))
        elif k=='an22':
            a.box(M,(x*.894,.837,z),(.021,.076,.443))
            a.rod(B,(x*.88,.846,z-.121),(x*.88,.846,z+.121),.013)
            for u in SIDES:a.pin(M,x*.895,.846,z+u*.121,.016,-side*.044,0)
        else:
            for shift in (-.224,.224):
                a.pin(M,x-side*.057,mid+.229,z+shift,.027,side*.028,0)
                a.pin(B,x-side*.062,mid+.229,z+shift,.012,side*.008,0)
            a.rod('ahOlive' if k=='an8' else M,(x*.949,mid+.365,z-step*.5),
                  (x*.949,mid+.365,z+step*.5),.021)
        if k=='an8':
            for j in range(2):
                a.rod(M,(x*.786,.011,z-.403+j*.782),(x*.871,.391,z-.403+j*.782),.017)
            a.pad('ahOlive',(x*.833,.451,z),(.385,.096,step-.032),.037,1)
            for t in SIDES:
                zz=z+t*.25*step
                a.pad(C,(x*.936,.712,zz),(.065,.382,step*.5-.037),.023,0)
                a.box(B,(x*.831,.501,zz),(.281,.009,.044))
                a.box(M,(x*.804,.513,zz),(.053,.013,.064))
            a.box(D,(x*.644,.006,z),(.037,.012,step))
        elif k=='an12':
            for i in range(10):
                u=z+step*(i-4.5)/10
                a.box('ahCRT',(x*.291,.013,u),(.636,.024,step*.094))
                a.box(T,(x*.291,.026,u-.011),(.615,.003,.012))
            a.box(M,(x*.518,.013,z),(.117,.023,step))
            a.box('ahCream',(x*.522,.026,z),(.046,.004,.356))
            a.line(G,.04,(x*.66,h-.165,z-step/2),(x*.66,h-.165,z+step/2))
        elif k=='an22':
            a.box('ahOrange',(x*.926,.145,z),(.058,.09,step))
            a.pad('ahFloor',(x*.921,.61,z),(.117,.644,step-.012),.041,0)
            for t in SIDES:
                a.rod(M,(x*.901,.378,z+t*.28),(x*.901,.861,z+t*.28),.012)
            for j in range(4):a.box(L,(x*(.38+j*.131),.007,z),(.126,.014,step-.016))
            a.rod('ahRust',(x*.67,h-.334,z-step/2),(x*.67,h-.334,z+step/2),.032)
        elif k=='an70':
            # Paired side-facing jump seats with separate folding pans.
            for j in SIDES:
                u=z+step*j*.25
                a.pad(M,(x*.928,.811,u),(.107,.763,.529),.036,0)
                a.pad(F,(x*.848,.453,u),(.483,.074,.544),.031,1)
                a.rod(M,(x*.749,.424,u),(x*.819,.071,u),.016)
                a.box(D,(x*.903,.811,u),(.013,.617,.037))
                a.box('ahOrange',(x*.89,.548,u),(.051,.065,.084))
            for frac in (.26,.581):
                a.box(O,(x*frac,.006,z),(.055,.012,step))
            for j in range(5):a.pin(F,x*.377-.076,.028,z+(j-2)*step*.181,.037,.152,0)
            a.rod('ahOrange',(x*.821,.297,z-step/2),(x*.821,.297,z+step/2),.02)
        else:
            six=k=='an225'
            for i in range(6 if six else 4):
                a.box('ahOlive' if six else M,(x*(.114+.138*i),.003,z),(.011,.006,step))
            a.box(G,(x*.948,.23,z),(.261,.46,step-.03))
            for j in range(3 if six else 2):
                level=1.386+j*.149
                a.rod(G,(x*.948,level,z-step*.5),(x*.948,level,z+step*.5),.058)
                a.pin(M,x*.948,level,z-.058,.061,.103)
            for j in range(3):
                a.box(G if six else 'ahIce',(0,h-.038,z+(j-1)*step/3),(w*1.23,.064,.048))
            tube(a,B,.011,[(x*.951,shoulder+.81-.321*sin(t),z+step*(t/pi-.5)) for t in np.linspace(0,pi,11)])
    repeat(o,a,'rib and floor course',step,s.bays)


def crane(o,s):
    k=o.id
    w,h=s.width*.5,s.height
    length=s.length
    z=BULK+length*.32
    paired=k not in ('an8','an12')
    a,b=Parts(),Parts()
    # The paired rails on the large aircraft carry compact powered hoists.
    # On the smaller types the gantry crosses the full freight floor.
    track={'an8':1.29,'an12':1.359,'an22':1.03,'an70':.762,'an124':1.742,'an225':1.68}[k]
    col={'an8':G,'an12':'ahSteelBlue','an22':'ahOrange','an70':'ahOrange','an124':O,'an225':G}[k]
    y=h-(.538 if k=='an8' else .613 if k=='an12' else .21)
    if not paired:
        # Triangulated cross-beam, load block handled by the same trolley.
        for dy in (0,.195):
            b.box(col,(0,y-dy,z),(track*2,.041,.146))
        for i in range(10):
            for side in SIDES:
                u=-track+i*track*.2
                b.rod(col,(u,y,z+.055*side),(u+track*.2,y-.187,z+.055*side),.017)
                b.box(col,(u,y-.097,z+.055*side),(.031,.182,.029))
    for sign in SIDES:
        xx=sign*track
        a.box(col,(xx,y+.112,BULK+length*.5),(.155,.112,length-.24))
        a.box(D,(xx,y+.062,BULK+length*.5),(.171,.02,length-.24))
        for j in (0,1):
            b.pin(D,xx-.065,y-.009,z-.071+.142*j,.052,.13,0)
        if paired:
            for j in SIDES:
                p=z+j*(.321 if k=='an22' else .29)
                b.pad(M,(xx,y-.129,p),(.278,.212,.419),.049)
                b.pin(col,xx-.17,y-.14,p,.072,.34,0)
                b.pin(D,xx-.13,y-.261,p,.079,.26,0)
                for t in range(5):b.pin(M,xx+(t-2)*.034,y-.261,p,.083,.012,0)
                b.rod(K,(xx,y-.29,p),(xx,y-.516,p),.009)
                tube(b,'ahOrange',.019,[(xx+.059*cos(t),y-.569+.066*sin(t),p)
                                          for t in np.linspace(1.53,6.41,15)])
                b.box(B,(xx,y-.019,p),(.133,.038,.269))
            b.box(col,(xx,y-.077,z),(.072,.065,.67))
    if not paired:
        b.pad(M,(0,y-.307,z),(.338,.168,.257),.031,0)
        b.pin(B,-.121,y-.382,z,.073,.242,0)
        for u in SIDES:b.rod(K,(u*.043,y-.385,z),(u*.043,y-.796,z),.008)
        b.pin(M,0,y-.798,z-.052,.071,.104)
        tube(b,'ahOrange',.021,[(.064*cos(t),y-.901+.079*sin(t),z)
                                  for t in np.linspace(1.51,6.45,14)])
    o.save(a,'Cabin crane rails')
    o.joint(b,'Cabin travelling hoist','crane',(0,y,z),Z,0,(0,0,length*.436))


def hatch(o,s):
    k=o.id
    w=s.width*.5
    begin=BULK-1.68
    a=Parts()
    a.box('ahFloor',(0,-.062,BULK-.84),(2*w,.124,1.68))
    a.box(s.liner,(0,s.height,BULK-.84),(w*2,.071,1.68))
    a.box(s.liner,(w,1.175,BULK-.84),(.061,2.35,1.68))
    a.box(s.liner,(0,s.height*.5,begin),(w*2,s.height,.057))
    a.box(s.liner,(-w,.067,BULK-.84),(.065,.134,1.68))
    a.box(s.liner,(-w,(s.height+1.967)/2,BULK-.84),(.065,s.height-1.967,1.68))
    if s.height>2.35:a.box(s.liner,(w,(s.height+2.35)/2,BULK-.84),(.061,s.height-2.35,1.68))
    for side in SIDES:
        a.box(s.liner,(-w,1.045,BULK-.84+side*.645),(.067,1.874,.39))
    # Door stays outside the roller lanes. The hinge sits beyond the jamb.
    b=Parts()
    b.pad(s.panel,(-w,1.051,BULK-.84),(.048,1.776,.856),.066,0)
    b.pad(s.liner,(-w+.031,.829,BULK-.84),(.025,1.13,.709),.044,0)
    b.pin(B,-w+.043,.941,BULK-.512,.048,.042,0)
    b.rod('ahOrange',(-w+.091,.941,BULK-.512),(-w+.091,.97,BULK-.735),.021)
    for j in range(3):b.box(F,(-w+.053,.379+j*.093,BULK-.836),(.011,.049,.471))
    o.joint(b,'Cabin entry','crew_door' if k=='an225' else 'cabin_doors',
            (-w-.043,1.03,BULK-1.267),Y,-radians(94))
    # Loading station at the front bulkhead. The 225 has no aft ramp.
    x=w*.55
    z=begin+.116
    a.pad(s.panel,(x,1.35,z-.039),(.729,.886,.119),.045)
    gauge_strip(a,x,1.596,z+.027,3,.17,.065)
    for j in range(2):row(a,x,1.426-.082*j,z+.028,9,.06)
    annunciators(a,x-.182,1.13,z+.021,4,4,.041)
    for j in range(3):
        xx=x+.016+.127*j
        ch=('load_panel','hoist',('loading' if k=='an225' else 'cargo_aft'))[j]
        if not j:
            b=Parts()
            a.pin(B,xx,1.135,z+.025,.052,.013)
            b.pin(M,xx,1.135,z+.045,.034,.046)
            b.box(K,(xx,1.135,z+.096),(.012,.065,.016))
            o.joint(b,'Cabin selector',ch,(xx,1.135,z+.042),Z,-2.16)
        else:
            selector(o,a,'Cabin '+ch,ch,xx,1.135,z+.023,R if j==2 else O,48)
    if k=='an124':selector(o,a,'Cabin nose','loading',x-.292,1.017,z+.022,W,45)
    end=BULK+s.length
    a.box(s.liner,(0,s.height*.5,end+.021),(w*2,s.height,.054))
    if k=='an225':
        for i in range(8):
            a.box(G,(0,.288+i*.541,end-.046),(w*1.9,.067,.103))
        a.pad(D,(0,1.577,end-.101),(1.131,2.789,.159),.207)
    else:
        gate=.72*w if k in ('an8','an12') else .807*w
        bevel(a,'ahFloor',(0,s.height*.451,end-.048),(gate*2,s.height*.874,.061),.204)
        for j in range(7):
            a.box(M,(0,(j+1)*s.height*.105,end-.113),(gate*1.72,.041,.073))
        for side in SIDES:
            a.line(D,.029,(side*gate*.881,.084,end-.131),(side*gate*.864,s.height*.744,end-.131),
                   (side*gate*.741,s.height*.834,end-.131),(0,s.height*.834,end-.131))
    o.save(a,'Cabin entry and bulkheads')


def fittings(o,s):
    k=o.id
    a=Parts()
    w=s.width*.5
    if k=='an8':
        # Raised wheel-well covers narrow the usable floor amidships.
        for sign in SIDES:
            a.loft(G,[[(sign*(w-v),h,z) for v,h in
                       ((.021,.025),(.546,.025),(.518,top*.776),(.39,top),(.021,top))]
                      for z,top in ((9.69,.163),(10.14,.386),(12.844,.386),(13.2,.163))])
            for j in range(3):
                a.box('ahOlive',(sign*(w-.28),.219,10.551+j*.899),(.486,.316,.776))
            for j in range(4):
                a.box('ahCream',(sign*(w-.072),1.831,6.662+2.163*j),(.164,.23,.529))
        for i in range(3):
            x=-.55+i*.55
            a.pad('ahOlive',(x,.328,14.318),(.497,.632,.98),.052,1)
            for side in SIDES:a.box(L,(x,.657,14.318+side*.287),(.482,.029,.043))
    elif k=='an12':
        for sign in SIDES:
            x=sign*(w-.209)
            a.pin(G,x-.124,.494,7.503,.462,.248,0)
            a.pin(B,x-.148,.494,7.503,.362,.296,0)
            a.pin(M,x-.155,.494,7.503,.178,.31,0)
            a.box(G,(x,.082,7.503),(.388,.157,1.13))
            a.box(L,(x,.36,18.41),(.372,.709,1.703))
        for i in range(3):
            a.pad('ahOak',(.954,.202+i*.37,17.07),(.604,.339,.641),.021)
            for v in SIDES:a.box('ahSand',(.954+v*.146,.202+.37*i,16.743),(.039,.335,.011))
    elif k=='an22':
        for sign in SIDES:
            for j in range(4):
                u=BULK+3.041+j*5.584
                a.pad(F,(sign*(w-.161),1.525,u),(.282,1.617,1.198),.069,0)
                for i in range(4):
                    a.pin(M,sign*(w-.312)-.021,1.11+i*.221,u,.065,.042,0)
            for j in range(7):
                a.box('ahCream',(sign*(w-.578),2.976,6.757+j*4.075),(.648,.259,.326))
        # A portable loading bridge resting on the cargo runners.
        for i in range(14):
            a.box(M,(0,.112,24.867+i*.183),(3.031,.204,.149))
            for sign in SIDES:a.box(B,(sign*1.024,.219,24.867+i*.183),(.267,.011,.132))
    elif k=='an70':
        for j in range(8):
            for side in SIDES:
                u=BULK+.563+j*2.366
                a.pad(F,(side*1.792,2.409,u),(.192,.438,.819),.035,0)
                a.pad('ahOrange',(side*1.681,2.402,u),(.042,.23,.541),.023,0)
                tube(a,B,.014,[(side*1.694,2.62,u-.437),(side*1.671,2.508,u),
                                (side*1.697,2.632,u+.461)])
        for i in range(11):
            z=7.009+1.512*i
            for j in (-1,0,1):
                a.pin(F,j*.435,s.height-.084,z,.155,.069,1)
                a.pin(M,j*.435,s.height-.091,z,.127,.013,1)
    else:
        six=k=='an225'
        for side in SIDES:
            # Service trunks turn down between the pallet lanes and skin.
            xx=side*2.89
            for i in range(5 if six else 4):
                z=7.663+i*(8.42 if six else 8.75)
                tube(a,G,.091,[(xx,.217,z),(xx,1.74,z),(xx,2.606,z-.135),
                                 (side*2.481,3.438,z-.312),(side*2.135,3.694,z-.45)])
                for j in range(5):
                    a.pin(F,xx,.421+j*.418,z,.101,.042,1)
                for j in range(2):
                    t=z+.647+j*.827
                    a.pad(G,(xx,.731,t),(.377,.517,.782),.045,0)
                    a.box(M,(xx-side*.194,.747,t),(.031,.167,.435))
                    for n in range(6):
                        a.pin(B,xx-side*.232,.761,t+(n-2.5)*.064,.017,.049,0)
        if six:
            # Folded access stair stowed along the forward port roof beam.
            for side in SIDES:
                a.box('ahOrange',(-.921+side*.365,3.841,7.622),(.067,.166,3.167))
            for i in range(11):
                a.box('ahOrange',(-.921,3.823,6.216+i*.28),(.728,.082,.199))
            for j in range(4):
                a.pin(K,-2.822,.916,9.252+j*.319,.877,.259)
                a.pin(M,-2.822,.916,9.238+j*.319,.37,.284)
        else:
            for j in range(3):
                t=33.74+j*1.22
                a.pad('ahOak',(1.62,.653,t),(1.556,1.275,1.144),.057)
                for sign in SIDES:
                    a.box('ahSand',(1.62+sign*.534,.653,t),(.079,1.332,1.171))
            for j in range(8):
                a.box('ahOrange',(-2.312,1.055+j*.278,38.19-j*.147),(.759,.072,.207))
            for side in SIDES:
                a.rod('ahOrange',(-2.312+side*.374,.047,38.75),
                      (-2.312+side*.374,3.269,37.022),.052)
    o.save(a,'Cabin '+s.deck.split()[0]+' equipment')


def build(o,k):
    s=TYPES[k]
    old=k in ('an8','an12')
    nav=k in ('an8','an12','an22')
    jets=k in ('an124','an225')
    flight_shell(o,s)
    if old:early_panel(o,s,Parts())
    elif k=='an22':antei_panel(o,s,Parts())
    elif k=='an70':propfan_panel(o,s,Parts())
    else:ruslan_panel(o,s,Parts())
    for sign in SIDES:
        yoke(o,s,sign)
        pedals(o,s,sign)
        chair(o,s,sign*s.x,1.143 if old else 1.21)
    quadrant(o,s,Parts())
    crew_stations(o,s)
    if nav:nose=glazed_nose(o,s)
    cargo_mesh,cargo_joint=len(o.meshes),len(o.rig)
    shell_course(o,s)
    hatch(o,s)
    crane(o,s)
    fittings(o,s)
    labels=[]
    def view(words,eye,target,fov):
        labels.append(words.split('|'))
        o.view(eye,target,fov)
    x=s.x
    view('左座駕駛|Captain|機長席',(-x,1.416,1.177),(-x*.62,.92,.015),66)
    view('駕駛艙全景|Flight deck|操縦室全景',(0,1.482,1.956),(0,.888,.171),64)
    if k=='an22':
        view('雷達目鏡與動力表|Radar scope and engines|レーダーとエンジン計器',(-.118,1.184,.959),(-.085,1.02,.017),59)
    elif k=='an70':
        view('六面飛行顯示器|Six flight displays|六面ディスプレイ',(0,1.191,1.174),(0,.869,.009),57)
    elif jets:
        view('中央油門與監控帶|Thrust and gauges|推力と指示計',(-.129,1.212,1.149),(0,.807,.322),62)
    else:
        view('中央引擎表|Engine cluster|中央エンジン計器',(0,1.083,.917),(0,.748,.007),59)
    if old:
        view('機長油門組|Captain’s power levers|機長側の出力レバー',
             (-s.w+.61,.97,1.073),(-s.w+.204,.564,.673),60)
    else:
        view('動力與襟翼台|Power and flaps|出力とフラップ',(.26,1.193,1.047),(0,.581,.552),64)
    view('飛航工程席|Engineer station|航空機関士席',(.125,1.398,s.aft-.342),
         (s.w-.222,1.132,1.589+(s.aft-1.709)*.377),68)
    w,h=s.width*.5,s.height
    z=BULK+s.length*.32
    view('貨艙縱覽|Freight deck|貨物室全景',(0,h*.52,BULK-.97),(0,h*.394,BULK+s.length*.583),76)
    view('吊車與滑軌|Hoist and rails|ホイストとレール',(-w*.274,h*.492,z-1.744),
         (0,h-.454,z),76)
    text={
        'an8':'側座與輪艙|Side benches and wheel wells|側面座席と脚庫',
        'an12':'滾道與絞盤|Roller tracks and winches|ローラーとウインチ',
        'an22':'裝卸橋板|Loading bridge|積載用ブリッジ',
        'an70':'折疊座椅|Folding seats|折り畳み座席',
        'an124':'貨箱與固定帶|Crates and lashings|木箱と固定帯',
        'an225':'備輪與頂梯|Wheels and stowed steps|予備車輪と収納階段'}[k]
    focus={'an8':11.28,'an12':7.775,'an22':26.145,'an70':11.54,'an124':34.564,'an225':9.38}[k]
    view(text,(w*.268,h*.548,focus+2.68),
         (w*(.54 if k=='an124' else 0 if k=='an22' else -.641),h*(.488 if k=='an225' else .207),focus),70)
    view('人員入口|Crew entrance|乗降口',(-w+1.782,1.445,BULK-.241),(-w,.994,BULK-.859),72)
    view('裝載控制箱|Loading controls|積載操作盤',(w*.51,1.534,BULK-.477),(w*.55,1.314,BULK-1.499),58)
    view('頂部開關|Overhead panel|オーバーヘッド',(0,1.285,1.29),(0,s.crown+.109,.336),64)
    view('腳蹬與駕駛盤|Pedals and wheel|ペダルと操縦輪',(-x+.269,.69,.918 if old else 1.001),(-x,.581,.216),85)
    if nav:
        view('機鼻領航艙|Glazed navigator station|機首航法席',(.236,.583,nose+.431),
             (-.243,.104,nose-.605),78)
    else:
        view('航務與通訊台|Navigation and radio|航法と通信卓',(.051,1.432,s.aft-.438),
             (-s.w+.236,1.086,1.53+(s.aft-1.56)*.437),69)
    view('機組工作區|Crew workstations|乗員作業区画',(0,1.619,1.371),(0,.84,s.aft-.315),86)
    if k in ('an8','an12'):
        view('副駕駛油門組|Right power levers|副操縦士の出力レバー',
             (s.w-.517,.972,1.068),(s.w-.209,.558,.71),60)
    view('貨艙前視|Looking forward|貨物室前方',(0,h*.54,BULK+s.length-.958),
         (0,h*.49,BULK+1.629),75)
    if jets:
        view('工程席動力表|Engine repeater bank|機関士のエンジン計器',
             (s.w-.644,1.314,2.326),(s.w-.384,1.207,1.625),63)
        # The lower hold is one deck beneath the pilots. Its forward
        # opening projects in front of the cockpit at the hinged nose.
        offset=(0,-(s.height+.69),-BULK-3.8)
        def lower(p):
            return [v+d for v,d in zip(p,offset)]
        for mesh in o.meshes[cargo_mesh:]:mesh['qo']=lower(mesh['qo'])
        for joint in o.rig[cargo_joint:]:joint['pv']=lower(joint['pv'])
        for i in (5,6,7,8,9,14):
            for key in ('eye','target'):o.views[i][key]=lower(o.views[i][key])
    # Two folding places on each side of a seat-equipped frame course.
    places=4*s.bays if k in ('an8','an70') else 0
    return dict(suite=s.suite,deck=s.deck,engines=s.engines,width=s.width,height=s.height,
                seats=len(o.chairs)+places,labels=labels)
