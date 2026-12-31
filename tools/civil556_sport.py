"""SKY ARCHIVE 556. Run from root: python -B tools/civil556_sport.py [ids].
Native v2 sources, exterior + linked GA cabin. No network or Blender required.
"""
import sys, json, math, re
from pathlib import Path
from copy import deepcopy
import numpy as np
from scipy.spatial.transform import Rotation
from build_civil539 import (M, P, I, pack, strip, box, oval, bounds, allgroups,
                            transform, joint, tr, ink, alu, white, gold, enc)
profiles=json.loads(Path(__file__).with_suffix('.json').read_bytes())
def load(k,deck=False):
    return json.loads((M/('interiors' if deck else '')/(k+'.json')).read_bytes())
def save(m,k,deck=False):
    path=M/('interiors' if deck else '')/(k+'.json')
    groups=[m['meshes']] if deck else [g for _,g,s in allgroups(m)]
    for g in groups:
        for e in g:
            p=P(e);f=I(e)
            assert f.max()<len(p) and np.isfinite(p).all()
            a,b,c=p[f.T];ok=np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-11
            if not ok.all():
                assert ok.any(),e['name']
                e['i']=enc(f[ok])
    tmp=path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(m,ensure_ascii=False,allow_nan=False,separators=(',',':')),encoding='utf8')
    tmp.replace(path)
def surf(m,name):
    return next(s for s in m['surfaces'] if s['id']==name)
def omit(g,pat):
    g[:]=[e for e in g if not re.match(pat,e['name'],re.I)]
def color(d):
    return [(v/255.)**1.65 for v in bytes.fromhex(d['color'])]
def recolor(e,c):
    e['c']=[*c,e['c'][3]]
def rod(g,n,a,b,r,c):
    a,b=np.array(a),np.array(b)
    v=b-a;v=v/np.linalg.norm(v)
    u=np.cross(v,np.eye(3)[np.argmin(abs(v))]);u/=np.linalg.norm(u)
    w=np.cross(v,u)
    t=np.arange(12)[:,None]*math.pi/6
    d=r*(u*np.cos(t)+w*np.sin(t))
    strip(g,n,[a+d,b+d],c,True)
def label(m,key,*v):
    next(c for c in m['controls'] if c['id']==key)['label']=tr(*v)
def drop(m,*keys):
    m['surfaces']=[s for s in m['surfaces'] if s['id'] not in keys]
def transplant(m,src,parts):
    for p in parts:
        m['parts'][p]=src['parts'][p]
        m['anchors'][p]=src['anchors'][p]
    m['surfaces']=[s for s in m['surfaces'] if s['part'] not in parts]
    extra=[s for s in src['surfaces'] if s['part'] in parts]
    m['surfaces'].extend(extra)
    for c in src['controls']:
        if c['id'] in [s.get('channel') for s in extra] and not any(t['id']==c['id'] for t in m['controls']):
            m['controls'].append(c)
def tail(m,k,C):
    # Separate symmetrical tailplane, elevator and inset starboard tab.
    drop(m,'stabilator_L','stabilator_R','antiservo_L','antiservo_R')
    label(m,'elevators','升降舵','Elevators','昇降舵')
    label(m,'trim','升降舵配平','Elevator trim','昇降舵トリム')
    y,span,front,axis,tip={'slinghw':(1.86,2.65,-3.94,-5.02,-5.69),
                           'vl3':(1.87,2.53,-3.93,-5.08,-5.76),
                           'fdf2':(1.88,3.08,-3.76,-4.98,-5.62)}[k]
    m['anchors']['hstab']=[axis,y,-1.45]
    def foil(dst,n,x0,x1,z0,z1,t,c):
        rings=[]
        for z in (z0,z1):
            f=(abs(z)/span)**2
            rings.append([[x0+(x1-x0)*u+.22*f*(1-u),y+t*v*(1-.35*f),z] for u,v in
              [(0,0),(.03,.47),(.13,.85),(.34,1),(.73,.55),(1,.12),(1,-.12),(.73,-.55),(.34,-1),(.13,-.85),(.03,-.47)]])
        strip(dst,n,rings if z0>z1 else rings[::-1],c,True)
    for sign,side in [(-1,'L'),(1,'R')]:
        g=m['parts']['hstab']
        foil(g,'Tailplane '+side,front,axis+.082,.07*sign,span*sign,.095,white)
        foil(g,'Tail cap '+side,front,axis+.082,(span-.068)*sign,span*sign,.099,C)
        mid=span*(.86 if k=='fdf2' else .97)
        # Constant hinge line, no spanwise warp on moving pieces.
        a=joint(m,'elevator_'+side,'hstab','elevators',[axis,y,0],[0,0,-1],.405)
        def section(dst,x0,x1,z0,z1,t,c):
            rings=[[[x0+(x1-x0)*u,y+t*v,z] for u,v in
                    [(0,0),(.032,.58),(.12,1),(.48,.78),(1,.15),(1,-.15),(.48,-.78),(.12,-1),(.032,-.58)]] for z in sorted([z0,z1],reverse=True)]
            strip(dst,'Balance section '+side,rings,c,True)
        section(a,axis+.024,tip+.185,.31*sign,mid*sign,.054,white)
        if sign<0:section(a,tip+.184,tip,-.31,-mid,.024,white)
        else:
            section(a,tip+.184,tip,.31,.62,.024,white)
            section(a,tip+.184,tip,mid-.32,mid,.024,white)
            tab=joint(m,'elevator_tab','hstab','trim',[tip+.15,y,0],[0,0,-1],-.31,parent='elevator_R')
            section(tab,tip+.154,tip,.64,mid-.34,.024,C)
        for z in (.48,mid-.24):
            rod(g,'Hinge boss',[axis+.17,y,z*sign],[axis+.046,y,z*sign],.025,alu)
