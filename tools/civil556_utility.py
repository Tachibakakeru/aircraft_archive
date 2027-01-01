"""Utility aircraft, revision 556. Rebuild from archived v555 subassemblies.
Dimensions and references in civil556_utility.json. Angles are for display.
"""
from build_civil539 import *

def keep(m,part,*omit):
    m['parts'][part]=[e for e in m['parts'][part] if not e['name'].startswith(omit)]

def fixed(m,freeze,drop=()):
    for s in m['surfaces'][:]:
        if s['id'] in freeze:
            m['parts'][s['part']].extend(s['e'])
        elif s['id'] not in drop:continue
        m['surfaces'].remove(s)

def strut(g,n,a,b,r,c,sides=12):
    v=np.subtract(b,a);v/=np.linalg.norm(v)
    h=np.cross(v,np.eye(3)[np.argmin(abs(v))]);h/=np.linalg.norm(h)
    t=np.arange(sides)*math.tau/sides
    ring=r*(np.cos(t)[:,None]*h+np.sin(t)[:,None]*np.cross(v,h))
    strip(g,n,[a+ring,b+ring],c,True)

def epic(m):
    # Integral crew side glazing. Retain the passenger airstair and opposite emergency hatch.
    fixed(m,['pilot_L','front_hatch'],['sill_step','pilot_step'])
    m['meta'].pop('parkPropsForEntry',None)
    keep(m,'vstab','Identity')
    keep(m,'engine','EPECS')
    g=m['parts']['wingtip']=[]
    for side in (-1,1):
        t=np.arange(48)*math.tau/48
        strip(g,'Composite tip',[
            np.stack([.99+.679*u*np.cos(t),1.784+.066*u*np.sin(t)*side+.05*(z-6.87),np.full_like(t,side*z)],1)
            for z,u in [(6.865,1),(7.01,.993),(7.095,.92),(7.17,.71),(7.205,.44),(7.21,.06)]],white,True)
        oval(g,'Position light',[1.478,1.804,side*7.12],[.084,.036,.044],([.92,.04,.02] if side<0 else [.02,.75,.33]))
    def remap(part,p,s):
        x,y,z=p.T
        # Carbon pressure shell with expanded shoulder, tapered upper aft fuselage.
        if part in ('fuselage','windshield','cockpit'):
            r=np.exp(-((x-.68)/2.24)**4)
            return np.c_[x-.105*np.clip(y-2.36,0,1)*r, y+.026*r*(y-2),z*(1+.046*r)]
        if part=='hstab':
            return np.c_[x,y,z*.915]
        if part=='vstab':
            h=np.maximum(0,y-2.61)
            return np.c_[x-.05*h, y-.308*h,z]
        return p
    transform(m,remap)
    m['anchors']['wingtip']=[1,1.79,-7.1]
    for part,g,s in allgroups(m):
        for e in g:
            n=e['name']
            if n.startswith(('Livery','Tail flash','Cheek stripe')):
                e['c']=([.025,.24,.49] if len(n)%2 else [.012,.063,.19])+[1]
            if n.startswith('Identity'):e['name']='Composite finish'
