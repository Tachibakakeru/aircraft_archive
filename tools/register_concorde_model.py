"""Register the production Concorde model, retaining photos and editor content."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    path=ROOT/'data/concorde.json'
    data=json.loads(path.read_text(encoding='utf-8'))
    parts=data['parts']
    nose=parts.setdefault('nose', dict(name=dict(zh='可下垂機鼻',en='Droop nose',ja='可動機首'),
        en='DROOP NOSE', bullets=[], specs=[], images=[]))
    nose['summary']=dict(
        zh='高速飛行時機鼻與遮風罩升起，形成流線外形。協和號起降時仰角大，飛行員會先把六片玻璃組成的遮風罩滑入機鼻，再將機鼻向下偏轉，以便看見前方跑道。',
        en='At high speed the nose and visor form a streamlined profile. At high angles of attack the crew retracts the six-panel visor into the nose before lowering the nose for a clear view of the runway.',
        ja='高速飛行時は機首とバイザーを上げて流線形にします。離着陸時は迎角が大きいため、6枚のガラスからなるバイザーを機首に収納し、機首を下げて滑走路を見やすくします。')
    nose['fact']=dict(
        zh='試試「遮風罩與機鼻」滑桿。前四分之一行程只收遮風罩，機鼻保持 0°。拉到 55% 是起飛時的 5°，拉到底是降落時的 12.5°。這些百分比是模型的操作刻度。',
        en='Try the visor and nose slider. The first quarter retracts the visor with the nose at 0°. The 55% mark gives 5° for takeoff and full travel gives 12.5° for landing. The percentages are viewer positions.',
        ja='スライダーの最初の4分の1で、機首角を0°に保ったままバイザーを収納します。55%で離陸時の5°、最大で着陸時の12.5°になります。百分率は模型の操作目盛りです。')
    if 'nose' not in data['partOrder']:
        data['partOrder'].insert(data['partOrder'].index('cockpit')+1,'nose')
    parts['gear']['fact']=dict(
        zh='前輪向前收。左右主起落架各有四個輪胎，收起時支柱縮短，讓兩組輪架能向內折進機腹。前後輪軸距約 18.19 m，左右主輪架中心相距約 7.72 m。尾錐下方另有一對可收放的防擦尾輪。',
        en='The nose gear retracts forward. Each four-wheel main leg shortens to let both bogies fold inward beneath the fuselage. Wheelbase is about 18.19 m and track 7.72 m. A separate pair of retractable bumper wheels protects the tail.',
        ja='前脚は前方へ、左右の主脚はそれぞれ4輪の台車を収めるため脚柱を短くして内側へ格納します。前脚と主脚の間隔は約18.19 m、左右の主脚間隔は約7.72 mです。尾部には格納式の接地防止用車輪が2個あります。')
    for lang,caption in {
        'zh':'每組主輪前端的橫板是擋水板，用來減少跑道積水被輪胎濺入進氣道。',
        'en':' A deflector in front of each bogie diverts runway spray away from the intakes.',
        'ja':'主脚の前方にある横板は、タイヤが跳ね上げた水が吸気口に入るのを抑えます。'
    }.items():
        parts['gear']['fact'][lang]+=caption
    report='https://bea.aero/fileadmin/uploads/tx_elydbrapports/f-sc000725a.pdf#page=25'
    if report not in data['sources']: data['sources'].append(report)
    parts['engine']['summary']=dict(
        zh='四具 Olympus 593 Mk 610 渦輪噴射引擎兩兩並列。進氣道內的可動斜板調節超音速氣流，使空氣進入壓氣機前降至次音速。起飛及跨音速加速時使用後燃器，超音速巡航時則關閉。',
        en='Four Olympus 593 Mk 610 turbojets sit in two pairs. Variable ramps help slow supersonic intake flow to subsonic speed before the compressor. Reheat was used for takeoff and transonic acceleration, then turned off for supersonic cruise.',
        ja='オリンパス593 Mk 610ターボジェットを左右2基ずつ搭載。可動ランプで流れを調整し、圧縮機に入る前に亜音速まで減速させます。離陸時と遷音速域の加速時に再燃焼装置を使い、超音速巡航時には停止します。')
    parts['engine']['fact']=dict(
        zh='從前方可看到方形進氣口逐漸過渡到圓形壓氣機。從下方打開維修罩可查看機匣和管路示意。從後方看，每具引擎各有上下兩片反推斗。',
        en='From the front, follow each rectangular intake to the circular compressor. Open the panels underneath to see the illustrative casings and lines. At the rear, each nozzle has an upper and a lower reverser bucket.',
        ja='正面では角形の吸気口から円形の圧縮機まで、下からは点検扉の奥にあるケーシングと配管の模式表現を確認できます。後方には各エンジンの上下に逆推力用のバケットがあります。')
    parts['wing']['fact']=dict(
        zh='後緣的六片升降副翼分成三對。試著調整俯仰，六片會同向轉動；調整滾轉時，中、外側兩對會左右反向偏轉。引擎短艙固定在翼下。',
        en='Six elevons form three pairs. Pitch moves all six together. For roll the middle and outer pairs deflect in opposite directions on the two wings. The nacelles remain fixed.',
        ja='後縁のエレボンは左右3対です。ピッチ操作では6枚が同じ向きに、ロール操作では中央と外側の2対が左右逆向きに動きます。ナセルは翼の下に固定されています。')
    parts['fuselage']['fact']=dict(
        zh='這架模型採英航 100 座配置。左側兩扇客艙門與四扇勤務門可分開操作。前起落架後方的機腹行李艙門從外面往上推，向機身左側收進艙內。',
        en='The model represents a 100-seat British Airways configuration. Two passenger doors on the left operate separately from the four service doors. Behind the nose gear the lower baggage hatch opens upward and to port.',
        ja='英国航空の100席仕様を再現しています。左側の乗降扉2か所とサービス扉4か所を別々に操作できます。前脚の後ろにある手荷物室の扉は下から押し上げて左舷側へ開きます。')
    spec=data['specifications']
    for section,key,value in [('機組員與載客','駕駛艙機組員','3'),('尺寸','全長','62.10 m'),
        ('尺寸','翼展','25.56 m'),('尺寸','機高','11.40 m'),('性能','巡航速度','Mach 2.0'),
        ('發動機','型號','4 × Rolls-Royce/Snecma Olympus 593 Mk 610')]:
        rows=spec.setdefault(section,[])
        for row in rows:
            if row[0]==key:
                row[1]=value
                break
        else:
            rows.append([key,value])
    for slug in ['airframe-dimensions','nose-and-visor-operations','concorde-airframe-windows',
                 'the-wing','concorde-elevons-and-rudder','mainlandinggear','landing-gear-operation',
                 'nose-landing-gear-steering','tail-bumper-landing-gear','air-in-take-system',
                 'concorde-olympus-593-mk610-engines','variable-exhaust-nozzles',
                 'concorde-fuselage-doors','concorde-lower-baggage-compartment']:
        url='https://www.heritageconcorde.com/'+slug
        if url not in data['sources']: data['sources'].append(url)
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Fleet, comparison and recent cards append their own cache version.
    path=ROOT/'data/fleet.json'
    path.write_bytes(path.read_bytes().replace(b'assets/thumb_concorde.png?v=182',b'assets/thumb_concorde.png'))

if __name__=='__main__': main()