def high(m,d,C):
    k=d['id'];a=m['parts'];f=a['fuselage']
    omit(a['wing'],'Lift strut|Strut shoe')
    rear=surf(m,'rear_R')
    f.extend(e for e in rear['e'] if not re.match('Release|Handle',e['name']))
    drop(m,'rear_R')
    # Continuous side aperture behind each enlarged front door; retain a separate
    # rear quarter light in the four-seater and a small baggage light in F2.
    for e in f:
        if e['name'].startswith(('Side window','Cabin gasket')):
            p=P(e)
            if p[:,0].max()<1.4:
                if k=='fdf2':
                    p[:,0]=.83+(p[:,0]-.83)*.52+.16*(p[:,1]-2.4)
                    p[:,1]=2.4+.79*(p[:,1]-2.4)
                else:p[:,0]+=.23*(p[:,1]-2.4)
                pack(e,p)
    if k=='fdf2':
        omit(a['cockpit'],r'(Seat cushion|Headrest|Seat back)\.00[13]')
        f.extend(surf(m,'baggage')['e']);drop(m,'baggage')
        box(a['cockpit'],'Cargo shelf',(.62,1.43,0),(1.41,.082,1.61),ink)
        for z in (-.48,0,.48):rod(a['cockpit'],'Net bar',(.03,1.49,z),(1.31,1.49,z),.013,alu)
    for sign,side in [(-1,'L'),(1,'R')]:
        s=surf(m,'entry_'+side)
        if k=='fdf2':
            s.update(ax=[1,0,0],pv=[2.07,3.09,.97*sign],angle=-sign*1.46)
            rod(s['e'],'Gullwing grip',(1.64,1.89,sign*1.01),(2.11,1.89,sign*1.01),.025,alu)
        else:
            s['angle']=1.42*sign
            box(a['gear'],'Entry step',(1.66,.86,sign*1.37),(.37,.055,.37),ink)
            rod(a['gear'],'Step mount',(1.65,.85,sign*1.28),(1.54,.7,sign*1.53),.047,alu)
        box(f,'Roof carry-through',(1.81,3.235,.76*sign),(2.05,.22,.43),white)
    if k=='fdf2':
        # Swept tips continue the wing box beyond its old tip fairing.
        for sign in (-1,1):
            rings=[]
            for z,y,x,ch,w in [(7.56,3.44,1.43,.79,.084),(7.78,3.48,1.32,.71,.082),(7.95,3.61,1.17,.55,.06),(8.04,3.84,.94,.38,.044),(8.12,4.01,.76,.23,.022)]:
                t=np.arange(24)*math.tau/24
                rings.append(np.stack([x+ch*np.cos(t),y+w*np.sin(t),sign*(z-w*np.sin(t)*min(1,(z-7.55)*3))],1))
            strip(a['wingtip'],'Reflex winglet',rings[::sign],C,True)
    tail(m,k,C)
def low(m,d,C):
    k=d['id'];a=m['parts']
    if k=='vl3':
        src=load('arrow3')
        # Preserve bay cut-outs, liner, motion segments and trunnions as one set.
        transplant(m,src,{'wing','wingtip','gear','engine'})
        m['meta'].update(fixedGear=False,wheelRadius=src['meta']['wheelRadius'],takeoffFlaps=.25)
        label(m,'engine_access','引擎上罩','Upper cowl','エンジンカウル')
        s=surf(m,'canopy');s.pop('travel',None)
        s.update(ax=[0,0,-1],pv=[3.32,1.99,0],angle=.855)
        for part in [a['windshield'],a['fuselage']]:
            s['e'].extend(e for e in part if re.match('Fixed glazing|Canopy bow',e['name']))
            omit(part,'Fixed glazing|Canopy bow|Canopy rail')
        # The Arrow wing encloses the gear wells. Taper only the outer panels.
        tail(m,k,C)
    else:
        surf(m,'canopy')['travel']=[-1.12,.106,0]
        for side in (-1,1):
            rod(a['fuselage'],'Sierra polished track',(-.14,1.967,side*1.111),(2.11,1.967,side*1.111),.021,alu)
    omit(surf(m,'rudder')['e'],'Ground trim')
    m['meta'].pop('equipmentViews',None)
