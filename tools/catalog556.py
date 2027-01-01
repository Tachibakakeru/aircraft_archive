"""Create 556 entries only for finished exterior/interior pairs. Final --fleet publishes locally."""
from pathlib import Path
import json, sys
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
M,D,W=ROOT/'models',ROOT/'data',ROOT/'models_src/civil556'
IDS='ssj100 tu214 il963 b77wsf e1000ax pac750 fireboss md520n seamax stemmes12 a300b2 a300b4 a306 a312 a313 b731 b732 b733 b734 b735 slinghw vl3 husky gb1 calidus emb203 fdf2 p2002 rv8 ymf5'.split()
def read(f):return json.loads(f.read_text('utf-8-sig'))
def write(f,v):
    b=(json.dumps(v,ensure_ascii=False,indent=2)+'\n').encode()
    if not f.exists() or f.read_bytes()!=b:
        t=f.with_suffix('.tmp');t.write_bytes(b);t.replace(f)
def tr(*txt):return dict(zip(('zh','en','ja'),txt))
def aircraft():
    a=[d for f in sorted(Path(__file__).parent.glob('civil556_*.json')) for d in read(f)]
    assert Counter(d['id'] for d in a)==Counter(IDS)
    refs={k:v for f in sorted(Path(__file__).parent.glob('refs556_*.json')) for k,v in read(f).items()}
    for d in a:
        row=refs.get(d['id'],{})
        d['sources']=list(dict.fromkeys([row.get(k) for k in ('manual','drawing','photo','yearSource') if row.get(k)]+d['sources']))
        if row.get('year'):d['year']=row['year']
    return sorted(a,key=lambda x:IDS.index(x['id']))
def name(d):
    m,t=d['maker'],d['type']
    return t if t.casefold().startswith(m.casefold()+' ') else m+' '+t
def generate(d,model,room):
    k=d['id'];template=read(D/'c909f.json')
    suite=room.get('suite') or d['suite'];seats=str(d['seats'])
    inter=read(D/(d.get('ibase',d['base'])+'.json'))['interior']
    if k in ('seamax','stemmes12','ymf5','fireboss','emb203','calidus'):inter='ga'
    title=name(d)
    order=template['partOrder'].copy()
    if k in ('md520n','calidus'):order.remove('wingtip')
    parts={}
    out=dict(interior=inter,title=title,sub=template['sub'],sources=d['sources'],partOrder=order,parts=parts)
    span='主旋翼直徑' if k in ('md520n','calidus') else '翼展'
    dim=[['全長',f"{d['L']} m"],[span,f"{d['S']} m"],['機高',f"{d['H']} m"]]
    engine=str(d['engine']);power=[['型號',engine],['數量',str(d['N'])]]
    out['specifications']={'機組員與載客':[['座位示例',seats]],'尺寸':dim,'發動機':power}
    labels={v['id']:v['label'] for v in model['controls']}
    def section(pid,summary,specs=None,fact=None,rename=None):
        if pid not in order:return
        src=template['parts'][pid]
        moves=list(dict.fromkeys(s.get('channel') for s in model['surfaces'] if s.get('part')==pid and s.get('channel') in labels))
        details={j:' · '.join(labels[m][j] for m in moves) for j in ('zh','en','ja')} if moves else d['summary']
        parts[pid]=dict(name=rename or src['name'],en=rename['en'] if rename else src['en'],summary=summary,fact=fact or details,specs=specs or [],images=[],bullets=[])
    section('overview',d['summary'],dim,tr('依公開資料製作，座艙配置及可動範圍為教學示意，非飛行或維修依據。','Educational reconstruction. Equipment fit and motion ranges are illustrative only.','公開資料を基にした解説模型です。装備と可動範囲は一例です。'))
    section('cockpit',tr(f'{suite}。可直接拖曳操縱件，再切換至機外查看動作。',f'{suite}. Drag a control and return to the exterior to inspect its effect.',f'{suite}。操縦装置をドラッグし、機外表示で動きを確認できます。'))
    section('windshield',tr(f'從 {title} 的機鼻斜前方觀察風擋輪廓，再從座艙比較窗柱遮擋。',f'Compare the glazing on the {title} from the nose quarter and pilot view.',f'{title} の前面窓と窓柱を機首斜め前と操縦席から比較します。'))
    section('engine',tr(f"{d['N']} 具 {engine}。",f"{d['N']} × {engine}.",f"{engine} を {d['N']} 基搭載。"),power)
    if 'engineFact' in d:parts['engine']['fact']=d['engineFact']
    if model['meta'].get('jt8dTarget'):
        parts['engine']['fact']=tr(
            '此處示範後期 JT8D 斗式反推。收起時兩片斗構成噴口外罩，展開時由兩側連桿帶動，向後移動並轉向合攏，使排氣轉向前方。左右引擎的安裝角互為鏡像。早期出廠構型不同，模型連桿尺寸與行程為近似值。',
            'This later JT8D installation has two buckets forming the exhaust cowl. Side links move them aft and rotate them together behind the nozzle to redirect exhaust forward. The two engines have mirrored installations. Early aircraft differed. Link dimensions and motion are illustrative.',
            '後期型の JT8D の例です。格納時に排気口を覆う上下の扉が、両側のリンクで後退しながら回転し、排気口の後方で閉じて排気を前方に向けます。取付角は左右対称です。初期型では構造が異なり、模型のリンク寸法と動きは概略です。')
    section('fuselage',tr(f"長度參考值 {d['L']} m，座位資料為 {seats}。",f"Reference length {d['L']} m. Seating reference: {seats}.",f"長さの参考値は {d['L']} m。座席例は {seats}。") if k!='b77wsf' else tr('主貨門上掀，主甲板改為貨盤地板。','An upward-opening main door serves the pallet deck.','主貨物扉の内側にパレット用の床があります。'))
    section('wing',d['summary'],[dim[1]],rename=tr('主旋翼','Main rotor','主回転翼') if k in ('md520n','calidus') else None)
    section('wingtip',tr('從翼尖往翼根看，對照外翼上反角、端部輪廓與航行燈。','Sight along the outer wing to compare dihedral, tip and position light.','翼端から上反角と端部の形状を確認します。'))
    section('vstab',tr(f"機高參考值 {d['H']} m。從後方觀察偏航控制。",f"Height {d['H']} m. Inspect yaw control from aft.",f"高さは {d['H']} m。後方からヨー制御を確認します。"))
    section('hstab',tr('從側面檢視尾翼相對機身的位置與安裝角。','Inspect the tailplane height and incidence from the side.','横から尾翼の位置と取付角を確認します。'))
    section('gear',tr('觀察支柱、輪架與艙門的收放次序。','Watch the strut, wheel and door sequence.','脚柱、車輪と扉の格納順を観察します。') if 'gear' in labels else tr('固定式支撐結構，離地後保持在原位。','The fixed landing gear remains extended in flight.','離陸後も固定脚はそのままです。'))
    if k=='md520n':parts['gear'].update(name=tr('滑橇','Skids','スキッド'),en='Skids')
    write(D/(k+'.json'),out)
    return inter
