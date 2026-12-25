"""Report scale-independent Antonov landmarks, not an airworthiness or collision test.

python tools/check_antonov_geometry.py [path/to/local.json]
Coordinates below are manual correspondences on the variant drawings linked
in fleet44_references.json. Use the whole distance along *one* axis for scale.
Only use transcribed numeric dimensions for tight tolerances. Never rescale
a model directly from a raster. A catalog sketch may depict a different series.
"""
import argparse
import base64
import json
from pathlib import Path

import numpy as np

from fleet44 import TYPES
from audit_fleet94 import inspect

ROOT = Path(__file__).resolve().parents[1]
# Side, or plan view: length in pixels, front and main axle from nose,
# propeller plane, root leading edge (extrapolated to fuselage side).
# No clear axis/observed landmark -> None. Positions in each view are relative.
PROFILE = {
    "an2":   (277, 238, 64, 12, 71),
    "an8":   (334, 53, 143, 89, 110),
    "an10":  (394, 57, 169, 113, 131),
    "an12":  (350, 53, 154, 103, 120),
    "an14":  (259, 12, 94, 46, 72),
    # An-22A carrier brochure pp.12-13. The side view and plan have
    # different scales. Read rotor station and wing root in plan below.
    "an22":  (793, 107, 342, None, None),
    "an24":  (306, 36, 135, 76, 98),
    "an26":  (198, 22, 87, 47, 67),
    "an28":  (289, 14, 126, 79, 103),
    "an30":  (391, 51, 177, 104, 127),
    "an32":  (380, None, None, None, 122),
    "an38":  (239, None, None, 64, 85),
    "an70":  (374, 41, 171, 112, 129),
    "an71":  (298, 45, 148, None, 110),
    "an72":  (357, None, None, None, 111),
    # Mike Keep, Air Force Magazine Feb 1987 p.104 (1163 px page).
    # Nose at x709, tail at 1052. Axles x747 and mean of x838, x855.
    # Use manual wheelbase in preference to absolute sketch stations.
    "an74":  (343, 38, 137.5, None, None),
    "an124": (344, 50, 164, None, 109),
    # In the 406 x 580 PNG the vertical side view runs from row
    # 242 to 566. The plan cuts off the nose. Its leading edge sits
    # 45 px behind the prop disc at a 400 px span (estimate separately).
    "an132": (324, 30, 144, 79, None),
    "an140": (225, 23, 103, 72, 82),
    "an148": (282, None, None, None, 98),
    "an158": (663, None, None, None, 212),
    "an178": (443, 40, 191.5, None, 134),
}
# Head-on / plan: wing span, main track, distance between the two inboard
# shafts. Do not use the attitude of propeller blades to estimate diameter.
FRONT = {
    "an8":   (387, 40, 98),
    "an10":  (390, 57, 108),
    "an12":  (403, None, 102),
    "an22":  (840, None, 179),
    "an24":  (356, 98, 98),
    "an26":  (228, 66, 66),
    # The An-30 front view has a clipped wingtip.
    "an70":  (406, None, 155),
    "an71":  (401, 50, 62),
    # An-72 port tip cropped: use twice the exposed centre-to-tip span.
    "an72":  (400, None, 62),
    "an74":  (399, None, 60),
    "an124": (367, None, 95),
    "an132": (350, 92, 92),
    "an140": (243, 32, 83),
    "an148": (282, None, 82),
    "an158": (337, None, 98),
    "an178": (438, 60, 151),
}
# Numbers printed on the drawing or independently documented. All in metres.
# AV-68D for An-8: https://ru.wikipedia.org/wiki/Ан-8
# An-24: https://www.antonov.com/media/airplanes/airplane-schema-11-406.jpg
# KT-130/131 and the AV-90: see fleet44_references.json, An-22 walkaround.
# An-70: Jane's "LANDING GEAR" + Aerosila SV-27 data (8 + 6).
QUOTED = {"an148": {"base":10.517,"track":4.0,"engines":8.38},
          "an140": {"base":8.125,"track":3.18,"disc":3.72},
          "an74": {"base":8.12, "track":4.15},
          "an72": {"base":8.12, "track":4.15},
          "an124": {"base":22.9,"track":8.0,"engines":19.8,"outer_engines":35.4},
          "an22": {"track":6.7,"base":17.27,"disc":6.2},
          "an70": {"disc":4.5,"base":13.98,"track":5.21},
          "an10": {"track":4.92,"disc":4.5,"base":9.58},
          "an12": {"track":4.92,"disc":4.5,"base":9.58},
          "an8": {"disc": 5.0}, "an24": {"forward": 2.42, "engines": 7.9, "track": 7.9, "disc": 3.9, "base": 7.85},
          "an32": {"track":7.9,"base":7.6,"disc":4.7},
          "an26": {"engines": 7.9, "track": 7.9, "disc": 3.9, "base": 7.65}}
