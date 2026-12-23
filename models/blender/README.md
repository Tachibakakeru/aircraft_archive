# Concorde — original Blender educational prototype

`concorde.blend` is the editable source; `../concorde.json` is the existing archive v2 format with optional named articulation channels. No downloaded mesh, airline logo or photographic texture is included. Geometry is an original approximation, not aircraft-manufacturer CAD.

Rebuild from the repository root:

```powershell
blender --background --python-exit-code 1 --python tools/build_concorde_blender.py
python tools/register_concorde_model.py
python tools/make_thumb.py models/concorde.json assets/thumb_concorde.png
python tools/check_model_inventory.py
python tools/check_concorde_model.py
```

Blender uses metres, nose +X and Z up. Export uses nose +X, Y up and normalizes length to 12 archive units. Named mesh objects have `partId` and optional `joint` custom properties. Twelve hinge empties carry independent animation actions between frames 1 (neutral/deployed gear) and 61 (demonstration deflection): nose, six elevons, two rudders and three gear assemblies.

The JSON keeps the existing `surfaces[].pv`, `ax`, `e` representation and adds optional `part`, `channel`, `angle` fields. `controls` supplies translated labels and slider ranges; models without these fields retain the original deploy button behavior.

Known limits: approximate ogival wing and fuselage sections; simplified cabin glazing, intake ramps, engine nozzles and gear bays; visor is a separate mesh attached to the nose, without its independent sliding mechanism. Gear shortening and rotation are illustrative and do not reproduce full hydraulic linkages or door sequencing. Elevon/rudder demonstration angles are not certified operating limits. No horizontal stabilizer is added to this tailless aircraft.

