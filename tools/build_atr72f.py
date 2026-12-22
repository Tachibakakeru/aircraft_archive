"""Derive an ATR 72-600F from the site's FlightGear ATR72 (GPL-3.0)."""
from base64 import b64decode
import json
import numpy as np
from build_atr72 import ROOT, LENGTH, entry, quad, separate

S = 12/LENGTH
WHITE = (.93,.95,.97,1)
FRONT, REAR = 4.256103, 3.259286
WIDTH = 2.95*S


def widen(p):
    # Preserve the cockpit, spar, gear pods and nose. Only the port shell
    # beside the hold is re-stationed. Use the same map for jambs and leaf.
    x = p[...,0]
    x[:] = np.interp(x, [-6,2.04,REAR,FRONT,6], [-6,2.04,FRONT-WIDTH,FRONT,6])


def smooth_barrel(p,side):
    # Remove BOTH skins and all window reveals. Loft a clean panel across the
    # actual outer edges, sharing the seam samples with the neighbouring skin.
    aft,fore,lo,hi = -2.615, (3.16 if side<0 else 3.85), 1.046, 1.26
    strip,rest = separate(np.pad(p,((0,0),(0,2))),[
        lambda r:r[0]-aft, lambda r:fore-r[0], lambda r:r[1]-lo,
        lambda r:hi-r[1], lambda r:side*r[2]-.42])
    def edge(axis,limit):
        line=strip[np.abs(strip[:,axis]-limit)<1e-7]
        points={}
        for row in line:
            u=round(row[1-axis],6)
            points[u]=max(points.get(u,0),side*row[2])
        return np.array(sorted(points.items())).T
    bottom,top=edge(1,lo),edge(1,hi)
    left,right=edge(0,aft),edge(0,fore)
    xs=np.unique(np.r_[bottom[0],top[0],np.linspace(aft,fore,18)])
    ys=np.unique(np.r_[left[0],right[0],np.linspace(lo,hi,8)])
    def section(line):
        z=np.interp(ys,*line)
        return z-z[0]-(z[-1]-z[0])*(ys-lo)/(hi-lo)
    def point(x,y,dz):
        z=(np.interp(x,*bottom)*(hi-y)+np.interp(x,*top)*(y-lo))/(hi-lo)
        return (x,y,side*(z+dz))
    grid=[[point(x,y,dz) for y,dz in zip(ys,(section(left)*(fore-x)+section(right)*(x-aft))/(fore-aft))] for x in xs]
    patches=[quad(a,b,d,c) for row,col in zip(grid,grid[1:]) for a,b,c,d in zip(row,row[1:],col,col[1:])]
    return np.vstack([rest,*patches])[:,:3]


def pack(name, p, color):
    return entry(name,p[:,:3],None,color,lambda v:v)


def box(name,lo,hi,color):
    verts = np.array([[x,y,z] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
    faces = [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return pack(name,np.vstack([quad(*verts[list(ids)]) for ids in faces]),color)


def build():
    m = json.loads((ROOT/'models/atr72.json').read_bytes())
    m['meta'].update(model='atr72f',source='FlightGear ATR72 (GPL-3.0) / SKY ARCHIVE ATR 72-600F')
    door = next(s for s in m['surfaces'] if s['id']=='cargo-door')
    body = m['parts']['fuselage']
    for e in body+door['e']:
        name = e['name']
        if name not in ('fuselage/fuselage','Forward hatch inner panel','fuselage/cargodr') and not name.startswith('Baggage hold'):
            continue
        v = np.frombuffer(b64decode(e['q']),'<u2').reshape(-1,3)*e['qs']+e['qo']
        f = np.frombuffer(b64decode(e['i']),'<u2')
        p = v[f]
        if name=='fuselage/fuselage':
            p = smooth_barrel(smooth_barrel(p,-1),1)
            # Keep the opposite side's crew hatch and frames untouched.
            mask = p[:,2]<0
            port = p[mask]
            widen(port)
            p[mask] = port
        else:
            widen(p)
        color = WHITE if e['t'] else e['c']
        replacement = pack(name,p,color)
        e.clear()
        e.update(replacement)
    # Nominal clear height beneath the curved header. Pallet, freight,
    # webbing, and longitudinal roller tracks are illustrative.
    sill = .705
    deck = (.35,.39,.43,1)
    trim = (.65,.68,.71,1)
    def add(label,lo,hi,color):
        body.append(box('Cargo '+label,lo,hi,color))
    add('header',(2.96,sill+1.80*S,-.222),(4.25,1.525,.01),deck)
    add('floor',(2.96,.66,-.518),(4.25,sill-.01,.065),deck)
    for i in range(9):
        x = 3.02+i*.146
        add('roller rail',(x,sill-.01,-.51),(x+.036,sill,.05),trim)
    for i in range(2):
        x = 3.025+i*.61
        add('pallet',(x,sill,-.331),(x+.54,sill+.03,.02),trim)
        add('freight',(x+.02,sill+.03,-.31),(x+.52,1.312,.005),(.74,.59,.39,1))
        for dx in (.096,.39):
            add('lashing',(x+dx,sill+.03,-.313),(x+dx+.032,1.315,.008),(.16,.25,.32,1))
    for control in m['controls']:
        if control['id']=='cargo':
            control['label']=dict(zh='主貨艙大門',en='Main deck cargo door',ja='メインデッキ貨物扉')
        if control['id']=='stairs':
            control['label']=dict(zh='後機組員登機梯',en='Aft crew stairs',ja='後部乗員用タラップ')
    (ROOT/'models/atr72f.json').write_text(json.dumps(m,ensure_ascii=False,separators=(',',':')),encoding='utf8')


if __name__=='__main__':
    build()