def superpac(m):
    # Datum break at the inboard ends of the ailerons. No high-wing lift struts.
    keep(m,'wing','Lift strut','Cuff','Strap')
    m['parts']['wing']=[e for e in m['parts']['wing'] if P(e)[:,1].min()>2.55]
    for p in m['parts']:keep(m,p,'Identity')
    def remap(part,p,s):
        x,y,z=p.T
        if part in ('wing','wingtip'):
            a=np.abs(z);slope=np.clip(a-1,0,None)*.051
            return np.c_[x+.13,y-1.945-slope+.123*np.maximum(a-5,0),z*.866]
        if part=='vstab':
            h=np.maximum(y-2.73,0)
            return np.c_[x+h*.085,y-.35*h,z]
        if part in ('fuselage','cockpit','windshield'):
            return np.c_[x+.08*np.maximum(y-2.34,0),y-.12*np.maximum(0,y-2),z*.983]
        if part=='hstab':return np.c_[x,y-.026,z*.844]
        return p
    transform(m,remap)
    for part,g,s in allgroups(m):
        for e in g:
            if e['name'].startswith('Identity'): e['name']='Utility trim'
            if e['name'].startswith(('Livery','Tip stripe','Tail flash')):e['c']=[.94,.23,.035,1]
    g=m['parts']['wing']
    for side in (-1,1):
        oval(g,'Root fillet',[.86,1.118,.75*side],[1.035,.128,.263],white)
        for j in range(4):
            box(g,'Non skid strip',[.56,1.239,side*(.927+.064*j)],[1.10,.009,.048],ink)
        oval(g,'Taxi lamp bezel',[1.813,1.14,side*2.46],[.072,.079,.154],ink)
        oval(g,'Lamp reflector',[1.856,1.14,side*2.46],[.045,.061,.128],[.97,.87,.67])
    # Low centre wing carries the main struts.
    for side in (-1,1):
        oval(m['parts']['gear'],'Main strut boot',[.43,.988,side*1.27],[.176,.079,.109],alu)

def ipanema(m):
    m['meta'].update(betaProp=False,rollSpoilers=False)
    m['meta'].pop('equipmentViews',None)
    blades(m,'propeller',3)
    fixed(m,['spoiler_L','spoiler_R'],[s['id'] for s in m['surfaces'] if s['id'].startswith('beta_')])
    for s in m['surfaces']:
        if s.get('parent','').startswith('beta_'):s['parent']='propeller'
        if s.get('channel')=='fire_gate':s['channel']='spray_gate'
    for c in m['controls']:
        if c['id']=='fire_gate':c.update(id='spray_gate',label=tr('藥箱排放門','Hopper gate','薬剤排出ゲート'))
    keep(m,'engine','Powerplant','Exhaust')
    keep(m,'wing','Spoiler jack')
    def remap(part,p,s):
        x,y,z=p.T
        if part in ('wing','wingtip'):
            t=np.clip((np.abs(z)-9.26)/.7,0,1)
            return np.c_[x-.11*t*t,y+.262*t*t,z]
        if part=='vstab':return np.c_[x+.063*np.maximum(y-1.34,0),y,z]
        if part=='hstab':return np.c_[x,y,z*.923]
        if part in ('engine','fuselage','windshield','cockpit'):
            return np.c_[x,y,z*(1+.14*np.clip(x-3.82,0,1))]
        return p
    transform(m,remap)
    for p,g,s in allgroups(m):
        for e in g:
            e['name']=e['name'].replace('FRDS','Agricultural').replace('Fire stripe','Safety stripe')
            if e['c'][0]>.44 and e['c'][1]<.11 and p!='wingtip':e['c']=[.934,.582,.014,1]
            if e['name'].startswith(('Painted cheatline','Safety stripe')):e['c']=[.052,.266,.097,1]
    g=m['parts']['engine']
    oval(g,'Crankcase',[4.75,1.994,0],[.64,.21,.178],alu)
    for side in (-1,1):
        for j in range(3):
            x=4.38+.31*j+side*.025
            strut(g,'IO-540 barrel',[x,2.003,.11*side],[x,2.003,.41*side],.111,ink)
            for t in range(8):
                z=(.186+t*.028)*side
                strut(g,'Cooling fin',[x,2.003,z],[x,2.003,z+.012*side],.13,alu,20)
            box(g,'Rocker cover',[x,2.003,.404*side],[.207,.2,.061],[.193,.214,.257])
            strut(g,'Exhaust runner',[x,1.933,.35*side],[x-.108,1.685,.235*side],.037,[.419,.279,.171])
        strut(g,'Exhaust pipe',[4.91,1.685,.235*side],[4.139,1.685,.235*side],.052,alu)
        strut(g,'Tailpipe',[4.139,1.685,.235*side],[4.048,1.323,.267*side],.052,alu)
        g=m['parts']['wing']
        strut(g,'Feed hose',[1.04,.614,.36*side],[.134,.362,.937*side],.039,ink)
        strut(g,'Spray boom',[.134,.362,.937*side],[.134,.499,8.94*side],.028,alu)
        for n in range(20):
            z=.999+.41*n;y=.362+.0171*(z-.937)
            strut(g,'Dropper',[.134,y,z*side],[.134,y-.086,z*side],.018,ink,8)
            box(g,'Jet cap',[.134,y-.093,z*side],[.055,.026,.048],gold)
        for z in (1.14,3.01,5.02,7.12,8.67):
            strut(g,'Boom stay',[1.191,.854+.023*z,z*side],[.134,.362+.0171*(z-.937),z*side],.016,alu)
        g=m['parts']['engine']

