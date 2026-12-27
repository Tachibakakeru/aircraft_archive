"""Hughes 369 family, independent interiors. Dimensions/sources: rotor-md.md.

Z=0 is the instrument face. The cockpit extends .953 m aft to the
partition. Behind its .087 m base the passenger bay is .737 m deep.
"""
from math import cos, sin, pi, tau, radians, sqrt
import numpy as np
from rotor_interiors import shoulder_webbing
from executive_interiors import Parts, PALETTE, arc


PALETTE.update(
    mdOak=(.44,.275,.154), mdSand=(.682,.51,.334), mdBone=(.856,.718,.527),
    mdBuck=(.369,.239,.14), mdCarpet=(.235,.16,.108), mdCord=(.93,.802,.60),
    mdPewter=(.315,.36,.41), mdPearl=(.546,.59,.638), mdMesh=(.204,.251,.293),
    mdTwine=(.126,.158,.195), mdSlate=(.081,.106,.138), mdFloor=(.145,.172,.192),
    mdBlack=(.012,.015,.02), mdSeal=(.023,.028,.036), mdCanvas=(.039,.045,.055),
    mdBand=(.068,.08,.099), mdCase=(.048,.056,.064), mdPanel=(.079,.092,.106),
    mdKey=(.149,.163,.178), mdSteel=(.28,.312,.34), mdNickel=(.545,.61,.664),
    mdWhite=(.874,.9,.916), mdIvory=(.98,.95,.842), mdStop=(.76,.028,.014),
    mdRed=(.334,.029,.019), mdBrass=(.705,.415,.136), mdAmber=(1,.54,.018),
    mdSky=(.078,.383,.657), mdMint=(.133,.79,.461), mdOrchid=(.43,.198,.574),
    mdEarth=(.349,.124,.058), mdLCD=(.016,.044,.048), mdInk=(.004,.008,.012))
SIDES=(-1,1)
X,Y,Z=(1,0,0),(0,1,0),(0,0,1)


def sweep(a,mat,rows,caps=True):
    # A U-bend or a loop has no useful end-to-end axis for Parts.loft.
    # Orient each swept solid by its own signed volume, including mirrors.
    verts,faces=a.groups[mat]
    i,j=len(verts),len(faces)
    a.loft(mat,rows,caps)
    p=np.asarray(verts[i:])
    q=p-p.mean(0)
    u,v,w=q[(np.asarray(faces[j:])-i).T]
    if (np.cross(u,v)*w).sum()<0:
        faces[j:]=[(aa,cc,bb) for aa,bb,cc in faces[j:]]


def path(a,mat,r,points,n=8,closed=False):
    """Parallel-transport the section along a smoothly turning tube."""
    rows=[]
    p=np.array(points,float)
    u=None
    for i,v in enumerate(p):
        d=p[(i+1)%len(p)]-p[i-1] if closed else p[min(i+1,len(p)-1)]-p[max(i-1,0)]
        d/=np.linalg.norm(d)
        if u is None:
            u=np.cross(d,Y if abs(d[1])<.88 else X)
        u-=d*(u@d)
        u/=np.linalg.norm(u)
        w=np.cross(d,u)
        rows.append([v+r*(u*cos(t)+w*sin(t)) for t in np.arange(n)*tau/n])
    if closed:
        rows.append(rows[0])
    sweep(a,mat,rows,not closed)


def seam(a,mat,r,points,n=6):
    path(a,mat,r,points,n,closed=True)


def span(n):
    return [i/n for i in range(n+1)]


def width(y,rear):
    # Inner face at the section crown, allowing room at the crew elbows.
    u=(y-.54)/.55
    return (.565 if rear else .6225)-(.037 if rear else .048)*u*u-.043*u**4-.025*max(u,0)**2


def post(y):
    return .926+.248*y


def stem(y):
    return .052+.10*y+.095*y**4


def nose(y):
    return -.53+.74*(y-.416)**2+.28*max(0,y-.5)**2


def ledge(y,rear):
    return ((post(y)+.126,1.785-.043*y*y) if rear else (stem(y),post(y)))


def doors(o,hot,rear):
    """Real window cut-outs, forward hinge axes, compressible seals and latch recesses."""
    a=Parts()
    finish=('mdPewter' if hot else 'mdSand') if rear else ('mdSlate' if hot else 'mdOak')
    H=1.085 if rear else 1.102
    bottom=.060 if rear else .047
    top=H-.027
    for s in SIDES:
        # The edge of the aperture stays on the body. The door is a
        # thick, dished ring with independent inner and outer returns.
        b=Parts()
        def side(u,v,d=0):
            y=bottom+(top-bottom)*v
            x=width(y,rear)
            z0,z1=ledge(y,rear)
            z=z0+.043+(z1-z0-.084)*u
            if hot:
                x+=.015*sin(pi*u)*sin(pi*v)
            return (s*(x+d),y,z)

        for k in (0,1):
            a.loft(finish,[[(s*(width(y,rear)+dx),y,ledge(y,rear)[k]+dz*(1-2*k))
                            for dx,dz in ((-.026,0),(.039,0),(.039,-.034),(-.026,-.034))]
                           for y in np.linspace(0,H,23)])
            # Overlapping internal weatherstrip, set back from the door skin.
            a.loft('mdSeal',[[(s*(width(y,rear)+dx),y,ledge(y,rear)[k]+dz*(1-2*k))
                             for dx,dz in ((-.032,-.01),(-.026,.056),(-.014,.063),(-.009,.032),(-.014,-.01))]
                            for y in np.linspace(bottom-.023,top+.021,27)])
            y0,y1=(top-.016,top+.025) if k else (bottom-.020,bottom+.014)
            a.loft('mdSeal',[[(s*(width(y,rear)+dx),y,lo+u*(hi-lo))
                               for dx,y in ((-.030,y0),(-.016,y0),(-.016,y1),(-.030,y1))
                               for lo,hi in [ledge(y,rear)]]
                              for u in span(12)])
            a.loft(finish,[[(s*(width(y,rear)+dx),y,ledge(y,rear)[0]+u*(ledge(y,rear)[1]-ledge(y,rear)[0]))
                            for dx,y in ((-.016,0),(.035,0),(.035,bottom-.016),(-.016,bottom-.016))] if k==0 else
                           [(s*(width(y,rear)+dx),y,ledge(y,rear)[0]+u*(ledge(y,rear)[1]-ledge(y,rear)[0]))
                            for dx,y in ((-.029,top+.012),(.039,top+.012),(.039,H+.012),(-.029,H+.012))]
                           for u in span(10)])
        # Rounded-rectangle parametric trim mapped into the nonrectangular door.
        # Edge stations along straight runs keep the reveal flush with the bulge.
        def outline(w,h,r,cy):
            loop=list(arc(w,h,r,8))
            points=[]
            for i,p in enumerate(loop):
                q=loop[(i+1)%len(loop)]
                for t in span(9 if i%8==7 else 1)[:-1]:
                    points.append((.5+p[0]*(1-t)+q[0]*t,cy+p[1]*(1-t)+q[1]*t))
            return points
        outside=outline(1,1,.032,.5)
        if rear:
            w,h,r,cy=(.827,.752,.149,.570) if hot else (.813,.696,.179,.589)
        else:
            w,h,r,cy=(.884,.84,.393,.528) if hot else (.863,.809,.393,.545)
        window=outline(w,h,r,cy)
        for mat,sections in [
                (finish,[(0,.026),(0,.005),(.055,-.002),(.20,-.003),(.35,-.004),(.50,-.004),(.65,-.004),(.8,-.003),(.91,-.002),
                         (1,.006),(1,.026),(.875,.026),(.75,.026),(.625,.026),(.5,.026),(.375,.026),(.25,.026),(.125,.026),(0,.026)]),
                ('mdBlack',[(.845,-.005),(.89,-.011),(1.035,-.010),(1.055,.002),(1.045,.024),(.978,.028),(.967,.002),(.845,-.005)])]:
            rows=[]
            for (x,y),(u,v) in zip(outside,window):
                rows.append([side(x*(1-t)+u*t,y*(1-t)+v*t,d) for t,d in sections[:-1]])
            sweep(b,mat,rows+[rows[0]],False)
        seam(b,'mdSteel' if hot else 'mdSand',.003,[side(u,v,-.010) for u,v in window])
        seam(b,'mdSeal',.005,[side(u,v,.014) for u,v in outside])
        # Opening vent rim and tab. The middle and surrounding glass are clear.
        if not rear or hot:
            u,v=(.43,.564) if not rear else (.39,.448)
            du=.062 if not rear else .081
            seam(b,'mdNickel',.003,[side(u+du*cos(t),v+.050*sin(t),.006) for t in np.arange(28)*tau/28])
            b.rod('mdSteel',side(u-du,v,-.003),side(u-du+.040,v,-.012),.008)
            b.rod('mdBlack',side(u-du+.040,v,-.012),side(u+.018,v,-.012),.007)
        u,v=(.786,.097) if rear else (.911,.252)
        px,y,z=side(u,v)
        b.pad('mdSeal',(px-s*.008,y,z),(.024,.065,.097),.021,0)
        b.pin('mdNickel',px,y,z+.021,.016,-s*.031,0)
        b.line('mdBlack',.010,(px-s*.032,y,z+.021),(px-s*.047,y+.013,z-.022),
               (px-s*.047,y+.015,z-.085))
        b.pin('mdStop',px-s*.047,y+.015,z-.082,.0105,-.019)
        # Vertical removable pintles on offset brackets follow the raked post.
        dx=(.688 if rear else .671)
        base=post(0)+.215 if rear else stem(0)+.024
        pv=(s*dx,0,base)
        for y in (.253,.772):
            pin=lambda t:(s*dx,y+t,base)
            a.rod('mdSteel',pin(-.057),pin(-.018),.012)
            a.rod('mdNickel',pin(-.018),pin(.061),.005)
            a.rod('mdSteel',pin(.041),pin(.056),.012)
            a.rod('mdSteel',pin(-.039),(s*(width(y-.039,rear)+.023),y-.039,ledge(y-.039,rear)[0]-.018),.011)
            # Hollow knuckle
            sweep(b,'mdKey',[[ (s*dx+d*cos(t),y+h,base+d*sin(t))
                              for d,h in ((.008,-.012),(.014,-.012),(.014,.034),(.008,.034))]
                            for t in np.linspace(0,tau,17)],False)
            tip=side(.052,(y+.012-bottom)/(top-bottom),.021)
            b.line('mdKey',.007,(s*dx,y+.012,base+.011),(s*(dx+.01),y+.012,tip[2]-.025),tip)
        ax=Y
        o.joint(b,('Cabin passenger door ' if rear else 'Flight door ')+('L' if s<0 else 'R'),
                'cabin_doors' if rear else 'crew_door',pv,ax,s*radians(71 if rear else 68))
    o.save(a,'Cabin door jambs' if rear else 'Cockpit jambs')


