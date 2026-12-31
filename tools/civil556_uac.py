"""Civil 556 UAC and Big Twin. Run in the archive root with python -B tools/civil556_uac.py.
The existing wheel bays, actuators and cabin joints are retained as matched assemblies.
Exterior is +X forward, interior is -Z forward, both Y up.
"""
from build_civil539 import (M, P, I, pack, box, oval, mesh, strip, joint, bounds,
    transform, tr, splitpane, allgroups, yaw_equipment, prune_quantized_faces,
    ink, white, gold, alu)
from pathlib import Path
from copy import deepcopy
import json, math, sys, re
import numpy as np

profiles=json.loads(Path(__file__).with_suffix('.json').read_bytes())
SS,TU,IL,BT=[d['id'] for d in profiles]
red=[.67,.032,.016]
silver=[.62,.69,.74]
teal=[.065,.218,.225]
def save(path,obj,ext=False):
    tmp=path.with_suffix('.tmp')
    tmp.write_bytes(json.dumps(obj,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode())
    if ext:prune_quantized_faces(tmp)
    tmp.replace(path)

def tube(g,name,xyr,y,z,c,n=48):
    t=np.arange(n)*math.tau/n
    strip(g,name,[np.column_stack([np.full(n,x),y+r*np.cos(t),z+r*np.sin(t)]) for x,r in xyr],c)

def cargo(m,unit,col):
    # Restore flush plugs in the former L/R 2-5 cutouts. Keep both 1 doors and both holds.
    g=m['parts']['fuselage']
    hatch=joint(m,'main_hatch','fuselage','main_cargo',[-3.06,1.28,-.35],[1,0,0],math.radians(153),
        tr('主貨艙門','Main deck cargo door','主貨物扉'))
    half=146.5*.0254*unit/2
    cx=-3.06
    y=.805
    top=y+120*.0254*unit
    cut=[(0,cx-half,1),(0,cx+half,-1),(1,y,1),(1,top,-1),(2,0,-1)]
    keep=[]
    for e in g:
        n=e['name']
        if 'Pressure shell' in n and splitpane(keep,hatch,e,cut):continue
        if re.search(r'window|door[1-4]',n):continue
        if re.search(r'Galley|Trolley|Service cart|Cart latch|Grip|Oven|Worktop|Drawer|Entry light|Threshold|Control key',n) and np.mean(P(e)[:,0])<4.4:continue
        keep.append(e)
    for s in list(m['surfaces']):
        if s['channel']=='cabin_doors' and not s['id'].startswith('door0'):
            for e in s['e']:
                if e['name'].startswith('Door skin'):
                    e['name']='Flush pressure plug '+s['id']
                    keep.append(e)
            m['surfaces'].remove(s)
    m['parts']['fuselage']=keep
    a=np.vstack([P(e) for e in hatch])
    ztop=a[a[:,1]>top-.0003,2].min()
    m['surfaces'][-1]['pv'][2]=ztop-.023
    for e in hatch[:]:
        q=P(e);q[:,2]+=.009;q[:,0]=cx+(q[:,0]-cx)*.966;q[:,1]=y+.012+(q[:,1]-y)*.917
        mesh(hatch,'Acoustic blanket',q,I(e)[:,::-1],silver)
    # Line the portal beyond the opening. Sample actual skin rather than a rectangular door.
    def skin(t):
        return np.min(a[np.argsort(abs(a[:,1]-t))[:3],2])
    yy=np.unique(a[:,1].round(4));zz=np.array([skin(t) for t in yy])
    for side in [-1,1]:
        x=cx+side*half
        strip(keep,'Portal jamb',[[[x+side*dx,h,z+dz] for dx,dz in [(0,.006),(.014,.006),(.014,.049),(0,.049)]]for h,z in zip(yy,zz)],alu,True)
        box(keep,'Freight compartment return',[x+.17*side,y+.238,-.05],[.02,.483,.53],ink)
    box(keep,'Ceiling liner',[cx,top+.012,.008],[1.06,.012,.578],white)
    box(keep,'Far wall liner',[cx,(y+top)/2,.262],[1.06,top-y,.01],white)
    box(keep,'Ball transfer deck',[cx,y-.009,-.095],[1.06,.018,.718],alu)
    box(keep,'Scuff plate',[cx,y-.006,-.471],[half*2,.012,.043],gold)
    for x in np.linspace(cx-half+.028,cx+half-.028,9):
        strip(hatch,'Formed stringer',[[[x+dx,h,z+dz] for dx,dz in [(-.004,.007),(.004,.007),(.004,.021),(-.004,.021)]]for h,z in zip(yy,zz) if y+.019<h<top-.044],white,True)
        box(hatch,'Hinge barrel',[x,top-.004,ztop-.019],[.04,.013,.037],ink)
        box(hatch,'Latch',[x,y+.016,zz[0]+.021],[.023,.017,.018],ink)
        box(keep,'Roller tray',[x,y+.002,-.1],[.018,.005,.646],ink)
        for z in np.linspace(-.409,.195,9):
            oval(keep,'Transfer ball',[x,y+.004,z],[.007]*3,silver)
    for sign in [-1,1]:
        box(keep,'Deck guide',[cx,y+.002,.05+sign*.139],[.95,.005,.009],gold)
    print('MCD',np.round(np.ptp(a,axis=0)/unit,4),ztop)

def glazing(m,k):
    # Re-space the actual pairs over each constant-section run. Retain their original
    # camber at tapered stations by interpolating the packed port contours.
    b=m['parts']['fuselage']
    ports=[e for e in b if re.match(r'(Cabin|Passenger) window',e['name'])]
    b[:]=[e for e in b if e not in ports and not re.match('Exit edge|Overwing|Exit release|Exit label',e['name'])]
    n={SS:24,TU:44,IL:56}[k]
    for sign in [-1,1]:
        for layer in ['pane','rim']:
            group=[e for e in ports if layer in e['name'] and sign*P(e)[:,2].mean()>0]
            pairs=sorted([(P(e)[:,0].mean(),j,P(e)) for j,e in enumerate(group)],key=lambda x:x[0])
            xx=np.array([x for x,j,p in pairs])
            gap=np.where(np.diff(xx)>1.65*np.median(np.diff(xx)))[0]
            runs=np.split(np.arange(len(xx)),gap+1)
            counts=np.maximum(1,np.rint(np.array([len(r) for r in runs])*n/len(xx)).astype(int))
            counts[counts.argmax()]+=n-sum(counts)
            for r,count in zip(runs,counts):
                for x in np.linspace(xx[r[0]],xx[r[-1]],count):
                    i=np.clip(xx.searchsorted(x),1,len(xx)-1)
                    x0,j,p=pairs[i-1];x1,_,q=pairs[i]
                    a=p+(q-p)*((x-x0)/(x1-x0)) if p.shape==q.shape else p+[x-x0,0,0]
                    a[:,0]=x+(a[:,0]-x)*{SS:1.09,TU:1.08,IL:1.23}[k]
                    e=deepcopy(group[j])
                    e['name']=k+' cabin '+layer
                    e['c']=([.027,.073,.118] if layer=='pane' else silver)+[1]
                    b.append(pack(e,a))

def tips(m,k,col):
    g=m['parts']['wingtip']
    if k==SS:
        g[:]=[e for e in g if e['name'] in ('Raked winglet','Raked winglet.003')]
        for e in g:
            p=P(e);p[:,1]-=(abs(p[:,2])-5.606)*.52
            pack(e,p);e['name']='Rounded end cap'
        for h in [-1,1]:
            oval(g,'Position light',[-.629,1.47,h*5.729],[.061,.019,.019],red if h<0 else teal)
    elif k==TU:
        for h in [-1,1]:
            rings=[]
            for y,z,lead,chord,t in [(1.339,4.795,-.848,.74,.032),(1.39,4.84,-.918,.653,.026),
                                       (1.53,4.909,-1.124,.453,.021),(1.706,4.978,-1.39,.217,.01)]:
                a=np.arange(32)*math.tau/32
                rings.append(np.c_[lead-chord*(1-np.cos(a))/2,np.full(32,y),h*(z+t*np.sin(a))])
            strip(g,'Tu-214 upturned tip',rings,col,True)
            oval(g,'Tip marker',[-1.499,1.704,h*4.977],[.107,.013,.012],white)
    else:
        for e in g:
            p=P(e);f=np.maximum(p[:,1]-1.316,0)
            p[:,1]+=.38*f;p[:,0]+=.31*f
            pack(e,p);e['c']=col+[1]

def airframe(m,k,d,col):
    parts=m['parts']
    glazing(m,k);tips(m,k,col)
    f=12/d['L']
    # Keep entire kinematic wheel/centre wing group uniform. Correct span outside
    # the trucks. Enlarge the Il pressure section and compress fore and aft plugs.
    scale={SS:1.015,TU:1.045,IL:1.175}[k]
    wide={SS:1.151,TU:1.064,IL:1.324}[k]
    span=d['S']*f/2
    tip=bounds(m,lambda part,e:part=='wingtip')[1][2]
    fin=bounds(m,lambda part,e:part=='vstab')[1][1]
    def shape(part,p,s):
        q=p*scale;x,y,z=q.T
        u,v,w=p.T
        if part in ['cockpit','windshield','fuselage']:
            radial=(wide-scale)*np.clip((v-.56)/.48,0,1)
            # At the crown use the full new radius, at keel preserve wheel wells.
            y+=radial*np.maximum(v-.7,0)
            z+=radial*w
            # redistribute longitudinal stations while leaving the belly fairing continuous
            x[:]=u
            nose=np.clip((u-4.68)/1.32,0,1)
            arch=4*nose*(1-nose)
            x-=arch*{SS:.108,TU:.104,IL:.205}[k]
            if k==IL:
                # Keep the nose gear opening registered with the translated leg.
                blend=np.clip((u-3.9)/.74,0,1)*np.clip((.82-v)/.17,0,1)*np.clip((6-u)/.41,0,1)
                x+=blend*(u*scale-(scale-1)*4.84-x)
            y+=nose**2*{SS:.047,TU:-.081,IL:-.09}[k]
            z*=1+arch*{SS:.064,TU:-.083,IL:.024}[k]
            tail=np.clip((-u-3.85)/2.15,0,1)
            y+=tail*{SS:.028,TU:.061,IL:.083}[k]
        elif part in ('wing','wingtip'):
            run=np.maximum(abs(w)-1.28,0)/(tip-1.28)
            z+=np.sign(w)*run*(span-scale*tip)
            x+=run*{SS:-.33,TU:.076,IL:.392}[k]
        elif part=='engine':
            # Apply nacelle specific scaling before airframe mapping.
            x[:]=u;y[:]=v;z[:]=w
        elif part=='gear':
            # Nose leg, steering, doors and all wheels translate as one.
            x-=(scale-1)*np.clip((u-1.25)/1.1,0,1)*{SS:4.868,TU:4.51,IL:4.84}[k]
        elif part in ('vstab','hstab'):
            x[:]=u
            y+=({SS:.028,TU:.061,IL:.083}[k])*np.clip((-u-3.85)/2.15,0,1)
            if part=='vstab':
                r=np.maximum(0,(v-1.6)/(fin-1.6))
                x+=r*{SS:.155,TU:.195,IL:.18}[k]
                y+=r*(d['H']*f-scale*fin)
            else:
                x+=np.maximum(abs(w)-.4,0)*{SS:.061,TU:.038,IL:.067}[k]
        return q
    engines(m,k,shape,scale,col)
    fillets=[(e,P(e)) for e in parts['fuselage'] if e['name'].startswith('Belly fillet')]
    transform(m,shape)
    for e,p in fillets:pack(e,p*scale)
    if k==TU:parts['fuselage'][:]=[e for e in parts['fuselage'] if not e['name'].startswith('Tail ribbon')]
    if k in (IL,TU):
        for s in m['surfaces']:
            if s['id'].startswith('nose_door_fwd_') and k==IL:
                # Forward lip at the edge of the newly formed chin.
                for e in s['e']:
                    p=P(e)
                    p[:,0]-=.055*np.maximum(p[:,0]-5.04,0)
                    p[:,1]-=.023
                    pack(e,p)
                s['pv'][1]-=.023
            if s['channel']=='spoilers':
                if s['id'] in ('spoiler_L_1','spoiler_R_1'):
                    # The break in sweep crosses this particular hinge. Project
                    # its outer station back to the actual reshaped span.
                    a=np.asarray(s['ax'])
                    o=np.array(s['pv'])/scale
                    delta=shape('wing',(o+a*.48)[None],None)[0]-s['pv']
                    s['ax']=(delta/np.linalg.norm(delta)).tolist()
                for e in s['e']:
                    p=P(e);p[:,1]+=.007
                    if s['id'] in ('spoiler_L_1','spoiler_R_1'):p[:,0]-=.006
                    pack(e,p)

    m['meta']['wheelRadius']*=scale
    for e in parts['fuselage']:
        if 'Tail ribbon' in e['name'] or 'Aft livery' in e['name']:e['c']=col+[1]
    for e in parts['vstab']:
        if not re.search('beacon|trim|cap',e['name'],re.I):e['c']=col+[1]
    for s in m['surfaces']:
        if s['channel']=='rudder':
            s['e'][0]['c']=[min(1,c*1.42) for c in col]+[1]


def turbofan(s,k):
    # Sweep and twist are illustrative. The actual fan diameter and number
    # of blades are independent of the shape and size of the reused spinner.
    length={SS:29.94,TU:46.2,IL:55.345}[k]
    radius=(.612 if k==SS else .95)*12/length
    n=24 if k==SS else 33
    old=[e for e in s['e'] if 'Spinner' not in e['name']]
    p=np.vstack([P(e)for e in old])
    x0,x1=p[:,0].min(),p[:,0].max()
    xc=(x0+x1)/2
    s['e'][:]=[e for e in s['e'] if e not in old]
    _,yc,zc=s['pv']
    for j in range(n):
        rings=[]
        for t in np.linspace(0,1,9):
            r=radius*(.246+.754*t)
            a=math.tau*j/n+(.25*t*t-.11*t if k==SS else .095*t)
            u=np.arange(14)*math.tau/14
            chord=np.cos(u)
            offset=np.sin(u)*(.009-.004*t)
            x=xc+(x1-x0)*((.414-.135*t)*chord+offset*4+.061*t*t)
            angle=a+chord*(.046+.027*t)*(1.18 if k==SS else 1)+offset+.018*(1-chord**2)
            rings.append(np.c_[x,yc+r*np.cos(angle),zc+r*np.sin(angle)])
        strip(s['e'],('SaM146' if k==SS else 'PS-90A')+' fan blade %02d'%(j+1),rings,[.197,.226,.257],True)
    tube(s['e'],'Fan root drum',[(x0,.286*radius),(x1-.003,.286*radius),(x1,.245*radius)],yc,zc,ink)

def engines(m,k,shape,scale,col):
    # Proportional fan/cowl/cascade work packet per engine. Leave pitch and swept
    # fan axes coaxial. Carry over all motion curves, sleeve slides and access panels.
    ratio={SS:.92,TU:1.11,IL:1.012}[k]
    fans=[s for s in m['surfaces'] if s.get('rpm')]
    original=[np.asarray(s['pv']) for s in fans]
    def target(o):
        x,y,z=shape('wing',o[None],None)[0]
        return np.array([x+{SS:-.095,TU:.098,IL:.007}[k],y+(scale-ratio)*{SS:.382,TU:.29,IL:.253}[k],z])
    for part,g,s in allgroups(m):
        if part!='engine':continue
        if s:
            o=min(original,key=lambda a:abs(a[2]-P(g[0])[:,2].mean()))
            s['pv']=(target(o)+(np.asarray(s['pv'])-o)*ratio).tolist()
            if s.get('travel'):s['travel']=(np.asarray(s['travel'])*ratio).tolist()
        for e in g:
            p=P(e)
            o=min(original,key=lambda a:abs(a[2]-p[:,2].mean()))
            p=target(o)+(p-o)*ratio
            if 'slide' in e:e['slide']=(np.asarray(e['slide'])*ratio).tolist()
            if 'pylon' in e['name'].lower():
                r=np.clip((P(e)[:,1]-o[1]-.21)/.16,0,1)
                p+=(shape('wing',P(e),None)-p)*r[:,None]
            pack(e,p)
            e['name']=re.sub('Trent 500|RB211|PW1500G|Geared fan',('SaM146' if k==SS else 'PS-90A'),e['name'])
            if s and s['channel']=='fan_cowl' and not re.search('hinge|latch',e['name'],re.I):e['c']=col+[1]
    for s in fans:turbofan(s,k)
    for o in original:
        x,y,z=target(o)
        def lathe(name,profile,c):
            tube(m['parts']['engine'],name,[(x-u*ratio,v*ratio)for u,v in profile],y,z,c)
        if k==SS:
            lathe('SaM146 core outlet',[(1.355,.196),(1.392,.198),(1.409,.183),(1.406,.172),(1.352,.176)],alu)
        elif k==TU:
            lathe('PS-90A mixer fairing',[(1.04,.225),(1.115,.199),(1.151,.183),(1.15,.174),(1.04,.204)],alu)
        else:
            lathe('PS-90A common nozzle',[(.865,.183),(.933,.168),(1.006,.144),(1.005,.135),(.861,.167)],alu)

def interior_src(k):
    return json.loads((M/'interiors'/(k+'.json')).read_bytes())
def chair(g,x,z,c):
    box(g,'Seat adjustment pedestal',[x,.2,z],[.26,.39,.27],ink)
    box(g,'Seat base',[x,.386,z],[.466,.054,.438],alu)
    oval(g,'Cushion',[x,.444,z],[.245,.081,.248],c,1)
    oval(g,'Backrest',[x,.766,z+.206],[.244,.373,.089],c,1)
    oval(g,'Headrest',[x,1.128,z+.218],[.167,.137,.064],c,1)
    for s in [-1,1]:
        box(g,'Arm rest',[x+s*.248,.644,z+.029],[.043,.041,.353],ink)
        box(g,'Pivot support',[x+s*.243,.516,z+.147],[.023,.24,.046],alu)
        box(g,'Belt web',[x+s*.104,.518,z+.021],[.206,.017,.056],ink)
    box(g,'Quick release',[x,.532,z+.022],[.077,.019,.064],silver)

def engineer(i,k):
    g=i['meshes']
    x=1.129 if k==TU else 1.27
    chair(g,.538,1.255,teal if k==TU else [.171,.21,.28])
    box(g,'Systems desk',[x-.097,.668,1.181],[.325,.062,.779],teal)
    box(g,'Systems rack',[x,.934,1.177],[.082,1.097,.816],ink)
    for j in range(3):
        z=.93+j*.242
        box(g,'Engineer panel',[x-.051,1.076,z],[.031,.715,.224],teal)
        for r in range(2 if k==TU else 3):
            for b in [-1,1]:
                y=1.344-r*.116
                oval(g,'Dial bezel',[x-.074,y,z+.054*b],[.021,.049,.049],silver)
                oval(g,'Dial face',[x-.083,y,z+.054*b],[.015,.041,.041],ink)
                box(g,'Needle',[x-.099,y+.015,z+.054*b],[.003,.031,.004],white)
        for r in range(4):
            for b in range(4):
                t=z-.077+b*.051
                box(g,'Panel key',[x-.073,.771+r*.041,t],[.019,.025,.029],ink)
                box(g,'Status lamp',[x-.084,.777+r*.041,t],[.005,.009,.02],gold if (r+b+j)%4==2 else [.06,.51,.28])
    fe=['飛航工程師席','Flight engineer','航空機関士席']
    v=dict(eye=[.479,1.202,1.09],target=[x,1.014,1.184],fov=79)
    if k==IL:
        i['views'][11]=v;i['extraLabels'][0]=fe
    else:
        i['views'].append(v);i['extraLabels'].append(fe)

def il_cabin(i):
    # Single-deck 3-3-3 section. Reuse the separate nine-abreast archive seat/sidewall
    # kit with mechanical shades, swapping its corresponding views and pivots too.
    a=interior_src('a359')
    for key in ('width','height','pitch','layout','seats','rows','ports','aisles'):
        i[key]=a[key]
    def section(src):
        g=src['meshes']
        start=next(n for n,e in enumerate(g) if e['name'].startswith('Crown '))
        end=next(n for n,e in enumerate(g) if e['name']=='Tray mounts alloy')
        return start,end+1
    start,end=section(i);l,r=section(a)
    i['meshes'][start:end]=a['meshes'][l:r]
    i['meshes'][:]=[e for e in i['meshes'] if not e['name'].startswith('Annex')]
    piv={s['channel']:s for s in a['rig'] if s['channel'] in ['blind','bin','table']}
    i['rig']=[piv.get(s['channel'],s)for s in i['rig']]
    i['views'][5:11]=a['views'][5:11]
    i['views'][12]=a['views'][13];i['extraLabels'][1]=a['extraLabels'][2]
    i['views'][13]=a['views'][11]
    i['views'][15]=dict(eye=[.085,1.33,6.65],target=[-.52,1,5.1],fov=63)
    i['gearGroups551']=4

def bigtwin(i):
    # Extend the constant-section freight bay forward of the rear MCD. Preserve
    # cargo apertures and roller pitch, not a stretched 777F deck.
    g=i['meshes']
    extra=9.6
    for e in g:
        p=P(e);n=e['name']
        if not n.startswith('Cabin ') or p[:,2].max()<-23:
            p[:,2]-=extra
        elif 'main deck liner' in n or 'roller channels' in n:
            p[:,2]-=extra*(p[:,2]<-17)
        elif 'repeatZ' in e and p[:,2].mean()<-16:
            a=e['repeatZ'];step=a[1]-a[0]
            e['repeatZ']=list(np.arange(-int(extra/step),0)*step)+a
        elif 'restraints and loads' in n:
            p[:,2]-=extra
        else:continue
        pack(e,p)
        e['name']=n.replace('777F','Big Twin')
    for s in i['rig']:
        if s['channel']!='main_cargo':s['pv'][2]-=extra
    for h in i['displays']:h['centre'][2]-=extra
    for j,v in enumerate(i['views']):
        if j<5 or j>=10 or j==8:
            for key in ['eye','target']:v[key][2]-=extra
    for j in range(3):
        chair(g,-1.41,-20.54-extra+j*.96,[.13,.149,.171])
    box(g,'Load barrier front return',[0,1.525,-17.71-extra],[5.39,3.05,.074],white)
    box(g,'Supernumerary floor',[0,-.041,-21.16-extra],[4.62,.081,6.862],alu)
    box(g,'Supernumerary ceiling',[0,2.161,-21.16-extra],[4.62,.081,6.862],white)
    for h in [-1,1]:
        box(g,'Crew rest lining',[2.29*h,1.06,-21.16-extra],[.06,2.157,6.86],silver)
        box(g,'Crew strip lamp',[1.44*h,2.109,-21.16-extra],[.11,.028,6.7],white)
    i['views'].append(dict(eye=[.225,1.419,-21.76-extra],target=[-1.55,.847,-19.186-extra],fov=74))
    i['labels'].append(['隨機人員區','Supernumerary area','同乗者区画'])
    i.update(seats=3,freighter=True)

def deck(d):
    k=d['id'];i=interior_src(d['ibase'])
    i.update(id=k,deck=d['type'],suite=d['suite'],crew=3 if k in [TU,IL] else 2)
    if k==BT:
        bigtwin(i)
    else:
        if k==IL:il_cabin(i)
        g=i['meshes']
        for e in g:
            n=e['name']
            if 'trim switch base' in n:
                p=P(e);p[:,1]=p[:,1].min()+.86*(p[:,1]-p[:,1].min());pack(e,p)
            if k==IL and 'wbWool' in n:e['c']=[.033,.124,.233,1]
            if re.search(r'b75panel|wbTan|wbMocha|b75cap',n):e['c']=(teal if k==TU else [.136,.224,.254])+[1]
            if n.startswith('Seat row') and n.split()[-1] in ['atlantic','navyseat','sea','guava','azure','teal']:
                e['c']={SS:[.037,.119,.188],TU:[.142,.189,.247],IL:[.06,.113,.21]}[k]+[1]
            e['name']=re.sub('b75|wbTan|wbMocha',k+' ',n)
        if k==SS:
            # Five separate, equal-size displays on a continuous Thales panel.
            i['displays']=[h for h in i['displays'] if h['kind'] not in ('touch','standby','pfd','nav','eng')]
            box(g,'Thales main instrument fascia',[0,.833,-.674],[1.638,.302,.048],ink)
            for j,role in enumerate(['pfd','nav','eng','nav','pfd']):
                x=(j-2)*.319
                box(g,'LCD frame',[x,.84,-.647],[.31,.255,.014],[.085,.108,.139])
                i['displays'].append(dict(kind=role,centre=[x,.846,-.637],w=.278,h=.218))
                for b in range(6):box(g,'Mode key',[x-.105+b*.042,.721,-.637],[.024,.01,.008],silver)
        else:engineer(i,k)
    joints={s['id'] for s in i['rig']}
    assert all(e.get('joint') in joints or not e.get('joint') for e in i['meshes'])
    assert len(i['views'])==len(i.get('labels',i.get('extraLabels')))+(0 if i.get('archive') else 11)
    save(M/'interiors'/(k+'.json'),i)
    print(k,'interior',len(i['meshes']),len(i['views']),flush=True)

def build(d):
    k=d['id'];m=json.loads((M/(d['base']+'.json')).read_bytes())
    f=12/d['L'];col=[(x/255)**2 for x in bytes.fromhex(d['color'])]
    m['meta'].update(model=k,source='SKY ARCHIVE / '+d['type'],engines=d['N'],length=d['L'],civilRevision=556,viewExtent=max(7,6.6*d['S']/d['L']))
    for key in ('equipmentViews','cabinSection'):m['meta'].pop(key,None)
    m['surfaces']=[s for s in m['surfaces'] if not s['id'].startswith('lift_')]
    for g in m['parts'].values():g[:]=[e for e in g if not e['name'].startswith('Lift')]
    if k==BT:
        cargo(m,f,col)
        m['parts']['vstab'][0]['c']=col+[1]
    else:airframe(m,k,d,col)
    # Bring fin apex and tail cap to the published limits, leaving the retracting
    # gear, wheel bays and flap motion paths untouched.
    lo,hi=bounds(m)
    w=(f*d['S']/2-hi[2]);apex=d['H']*f-hi[1]
    def finish(part,p,s):
        q=p.copy()
        q[:,0]+=(-6-lo[0])*np.clip((-p[:,0]-3.4)/(-lo[0]-3.4),0,1)
        q[:,1]+=apex*np.clip((p[:,1]-2)/(hi[1]-2),0,1)
        q[:,2]+=np.sign(p[:,2])*w*np.clip((abs(p[:,2])-4)/(hi[2]-4),0,1)
        return q
    transform(m,finish)
    m['controls']=[c for c in m['controls'] if any(s['channel']==c['id']for s in m['surfaces']) or c['id'] in ('rpm','engine_speed')]
    if k in (TU,IL,SS):
        # Fit the hinge over its full span. Differential mapping at the root misses
        # the upper-fin sweep correction, particularly on the short-bodied Il-96.
        r=next(s for s in m['surfaces'] if s['id']=='rudder')
        p=P(r['e'][0])
        tip=p[p[:,1]>p[:,1].max()-.002]
        v=np.array([tip[:,0].max(),tip[:,1].max(),0])-r['pv']
        r['ax']=(v/np.linalg.norm(v)).tolist()
    yaw_equipment(m,k)
    lo,hi=bounds(m)
    dims=(hi-lo)/f
    assert np.allclose(dims,[d['L'],d['H'],d['S']],atol=.004),(dims,k)
    print(k,'external',len(m['surfaces']),dims,flush=True)
    save(M/(k+'.json'),m,True)
if __name__=='__main__':
    for d in profiles:
        if not sys.argv[1:] or d['id'] in sys.argv[1:]:
            if '--deck' not in sys.argv:build(d)
            if '--ext' not in sys.argv:deck(d)