def sport(m,d,C):
    k=d['id'];a=m['parts']
    for part,g,s in allgroups(m):
        omit(g,'Identity|Pitch socket')
    if k=='rv8':
        v=load('rv14')
        rot=Rotation.from_rotvec([0,0,m['meta']['tailRise']])
        transform(v,lambda part,p,s:rot.apply(p-[1.25,1.28,0])+[.97,1.405,0])
        transplant(m,v,{'wing','wingtip'})
        m['meta']['takeoffFlaps']=.34
        s=surf(m,'bubble');s.update(angle=0,travel=[-1.56,.025,0])
        omit(s['e'],'Canopy hinge|Moving leaf')
        omit(a['cockpit'],'Hinge foot')
        label(m,'cabin_doors','後滑艙罩','Sliding canopy','スライド式キャノピー')
        for j in [-1,1]:
            rod(a['cockpit'],'Slider sill',(-1.86,1.86,j*.75),(1.77,2.31,j*.75),.024,alu)
        box(a['fuselage'],'Forward luggage latch',(2.641,2.239,.681),(.167,.056,.052),alu)
    elif k=='gb1':
        omit(a['wingtip'],'Sight')
        for j in (-1,1):
            rod(a['wingtip'],'Attitude reference mast',(1.15,1.75,6.72*j),(1.1,2.15,6.72*j),.012,ink)
            rod(a['wingtip'],'Sight rail',(.75,2.108,6.72*j),(1.51,2.204,6.72*j),.017,C)
            rod(a['wingtip'],'45 degree datum',(.75,2.108,6.72*j),(1.1,1.82,6.72*j),.013,ink)
    else:
        for sign,side in [(-1,'L'),(1,'R')]:
            flap=surf(m,'flap_'+side)
            flap.update(angle=-math.pi/6,travel=[-.091,-.036,0])
            g=a['gear']
            rod(g,'Husky compression link',(2.25,1.203,.48*sign),(2.765,.544,1.656*sign),.052,alu)
            rod(g,'Husky drag brace',(1.83,1.10,.54*sign),(2.765,.544,1.656*sign),.043,C)
            rod(g,'Cross cabane',(2.36,1.25,-.44*sign),(2.71,.6,.91*sign),.036,ink)
        m['meta']['takeoffFlaps']=1/3
        label(m,'flaps','半富勒襟翼','Semi-Fowler flaps','セミファウラーフラップ')