NOTES = {
    "an2": "An-2 僅以飛行線水平時的站位量原廠側視圖、槳軸與翼根。另列三點停機的靜態包絡及槳軸平面至尾端投影。PZL 手冊圖 1.1 與早期型錄高度基準有別。",
    "an178": "UR-EXP，依 Antonov 英文型錄第 9 頁估計鼻輪、兩軸中點、輪距及引擎軸線；翼根參照俯視，相對機長 131/434。",
    "an24": "軸距和輪距採原廠標註值。側照 46815。翼根前緣的側視與俯視估值 7.54／8.53 m 存在差異，取兩者中間。",
    "an26": "軸距及輪距依 An-26 技術資料第一、五章。原型機照片 CCCP-27205，右側短艙另裝輔助動力。",
    "an10": "早期 An-10A 尾端板構型。主輪向內轉，前輪向後收，外側槳盤略後移。",
    "an12": "民用塗裝。原圖俯視略有傾斜，對照內發軸線與輪距時以尺寸資料為先。",
    "an74": "原廠線圖是翼下型 An-74TK-300。早期極地型用 1987 年 Jane’s 三視圖與原廠紅帶實拍，軸距輪距借 An-74-200。",
    "an8": "槳徑參考 AV-68D 技術資料。尾端突出物使全長基準有差異。",
    "an22": "採 Antonov Airlines 機隊手冊第 12–15 頁完整三視圖及 UR-09307 裝載照，按俯視圖估計前槳和翼根站位。另按輪距與軸距標稱值，檢查每側三組雙輪及兩列各四葉 AV-90。",
    "an124": "以飛行學校教材的兩側發動機軸線距離、主輪第三排軸距與輪距為準。原廠小圖用於對照站位。",
    "an70": "側視將主輪三對之中央一對視為主軸，水平尾翼在機身後段。SV-27 的前八後六葉分別量測。",
    "an14": "量產型採 Aviaexport 規格圖 21.99 m，原廠歷史頁 22.06 m。翼尖未入原廠小圖，橫向位置依完整三視圖。",
    "an28": "波蘭量產型以 Титков 1993 §1.2 尺寸、輪距與軸距為準，側面站位參考 UR-28768。",
    "an38": "原廠小圖左翼尖與機側未完整入圖。採 An-38-100 維修手冊 006 尺寸、軸距範圍中點及 Hartzell 槳徑，站位比對 3810001。",
    "an30": "側影依 An-30B 線圖，外觀對照原廠航測機前視、右前方實拍。機腹開口採航測手冊表 2。",
    "an32": "原廠側視未繪短艙與起落架，輪距／軸距採技術資料，對照正面與實機照片。",
    "an132": "原廠側視以圖檔第 242 至 566 列為基準。俯視未含完整機首，以槳軸至翼根相對距離另外檢查。出廠白色機首構型。",
    "an72": "軸距、輪距參考同系 An-74-200 手冊，主輪軸線取串列輪中心。原廠小圖僅作翼根站位參考。",
    "an158": "UR-NTN。機身段合計 30.83 m，原廠歷史頁列 31.63 m。輪距與發動機間距依同系列，軸距按前段加長推算。",
    "an148": "An-148-100 標準規格表與手冊圖 1.1-1，4 m 為支柱輪軸線距，4.58 m 為兩側外輪中心距，另驗。",
    "an140": "An-140-100，機身與翼展按 НАУ 圖 1.1 長翼版。軸距、輪距及槳盤另驗，補充線圖僅作比例交叉檢查。",
    "an71": "原廠圖翼根用俯視圖 y245−134、側面 x159−49，勿把進氣口當翼根。雙主發外另有尾部 RD-38A。",
}


