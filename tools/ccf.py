"""ARJ21-700CCF main door. SD294–427, COMAC ACAP §2. Station in metres."""
from math import radians, sqrt

def freight_conversion(hull,jets,c,d):
    a,b=294*.0254,427*.0254
    lo=2.43
    hi=lo+2.0066
    key='main_cargo'
    jets.opening_door(hull,key,a,b-a,lo,hi-lo,1,True)
    d.RIG[key]['angle']=radians(132)
    def at(s,z,off=0,side=1):
        r,h,u=c.profile(jets.HULL,s)
        return jets.X(s),side*(r*sqrt(1-((z-h)/u)**2)+off),z
    def rail(label,p,t,r=.014,m='steel',j=None):
        c.rod(label,p,t,r,d.M[m],'fuselage',j)
    for i in range(10):
        s=a+.128+(b-a-.256)*i/9
        for j in range(12):
            z=lo+.09+j*.145
            rail('CCF door stiffener',at(s,z,-.052),at(s,z+.145,-.052),.021,'trim',key)
        rail('Door hook',at(s-.048,lo+.07,-.051),at(s+.048,lo+.07,-.051),.024,'steel',key)
        rail('Load roller',(jets.X(s),.36,lo+.055),(jets.X(s),1.477,lo+.055),.043)
        rail('Hinge barrel',at(s-.101,hi,.029),at(s+.101,hi,.029),.024)
    for z in (lo+.14,lo+1.22,hi-.11):
        rail('CCF cross member',at(a+.073,z,-.076),at(b-.073,z,-.076),.025,'trim',key)
    # Show the transfer area and far-side liner when the hatch is open.
    for i in range(6):
        s=a+.184+i*.534
        d.mesh('CCF hold liner',[(jets.X(x),.35,z) for x,z in
            ((s-.148,lo+.14),(s+.367,lo+.14),(s+.367,hi-.17),(s-.148,hi-.17))],
            [(0,1,2,3)],'control','fuselage')
        rail('CCF protective strip',(jets.X(s-.134),.36,lo+.16),(jets.X(s-.134),.36,hi-.181),.021,'trim')
    for z in (lo+.28,lo+.376,hi-.21):
        rail('CCF rub rail',(jets.X(a+.022),.39,z),(jets.X(b-.022),.39,z),.025,'steel')
    for i in range(4):
        s=a+.168+i*.969
        rail('CCF restraint lock',(jets.X(s),1.312,lo+.083),(jets.X(s+.142),1.312,lo+.083),.03,'blue')
    for side,end in ((1,19.97),(-1,19.05)):
        for s,t,j in [(5.04,a-.02,None),(a+.02,b-.02,key),(b+.02,end,None)] if side==1 else [(5.04,end,None)]:
            for z,r,m in ((2.91,.017,'trim'),(2.966,.008,'steel')):
                rail('CCF lower cheatline',at(s,z,.007,side),at(t,z,.007,side),r,m,j)
        for i in range(13):
            s=11.17+.59*i
            for z in (3.39,3.665):
                rail('CCF plugged bay fasteners',at(s-.046,z,.008,side),at(s+.046,z,.008,side),.007,'trim')