def remap(m,d):
    k=d['id'];a=m['parts'];C=color(d)
    span=bounds(m,lambda part,e:part=='wingtip')[1][2]
    target=6*d['S']/d['L']
    def shape(part,p,s):
        q=p.copy();x,y,z=q.T
        if part in ('wing','wingtip'):
            if k=='husky':
                # Longer inner flap, carried to 60 percent of each panel.
                old=abs(z).copy()
                z[:]=np.sign(z)*np.interp(old,[0,.72,3.65,7.76,span],[0,.72,4.94,7.76,span])
                y[:]+=.022*(abs(z)-old)
            u=np.clip((abs(z)-3.05)/(span-3.05),0,1)
            z[:]+=np.sign(z)*u*(target-span)
            # keep leading/trailing edges aligned along hinge axes
            x[:]+={'slinghw':-.15,'fdf2':-.28,'vl3':-.18,'gb1':-.29,'rv8':.07,'p2002':.08}.get(k,0)*u
            if k in ('p2002','fdf2','vl3'):x[:]-=np.maximum(x-1.2,0)*u*dict(p2002=.12,fdf2=.15,vl3=.2)[k]
        elif part not in ('gear',):
            t=np.clip((x-3.42)/1.8,0,1)
            v=np.clip((-x-.24)/3.88,0,1)
            if part=='engine':
                # Nose widths and belly profile converge to the prop flange.
                z[:]*=1+t*dict(husky=.045,rv8=-.08,gb1=.035,p2002=-.09,slinghw=-.05,fdf2=-.19,vl3=-.115)[k]
                if k in ['slinghw','fdf2','p2002']:
                    y[:]+=np.maximum(1.61-y,0)*t*(.32 if k=='fdf2' else .15)
            elif part in ['fuselage','cockpit','windshield']:
                if k in ('slinghw','fdf2'):
                    z[:]*=1+(.092 if k=='fdf2' else .033)*(1-np.clip(abs(x-1.5)/2.03,0,1)**2)
                if k in ('p2002','vl3'):
                    z[:]*=1-(.10 if k=='p2002' else .075)*(1-np.clip((x-2.39),0,1))
                    y[:]-=np.maximum(y-2,0)*(.14 if k=='vl3' else .055)
                if k in ('gb1','rv8'):
                    z[:]*=1+(.037 if k=='rv8' else -.036)*np.clip((3.1-x),0,1)
                    y[:]+=np.maximum(y-(2.13+.127*x),0)*(.114 if k=='gb1' else -.075)
                if part=='fuselage':
                    z[:]*=1-v*(1-v)*(.46 if k in ('vl3','fdf2') else .19)
            elif part=='vstab':
                x[:]+=np.maximum(y-2.36,0)*dict(husky=.07,rv8=.09,gb1=-.12,p2002=.068,slinghw=-.14,fdf2=-.21,vl3=-.08)[k]
        return q
    transform(m,shape)
    # Preserve fixed gear circularity, move height differences to crown and fin.
    high=d['H']*12/d['L']
    if k=='gb1':
        transform(m,lambda part,p,s:p+[0,.296,0] if part!='gear' else p+np.clip((p[:,1:2]-.72)/.53,0,1)*[0,.296,0])
    if k in ('rv8','husky'):
        h=bounds(m,lambda part,e:part in ('vstab','wing','wingtip','cockpit','windshield'))[1][1]
        transform(m,lambda part,p,s:p+np.clip((p[:,1:2]-1.22)/(h-1.22),0,1)*[0,high-h,0])
    elif k!='gb1':
        top=bounds(m,lambda part,e:part=='vstab')[1][1]
        transform(m,lambda part,p,s:p+np.maximum(p[:,1:2]-2.32,0)*[0,(high-top)/(top-2.32),0] if part=='vstab' else p)
    for part,g,s in allgroups(m):
        for e in g:
            n=e['name']
            if re.search(r'Flash|Coach line|Accent|stripe|Rib tape|ribbon|Spinner band|Wing cap|Spat flash|swept|tip cap|hood seal|leg fairing',n,re.I):
                recolor(e,C)
            elif re.match('Body skin|Fin$|Rudder$|Wing root|Spar box|Wheel spat|Cowl|Fairing|Upper cowl|Tip bow',n):
                recolor(e,([.94,.55,.046] if k=='husky' else white))
            elif re.match('Spinner$',n):recolor(e,C)
            elif re.search('glazing|Side window|windscreen|Perspex',n):recolor(e,[.045,.176,.245])
    # Set the prop spinner tip and rudder to +6 and -6 without lengthening wheels.
    lo,hi=bounds(m)
    def fit(part,p,s):
        q=p.copy()
        q[:,0]+=np.clip((p[:,0]-3.2)/(hi[0]-3.2),0,1)*(6-hi[0])+np.clip((-p[:,0]-2.7)/(-lo[0]-2.7),0,1)*(-6-lo[0])
        return q
    transform(m,fit)
def prop(m,d,C):
    k=d['id'];count=d['B']
    hub=next(s for s in m['surfaces'] if 'rpm' in s)
    key=hub['id'];o=np.array(hub['pv']);ax=np.array(hub['ax']);ax/=np.linalg.norm(ax)
    m['surfaces']=[s for s in m['surfaces'] if s.get('parent')!=key]
    radius=dict(gb1=1.9,husky=1.9304,rv8=1.829,fdf2=1.70,p2002=1.68,vl3=1.72,slinghw=1.83)[k]*6/d['L']
    initial=dict(husky=78,rv8=74,gb1=0,slinghw=32,fdf2=3,p2002=27,vl3=40)[k]
    for j in range(count):
        phase=math.radians(initial)+j*math.tau/count
        radial=Rotation.from_rotvec(phase*ax).apply([-ax[1],ax[0],0])
        tang=np.cross(ax,radial)
        b=joint(m,'blade_'+str(j),'engine','pitch',o.tolist(),radial.tolist(),.35,parent=key)
        rod(hub['e'],'Blade collar',o+.125*radius*radial,o+.203*radius*radial,.056,alu)
        def station(u,ch):
            twist=.47-.38*u
            a=np.arange(20)*math.tau/20
            x=np.cos(a)[:,None]*ch
            y=np.sin(a)[:,None]*(.019-.012*u)
            return o+radius*(radial*u+tang*(x*np.cos(twist)+y*np.sin(twist)-(.11 if count==4 else .045)*u**4)+ax*(x*np.sin(twist)-y*np.cos(twist)))
        rings=[station(u,ch) for u,ch in [( .156,.029),(.23,.046),(.41,.073),(.6,.082),(.77,.072),(.89,.06),(.946,.055),(.98,.043),(.996,.022),(1,.003)]]
        for ix,(g,c) in enumerate([(rings[:6],white if k in ('fdf2','p2002') else ink),(rings[5:7],C),(rings[6:],ink if k=='p2002' else white)]):
            strip(b,'Twisted prop '+str(ix),g,c,True)
    m['meta']['propellerBlades']=count