def enclosure(o,hot):
    for rear in (False,True):
        doors(o,hot,rear)
    a=Parts()
    lining='mdPewter' if hot else 'mdSand'
    trim='mdSlate' if hot else 'mdOak'
    # Full-depth lower bubble. The wraparound ribs meet the centre mullion
    # at the pointed nose. Leave the cheek and roof openings unobstructed.
    def cheek(y,t):
        r=t*pi/2
        return (width(y,False)*sin(r),y,stem(y)+(nose(y)-stem(y))*cos(r))
    a.loft('mdFloor' if hot else 'mdCarpet',[
        [(x,d,z) for z,d in [(z0,0),(1.053,0),(1.053,-.047),(z0,-.047)]]
        for x,_,z0 in [cheek(0,t) for t in np.linspace(-1,1,47)]])
    sweep(a,trim,[[(x*(1+d),y,z+d*(z-.052)) for d,y in ((-.022,0),(.035,0),(.035,.10),(-.022,.092))
                   for x,_,z in [cheek(y,t)]] for t in np.linspace(-1,1,49)])
    path(a,'mdCase',.019,[(0,y,nose(y)) for y in np.linspace(.03,1.11,37)],12)
    for s in SIDES:
        path(a,'mdSeal',.007,[(s*.021,y,nose(y)) for y in np.linspace(.05,1.11,37)])
        path(a,'mdPanel',.017,[cheek(.717,s*t) for t in span(25)],12)
        path(a,trim,.032,[cheek(y,s) for y in np.linspace(.005,1.112,24)],12)
        path(a,'mdSeal',.009,[cheek(y,s*.974) for y in np.linspace(.09,1.106,20)])
        path(a,'mdBlack',.009,[cheek(.096,s*t) for t in span(23)])
        for y in np.linspace(.18,1.05,11):
            a.pin('mdNickel',s*.01,y,nose(y)+.014,.003,.005)
        # One vertical and one horizontal grab at the door post.
        path(a,'mdSeal',.011,[(s*(width(y,False)-d),y,stem(y)-.018)
                            for y,d in ((.70,.021),(.72,.069),(.745,.084),(.855,.084),(.89,.06),(.906,.020))])
        for y in (.701,.904):
            a.pin('mdNickel',s*(width(y,False)-.044),y,stem(y)-.018,.014,s*.021,0)
    # Arched crown; separate port/starboard roof lights set into its rails.
    path(a,trim,.026,[cheek(1.103,t) for t in np.linspace(-1,1,41)])
    def roof(t,z):
        return (.488*sin(t*1.24),1.107+.19*cos(pi*t/2)-(.057 if hot else .041)*z*z,z)
    for s in SIDES:
        for lo,hi in ((0,.123),(.886,1.061)):
            a.loft(lining,[[ (x,y+d,z) for t,d in ((lo,0),(hi,0),(hi,.041),(lo,.041))
                           for x,y,z in [roof(t*s,c)] ] for c in np.linspace(.256,post(1.1)+.06,15)])
        # Fan-shaped transition between the tilted header and the roof windows.
        a.loft(trim,[[ (x,y+d,z) for (x,y,z),d in ((cheek(1.103,s*t),-.003),(roof(s*t,.30),0),
                            (roof(s*t,.30),.037),(cheek(1.103,s*t),.022))] for t in span(24)])
        for z in (.297,1.175):
            path(a,trim,.029,[roof(s*t,z) for t in span(22)])
        a.loft(lining,[[ (s*x,y,z) for x,y in ((.424,1.105),(.487,1.066),(.505,1.124),(.443,1.152))]
                        for z in (.255,1.23)])
        for t in (.113,.889):
            path(a,'mdBlack',.009,[roof(s*t,z) for z in np.linspace(.312,1.166,13)])
        path(a,'mdCase',.013,[(s*.366,1.16,.55),(s*.324,1.115,.577),(s*.32,1.110,.61),
                                (s*.32,1.109,.758),(s*.353,1.156,.805)])
        for z in (.556,.805):
            a.rod('mdNickel',(s*.351,1.145,z),(s*.431,1.127,z),.017)
            a.rod('mdPanel',(s*.414,1.13,z),(s*.446,1.124,z),.026)
        # Removable heel runners.
        for i in SIDES:
            x=.296*s+i*.105
            a.pad('mdSteel',(x,.007,.101),(.087,.012,.383),.018,1)
            a.pad('mdFloor' if hot else 'mdKey',(x,.014,.101),(.070,.004,.365),.011,1)
            for j in range(11):
                a.box('mdNickel',(x,.016,.054+j*.020),(.064,.001,.002))
    o.save(a,'Windscreen and roof bows')
    # The forward bulkhead carries the seat backs, with sight lines
    # into the cockpit through the apertures either side of the mast.
    a=Parts()
    a.box('mdFloor' if hot else 'mdCarpet',(0,-.02,1.414),(1.015,.04,.79))
    a.loft(lining,[[ (s*(width(y,True)+.014),y,z)
                 for s,z in ((-1,1.777),(1,1.777),(1,1.824),(-1,1.824))]
                 for y in np.linspace(0,1.1,18)])
    for s in SIDES:
        a.loft(lining,[[ (s*(width(y,rear)+d),y,z)
                  for rear,z,d in ((False,post(y)-.028,-.026),(True,post(y)+.148,-.026),
                                  (True,post(y)+.148,.021),(False,post(y)-.028,.021))]
                  for y in np.linspace(0,1.103,18)])
        a.loft(lining,[[ (s*(width(y,True)+dx),y,z)
                        for z,dx in ((ledge(y,True)[1]+.004,-.017),(1.798,-.017),(1.812,.031),(ledge(y,True)[1],.031))]
                        for y in np.linspace(0,1.096,16)])
        a.loft(trim,[[ (s*(width(y,True)+d),y,z)
                       for d,z in ((-.011,post(y)+.080),(-.065,z1),(-.04,z1+.04),(.015,post(y)+.104))]
                       for y,z1 in ((.685,1.161),(.93,1.231),(1.079,1.312))])
    # Lower panel is raked aft, with a reverse taper above the shoulder line.
    a.loft(lining,[[ (s*w,y,z+d) for s,d in ((-1,0),(1,0),(1,.087),(-1,.087))]
                       for w,y,z in ((.52,0,.953),(.567,.39,1.013),(.546,.742,1.107),(.51,.82,1.121))])
    a.loft(lining,[[ (s*w,y,z+d) for s,d in ((-1,0),(1,0),(1,.097),(-1,.097))]
                       for w,y,z in ((.113,.803,1.114),(.116,1.05,1.185),(.163,1.207,1.189),(.222,1.272,1.178))])
    for s in SIDES:
        path(a,trim,.026,[(s*x,y,z) for x,y,z in ((.109,.84,1.163),(.441,.84,1.163),(.496,.879,1.172),
                (.478,1.001,1.197),(.407,1.115,1.219),(.337,1.153,1.225),(.137,1.17,1.227))])
    a.loft(lining,[[ (x,1.095+.144*cos(t*pi/2)+d,z)
                    for d,z in ((-.012,1.149),(0,1.822),(.041,1.822),(.041,1.149)) ]
                    for t in np.linspace(-1,1,31) for x in [.477*sin(1.36*t)]])
    a.loft(lining,[[ (x,y,z) for y,z in ((1.06,1.768),(1.084+.167*cos(t*pi/2),1.768),
                        (1.084+.167*cos(t*pi/2),1.821),(1.06,1.821))]
                        for t in np.linspace(-1,1,29) for x in [.473*sin(1.36*t)]])
    for z in (1.292,1.705):
        path(a,trim,.017,[(.47*sin(1.36*t),1.079+.144*cos(t*pi/2),z) for t in np.linspace(-1,1,27)])
    o.save(a,'Cabin shell and truss')