def run(finish=False):
    f=read(D/'fleet.json');cats={x['id']:x['category']for x in f['aircraft']}
    overrides={'ssj100':'c909','tu214':'b738','il963':'a332','b77wsf':'b77f','pac750':'c208','fireboss':'at802f','ymf5':'extrang','husky':'c172','vl3':'c172','gb1':'extrang','stemmes12':'ventus3','seamax':'icona5','emb203':'at802f','p2002':'c172','fdf2':'c172'}
    f['aircraft'][:]=[a for a in f['aircraft'] if a['id'] not in IDS]
    info={}
    for d in aircraft():
        k=d['id'];m=M/(k+'.json');i=M/'interiors'/m.name
        item=info[k]={'note':d['summary']['zh'],'model':m.exists()}
        if not m.exists() or not i.exists(): continue
        model,room=read(m),read(i)
        inter=generate(d,model,room)
        views=room.get('cabinViews')
        cabin=(views[0] if views else None) if views is not None else 5
        if k in ('emb203','fireboss'):cabin=6
        stamp=max(m.stat().st_mtime,i.stat().st_mtime)
        ok=W/(k+'.ok')
        item.update(view=True,cabin=cabin,cargo=k=='b77wsf',arg='cabin' if inter in ('light','executive') else 'interior',v=int(stamp),done=ok.exists() and ok.stat().st_mtime>=stamp)
        category=cats[overrides.get(k,d['base'])]
        if k=='calidus':category=tr('自轉旋翼機','Gyroplane','ジャイロプレーン')
        if k=='emb203':category=tr('農用機','Agricultural','農業機')
        f['aircraft'].append(dict(id=k,name=name(d),manufacturer=d['maker'],category=category,firstFlight=str(d.get('year','')),span=f"{d['S']} m",seats=str(d['seats']),tagline=d['summary'],thumb='assets/thumb_'+k+'.png',icao=d['icao'],iata='',has3d=True))
    ready=sum(bool(x.get('view'))for x in info.values());done=sum(bool(x.get('done'))for x in info.values())
    if finish:
        assert ready==30
        write(D/'fleet.json',f)
    W.mkdir(exist_ok=True,parents=True)
    status=f'實機資料 {len(info)}/30　可預覽 {ready}/30　匯出複核 {done}/30'
    write(W/'live.json',dict(status=status,rows=info))
    print(status,flush=True)
if __name__=='__main__':run('--fleet' in sys.argv)
