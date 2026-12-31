"""Main deck sections, keyed to the individual -P2F/BCF shell rather than
stretching a regional jet. Stations, patterns and load samples are indicative.
"""
from math import sqrt, ceil
from airliner_interiors import Airliner, Parts

# Aperture (m), front edge of door, aft limit of exhibit, number of roller
# trails, lashing bars in the door leaf, loaded pallet stations per lane.
HOLDS = {
    'e190f': (3.10,1.89,4.91,22.7,5,8,5),
    'a320p2f': (3.58,2.15,5.21,22., 7,10,4),
    'a321p2f': (3.58,2.15,5.79,26., 7,10,6),
    'a332p2f': (3.58,2.56,6.16,33.,10,12,5),
    'a333p2f': (3.58,2.56,6.63,37.,10,12,7),
    'b738bcf': (3.56,2.18,5.38,23., 6, 9,5),
}


def install(m,k,tail):
    span,h,start,end,tracks,ribs,stations=HOLDS[k]
    stop=start+span
    wide=k.startswith('a33')
    bcf=k=='b738bcf'
    ej=k=='e190f'
    half=m['width']/2
    roof=h+(.108 if ej else .155 if wide else .094)
    barrier=4.14 if wide else 3.84
    o=Airliner({'e190f':'e190','a320p2f':'a320','a321p2f':'a321','b738bcf':'b738'}.get(k,'a320'))  # mesh writer only
    o.meshes,o.rig=m['meshes'],m['rig']
    o.views=m['views'][:5]
    m.update(freighter=True,layout='1',seats=1,rows=1,ports=[],pitch=0,height=roof,
             hold551={'door':[span,h],'tracks':tracks,'loaded':stations*(2 if wide else 1)})
    def side(y):
        return half*sqrt(1-((y-(.65 if wide else .55))/(roof*(1.07 if wide else 1.02)))**2)
    def skin(a,mat,sign,l,r,lo,hi):
        rows=[]
        for i in range(41):
            y=lo+(hi-lo)*i/40
            x=side(y)*sign
            rows.append([(x,y,l),(x,y,r),(x+sign*.042,y,r),(x+sign*.042,y,l)])
        a.loft(mat,rows)
    a=Parts()
    skin(a,'liner',1,2.52,end,0,roof)
    for l,r,lo in ((2.52,start,0),(start,stop,h+.001),(stop,end,0)):
        skin(a,'liner',-1,l,r,lo,roof)
    mid=(end+2.52)/2
    a.box('shell',(0,roof+.025,mid),(2*side(roof)+.061,.05,end-2.52))
    a.box('slate',(0,-.042,mid),(2*side(0)+.084,.08,end-2.52))
    for z in (2.52,barrier,end):
        a.loft('edge',[[(-side(y),y,z),(side(y),y,z),(side(y),y,z+.044),(-side(y),y,z+.044)]
                       for y in [roof*i/40 for i in range(41)]])
    for s in (-1,1):
        for i in range(ceil((end-3)/.88)):
            z=3+.88*i
            if s<0 and start-.04<z<stop+.04:continue
            for j in range(10):
                y=.07+j*(roof-.14)/10
                v=y+(roof-.14)/10
                a.rod('grey',(s*side(y),y,z),(s*side(v),v,z),.009,8)
        for i in range(int((end-3)/1.6)):
            z=3.48+i*1.6
            x=s*(.95 if wide else .48)
            a.pad('alloy',(x,roof-.014,z),(.185,.03,1.28),.012,1)
            a.pad('warm' if bcf else 'lamp',(x,roof-.035,z),(.13,.016,1.13),.012,1)
    o.save(a,'Cabin contour and cargo bulkheads')
    a=Parts()
    skin(a,'pearl',-1,start+.002,stop-.002,.002,h-.002)
    for i in range(ribs):
        z=start+.072+i*(span-.144)/(ribs-1)
        for j in range(12):
            y=.057+(h-.14)*j/12
            v=y+(h-.14)/12
            a.rod('alloy',(-side(y)+.027,y,z),(-side(v)+.027,v,z),.021,8)
        a.box('slate',(-side(.066)+.037,.066,z),(.066,.096,.104))
        a.pin('chrome',-side(.066)+.074,.066,z,.021,.009,0)
    for v in [.038,.45*h,.82*h,h-.047]:
        a.box('zinc',(-side(v)+.057,v,(start+stop)/2),(.04,.043,span-.045))
    for z in (start+.018,stop-.018):
        a.line('rubber',.009,*[(-side(y)+.008,y,z) for y in [.018+(h-.036)*i/24 for i in range(25)]])
    o.joint(a,'Main deck electric cargo door','main_cargo',[-side(h)-.112,h,0],[0,0,1],-1.97)
    a=Parts()
    # Rigid barrier with perimeter rails, crew access, fold-down courier seat
    # and a loading panel clear of the moving leaf.
    for sign in (-1,1):
        x=sign*(1.42 if wide else .96)
        for j in range(4):
            a.box('alloy',(x*(.826 if ej else 1),.26+j*.496,barrier+.067),(.603 if ej else .98,.061,.052))
        a.box('grey',(sign*.489,.963,barrier+.092),(.061,1.902,.062))
    a.pad('grey',(0,.959,barrier+.062),(.845,1.874,.045),.051)
    a.pad('bay',(0,1.466,barrier+.088),(.391,.326,.017),.038)
    a.pin('alloy',.29,.96,barrier+.09,.046,.058)
    a.pad('chrome',(.226,.96,barrier+.157),(.176,.033,.031),.012)
    if ej:
        # Narrow E-Jet shoulder section, leave the aperture and access clear.
        a.pad('shell',(-.781,.8,3.14),(.392,1.59,.828),.055,1)
        for y in (.42,.89,1.36):
            a.pad('grey',(-.579,y,3.14),(.02,.408,.743),.009,0)
    else:
        a.pad('shell',(-1,.96,3.14),(.567,1.92,.884),.066,1)
    for y in (.68,1.41):
        x=-.57 if ej else -.71
        a.line('chrome',.013,(x,y,2.92),(x+.042,y,2.92),(x+.042,y,3.32),(x,y,3.32))
    for x in ([.31,.93] if wide else [.38]):
        a.pad('navyseat',(x,.967,barrier-.07),(.452,.95,.101),.04)
        a.pad('slate',(x,.481,barrier-.29),(.473,.105,.462),.04,1)
        for s in (-1,1):
            a.line('rubber',.016,(x+s*.18,1.394,barrier-.127),(x,.578,barrier-.341),
                   (x+s*.206,.528,barrier-.209))
        a.pad('alloy',(x,.589,barrier-.361),(.093,.055,.024),.009)
    u=-side(1.1)+.11
    a.pad('bay',(u,1.108,stop+.269),(.134,.289,.327),.02,0)
    for j,c in enumerate(('green','amber','red','ivory')):
        a.pin(c,u+.063,1.14,stop+.168+j*.066,.018,.02,0)
    o.save(a,'Courier station and barrier access')
    a=Parts()
    edge=half-.46
    mid=(barrier+.15+end-.14)/2
    length=end-.14-barrier-.15
    for i in range(tracks):
        x=edge*(2*i/(tracks-1)-1)
        a.box('zinc',(x,.016,mid),(.121,.032,length))
        for j in range(int(length/.298)):
            z=barrier+.26+.298*j
            if start<z<stop:
                a.pin('alloy',x,.032,z,.047,.019,1)
                a.pin('chrome',x,.051,z,.022,.015,1)
            else:
                a.pin('chrome',x-.049,.044,z,.022,.098,0)
        for z in (start,stop,stop+1.18):
            a.box('ochre',(x,.057,z),(.111,.047,.077))
    for s in (-1,1):
        x=s*(half-.121)
        # Break the port restraint rail at the sill for the locking shoes.
        for l,r in ([(barrier+.15,start-.18),(stop+.18,end-.14)] if s<0
                    else [(barrier+.15,end-.14)]):
            a.box('ochre',(x,.013,(l+r)/2),(.048,.021,r-l))
        for i in range(int(length/.887)):
            z=barrier+.36+i*.887
            if s<0 and start-.18<z<stop+.18:continue
            a.box('slate',(x,.062,z),(.068,.117,.224))
            a.pin('brass',x,.121,z,.029,.034,1)
    o.save(a,'Transfer plates and longitudinal roller tracks')
    # Crosswise single aisle vs paired 88-inch pallets, aligned at the centre seam.
    unit=Parts()
    depth=2.235 if ej else 3.175 if wide else 2.235 if bcf else 2.438
    width=2.235 if wide or ej else 3.175
    top=1.66 if ej else 2.28 if wide else 1.98
    for x in (-1.139,1.139) if wide else (0,):
        unit.box('zinc',(x,.092,0),(width,.046,depth))
        left,right=x-width/2+.042,x+width/2-.042
        a0,b0=max(left,-side(top)+.066),min(right,side(top)-.066)
        unit.loft('grey' if bcf else 'alloy',[
            [(l,y,-depth/2+.044),(r,y,-depth/2+.044),(r,y,depth/2-.044),(l,y,depth/2-.044)]
            for l,r,y in ((left,right,.115),(left,right,1.18),(a0,b0,top))])
        for sign in (-1,1):
            z=sign*(depth/2-.032)
            for i in range(6):
                f=(i+.5)/6
                unit.line('ochre' if bcf else 'navyseat',.015,
                          (left+(right-left)*f,.119,z),(left+(right-left)*f,1.18,z),
                          (a0+(b0-a0)*f,top,z))
            for y in (.32,.71,1.1):
                unit.box('brass',(x,y,z),(width-.08,.018,.021))
            unit.pad('ivory',(x,.893,z),(.369,.204,.026),.018)
            for j in range(13):
                unit.box('ink',(x-.121+j*.02,.934,z+sign*.015),(.005+j%3*.003,.067,.004))
    positions=[end-.46-depth/2-i*(depth+.073) for i in reversed(range(stations))]
    assert positions[0]-depth/2>stop+.52
    o.repeat(unit,'Contour unit and webbing',positions)
    centre=(start+stop)/2
    for eye,target,fov in [
        ((0,1.51,barrier+.42),(0,.898,end-.84),78),
        ((0,1.485,stop+.28),(0,1.11,barrier+.1),78),
        ((half*.71,1.072,centre),(-half,h*.52,centre),81),
        ((.03,1.57,start+.04),(0,0,centre),73),
        ((-.51,1.56,stop+.175),(0,1.065,positions[0]),80),
        ((-.31,1.283,2.766),(.398,.976,barrier-.195),87)]:
        o.view(eye,target,fov)
    m['views']=o.views+[v for t,v in tail]
    m['extraLabels']=[t for t,v in tail]