def strap(a,mat,w,points):
    # Ruled webbing follows the seat cushion, with rolled edges.
    a.loft(mat,[[(x+i*w/2,y,z+d) for i,d in ((1,0),(-1,0),(-1,.005),(1,.005))]
                for x,y,z in points])


def seats(o,hot,rear):
    a=Parts()
    leather='mdMesh' if hot else 'mdSand'
    inset='mdPewter' if hot else 'mdBone'
    stitch='mdTwine' if hot else 'mdCord'
    width=.338 if rear else .393
    start,end,top=(1.365,1.705,.312) if rear else (.470,.952,.342)
    bottom=top-(.067 if hot else .104)
    zc=(start+end)/2
    for index,mid in enumerate((-.35,0,.35) if rear else (-.286,.286)):
        # E: upholstered waterfall and stitched, tapered bolsters.
        # F: tensioned mesh with exposed return tubes, open sling below.
        if hot:
            for side in SIDES:
                x=mid+side*(width/2-.011)
                path(a,'mdSeal',.014,[(x,bottom+.018,end+.01),(x,bottom+.009,start+.062),
                     (x,bottom+.017,start+.022),(x,bottom+.044,start+.002),(x,top,start+.018),
                     (x,top+.003,start+.05),(x,top-.018,end-.022)],12)
            a.loft('mdMesh',[[ (mid+x,y+d,z) for z,y in ((start+.031,bottom+.01),(start+.014,top),(start+.13,top-.018),
                         (end-.035,top-.021),(end,top-.006),(end,bottom+.01))]
                     for x,d in [(-.46*width,.01),(-.30*width,-.003),(0,-.008),(.30*width,-.003),(.46*width,.01)]])
            for t in np.linspace(-.43,.43,23):
                x=mid+width*t
                path(a,'mdPewter',.00135,[(x,top+.10*t*t-.008+d,z)
                        for z,d in ((start+.02,0),(start+.13,-.018),(end-.037,-.021))],5)
        else:
            a.pad(leather,(mid,(top+bottom)/2,zc),(width,top-bottom,end-start),.048,0,.019)
            a.pad(inset,(mid,top-.006,zc+.011),(width-.061,.022,end-start-.090),.031,1,.008)
            for i in range(1,6):
                z=start+.092+(end-start-.17)*i/6
                a.box(leather,(mid,top+.005,z),(width-.079,.002,.0025))
            for s in SIDES:
                x=mid+s*(width/2-.008)
                seam(a,stitch,.0022,[(x,(bottom+top)/2+y,zc+z)
                     for y,z in arc(top-bottom-.006,end-start-.013,.047,5)])
        # Back pads lean with the forward bulkhead. Side gussets read
        # independently of the stitched centre and the shoulder restraints.
        zbot=1.616 if rear else .839
        slope=.127 if rear else .255
        def back(y):
            return zbot+(y-top)*slope
        high=(.847 if hot else .828) if rear else (.9 if hot else .866)
        def rest(material,insetx,thk,d,lo,hi):
            rows=[]
            for y,b in ((lo,.024),(lo+.014,.006),(lo+.052,0),(hi-.080,0),(hi-.022,.009),(hi,.032)):
                w=width-2*(insetx+b)
                rows.append([(mid+x,y,back(y)+d+z+b*.55) for x,z in arc(w,thk,.028,4)])
            a.loft(material,rows)
        rest(leather,.001,.085,.044,top-.015,high)
        rest(inset,.043,.034,.003,top+.015,high-.035)
        if hot:
            for i in range(17):
                x=mid+(i-8)*(width-.126)/16
                a.rod('mdMesh',(x,top+.048,back(top+.048)-.013),(x,high-.073,back(high-.073)-.013),.00175,5)
            for y in (top+.144,top+.322):
                a.box('mdTwine',(mid,y,back(y)-.015),(width-.103,.012,.003))
        else:
            for i in (-1,0,1):
                x=mid+i*width*.147
                a.rod(leather,(x,top+.053,back(top+.053)-.014),(x,high-.067,back(high-.067)-.014),.0016,6)
        for s in SIDES:
            x=mid+s*(width/2-.021)
            path(a,stitch,.0027,[(x,top+.015,zbot+.023),(x,high-.06,back(high-.06)+.01),
                                    (x-s*.031,high-.012,back(high-.012)+.018)])
        if rear:
            if hot:
                # Return loop stitched through the leading edge of the sling.
                for i in SIDES:
                    a.pad('mdBand',(mid+.042*i,top-.008,start+.042),
                          (.022,.008,.044),.004,1)
                path(a,'mdSeal',.006,[(mid+.042*cos(t),top-.005+.029*sin(t),
                      start+.044-.032*sin(t)) for t in np.linspace(0,pi,13)])
            else:
                # Quilted centre panel and piped leading bolster on the
                # upholstered bench. Follow the rake of the rear wall.
                for j in range(4):
                    yy=top+.09+.09*j
                    a.rod('mdCord',(mid-.123,yy,back(yy)-.015),
                          (mid+.123,yy,back(yy)-.015),.0019,6)
                a.pad('mdSand',(mid,.272,start+.027),(.325,.081,.069),.031,0,.014)
                a.rod('mdCord',(mid-.15,.286,start-.007),(mid+.15,.286,start-.007),.0027)
            # Two folding seat brackets and an exposed retaining pin per cushion.
            for s in SIDES:
                x=mid+s*.117
                a.box('mdSteel',(x,bottom-.045,1.742),(.041,.183,.055))
                a.line('mdKey',.013,(x,bottom-.118,1.722),(x,bottom-.011,start+.064),(x,bottom-.011,1.736))
                a.pin('mdNickel',x-.035,bottom-.028,1.705,.017,.070,0)
                a.pin('mdBlack',x-.041,bottom-.028,1.705,.009,.082,0)
        else:
            a.pad('mdCase' if hot else 'mdBuck',(mid,bottom/2,zc+.028),(width-.036,bottom,end-start-.060),.026,1)
            a.pad('mdSeal',(mid,bottom-.022,zc),(width-.01,.042,end-start-.012),.028,1)
            a.pad('mdKey',(mid,.116,start+.048),(width-.09,.127,.031),.021)
            for side in SIDES:
                a.pin('mdNickel',mid+side*.115,.118,start+.031,.007,-.006)
                a.rod('mdSteel',(mid+side*.138,.21,.927),(mid+side*.138,.52,.995),.018)
            for i in range(4):
                a.box('mdBlack',(mid,.082+i*.022,start+.030),(.142,.008,.009))
            a.pin('mdSteel',mid-.133,.154,start+.03,.021,-.021)
            a.pin('mdBlack',mid-.133,.154,start+.009,.014,-.009)
        # Harness hardware, lap halves and shoulder adjusters.
        xc=mid-(.012 if not index else -.018)
        zcuff=zbot-.028
        for s in SIDES:
            strap(a,'mdCanvas',.039,[(mid+s*width*.456,top-.02,zbot-.065),
                    (mid+s*width*.397,top+.049,zbot-.049),(xc+s*.024,top+.055,zcuff-.012)])
            if rear and ((s==1 and index==0) or (s==-1 and index==2)):
                continue
            highx=mid+s*(.119 if rear else .079)
            lowx=mid+s*.085
            shoulder_webbing(a,'mdCanvas' if not hot else 'mdBand',[(highx,high-.011,back(high)+.078),
                    (highx,high+.009,back(high)+.021),(highx,high-.018,back(high)-.024),
                    (lowx,top+.248,back(top+.248)-.031),(lowx,top+.122,back(top+.122)-.031),
                    (xc+s*.024,top+.053,zcuff-.024)],.041,.005)
            for y in (top+.175,top+.198):
                a.box('mdNickel',(lowx,y,back(y)-.036),(.049,.004,.008))
                for ss in SIDES:
                    a.box('mdSteel',(lowx+ss*.023,y,.002+back(y)-.036),(.004,.023,.008))
            a.box('mdSteel',(xc+s*.025,top+.052,zcuff-.029),(.029,.030,.009))
        a.pin('mdNickel',xc,top+.054,zcuff-.02,.027,-.019)
        a.pin('mdBlack',xc,top+.054,zcuff-.039,.021,-.006)
        a.box('mdStop',(xc,top+.056,zcuff-.047),(.024,.009,.006))
    o.save(a,'Cabin folding seats' if rear else 'Cabin pilot seats')