def decode(e):
    q = np.frombuffer(base64.b64decode(e["q"]), dtype="<u2").reshape(-1, 3)
    return q * e["qs"] + e["qo"]


def check_transports(model, k, scale, values, spec, targets):
    """Measure each side independently: averaging can hide one undersize wheel.

    Anticipated outside section widths are nominal, with no static tyre squash.
    The end of a blade must hit the tip circle even on the rear row.
    """
    nodes = model['surfaces']
    for s in nodes:
        name = s["id"]
        if s["channel"] == 'wheels':
            tyres = [e for e in s['e'] if 'tyre' in e['name'].lower() or 'tire' in e['name'].lower()]
            front = name.startswith('wheel_N')
            diameter, width = ((1.45, .58) if front else (1.75, .73)) if k=='an22' else (1.12,.45)
            spec[name+"_tyres"] = 2
            values[name+"_tyres"] = len(tyres)
            for i, e in enumerate(tyres):
                v = decode(e) * scale
                axis = np.array(s['ax']) / np.linalg.norm(s['ax'])
                r = np.linalg.norm(np.cross(v - np.array(s['pv'])*scale, axis), axis=1).max()
                key = f"{name}_{i}"
                values[key+"_D"], values[key+"_W"] = 2*r, np.ptp(v @ axis)
                spec[key+"_D"], spec[key+"_W"] = diameter, width
    spec["axles"] = 7
    values["axles"] = sum(s["channel"] == 'wheels' for s in nodes)
    # Measure the root of the first hinge, independent of elevator chord.
    elevators = [s for s in nodes if s["channel"] == "elevators" and not s.get('parent')]
    if elevators:
        values['tailplane_z'] = np.mean([s['pv'][1] for s in elevators]) * scale
    targets['tailplane_z'] = 7.65 if k=='an22' else 6.5
    if k == "an22":
        targets["prop"] = 57.84*227/765
        targets["root"] = 57.84*281/765
    # Group the propeller rows by engine centreline. Keep left and right
    # in the test even if the file happens to contain one good example.
    rotors = sorted([s for s in nodes if s.get("rpm")],key=lambda s:s["pv"][2])
    spec["rotors"], values["rotors"] = 8, len(rotors)
    if len(rotors)!=8:
        return
    for i in range(4):
        first, rear = sorted(rotors[2*i:2*i+2],key=lambda s:-s['pv'][0])
        key = f"rotor{i}"
        axis = np.array(first['ax']) / np.linalg.norm(first['ax'])
        spec[key+"_contra"] = 1
        values[key+"_contra"] = int(np.dot(axis, rear['ax'])*np.sign(first['rpm']*rear['rpm']) < -.999 and
                np.linalg.norm(np.cross(np.subtract(first['pv'],rear['pv']),axis))*scale < .002)
        values[key+"_spacing"] = (first['pv'][0]-rear['pv'][0])*scale
        for row, r in enumerate([first,rear]):
            prefix = key+('_front' if row==0 else '_aft')
            spec[prefix+'_count'] = 4 if k=='an22' else (8,6)[row]
            # Some blade actuators are nested under beta pivots. Follow
            # the hierarchy, counting the pitch axes only once.
            branch = {r['id']}
            while True:
                extra = {s['id'] for s in nodes if s.get('parent') in branch} - branch
                if not extra:
                    break
                branch.update(extra)
            blades = [s for s in nodes if s['id'] in branch and s['channel']=='pitch']
            values[prefix+'_count'] = len(blades)
            pts = [decode(e) for s in blades for e in s['e']]
            if pts:
                offset = np.vstack(pts) - r['pv']
                values[prefix+'_D'] = 2*scale*np.linalg.norm(np.cross(offset,axis),axis=1).max()
            spec[prefix+'_D'] = spec["disc"]


