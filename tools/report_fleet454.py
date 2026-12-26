"""Summarize the one-off v454 review. Use --check to check the frozen review
against the v2 export. Regeneration requires the BEFORE and AFTER logs from
check_fleet454.py. Do not use these labels to whitelist new geometry.
"""
import argparse,csv,json,re
from collections import Counter
from pathlib import Path
from check_fleet454 import QA,ROOT,digest
from check_legacy_contacts import key
from check_legacy_exports import LENGTH
from measure_fleet454 import profile

DOC=ROOT/'models/blender'
REPORT=DOC/'fleet454-contacts.csv'
SUMMARY=DOC/'fleet454-index.csv'
FLEET=[a for a in json.loads((ROOT/'data/fleet.json').read_bytes())['aircraft'] if a['id'] not in LENGTH]

def report(k,stage):
    f=QA/stage/(k+'.qa')
    if not f.is_file():return
    stats=json.loads(f.with_suffix('.stats').read_bytes())
    hits={}
    for row in f.read_text('utf8').splitlines():
        pair=key(row)
        assert len(pair)==4 and ('unlabelled' not in pair or (k=='heli' and stage=='baseline')),(k,pair)
        hits[pair]=row[len(' | '.join(pair)):].strip()
    assert stats['contacts']==len(hits)
    return f.with_suffix('.sha').read_text(),stats,hits

# Labels for manually reviewed interface families. The keys and actual time
# ranges are retained. Contact disappearing can also mean a mesh was renamed.
def describe(k,pair):
    a,x,b,y=pair
    z=(x+' '+y).lower()
    if k in ('atr72','atr72f'):
        if x==y=='wing':return 'ATR 襟翼端件與滑槽，另驗前後罩'
        if x==y and 'gear/' in x:return 'ATR 輪軸、轉向與支柱相接'
    if 'nose telescope' in z:return '跪低鼻架的伸縮筒'
    if 'droop nose fairing' in z:return '下垂鼻端與前機身搭接'
    if 'telescopic rail' in z:return '伸縮滑軌套合'
    if 'apron cheek' in z:return '輪架止擋'
    if 'wing spar' in z and 'yoke' in z:return '折翼叉與翼梁接口'
    if re.search('drag brace|knuckle',z):return '支撐連桿、叉耳或止動件'
    if 'track guide' in z or 'carriage rail' in z or 'flap guide' in z:
        return '滑軌與導筒伸縮接口'
    if 'slat guide' in z:return '縫翼導軌與翼盒、縫翼接頭'
    if k=='an225':
        if x.startswith(('Jack ','Support-')) and 'Jack sleeve' in y:return '裝卸撐腳、千斤頂伸縮套合'
        if a.startswith('kneel-') and b.startswith('kneel-'):return '同一跪低剛體的固定結構與貼花接縫'
        if b=='visor':return '掀鼻根部交接或閉合塗帶'
        if 'hub' in z and 'strut' in z:return '輪轂套上車軸'
    if re.search('rotating mast|swashplate|pitch bearing|tail spindle|mast pivot|pitch link|tail root|rotor head',z):
        return '旋翼、旋槳傳動與變距接點'
    if re.search('elevator|trim tab|tab pin|rudder|aileron|flaperon|balance tab|pitch tab|interceptor|spoiler|flap|slat|droop hinge',z):
        return '舵面、配平片或增升裝置的鉸接與根部'
    if re.search('horizontal stabilizer|tailplane|stabilizer root|stabilizer inboard|trim axle|tail root|end fairing|stabilizer |trim spindle|trim shaft|trim pin|trim socket|trim ear|tail ribbon|t-tail|trim bearing|trim journal',z):
        return '安定面支座、配平軸或根部搭接'
    if re.search('door|sill|gasket|canopy|hood|locker|hatch|seal|handrail|bay surround|visor|clamshell|swing|cargo|fold hinge|hatch|cowl ear|hinge lug',z):
        return '門框、鉸接件、艙緣或折疊機構'
    if re.search('blade|spinner|backplate|prop |propeller|drive|reduction gear|gearbox|fan cone|fan disc|prop housing|prop swivel|casing|prop shaft|ferrule|pitch sleeve|airfoil',z):
        return '引擎、螺旋槳或旋轉總成的傳動接口'
    if re.search('axle|hub|wheel|bogie|truck|brake|rim|flange|crosshead|body beam|body knuckle|sliding leg|cylinder|piston|oleo|shock|barrel|caster|torque|steer|fork|trunnion|gland|strut|ankle|swivel|knee|side stay|main upright|plunger|landing leg|lower ram|toe slide',z):
        return '輪軸與輪轂、減震或輪架連接件'
    if re.search('link|lug|bearing|shaft|tube|pipe|ram |hinge|actuator|crank|spindle|axis|clevis|arm|rod|joint|bracket|journal|socket|pin|sleeve|pivot|boss|bush|damper|grip|roller|mount|post|jack|stay|pedestal|wrist|crossbar|strap|shaft|screw|lever|swivel|strut|collar|guide|barrel',z):
        return '連桿、插銷、支承或伸縮接點'
    return ''

def write(path,header,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

def generate(preflight=False):
    items=[]
    ledger=[]
    unresolved=set()
    for a in FLEET:
        k=a['id']
        before=report(k,'named') or report(k,'baseline')
        after=report(k,'after') or before
        sha,stats,hits=after
        if not preflight:
            assert sha==digest(k),(k,'rerun --stage after')
            shape=profile(k)
            assert not shape['collapsed'],k
            items.append((k,a['name'],sha,stats['axes'],shape['faces'],stats['samples'],len(before[2]),len(hits),
                '重建複驗' if sha!=before[0] else '原件複驗',' / '.join(stats['controls'])))
        for pair in sorted(set(before[2])|set(hits)):
            why=describe(k,pair) if pair in hits else '舊配對已消失或改件，依新幾何重新核對'
            if not why:unresolved.add((k,pair[1],pair[3]))
            ledger.append((k,*pair,before[2].get(pair,''),hits.get(pair,''),why))
    print('Pending:',len(unresolved))
    for u in sorted(unresolved)[:65]:print(*u)
    if preflight:return
    assert not unresolved
    write(SUMMARY,['id','機型','sha256','樞軸','三角面','掃描件次','原接觸組','複驗接觸組','工作','通道'],items)
    write(REPORT,['id','鉸鏈 A','網格 A','鉸鏈 B','網格 B','原範圍','複驗範圍','介面判讀'],ledger)
    print('Cases',len(items),'rebuilt',sum(row[8]=='重建複驗' for row in items),
          'samples/before/after',*(sum(r[i] for r in items) for i in (5,6,7)))

def verify():
    with SUMMARY.open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
    assert {r[0] for r in rows}=={a['id'] for a in FLEET}
    with REPORT.open(encoding='utf-8-sig') as f:
        counts=Counter()
        for r in list(csv.reader(f))[1:]:
            assert r[7]
            if r[6]:counts[r[0]]+=1
    for r in rows:
        assert digest(r[0])==r[2] and counts[r[0]]==int(r[7]),r[0]
    print(len(rows),'models,',sum(counts.values()),'recorded interfaces')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--check',action='store_true')
    p.add_argument('--preflight',action='store_true')
    args=p.parse_args()
    if args.check:verify()
    else:generate(args.preflight)