def cabin(o,hot):
    a=Parts()
    trim='mdSlate' if hot else 'mdBuck'
    cloth='mdCanvas' if hot else 'mdOak'
    # Two gathered pockets on the aft face of the partition.
    for s in SIDES:
        x=s*.312
        def surface(y):
            return 1.04+.06*min(y/.39,1)+max(y-.39,0)*.268
        a.loft(trim,[[(x+i*.18,y,surface(y)+d) for i,d in ((-1,0),(1,0),(1,.008),(-1,.008))]
                        for y in (.175,.39,.625)])
        # The ends of the gathered pouch are concave. Cap in strips so
        # triangles cannot bridge the pocket opening.
        v,fs=a.groups[cloth]
        begin=len(v)
        profile=[[ (x+t*.162,y,surface(y)+d+max(0,(1-t*t))*(.018+.004*cos(13*pi*t))*f)
                   for y,d,f in ((.235,.008,0),(.244,.014,.63),(.39,.014,.95),
                       (.486,.012,1),(.486,.006,1),(.39,.006,.95),(.246,.007,.6))]
                   for t in np.linspace(-1,1,55)]
        a.loft(cloth,profile,False)
        for start,flip in ((begin,True),(len(v)-7,False)):
            for face in [(0,1,6),(1,2,5),(1,5,6),(2,3,4),(2,4,5)]:
                tri=tuple(start+(i if v[start]==profile[0 if flip else -1][0] else 6-i) for i in face)
                fs.append(tri if flip else tri[::-1])
        path(a,'mdSeal' if hot else 'mdSand',.006,[(x+t*.16,.486,surface(.486)+.010+.018*(1-t*t))
                                                   for t in np.linspace(-1,1,23)])
        for i in SIDES:
            a.pin('mdNickel',x+i*.159,.491,surface(.491)+.014,.005,.004)
        a.box('mdIvory',(x,.559,surface(.559)+.007),(.118,.041,.006))
        for j in range(3):
            a.box('mdCase',(x,.55+j*.009,surface(.559)+.011),(.088-.01*j,.003,.002))
        # Over-door lamp and ball vent clusters.
        x=s*.302
        a.pad(trim,(x,1.152,1.327),(.159,.044,.097),.023,1)
        for i in SIDES:
            xx=x+i*.034
            a.pin('mdNickel',xx,1.134,1.327,.031,-.013,1)
            a.pin('mdBlack' if i<0 else 'mdIvory',xx,1.122,1.327,.024,-.01,1)
            if i<0:
                for z in (-.010,0,.010):
                    a.box('mdSteel',(xx,1.11,1.327+z),(.040,.005,.003))
        for z in (1.192,1.618):
            a.pin('mdSteel',s*.414,0,z,.034,.006,1)
            seam(a,'mdNickel',.004,[(s*.414+.024*cos(t),.008,z+.024*sin(t))
                  for t in np.arange(14)*tau/14])
    if hot:
        # Non-slip floor runners and removable cargo tie-down tracks.
        for x in (-.327,0,.327):
            a.pad('mdTwine',(x,.002,1.3),(.195,.004,.39),.028,1)
            for n in range(21):
                a.box('mdMesh',(x,.005,1.135+.016*n),(.174,.002,.006))
        for x in (-.153,.153):
            a.box('mdNickel',(x,.004,1.376),(.034,.008,.582))
            for i in range(16):
                a.pin('mdSeal',x,.008,1.123+i*.033,.008,.001,1)
        a.pad('mdSlate',(0,.954,1.273),(.179,.18,.026),.016)
        for row in (0,1):
            for x in (-.047,0,.047):
                a.pin('mdNickel',x,.923+row*.068,1.283,.013,.011)
                a.pin('mdBlack',x,.923+row*.068,1.294,.009,.004)
    else:
        a.pad('mdBuck',(0,.004,1.367),(.931,.008,.545),.037,1)
        a.pad('mdCarpet',(0,.009,1.367),(.914,.004,.531),.033,1)
        a.pad('mdOak',(0,.961,1.278),(.173,.156,.031),.029)
        for y in (.939,.988):
            a.pad('mdKey',(0,y,1.292),(.125,.031,.018),.015)
            for i in range(7):
                a.box('mdSteel',((i-3)*.015,y,1.303),(.004,.023,.005))
    # Rear window upper header: liner returns to the truss at the
    # removable rear seat backs. Mesh-service finish exposes the ribs.
    for s in SIDES:
        a.loft('mdPewter' if hot else 'mdSand',[[ (s*x,y,z) for x,y in
                 ((.374,1.15),(.395,1.094),(.442,.976),(.439,1.133),(.409,1.173)) ]
                  for z in (1.658,1.784)])
        for z in (1.434,1.548):
            a.pin('mdSteel',s*.419,1.105,z,.007,-.016,1)
        if not hot:
            # Folded flight card in the elastic pocket, visible above the lip.
            a.loft('mdIvory', [[(s*.32+x,y,surface(y)+d) for x,d in
                        ((-.117,.012),(.117,.012),(.117,.014),(-.117,.014))]
                      for y in (.473,.522)])
            for x in range(5):
                y=.508
                a.box('mdOak',(s*.32-.086+x*.043,y,surface(y)+.016),(.031,.003,.003))
    if hot:
        # Passenger headset hung at the centre post. The spring and cable
        # are curved tubing. The plug runs to the upper intercom sockets.
        a.pin('mdNickel',0,1.095,1.25,.013,.078)
        a.pin('mdSeal',0,1.095,1.327,.021,.01)
        for d in (-.016,.016):
            path(a,'mdBlack',.004,[(.092*cos(t),1.003+.110*sin(t),1.30+d)
                                     for t in np.linspace(-.25,pi+.25,30)])
        path(a,'mdCanvas',.016,[(.092*cos(t),1.003+.110*sin(t),1.30)
                                 for t in np.linspace(.33*pi,.67*pi,15)])
        for s in SIDES:
            for x,r,mat in ((.094,.06,'mdBlack'),(.082,.061,'mdSlate'),(.06,.055,'mdSeal')):
                a.pad(mat,(s*x,.945,1.30),(.025,2*r,1.49*r),.041,0,.009)
            a.pin('mdSteel',s*.105,.965,1.3,.009,s*.007,0)
        path(a,'mdBlack',.004,[(-.105,.955,1.3),(-.136,.917,1.29),(-.128,.88,1.29),
                  (-.111,.851,1.299),(-.07,.847,1.309),(-.047,.901,1.307),(-.047,.923,1.286)])
        path(a,'mdKey',.004,[(.11,.946,1.3),(.132,.882,1.305),(.122,.868,1.315),(.081,.86,1.325),(.034,.856,1.326)])
        a.pad('mdBlack',(.03,.856,1.326),(.046,.025,.030),.011)
    o.save(a,'Cabin map pockets and fittings')