def room(d):
    k=d['id'];a=json.loads((M/'interiors'/f"{d['ibase']}.json").read_bytes())
    a.update(id=k,suite=d['suite'],engine=d['engine'],civil556=True)
    g=a['meshes']
    if k=='emb203':
        a['deck']='Ipanema'
        a['engineType']='piston'
        gone={r['id'] for r in a['rig'] if r['channel'] in ('reverse','toga')}
        a['rig'][:]=[r for r in a['rig'] if r['id'] not in gone]
        g[:]=[e for e in g if e.get('joint') not in gone]
        for r in a['rig']:
            if r['channel']=='fire_gate':
                for e in g:
                    if e.get('joint')==r['id']:e['joint']='Hopper trigger'
                r.update(id='Hopper trigger',channel='spray_gate')
        for e in g:e['name']=e['name'].replace('AT802','203').replace('FRDS','Hopper')
        for i,txt in [(2,['藥箱控制','Hopper console','薬剤パネル']),(3,['油門與變距','Power and pitch','出力とピッチ']),(5,['排放扳機','Gate trigger','排出トリガー'])]:a['labels'][i]=txt
        for side in [-1,1]:
            strut(g,'Canopy brace',[.428*side,.735,-.26],[.281*side,1.312,-.39],.014,ink)
            strut(g,'Hand grip',[.387*side,.905,-.299],[.362*side,1.004,-.32],.019,alu)
        for x in [-.206,-.135]:
            oval(g,'Hopper pressure bezel',[x,.564,-.486],[.029,.029,.008],alu,2)
            oval(g,'Dial face',[x,.564,-.478],[.025,.025,.005],ink,2)
            strut(g,'Needle',[x,.564,-.472],[x+.008,.579,-.472],.0014,white)
        box(g,'Eyebrow',[0,.864,-.516],[.451,.018,.119],ink)
        from ipanema560 import fit
        fit(a)
    else:
        ax=k=='e1000ax';a['deck']='AX' if ax else '750XL-II'
        if ax:
            # Cabin envelope POH, section 1.5.7 (dimensions in metres).
            v=np.array([1.374/a['width'],1.372/a['height'],1])
            for e in g:pack(e,P(e)*v)
            # Keep the selector shaft circular about its pivot in the taller panel.
            lever=next(r for r in a['rig'] if r['channel']=='gear')
            z0=lever['pv'][2]
            for e in g:
                if e.get('joint')==lever['id']:
                    pts=P(e)
                    pts[:,2]=z0+(pts[:,2]-z0)*v[1]
                    pack(e,pts)
            for r in a['rig']:
                r['pv']=(v*r['pv']).tolist()
                if r.get('slide'):r['slide']=(v*r['slide']).tolist()
            for r in a['views']:
                for key in ('eye','target'):r[key]=(r[key]*v).tolist()
            for r in a['displays']:
                r['centre']=(v*r['centre']).tolist()
                r['w']*=v[0];r['h']*=v[1]
            a.update(width=1.374,height=1.372)
            j='Propeller control'
            a['rig'].append(dict(id=j,channel='pitch',pv=[.071,.496,-.244],ax=[1,0,0],angle=-.41,slide=None))
            strut(g,'Pitch stem',[.071,.496,-.244],[.071,.589,-.244],.006,alu)
            oval(g,'Pitch knob',[.071,.59,-.244],[.02,.018,.022],[.013,.19,.63])
            for e in g[-2:]:e['joint']=j
            a['views'].append(dict(eye=[.202,.752,.023],target=[.071,.539,-.253],fov=46))
            a['extraLabels'].append(['螺旋槳變距','Propeller control','プロペラ制御'])
        w=a['width']*.5
        for side in [-1,1]:
            if ax:
                oval(g,'Club side ledge',[side*(w-.058),.559,1.553],[.083,.034,.598],[.35,.196,.122],2)
                for z in (1.193,1.867):
                    oval(g,'Inset cup rim',[side*(w-.067),.593,z],[.039,.006,.039],alu,1)
                    oval(g,'Cup recess',[side*(w-.067),.598,z],[.034,.004,.034],ink,1)
            else:
                box(g,'Seat rail',[.197*side,.01,2.071],[.032,.012,3.54],alu)
                for z in np.arange(.55,3.76,.165):box(g,'Tie down slot',[.197*side,.018,z],[.015,.004,.03],ink)
                for z in [.652,1.38,2.11,2.898,3.658]:
                    strut(g,'Window pillar',[side*(w-.049),.543,z],[side*(w-.075),1.175,z],.014,alu)
                    strut(g,'Grasp rail',[side*(w-.099),1.174,z],[side*(w-.099),1.174,z+.19],.013,alu)
                    for dz in (0,.19):strut(g,'Grasp foot',[side*(w-.099),1.174,z+dz],[side*(w-.037),1.174,z+dz],.011,alu)
            for z in ([.89,2.114] if ax else [.961,1.724,2.498,3.27]):
                oval(g,'Downlight',[side*.215,a['height']-.05,z],[.035,.009,.043],[.995,.915,.779],1)
        for e in g:
            if ('seats' in e['name'].lower() or 'cabin' in e['name'].lower()) and e['name'].endswith(('suede','sand','bone')):
                e['c']=([.402,.231,.151] if ax else [.048,.137,.224])+[1]
    for e in g:e.setdefault('joint',None)
    return a

