"""Integrate 539 airframes without borrowing titles, photos or performance of the geometry donors."""
from build_civil539 import *
from interior539 import suites
def write(p,obj):p.write_bytes((json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
fleet=json.loads((D/'fleet.json').read_bytes());rows=fleet['aircraft']
categories={a['id']:a['category'] for a in rows}
rows[:]=[a for a in rows if a['id'] not in {d['id'] for d in profiles}]
template=json.loads((D/'c909f.json').read_bytes())
for i,d in enumerate(profiles):
    k,b=d['id'],d['base'];title=d['maker']+' '+d['type']
    seat=d['seats'];l=d['L'];s=d['S'];h=d['H'];motor=d['engine'];n=d['N'];bl=d['B']
    cargo=i>=16
    doc=json.loads((D/(b+'.json')).read_bytes())
    role='citationxls' if k=='cbj909' else 'c909f' if cargo else b
    rows.append(dict(id=k,name=title,manufacturer=d['maker'],category=categories[role],firstFlight='',span=f'{s} m',seats=seat,tagline=d['summary'],thumb='assets/thumb_'+k+'.png',icao=d['icao'],iata='',has3d=True))
    out=dict(interior='executive' if k=='cbj909' else doc['interior'],title=title,sub=template['sub'],partOrder=template['partOrder'],parts={},sources=d['sources'])
    stats={'機組員與載客':[['座位示例',seat]],'尺寸':[['全長' if k!='cabrig2' else '機身長',f'{l} m'],['翼展' if k!='cabrig2' else '主旋翼直徑',f'{s} m'],['機高',f'{h} m']],'發動機':[['型號',motor],['數量',str(n)]]}
    out['specifications']=stats
    model=json.loads((M/(k+'.json')).read_bytes())
    inside=json.loads((M/'interiors'/(k+'.json')).read_bytes())
    suite=inside.get('suite','')
    parts=out['parts']
    def add(pid,text,fact=None,specs=[]):
        src=template['parts'][pid]
        act=[c['label'] for c in model['controls'] if any(q['part']==pid and q['channel']==c['id'] for q in model['surfaces'])]
        parts[pid]=dict(name=src['name'],en=src['en'],summary=text,fact=fact or ({j:' · '.join([a[j] for a in act]) for j in ('zh','en','ja')} if act else d['summary']),specs=specs,images=[],bullets=[])
    add('overview',d['summary'],tr('依公開尺寸與照片建立的教學近似模型，內裝為選配示例，動程不作維修依據。','Illustrative configuration based on published dimensions. The fittings and travel are approximate.','公開寸法に基づく解説模型です。内装と可動範囲は一例です。'),stats['尺寸'])
    add('cockpit',tr(f'儀表參考配置為 {suite}，可從駕駛席檢視操縱裝置。',f'Inspect the controls from the pilot’s seat. Reference instrument fit: {suite}.',f'操縦席の計器構成は {suite} を参考にした例です。'),tr('儀表與操縱連動為展示用，未模擬完整航電。','Display responses illustrate control inputs only.','計器の連動は操作説明用です。'))
    add('windshield',tr('從機鼻斜前方觀察前窗、側窗與窗柱的銜接，再切換到駕駛席比較視野。','Compare the front panes and posts from the nose quarter and from the flight deck.','斜め前方と操縦席から前面窓と側窓の継ぎ目を比べられます。'))
    add('engine',tr(f'{n} 具 {motor}。',f'{n} × {motor}.',f'{motor} を {n} 基搭載。'),specs=stats['發動機'])
    add('fuselage',tr(f'機身長度參考值 {l} m，展示座數 {seat}。',f'Length reference {l} m. Example seating: {seat}.',f'長さの参考値 {l} m、座席例は {seat} 席です。') if not cargo else tr('左側主甲板貨門向上打開，門檻內側的滾輪可協助貨盤轉向。','The port cargo door swings up above the pallet transfer deck.','左舷の主貨物扉は上方へ開き、床のローラーでパレットを移動します。'))
    add('wing',tr(f'翼展 {s} m。可分別觀察主翼後緣的增升與滾轉操縱面。',f'Span {s} m. Compare the high-lift and roll surfaces along the trailing edge.',f'翼幅 {s} m。後縁の高揚力装置と補助翼を比較できます。') if k!='cabrig2' else d['summary'])
    add('wingtip',tr('留意翼尖的平面輪廓、上翹角與航行燈位置。','Inspect the planform and tip profile from above.','上から翼端の輪郭を確認します。'))
    add('vstab',tr(f'全高 {h} m。從後方檢視方向控制裝置。',f'Height {h} m. Inspect yaw control from aft.',f'全高 {h} m。後方からヨー制御を確認します。'))
    if k=='cabrig2':
        parts['vstab']['fact']=tr('腳蹬控制涵道內七片尾槳的槳距，以改變偏航力矩。','Pedals vary the pitch of the seven shrouded tail rotor blades to control yaw.','ペダルでダクト内の7枚のテールローターブレードのピッチを変え、ヨーを制御します。')
    elif model['meta'].get('yawBias'):
        parts['vstab']['fact']=tr('方向舵配平用舵面中立位置的改變來示範。腳蹬在中立時最清楚，滿舵時仍受原行程限制。虛線標出零配平位置，角度為示意。','Trim shifts the rudder neutral in this demonstration. Centre the pedals to see it. Full pedal travel stays limited. Dashes mark zero trim.','トリムによる方向舵の中立位置の変化を示します。ペダル中立で確認でき、最大舵角は変わりません。破線はトリムゼロの位置です。')
    else:
        parts['vstab']['fact']=tr('向右配平時，配平片後緣向左偏，飛行中的氣流會使方向舵向右偏。此處只示範配平片的機械動作。近看時虛線為零配平位置。','Right trim moves the tab to the left. Airflow then pushes the rudder right in flight. Only the mechanical tab movement is shown. Dashes mark zero trim.','右トリムではタブの後縁が左へ動き、飛行中は気流によって方向舵が右へ動きます。ここではタブの機械的な動きのみを示し、破線はトリムゼロを表します。')
    add('hstab',tr('由側面觀察水平尾翼相對於主翼與垂尾的位置。','View the tailplane height relative to the wing from the side.','側面から水平尾翼の取り付け位置を確認します。'))
    add('gear',tr('固定式起落架，飛行中保持伸出。','Fixed gear stays extended in flight.','固定脚は飛行中も格納しません。') if k in ('bn2','dhc6300g','at802f','cabrig2') else tr('從機腹觀察輪架、支柱和艙門的收放順序。','Watch the gear and door sequence from below.','機体の下から脚と扉の動作順を観察します。'))
    if k=='cabrig2':
        out['partOrder']=[p for p in out['partOrder'] if p!='wingtip'];parts.pop('wingtip')
        for pid,name in [('wing',tr('主旋翼','Main rotor','主回転翼')),('vstab',tr('涵道尾旋翼','Shrouded tail rotor','ダクテッドテールローター')),('gear',tr('滑橇','Skids','スキッド'))]:
            parts[pid].update(name=name,en=name['en'])
    write(D/(k+'.json'),out)
write(D/'fleet.json',fleet)
print('Fleet',len(rows))