def controls(o,hot):
    a=Parts()
    for side in SIDES:
        label='L' if side<0 else 'R'
        x=.286*side
        # The C-bend clears the front of the crash box and brings
        # the grip back over the pilot's lap.
        z=.355 if hot else .348
        a.pad('mdSeal',(x,.021,z),(.138,.042,.134),.037,1)
        a.pin('mdKey',x,.041,z,.058,.014,1)
        for t in np.arange(6)*pi/3:
            a.pin('mdNickel',x+.048*cos(t),.055,z+.048*sin(t),.004,.002,1)
        b=Parts()
        b.pin('mdSteel',x,.061,z,.029,.027,1)
        path(b,'mdCase' if hot else 'mdPanel',.016,[(x,y,z+d) for y,d in
            ((.066,0),(.171,-.012),(.27,-.038),(.328,-.038),(.383,-.021),
             (.428,.013),(.462,.054),(.479,.101),(.482,.160))],14)
        b.pin('mdSteel',x,.481,z+.129,.019,.046)
        zg=z+.157
        b.pin('mdBlack',x,.477,zg,.023,.025,1)
        b.rod('mdSeal',(x,.49,zg),(x,.625,zg-.023),.022,14)
        for i in range(8):
            b.pin('mdCanvas',x,.51+i*.011,zg-.004-i*.0019,.023,.005,1)
        b.pad('mdBlack',(x,.634,zg-.02),(.071,.062,.069),.019,2,.013)
        b.pin('mdKey',x-.015,.64,zg+.012,.012,.008)
        b.pin('mdStop',x+.014,.64,zg+.012,.008,.007)
        b.pin('mdSteel',x-.014,.662,zg-.02,.008,.008,1)
        b.pin('mdBlack',x-.014,.669,zg-.02,.014,.01,1)
        b.line('mdStop',.006,(x,.619,zg-.051),(x,.588,zg-.057),(x,.58,zg-.048))
        if hot:
            b.box('mdWhite',(x,.619,zg+.015),(.027,.003,.002))
            b.pin('mdNickel',x-.035,.628,zg-.028,.009,-.01,0)
        o.joint(b,'Cyclic '+label,'ailerons',(x,.071,z),Z,-.145)
        o.rig[-1]['pitch']=.155
        # One collective on the left of each seat. Upper and lower throttle
        # collars, friction nut, ribbed grip and end switch.
        x=-.514 if side<0 else (.057 if hot else .038)
        z=.781
        a.pad('mdPanel',(x,.075,z),(.065,.150,.133),.023,0)
        for i in SIDES:
            a.box('mdSteel',(x+.026*i,.188,z),(.008,.115,.061))
            a.pin('mdNickel',x+.030*i,.213,z,.014,i*.005,0)
        b=Parts()
        b.pin('mdKey',x-.019,.213,z,.026,.038,0)
        def point(u):
            return (x,.213+.154*u,z-u*.439)
        # Socket seats inside the hub at the lower end of the common tube.
        b.rod('mdSteel',point(.031),point(.118),.018,14)
        b.rod('mdPanel',point(.108),point(.895),.015,12)
        for lo,hi,mat,r in ((.215,.257,'mdBlack',.020),(.487,.528,'mdSteel',.021),
                            (.532,.565,'mdNickel',.020),(.565,.895,'mdSeal',.020),
                            (.894,.92,'mdSteel',.019),(.92,.994,'mdBlack',.023)):
            b.rod(mat,point(lo),point(hi),r,16)
        for t in np.arange(12)*tau/12:
            off=np.array([.020*cos(t),.019*sin(t),.0067*sin(t)])
            b.rod('mdCanvas',point(.571)+off,point(.88)+off,.0022,6)
        b.rod('mdStop',point(.994),point(1.008),.009)
        o.joint(b,'Collective '+label,'collective',(x,.213,z),X,.364)
        # Anti-torque pedals have paired, opposing rotations.
        for j in SIDES:
            x=.296*side+j*.105
            z=-.020 if hot else -.011
            a.pin('mdKey',x-.048,.035,z,.018,.096,0)
            a.box('mdSteel',(x,.022,z),(.08,.021,.055))
            b=Parts()
            for s in SIDES:
                b.rod('mdPanel',(x+s*.019,.062,z+.005),(x+s*.031,.153,z+.036),.008)
            b.pin('mdNickel',x-.052,.159,z+.037,.012,.104,0)
            if hot:
                b.pad('mdKey',(x,.164,z+.040),(.109,.042,.025),.009)
                for i in range(6):
                    b.box('mdBlack',(x+(i-2.5)*.016,.164,z+.053),(.006,.032,.003))
            else:
                b.pin('mdSeal',x-.053,.159,z+.037,.017,.106,0)
                for i in range(7):
                    b.pin('mdSteel',x+(i-3)*.014-.003,.159,z+.037,.018,.006,0)
            o.joint(b,'Pedal '+label+(' port' if j<0 else ' starboard'),'yaw',(x,.035,z),X,-j*.285)
    a.pad('mdSeal',(0,.076,.732),(.235,.14,.402),.034,1)
    a.pad('mdCanvas' if hot else 'mdOak',(-.062,.228,.742),(.112,.181,.381),.032,1,.012)
    a.box('mdKey',(.038,.192,.873),(.112,.091,.080))
    o.save(a,'Control bases')


def overhead(o,hot):
    a=Parts()
    for s in SIDES:
        a.line('mdSteel',.009,(.034*s,1.183,.082),(.048*s,1.044,.058),(.035*s,1.024,.050))
    a.pad('mdCase',(0,1.045,.073),(.096,.080,.097),.019)
    a.pad('mdInk',(0,1.044,.123),(.075,.052,.008),.012)
    for i in range(-4,5):
        a.box('mdWhite',(i*.008,1.051,.128),(.002,.012 if i%3==0 else .006,.002))
    a.box('mdAmber',(0,1.035,.129),(.003,.022,.002))
    # Compact ancillary panel under the centre roof bow. Switch bodies
    # lie in the frame; only the rockers move.
    a.pad('mdSlate' if hot else 'mdBuck',(0,1.249,.67),(.153,.062,.675),.031,1)
    a.pad('mdPanel',(0,1.211,.58),(.138,.017,.326),.012,1)
    for i,channel in enumerate(('display','light')):
        x=(i-.5)*.065
        z=.513
        a.pad('mdBlack',(x,1.200,z),(.052,.012,.089),.008,1)
        for s in SIDES:
            a.box('mdSteel',(x+.022*s,1.181,z),(.005,.027,.056))
            a.box('mdWhite',(x,1.201,z+.058*s),(.023,.002,.004))

        b=Parts()
        b.pad('mdStop' if not i else 'mdIvory',(x,1.17,z),(.032,.020,.054),.005,0)
        b.box('mdWhite' if not i else 'mdBlack',(x,1.159,z-.012),(.014,.002,.004))
        o.joint(b,'Roof '+channel,channel,(x,1.17,z),X,-.422)
    for x in (-.04,0,.04):
        a.pin('mdNickel',x,1.204,.634,.014,-.01,1)
        a.pin('mdSeal',x,1.198,.634,.01,-.023,1)
        a.box('mdIvory',(x,1.174,.629),(.002,.002,.009))
    for i in range(5):
        a.pin('mdKey',.022*(i-2),1.204,.703,.008,-.008,1)
        a.pin('mdAmber' if i==2 else 'mdInk',.022*(i-2),1.197,.703,.005,-.004,1)
    a.pad('mdSteel',(0,1.214,.858),(.112,.017,.126),.024,1)
    if hot:
        for x in (-.023,.023):
            a.pin('mdCase',x,1.209,.857,.023,-.014,1)
            a.pin('mdIvory',x,1.196,.857,.016,-.005,1)
    else:
        a.pad('mdIvory',(0,1.199,.858),(.084,.016,.101),.018,1)
        for j in range(5):
            a.box('mdNickel',(0,1.19,.858+(j-2)*.017),(.080,.003,.002))
    o.save(a,'Roof switches and compass')