def generate(d):
    k=d['id']
    m=json.loads((M/f"{d['base']}.json").read_bytes())
    {'e1000ax':epic,'pac750':superpac,'emb203':ipanema}[k](m)
    m['controls']=[c for c in m['controls'] if any(s.get('channel')==c['id'] for s in m['surfaces'])]
    lo,hi=bounds(m)
    scale=np.array([12,12*d['H']/d['L'],12*d['S']/d['L']])/(hi-lo)
    transform(m,lambda part,p,s:(p-[(hi[0]+lo[0])*.5,lo[1],0])*scale)
    m['meta'].update(model=k,source='SKY ARCHIVE / '+d['maker']+' '+d['type'],length=d['L'],overall=d['L'],prototype=d['type'],engines=1,propellerBlades=d['B'],civilRevision=556,revision=556,viewExtent=max(7,6.6*d['S']/d['L']))
    a=room(d)
    for folder,data in [(M,m),(M/'interiors',a)]:
        t=folder/(k+'.tmp')
        t.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        if folder==M:prune_quantized_faces(t)
        t.replace(folder/(k+'.json'))
    print(k,scale, len(a['rig']),len(a['meshes']),flush=True)
if __name__=='__main__':
    for d in json.loads(Path(__file__).with_suffix('.json').read_bytes()):
        if len(sys.argv)==1 or d['id'] in sys.argv:generate(d)