def fixed_screen(m):
    # Intersect the existing loft, keeping the inclined windscreen on the sill.
    canopy=surf(m,'bubble')['e'];fixed=m['parts']['windshield']
    for e in list(canopy):
        if e['name']=='Front bow':
            canopy.remove(e);fixed.append(e)
        if e['name']!='Perspex':continue
        canopy.remove(e)
        p=P(e);faces=I(e);d=p[:,0]+.24*(p[:,1]-2.4)-1.36
        contour=[]
        for side,group in [(1,fixed),(-1,canopy)]:
            vert=[];tri=[]
            for f in faces:
                poly=[];cross=[]
                for a,b in zip(f,np.roll(f,-1)):
                    if d[a]*side>=0:poly.append(p[a])
                    if d[a]*d[b]<0:
                        cut=p[a]+d[a]/(d[a]-d[b])*(p[b]-p[a])
                        poly.append(cut);cross.append(cut)
                if len(cross)==2 and side==1:contour.extend(cross)
                if len(poly)<3:continue
                start=len(vert);vert.extend(poly)
                for i in range(1,len(poly)-1):tri.append([start,start+i,start+i+1])
            node=deepcopy(e);node['name']='Windscreen' if side==1 else 'Sliding bubble'
            group.append(pack(node,np.array(vert),tri))
        if contour:
            pts=sorted(np.unique(np.round(contour,4),axis=0),key=lambda p:math.atan2(p[2],p[1]-2.22))
            for a,b in zip(pts,pts[1:]):
                if .008<np.linalg.norm(a-b)<.4:rod(fixed,'Windscreen bow',a,b,.018,ink)

def finish(m,d,C):
    k=d['id'];a=m['parts']
    if k=='vl3':
        # Leave the hinge pin on the axis but relieve the flange aft edge.
        for e in a['wing']:
            if e['name'].startswith('Hinge bracket'):
                p=P(e);p[:,0]+=.092*np.clip((p[:,0].max()-p[:,0])/.17,0,1)
                pack(e,p)
    if k=='rv8':
        fixed_screen(m)
        label(m,'ailerons','副翼','Ailerons','補助翼')
        # IO-360: delete the aft cylinder pair, their headers, leads and fins.
        a['engine'][:]=[e for e in a['engine'] if not
              (re.match('Powerplant (Cylinder|Rocker|Valve|Header|Secondary header|Cooling fin|Ignition lead|Push rod)',e['name'])
              and P(e)[:,0].mean()<3.89)]
        for j in (-1,1):
            rod(a['engine'],'Engine mount', (3.29,2.26,j*.41),(3.86,1.92,j*.22),.034,alu)
        for e in a['gear']:
            if e['name'].startswith('Wheel spat'):recolor(e,ink if '.001' not in e['name'] else C)
    if k in ('slinghw','vl3','fdf2'):
        # Rotax: horizontally opposed barrels, reduction case and exhaust runners.
        g=a['engine'];omit(g,'Powerplant')
        x0,y0=(4.21,1.831) if k=='vl3' else (4.38,1.698)
        box(g,'Rotax crankcase',(x0,y0,0),(.79,.378,.336),alu)
        rod(g,'Reduction gearbox',(x0+.33,y0+.092,0),(x0+.64,y0+.092,0),.182,alu)
        rod(g,'Drive flange',(x0+.62,y0+.092,0),(5.31,y0+.092,0),.082,ink)
        for j in (-1,1):
            for i in (-1,1):
                x=x0+.181*i+.028*j;y=y0-.034
                rod(g,'Cylinder barrel',(x,y,j*.15),(x,y,j*.407),.137,ink)
                for z in np.linspace(.204,.397,7):
                    rod(g,'Cylinder fin',(x,y,z*j),(x,y,(z+.012)*j),.148,alu)
                box(g,'Valve cover',(x,y,.446*j),(.276,.221,.082),C)
                rod(g,'Plug lead',(x,y+.148,.376*j),(x-.14,y+.217,j*.09),.013,ink)
                rod(g,'Exhaust runner',(x,y-.114,.311*j),(x0-.267,y-.218,.32*j),.034,[.33,.237,.148])
            rod(g,'Inlet manifold',(x0-.22,y0+.16,.308*j),(x0+.217,y0+.16,.308*j),.045,alu)
        if k!='fdf2':
            rod(g,'Turbo housing',(x0-.486,y0-.098,-.2),(x0-.486,y0-.098,.102),.112,[.32,.223,.129])
    if k in ('slinghw','vl3','fdf2','p2002'):
        for e in a['vstab']:
            if e['name']=='Dorsal fin':recolor(e,C)
        for sign in (-1,1):
            # Parallel rows in each inlet rather than a flat front decal.
            for e in list(a['engine']):
                if not e['name'].startswith('Cooling inlet'):continue
                p=P(e);x,y,z=(p.max(0)+p.min(0))*.5
                if sign*z<0:continue
                for h in (-.037,0,.037):
                    rod(a['engine'],'Radiator vane',(p[:,0].max()+.002,y+h,z-.091),(p[:,0].max()+.002,y+h,z+.091),.006,alu)
        if k=='p2002':
            for j in (-1,1):
                rod(a['gear'],'Spat brace',(1.44,.514,j*1.83),(1.69,.966,j*1.24),.028,alu)
    if k=='husky':
        for part,g,s in allgroups(m):
            for e in g:
                if re.match('Aft crown|Boot cowl|Nose bowl|Cheek|Trailing flap|Aileron|Chin|Rudder rib|Tip bow',e['name']):recolor(e,C)
                if re.match('Swept stripe|Rib tape|Hub cap',e['name']):recolor(e,ink)
    if k in ('rv8','gb1'):
        for part,g,s in allgroups(m):
            for e in g:
                if re.match('Rudder|Fin stripe|Chin band|Cheek decal|Scarlet deck|Flash|Leg fairing',e['name']):
                    recolor(e,(ink if k=='rv8' else C) if not e['name'].startswith(('Fin stripe','Rudder stripe')) else white)
        if k=='gb1':
            for e in a['wing']:
                if e['name'].startswith('Spar box') and abs(P(e)[:,2].mean())>3.8:recolor(e,C)
    # Lower the RV-8 wing roots into the belly. Slim the composite rear booms.
    def profile(part,p,s):
        q=p.copy();x,y,z=q.T
        if k=='rv8' and part in ('wing','wingtip'):y[:]-=.157
        if k=='rv8' and part=='vstab':
            x[:]+=.3*np.maximum(y-1.65,0)*np.clip((x+5.17)/1.23,0,1)
        if k=='gb1' and part=='vstab':
            x[:]-=.134*np.maximum(y-2.4,0)
        if k in ('vl3','fdf2','slinghw') and part=='fuselage':
            t=np.clip((-x-.2)/4.31,0,1)
            a=t*(1-t)*dict(vl3=1.13,fdf2=1.48,slinghw=.58)[k]
            y[:]-=a*(y-1.83);z[:]*=1-a*.47
        if k=='fdf2' and part in ('cockpit','fuselage','windshield','engine'):
            x[:]-=.243*np.clip((x-1.37)/1.9,0,1)*np.clip((4.87-x)/1.39,0,1)
        return q
    transform(m,profile)