def numbers(a,x,y,z,value,h,mat='mdMint'):
    # Segmented counters are solid geometry in the portable model.
    for i,n in enumerate(value):
        xx=x+(i-(len(value)-1)/2)*h*.77
        if n=='.':
            a.box(mat,(xx,y-h*.45,z),(.12*h,.12*h,.001))
            continue
        for j in ('012345','12','01643','01623','5612','05623','056234','012','0123456','012356')[int(n)]:
            u,v=[(0,2),(1,1),(1,-1),(0,-2),(-1,-1),(-1,1),(0,0)][int(j)]
            w,t=(.09,.395) if u else (.47,.088)
            a.box(mat,(xx+h*.276*u,y+h*.245*v,z),(h*w,h*t,.0007))


# Small engraved strokes remain readable without an atlas or a system font.
LETTERS={
    'A':'060210324246 0343','B':'06003041423303 3344453606','C':'400011153646',
    'D':'06002041452606','E':'40000646 0333','F':'400006 0333','G':'400006464323',
    'H':'0006 4046 0343','I':'0040 2026 0646','J':'00404536160504',
    'K':'0006 40042646','L':'000646','M':'0600234046','N':'06004640',
    'O':'011030414536160501','P':'06003041423303','Q':'011030414536160501 2446',
    'R':'06003041423303 1346','S':'40100102133344453606','T':'0040 2026',
    'U':'000516364540','V':'0003264340','W':'0006234640','X':'0046 4006',
    'Y':'002340 2326','Z':'00400646','1':'012026 0646','2':'01103041420646'
}


def engraving(a,x,y,z,label,h=.005,mat='mdIvory'):
    for j,char in enumerate(label):
        for word in LETTERS.get(char,'').split():
            pts=[(x+h*(j-(len(label)-1)*.5+(int(word[n])-2)/6),
                  y+h*(3-int(word[n+1]))/6,z) for n in range(0,len(word),2)]
            a.line(mat,h*.068,*pts)


