"""An-38-100. Outer wing chord 2.2 m to 1.1 m, twin fins 5.14 m apart."""
from an38_frame import *
from an28_surfaces import loft,knuckle,tabrow,wing,HT,VT

TY=2.57
def tail(j,tag):
    def st(y,s,r=0):return P(s,j*y,3.065+math.tan(rad(2))*(14.144-s)+r)
    def box(y):
        a=13.686-.061*y
        length=(14.758-a)/.685
        return tabrow(lambda f,l:st(y,a+f*length,l*d.naca(f,.117)*length),0,.685,37)
    loft('Stabilizer',[box(y) for y in span(0,TY,32)],'ivory',HT)
    for i in range(16):
        def boot(y):
            a=13.686-.061*y
            length=(14.758-a)/.685
            return [st(y,a+f*length-.002,l*(d.naca(f,.117)*length+.002))
                    for l in (1,-1) for f in ease(0,.093,13)[::-l]]
        loft('Tail boot',[boot(v) for v in [i*.151+.132,(i+1)*.151+.132]],
             'ink' if i%2==0 else 'ivory',HT)
    k='elev_'+tag
    joint(k,st(.264,14.778),Y,rad(30),'elevators',HT,motion=[(-1,-23/30),(0,0),(1,1)])
    for y in [.373,1.272,2.14]:
        r=st(y,14.778)
        knuckle(r,Y,k,HT)
        pin('Elevator horn',r,r-.089*X,.008,'steel',k,HT)
        for a in [-.024,.024]:pin('Elevator clevis',r+a*Y,r+a*Y+.056*X,.007,'metal',part=HT)
    for a,b,end in [(.265,.531,1),(.531,1.726,.699),(1.726,2.134,1)]:
        def elevator(y):
            return tabrow(lambda f,l:st(y,14.801+.556*f,l*(.052*math.sqrt(max(0,(1-f)**2-(max(0,.151-f)*5)**2))+.003)),0,end)
        loft('Elevator',[elevator(y) for y in span(a,b,15)],'control',HT,k)
    tab='trim_'+tag
    joint(tab,st(.549,15.209),Y,rad(20),'trim',HT,parent=k,motion=[(-1,-1),(0,0),(1,1)])
    loft('Trim tab',[tabrow(lambda f,l:st(y,15.209+.148*f,l*(.015-.012*f)),0,1)
        for y in [.546,.752,1.467,1.715]],'dural',HT,tab)

    rows=[(2.18,13.929,14.316,.53),(2.2,13.873,14.592,.64),(2.248,13.816,14.723,.794),
          (2.351,13.768,14.825,.97),(2.879,13.637,14.825,1.04),(3.314,13.561,14.825,1.127),
          (3.491,13.612,14.825,1.085),(4.394,14.163,14.825,.95),
          (4.831,14.432,14.825,.87),(4.939,14.515,14.774,.787),
          (5.031,14.669,14.762,.544),(5.05,14.71,14.739,.35)]
    def core(z,u,l,off=0):
        a,b,w=c.profile(rows,z)
        return P(a+(b-a)*u,j*TY+l*(w*d.naca(.63*u,.129)*1.536+off),z)
    loft('Twin fin',[tabrow(lambda f,l:core(z,f,l),0,1,41) for z in span(2.18,H,91)],'ivory',VT)
    for i in range(21):
        def edge(z):
            a,b,_=c.profile(rows,z)
            return [core(z,f,l,.0024) for l in [1,-1] for f in span(0,min(.187,.124/(b-a)),10)[::-l]]
        strip('Fin boot',[edge(z) for z in span(2.277+i*.122,2.277+(i+1)*.122,9)],
              'graphite' if not i%2 else 'ivory',VT,None,True)
    r='rudder_'+tag
    hp=14.85
    joint(r,P(hp,j*TY,3.238),Z,rad(-27),'rudder',VT,
          motion=[(-1,-1 if j<0 else -18/27),(0,0),(1,1 if j>0 else 18/27)])
    for z in [2.544,3.301,4.762]:
        p=P(hp,j*TY,z)
        knuckle(p,Z,r,VT)
        pin('Rudder arm',p,p-.076*X,.007,'metal',r,VT)
        for f in [-.024,.024]:pin('Fin socket',p+Z*f,p+Z*f+.042*X,.006,'metal',part=VT)
    cmd=[(2.363,14.881,14.938,.538),(2.391,14.881,15.121,.697),
         (2.479,14.879,15.506,.927),(2.543,14.879,15.615,.963),
         (3.531,14.879,15.668,1),(4.612,14.879,15.656,.964),
         (4.83,14.879,15.644,.938),(4.93,14.857,15.413,.918),
         (5.011,14.818,15.125,.864),(5.047,14.804,14.863,.435)]
    def aft(z,t,l,off=0):
        a,b,w=c.profile(cmd,z)
        width=.058*(1-t)+.003
        if t<.068:width*=math.sqrt(max(0,1-((.068-t)/.068)**2))
        return P(a+(b-a)*t,j*TY+l*(w*width+off),z)
    for a,b,ratio in [(2.363,3.119,1),(3.119,3.946,.746),(3.946,5.047,1)]:
        loft('Rudder',[tabrow(lambda f,l:aft(z,f,l),0,ratio,36)
             for z in sorted(set(span(a,b,48))|{z for z,*_ in cmd if a<z<b})],'control',VT,r)
    trim='yaw_tab_'+tag
    joint(trim,P(15.487,j*TY,3.237),Z,rad(14),'yaw_trim',VT,parent=r,motion=[(-1,-1),(0,0),(1,1)])
    loft('Rudder tab',[tabrow(lambda f,l:P(15.487+.183*f,j*TY+l*(.017-.014*f),z),0,1)
        for z in [3.132,3.271,3.738,3.931]],'dural',VT,trim)
    # 3810001 diagonal and keyline. The upper ends turn with the rudders.
    for l in [-1,1]:
        for aa,bb,col in [(0,.262,'lacquer'),(-.068,-.044,'metal')]:
            for profile,fn,key in [(rows,core,None),(cmd,aft,r)]:
                lines=[]
                for z in span(2.61,4.925,171):
                    a,b,_=c.profile(profile,z)
                    start=13.562+.822*(z-2.61)
                    x,y=max(a+.008,start+aa),min(b-.006,start+bb)
                    if x>=y:continue
                    lines.append([fn(z,(s-a)/(b-a),l,.004) for s in span(x,y,7)])
                strip('Fin sash',lines,col,VT,key)
        for z,col in [(4.426,'lacquer'),(4.499,'marine'),(4.572,'ivory')]:
            strip('Tricolor',[[core(h,f,l,.003) for f in span(.318,.921,18)]
                for h in span(z,z+.073,4)],col,VT)
    oval('Fin beacon',P(14.702,j*TY,5.015),(.048,.028,.035),'red',VT)
def install():
    for j,t in SIDES:
        wing(j,t,series38=True)
        tail(j,t)