def exterior(d):
    m=load(d['base']);k=d['id'];C=color(d)
    if k in ('slinghw','fdf2'):high(m,d,C)
    elif k in ('p2002','vl3'):low(m,d,C)
    else:sport(m,d,C)
    m['surfaces']=[s for s in m['surfaces'] if s.get('channel')!='pitch']
    remap(m,d)
    finish(m,d,C)
    prop(m,d,C)
    m['meta'].update(model=k,source='SKY ARCHIVE / '+d['maker']+' '+d['type']+' · v556',engines=1,
                     viewExtent=max(7,6.6*d['S']/d['L']),revision=556)
    m['meta'].pop('batch',None)
    m['controls']=[c for c in m['controls'] if any(s.get('channel')==c['id'] for s in m['surfaces'])]
    return m

def interior(d):
    m=load(d['ibase'],True);k=d['id'];C=color(d)
    g=m['meshes'];r=m['rig'];v=m['views'];lab=m['labels']
    m.update(id=k,suite=d['suite'],deck=d['type'],gear=k=='vl3',seats=int(d['seats']))
    def view(title,eye,target,fov=53):
        lab.append(title);v.append(dict(eye=eye,target=target,fov=fov))
    def control(name,ch,pv,ax,angle,slide=None,**kw):
        r.append(dict(id=name,channel=ch,pv=pv,ax=ax,angle=angle,slide=slide,**kw))
        return len(g)
    def bind(i):
        for e in g[i:]:e['joint']=r[-1]['id']
    def delete(ch):
        ids={t['id'] for t in r if t['channel']==ch}
        r[:]=[t for t in r if t['id'] not in ids]
        g[:]=[e for e in g if e.get('joint') not in ids]
    # Resize only the trim and sidewalls. Hands, pedal travel, glass and
    # the panel share their authored metre frame.
    for e in g:
        n=e['name']
        if re.match('Cabin|Pedestal',n) and n.endswith(('hmRibbon','spCrimson','hmFlax','trCadet','trWine','spRed','trSlate')):
            recolor(e,C)
        if 'seat' in n.lower() and n.endswith(('hmFelt','spGraphite','trGraphite')):
            recolor(e,dict(husky=[.22,.092,.051],rv8=[.137,.154,.175],gb1=[.036,.041,.048],fdf2=[.269,.288,.31]).get(k,[.152,.149,.16]))
    def garnish(x,y,z,w):
        box(g,'Panel satin reveal',(x,y,z),(w,.007,.006),C)
        for j in (-1,1):
            rod(g,'Panel fastener',(x+j*(w/2-.011),y,z),(x+j*(w/2-.011),y,z+.006),.004,alu)
    if k in ('fdf2','p2002'):
        delete('toga');omit(g,'pmentor flight director')
        v.pop(10);lab.pop(10);m['focus554']=10
        m['thrust']['mode']='manual'
        garnish(0,.768,-.605,.748)
        if k=='fdf2':
            delete('pitch');delete('cabin_doors')
            m['width']=1.295
            for e in g:
                if e['name'].startswith('Cabin'):
                    p=P(e);p[:,0]+=.073*np.sign(p[:,0])*np.clip((abs(p[:,0])-.389)/.175,0,1);pack(e,p)
            box(g,'Roof liner',(0,1.205,.05),(1.19,.046,1.25),[.39,.411,.45])
            for j in (-1,1):
                i=control('Upper door '+str(j),'cabin_doors',[j*.603,1.174,0],[0,0,1],j*1.46)
                x=j*.615
                box(g,'F2 door tub',(x,.355,-.039),(.049,.416,1.11),ink)
                box(g,'F2 piping',(x-j*.028,.529,-.039),(.008,.02,1.11),C)
                for z in [-.571,.493]:
                    rod(g,'F2 perimeter',(x,.51,z),(x*.98,1.177,z*.8),.025,ink)
                rod(g,'Door latch',(x*.934,.438,-.247),(x*.934,.438,-.018),.013,alu)
                rod(g,'Hinge line',(x*.98,1.177,-.459),(x*.98,1.177,.401),.021,alu)
                bind(i)
            lab[9]=['上掀側門','Gull-wing door','上開きドア']
            v[9]=dict(eye=[-.304,.82,.27],target=[.58,.743,-.07],fov=65)
            lab[3]=['油門與中央台','Throttle and console','スロットルと中央コンソール']
        else:
            for j in (-1,1):
                rod(g,'Canopy slide bearing',(j*.552,.605,-.465),(j*.552,.605,.932),.011,alu)
            rod(g,'Roll hoop padding',(-.325,1.096,.44),(.325,1.096,.44),.021,ink)
    elif k=='slinghw':
        lab[9]=['前座肩帶與側門','Front harness and door','前席ハーネスとドア']
        for t in r:
            if t['channel']!='cabin_doors':continue
            j=np.sign(t['pv'][0])
            t.update(ax=[0,1,0],pv=[.592*j,.616,-.532],angle=j*1.42)
            for e in g:
                if e.get('joint')==t['id']:
                    p=P(e);p[:,0]=j*(.596-.06*np.clip((p[:,1]-.91)/.34,0,1))+(p[:,0]-j*.59)*.098
                    pack(e,p)
        box(g,'Carry through headliner',(0,1.243,.098),(1.11,.049,.393),ink)
        for j in [-1,1]:
            rod(g,'Door pillar',(j*.577,.564,.446),(j*.532,1.236,.446),.027,alu)
            rod(g,'Rear grab handle',(j*.506,.86,.446),(j*.49,1.063,.446),.016,ink)
        garnish(0,.812,-.601,.93)
    elif k=='vl3':
        omit(g,'Mixture|Alternate air')
        m.update(gearGroups551=3,gearTransit='amber',lamps554=True,yawView554=False)
        m.pop('yawStart551',None)
        m['displays'][1]['kind']='nav'
        garnish(0,.78,-.602,.869)
        box(g,'Gear selector base',(.08,.588,-.581),(.096,.142,.038),ink)
        i=control('Gear wheel','gear',[.08,.589,-.559],[1,0,0],-.91)
        rod(g,'Selector shaft',(.08,.589,-.559),(.08,.548,-.499),.008,alu)
        rod(g,'Selector tyre',(.064,.548,-.499),(.096,.548,-.499),.021,[.076,.075,.076])
        bind(i)
        for j in (-1,0,1):
            for name,y in [('down',.635),('up',.659)]:
                oval(g,'Undercarriage lamps '+name+' '+str(j),(.08+j*.025,y,-.558),(.008,.008,.005),[.12,.28,.142],2)
        view(['起落架手柄','Gear selector','脚レバー'],[-.04,.696,-.252],[.08,.598,-.56])
    elif k=='husky':
        garnish(0,.79,-.585,.49)
        for j in (-1,1):
            rod(g,'Aviat V brace',(j*.327,1.202,-.428),(j*.03,.842,-.672),.011,ink)
            rod(g,'Overhead longeron',(j*.301,1.231,-.423),(j*.301,1.231,1.279),.016,ink)
            rod(g,'Skylight X',(j*.30,1.23,-.183),(-j*.30,1.23,.56),.009,ink)
        lab[2]=['TXi 與備用儀表','TXi and standby','TXi と予備計器']
        view(['天窗骨架','Skylight frame','天窓フレーム'],[.083,.71,.56],[0,1.21,.09],74)
    else:
        garnish(0,.754,.545,.44)
        # GB1 has the pilot in the rear. RV-8 is flown from the front.
        if k=='rv8':
            r[0].update(angle=0,slide=[0,.077,.835])
            lab[0]=['前座主駕駛','Front pilot','前席操縦席']
            v[0]=dict(eye=[0,.946,.118],target=[0,.628,-.541],fov=68)
            v[2]=dict(eye=[.012,.702,-.14],target=[0,.645,-.54],fov=63)
            lab[2]=['前座 G3X','Front G3X','前席 G3X']
            lab[6]=['後座儀表','Rear display','後席計器'];v[6]=dict(eye=[0,.803,.985],target=[0,.65,.528],fov=55)
            lab[7]=['後座束帶','Rear harness','後席ベルト']
            lab[8]=['後滑艙罩','Sliding canopy','スライド式キャノピー']
            box(g,'Front avionics rack',(0,.649,-.547),(.481,.213,.041),ink)
            m['displays']=[dict(kind='pfd',centre=[-.108,.651,-.523],w=.194,h=.143),
                           dict(kind='nav',centre=[.108,.651,-.523],w=.194,h=.143),dict(kind='eng',centre=[0,.656,.548],w=.216,h=.148)]
            for j in [-1,1]:
                rod(g,'Canopy track',(j*.38,.749,-.532),(j*.38,.749,1.45),.012,alu)
            i=control('Flap rocker','flaps',[-.264,.61,-.519],[1,0,0],.51)
            box(g,'Flap paddle',(-.264,.594,-.5),(.028,.042,.048),white)
            bind(i)
            view(['電動襟翼','Electric flaps','電動フラップ'],[-.157,.694,-.201],[-.255,.594,-.51])
        else:
            for z in [.19,1.24]:
                for j in [-1,1]:
                    rod(g,'Restraint stiffener',(j*.195,.334,z),(j*.25,.572,z+.112),.011,C)
            view(['後座主儀表','Pilot display','後席主計器'],[.115,.77,1.008],[0,.65,.55])
        t=next(t for t in r if t['id']==('Student stick' if k=='rv8' else 'Command stick'))
        stick=np.vstack([P(e) for e in g if e.get('joint')==t['id']])
        pv=stick[stick[:,1].argmax()].copy();pv[0]=0;pv[1]+=.006
        i=control('Stick trim','trim',pv.tolist(),[1,0,0],.32,parent=t['id'])
        box(g,'Pitch trim hat',pv,(.029,.018,.032),alu);bind(i)
    if k=='rv8':
        for e in g:
            if e.get('joint')=='NG propeller':pack(e,P(e)-[0,0,1.093])
        t=next(t for t in r if t['id']=='NG propeller')
        t['pv'][2]-=1.093
        v[3]=dict(eye=[-.062,.731,.071],target=[-.32,.471,-.298],fov=54)
    assert len(v)==len(lab)
    return m