def gauge(a,x,y,r,style,angle):
    # Axial steps in the pressure case, painted indices and separate pointer.
    for z,d,k,m in ((-.003,.010,1.05,'mdSeal'),(.007,.004,1,'mdSteel'),
                    (.011,.005,.95,'mdBlack'),(.016,.002,.864,'mdInk')):
        a.rod(m,(x,y,z),(x,y,z+d),k*r,36)
    def mark(t,k,z):
        return (x+r*k*sin(t),y+r*k*cos(t),z)
    if style=='horizon':
        for s,m in ((1,'mdSky'),(-1,'mdEarth')):
            a.loft(m,[[mark(t,.791,z) for t in np.linspace(-pi/2,pi/2,21)+(0 if s==1 else pi)]
                       for z in (.018,.019)])
        for j in (-3,-2,-1,0,1,2,3):
            a.box('mdWhite',(x,y+j*.006,.020),(.015 if j%2 else .030,.001,.001))
        for s in SIDES:
            a.line('mdAmber',.0014,(x,y,.022),(x+s*.007,y-.006,.022),(x+s*.012,y,.022),(x+s*.026,y,.022))
    elif style=='heading':
        a.line('mdWhite',.001,(x,y-.021,.02),(x,y+.022,.02))
        a.line('mdWhite',.0013,(x-.018,y+.003,.02),(x+.018,y+.003,.02))
        a.line('mdWhite',.001,(x-.008,y-.016,.02),(x+.008,y-.016,.02))
    else:
        if style in ('oil','rpm','tot'):
            for lo,hi,c in ((-.999,.8,'mdMint'),(.84,1.531,'mdAmber'),(1.58,1.82,'mdStop')):
                path(a,c,r*.039,[mark(t,.617,.019) for t in np.linspace(lo,hi,12)],5)
        a.loft('mdIvory',[[mark(angle+t,k,z) for t,k in ((pi,.194),(-.42,.105),(0,.738),(.42,.105))]
                         for z in (.020,.022)])
        a.pin('mdSteel',x,y,.022,r*.12,.002)
        if style=='alt':
            a.rod('mdWhite',mark(-1,.43,.021),mark(-1,0,.021),.0016)
        if style=='rpm':
            a.rod('mdMint',mark(angle-.44,.716,.022),mark(angle,0,.022),.0012)
        if style=='vsi':
            a.box('mdWhite',(x,y-.015,.020),(.018,.001,.001))
        if style in ('alt','vsi','rpm'):
            numbers(a,x,y+.012,.020,'100' if style=='rpm' else '1013',.0043,'mdWhite')
    name={'oil':'OIL','tot':'TOT','fuel':'FUEL','rpm':'N1','alt':'ALT','speed':'KTS','vsi':'VSI','amp':'AMP'}.get(style)
    if name:
        engraving(a,x,y-.26*r,.0202,name,.0037 if r<.04 else .0046)
    if style!='horizon':
        count=48 if r>.035 else 32
        for i in range(count):
            t=i*tau/count
            if style in ('oil','rpm','tot') and 2.6<t<3.69:
                continue
            a.rod('mdIvory',mark(t,.827,.019),mark(t,.669 if i%4==0 else .755,.019),
                  .00091 if i%4==0 else .00052,5)
            if r>.035 and i%4==0:
                xx,yy,_=mark(t,.538,.019)
                numbers(a,xx,yy,.0195,str(i//4),.0046,'mdWhite')
    for s in SIDES:
        for t in SIDES:
            a.pin('mdSteel',x+s*.85*r,y+t*.85*r,.001,.0028,.004)


def knob(a,x,y,z,r=.008):
    a.pin('mdNickel',x,y,z,r*1.1,.005)
    a.pin('mdSeal',x,y,z+.0045,r,.0115)
    a.pin('mdKey',x,y,z+.0155,.81*r,.0065)
    a.box('mdWhite',(x,y+r*.384,z+.023),(.0017,r*.66,.001))


def glass(o,a):
    # Right-hand command, dual Howell units rise above outboard GDU bezels.
    for i,kind in enumerate(('nav','eng','sys','pfd')):
        x=(i-1.5)*.131
        y=.649 if i in (1,2) else .616
        o.display(a,kind,x,y,.018,.096,.152)
        a.pad('mdBlack',(x,y-.092,.008),(.115,.026,.016),.006)
        for s in SIDES:
            knob(a,x+.045*s,y-.091,.015,.008)
        for n in range(7):
            a.box('mdKey',(x+.054,y+.019*(n-3),.020),(.009,.013,.005))
            a.box('mdWhite',(x+.054,y+.019*(n-3),.023),(.006,.0015,.001))
        for j in range(-2,3):
            a.box('mdPanel',(x+.013*j,y-.09,.017),(.010,.008,.005))
            a.box('mdWhite',(x+.013*j,y-.09,.020),(.005,.001,.001))
    o.display(a,'touch',0,.482,.019,.128,.058)
    o.display(a,'standby',.125,.458,.017,.058,.051)
    knob(a,.072,.484,.016,.006)
    a.pad('mdCase',(.211,.454,.009),(.078,.067,.016),.012)
    a.box('mdLCD',(.211,.454,.018),(.065,.043,.003))
    numbers(a,.211,.463,.020,'03481',.012)
    numbers(a,.211,.445,.020,'1356',.011)
    engraving(a,-.133,.418,.004,'AUX',.007)
    engraving(a,.212,.408,.004,'HOURS',.006)
    a.pad('mdSeal',(-.133,.455,.011),(.041,.055,.021),.006)
    a.box('mdStop',(-.133,.456,.027),(.018,.027,.011))
    for i in (-1,1):
        a.box('mdWhite',(-.133,.456+i*.018,.024),(.027,.002,.002))


def analog(o,a):
    # Earlier left-command 500E layout. Separate cans, dial faces,
    # flight group, central engine column and two lower radio heads.
    for x,y,r,style,t in [
            (-.112,.651,.042,'horizon',0),(-.015,.651,.042,'alt',.537),
            (-.211,.651,.042,'speed',-1.79),(-.112,.554,.042,'heading',0),
            (-.015,.554,.042,'vsi',-pi/2),(-.015,.456,.042,'oil',-.6),
            (.067,.665,.031,'oil',-.34),(.136,.665,.031,'tot',.284),
            (.205,.665,.031,'rpm',.721),(.067,.593,.031,'rpm',.04),
            (.136,.593,.031,'fuel',-.898),(.067,.521,.031,'tot',.511),
            (.136,.521,.031,'oil',-.169),(.067,.45,.031,'amp',.104)]:
        gauge(a,x,y,r,style,t)
    x,y=-.211,.554
    o.display(a,'dial',x,y,.015,.068,.068)
    sweep(a,'mdSteel',[[ (x+r*cos(t),y+r*sin(t),z)
                 for r,z in ((.043,.015),(.043,.019),(.035,.021),(.034,.015))]
                for t in np.linspace(0,tau,41)],False)
    a.pad('mdSeal',(-.162,.456,.009),(.184,.086,.021),.008)
    o.display(a,'nav',-.199,.445,.031,.082,.044)
    knob(a,-.091,.444,.020,.009)
    for i in range(12):
        a.box('mdSteel',(-.243+i*.014,.487,.021),(.010,.008,.004))
    for i in range(4):
        for j in range(3):
            a.box('mdKey',(-.143+i*.011,.427+j*.015,.023),(.008,.009,.007))
    a.pad('mdSeal',(.177,.455,.006),(.131,.081,.018),.005)
    a.box('mdLCD',(.158,.478,.016),(.076,.02,.003))
    numbers(a,.158,.478,.018,'120.30',.011)
    for i in range(4):
        for j in range(3):
            a.box('mdSteel',(.131+i*.018,.426+j*.015,.018),(.012,.009,.005))
    for y in (.433,.468,.56):
        knob(a,.221,y,.016)
    a.box('mdCase',(.212,.602,.007),(.069,.057,.014))
    a.box('mdLCD',(.212,.602,.016),(.059,.036,.005))
    numbers(a,.212,.602,.020,'1674',.013)
    # Linear caution and warning strip under the coaming.
    a.pad('mdBlack',(0,.726,.028),(.454,.032,.066),.01)
    for i in range(14):
        x=-.209+.027*i
        a.box(('mdRed' if i<3 else 'mdKey' if i%3 else 'mdBrass'),(x,.726,.062),(.024,.017,.004))
        for y in (.723,.729):
            a.box('mdIvory',(x,y,.065),(.015 if i%2 else .010,.001,.001))
    for i in range(3):
        knob(a,.159+i*.024,.726,.061,.006)


def instrument_panel(o,hot):
    a=Parts()
    w=.559 if hot else .542
    h=.356 if hot else .349
    yc=.58 if hot else .575
    m='mdPanel' if hot else 'mdCase'
    a.loft('mdCase',[[ (u,yc+v,z) for u,v in arc(w*f,h*f,.042,8)]
                       for f,z in ((.67,-.299),(.88,-.239),(1,-.117),(1,-.009))])
    a.pad(m,(0,yc,-.007),(w,h,.017),.042)
    edge=[(-w/2-.006,.535),(-w/2-.028,.69),(-w/2-.027,.75),
          (-w/2-.016,.77),(-w/2+.009,.783),(0,.783)]
    if not hot:
        edge=[(-w/2-.004,.46),(-w/2-.015,.64),(-w/2-.015,.717),(-w/2-.01,.746),
              (-w/2+.016,.76),(0,.76)]
    edge+= [(-x,y) for x,y in edge[-2::-1]]
    sweep(a,'mdBlack',[[ (x*f,yc+(y-yc)*f,z) for f,z in ((1,-.121),(1,.084),(1.033,.084),(1.033,-.121)) ]
                      for x,y in edge])
    path(a,'mdKey',.005,[(x,y,.084) for x,y in edge])
    # Close the back of the overhanging hood against the instrument bin.
    sweep(a,'mdCase',[[ (x*f,yc+(y-yc)*f,z) for f,z in ((.80,-.112),(1.022,-.112),
                      (1.022,-.091),(.80,-.091)) ] for x,y in edge])
    for s in SIDES:
        a.rod('mdSteel',(w*.44*s,.593,-.152),(.549*s,.713,-.130),.014)
        for y in (.449,.511,.628,.697,.731):
            a.pin('mdNickel',s*(w/2-.012),y,.001,.0035,.002)
        a.pin('mdKey',s*w*.476,.574,-.085,.044,s*.019,0)
        a.pin('mdInk',s*w*.5,.574,-.085,.037,s*.014,0)
        for y in (-.018,0,.018):
            a.box('mdSteel',(s*(w*.5+.014),.574+y,-.085),(.004,.005,.064))
    if hot:
        glass(o,a)
        # Hardware below the right standby instrument, including the
        # key projecting through the panel and the split ring below it.
        a.pin('mdSteel',.073,.339,.016,.012,.018)
        a.pin('mdInk',.073,.339,.034,.009,.004)
        a.pad('mdNickel',(.073,.339,.052),(.015,.008,.032),.003,1)
        seam(a,'mdNickel',.0016,[(.073+.013*cos(t),.327+.014*sin(t),.064)
                                 for t in np.arange(18)*tau/18])
        path(a,'mdBrass',.003,[(.077,.315,.064),(.086,.305,.069),(.09,.29,.078)])
        for i in SIDES:
            a.pin('mdSteel',i*.163,.411,.001,.005,.005)
        # Two separate stops on the lower radio face.
        for i in SIDES:
            a.box('mdSteel',(i*.066,.482,.026),(.004,.062,.013))
    else:
        analog(o,a)
        # Removable navigation unit on the example in the Radecki photo.
        x=.139
        a.pad('mdKey',(x,.775,-.022),(.107,.015,.056),.007,1)
        a.pin('mdSteel',x-.038,.789,-.022,.012,.076,0)
        a.pad('mdCase',(x,.834,-.019),(.144,.083,.055),.013)
        a.pad('mdInk',(x-.018,.835,.011),(.096,.068,.007),.006)
        a.pad('mdLCD',(x-.018,.835,.015),(.089,.061,.003),.004)
        for i in range(5):
            a.box('mdKey',(x+.048,.808+.013*i,.013),(.023,.009,.009))
        a.rod('mdBlack',(x+.051,.865,-.028),(x+.051,.939,-.048),.005)
        a.line('mdBand',.004,(x+.069,.829,-.018),(.225,.793,-.038),
               (.243,.754,-.087),(.236,.699,-.159))
    o.save(a,'Flight instruments')
    # The sloping radio pedestal is a separate station with a narrower foot.
    a=Parts()
    a.loft(m,[[ (x,y,z) for x,z in arc(w1,d,.022) ]
               for y,w1,d in ((0,.237,.33),(.302,.254,.37),(.402,.439,.384),(.421,.462,.382))])
    # Translate this column forward, keeping the radio face at station zero.
    for v,_ in a.groups.values():
        v[:]=np.asarray(v)-[0,0,.184]
    a.pad('mdCase',(0,.354,.007),(.246,.079,.021),.01)
    for j in range(2):
        for i in range(6):
            x=(i-2.5)*.037
            y=.339+j*.033
            if i==3 and j==1:
                knob(a,x,y,.019,.011)
            else:
                a.pin('mdNickel',x,y,.017,.008,.005)
                a.rod('mdSteel',(x,y,.022),(x,y+.008,.038),.003)
                a.rod('mdBlack' if i!=0 else 'mdStop',(x,y+.006,.032),(x,y+.011,.045),.0045)
            engraving(a,x,y-.011,.019,('BAT GEN PWR LT PIT AUX'.split() if j==0 else
                                          'FUEL AIR HT DIM NAV TEST'.split())[i],.0041)
    for s in SIDES:
        a.pin('mdNickel',s*.144,.375,.002,.013,.024)
        a.pin('mdStop' if s<0 else 'mdBlack',s*.144,.375,.024,.016,.017)
        engraving(a,s*.144,.375,.042,'FUEL' if s<0 else 'PULL',.0047)
    d=.28 if hot else .206
    b=Parts()
    length=sqrt(d*d+.225**2)
    b.pad('mdCase' if hot else 'mdPanel',(0,-length/2,-.012),(.253,length,.037),.015)
    b.pad('mdSeal',(.087,-length/2,.006),(.071,length-.02,.013),.006)
    for j in range(10):
        for i in range(3):
            x=.088+(i-1)*.020
            y=-.03-j*(length-.06)/9
            if hot and j in (2,7) and i==1:
                continue
            b.pin('mdSteel',x,y,.012,.0079,.005)
            b.pin('mdBlack',x,y,.017,.0066,.009)
            b.box('mdWhite',(x,y,.026),(.005,.002,.001))
    if hot:
        b.pad('mdPanel',(-.038,-.145,.011),(.163,.255,.016),.009)
        for i in range(4):
            b.pin('mdNickel',-.108,-.041-.069*i,.019,.003,.002)
            b.pin('mdNickel',.031,-.041-.069*i,.019,.003,.002)
        engraving(b,-.039,-.057,.020,'ROTOR BRAKE',.006)
        engraving(b,-.039,-.074,.020,'RELEASE',.005)
        b.box('mdKey',(-.039,-.163,.019),(.059,.138,.004))
        b.box('mdBlack',(-.039,-.163,.023),(.021,.122,.008))
        b.rod('mdSteel',(-.039,-.159,.027),(-.039,-.221,.051),.008)
        b.pin('mdSeal',-.076,-.221,.051,.012,.074,0)
        for i in SIDES:
            b.pin('mdSteel',-.039+i*.038,-.221,.051,.0125,i*.006,0)
        ys=[-.31]
    else:
        ys=[-.044,-.117,-.19,-.263]
    for j,y in enumerate(ys):
        b.pad('mdBlack',(-.038,y,.011),(.16,.063,.017),.006)
        b.box('mdLCD',(-.041,y+.011,.021),(.102,.026,.003))
        numbers(b,-.041,y+.011,.023,('118.70','124.95','1200','0345')[j],.014,
                'mdAmber' if j==1 else 'mdMint')
        for i in range(6):
            b.box('mdKey',(-.083+i*.017,y-.015,.022),(.013,.01,.007))
        for x in (-.103,.024):
            knob(b,x,y,.02,.009)
    for mat,(v,f) in b.groups.items():
        # Local face normal points upwards and aft.
        verts,faces=a.groups[mat]
        off=len(verts)
        verts.extend((x,.316+(y*.225+z*d)/length,(-y*d+z*.225)/length) for x,y,z in v)
        faces.extend((i+off,j+off,k+off) for i,j,k in f)
    a.loft('mdCase',[[ (x,y,z) for y,z in ((.012,-.063),(.012,d),(.09,d),(.317,0),(.317,-.063)) ]
                      for x in (-.116,.116)])
    o.save(a,'Pedestal')
    # Portable extinguisher on the opposite pillar to the command seat.
    a=Parts()
    x=(-1 if hot else 1)*.519
    for y in (.332,.492):
        a.box('mdKey',(x,y,.039),(.099,.026,.082))
    a.loft('mdStop',[[ (x+r*cos(t),y,.075+r*sin(t)) for t in np.arange(20)*tau/20]
                       for y,r in ((.279,.034),(.295,.046),(.53,.046),(.553,.037),(.564,.018))])
    for y in (.328,.49):
        a.pin('mdSteel',x,y,.075,.048,.017,1)
    a.pin('mdWhite',x,.36,.075,.047,.11,1)
    for i in range(7):
        a.box('mdRed' if i==0 else 'mdPanel',(x,.453-i*.012,.122),(.035 if i else .051,.004,.003))
    a.pin('mdNickel',x,.561,.075,.016,.04,1)
    a.pin('mdKey',x,.579,.081,.018,.018)
    a.pin('mdIvory',x,.579,.099,.014,.003)
    a.box('mdSteel',(x,.598,.099),(.021,.012,.106))
    a.line('mdBlack',.008,(x,.592,.058),(x,.572,.03),(x,.536,.011),(x,.393,.006))
    o.save(a,'Fire bottle')


def build(o,k):
    hot=k=='md530f'
    enclosure(o,hot)
    for rear in (False,True):
        seats(o,hot,rear)
    cabin(o,hot)
    controls(o,hot)
    instrument_panel(o,hot)
    overhead(o,hot)
    labels=[]
    def view(eye,target,fov,zh,en,ja):
        o.view(eye,target,fov)
        labels.append([zh,en,ja])
    pilot=1 if hot else -1
    view([0,.977,.973],[0,.522,.093],79,'座艙全景','Cockpit panorama','操縦室全景')
    view([pilot*.284,.928,.794],[pilot*.091,.635,-.015],70,
         '右座駕駛' if hot else '左座駕駛','Right command' if hot else 'Left command','右操縦席' if hot else '左操縦席')
    view([-pilot*.276,.91,.769],[-pilot*.085,.451,.139],76,
         '左座副駕駛' if hot else '右座副駕駛','Left copilot' if hot else 'Right copilot','左副操縦席' if hot else '右副操縦席')
    view([.069,.845,.751],[0,.277,.242],72,'中央台與操縱桿','Pedestal and controls','中央台と操縦桿')
    view([0,.686,.494],[0,.568,0],56,'四屏與備用儀表' if hot else '飛行與發動機儀表',
         'Four displays and standby' if hot else 'Flight and engine gauges','四画面と予備計器' if hot else '飛行・エンジン計器')
    view([-.424,.779,1.245],[.116,.461,1.606],85,'後艙網布座椅' if hot else '後艙軟墊座椅',
         'Aft mesh seats' if hot else 'Aft upholstered seats','後部メッシュシート' if hot else '後部クッションシート')
    view([.33,1.031,1.635],[-.188,.564,1.165],85,'隔框與收納袋','Partition and pockets','隔壁と収納ポケット')
    view([.43,.776,1.407],[-.568,.524,1.444],74,'左後門與門檻','Left aft door and sill','左後扉とステップ')
    view([-.298,1.066,1.50],[-.25,.748,.538],63,'後座前望','Passenger sightline','後席からの眺め')
    view([-.049,.869,.743],[0,1.231,.595],84,'頂窗與電源開關','Skylights and power','天窓と電源スイッチ')
    view([.026,1.042,.217],[0,.444,.831],75,'前座安全帶','Crew restraints','前席の安全ベルト')
    if hot:
        view([-.21,.569,1.186],[0,.307,1.417],54,'網布椅拉環','Mesh seat loops','メッシュ座面のループ')
    else:
        view([.319,1.01,.347],[.134,.805,-.018],47,'加裝導航器','Portable navigator','後付け航法装置')
    return dict(suite='Garmin G500H TXi / Howell' if hot else 'Analog / T-panel',
                deck='MD 530F' if hot else 'MD 500E',engines=1,width=1.245,
                height=1.28 if hot else 1.29,seats=5,labels=labels)