References: [British Airways dimensions](https://www.britishairways.com/content/information/about-ba/history-and-heritage/celebrating-concorde), [Heritage Concorde nose operation](https://www.heritageconcorde.com/nose-and-visor-operations), [Heritage Concorde flight controls](https://www.heritageconcorde.com/concorde-elevons-and-rudder).

## Photo-reference refinement — 2026-09-10

316 meshes / 12 hinges. Revised production-aircraft proportions: forward nose gear,
wing and nacelle longitudinal position, fuselage ground clearance, swept fin and
split rudder. Shape-preserving interpolated shell sections now carry conformal
cabin windows, door outlines and trim. The ogee wing has rounded fixed tips and
six separate elevons; intake shells are tapered and nozzle lips have recessed
interiors instead of solid discs. These are visual approximations, not traced CAD
or accurate simulation mechanisms. Existing visor/gear simplifications still apply.

Visual references inspected (not bundled or used as textures):
- [G-BOAC side photograph, Tony Scruton](https://www.planespotters.net/photo/046614/g-boac-british-airways-bac-concorde-102) — overall stance, cabin and nose.
- [Concorde orthographic views, Julien.scavini, CC BY-SA 3.0](https://commons.wikimedia.org/wiki/File:Concorde_v1.0.png) — comparative proportions and planform, not a pixel-traced mesh.
- [Production Concorde nozzle photograph, Roland Turner, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Concorde_engine_nacelle_detail,_Mus%C3%A9e_de_l%27Air_et_de_l%27Espace,_Le_Bourget,_France._(12599326095).jpg) — paired nozzle lip and recessed interior.

## Retraction and elevon collision correction — 2026-09-10

Current export: 325 meshes, 12 hinge groups. Main bogies and inner pistons translate
0.20 m during the first 30% of the illustrative control travel; the remaining travel
rotates the legs inward. These chosen display values are NOT maintenance rigging
dimensions. Upper braces remain in the longitudinal leg plane. Belly/wing-root bay
fairings contain the stowed mesh, without hiding it. Nose-gear pivot clearance is corrected.
`surfaces[].start` delays rotation; individual `e[].slide` vectors and `slideEnd`
drive local translation before parent rotation. The `.blend` uses matching linear keys.

Elevon groups now lie inside and outside the nacelle span; the nacelle roof bridge is
fixed. Engines do not follow elevon deflection. The regression check samples both
elevon limits and six gear positions, checks lateral clearance from nacelles and
approximate stowed/upper-skin envelopes (not full CAD collision certification).

References: [actual main-gear shortening/inward retraction](https://www.heritageconcorde.com/mainlandinggear),
[engine mountings on fixed wing structure](https://www.heritageconcorde.com/airframe-structure/1000).

# Boeing 747-400 LCF Dreamlifter — original Blender educational prototype (trial v2, 2026-11-15)

`dreamlifter.blend` is the editable source; `../dreamlifter.json` is the archive v2 export. No downloaded mesh,
logo or photographic texture is included; geometry is an original approximation, not Boeing CAD.

```powershell
& 'D:/blender.exe' --background --python-exit-code 1 --python tools/build_dreamlifter_blender.py
python tools/make_thumb.py models/dreamlifter.json assets/thumb_dreamlifter.png
python tools/check_model_inventory.py
python tools/check_dreamlifter_model.py
& 'D:/blender.exe' -b models/blender/dreamlifter.blend --python-exit-code 1 --python tools/check_gear_clearance_blender.py
```

Built with Blender 5.2.1 LTS, sharing the Concorde helper functions. Metres, nose +X, Z up, port +Y, ground z = 0;
export normalises length (71.68 m) to 12 units. Published figures used: length 71.68 m, span 64.4 m,
height 21.54 m, cargo hold diameter 8.38 m, stabilizer span 22.17 m, 747-400 engine stations and gear layout.

Trial v1 baseline (193 meshes and 64 hinges). V2 and later refinements follow this table.

| Channel | Hinges | Notes |
|---|---|---|
| `flaps` | 4 | inboard/outboard Fowler flaps, 30° with 1.15 m aft travel (triple-slotted flap shown as one panel) |
| `slats` | 28 | 3 Krueger + 11 variable-camber Krueger panels per wing, folding out from the lower skin |
| `spoilers` | 12 | 6 per wing, 45° |
| `ailerons` | 4 | inboard high-speed + outboard, left/right opposite, ±20° |
| `elevators` | 4 | inboard/outboard each side, ±22° |
| `rudder` | 2 | upper/lower, ±25° |
| `gear` | 7 | nose (forward), 2 wing gear (inboard), 2 body gear (forward) + 2 nested truck-levelling joints; 18 wheels |
| `swingtail` | 3 | aft fuselage, fin and stabilizer share the port-side hinge line, 93° |

New optional v2 field `surfaces[].parent`: a hinge can hang from another hinge (rudder and elevators ride on the
swing tail; body-gear trucks stay level while the leg swings). The viewer's takeoff demo now also drives
`flaps`/`slats` slider channels.

Known limits of this trial: fuselage is a convex double-lobe hull (no crease detail, no cargo-loader fittings);
the tail support is ground equipment and is not modelled; gear doors move together with the gear rather than in
sequence; Krueger linkage, gear retraction angles and the 93° tail swing are illustrative, not rigging data; livery is a neutral
white/blue scheme without logos. The span follows Boeing's published 64.4 m.

References (dimensions only, nothing bundled): Boeing published Dreamlifter figures already recorded in `data/dreamlifter.json`, and general 747-400 airport-planning dimensions. Trial v2 was compared by eye against Boeing Images catalogue photos (BI224697 in-flight render, BI223381 in flight) and Wikimedia Commons files `B747 LCF.JPG`, `Boeing 747-400(LCF) Dreamlifter.jpg` and the three-view `Boeing 747 LCF Dreamlifter.jpg`; stations were measured from those in a browser and no image is bundled. v2 changes: blunt hold dome starting 9.6 m aft of the nose, swing break at 48.5 m, tail cone ending at 69.0 m with the fin tip overhanging to 71.68 m, re-stationed fin and stabilizer, two port-side hinge fairings, triple-slotted flaps, flap-track fairings, gear doors, blue nacelles, no cheat line. Re-check these sources before refining the shape.

## Dreamlifter gear sequence (2026-11-16)

251 meshes and 82 hinges. The wing wheel-well doors have inboard and outer leaves with a nested hinge, following the configuration illustrated in the [UK AAIB investigation, figure 8](https://assets.publishing.service.gov.uk/media/56162bc040f0b6585f000005/Boeing_747-443_G-VROM_10-15.pdf). The wing doors fold clear before the legs swing. The wing, body and nose doors close after the gear is stowed. `surfaces[].motion` stores ordered pairs of slider progress and angle multiplier. Blender and the viewer use the same linear interpolation between those pairs. The hinge positions and door timing are approximated for display.

## Airbus A321neo Cabin Flex / CFM LEAP-1A v5 (2026-11-17)

`a321neo.blend` is the editable source and `../a321n.json` is the website export. The geometry depicts one Cabin Flex exit layout with LEAP-1A nacelles. It measures 44.51 m long, 35.80 m across and 11.76 m tall in the model's standing attitude, with 16.90 m between the nose and main axles and a 7.59 m main-gear track. V2 narrows the outer wing, replaces the wingtip extrusion with a tapered Sharklet loft (2.4 m from root chord line to tip chord line), and rounds the cabin windows.

The nine sliders cover flaps, slats, spoilers, ailerons, elevators, rudder, stabilizer trim, landing gear and thrust reverser sleeves. The nose gear folds forward 92° and the two main assemblies fold inboard 80.5° using the Airbus planning drawings. The wheel wells are cut into the shell and the doors remain open during wheel travel. Each wing has three flap-track fairings with fixed forward shells and aft shells that move with their respective main flap elements. The test samples 401 poses for wheel-to-skin, door-to-gear and flap-to-fairing intersections, then checks the stowed wheels from below. Bay liners, linkages and control-surface deflections are educational approximations. Cabin and cargo doors are exterior outlines.

V3 uses the Lufthansa A321neo side profile to reduce the vertical fin chord and rebuild its tip and root fillet. The nose loft, radome seam and six glass panes are aligned to front and side reference views. The forward windscreen outline is projected from the front elevation so the mullion stays narrow and the lower edges stay aligned. The aileron, elevator and rudder calls now convert the intended 23° or 27° display limits to radians. The Blender check verifies the resulting hinge angles at full travel.

V4 adds smoothly blended fixed wing-root skin over both main wheel wells and two sequenced outer doors that close the remaining sections of the underside. The outer doors are hinged at the aft edge for clearance in this educational rig. The 401-pose check now includes main door pairs and confirms external coverage above and below the stowed wells.

```powershell
& 'D:/blender.exe' -b --python-exit-code 1 --python tools/build_a321neo_blender.py
& 'D:/blender.exe' -b models/blender/a321neo.blend --python-exit-code 1 --python tools/check_gear_clearance_blender.py
python tools/make_thumb.py models/a321n.json assets/thumb_a321n.png
python tools/check_model_inventory.py
```

References: [Airbus A321 airport planning, sections 2-2, 2-3 and 2-9](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A321_20250715.pdf), [Airbus Sharklet dimensions](https://www.airbus.com/en/newsroom/press-releases/2016-10-frontier-airlines-takes-delivery-of-its-first-a320neo), [Airbus Cabin Flex exit layout](https://www.airbus.com/en/newsroom/news/2017-11-quick-news-dubai-airshow-november-edition), [Airbus A321neo and A321XLR flap differences](https://www.airbus.com/en/newsroom/stories/2022-09-the-only-way-is-up-flight-testing-the-a321xlr-gathers-pace), [Airbus gear-down photograph](https://www.airbus.com/sites/g/files/jlcbta136/files/db69eed7ea79cf01847510686026391b_EN-American-Airlines-receives-first-A321neo.pdf), [CFM LEAP-1A underside photograph](https://www.cfmaeroengines.com/press-articles/american-airlines-selects-cfm-engines-and-services-for-airbus-a321neo-fleet-expansion).

V3 references: [Lufthansa A321neo side profile and dimensions](https://www.lufthansa.com/fi/en/32q), the frontal photo provided by the user, and the A321neo windshield photos attributed in `data/a321n.json`.

## Engine rotation (2026-11-17)

The editable models and GLB demonstrations include two LEAP-1A fan rotors on A321neo, four PW4062 fan rotors on Dreamlifter and four recessed Olympus 593 compressor rotors on Concorde. Each rotor has its own pivot. Fan and compressor blade geometry and playback speeds are illustrative.

The website export records the demonstration rate in optional `surfaces[].rpm`. The viewer drives the rotation independently of flight-control sliders. The `.blend` timeline and portable GLB clip also animate the pivots.

References: [CFM LEAP](https://www.cfmaeroengines.com/leap), [Pratt & Whitney PW4062](https://app.prattwhitney.com/2013-12-20-Pratt-Whitney-Boeing-Celebrate-Delivery-of-First-PW4062-Engines-for-KC-46-Tankers), [Olympus 593 compressor modules](https://ntrl.ntis.gov/NTRL/dashboard/searchResults/titleDetail/N9311061.xhtml).

## Dreamlifter opening fan cowls (2026-11-17)

Each PW4062 has two fan cowl panels that open on longitudinal upper hinges. The 52° display travel reveals a simplified fan case, flanges and service lines. The Dreamlifter viewer's `fan_cowl` slider drives all eight panels. The Blender source and GLB clip retain the hinge animations.

Reference for PW4000-series fan cowl construction: [Boeing nacelle description and drawings](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=NTSB+Submission+UAL+N772UA_Boeing_docket-Rel.pdf&ID=16001237).

## Portable files

`../glb/concorde.glb`, `../glb/dreamlifter.glb`, and `../glb/a321neo.glb` are binary glTF 2.0 exports from their editable Blender sources. Each retains named mesh parts, materials, hinge transforms, and one baked demonstration clip. Each `.blend` is the master for editing geometry or individual articulation actions. Rebuild a portable file from the repository root:

```powershell
& 'D:/blender.exe' -b models/blender/a321neo.blend --python-exit-code 1 --python tools/export_blender_glb.py
```
## An-225 可動模型（2026-11-28）

外部網格及 UV 貼圖來自 Lee Elliott 的 FlightGear An-225，動畫設定來自 Herbert Wagner 等人。重建以 [FGMEMBERS/AN-225 的 57bd3c2](https://github.com/FGMEMBERS/AN-225/tree/57bd3c2c9b3e5b47e96c18fe7e1a9cc73c9719a4) 為準。保留上游 COPYING（GPL v2）；AN-225-Mrija.xml 的檔頭另載 GPL v3 或更新版本。本站分割可動機鼻與反推套筒，加入展示用貨艙、支撐腳與坡道。網站、Blender、GLB 都使用同一套分件與鉸鏈。

尺寸依[安托諾夫歷史型錄](https://www.antonov.com/en/history/an-225-mriya)的機長 84 m、翼展 88.4 m、機高 18.2 m 校準。[安托諾夫航空裝載手冊](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1)的尺寸圖另列機高 18.1 m，並說明機鼻上掀、前架跪姿、前方坡道的裝載方式。模型保留雙前架、每側七組雙輪主架、雙垂尾、每側四段後緣襟翼及六具 D-18T 引擎。[實機裝載照片](https://www.aviationwa.org.au/aircraft-photos-movements/2016-2/antonov-an-225-mriya-visits-perth-and-australia-for-the-first-time-15-17-may-2016/)可辨識機首支撐。前緣增升面、擾流板及部分舵面沿用上游聯動分組。反推套筒、坡道伸展、風扇展示轉速、鉸鏈與輪艙門曲線為視覺近似，尚無原廠逐部件行程資料。機輪與門片在直線收放的抽樣檢查，不代表所有相鄰網格的工程干涉驗證。

重建方式（第一個參數為該版 FlightGear 專案的本機路徑）

~~~powershell
python tools/build_an225.py <FlightGear-AN-225>
python tools/check_an225_model.py
& 'D:/blender.exe' -b --factory-startup --python-exit-code 1 --python tools/check_an225_clearance_blender.py
& 'D:/blender.exe' -b --factory-startup --python-exit-code 1 --python tools/build_an225_blender.py
~~~

最後一個指令產生含貼圖與分件鉸鏈的 an225.blend 和 an225.glb。時間軸先展示飛行操縱面與起落架，再展示地面裝載。網頁可分別操作各通道。

An-225 六具 D-18T 各建 33 片扭轉風扇葉片，幾何配合既有進氣道口徑。金屬前緣與中心整流錐隨轉子轉動，後方暗面固定。[實機特寫](https://commons.wikimedia.org/wiki/File:D-18T_-_Antonov_An-225.JPG)；[葉片數參考](https://nzdr.ru/data/media/biblio/voentech/ychebnikiav597.pdf)。葉型、厚度與間隙為展示近似。

## Lockheed C-5M Super Galaxy（2026-12-01）

原創幾何採公尺建模，三軸包圍盒為長 75.30、寬 67.89、高 19.84 公尺。高翼具下反角，T 尾可調配平，升降舵掛於安定面。M 型四具 CF6-80C2-L1F 的進氣道內建獨立風扇與整流錐，另有風扇罩與滑動反推套筒。[美國空軍規格](https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104492/c-5m-super-galaxy/) · [原廠機型圖冊](https://www.lockheedmartin.com/content/dam/lockheed-martin/aero/documents/c5/c5_brochure_m11-1132343b.pdf) · [美方配平致動器說明](https://sam.gov/opp/665992b20c574c08afefa6a095325359/view)

四輪鼻架加上四組六輪主架。每組主架前軸兩輪、後軸四輪，收放時先轉輪架、再向內折收，輪艙門最後合攏。裝卸滑桿連動機身水平下降、機鼻上掀、尾部雙瓣門、兩端坡道與後坡道延伸段。保留貫通貨艙與頂層駕駛艙。[主輪照片與機構說明](https://www.dvidshub.net/image/6664821/60amxs-maintainers-service-c-5m-super-galaxy) · [機鼻導引機構實拍](https://www.amc.af.mil/News/Photos/igphoto/2002067909/)

截面站位、門鉸鏈、風扇葉型與轉速、舵面行程及跪姿下降量為視覺展示近似；裝卸展示採水平跪姿。可分別控制升力裝置、操縱面、起落架及引擎。Blender 與 GLB 時間軸先示範飛行操縱、再示範地面裝卸。

```powershell
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/build_c5m_blender.py
& 'D:/blender.exe' -b models/blender/c5m.blend --python-exit-code 1 -P tools/check_c5m_blender.py
python tools/make_thumb.py models/c5m.json assets/thumb_c5m.png
python tools/check_model_inventory.py
python tools/build_silhouettes.py
```

C-5M 的五座輪艙採同一截面網格分出艙口與四片折門，門片以完全閉合的曲面反算張開姿態。襟翼滑軌整流罩分固定前段與可動後段，兩段由導軌連接。前緣縫翼在引擎吊架處以固定前緣銜接。回歸檢查包含 20 片門的每條外邊與鄰接曲面吻合（容差 1 mm），以及襟／縫翼每 1% 行程的幾何干涉。

## Airbus A350-900 駕駛艙第一版

獨立的艙內模型。Blender 原檔為 `a359-cockpit.blend`，網頁使用 `../glb/a359-cockpit.glb`。從機型頁的「駕駛艙 3D」進入，可查看全座艙、前方跑道、中央台、頂板及兩側操縱台。

六面大型顯示器的數量與外側、中央下方位置依 [Airbus 座艙介紹](https://www.airbus.com/en/products-services/commercial-aircraft/cockpits)及[原廠 A350 顯示器說明](https://www.airbus.com/en/newsroom/press-releases/2019-12-airbus-begins-deliveries-of-first-a350-xwbs-with-touchscreen)。前面板、雙鍵盤、側桿與操縱台的相對位置另比對[圖鑑既有座艙實拍](../../assets/reference/a359/cockpit.jpg)。以公尺估算內裝比例，重繪螢幕及頂板圖例；開關布置與螢幕數值屬展示近似。

從專案根目錄執行 `& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_a359_cockpit_blender.py`。腳本用 PATH 的 Python 及 Pillow 產生貼圖，封裝進 Blender 與 GLB，並輸出座艙預覽圖。兩支側桿、兩支推力桿、襟翼與減速板手柄、四個踏板各自獨立，可在下一階段校正轉軸與行程。

### A350-900 座艙第二版

遮光罩的中央隆起、飛控面板與兩側 EFIS、座椅背殼、中央台的鍵盤與無線電面板依 [Airbus／ICAO 簡報第 60 頁](https://www.icao.int/sites/default/files/sp-files/ESAF/Documents/meetings/2017/AFI%20FOSAS%202017/Day%201%20Docs/Day_1_2_Airbuspihlo.pdf#page=60) 及 [F-WWYB 實機照片（Joao Carlos Medau）](https://commons.wikimedia.org/wiki/File:Airbus_A-350_XWB_F-WWYB_cockpit_view.jpg) 調整。[Airbus 顯示器說明](https://www.airbus.com/en/newsroom/press-releases/2019-12-airbus-begins-deliveries-of-first-a350-xwbs-with-touchscreen) 用於核對 KCCU 鍵盤與軌跡球，[iniBuilds 的 A350 公開展示](https://www.youtube.com/watch?v=3cjLdfEfTow&t=171s) 作模擬器次要對照。模型、航電示意圖及座布紋理均自行製作。面板分區、文字密度和比例用於展示，具體開關和顯示組態會因設備而異。模型保持靜態分件。

頂板細修依 [Airbus A350-900 ARFC，第二頁圖 A–D](https://www.airbus.com/sites/g/files/jlcbta136/files/2021-11/Airbus-Commercial-Aircraft-ARFC-350_900.pdf#page=2)，自製分區面板、三個防護蓋、電源按鍵及燈光撥桿。此版為選取部件的視覺重建。機長側台包含凹槽、側桿、轉向手柄與穿孔面板，預覽提供頂板及側台近景。

### A350-900 窗外全景與操縱件

以 Blender 背景模式執行 `tools/build_a359_airfield.py` 可重建 `assets/a359-airfield.jpg`，接著執行座艙腳本即可更新模型與預渲染圖。虛構機場以離地 5.4 公尺的固定視點渲染成全景，座艙內旋轉時有完整環景；移動鏡頭時遠景沒有視差。可攜 GLB 包含座艙及六段獨立動畫，網站另外載入窗外全景。

前推推力桿從 IDLE 到 TOGA 的展示總行程為 66°。每支側桿分為俯仰 ±16° 和橫滾 ±20° 兩層局部轉軸。這些角度用於模型限位，尚無型號維修資料驗證。第 0 至 24 格對應滑桿全行程，第 25 格保持端點。百分比表示手柄行程。左右操縱件可同時設定，航電讀數維持靜態。

### A350-900 外部可動模型與座艙儀表

外部沿用 [Flightradar24 A350 原始模型](https://github.com/Flightradar24/fr24-3d-models) 與材質，衍生模型沿用 GPL-2.0。座艙內裝另行建模。十個輪胎的配置與尺寸依 [Airbus A350 機場規劃手冊 §2-14](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-02/Airbus-Commercial-Aircraft-AC-A350-900-1000.pdf#page=194)。輪組、襟縫翼、配平、反推與整流罩的鉸鏈及行程為展示近似。

1. 將 FR24 來源放在 `models_src/a359.glb`，執行 `python tools/build_a359.py` 重建站內 JSON。
2. 執行 `D:/blender.exe -b -P tools/build_an225_blender.py -- a359` 輸出 `models/blender/a359.blend` 與 `models/glb/a359.glb`。
3. 執行 `D:/blender.exe -b -P tools/check_an225_clearance_blender.py -- a359`，抽樣 101 個姿態，檢查輪胎對艙門、固定外殼與輪艙襯板。
4. 網站座艙提供同步及獨立推力、兩支側桿的俯仰／橫滾、雙發示意 N1 和機輪、襟翼、縫翼狀態。推力桿行程與 N1 分別顯示。動態儀表由網頁產生，可攜座艙 GLB 保留基礎儀表貼圖與手柄動畫。

A350-900 的六處襟翼滑軌各有固定前罩與獨立後罩鉸鏈。重建後以 `blender -b --python-exit-code 1 -P tools/check_a359_flap_clearance.py` 檢查翼面與整流罩、前後罩交界。外部模型的鉸點與行程依網格淨空校準，屬展示用近似。

## ATR 72-600 客機外部模型

機身、材質和部分舵面取自 FlightGear ATR 72-500 客機。本站依 ATR 72-600 的外部比例重設槳盤、輪距及控制面，重作機腹輪艙、艙門、襟翼滑軌前後罩、翼面開口與配平片。原作者為 Narendran Muraleedharan、Donald Belcham、Dwayne Gable、Oliver (ot-666) 與 camelon。本模型、貼圖及其匯出檔沿用 GPL v3，授權全文在同目錄的 COPYING-ATR72.txt。[上游版本及授權](https://github.com/FGMEMBERS/ATR72/tree/8ad22e6490293b90660bc442cfd110860d18d61a)

- 外形依長 27.166 m、翼展 27.05 m、高 7.65 m 建立。兩具六葉槳直徑 3.93 m，兩軸相距 8.10 m。比對 Air Corsica 的 PW127XT-M 實機照片、高翼與短艙的相對位置及 T 尾輪廓。[ATR 規格表](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf)、[原廠型錄](https://www.atr-aircraft.com/wp-content/uploads/2020/07/2018_06_atr_72_marketing_booklet_153.pdf)、[交機實拍](https://www.atr-aircraft.com/presspost/atr-delivers-first-atr-72-600-to-air-corsica-with-brand-new-pw127xt-engine/)
- 飛控採 ATR 72-212A 型別資料表第 10 頁所列機械行程。副翼 ±14°，同側上偏超過 2.5° 時帶動擾流板，最大 57°。升降舵上偏 23°、下偏 13°，方向舵 ±27°。起飛示範使用 15°，襟翼網格最大偏轉取資料表的 33°。操縱桿百分比表示展示行程。配平可分別操作左副翼、兩側升降舵及方向舵。[日本民航局型別資料表](https://asims.cab.mlit.go.jp/fsdb/a_katashikisyoumei.nsf/6b3e09b1290c32b7492574fd0029b17c/34d28828b5d6793249257c0f0033a32a/%24FILE/JCAB%20TCDS-ATR42%2672%20Revision%203.pdf#page=10)
- 地面操作包括後登機梯、前貨艙門、可拆尾撐與前輪 ±60° 轉向。右發可單獨煞停螺旋槳。轉速採適合螢幕辨識的展示速度。安裝尾撐以顯示／移除設備呈現。短艙內部、液壓連桿、門鎖及飛行載荷下的彈性變形未經原廠機構圖校準，五面 LCD 為外部模型內的簡化造型。[飛機系統說明](https://crewserver1.piac.com.pk/Documents/Manual/ATR72/PK1.AC.75.L.SI.full.Rev1.0.pdf#page=85)、[地勤手冊](https://crewserver1.piac.com.pk/Documents/Manual/ATR72/PK1.GHM.75.L.SI.full.Rev2.0.pdf#page=68)

從專案根目錄重建，將最後的來源路徑換成上游指定版本的本機 checkout（需保留 Models 目錄）。Python 需要 NumPy 及 Pillow。

```powershell
python tools/build_atr72.py D:/sources/ATR72
blender -b --python-exit-code 1 -P tools/check_atr72_blender.py
blender -b --python-exit-code 1 -P tools/build_an225_blender.py -- atr72
python tools/make_thumb.py models/atr72.json assets/thumb_atr72.png
python tools/build_silhouettes.py
python tools/check_model_inventory.py
```

網站使用 models/atr72.json 和 assets/atr72-airframe.jpg。可編輯的 atr72.blend 以及 models/glb/atr72.glb 均內嵌貼圖、物件階層與示範動畫。測試以匯出的站內網格抽樣，涵蓋輪胎與艙門、輪艙、襟翼與八組整流罩、飛控與固定翼面、配平片與母舵面、槳葉變距與地面淨空。
## Embraer E195-E2

原創外部展示模型，機長 41.60 m，翼展 35.12 m。機鼻至前輪 4.55 m，軸距 15.71 m，主輪輪距 6.73 m。轉向滑桿全行程對應左右各 76°。輪組、吊架和翼尖站位由三視圖定位，貨艙門開口分前、後兩種尺寸。[Embraer 機場規劃手冊，圖 2.2、表 2.8 及第 4.2 節](https://www.embraer.com/media/vmsjxvk5/e-jets-e2_apm_e-jetse2.pdf) · [IATA 貨艙門淨尺寸，附錄一](https://www.iata.org/contentassets/7b3762815ac44a10b83ccf5560c1b308/iata-guidance-on-the-transport-of-mobility-aids-final-feb2023.pdf#page=35)

PW1900G 的風扇外徑依 73 英吋建立。引擎維修罩與反推套筒分開，吊架上方的結構固定。主輪收入機腹，內側輪艙門在收輪前打開、收妥後關閉。客艙與勤務門共用一組控制，前後貨艙門各自可操作。翼上緊急出口以固定外觀表示。門臂、飛控鉸鏈與襟翼滑軌行程是展示近似值，引擎轉速採便於辨認扇葉的展示速度。[Pratt & Whitney 引擎規格](https://prd-sc102-cdn.rtx.com/-/media/pw/newsroom/collateral/documents/commercial-engines/pw_gtf_pc_pw1900g.pdf) · [E195-E2 實機外觀及貨艙照片](https://www.16right.com/news/Embraer-E195-E2-AsiaPac-Sales-Demonstration-Tour-2019)

從專案根目錄重建及驗證：

```sh
blender -b --python-exit-code 1 -P tools/build_e195e2_blender.py
blender -b models/blender/e195e2.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
blender -b models/blender/e195e2.blend --python-exit-code 1 -P tools/export_blender_glb.py
python tools/make_thumb.py models/e195e2.json assets/thumb_e195e2.png
```

Blender／GLB 的第 1–61 格展示收輪與飛控，第 61–121 格復位，第 121–181 格展示地面開艙和前輪轉向。網站可自由調整各滑桿。驗證涵蓋示範動畫、獨立的正負舵面行程、相鄰部件組合，以及收輪後六個方向的遮蔽。

駕駛艙前風擋與兩側滑窗依 [E195-E2 實機側面近照](https://asds-media.com/photos/embraer-e195-e2-m2836) 重建。窗角、斜窗柱與密封邊依照片估形。檢查腳本也驗證左右鏡像、側窗寬高與玻璃對機鼻外殼的淨空。

### 舊機型地勤門、引擎罩與滑行

八型依 E195-E2 的分件方式沿用原本機體的蒙皮、座標與部位分類。艙門打開後可見門框和局部內襯，客艙座椅與整套裝載設備未建模。展示支點、開度與滑行轉速依模型淨空和可辨識度設定。

| 機型 | 新增控制與幾何 |
|---|---|
| A321 | 八扇客艙／勤務門、前後貨艙、風扇罩、兩具轉子、反推套筒、獨立翼面與尾翼配平。六組滑軌後罩跟隨襟翼。 |
| A321neo | 六扇客艙／勤務門、前後貨艙、內開散裝行李艙、風扇罩。保留固定翼上出口。 |
| A350-900 | 八扇客艙／勤務門、前後貨艙及左側散裝行李艙。 |
| ATR 72-600 | 右後勤務門也通往後行李區，兩具渦槳引擎各有兩片維修罩。[ATR 後貨艙裝載輔助系統](https://www.atr-aircraft.com/wp-content/uploads/2023/07/External-Change-Catalogue-Issue04June2023.pdf#page=39) |
| An-225 | 左側機組入口、十二片風扇罩連同塗裝條紋一起移動，跟隨機身跪姿。 |
| Dreamlifter | 機組門、前後下貨艙、四具反推套筒、隨擺尾移動的水平尾翼配平，調整八組滑軌前後罩。[波音下貨艙資料](https://downloads.regulations.gov/FAA-2012-0455-0004/attachment_1.pdf) |
| C-5M | 增加機組入口，原有前後貨艙、跪姿與坡道由裝載控制操作。 |
| 協和號 | 客艙與勤務門、後貨艙、機腹行李艙、檢修門、四具引擎各一對反推斗。 |

A321、A321neo、Dreamlifter、協和號的前輪可轉向，機輪依輪軸獨立旋轉。站內 `surfaces[].travel` 表示鉸鏈依自身控制量在母座標系的平移。`surfaces[].slide` 則隨母鉸鏈的行程平移，例如協和號主輪收起時先縮短支柱，同時移動旋轉中心。舊版 `e[].slide` 仍在旋轉後的局部座標系運作。

協和號兩個客艙入口與四個勤務入口共用滑桿，機腹行李門向內上方開啟。兩座 Olympus 短艙底部各有四片檢修門。門片數量與啟閉方向取自機型資料，鉸鏈支點、展示角度及艙口內襯依站內網格近似。艙內呈現開口與內襯深度。 [客艙與勤務門](https://www.heritageconcorde.com/concorde-fuselage-doors) · [機腹行李艙](https://www.heritageconcorde.com/concorde-lower-baggage-compartment) · [Olympus 短艙](https://www.heritageconcorde.com/concorde-olympus-593-mk610-engines) · [Airbus A321 地勤圖](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A321_20250715.pdf)

先用各機型原有工具產生相符的基礎 JSON 與 Blender 場景，再執行後處理。若基礎檔放在另一份目錄，可將 SKY_GROUND_BASE 指向其根目錄，保留 models/ 與 models/blender/ 的相對位置。輸出一律在目前專案。A321 可攜來源與 GLB 的檔名為 a321_gear，A321neo 為 a321neo。

```sh
blender -b --python-exit-code 1 -P tools/add_ground_access.py -- a321 a321n a359 concorde dreamlifter atr72 an225 c5m
blender -b --python-exit-code 1 -P tools/check_ground_access.py -- a321 a321n a359 concorde dreamlifter atr72 an225 c5m
```

檢查器讀取實際匯出的 JSON，以 101 個位置檢查新增門板、鉸臂與反推件對固定結構和相鄰部件的交疊。再分別開啟 Blender 和 GLB，將門件關閉、半開、全開、半關和復位時的外接框與站內網格比對，並核對新增反推件的兩端位置、輪軸收放、轉向及旋轉。原動畫停在收輪姿態的機型，先沿原有關鍵影格回到停機狀態才開始地勤展示。

## A320neo LEAP-1A（a320n）

依 [Airbus A320 機場規劃手冊 2026-07 第 48–49 頁](https://mediaassets.airbus.com/pm_38_916_916266-iujedqawwy.pdf?fileName=aca32001-jul-2026-2.pdf#page=48) 及 [第 80 頁門位圖](https://mediaassets.airbus.com/pm_38_916_916266-iujedqawwy.pdf?fileName=aca32001-jul-2026-2.pdf#page=80) 調整機身、鯊鰭翼尖、主輪與門位。長 37.57 m，翼展 35.80 m，高 11.76 m，軸距 12.64 m，主輪距 7.59 m。引擎參考 [CFM LEAP](https://www.cfmaeroengines.com/leap) 與圖鑑的實機外觀照，採用 LEAP-1A。部位頁的 PW1100G-JM 與 A320ceo 座艙照片僅供家族比較。

從專案根目錄在 PowerShell 依序執行，每一步成功後再往下做。前兩步都要保留機型參數，第二步完成後才有含地勤部件的網站、Blender、GLB 三份成品。

```powershell
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_a321neo_blender.py -- a320n
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/add_ground_access.py -- a320n
& D:\blender.exe -b models/blender/a320neo.blend --python-exit-code 1 -P tools/check_gear_clearance_blender.py
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_ground_access.py -- a320n
python -X utf8 tools/make_thumb.py models/a320n.json assets/thumb_a320n.png
python tools/build_silhouettes.py
python tools/check_model_inventory.py
```

- 成品為 models/a320n.json、models/blender/a320neo.blend、models/glb/a320neo.glb。以 16 個控制通道與兩具獨立風扇呈現，網站另提供共用引擎轉速。
- 以 401 個姿態檢查起落架與飛控周圍的淨空，另以 101 個姿態驗證地勤部件。更動吊架時須重查縫翼和反推套筒。修改襟翼時須重查固定前罩、活動後罩及滑軌。
- 四扇客艙門、前後貨艙門、散裝行李艙門與四片風扇整流罩可開啟。翼上逃生口固定。機內僅局部表現門框、艙口和內襯，未建完整內裝。機構、開啟角度、轉速與時序是展示用近似值。

## A319neo LEAP-1A（a319n）

- 依 [Airbus 機型尺寸表](https://www.airbus.com/sites/g/files/jlcbta136/files/2022-02/Airbus-family-figures-booklet.pdf#page=12) 和 [A319 機場規劃手冊，第 46–47 頁](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf#page=46) 設定長 33.84 m、翼展 35.80 m、高 11.76 m、軸距 11.04 m、主輪距 7.59 m。A320neo 的機翼位置向前調整 1.60 m，尾段向前調整 3.73 m。LEAP-1A 進氣口距機鼻 9.54 m、距中線 5.75 m。
- 依 [第 64 頁雙艙等布局](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf#page=64)、[第 74–80 頁門位與開口](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf#page=74) 和圖鑑 overview.jpg，保留每側 13.68 m 的翼上出口，省略 12.83 m 的選配出口。客艙門中心採 5.04 與 25.81 m，前後貨艙採門位總圖的 8.16 與 20.56 m，未裝獨立散裝艙門。
- 每片縫翼有兩根隨行滑軌。以兩組獨立平移結構示意滑軌伸縮，避免直接跟隨縫翼旋轉而穿出翼面。滑軌形狀與行程、鉸鏈、扇葉轉速及外殼曲面為展示近似。翼上出口固定，艙內只建艙口周圍結構。

在專案根目錄依序執行，前兩步都需指定 a319n。

```powershell
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_a321neo_blender.py -- a319n
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/add_ground_access.py -- a319n
& D:\blender.exe -b models/blender/a319neo.blend --python-exit-code 1 -P tools/check_gear_clearance_blender.py
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_ground_access.py -- a319n
python -X utf8 tools/make_thumb.py models/a319n.json assets/thumb_a319n.png
python tools/build_silhouettes.py
python tools/check_model_inventory.py
```

產物為 models/a319n.json、models/blender/a319neo.blend 與 models/glb/a319neo.glb。滑軌兩端在 401 個姿態逐一對縫翼與翼盒上下表面做射線測量，並檢查與吊架、套筒、整流罩及襟翼的干涉。地勤部件另查 101 個位置。網站以 15 個控制通道另加引擎轉速，共 16 項操作。

## Airbus A321XLR · LEAP-1A

本站原創展示模型，沿用 A320neo 家族的 Blender 產生器。未使用原廠 CAD、貼圖或商標。網站檔 `models/a321xlr.json`、Blender 檔 `models/blender/a321xlr.blend`、動畫檔 `models/glb/a321xlr.glb`。建模與地勤分件兩步須依序執行。從專案根目錄執行下列 PowerShell 指令。

```powershell
& D:lender.exe -b --factory-startup --python-exit-code 1 -P tools/build_a321neo_blender.py -- a321xlr
& D:lender.exe -b --factory-startup --python-exit-code 1 -P tools/add_ground_access.py -- a321xlr
& D:lender.exe -b models/blender/a321xlr.blend --python-exit-code 1 -P tools/check_gear_clearance_blender.py
& D:lender.exe -b --factory-startup --python-exit-code 1 -P tools/check_ground_access.py -- a321xlr
python tools/make_thumb.py models/a321xlr.json assets/thumb_a321xlr.png
python tools/build_silhouettes.py
python tools/check_model_inventory.py
```

- 依 [Airbus A320 Family Facts and Figures](https://mediaassets.airbus.com/pm_38_914_914157-tlwvtuuhjj.pdf?fileName=airbus-a320-family-facts-and-figures-june-2026.pdf#page=5) 及 [AC A321 2026 年 7 月版](https://mediaassets.airbus.com/pm_38_916_916230-7u6neg4lfg.pdf?fileName=aca32101-jul-2026.pdf#page=73) PDF 頁 73–74、107、116、137、420，機長 44.51 m、翼展 35.80 m、機高 11.76 m、軸距 16.90 m、主輪距 7.59 m。主輪採 1270 × 455 R22，前輪採 30 × 8.8 R15 的未受壓標稱尺寸。機體採本站 F-WXLR 照片所示的雙翼上出口配置，艙門中心按第 116 頁全機站位圖定位。
- [Airbus 試飛資料](https://www.airbus.com/en/newsroom/stories/2022-09-the-only-way-is-up-flight-testing-the-a321xlr-gathers-pace) 說明內側改為單縫襟翼，本模型外側保留雙縫。含 20 根活動縫翼導軌、6 組分段襟翼滑軌整流罩、兩具可旋轉風扇、反推套筒、風扇整流罩、6 扇客艙與勤務門、3 扇貨艙門。401 姿態檢查涵蓋輪艙門、輪胎對外殼、油箱對輪組、襟翼間與整流罩等，地勤動作另抽樣 101 姿態。
- [後中央油箱 RCT 原廠說明](https://www.airbus.com/en/newsroom/stories/2020-07-first-metal-cut-for-the-first-a321xlrs-rear-centre-tank-at-airbus)。建模以主輪艙與後貨艙間的機身下半部概略表示，12,900 L 為原廠容量。藍色透視是網站解說效果。Blender 與 GLB 保留外殼內的獨立網格。未建油箱內部、完整客艙與貨艙內裝。翼上出口固定，翼身整流罩輪廓、機輪樞軸、襟翼行程及地勤時序為展示近似。

## E190-E2、ATR 72-600F 與 737 MAX（2026-12-22）

- **E190-E2**。按 [Embraer APM 5824 圖 2.1](https://www.embraer.com/media/vmsjxvk5/e-jets-e2_apm_e-jetse2.pdf#page=20) 建立長 36.33 m、翼展 33.72 m、機高 10.72 m 的機身，主輪軸距 12.77 m、輪距 6.73 m。相對 E195-E2 分別縮短翼前、翼後及翼尖，每側一扇翼上出口。兩款 E2 共用新的內輪艙門樞軸高度。E190-E2 新增 16 根活動縫翼導軌。
- **ATR 72-600F**。適用本文件 ATR 72-600 段所列的 FlightGear 作者、GPL-3.0 授權及來源。以站內客機版和共用的 atr72-airframe.jpg 為基礎，移除客窗，重做兩側蒙皮，放大左前門，加裝滾輪、貨盤、貨物及束帶。門寬依 [ATR 貨機介紹](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-72-600f-freighter/) 取 2.95 m，垂直淨高示意 1.80 m。門弧沿用客機截面，保留機組登機梯、勤務門，貨盤為固定展示物。
- **737 MAX**。原創幾何，按 [Boeing D6-38A004 Rev K §2.2、2.3、2.7](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf#page=25) 建立 737-7、737-8 和 737-9，採含水平尾翼全長 35.56／39.47／42.11 m，軸距 13.36／15.60／17.17 m，翼展均 35.92 m。使用 [LEAP-1B](https://www.safran-group.com/products-services/leap-1b-new-generation-engine-single-aisle-commercial-jets) 進氣扇、鋸齒尾緣、反推套筒與對開維修罩。內側克魯格襟翼與外側縫翼連動，後緣襟翼有兩段與活動滑軌尾罩。主輪外側露出，輪艙外緣為分段開合示意。MAX 9 取有翼後出口的配置，照片中的聯合航空是艙門封板配置。
- **MAX 腹艙門（v282）**。依 [D6-38A004 Rev K §2.7.7，PDF 第 48 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf#page=48) 的剖面與淨開口，機身右側的整片前、後門各沿上緣向內上翻。兩門淨寬 1.22 m，前門淨高 0.89 m、後門 0.84 m。建模時要區分弧形門板尺寸、切口高度及門把下方淨高。轉角約 52° 是由模型關閉時兩端高差和橫向距離算出的展示值。check_e195e2_blender.py 檢查上緣位移、下緣向內行程、全開姿態及可用淨高。
- 三組模型均供外觀辨識與動作展示。翼上出口及 MAX 9 翼後出口為固定輪廓。艙門開度、鉸鏈、支柱、滑軌、舵面行程、扇葉轉速及輪艙內部為近似值，沒有完整內裝或真實液壓連桿。照片來源、作者、裁切與授權見各機型 JSON。座艙圖以 E195-E2、客運 ATR 72-600、737 MAX 8 試飛機為系列對照。

以下在專案根目錄執行，每架各用一個新的 Blender 背景執行程序。MAX 可替換為 b37m 或 b39m。E195-E2 沿用原本不傳參數的建模指令。

~~~powershell
blender -b --factory-startup --python-exit-code 1 -P tools/build_e195e2_blender.py -- e190e2
blender -b --factory-startup --python-exit-code 1 -P tools/build_737max_blender.py -- b38m
foreach ($model in 'e190e2','b38m') {
  blender -b "models/blender/$model.blend" --python-exit-code 1 -P tools/check_e195e2_blender.py
  blender -b "models/blender/$model.blend" --python-exit-code 1 -P tools/export_blender_glb.py
}
python tools/build_atr72f.py
blender -b --factory-startup --python-exit-code 1 -P tools/check_atr72_blender.py -- atr72f
blender -b --factory-startup --python-exit-code 1 -P tools/build_an225_blender.py -- atr72f
blender -b --factory-startup --python-exit-code 1 -P tools/check_ground_access.py -- atr72f
~~~

重新建模後使用 make_thumb.py、build_silhouettes.py 與 check_model_inventory.py 同步網站資產。補實拍時使用 download_reference_photos.ps1，傳入機型清單與已核對授權的 Commons 原檔目錄。縮小或裁切沿用圖說所標的授權。

## 737 MAX 10 與 E175（2026-12-22）

- **b3xm** 依 [Boeing D6-38A004 Rev K §2.2.4](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf#page=28) 的初步資料建模，長 43.79 m、翼展 35.92 m、軸距 18.34 m、輪距 5.72 m。起飛離地時模擬[主起落架約 9 吋伸長及收輪前縮回](https://www.geekwire.com/2018/boeing-737-max-10-landing-gear/)。保留同系列向內上收的前後腹艙門。實拍外觀為 MAX 10，駕駛艙照片為 MAX 8 試飛機，圖說註明借用。
- **e175** 採第一代 E175 加大翼尖構型，依 [Embraer APM-2259 圖 2.2](<https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=DCA20IA014+Attachment+2+-+Embraer+175+Airport+Planning+Manual-Rel.pdf&ID=13691419>) 建模，長 31.68 m、翼展 28.65 m、高 9.86 m、軸距 11.4 m、輪距 5.2 m。短艙及風扇參照 [GE CF34-8E](https://www.geaviation.com/sites/default/files/datasheet-CF34-8E.pdf) 與 [CF34 系列圖表](https://www.livebrandexperience.com/GE_Interactive/commercial/cf34/)。
- 兩者皆為外觀與機構展示，未建立完整內裝。鉸鏈、伸縮曲線、收放時序及轉速為示意值。各型實拍照片的作者與授權記在 data/b3xm.json 與 data/e175.json，不隨 GLB 打包。

在專案根目錄執行下列建模命令，接著將檢查及匯出命令中的 MODEL 換成 b3xm 或 e175。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/build_737max_blender.py -- b3xm
blender -b --factory-startup --python-exit-code 1 -P tools/build_e175_blender.py
blender -b models/blender/MODEL.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
blender -b models/blender/MODEL.blend --python-exit-code 1 -P tools/export_blender_glb.py
```

GLB 包含幾何、材質與動畫。匯入空白場景後比對第 1、61、146 幀的襟翼、輪胎與前後貨艙門。要改鉸鏈或關鍵幀請開啟 .blend。網頁的各部位滑桿、機型資料、鏡頭控制與起飛示範程式均由網站另行載入。

## 擾流板下方與主輪外罩（v286，2026-12-22）

[737 落地實拍](https://commons.wikimedia.org/wiki/File:Boeing_737_with_flaps_and_spoilers_extended_after_touchdown.jpg)與 [A320 系列翼面結構教材](https://studylib.net/doc/28032100/51-57-structure-level-a)可對照固定後緣、擾流板及襟翼。擾流板升起會露出下方的結構，襟翼後移形成的縫隙能否透見地面取決於視線。故保留翼盒底面。作動筒、樞軸和肋條為示意，未模擬液壓活塞伸縮及各廠完整管路。

- 13 款程序建模機型共用 build_dreamlifter_blender.py 的 Surface.spoiler_box 與 spoiler。A319neo、A320neo、A321neo、A321XLR、Dreamlifter、C-5M 仍需依原流程執行 add_ground_access.py。E175、E190-E2、E195-E2 和四款 MAX 使用各自建模檔與 export_blender_glb.py。
- A321、A350-900、ATR 72-600 與貨機版保留原開口。An-225 在上翼面依各板投影裁槽，保留 UV、底面和跪姿父節點。這五型需在完成既有建模與地面部件後，加跑以下第一行。已處理的檔案會跳過，重新建模時務必使用原始來源。若貨機以 ATR 72-600 為底稿，先完成兩者基礎模型，再一併安裝機構。
- [E175 落地照片](https://commons.wikimedia.org/wiki/File:KLM_Embraer_E175.jpg)、[E-Jet 世代辨識](https://www.planetrackapp.com/blog/how-to-tell-embraer-e-jets-apart)、[E2 ATA 32](https://www.scribd.com/document/1024534990/MTM-E2-Vol-14-ATA-32-v2)、[737 主輪構造](https://studylib.net/doc/28296967/b737-6-32-b1-1aug2011)。E175 與 737 MAX 保留收輪後的圓形開口。E2 正常放輪後與完全收輪時內側門都關閉。外側護板採長向鉸鏈、固定邊角，另以活動輪井邊條近似輪組通過時的淨空。角度與時間曲線為視覺近似。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/fit_spoiler_bays.py -- a321 a359 atr72 atr72f an225
blender -b --factory-startup --python-exit-code 1 -P tools/check_spoiler_bays.py
```

## COMAC C919、Airbus A350-1000（2026-12-22）

兩架為本站建立的外觀展示模型，以公尺建模。網站把機長縮放至 12。每型有 15 個機械控制通道，檢視器另提供連續引擎轉速。對照照片來源、作者、裁切與授權另見 data/c919.json、data/a35k.json。

- **C919**　[商飛機場規劃手冊](https://www.comac.cc/fujian/c919acap_en.pdf) 02-02、02-09、07-02 及[救援圖](https://www.comac.cc/fujian/c919rsoi.pdf)。參照 [B-919A](https://commons.wikimedia.org/wiki/File:B-919A@PEK_(20221226151718).jpg) 的風擋與 [B-919X](https://commons.wikimedia.org/wiki/File:B-919X@PEK_(20240829112234).jpg) 的外形。長 38.90 m、翼展 35.80 m、高 11.95 m，軸距 13.4685 m、主輪距 7.620 m。LEAP-1C、每翼五片擾流板、五段縫翼、兩段襟翼和一片副翼。每邊主輪有一對輪胎，依內、中、外門分件。
- **A350-1000**　[Airbus 機場及維修規劃圖冊](https://mediaassets.airbus.com/pm_38_916_916746-gxtwm2qvq4.pdf?fileName=a350-aircraft-characteristics-airport-and-maintenance-planning.pdf) 2-2-0、2-3-0、2-9-0、7-2-0，[飛控分布](https://www.parlonsaviation.com/wp-content/uploads/2017/12/a350-flight-controls.pdf#page=2) 及[實機進場](https://commons.wikimedia.org/wiki/File:Qatar_Airways_Airbus_A350-1000.jpg)。採三視圖全長 73.79 m、翼展 64.75 m、示意高度 17.26 m。軸距 32.484 m、主輪距 10.734 m，左右各三軸六輪，軸距 1.397 m。Trent XWB-97、每翼七片擾流板、兩片副翼、兩段襟翼、六段縫翼與內側下垂前緣。內段前緣由縫翼通道連動。
- **機構近似**　展開擾流板可見翼槽、肋板和簡化作動筒，底部保留翼盒下蒙皮。襟翼與活動滑軌罩一併運動。兩型前輪向前、主輪向內，主輪內門先開，輪組通過後關回。窄護板及輪艙角落以簡化聯動避讓，邊角活動補片僅用於收口。滑桿曲線、轉角、剖面和連桿用於視覺教學，不模擬液壓與實際負載。未建客艙、貨艙或駕駛艙內裝。C919 座艙照片為外觀，A350 座艙照片註明採同系列 -900 試飛機。
- **驗收**　每架重建與匯出各跑一次下列前三行（將 c919 換成 a35k 跑第二架），最後跑全庫檢查。另於空白場景匯入 GLB 確認動畫。檢視器從上方看翼根，再由斜下方確認輪艙和起落架的中途姿態。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/build_c919_a35k_blender.py -- c919
blender -b models/blender/c919.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
blender -b models/blender/c919.blend --python-exit-code 1 -P tools/export_blender_glb.py
blender -b --factory-startup --python-exit-code 1 -P tools/check_spoiler_bays.py
```

## A330-900 / A330-800 與全庫起飛示範（2026-12-22）

原創外部展示模型。依 [Airbus A330 機場規劃文件](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf) 2-2-0、2-3-0、2-7-0、2-9-0、7-2-0 與 [Trent 7000 原廠剖面](https://www.rolls-royce.com/~/media/Files/R/Rolls-Royce/documents/civil-aerospace-downloads/High-Res-posters/High-Res-poster_Trent-7000.pdf) 及 data/a338.json、data/a339.json 所列實拍對照。機身標稱 63.66 / 58.82 m，翼展 64 m，輪距 10.684 m，軸距 25.375 / 22.180 m。不同圖表包含天線、不同停機姿態及基準點，模型採標稱值。短機身另調機翼前後段、翼根、尾翼、門位及起落架。每翼 7 片縫翼、6 片擾流板、兩段襟翼、四道滑軌罩。風扇 20 葉，錐上白色螺旋參考 [RP-C3906 實拍](https://commons.wikimedia.org/wiki/File:Rolls-Royce_Trent_7000_on_RP-C3906_MNL_2023-08-05.jpg)。

在根目錄執行以下指令，短機型將 a339 換成 a338。

```sh
blender -b --factory-startup --python-exit-code 1 -P tools/build_c919_a35k_blender.py -- a339
blender -b models/blender/a339.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
blender -b models/blender/a339.blend --python-exit-code 1 -P tools/export_blender_glb.py
blender -b --factory-startup --python-exit-code 1 -P tools/check_spoiler_bays.py
node tools/check_takeoff.cjs /path/to/three.min.js
```

- 兩機分別為 604 / 580 個網格，各 90 鉸鏈。機鼻、座艙外窗、機翼、引擎與門扇以截面和實拍近似。輪艙內部及作動桿簡化，未建完整座艙內裝。輪架後軸離地時較低，門序及角度為展示設定。主輪大門於全伸及全收均閉合，另有支柱護板。檢查中途 301 姿態，包含先前輪胎靠近門片交界處及襟翼與活動罩行程。
- a319n、a320n、a321n、a321xlr、b37m、b38m、b39m、b3xm、c919、a35k 的原有 .blend / v2 重建後，執行 `blender -b --factory-startup --python-exit-code 1 -P tools/fit_spinner_marks.py -- a35k`（換成目標 ID，雙橫線後留空則處理這十型）。腳本沿各旋轉錐實際曲面重建標記並輸出三格式，A330neo 不需此步。舊機型的起飛輪架角由網站呈現，未改動其獨立 GLB 收納時間軸。詳見 [67 型核對表](../../docs/takeoff-gear-audit.md)。

## Boeing 787-10、777-9、777F、767-300F 及 COMAC C909（2026-12-22）

五架皆為依公開資料製作的外觀與動作示意。原廠平面、側面、正面圖定位全長、翼展、主輪距、軸距與起落架。下列長度單位為公尺，標記對照各機資料檔的實拍來源。

| 圖鑑 ID 與原廠資料 | 長 × 展 × 高 | 引擎配置 | 主輪架與功能 |
|---|---|---|---|
| [b78x](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/787_Rev_P.pdf#page=22) | 68.30 × 60.12 × 17.02 | GEnx-1B | 四輪半槓桿、四片駕駛艙玻璃、鋸齒狀反推套筒 |
| [b779](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777X_Rev_G.pdf#page=17) | 76.73 × 71.76 × 19.53 | GE9X | 六輪半槓桿、翼尖向上摺 90°，摺後 64.85 |
| [b77f](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200LR-300ER-F_Rev_G.pdf#page=19) | 63.73 × 64.80 × 18.59 | GE90 | 每側六輪、主甲板左後貨艙門 |
| [b763f](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=30) | 54.94 × 47.57 × 15.85 | CF6-80C2 | 每側四輪、主甲板左前貨艙門、傳統翼尖 |
| [c909](https://www.comac.cc/fujian/c909acap_en.pdf#page=29) | 33.46 × 27.29 × 8.44 | CF34-10A | 每側雙輪、後置引擎、T 尾與上彎翼尖 |

777-9 使用 [GE9X 風扇](https://www.geaerospace.com/news/articles/paris-airshow-product-technology/ge9x-you-have-questions-our-chief-test-pilot-has-answers)、[摺線內側航行燈](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/mmel/777_9_FAA_PMMEL_02262026_5E.pdf#page=780)、[半槓桿主架](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/mmel/777_9_FAA_PMMEL_02262026_5Ea.pdf#page=706)及[反推連鎖](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/mmel/777_9_FAA_PMMEL_02262026_5Ea.pdf#page=1167)作參考。777X 資料為設計階段公開值。詳見 [起飛及反推對照表](../../docs/takeoff-gear-audit.md)。四款波音模型的白色螺旋參考各自實拍，C909 暫無法確認。翼型、機鼻截面、起落架連桿、門扇及作動筒軌跡與輪架角度以示意呈現，沒有模擬 777 後軸轉向、液壓、機載電腦或逐型發動機控制律。實拍用於網頁對照，來源、裁圖及授權見各 data 檔，沒有貼到模型上。

從專案根目錄執行，將 b779 換成表中的 ID。

```powershell
D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_widebody_c909.py -- b779
D:/blender.exe -b models/blender/b779.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
D:/blender.exe -b models/blender/b779.blend --python-exit-code 1 -P tools/export_blender_glb.py
D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_spoiler_bays.py
python tools/make_thumb.py models/b779.json assets/thumb_b779.png
python tools/check_model_inventory.py
```

Blender 第 1–121 格收放輪組與飛控，121–181 格展示地勤及轉向，181–313 格在地面加速、減速、反推展開、加力、減速、收回及停止。GLB 匯出同一段動畫。檢查包含 301 個組合姿態、101 個獨立套筒位置、左右有號操縱面、收輪遮蔽與相鄰控制的獨立抽樣。重新匯入時請用動畫秒數對照，播放端的影格率可能不同。

### C-5 原型系列與七款公務機（2026-12-22）

- 圖鑑 210 型中 82 型有 3D、128 型待補。C-5A／B／C 沿用 tools/build_c5m_blender.py，以 -- c5a、c5b 或 c5c 指定，驗收後再用 tools/add_ground_access.py 加機組入口。原 C-5M 預設流程不變。TF39 的前級轉子與環形固定導流葉須分開。
- tools/build_business_jets.py 支援 g500、g600、g700、global5500、global6500、global7500、cl650，搭配 tools/check_e195e2_blender.py 與 tools/export_blender_glb.py。公務機左右主輪各為單軸雙輪。先從正、側面排除遠側主輪在照片中造成的重疊，再判定是否需要多軸俯仰。反推須區分雙瓣與平移套筒，兩種都要驗證轉速連鎖。來源和限制見 models/blender/README.md。

#### 規格、實拍與範圍

| 型號 | 長 × 翼展 × 高（公尺） | 實機依據、呈現方式 |
|---|---|---|
| C-5A／B／C | 75.30 × 67.89 × 19.84 | [美國空軍 AMC](https://www.amc.af.mil/About-Us/Fact-Sheets/Display/Article/977534/c-5-abc-galaxy-and-c-5m-super-galaxy/) 的尺寸口徑，原始 [TF39 一級半風扇](https://faculty.ucr.edu/~chappell/INW/oldplanes/enginecase.shtml)，28 輪、跪姿、前後坡道及機組梯。A、B 依下方機號區分，保留共同尺寸。C 型依 [太空貨物改裝說明](https://www.amc.af.mil/News/Article-Display/Article/872526/unique-c-5-completes-major-inspection/) 取消後段運兵艙，抬高後貨門分界。 |
| [G500](https://www.gulfstream.com/en/aircraft/gulfstream-g500/) | 27.79 × 26.31 × 7.77 | PW814GA、每側 7 扇橢圓客窗 |
| [G600](https://www.gulfstream.com/en/aircraft/gulfstream-g600/) | 29.29 × 28.70 × 7.70 | PW815GA、每側 7 扇橢圓客窗 |
| [G700](https://www.gulfstream.com/en/aircraft/gulfstream-g700/) | 33.48 × 31.39 × 7.75 | Pearl 700、每側 10 扇橢圓客窗、[雙瓣反推](https://www.safran-group.com/products-services/gulfstream-g700-g800-nacelles) |
| [Global 5500](https://resources.globalair.com/specs/aircraftbrochures/4430_global5500brochure.pdf#page=2) | 29.50 × 28.70 × 7.80 | Pearl 15、[雙瓣反推](https://www.safran-group.com/products-services/bombardier-global-55006500-thrust-reversers) |
| [Global 6500](https://resources.globalair.com/specs/aircraftbrochures/4335_global-6500-brochure.pdf#page=22) | 30.30 × 28.70 × 7.80 | 相同翼展、機身加長、Pearl 15 |
| [Global 7500](https://resources.globalair.com/specs/aircraftbrochures/4291_Global_7500_Brochure_Feb2021_ENG.pdf#page=30) | 33.80 × 31.70 × 8.20 | [Passport 短艙](https://www.nexcelle.com/about-us/programs/)、[每側四片縫翼、兩片襟翼、兩片副翼和三片多功能擾流板](https://www.tlb.gov.hk/aaia/doc/Investigation_Report_IVR-2026-01.pdf#page=8) |
| [Challenger 650](https://aeg.caac.gov.cn/aeg/site/projectFileById/2a595433e642492da7f2564749689775#page=9) | 20.86 × 19.61 × 5.84 | [CF34-3 系列](https://technicalpublications.spiritaero.com/technical-publications/cf34-3-nacelle-78-30-00/)，滑移式套筒 |

每架 data 檔保留圖說、作者、來源和授權。C-5C 的貨艙、尾翼、輪架取自該型實拍，前段共通件以 C-5A／B 照片對照，圖說標出來源機型。無法確認風扇錐標記時留素色。翼面分段、門軸、風扇直徑與葉片數、輪距、引擎支架、反推角度與起落架連桿行程為展示近似。G500／600 的反推採雙瓣示意。模型呈現機外與門後內襯，沒有建完整客艙。所有機構只供辨識，未重現全套液壓、聯鎖與飛控混控。

#### 背景重建（以 C-5C 與 Global 7500 為例）

```powershell
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_c5m_blender.py -- c5c
& D:/blender.exe -b models/blender/c5c.blend --python-exit-code 1 -P tools/check_c5m_blender.py
& D:/blender.exe -b --python-exit-code 1 -P tools/add_ground_access.py -- c5c
& D:/blender.exe -b --python-exit-code 1 -P tools/check_ground_access.py -- c5c
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_business_jets.py -- global7500
& D:/blender.exe -b models/blender/global7500.blend --python-exit-code 1 -P tools/check_e195e2_blender.py
& D:/blender.exe -b models/blender/global7500.blend --python-exit-code 1 -P tools/export_blender_glb.py
& D:/blender.exe -b --python-exit-code 1 -P tools/check_spoiler_bays.py
```

### 六型公務機第二版 · 2026-12-22

上表列出各型原廠尺寸。核對機身、翼展與高度時以原廠數據為準。不同視角、改裝及相機透視會影響照片中的間距。副翼、縫翼與反推分件以現有可動機構為基準。重建後更新本站 JSON、Blender、GLB、縮圖和剪影。

| 機型與側面實拍 | 補充資料和本版調整 |
|---|---|
| G500 · [N309EL](../../assets/reference/g500/fuselage.jpg) | [Gulfstream](https://www.gulfstream.com/en/aircraft/gulfstream-g500/) 規格列 14 扇橢圓窗，上一版的 12 扇有誤。採較短翼展、較陡的上彎翼尖與緊湊的窗距。另參照 [FAA 存檔的維修圖](https://downloads.regulations.gov/FAA-2023-1805-0003/attachment_6.pdf#page=19) 核對局部站位。 |
| G600 · [I-GATC](../../assets/reference/g600/fuselage.jpg) | [Gulfstream](https://www.gulfstream.com/en/aircraft/gulfstream-g600/) 的外形、14 扇窗與 PW815GA，另以 [AVpro N920BM 第 5 頁](https://aviapages.com/media/2022/07/28/1658501754406.pdf#page=5) 的俯視、正視線圖對照翼根、翼尖和水平尾翼。該頁兩處翼展標示不同，採原廠 28.70 m。 |
| G700 · [N706GD](../../assets/reference/g700/fuselage.jpg) | [Gulfstream](https://www.gulfstream.com/en/aircraft/gulfstream-g700/) 的外觀相片與 20 扇客窗。獨立的前機身截面與窗柱，另調整後掠翼尖、背部整流罩和 Pearl 700 短艙。 |
| Global 5500 · [N880JV](../../assets/reference/global5500/fuselage.jpg) | [原廠 EPD](https://bombardier.com/en/Bombardier-EPD-Global5500-en.pdf?attachment=) 及 [CFS S/N 60047 第 13 頁](https://cfsjets.com/wp-content/uploads/2025/04/2021-Global-5500-SN-60047-CFS-Brochure.pdf#page=13) 的三視示意。調整翼根、平尾和輪位，客窗每側 11 扇。 |
| Global 6500 · [CS-GLI](../../assets/reference/global6500/fuselage.jpg) | [原廠 EPD](https://bombardier.com/en/Bombardier-EPD-Global6500-en.pdf?attachment=) 及 [第 17、19 頁的機翼圖](https://resources.globalair.com/specs/aircraftbrochures/4335_global-6500-brochure.pdf#page=17)。機長增加 0.80 m，按照片改為每側 13 扇，移動窗列、行李艙與引擎站位。 |
| Global 7500 · [T-787](../../assets/reference/global7500/fuselage.jpg) | [原廠 EPD 第 7 頁](https://www.electricmotornews.com/wp-content/uploads/2020/07/Bombardier-Global7500-Environmental-Product-Declaration-brochure-EN.pdf#page=7) 的三視草圖與 [原廠手冊第 28–29 頁](https://resources.globalair.com/specs/aircraftbrochures/4291_Global_7500_Brochure_Feb2021_ENG.pdf#page=28)。前機身、風擋、15 扇大窗、外傾翼尖、雙副翼與 Passport 引擎。 |

未取得六架各自完整的原廠工程三視圖。部分圖來自經銷商或為示意草圖，不能量取精密尺寸。照片原址與授權列在各機型 data 檔。Global 的窗數為所選外觀配置，左右採對稱近似。三款 Gulfstream 都採每側兩片風擋玻璃。GVII 和較早兩款 Global 各保留共用前段，詳見[共用檢查](../../docs/model-reuse-audit.md)。

[FAA Aircraft Characteristics Database](https://www.faa.gov/airports/engineering/aircraft_char_database) 的 2024-10 資料提供 GA5C、GA6C 及 GL7T 的前後輪軸距，本版分別取 13.716、13.716、13.472 m。G700 暫估 15.75 m。Global 5500 和 6500 暫按 GL5T 與 GLEX 取 14.752、15.149 m。外側胎面總寬與支柱中線距分開計算。局部截面、主翼站位、窗框、出入口、滑軌、短艙與門軸仍是外觀近似。

驗證重點為正側面輪廓、客窗列數、風擋分片、方向舵對垂尾與頂罩、行李艙門對翼根整流罩、收輪與艙門時序、襟翼與滑軌全行程。GLB 重新匯入後比對第 229、247、301 格的反推門開合及相鄰格的轉子。檢測僅涵蓋指定網格組合及抽樣姿態。


### v297 ／ C-5、E-Jet、777 實機比對

- C-5A 取材自 [AMC Museum 的 69-0014 復原紀錄，頁 5](https://www.amcmuseum.org/wp-content/uploads/2016/07/Hangar_Digest_October_2015.pdf#page=5)與 [Dover 實照](https://commons.wikimedia.org/wiki/File:Lockheed_C-5A_Galaxy_(27575220753).jpg)，白頂、黑線、灰腹隨機鼻與後艙門開合，尾號 90014。C-5B 取材自 [86-0024，蘇黎世，2000-01-27](https://commons.wikimedia.org/wiki/File:81bm_-_United_States_Air_Force_Lockheed_C-5B_Galaxy;_86-0024@ZRH;27.01.2000_(5326775089).jpg)，尾號 60024，另有 TRAVIS、AMC 及背部天線。兩型補上 T 尾前端整流罩、成對的小圓窗。色彩、字體、窗位和天線為實例近似，不能只憑色彩區分所有年代。
- [Embraer 175 APM](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=DCA20IA014+Attachment+2+-+Embraer+175+Airport+Planning+Manual-Rel.pdf&ID=13691419#page=30) 與 [E2 APM §2.2.9、圖 2.1–2.2](https://www.embraer.com/media/vmsjxvk5/e-jets-e2_apm_e-jetse2.pdf#page=19) 給出第一代 E175 展長 10.00 m，E190-E2／E195-E2 展長 9.84 m。E2 圖面另標 10.0 m，這裡取與面積 23.25 m²、展弦比 4.16 一致的公制表值。以含機身內段的梯形面積反算根弦，後掠、端弦、上反角和升降舵間隙為圖面估值。實機參考 [Alaska E175](https://commons.wikimedia.org/wiki/File:AlaskaAirlinesEmbraer175.jpg)、[Widerøe E190-E2](https://commons.wikimedia.org/wiki/File:Wider%C3%B8e%2C_LN-WEA%2C_Embraer_E190-E2_%40_HEL.jpg) 與 [Embraer E195-E2](https://www.embraer.com/e-jets-e2/e195e2/en/)。
- [777F 圖 2.2.3](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200LR-300ER-F_Rev_G.pdf#page=19)、[777-9 初步圖 2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777X_Rev_G.pdf#page=17)、[漢莎貨機](https://commons.wikimedia.org/wiki/File:Lufthansa_Cargo_Boeing_777F_D-ALFI.jpg)、[777-9 正面](https://commons.wikimedia.org/wiki/File:Boeing_777-9_front_view.jpg)及[側面](https://commons.wikimedia.org/wiki/File:777X_Roll-Out_(46457914305).jpg)。依窗柱、窗臺轉折與鼻罩重建共通的六片外窗，分色框、密封條、停放雨刷及輪艙前框。框色按個體表現。窗角與玻璃曲率為展示近似，不推論兩者零件可互換。
- E-Jet 和 777 用相應建模腳本後，以該 blend 執行 check_e195e2_blender.py 與 export_blender_glb.py。C-5 先建模與 check_c5m_blender.py，再執行 add_ground_access.py 與 check_ground_access.py。站內 JSON、blend、GLB 與縮圖、剪影一併更新。外部照片只用於校對，未作為紋理嵌入。

## 公務機 v298（2026-12-23）

公尺制外形以原廠全長、翼展和高度定標。Bombardier 對照原廠多視圖，Gulfstream 依原廠規格與實機照定位。原廠資料並未給出所有截面和鉸鏈。門框、輪架站位、風扇葉數與轉速、內部機械、擾流板分段和舵面角度是展示近似。塗裝為圖鑑配色。實拍圖只作校對和圖鑑部位說明，各圖原始連結、作者、授權與裁切註記見對應 data JSON。

| 原廠資料 | 長 × 展 × 高（m） | 機號與識別參考 | 控制項／鉸鏈 |
|---|---|---|---|
| [G400](https://www.gulfstream.com/en/aircraft/gulfstream-g400/) | 26.29 × 26.31 × 7.72 | N400G，單側 5 窗、PW812GA。試飛機鼻探桿不放入量產外形。 | 13／50 |
| [G800](https://www.gulfstream.com/en/aircraft/gulfstream-g800/) | 30.40 × 31.39 × 7.78 | N824GA、N800G，單側 8 窗，Pearl 700、長後掠翼。 | 13／50 |
| [Challenger 3500](https://bombardier.com/en/aircraft/challenger-3500) | 20.90 × 21.00 × 6.10 | N339CM、G-RRPJ、SP-IRT，單側 6 窗，較低的機鼻、直立小翼、HTF7350。 | 13／50 |
| [Global 8000](https://bombardier.com/en/aircraft/global-8000) | 33.80 × 31.70 × 8.20 | N100BD，按該機每側 14 窗，Passport、縫翼、雙副翼。 | 14／64 |

- [FAA 型別表](https://www.faa.gov/documentLibrary/media/Order/2024-04-29_FAA_Order_JO_7360.1J_Aircraft_Type_Designators--post.pdf#page=338)對應新 G400、G800 為 GA4C、GA8C。G400 與早期同名機分開辨識。
- Challenger 3500 的翼面與反推參考 [CL30 飛控資料](https://cl30training.com/systems/flight-controls/)及 [Safran 300／350](https://www.safran-group.com/products-services/bombardier-challenger-300350-thrust-reversers)，依同系列作機構示意。內側風扇罩的模型開啟範圍限制為 7°，避免碰到機身。每翼 4 片擾流板，前緣固定。
- [FAA BD-700-2A12 FSB 草案](https://www.faa.gov/aircraft/draft_docs/fsb/FSBR_BD-700-2A12_Rev_6_Draft.pdf#page=51)記載 7500 升級方案。8000 沿用 7500 的整體尺度、引擎與翼面配置。每翼 5 片擾流板。8000 主輪站位依原廠側視比例估讀，7500 舊模型使用另一份參考。兩者可見的輪距、尾翼與客窗差異不能視為改型依據。
- 四型均為單軸雙輪主架，起飛不附加多軸俯仰。模型以雙瓣反推配合低轉速連鎖，收起後恢復操控。起飛示範屬視覺化教學。
- G400、G500、G600、G700、G800 吊架內端隨後機身截面調整。Challenger 650 修整外端以接上固定排氣段。11 架公務機均查左右吊架與固定機身和短艙的網格接合，另測 301 個姿態，包含輪組和艙門、襟翼和整流罩等相鄰網格。
- 重建時以 `blender -b --factory-startup --python-exit-code 1 -P tools/build_business_jets.py -- g400` 為例。對 `models/blender/g400.blend` 分別在背景執行 `tools/check_e195e2_blender.py` 和 `tools/export_blender_glb.py`。再驗證擾流板凹槽、起飛連鎖，重建縮圖、剪影和模型盤點。

## 2026-12-23｜v299 單發螺旋槳通用航空

站內原創展示模型，公尺建模。六款 Cessna 以原廠尺寸圖、兩款 Diamond 以原廠三視圖、兩款 Piper 以產品型錄尺寸與照片校準。Piper 未取得帶標註的原廠三視圖。各部位的實拍、作者與授權在 `data/<id>.json` 的 `parts.*.images`。照片分屬不同機號、年份與選配。208 的 G-MDJE 是浮筒版，只供機身尾段對照。T206H 的 SP-MAW 補充同系列外形。照片是圖鑑參考，沒有貼到模型上。

| 展示型號 | 長 × 翼展 × 高（m） | 槳葉 | 比對 |
|---|---|---|---|
| `c172` 172S Skyhawk | 8.28 × 11.00 × 2.72 | 2 | [原廠](https://cessna.txtav.com/en/piston/cessna-skyhawk) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/skyhawk_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Cessna_172S_Skyhawk_SP_%28N832ER,_cn_172S12669%29_%289-19-2022%29.jpg) |
| `c182` 182T Skylane | 8.84 × 10.97 × 2.84 | 3 | [原廠](https://cessna.txtav.com/en/piston/cessna-skylane) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/skylane_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Cessna_182T_Skylane_%28N10HP,_cn_18281428%29_%285-27-2023%29.jpg) |
| `c182t` T182T Turbo Skylane | 8.84 × 10.97 × 2.84 | 3 | [原廠](https://cessna.txtav.com/en/piston/cessna-turbo-skylane) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/turbo_skylane_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:N61907_Cessna_T182T_Turbo_Skylane_TC_s_n_T18208861_%2854625681905%29.jpg) |
| `c206` T206H Turbo Stationair HD | 8.61 × 10.97 × 2.84 | 3 | [原廠](https://cessna.txtav.com/en/piston/cessna-turbo-stationair-hd) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/piston/turbo_stationair_hd_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Cessna_T206H_Turbo_Stationair_SP-MAW,_Gliwice_2017.06.03_%2802%29.jpg) |
| `c208` 208 Caravan 675 | 11.45 × 15.88 × 4.52 | 3 | [原廠](https://cessna.txtav.com/en/turboprop/caravan) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/caravan_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Cessna_208_Caravan_675_%28N740TA,_cn_20800704%29_%284-9-2024%29.jpg) |
| `c208b` 208B Grand Caravan EX | 12.67 × 15.88 × 4.71 | 4 | [原廠](https://cessna.txtav.com/en/turboprop/grand-caravan-ex) · [尺寸／型錄](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/grand_caravan_ex_product_card.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:TI-BKW_-_Cessna_208B_Grand_Caravan_EX_-_Sansa_LIR_260225.jpg) |
| `archerlx` PA-28-181 Archer LX | 7.30 × 10.80 × 2.20 | 2 | [原廠](https://www.piper.com/model/archer-lx/) · [尺寸／型錄](https://www.piper.com/wp-content/uploads/2019/01/2026_Archer_LX_Foldover.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Piper_PA-28-181_Archer_LX_%28N563DF,_cn_2881563%29_%2810-20-2022%29.jpg) |
| `archerdx` PA-28-181 Archer DX | 7.30 × 10.80 × 2.20 | 3 | [原廠](https://www.piper.com/model/archer-dx/) · [尺寸／型錄](https://www.piper.com/wp-content/uploads/2019/01/2026_Trainer_Brochure_V2.pdf) · [實拍](https://commons.wikimedia.org/wiki/File:Piper_Archer_DX,_EBACE_2018,_Le_Grand-Saconnex_%28BL7C0509%29.jpg) |
| `da20` DA20-C1 | 7.24 × 10.89 × 2.16 | 2 | [原廠](https://www.diamondaircraft.com/en/flight-school-solution/aircraft/da20/tech-specs/) · [尺寸／型錄](https://www.diamondaircraft.com/fileadmin/_processed_/4/6/csm_DA20-C1-tech-specs-dimensions_e827d921af.png) · [實拍](https://commons.wikimedia.org/wiki/File:Diamond_DA20-C1_N146DR_%2826503545620%29.jpg) |
| `da40` DA40 NG | 8.06 × 11.63 × 1.97 | 3 | [原廠](https://www.diamondaircraft.com/en/private-owners/aircraft/da40/tech-specs/) · [尺寸／型錄](https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/da40/DA40-tech-specs-dimensions.png) · [實拍](https://commons.wikimedia.org/wiki/File:Diamond_DA40_NG_%28cn_40N321,_D-EMNG%29_2024-07-06_Andre_Gerwing_Collection_ID_021514.jpg) |

- 172S、Archer LX、DA20-C1 為定距雙葉。182T 與 T182T 同翼展，分自然進氣與增壓安裝。T206H 示意左前門、右側貨門，參考 [206H 維修資料](https://www.aeroelectric.com/Reference_Docs/Cessna/cessna-maintenance-manuals/Cessna_206H_1996on_MM_206HMM.pdf#page=899)，簡化為雙向歸零後才允許另一側作動。模型不重現實機電路或緊急開門程序。
- 208 與 208B EX 的座艙、主翼與輪位依機長定位，選用三葉與四葉。右側排氣、左側貨門、右側乘客門與折梯。參考 [208B 操作手冊](https://data.tmorris.net/aviation/poh/rsv/doc/cessna-poh/Cessna_208_C208B-G1000_Grandcaravan_POH-PIM_2008.pdf#page=391) 與 [EX 排氣系統](https://www.easymanua.ls/textron/cessna-grand-caravan-ex-208b/manual?p=529)。滾轉擾流板只在同側副翼上偏一段行程後抬起。上翼面留凹槽、下蒙皮及示意作動器。襟翼支架前段固定，後段跟隨翼面。螺旋槳反推以負槳距展示，先降至展示怠速。沒有噴射引擎反推套筒。
- PA-28 全動平尾帶反伺服片，模型可獨立調整配平，省略實機連桿的變比。LX 與 DX 分別用航空汽油與壓燃引擎。DA20-C1 艙罩後掀，DA40 NG 前掀並有左後門。Diamond 前輪角度示意自由偏轉。
- 十款均為輪式固定起落架，升空不收輪。轉速、變距、螺旋槳形狀、操縱面角度、襟翼支架行程、門鉸鏈與座椅配置均為展示近似。未模擬液壓負載、氣動力、輪胎變形、螺旋槳調速器或真實油門曲線。機身採截面放樣，窗框與艙內配置簡化，不能作為維修、性能計算或操作依據。

在專案根目錄執行，以下以 c208b 為例。

```powershell
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_ga_blender.py -- c208b
& D:/blender.exe -b models/blender/c208b.blend --python-exit-code 1 -P tools/check_ga_blender.py
& D:/blender.exe -b models/blender/c208b.blend --python-exit-code 1 -P tools/export_blender_glb.py
python tools/make_thumb.py models/c208b.json assets/thumb_c208b.png
python tools/check_model_inventory.py
python tools/build_silhouettes.py
```

每型取 301 個姿態檢查指定接觸對，包含槳尖對地、輪胎對輪罩、門對機翼與支柱、舵面與鄰件、襟翼與固定／活動支架。此為離散取樣，未窮舉所有控制組合。另用 `tools/check_takeoff.cjs` 檢查固定輪組、滾轉方向和互鎖映射。

## v300｜高翼、低翼與電動單發（2026-12-23）

這十架沿用上一段的 GA 重建指令，把 c208b 換為表列 ID。Blender 採公尺，表中尺寸按長、翼展、高排列，四捨五入。外形用原廠尺度、公開圖面與照片擬合。照片只供辨識，模型幾何和中性塗裝由腳本建立。每張裁圖的原圖、署名和授權在相應 data/<id>.json 的 parts[].images，應隨圖保留。SR 系列照片包含 G7 或較早期機體，Sling 和 RV 的實拍槳型、整流罩及設備依裝機而異。

| ID | 基準外廓 m | 參考與取捨 |
|---|---|---|
| kodiak900 | 11.40 × 13.72 × 4.90 | [Daher 尺寸圖](https://www.ras.de/wp-content/uploads/2022/11/kodiak-900-spec-sheet.pdf)、[五葉槳](https://kodiak.aero/wp-content/uploads/2022/07/2022-K900-12x12-072222_2.pdf#page=12)。PT6A-140A、五葉變距反推、前緣階差、後移下偏襟翼、固定前罩與隨動後罩、兩扇駕駛艙門和左後分扇艙門。機腹分艙與踏階按展示需要簡化。 |
| sr20 / sr22 / sr22t | 7.92 × 11.68 × 2.70 | [Cirrus 規格比較](https://cirrusaircraft.com/aircraft/sr-series/)、[G7+ 型錄](https://cirrusaircraft.com/wp-content/uploads/2024/02/SRSeries_G7_ProductBrochure_2026.pdf)。依序 IO-390、IO-550-N、TSIO-550-K，三、三、四葉。SR22T 為選配範例，辨型需同時核對進氣、排氣和機號。保留共同的翼型、前緣階差及尾翼，CAPS 僅表現外蓋。 |
| p2010 | 7.92 × 10.30 × 2.64 | [Tecnam P2010 TDI](https://tecnam.com/aircraft/p2010-tdi/)。採 CD-170，右側第三門與左側行李口分開，另做翼根門楣與全動平尾。 |
| pmentor | 6.74 × 9.00 × 2.50 | [Tecnam P-Mentor](https://tecnam.com/aircraft/p-mentor/)。兩葉變距、後滑艙罩、開縫襟翼至約 75% 翼展、全動平尾與配平片。 |
| velise | 6.47 × 10.70 × 2.06 | [Pipistrel](https://www.pipistrel-aircraft.com/products/velis-electro/)、[飛行手冊 §7.3.5](https://www.domergue.aero/wp-content/uploads/Manuel-de-vol-Pipistrel%20-Velis-Electro.pdf#page=180)。E-811 電動定距三葉槳、無支柱高翼、T 尾、向下翼尖。實機下偏 0/9/19 度，網頁連續插值並疊加差動，沒有額外擾流板。 |
| slingtsi | 7.20 × 9.54 × 2.40 | [Sling TSi](https://slingaircraft.com/aircraft/sling-tsi/)。取 916 iS 及 DUC 四葉配置，兩側上掀門、上翹翼尖、輪罩。航程採原廠網站 10,000 ft 最佳航程巡航條件。 |
| rv10 / rv14 | 7.44 × 9.68 × 2.64 / 6.43 × 8.23 × 2.49 | [RV-10](https://www.vansaircraft.com/rv-10/)、[RV-14A](https://www.vansaircraft.com/rv-14/)、[系列三視圖](https://www.vansaircraft.com/wp-content/uploads/2019/10/3-VIEW-ALL-RV.pdf)。前者四座上掀雙門，後者雙座前掀艙罩，兩者都採前三點式。rv14 不代表尾輪版。官網航程表單位為 statute miles。 |

這批都是固定輪架，不建立輪艙門、收放或多軸輪架俯仰。轉速是動畫百分比，反推降到 18% 為檢視器的低轉展示值。襟翼行程、舵角、艙罩位移、支架、檢查蓋、輪距與內裝均為近似。未據照片補畫客機渦扇的旋轉錐漩渦。網站以原生滑桿連續展示，GLB 以單段動畫示範，不模擬空氣動力或飛行操作程序。

修改後逐型重跑 301 個姿態，包括獨立、連動與反向輸入。用檢視器的 takeoff 測試重驗有無滾轉擾流板、反推、平移、襟副翼上下層及三輪運動。檢查 JSON 解碼後所有三角面及 GLB 匯入後的局部矩陣。抽樣不涵蓋所有可能的操作組合。

### v301｜三款高翼渦槳機與九款 GA 外形精修

| 展示機型 | 原廠圖面與照片 | 模型取捨 |
|---|---|---|
| Kodiak 900 | [Daher 三視圖 p.3](https://www.ras.de/wp-content/uploads/2022/11/kodiak-900-spec-sheet.pdf#page=3) · [N830YB 左側](https://commons.wikimedia.org/wiki/File:Daher_Kodiak_900_N830YB_FDK_MD2.jpg) | 主輪距依圖示公制 3.48 m，尾翼展 6.19 m。左側駕駛門後三扇固定窗與上貨門兩窗，踏階隨下門，兩側高位排氣、輪罩和整合式腹艙。 |
| Caravan 675 | [Textron 圖 1、§4](https://tadistributors.com/wp-content/uploads/2016/03/SD-675-Unit-0580-to-TBD-2016-Feb.pdf#page=6) · [N740TA](https://commons.wikimedia.org/wiki/File:Cessna_208_Caravan_675_%28N740TA,_cn_20800704%29_%284-9-2024%29.jpg) | 以未裝腹艙的三葉客運版為例，含駕駛窗每側六扇，輪軸距約 3.54 m。 |
| Grand Caravan EX | [Textron 圖 1、§4](https://africair.com/wp-content/uploads/2016/03/SD-Grand-Caravan-EX-Unit-5265-to-TBD-2016-Feb.pdf#page=6) · [TI-BKW](https://commons.wikimedia.org/wiki/File:TI-BKW_-_Cessna_208B_Grand_Caravan_EX_-_Sansa_LIR_260225.jpg) | 示範選配腹艙的四葉配置，含駕駛窗每側八扇，輪軸距約 4.05 m。機高採上節新版產品卡，圖 1 是較早年式。 |

兩型 Caravan 左後貨門上掀、下扇向前轉 180°，右客門下扇帶踏階。腹艙開口位置和分隔方式、把手、排氣、輪架、裝配間隙、舵角與鉸鏈時序均為外觀示意。尺寸依前兩節列示的公制規格，曲面依圖面與照片近似，未取得原廠 CAD。三視圖與照片僅用於比對。

同批 sr20、sr22、sr22t、p2010、pmentor、velise、slingtsi、rv10、rv14 更新機鼻、尾段、垂尾根與翼尖，帶輪罩的型號重做輪罩弧面。SR22 與 SR22T 的座艙、機身、主翼、輪架及尾翼仍採相同外殼，分別依三、四葉範例配置動力組。P2010、Sling 和 Velis 依個別翼尖照片處理上翹或下彎。

重建沿用 v299 指令。最後兩項改用下列命令，透過 --solid 保留兩色圖鑑樣式並填滿窗框與大面積薄板，剪影以實際幾何重新投影。替換機型 ID 即可逐架輸出。

```powershell
python tools/make_thumb.py models/kodiak900.json assets/thumb_kodiak900.png --solid
python -c "from tools.build_silhouettes import silhouette; silhouette('kodiak900')"
```

## v302｜六款 Citation、Piper 三型及 Bonanza（2026-12-23）

原創外觀教學模型。機長、翼展、機高採公開規格，站位由圖面、實拍比例估計。下表的原廠圖按發行版註明。Citation 早期機型照片只用於同系列外觀參考。相片與逐部位裁切來源、作者和授權保存在各型 data JSON 的 images，原廠文件只供比對。對照 Longitude 2012 預案的十字尾與 85 ft 翼展後，捨棄其平面比例，以量產 T 尾及 21.01 m 翼展重新放樣。

| 機型與外形資料 | 長 × 翼展 × 高（公尺） | 對照 | 判讀與限制 |
|---|---|---|---|
| [Cessna Citation M2 Gen3](https://cessna.txtav.com/en/citation/m2) | 12.98 × 14.39 × 4.24 | [原廠圖](https://africair.com/wp-content/uploads/2016/03/SD-M2-Unit-0900-to-TBD-2015-Oct.pdf#page=8)、[實拍](https://commons.wikimedia.org/wiki/File:Cessna_525_Citation_M2_%28cn_909,_D-IANP%29_2024-10-08_Andre_Gerwing_Collection_ID_022223.jpg) | M2 原廠圖搭配 Gen3 正側視圖。短艙、4 個客艙窗位與上翹翼尖。 |
| [Cessna Citation CJ3 Gen3](https://cessna.txtav.com/en/citation/cj3) | 15.59 × 16.26 × 4.62 | [原廠圖](https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ3-Unit-0451-to-TBD-2015-Oct.pdf#page=8)、[實拍](https://commons.wikimedia.org/wiki/File:Cessna_525B_CitationJet_CJ3%2B_%28cn_479,_D-CUGF%29_2024-08-29_Andre_Gerwing_Collection_ID_021785.jpg) | CJ3+ 原廠圖搭配 Gen3 正側視圖。六窗、4.88 m 輪距、低平翼尖。 |
| [Cessna Citation CJ4 Gen3](https://cessna.txtav.com/en/citation/cj4) | 16.26 × 15.77 × 4.69 | [原廠圖](https://tadistributors.com/wp-content/uploads/2016/03/SD-CJ4-Unit-0200-to-TBD-2015-Oct.pdf#page=8)、[實拍](https://commons.wikimedia.org/wiki/File:Cessna_Citation_CJ4_525C_N194ME_FDK_MD1.jpg) | 原 CJ4 圖，翼展及上翹小翼以 Gen3 為準。 |
| [Cessna Citation XLS Gen2](https://d21buns5ku92am.cloudfront.net/69280/documents/45590-1633990213-Cessna%20Citation%20XLS%20Gen2%20Product%20Card-c477cd.pdf#page=2) | 16 × 17.17 × 5.23 | [原廠圖](https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf#page=8)、[實拍](https://commons.wikimedia.org/wiki/File:Cessna_560XL_Citation_XLS_%28cn_5712,_G-LEAX%29_2024-04-18_Andre_Gerwing_Collection_ID_018095.jpg) | XLS+ 原廠圖配 Gen2 尺寸。十字尾翼、雙瓣反推。 |
| [Cessna Citation Latitude](https://cessna.txtav.com/en/citation/latitude) | 18.97 × 22.05 × 6.35 | [原廠圖](https://tadistributors.com/wp-content/uploads/2016/03/SD-Latitude-Unit-0031-to-TBD-2015-Oct.pdf#page=8)、[實拍](https://commons.wikimedia.org/wiki/File:Cessna_680A_-_Citation_Latitude_%28c-n_443,_CS-LUD%29_2026-10-19_Andre_Gerwing_Collection_ID_031792.jpg) | 原廠圖與現行規格。每翼三段襟翼、五片擾流板。 |
| [Cessna Citation Longitude](https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_longitude_product_card.pdf#page=2) | 22.3 × 21.01 × 5.92 | [原廠圖](https://cessna.txtav.com/en/citation/longitude)、[實拍](https://commons.wikimedia.org/wiki/File:N740VM_%2855180983383%29.jpg) | 量產型原廠左、右及正視圖配實機腹面照片。未取得量產型正投影俯視圖。 |
| [Piper M350](https://www.piper.com/wp-content/uploads/2021/02/2021_M350-Spec-Book_Lo-Res.pdf#page=3) | 8.8 × 13.1 × 3.4 | [原廠圖](https://www.intaerotechamt.com/Piper/PA46%20POH.pdf#page=18)、[實拍](https://commons.wikimedia.org/wiki/File:Piper_PA-46_M350_%28VH-NCA%29_at_Wagga_Wagga_Airport.jpg) | PA-46-350P 手冊與 M350 外形圖。前行李艙與上下登機門。 |
| [Piper M500](https://www.piper.com/wp-content/uploads/2026/01/2026_M500_Brochure.pdf#page=5) | 9 × 13.1 × 3.4 | [原廠圖](https://www.piper.com/wp-content/uploads/2021/02/2021_M500-Spec-Book_Lo-Res.pdf#page=3)、[實拍](https://commons.wikimedia.org/wiki/File:Piper_Meridian_M500_LV-KIR_en_el_Aeropuerto_Internacional_de_Posadas_%2801%29.jpg) | M500 規格冊三面圖。四葉槳、側排氣管與分扇登機門。 |
| [Piper Pilot 100i](https://www.piper.com/model/pilot-100i/) | 7.315 × 10.82 × 2.223 | [原廠圖](https://www.tampabayaviation.com/wp-content/uploads/2023/11/Pilot-100i-e-POH.pdf#page=14)、[實拍](https://commons.wikimedia.org/wiki/File:Piper_PA-28-181_Pilot_100i_%28N8581A,_cn_28020159%29_%284-9-2024%29.png) | Pilot 100i 飛行手冊 Figure 1-1。固定輪架、全動平尾及反伺服片。 |
| [Beechcraft Bonanza G36](https://ee45728f75.clvaw-cdnwnd.com/fb27bf10296933013ab7cd99b9ff6972/200031587-ab46bab46c/G36%20POH-compressed.pdf?ph=ee45728f75#page=36) | 8.38 × 10.21 × 2.62 | [原廠圖](https://ee45728f75.clvaw-cdnwnd.com/fb27bf10296933013ab7cd99b9ff6972/200031587-ab46bab46c/G36%20POH-compressed.pdf?ph=ee45728f75#page=36)、[實拍](https://commons.wikimedia.org/wiki/File:Beech_G36_Bonanza_ZS-BON_%2826005439470%29.jpg) | G36 手冊 Section 1。上反角、常規尾、右側艙門。 |

- 航機沿機鼻向後以公尺定站。共用放樣、分件與輸出方法，尺寸、窗列、翼根弦長、後掠、翼尖曲率、平尾高度和輪距逐型設定。引擎沿用 E195-E2 產生工具中的發動機基礎網格方法。FJ44 為固定尾管，三款大機以雙瓣反推示意，翼上沒有臆加的縫翼。M500 使用反槳距與槳距互鎖。扇葉數、扇軸塗裝未掌握足夠逐具證據，不統一添加防鳥螺旋。都是單軸輪架，沒有套用大型客機多軸輪架的抬頭角。
- 機身分段曲面、活動整流罩、輪艙及動作以目視辨識為目的。主輪艙內部未完全挖空，座艙及門後為局部凹槽，沒有完整內裝。轉速、操縱角、支柱運動、反推連桿、襟翼導軌、擾流板作動筒及各型減速板分段是示意。收放時遵循單一滑桿時序，碰撞驗證限檢查程式列出的接觸對，未涵蓋任意滑桿組合。
- 以 `tools/light_specs.py` 的鍵作為機型 id。例如在專案根目錄執行下列 PowerShell 指令。GLB 回匯測試會逐一載入全批十架。縮圖用 `--solid`，剪影使用 `python tools/build_silhouettes.py`，盤點執行 `python tools/check_model_inventory.py`。

```powershell
$id = "citationlat"
& D:/blender.exe -b --python-exit-code 1 -P tools/build_light_aircraft.py -- $id
& D:/blender.exe -b "models/blender/$id.blend" --python-exit-code 1 -P tools/check_light_aircraft.py
& D:/blender.exe -b "models/blender/$id.blend" --python-exit-code 1 -P tools/export_blender_glb.py
& D:/blender.exe -b --python-exit-code 1 -P tools/check_light_glb.py
python tools/make_thumb.py "models/$id.json" "assets/thumb_$id.png" --solid
```

### Citation 行李門與後置引擎檢查（v303）

- Longitude 依 [Aviation Week 的實機使用回饋](https://aviationweek.com/business-aviation/aircraft-propulsion/20twenty-longitude-cessnas-super-mid-flagship) 把門設於左引擎前方，先向內解座，再沿機身內側向上收。前六分之一行程用各片網格的 slide，其後才旋轉。GLB 的示範時間軸在第 223 至 301 格開關門，第 230 與 295 格為內移完成、尚未上收的位置。
- Latitude 依 [Cessna Latitude Specification & Description 第 12 頁](https://tadistributors.com/wp-content/uploads/2016/03/SD-Latitude-Unit-0031-to-TBD-2015-Oct.pdf#page=12) 將行李門設在左側吊架下方，門內附踏階。下翻鉸鏈、兩機的門框尺寸、開角、行程、內襯與織帶均為展示近似。
- Blender 背景執行 `tools/check_cargo_engines.py`，以站內 v2 網格測試貨艙、散貨與行李門。門與整流罩、反推或檢查蓋各自從 0 到 100% 取樣，每隔 1% 檢查三角面相交。轉子與槳葉固定於停放姿態，未涵蓋特殊裝載坡道或擺尾。可在指令末加 `-- citationlong citationlat` 限定機型。兩架另執行 `tools/check_light_aircraft.py` 檢查翼根、機腹、門框與內裝，並以 `tools/check_light_glb.py` 確認匯出後的開關時序。

### 舊外部模型待辦

截至 v302，以下 19 型沒有可動節點，等缺模全數完成後再製作。逐型來源保留在 `data/model_inventory.json` 的 `staticModels`。另有 25 型有舊式動作但沒有獨立控制或轉子，另列 `legacyMotionModels`。

- Flightradar24　Airbus A220-100、Airbus A220-300、Airbus A318、Airbus A319、Airbus A320、Airbus A330-300、Airbus Beluga、Boeing 747-8、Boeing 757-300、Bombardier Dash 8 Q400、BAe 146、Leonardo AW139。
- FlightGear　McDonnell Douglas DC-9-30、McDonnell Douglas MD-82、McDonnell Douglas DC-10-30、McDonnell Douglas MD-11、Boeing 707-320、Boeing 717、Boeing 727-200。

### v304 引擎檢查蓋及維修視角

- `tools/build_light_aircraft.py` 的 m500、m350、pilot100i、bonanza 改以機身曲面實際切孔，左右蓋板各沿上緣轉動。機架、檢查口尺寸、管線走向及 66° 開角都是展示近似。M500 後段為收起的前輪預留空間。
- `tools/build_ga_blender.py` 的 archerlx、archerdx、c172、c182、c182t、c206、c208、c208b、da20、da40、kodiak900、p2010、pmentor、rv10、rv14、slingtsi、sr20、sr22、sr22t、velise 保留各自的小檢查口。上述 24 型共用 `tools/engine_bay.py`，依動力配置與機體站位建模。重建原模型後以 `tools/export_blender_glb.py` 另匯出 GLB。
- atr72、atr72f 的左右短艙及 concorde 的腹部檢修口使用局部曲面、機匣加強環、接頭與管路。完成原有地面開口與機體改型之後，對這三型各執行 `blender -b models/blender/<id>.blend --python-exit-code 1 -P tools/add_engine_bays.py`。這一步替換 Powerplant 前綴的靜態設備，保留原有貼圖與鉸鏈，並同步輸出三種格式。
- 參考 [Piper M500](https://www.piper.com/model/m500/)、[Pratt & Whitney PT6A](https://app.prattwhitney.com/2016-07-11-Grob-Aircraft-Selects-Iconic-PT6A-Engine-for-Aircraft-Update-Program)、[Lycoming TIO-540-AE2A](https://www.lycoming.com/sites/default/files/file/2025-09/60297-27%20-%20TIO-540-AE2A%20Series.pdf#page=15)、[Continental 500](https://continental.aero/500-series-avgas-engines/)、[CD-155](https://continental.aero/cd-155/)、[Austro E4](https://www.diamondaircraft.com/en/austro-engine/e4-series/overview/)、[Rotax 916](https://www.flyrotax.com/products/916-is-c)、[Velis Electro](https://www.pipistrel-aircraft.com/products/velis-electro/)、[PW100](https://app.prattwhitney.com/2024-07-23-RTXs-Pratt-Whitney-Canada-Celebrates-40-Years-of-PW100-Engine-Family)、[Olympus 593 實機照片](https://commons.wikimedia.org/wiki/File:Olympus_593_arp.jpg)。僅呈現檢視口可見的典型構造，不供維修使用。
- `tools/check_engine_access.py` 掃描 engine_access 及 fan_cowl。每片蓋按面積取 128 點測鄰近外皮，對新增設備逐扇測 101 種角度，並沿蓋板法線取樣設備可見性。Citation M2、CJ3 的近距離提示來自獨立風扇機匣，另用 `tools/check_light_aircraft.py` 檢查。這些抽樣不涵蓋任意視角或所有可能的動作組合。

## 50 型可動模型 v306–307（2026-12-24）

本批為互動圖鑑的首版。原廠或公開型錄用於比對尺寸、構型與外觀，資料頁另保留原有來源。下表逐型列出本次補充連結和照片使用範圍。不同型號會共用截面放樣與可動關節的建構函式。無公開站位的截面、窗柱、維修開口、內部和行程依外觀估計。窗片採著色面。動畫角度、收放與轉速只供觀察，不能用作維修或性能計算。

- 26 型直升機以旋翼直徑及旋轉時包絡標定比例，依構型分外露／涵道尾槳、滑橇／輪式，展示總距、尾槳變距、艙門與垂直升空。部分輪式收放以伸縮近似，沒有逐件複製連桿、週期變距與傳動機構。
- 9 型螺旋槳飛機與 11 型商務機依機身站位建立風擋與門片，按機型配置機鼻引擎、機尾雙發／三發及翼上短艙。HondaJet Elite II 的側窗另參照 [N420LR 實機照片](https://www.hondajet.com/-/media/HondaJet/Photos/PreOwnedAircraft/2023-Elite-II/2023-HondaJet-Elite-II_-42000240.pdf#page=10)。引擎檢查口及風扇罩下為簡化機件。
- 4 型滑翔機以展示翼展配置取景、座艙罩、減速板槽和主輪，網站檢視器以 [ASK 21 B 原廠手冊](https://www.alexander-schleicher.de/wp-content/uploads/2019/04/AS-Einzelprosp-21-B-d-e-03-2019-u-k.pdf#page=5) 的拖曳方式示意 ASK 21、ASK 21 B、Ventus 3 和 Arcus 無動力構型。顯示機鼻拖纜與脫鉤，拖機在畫面外。[AS 33 Me](https://www.alexander-schleicher.de/en/the-as-33-me-is-now-certified/) 以電動自力起飛，爬升後槳葉停轉、對正、折收支架與關門。
- 48 型有實拍圖，263 張裁圖含 19 型參考機，圖說標記差異。授權、作者、原圖與裁切紀錄在 `tools/airframe_photo_crops.json`，輸出在 `assets/reference/<id>/`。裁圖與模型各依自身來源使用。H140、Falcon 10X 及其他缺少合適實拍的部位仍待補。

### 重建與測試

在專案根目錄執行，以下為代表性機型。批次腳本可在參數末尾加入多個 ID。固定翼穿模測試須個別載入 .blend。Kodiak 100、Sling 2、Explorer 用 check_ga_blender，其餘 17 型固定翼用 check_light_aircraft。縮圖指令亦須逐型執行。integrate_airframes 讀取已裁切相片，保留已寫入的部位欄位。

```powershell
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_airframe_batch.py -- --export h145 as33me hondajet kodiak100
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_airframe_batch.py -- --glb h145 as33me
& D:/blender.exe -b models/blender/hondajet.blend --python-exit-code 1 -P tools/check_light_aircraft.py
& D:/blender.exe -b models/blender/kodiak100.blend --python-exit-code 1 -P tools/check_ga_blender.py
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_light_glb.py -- h145 as33me hondajet kodiak100
python -X utf8 tools/make_thumb.py models/h145.json assets/thumb_h145.png --solid
python -X utf8 tools/integrate_airframes.py
python -X utf8 tools/build_silhouettes.py
python -X utf8 tools/check_model_inventory.py
```

旋翼檢查以代表槳葉每 2° 掃一圈，另按機型抽測門與機身、起落架、活動翼面等指定組合 101 或 301 個位置。濾查固定窗片不涵蓋貼圖。GLB 回匯檢查節點動畫。測試不保證任意滑桿組合都無交疊。

### 各機資料與實拍

| ID | 機型與補充來源 | 裁圖數 | 參考構型或待補 |
|---|---|---:|---|
| `h125` | [Airbus H125](https://www.airbus.com/sites/default/files/2025-01/master-ground-rescue-booklet-h125.pdf#page=3) | 6 | — |
| `h130` | [Airbus H130](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master-ground-rescue-booklet-h130.pdf#page=4) | 7 | EC130 |
| `h135` | [Airbus H135](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h135/h135-technical-information) | 7 | EC135 |
| `h140` | [Airbus H140](https://mediaassets.airbus.com/pm_38_688_688059-3629woq429.pdf#page=9) | 0 | 待補實拍 |
| `h145` | [Airbus H145](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h145/h145-technical-information) | 6 | H145 VP-CPB |
| `h160` | [Airbus H160](https://www.airbus.com/sites/default/files/2025-01/h160_ground_rescue_booklet_original-issue-february-2021.pdf#page=3) | 7 | — |
| `h175` | [Airbus H175](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master_ec175_ground_rescue_booklet.pdf#page=3) | 7 | — |
| `h215` | [Airbus H215](https://mediaassets.airbus.com/pm_38_379_379537-bi15bmaais.pdf?fileName=brochure-h215.pdf#page=7) | 7 | AS332 L1 |
| `h225` | [Airbus H225](https://mediaassets.airbus.com/pm_38_379_379546-kkc8jtj990.pdf?fileName=brochure-h225.pdf#page=11) | 7 | — |
| `bell505` | [Bell 505 Jet Ranger X](https://www.bellflight.com/-/media/site-specific/bell-flight/documents/products/505/bell-505-product-specifications.pdf?hash=D295CEE8CDCBAB8ABC737B3C79056B6D&la=en#page=13) | 5 | — |
| `bell407` | [Bell 407GXi](https://www.bellflight.com/-/media/site-specific/bell-flight/documents/products/407-gxi/bell-407gxi-product-specifications.pdf?hash=D51F2D33A9C42618354EE89506B5BB89&la=en#page=11) | 5 | — |
| `bell429` | [Bell 429](https://de.bellflight.com/products/-/media/site-specific/bell-flight/documents/products/429/bell-429-product-specifications.pdf?hash=B4C85562BDA4F57876F7060C497754ED&la=en#page=12) | 1 | — |
| `bell412` | [Subaru Bell 412EPX](https://de.bellflight.com/products/-/media/site-specific/bell-flight/documents/products/412/subaru-bell-412epx-product-specifications.pdf?hash=BC3192BDF8BE3B20017194D7CEC7BBD5&la=en#page=10) | 6 | — |
| `bell525` | [Bell 525 Relentless](https://www.bellflight.com/products/-/media/site-specific/bell-flight/documents/products/525/bell-525-product-specifications.pdf?hash=0F30293B79198F98DA62416967950EC8&hash=0F30293B79198F98DA62416967950EC8&la=en#page=13) | 6 | — |
| `aw109` | [Leonardo AW109 Trekker](https://helicopters.leonardo.com/documents/16114711/0/AW109TrekkerM.pdf/7f347126-be89-33c5-0444-73e06ba59542?t=1738069613065#page=7) | 5 | AW109 G-DIDO |
| `aw119` | [Leonardo AW119Kx](https://helicopters.leonardo.com/documents/16114711/0/Commercial%2BProduct%2BRange.pdf?t=1677662230829#page=3) | 7 | — |
| `aw169` | [Leonardo AW169](https://helicopters.leonardo.com/documents/16114711/0/LDO_AW169_Brochure_2025.pdf/7f0a85a8-65cb-1b08-ce1e-b2be5637ea9d?t=1742381221152#page=7) | 6 | — |
| `aw189` | [Leonardo AW189](https://helicopters.leonardo.com/documents/16114711/18086843/AW189%2BRescue%2BServices.pdf#page=7) | 7 | — |
| `aw09` | [Leonardo AW09](https://helicopters.leonardo.com/documents/16114711/0/BROCHURE%2BAW09.pdf/92a4e520-7cd7-fc11-9528-4fc4d3702265?t=1694165614584#page=4) | 5 | SKYe SH09 HB-ZXC |
| `r22` | [Robinson R22 Beta II](https://www.robinsonheli.com/api/files/794/r22-brochure.pdf#page=6) | 7 | — |
| `r44` | [Robinson R44 Raven II](https://www.robinsonheli.com/helicopters/r44-raven-ii-clipper-ii) | 6 | — |
| `r44cadet` | [Robinson R44 Cadet](https://www.robinsonheli.com/helicopters/r44-cadet) | 1 | R44 |
| `r66` | [Robinson R66 NxG](https://www.robinsonheli.com/api/files/791/r66-turbine-brochure.pdf#page=6) | 6 | — |
| `md500e` | [MD Helicopters MD 500E](https://www.mdhelicopters.com/wp-content/uploads/2023/04/MD_500E_Product_Spec.pdf#page=14) | 6 | — |
| `md530f` | [MD Helicopters MD 530F](https://www.mdhelicopters.com/wp-content/uploads/2023/04/MD_530F_Product_Spec-2023.pdf#page=15) | 6 | MD 530F |
| `s92` | [Sikorsky S-92A+](https://lockheedmartin.com/content/dam/lockheed-martin/rms/documents/s-92/9244_S-92%20MM_Brochure_2024_1.pdf#page=14) | 7 | — |
| `m700` | [Piper M700 Fury](https://www.piper.com/wp-content/uploads/2024/02/2026_M700_Brochure.pdf#page=5) | 4 | PA-46 M350 |
| `tbm910` | [Daher TBM 910](https://www.flythetbm.com/pims/pim_910.pdf#page=17) | 7 | TBM 900 |
| `tbm960` | [Daher TBM 960](https://www.tbm.aero/documents/file/123#page=12) | 2 | — |
| `pc12pro` | [Pilatus PC-12 PRO](https://www.pilatus-aircraft.com/assets/files/Brochures/PC-12-PRO/PC-12-PRO-Brochure-web.pdf#page=41) | 4 | PC-12 |
| `denali` | [Beechcraft Denali](https://beechcraft.txtav.com/-/media/beechcraft/files/product-card/denali_product_card.ashx#page=2) | 6 | — |
| `kodiak100` | [Daher Kodiak 100 Series III](https://huginnaviation.com/wp-content/uploads/2025/05/K100-and-K900-Comparison.pdf#page=2) | 8 | — |
| `sling2` | [Sling 2](https://slingaircraft.com/wp-content/uploads/wpfd/preview_files/Sling-2-LSA-Maintenance-Manual-Rev-2.9%287a1bc993c84aa757a165fbc2984ae42f%29.pdf#page=23) | 7 | — |
| `explorer` | [Pipistrel Explorer](https://www.pipistrel-aircraft.com/wp-content/uploads/2026/09/Pipistrel_Explorer.pdf#page=4) | 5 | Virus SW 127 |
| `da50` | [Diamond DA50 RG](https://www.diamondaircraft.com/en/private-owners/aircraft/da50/tech-specs/) | 3 | DA50 2007 |
| `f2000lxs` | [Dassault Falcon 2000LXS](https://www.dassaultfalcon.com/businessjets/falcon-2000lxs/) | 7 | — |
| `f900lx` | [Dassault Falcon 900LX](https://www.dassaultfalcon.com/app/uploads/2023/01/Falcon-900LX-Backgrounder.pdf#page=7) | 6 | — |
| `f6x` | [Dassault Falcon 6X](https://www.dassaultfalcon.com/app/uploads/2023/02/Falcon-6X-backgrounder_July-2022.pdf#page=8) | 6 | — |
| `f8x` | [Dassault Falcon 8X](https://www.dassaultfalcon.com/app/uploads/2023/02/Falcon-8X-backgrounder_-Sept-2020.pdf#page=7) | 6 | — |
| `f10x` | [Dassault Falcon 10X](https://www.dassault-aviation.com/wp-content/blogs.dir/1/files/2026/06/Falcon-10X-backgrounder-information-19-June-26.pdf#page=8) | 0 | 待補實拍 |
| `phenom100ex` | [Embraer Phenom 100EX](https://embraer.com/media/03xjembo/114-2024-brochure-phenom-100ex-40-fb-digital.pdf#page=21) | 4 | Phenom 100 |
| `phenom300ev` | [Embraer Phenom 300EV](https://embraer.com/media/prehi32t/114-2025-brochure-phenom-300e-18-fb-eletronic.pdf#page=10) | 6 | Phenom 300E |
| `praetor500e` | [Embraer Praetor 500E](https://www.embraer.com/media/a1ubdore/brochure-praetor-500e-electronic.pdf#page=28) | 5 | Praetor 500 |
| `praetor600e` | [Embraer Praetor 600E](https://embraer.com/media/szcn4t4f/brochure-praetor-600e-electronic.pdf#page=20) | 6 | Praetor 600 |
| `pc24` | [Pilatus PC-24](https://www.pilatus-aircraft.com/assets/files/Brochures/PC-24/Pilatus-Aircraft-Ltd-PC-24-Factsheet.pdf#page=3) | 3 | — |
| `hondajet` | [HondaJet Elite II](https://www.hondajet.com/-/media/HondaJet/Documents/Technical-Papers/Elite-II/HondaJet-Elite-II-Brochure_091126.pdf#page=12) | 9 | — |
| `ventus3` | [Schempp-Hirth Ventus 3](https://www.schempp-hirth.com/fileadmin/schempp-hirth/Resources/Documents/Prospekte/Ventus-3_Prospekt_alle_Modelle_Doppelseiten.pdf#page=1) | 3 | — |
| `arcus` | [Schempp-Hirth Arcus](https://www.schempp-hirth.com/en/sailplanes/arcus) | 3 | Arcus T |
| `as33me` | [Alexander Schleicher AS 33 Me](https://www.alexander-schleicher.de/en/flugzeuge/as-33/) | 2 | — |
| `ask21b` | [Alexander Schleicher ASK 21 B](https://www.alexander-schleicher.de/en/flugzeuge/ask-21-b/) | 5 | ASK 21 |

### 2026-12-24 · v308 · 同批 50 型外形及機械檢查

模型為互動展示用。沿用上表的各型長度、展長、站位與對照資料。弧線、間隙、簡化的門板鉸鏈及時序是模型擬合值，並非維修或製造圖面的尺寸。

- **26 型直升機**：機鼻及下巴曲率、玻璃角度、座艙頂、尾樑根和收束、滑橇彎曲及輪式機側艙依外形參數分開。核對了 [H140 的 T 尾](https://www.airbus.com/en/newsroom/press-releases/2025-03-airbus-introduces-the-light-twin-engined-h140-to-its-range)、[H160 的 12° 傾斜涵道](https://www.airbus.com/en/newsroom/press-releases/2018-04-50th-anniversary-of-the-trademark-fenestron)、[S-92 的單側平尾](https://sikorskyarchives.com/home/sikorsky-product-history/helicopter-innovation-era/sikorsky-s-92/)。保留 R44 家族相近座艙輪廓，[Cadet 後部為載物區](https://www.robinsonheli.com/helicopters/r44-cadet)。另參考 [MD Helicopters 改型資料](https://www.mdhelicopters.com/fielded-fleet-upgrades/) 分開 500E 與 530F 的尾樑、尾部和旋翼。
- **20 型固定翼動力機**：風擋立柱、機鼻截面、機尾收束及翼尖分型。TBM 910 和 960 保留共同機身，依 [Daher 的 Raptor 槳說明](https://www.daher.com/en/daher-launches-the-tbm-960-very-fast-turboprop-aircraft-with-digital-power/) 調整 960 槳葉。另核對 [Sling 2 座艙罩](https://slingaircraft.com/wp-content/uploads/wpfd/preview_files/Sling-2-Pilot-Operating-Handbook-Rev-2.7%28a3c5e98cbfa4ee6526dd52b58feff672%29.pdf#page=108) 及 [Explorer 減速板](https://www.pipistrel-aircraft.com/products/explorer/)。
- **主輪艙**：17 型在固定網格切出孔位，加內壁及獨立外門軸。依 [TBM 900 系列雙片滑門](https://www.aircraftrecognitionguide.com/socata-tbm-series)、[HondaJet 封閉輪艙](https://www.hondajet.com/-/media/HondaJet/Documents/Technical-Papers/PDF/Journal_of_Aircraft_Vol42_No3_P755_P764_HondaJet.pdf#page=6) 分開動作。PC-24 的單前輪及左右雙主輪見 [Pilatus 原廠建模圖](https://www.pilatus-aircraft.com/assets/files/Model-Building-Plans/PC-24-Model-Building-Plan.pdf#page=4) 與 [原廠規格](https://www.pilatus-aircraft.com/assets/files/Brochures/PC-24/Pilatus-Aircraft-Ltd-PC-24-Air-Ambulance-Brochure.pdf#page=41)。[飛行評測第 5 頁](https://oldwww.pilatus-aircraft.com/data/news/BCA_PC-24_Flight_Review_2018_Non-Printable.pdf#page=5) 描述三片前門及主輪收妥時外輪可見。並非每型的封閉範圍都有同等完整的資料。
- **4 型滑翔機**：分開機鼻切線、艙罩肩部、座艙後方曲線、翼尖及垂尾根部。驗證副翼、襟翼、減速板、方向舵、升降舵及適用的可收輪組和動力支架。
- **重驗方式**：按上節重建。普通 Python 執行 `tools/check_airframe_profiles.py`，將壓縮座標還原，檢查退化面、索引、接地、預算、整機座標及索引是否完全相同。機身沿長度切 50 段比對歸一化的上下左右包絡，分數只用於排序近似者。未比對拓撲置換。用 Blender 在各型 .blend 執行 `check_light_aircraft.py`（17 型，101 姿態）或 `check_ga_blender.py`（3 型，301 姿態）。另在 Blender 用 `check_airframe_batch.py -- --glb` 加 26 型旋翼機、4 型滑翔機及上述 17 型 ID，檢查站內模型。主槳取兩檔槳距、尾槳三檔，各以代表葉片每 2° 檢查一圈。全批用 `check_light_glb.py` 回匯。抽樣通過僅代表指定組合未測得交疊。

### 2026-12-24｜網頁的旋翼顯示

檢視器用旋翼直徑估算展示轉速，轉軸方向沿用模型，高速時用透明圓盤及槳尖軌跡模擬殘影。這些是網頁的效果，Blender、GLB 保留便於檢視部件的慢速時間軸。舊 `heli` 仍為 FR24 通用四槳葉機體，分離原有主、尾旋翼後可轉動，沒有按真實 AW139 重建機身和旋翼。