def check(d,m,n):
    k=d['id']
    for items,meshes in [(n['rig'],n['meshes']),(m['surfaces'],[])]:
        ids={s['id'] for s in items}
        assert len(ids)==len(items)
        assert all(s.get('parent',s['id']) in ids for s in items)
        assert all(not e.get('joint') or e['joint'] in ids for e in meshes)
        if meshes:
            assert ids=={e.get('joint') for e in meshes if e.get('joint')}
    ext={c['id'] for c in m['controls']}
    assert not {t['channel'] for t in n['rig']}-ext-{'power','light','display'}
    lo,hi=bounds(m)
    assert abs(hi[0]-6)<.001 and abs(lo[0]+6)<.001 and abs(lo[1])<.001
    assert abs(hi[2]*2-d['S']*12/d['L'])<.001 and abs(hi[1]-d['H']*12/d['L'])<.001
    print(k,'size',np.round((hi-lo)*d['L']/12,4),'meshes',sum(len(g) for _,g,s in allgroups(m)),len(n['meshes']),'axes',len(m['surfaces']),len(n['rig']),flush=True)
if __name__=='__main__':
    for d in profiles:
        if len(sys.argv)>1 and d['id'] not in sys.argv[1:]:continue
        m=exterior(d);n=interior(d)
        check(d,m,n)
        save(m,d['id']);save(n,d['id'],True)
