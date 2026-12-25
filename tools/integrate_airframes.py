"""Register the 50 visual prototypes. Preserve hand-edited parts and photographs."""
import json
from hashlib import sha256
from pathlib import Path
from rotorcraft_specs import TYPES as ROTORS
from light_specs import TYPES

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
METRES = dict(m700=(9.05,13.15,3.44),kodiak100=(10.30,13.72,4.48),sling2=(6.675,9.165,2.5),explorer=(6.42,10.7,2.08),
              ventus3=(6.63,18,None),arcus=(8.73,20,None),as33me=(6.50,18,None),ask21b=(8.35,17,None))

def read(p):
    return json.loads(p.read_bytes())

def save(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def tr(a,b,c):
    return dict(zh=a,en=b,ja=c)

PHOTOS=read(Path(__file__).with_name('airframe_photo_crops.json'))
def attach(id,d):
    if id not in PHOTOS:return
    record=PHOTOS[id].copy()
    frame=record.pop('label')
    for key in record.pop('crop'):
        name=d['parts'][key]['name']
        path=f'assets/reference/{id}/{key}.jpg'
        signature=sha256((ROOT/path).read_bytes()).hexdigest()[:12]
        if frame:
            label=tr(f'參考機 {frame} · {name["zh"]}（實拍裁切，構型可能不同）',
                     f'{frame} reference · {name["en"]} (crop, configuration may differ)',
                     f'参考機 {frame} · {name["ja"]}（実写切り抜き、仕様差あり）')
        else:
            label={k:d['title']+' · '+name[k]+s for k,s in [('zh','（實拍裁切）'),('en',' (crop)'),('ja','（実写切り抜き）')]}
        images=d['parts'][key]['images']
        if not any(im['src'].split('?')[0]==path for im in images):
            images.append(dict(src=path+'?v='+signature,caption=label,**record))

def integrate(item,ref):
    id=item['id']
    model=read(ROOT/'models'/f'{id}.json')
    p=DATA/f'{id}.json'
    d=read(p)
    m=model['meta']
    rotor=ROTORS.get(id)
    sail=m.get('sailplane')
    if rotor:
        length,width,height=rotor.envelope,rotor.diameter,None
    else:
        length,width,height=METRES[id] if id in METRES else TYPES[id].size
    item.update(has3d=True,thumb=f'assets/thumb_{id}.png',span=f'{width:g} m')
    if ref and ref not in d['sources']: d['sources'].append(ref)
    dims=dict(d['specifications']['尺寸'])
    if rotor:
        dims['主旋翼直徑']=item['span']
    else:
        if '/' not in dims.get('翼展',''):dims['翼展']=item['span']
        dims['機長']=f'{length:g} m'
        if height:dims['機高']=f'{height:g} m'
    d['specifications']['尺寸']=list(dims.items())
    parts=d.setdefault('parts',{})
    def add(k,name,info):
        parts.setdefault(k,dict(name=name,en=name['en'],summary=info,specs=[],fact={},bullets=[],images=[]))
    title=d['title']
    add('overview',tr('外觀','Exterior','外観'),d['sub'])
    add('fuselage',tr('機身','Fuselage','胴体'),
        tr(f'{title} 以尾樑銜接客艙與尾槳。從側面可觀察艙門和尾樑根部的高度差。',
           f'The tail boom of the {title} connects the cabin to the tail rotor. Compare its height with the door sill.',
           f'{title} のテールブームは客室とテールローターを結びます。乗降口との高さの差に注目してください。')
        if rotor else tr(f'{title} 機長 {length:g} m。沿窗列往後看，可以找到客艙段轉入尾錐的位置。',
                        f'The {title} measures {length:g} m. Follow the windows aft to see where the cabin tapers into the tail cone.',
                        f'{title} の全長は {length:g} m。窓の列から後方に向かうと、尾部にかけて胴体が細くなる様子が分かります。'))
    add('cockpit',tr('駕駛艙','Cockpit','操縦席'),
        tr('駕駛由總距桿控制主旋翼總距，週期變距桿改變旋翼盤傾斜方向，腳蹬則控制偏航。',
           'The collective changes blade pitch together. The cyclic tilts the rotor disc and the pedals control yaw.',
           'コレクティブで全ブレードのピッチを変え、サイクリックでローター面を傾け、ペダルで機首の向きを制御します。')
        if rotor else tr('機鼻上方的駕駛艙提供前方與側方視野，從機外可辨認風擋和兩側窗柱的位置。',
            'The flight deck sits above the nose. Look for the front glazing and the posts separating the side windows.',
            '機首の上に操縦席があり、外から前面ガラスと側窓の間の柱が確認できます。'))
    add('windshield',tr('駕駛艙風擋','Windshield','風防'),
        tr('前風擋包覆機鼻，側窗隨前艙門開啟，方便觀察駕駛席的側向視野。',
           'The windshield curves around the nose. Open the cockpit doors to see how the side glazing moves with them.',
           '風防は機首に沿って回り込みます。操縦席のドアを開けると側窓も一緒に動きます。') if rotor else
        tr('比較前風擋下緣與機鼻的接合線，以及左右外側窗框轉折，可辨認不同機型的機頭輪廓。',
           'Compare the lower edge of the windscreen and the angles of the outer posts to distinguish nose shapes.',
           '風防下端と機首のつながり、外側の窓枠の角度が機種を見分ける手掛かりです。'))
    power=d['specifications']['發動機'][0][1]
    loc=tr('發動機經傳動系統驅動主旋翼與尾槳。','The transmission drives both main and tail rotors.','トランスミッションを介して主・尾部ローターを駆動します。') if rotor else (
        tr('第三具發動機的進氣口位於垂尾前方。','The third inlet is at the base of the fin.','中央エンジンの吸気口は垂直尾翼の前にあります。') if id in ('f900lx','f8x') else
        tr('兩具發動機由主翼上方的支架支撐。','The engines stand on pylons above the wings.','主翼上のパイロンにエンジンを装備しています。') if id=='hondajet' else
        tr(f'機鼻帶動 {m["propellerBlades"]} 葉螺旋槳。','The nose engine drives a %s-blade propeller.'%m['propellerBlades'],f'機首で {m["propellerBlades"]} 枚羽根のプロペラを駆動します。') if m.get('propellerBlades') else
        tr('發動機裝在後機身兩側，可打開外側風扇整流罩。','The engines mount on the aft fuselage. The outer fan cowls open for access.','後部胴体の左右に取り付けられ、外側のファンカウルが開きます。'))
    add('engine',tr('動力系統','Powerplant','動力装置'),{k:power+' · '+v for k,v in loc.items()})
    if rotor:
        n=rotor.blades
        add('wing',tr('主旋翼','Main rotor','メインローター'),
            tr(f'{n} 片主旋翼槳葉，直徑 {width:g} m。調整總距時，各槳葉繞自身長軸同步變距。',
               f'The {n}-blade rotor spans {width:g} m. Changing collective rotates all blades about their spanwise axes together.',
               f'直径 {width:g} m、{n} 枚ブレード。コレクティブを動かすと全ブレードの取付角が同時に変わります。'))
        add('vstab',tr('尾槳與垂尾','Tail rotor and fin','テールローターと垂直尾翼'),
            tr('涵道包圍尾槳，開口內可看見旋轉的槳葉和固定的支撐結構。','The shroud surrounds the tail rotor. Look through the duct for the rotating blades and fixed supports.','ダクトの中に回転するブレードと固定された支柱が見えます。')
            if rotor.tail_blades<0 else tr('外露尾槳藉由變距改變側向推力，用以平衡主旋翼反扭矩並控制偏航。','Varying exposed tail rotor pitch changes side thrust to balance torque and control yaw.','露出型テールローターのピッチを変えて反トルクを打ち消し、ヨーを制御します。'))
    else:
        add('wing',tr('主翼','Wing','主翼'),tr(f'翼展 {width:g} m。內側襟翼放下可增加升力，外側副翼以差動控制滾轉。',
            f'Span {width:g} m. Inboard flaps increase lift and outboard ailerons move differentially to control roll.',
            f'翼幅 {width:g} m。内側フラップで揚力を増し、外側の補助翼でロールを制御します。'))
        add('wingtip',tr('翼尖','Wingtip','翼端'),tr('從正面觀察翼端的上反角與末端曲線。翼尖形狀會影響渦流和誘導阻力。','Look head-on at the dihedral and tip profile. Tip geometry affects vortices and induced drag.','正面から上反角と翼端の曲線を比較できます。翼端形状は渦と誘導抵抗に影響します。'))
        add('vstab',tr('垂直尾翼','Vertical tail','垂直尾翼'),tr('固定的垂直安定面提供方向穩定性，後緣方向舵控制偏航。','The fin provides directional stability. The hinged rudder controls yaw.','垂直安定板で方向安定性を保ち、後縁の方向舵でヨーを制御します。'))
    add('hstab',tr('水平尾翼','Horizontal tail','水平尾翼'),
        tr('尾樑上的水平安定面可在前飛時提供俯仰穩定性。','The horizontal stabilizer contributes to pitch stability in forward flight.','水平安定板は前進飛行中のピッチ安定性に寄与します。') if rotor else
        tr('水平安定面負責縱向穩定，升降舵變動時可從側面觀察後緣偏角。','The stabilizer provides pitch stability. Observe elevator deflection from the side.','水平安定板は縦の安定を保ちます。側面から昇降舵の動きを確認できます。'))
    add('gear',tr('起落架','Landing gear','降着装置'),
        tr('兩側固定滑橇由橫管連接，落地時以滑橇支撐機體。','Fixed skids joined by cross tubes carry the aircraft on the ground.','横パイプで結ばれた固定スキッドで機体を支えます。') if rotor and m['fixedGear'] else
        tr('固定式前三點起落架在飛行時仍保持伸出。','Fixed tricycle gear remains exposed in flight.','固定式の前輪式降着装置は飛行中も露出しています。') if m['fixedGear'] else
        tr('飛行時將機輪收進輪艙，減少外露部件造成的阻力。可用滑桿檢視收放順序。','The wheels retract to reduce drag. Use the slider to inspect the extension sequence.','飛行中は車輪を収納して抵抗を減らします。スライダーで展開順序を確認できます。'))
    d.setdefault('partOrder',list(parts))
    assert set(model['anchors'])<=set(parts)
    attach(id,d)
    save(p,d)
    return dict(s=id,span=width)

if __name__=='__main__':
    refs=read(Path(__file__).with_name('airframe_references.json'))
    fleet=read(DATA/'fleet.json')
    mapping=read(DATA/'silhouettes.json')
    for item in fleet['aircraft']:
        id=item['id']
        if id in refs:mapping[id]=integrate(item,refs[id])
    save(DATA/'fleet.json',fleet)
    (DATA/'silhouettes.json').write_text(json.dumps(mapping,ensure_ascii=False,separators=(',',':')),encoding='utf8')