def measure(k, ref):
    length, span, height = TYPES[k].size
    scale = length / 12
    model = json.loads((ROOT / "models" / (k + ".json")).read_bytes())
    nodes = model["surfaces"]
    parts = model["parts"]
    xyz = np.vstack([decode(e) for group in list(parts.values()) + [s["e"] for s in nodes]
                     for e in group]) * scale
    nose = xyz[:, 0].max()
    long, high, wide = np.ptp(xyz, axis=0)
    values = dict(length=long, span=wide, height=high)
    spec = dict(length=length, span=span, height=height, **QUOTED.get(k, {}))
    targets = {}
    if k in PROFILE:
        extent, *p = PROFILE[k]
        targets.update({metric: x * length / extent
                        for metric, x in zip(("forward", "main", "prop", "root"), p) if x is not None})
    if k=="an178":targets.update(root=length*131/434)
    if k=="an148":
        targets.update(root=29.13*123/406,forward=29.13*39/406,main=29.13*186/406)
    if k == "an158":
        # Stretch estimates from the parent undercarriage, not quoted data.
        targets.update(base=10.517+1.15,forward=2.804,main=13.321+1.15,track=4.0)
    if k == "an24":
        # The side-view root is obscured by the nacelle. Check the plan
        # independently, scaling by the aircraft length in this projection.
        targets["plan_root"] = length * 99 / 273
    if k=='an132':
        targets["root"]=targets["prop"]+span*45/400
    if k in FRONT:
        extent, *p = FRONT[k]
        targets.update({metric: x * span / extent
                        for metric, x in zip(("track", "engines"), p) if x is not None})
    wheels = [s for s in nodes if s["channel"] == "wheels"]
    main = [s["pv"] for s in wheels if s["id"].startswith(("wheel_R", "wheel_L"))]
    other = [s["pv"] for s in wheels if s["id"].startswith("wheel_N")]
    if main and other:
        values["track"] = 2 * np.abs(np.array(main)[:, 2]).mean() * scale
        values["main"] = nose - np.array(main)[:, 0].mean() * scale
        values["forward"] = nose - np.array(other)[:, 0].mean() * scale
        values["base"] = abs(values["main"] - values["forward"])
    rotors = [s for s in nodes if s.get("rpm") and s["pv"][2] >= 0]
    if rotors:
        inner = min(rotors, key=lambda s: (s["pv"][2], -s["pv"][0]))
        if inner["pv"][2] > .01:
            values["engines"] = 2 * inner["pv"][2] * scale
        if k == "an124":
            values["outer_engines"] = 2 * max(s["pv"][2] for s in rotors) * scale
        if model["meta"].get("propellerBlades"):
            values["prop"] = nose - inner["pv"][0] * scale
            # Pitch controls can sit between the prop shaft and a blade.
            leaves = {inner["id"]}
            for _ in range(len(nodes)):
                count = len(leaves)
                leaves.update(s["id"] for s in nodes if s.get("parent") in leaves)
                if len(leaves) == count:
                    break
            blades = [decode(e) for s in nodes if s["id"] in leaves for e in s["e"]]
            radius = np.vstack(blades) - inner["pv"]
            normal = np.array(inner["ax"], dtype=float)
            normal /= np.linalg.norm(normal)
            values["disc"] = 2 * np.linalg.norm(np.cross(radius, normal), axis=1).max() * scale
    wing = [decode(e) for e in parts["wing"] if e["name"].startswith("Centre wing" if k in ("an72","an74","an71") else "Main wing box")]
    if k in ("an148","an158","an178"):wing.extend(decode(e) for e in parts["wing"] if e["name"].startswith("Fixed nose"))
    wing.extend(decode(e) for s in nodes if s["channel"] == "slats" for e in s["e"])
    if wing:
        values["root"] = nose - np.vstack(wing)[:, 0].max() * scale
    if "plan_root" in targets and "root" in values:
        values["plan_root"] = values["root"]
    if k=="an38" and model["meta"].get("revision")==5:
        spec.update(base=6.25,track=3.434,disc=2.85)
        # Average near/far main gears from the side photo, plan-view
        # prop plane & wing root. Do not include polished spinner tips.
        targets.update(forward=length*47/948,main=length*421/948,prop=length*69/239,root=length*89/239)
        centres=[decode(e) for e in parts["wing"] if e["name"].startswith("Wing centre")]
        values['root']=nose-np.vstack(centres)[:,0].max()*scale
    if k=="an28" and model["meta"].get("revision")==5:
        spec.update(base=4.4,track=3.4,disc=2.8)
        targets.update(main=length*874/2119,forward=length*121/2119,prop=length*462/2119,root=length*96/305)
        centres=[decode(e) for e in parts["wing"] if e["name"].startswith("Wing centre")]
        values['root']=nose-np.vstack(centres)[:,0].max()*scale
    if k=="an14" and model["meta"].get("revision")==5:
        # Aviaexport brochure: production wing and AV-14, not the early demonstrator.
        spec.update(span=21.99,height=4.632,disc=2.90)
        targets.update(engines=21.99*63/267,track=21.99*43/267)
    if k=="an2" and model["meta"].get("tailRise"):
        # PZL An-2 fig. 1.1 shows the fuselage level, not parked.
        # Keep 12.40 as the v2 metre convention and report the complete
        # three-point envelope separately, including the projecting blades.
        theta=model['meta']['tailRise']
        c,s=np.cos(theta),np.sin(theta)
        rot=np.array([[c,-s,0],[s,c,0],[0,0,1]])
        level=xyz@rot
        nose=level[:,0].max()
        values.update(parkedEnvelope=long,parkedHeight=high,
            rearToPropPlane=rotors[0]['pv'][0]*scale-xyz[:,0].min(),
            length=np.ptp(level[:,0]),height=np.ptp(level[:,1]),
            forward=nose-(np.array(other)@rot)[:,0].mean()*scale,
            main=nose-(np.array(main)@rot)[:,0].mean()*scale,
            prop=nose-(np.array(rotors[0]['pv'])@rot)[0]*scale,
            root=nose-(np.vstack(wing)@rot)[:,0].max()*scale)
        # Axle separation is measured on the ground, not along the tilted datum.
        targets.update({metric:x*12.735/277 for metric,x in zip(('forward','main','prop','root'),PROFILE[k][1:])})
        spec.update(length=12.735,height=6.027,span=18.176,base=8.23,disc=3.60)
    if k in ("an22", "an70"):
        check_transports(model, k, scale, values, spec, targets)
    flags = []
    checks = {}
    for field, target in {**targets, **spec}.items():
        actual = values.get(field)
        quoted = field in spec
        limit = (.005 if field in ("length", "span", "height") else .02) * target if quoted else (
            max(.025 * length, .06 * target) if field in ("track", "engines") else .025 * length)
        delta = actual - target if actual is not None else None
        if actual is None or abs(delta) > limit:
            flags.append(field)
        checks[field] = dict(target=round(target, 3), error=round(delta, 3) if delta is not None else None,
                             quoted=quoted, tolerance=round(limit, 3))
    if "disc" in values and not 0.08 * length < values["disc"] < 0.45 * length:
        raise ValueError(f"{k} — inspect propeller hierarchy and dimensions")
    gear = inspect(k, 44, ref["source"], ref["name"])["gear"]
    return dict(id=k, name=ref["name"], source=ref["source"], geometry=gear,
                measurements={m: round(v, 3) for m, v in values.items()}, checks=checks,
                flags=flags, note=NOTES.get(k, ""))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path, nargs="?")
    dest = parser.parse_args().dest
    refs = json.loads((ROOT / "tools/fleet44_references.json").read_bytes())
    rows = [measure(k, ref) for k, ref in refs.items() if k.startswith("an")]
    for r in rows:
        print(r["id"], r["geometry"], *(f"{k}={r['checks'][k]['error']}" for k in r["flags"]))
    if dest:
        dest.write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
