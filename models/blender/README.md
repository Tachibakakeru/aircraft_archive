# Concorde — 量產客機模型 v455

本版為原創教學重建，以英航 100 席配置為例。機長含探針 62.10 m、翼展 25.56 m、高 11.40 m，輪距 7.72 m、軸距 18.19 m。Blender 單位為公尺，機鼻 +X、左舷 +Y、上方 +Z。站內 v2 以機長正規化為 12，上方 +Y。保留原始來源、照片連結和授權，未將參考照片作為模型貼圖。

### 重建與驗證

從專案根目錄依序重建。建模、地面開口、機匣內裝各跑一次。機匣步驟會更新 Blender、GLB、站內 JSON。只執行第一步會缺少地勤組件。重建資料文案前先確認沒有待保留的人工編輯。

```powershell
blender -b --python-exit-code 1 -P tools/build_concorde_blender.py
blender -b --python-exit-code 1 -P tools/add_ground_access.py -- concorde
blender -b models/blender/concorde.blend --python-exit-code 1 -P tools/add_engine_bays.py
python tools/register_concorde_model.py
python tools/make_thumb.py models/concorde.json assets/thumb_concorde.png
python -c "import sys;sys.path.insert(0,'tools');import build_silhouettes as b;b.silhouette('concorde')"
python tools/check_model_inventory.py
python tools/check_concorde_model.py
python tools/check_legacy_exports.py concorde
blender -b --python-exit-code 1 -P tools/check_concorde_clearance.py
blender -b --python-exit-code 1 -P tools/check_ground_access.py -- concorde
blender -b --python-exit-code 1 -P tools/check_engine_access.py -- concorde --detail
node tools/check_takeoff.cjs
```

### 看哪些地方

- 機鼻控制先讓六片式遮風罩往前下方滑入機鼻，25% 機鼻仍水平，55% 指向起飛的 5°，滿行程為降落的 12.5°。站內起飛示範沿飛行時間線控制機鼻，爬升後才升起遮風罩。
- 六片升降副翼的俯仰動作同向，網站用 `elevonMix` 把差動滾轉疊加在中、外兩對，限制總行程。雙段方向舵、翼下作動器罩與引擎上方的固定翼段分開建模。協和號沒有傳統襟翼、水平尾翼或民航渦扇的風扇罩。
- 前輪向前，主架縮短後向內，防擦尾輪向後。主輪擋水板、煞車和輪軸用 `truckHardware` 隨輪架俯仰。四根主軸與輪轂、前叉與前軸、前輪轂與軸是 6 組機械接口。請用本版全行程檢查驗證，不能套用 v454 的歷史清單。
- 四具 Olympus 593 Mk 610 有前後可變斜板、擴壓道、低壓壓氣機轉子、再燃燒段及上下反推斗。打開 8 片檢修門可看見機匣與管路。客艙前 40 後 60 席，兩扇左側客門、四扇勤務門、後艙和機腹行李艙可分開操作。腹艙門往上向左收，固定網分列前後。
- Blender、GLB 第 1–61 格展示主要動作，61–121 格回到停機狀態，121–187 格展示地勤開口，187–229 格才操作反推。網站可自由組合的控制不等於 GLB 的單一時間軸。

### 依據與限制

[英航座位及規格](https://www.britishairways.com/content/information/about-ba/history-and-heritage/celebrating-concorde) · [量產型尺寸](https://www.heritageconcorde.com/airframe-dimensions) · [早期總佈置圖，僅參考輪廓](https://api.pageplace.de/preview/DT0400.9781472827807_A35505450/preview-9781472827807_A35505450.pdf#page=13) · [機鼻和遮風罩](https://www.heritageconcorde.com/nose-and-visor-operations) · [飛控](https://www.heritageconcorde.com/concorde-elevons-and-rudder) · [主輪](https://www.heritageconcorde.com/mainlandinggear) · [前輪](https://www.heritageconcorde.com/nose-landing-gear-steering) · [尾輪](https://www.heritageconcorde.com/tail-bumper-landing-gear) · [BEA 圖 4 擋水板](https://bea.aero/fileadmin/uploads/tx_elydbrapports/f-sc000725a.pdf#page=25) · [進氣道](https://www.heritageconcorde.com/air-in-take-system) · [噴嘴](https://www.heritageconcorde.com/variable-exhaust-nozzles)。

曲面站位、遮風罩滑軌、支架行程、輪架角度、舵面偏角、壓氣機葉片數、燈具與機匣配管、座椅和內裝依視覺與淨空近似。模型沒有完整液壓系統、供油配平模擬或可操作駕駛艙。抽樣檢查涵蓋分件間接觸，無法證明同一剛體內所有三角面皆不相交。

以下為早期版本歷程。重建指令和現況以本節為準。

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

September 2026 export: 325 meshes, 12 hinge groups. Main bogies and inner pistons translate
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

協和號 v455 兩個客艙入口與四個勤務入口使用兩組滑桿，機腹行李門向內上方開啟。兩座 Olympus 短艙底部各有四片檢修門。門片數量與啟閉方向取自機型資料，鉸鏈支點、展示角度及艙口內襯依站內網格近似。艙內呈現開口與內襯深度。 [客艙與勤務門](https://www.heritageconcorde.com/concorde-fuselage-doors) · [機腹行李艙](https://www.heritageconcorde.com/concorde-lower-baggage-compartment) · [Olympus 短艙](https://www.heritageconcorde.com/concorde-olympus-593-mk610-engines) · [Airbus A321 地勤圖](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A321_20250715.pdf)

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
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_a321neo_blender.py -- a321xlr
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/add_ground_access.py -- a321xlr
& D:\blender.exe -b models/blender/a321xlr.blend --python-exit-code 1 -P tools/check_gear_clearance_blender.py
& D:\blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_ground_access.py -- a321xlr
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

## 最後 44 型外觀研究（2026-12-24，本機預覽）

`tools/fleet44.py` 逐型記錄機長、翼展、機高與正規化截面站位，`tools/build_fleet44.py` 按站位放樣。機身、艙門、玻璃與整流罩採曲面，機翼依展向生成翼型。共用的是建模方法與部分簡化機構。不同機型以引擎位置、翼型、風擋、機身站位、尾翼、輪列、槳葉與可動部位區分。

**對照範圍**　逐架資料來源及適用限制見 [fleet44_references.json](../../tools/fleet44_references.json)。Antonov 的 22 型中，21 型有原廠線圖。An-140 補用 Commons 線圖。民用機以原廠尺寸、圖冊與實機照片為主，部分只有正側面或同系列資料。Twin Otter 為輪式，XCub 取尾輪型，P2012 Traveller 取四葉槳版，P2012 STOL 取三葉槳與 16.6 m 翼展。參考圖只用於觀察，不隨模型再散布。

**概念外形**　C929 以 [商飛早期 CR929 資料](https://m.comac.cc/mt/202104/08/t20210408_7312816.shtml) 為比例基礎，非定型實機。C939 未取得官方三視圖、實機照片或完整規格，長寬高數字只作假想造型的縮放參數，站內翼展維持未公布並略過實尺疊圖。

**動作範圍**　每型有 7 至 13 組機械控制，另有引擎轉速。視構型提供對轉槳、機頭貨艙、後貨艙跳板、風扇罩或活塞引擎檢修蓋。操縱面的角度、輪架俯仰、輪艙蓋、滑移收輪機構與門鉸鏈為教學簡化。起飛軌跡、引擎轉速和滑跑距離不作性能資料。內部僅在開口製作局部示意。GLB 採 5 秒循環展示，網站的獨立滑桿和起飛鏡頭由 viewer 控制。

在專案根目錄執行 PowerShell，Blender 以背景模式運作。

```powershell
$airframes = (Get-Content -Raw tools/fleet44_references.json | ConvertFrom-Json).PSObject.Properties.Name
& D:\blender.exe -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export $airframes
python tools/integrate_fleet44.py
python tools/check_model_inventory.py
& D:\blender.exe -b --python-exit-code 1 -P tools/check_fleet44.py
& D:\blender.exe -b --python-exit-code 1 -P tools/check_light_glb.py -- $airframes
node tools/check_takeoff.cjs "Three.js-r128-模組的絕對路徑"
```

`check_fleet44.py` 使用匯出後的量化網格。襟翼與有滑軌罩機型的前罩取 101 點，輪胎與輪艙門取 51 點，其餘選定配對依程式抽樣。包含分開的擾流板／襟翼及活動艙門測試。這些抽樣不涵蓋任意滑桿組合，也無法證明實機機械結構或航空適航性。

### 44 型第二輪 · 幾何與可動件檢查

`tools/fleet44.py` 的 `DETAIL` 按機型定義尾根與翼端、截面指數、機鼻半徑和下垂程度，和 `TYPES` 的尺寸、翼位等一起使用。係數為展示近似值。對照來源見 `tools/fleet44_references.json`。360ER 以短艙與輪組區分，保留 360 的機身與翼面。P2012 Traveller 翼端微翹，STOL 與 P2006T NG 分別使用長翼與獨立翼尖小翼。

在上面的既有檢查之外，再對量化後的站內模型執行下列指令。省略 `--` 後的 ID 可跑整批。

```powershell
& D:\blender.exe -b --python-exit-code 1 -P tools/check_fleet44_motion.py
& D:\blender.exe -b --python-exit-code 1 -P tools/check_fleet44_motion.py -- an14 visionjet
```

- 檢查固定翼與機身、引擎與支撐結構、尾翼與機身。T 尾或雙垂尾可經另一個翼面連接。比對固定和活動玻璃與各自的蒙皮。
- 舵面、艙門、反推套筒及引擎罩等逐 1% 檢查固定網格，含可負偏轉的另一半行程。動件配對先以掃掠範圍篩選，再抽樣單向 7 點、雙向 11 點的組合。收輪後對輪組及支柱頂點以十個方向檢查包覆。
- SWEEP 的數字是各受測動件對固定網格的取樣次數。輪組對艙門、螺旋槳旋轉及襟翼對前罩由 `check_fleet44.py` 另測。抽樣之間及未列入的多軸組合仍可能有干涉。

### Airbus BelugaXL / A330-743L（本機複核中）

[Airbus A330-700L 機場規劃手冊，2025 年 12 月](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330-700L_20251201.pdf) 的 2-2-0、2-3-0、2-6-2、2-7-0 與 7-2-0 提供整機外廓、貨艙地板、主貨門和輪組基準。L 63.10 m、B 60.30 m、H 18.90 m。輪距 10.68 m，軸距 22.19 m。主門向上 60°，駕駛艙固定。收輪時由前架和兩個內收主架帶動輪組，雙軸輪架另有俯仰鉸鏈。翼面角度、密封條、內部支架、輪架卸載角度及動作時間為示意，並非製造資料。

[Airbus 白鯨彩繪](https://www.airbus.com/en/newsroom/news/2018-07-putting-a-smile-on-the-belugaxls-face) 與 `tools/fleet44_references.json` 內的 F-GXLH、F-WBXL 實拍用於輪廓與位置核對。以程式重繪二號機兩側彩繪，手繪字形和色彩近似，沒有將照片用作貼圖。品牌與標記權利仍歸各權利人。風扇、維修罩、反推門另參考 [Trent 700](https://www.rolls-royce.com/~/media/Files/R/Rolls-Royce/documents/civil-aerospace-downloads/High-Res-posters/High-Res-poster-Trent-700.pdf) 與 [Safran A330ceo 反推裝置](https://www.safran-group.com/products-services/airbus-a330ceo-thrust-reversers)。

```powershell
python tools/paint_belugaxl.py
& D:\blender.exe -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export belugaxl
& D:\blender.exe -b --python-exit-code 1 -P tools/check_belugaxl_motion.py
& D:\blender.exe -b --python-exit-code 1 -P tools/check_light_glb.py -- belugaxl
```

### L 410 NG ｜ 2026-12-24

- [Aircraft Industries 機型頁](https://www.let.cz/en/l410ng)及[原廠型錄](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf)的正面、側面尺寸圖、航機實拍與客艙配置圖。機長 15.10 m、翼展 19.48 m、機高 5.97 m。平尾展長 6.75 m、槳盤直徑 2.30 m、兩發間距 4.82 m。輪距 3.65 m、軸距 3.67 m。
- 以機鼻為站位零點，重建長行李艙鼻段、座艙玻璃、加高翼盒、無油箱的圓翼尖、外張平尾、鰭背及腹部。機翼、發動機與控制面各自成件。主輪以縱向軸內折，前輪隨拖臂收納。用輪心三點檢查軌跡曲率，並以實際輸出網格檢查艙門及機身遮蔽。
- [L 410 UVP-E20 家族手冊第七節](https://x-plane.hu/L-410/download/L410%20Flight%20Manual.pdf#page=374)供後方雙門上掀順序及飛控原理參考。機構止點、收放時序、翼剖面、內裝及配色按公開資料近似，不能作維修或操作資料。艙內僅建立從門口能看見的部分。
- 重建 `blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export l410ng`。驗證 `blender -b --python-exit-code 1 -P tools/check_l410ng_motion.py -- 100` 與 `blender -b --python-exit-code 1 -P tools/check_light_glb.py -- l410ng`。

### Cirrus Vision Jet G3（SF50）｜2026-12-24

- [Cirrus 產品頁](https://cirrusaircraft.com/aircraft/vision-jet/)與[G3 型錄](https://cirrusaircraft.com/wp-content/uploads/2014/11/VisionJet_G3_ProductBrochure_2026_LOWRES.pdf)的外形、座艙入口實拍及藍色塗裝。各版本長度的公制換算有差異，採用原廠共同列出的 30.7 ft，翼展 38.7 ft、機高 10.9 ft。前後輪心距 11.1 ft、主輪輪距 11.2 ft，依 [SF50 飛行手冊圖 1-1、1-2](https://flightsimcoach.com/wp-content/uploads/2020/12/SF50-POH.pdf#page=20)校準。
- [SF50 Pilot’s Information Manual 第 2、6 節](https://www.scribd.com/document/924929203/SF50-Pilot-s-Information-Manual-Perspective-Touch-Revision-9)提供同型飛機的動作依據。前輪向前收，主輪向內收，支柱有整流板，輪窩底部開放。左右翼各有一片襟翼與副翼，沒有沿用舊模型的八片擾流板。V 尾舵面混合偏航與俯仰，配平片跟隨母舵面。上下分離式客艙門含摺疊踏階。座椅、艙內可見區域、轉軸位置、動作時序、連桿、姿態限制和局部曲面為公開資料下的近似。
- 背景重建 `blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export visionjet`。驗證 `blender -b --python-exit-code 1 -P tools/check_visionjet_motion.py -- 250` 與 `blender -b --python-exit-code 1 -P tools/check_light_glb.py -- visionjet`。翼下保留輪窩開口，輪胎不應穿出翼背。檢查前輪艙門鉸銷的實際接合。

### ACJ TwoTwenty（BD-500-1A10）｜2026-12-24

- 依 [Airbus ACJ 首飛公告](https://www.airbus.com/en/newsroom/press-releases/2021-12-newly-launched-acj-twotwenty-completes-first-flight)、[ACJ 原廠型錄](https://www.acj.airbus.com/sites/g/files/jlcbta131/files/2021-11/20210720_ACJ%20TwoTwenty%20Brochure%20update_234x165mm_06%20%281%29%20%281%29.pdf#page=19)與[原廠實機照片](https://www.acj.airbus.com/sites/default/files/styles/w1920h960/public/2021-11/ACJ%20TwoTwenty%20on%20ground-21.webp?h=5190e139&itok=WabSauki)。[FAA 機型代碼](https://www.faa.gov/documentLibrary/media/Order/2021-10-07_Order_JO_7360.1F_Aircraft_Type_Designators.pdf#page=146)為 BCS1。首飛日 2021-12-14，型錄列出的 5,650 海里為 8 人條件。塗裝取白底金線，未複製註冊號、商標或指定客戶布局。
- [Airbus A220 ACP，BD500-3AB48-13800-00](https://mediaassets.airbus.com/pm_38_945_945825-4xwkn1oo4y.pdf?fileName=a220-aircraft-characteristics-publication-acp-oct-2026.pdf#page=152) 以 A220-100 表格為準。PDF 第 73、74、99–107、152–160 頁。全長 34.9758 m、加油狀態翼展 35.0855 m、平尾 12.2644 m、機高 11.4986 至 11.7805 m。前後輪距 13.0988 m，主輪距 6.731 m。前輪雙胎中心距 0.4717 m，主輪雙胎中心距 0.889 m。圖面 W 欄公制印值與英制不合，依 135.2 英吋定位，用側視圖交叉檢查。客艙和勤務門分別按所在側和站位切出開口。右前後下貨艙門向上打開，客艙門以兩鉸鏈近似連桿軌跡。
- [EASA 型別證書第 13 頁](https://www.easa.europa.eu/en/downloads/20964/en#page=13)核對輪胎 27×8.5R12 與 H42×15R21。[型系技術資料](https://www.scribd.com/document/492445630/Airbus-A220-Technical-Training-Manual-General-Familiarization-Bombardier-CSeries-CS300)及[Airbus 回收手冊](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-12/A220-300ARP-Issue106-00-27Nov2025.pdf#page=542)供四扇前輪艙門、主輪局部外露、每翼四片縫翼、兩片襟翼及五片擾流板的機構參考。[Pratt & Whitney PW1500G](https://prd-sc102-cdn.rtx.com/-/media/pw/products/commercial-jet-engines/pratt-and-whitney-gtf/family/files/pw_gtf_pc_pw1500g_2021_web.pdf#page=2)風扇 73 英吋。錐帽短亮紋按照片示意。未取得原廠數位曲面、門與翼面精確限位和維修數據，動作時序、內構、風扇剖面、窗格及鉸鏈僅為教學模型。
- 重建與驗收分別以 Blender 背景模式執行 `tools/build_airframe_batch.py -- --export acj220`、`tools/check_acj220_motion.py -- 200` 和 `tools/check_light_glb.py -- acj220`。翼面裝配沿用共用分件方法，平面投影、翼根開口、翼梢與吊架獨立定義。內側整流罩開度限制 26° 是顯示模型避免與縫翼干涉的設計值。

### Beechcraft Baron G58 · TH-2538 起

[Textron 2022 規格書](https://txtav.com/-/media/textron-aviation/images/demo-downloads/baron/baron-g58-specification-and-description.pdf#page=11) 圖 1、圖 2 及第 4 至 12 節為比例與外形基準。長 9.09 m，翼展 11.53 m，高 2.97 m，平尾跨距 4.85 m。圖 1 的橫向 2.92 m 用於主輪距，前後軸距約 2.52 m 依側視圖估算。2022 版 §7.3 的輪胎表與正面圖的輪徑大小關係不一致，採正面與側面圖估算輪徑。未公開曲面、座椅、門框與起落架內部、鉸鏈位置、作動速率及機械止點皆為觀察用近似。

[較早期 G58 規格書](https://africair.com/wp-content/uploads/2016/03/Baron-G58-Specification-Description-TH-2453-to-TBD-Revision-A.pdf#page=12)、[G58 訓練手冊](https://www.abul.org.br/biblioteca-digital/182/download#page=125)、[G58 實拍](https://www.carolinajet.com/aircraft-1/2014-beechcraft-g58baron-n592wt-ke98l-5pht2-bm5yl-e7ps6-jxsnw)、[飛行手冊](https://manualzz.com/doc/54716267/beechcraft-baron-g58-pilot-operating-handbook) 補充收放方向、外門和內門連動、起飛襟翼、機身右側門及螺旋槳參考。原廠圖色帶以自建幾何表現，未嵌入原廠圖或照片。採 77 in 三葉槳，獨立變距、兩組轉子、四片檢修蓋，罩內有六缸配置示意。起飛示範不下襟翼，手動可操作。

以 Blender 後台執行 `tools/build_airframe_batch.py -- --export baron` 產出 v2、BLEND、GLB。執行 `tools/check_baron_motion.py -- 230` 和 `tools/check_light_glb.py -- baron` 查輸出，更新縮圖與剪影。運動測試包含輪胎收妥後十方向遮蔽、末段加密取樣、飛控相鄰動作、與槳距聯動的槳盤掃掠。僅豁免指定軸承、鉸銷及配合接點，不代表所有動態組合都已經過力學驗證。

## King Air 260、360、360ER（v331）

- [260](https://beechcraft.txtav.com/en/king-air-260) 採 13.36 × 17.65 × 4.57 m、PT6A-52、四葉 93 in 槳、五個主要圓窗。參考 [B200 訓練圖](https://www.pilot18.com/wp-content/uploads/2018/01/Beechcraft-King-air-BE200.pdf#page=25) 及 [260 套件](https://raisbeck.com/wp-content/uploads/2022/02/Raisbeck_King_Air_260-250_EPIC_Platinum.pdf#page=2)。採藍色短艙和翼上行李艙選配。
- [360](https://beechcraft.txtav.com/en/king-air-360) 採 14.22 × 17.65 × 4.37 m、PT6A-60A、七個主要圓窗和 [McCauley C780 後掠槳](https://media.mccauley.txtav.com/230837-mccauley-s-new-high-performance-propeller-for-beechcraft-king-air-b300-series-achieves-faa-certification/)。260、360 的 [Raisbeck 行李艙](https://ipsl.aero/Documents/Raisbeck/Brochures/Raisbeck_Crown_Wing_Lockers_Brochure.pdf) 有連續開口、前鉸鏈、束帶與內框。未模擬撐桿負載。
- [360ER](https://beechcraft.txtav.com/en/king-air-360er) 採同樣外廓長寬高、加大輪胎、Hartzell 四葉槳、後短艙油箱與加油口，依 [特殊任務型錄](https://specialmissions.txtav.com/-/media/special-missions/brochures/special_missions_king_air_360er_brochure.pdf#page=4) 的選配大貨門建模。外框與內梯門開啟互鎖。航程採官網 2,690 海里，任務型錄的 2,692 海里為另一筆公布值。槳徑 105 in 依 [同系合約資料](https://www.ekab.gr/files/2024/12/APA-Agreement-SNF-FJC-FM-120-12-10-24-FINAL-With-Exhibits-v1-1.pdf#page=43) 推估，非該架實測值。
- 360 和 ER 的共同站位參考 [350i 圖 1](https://www.sfsaviation.ch/files/177/King%20Air%20350i%20Specification%20and%20Description%20%28FL-1161%20and%20on%29.pdf#page=11)，260 與兩個長機身版本分開設計窗距、軸距、機身和塗裝。三型各用當代產品圖與規格核外廓，未公開內構、曲面、油箱、門框、輪艙與轉角屬展示估算。照片用於觀察，不打包進模型。

Blender 背景執行 `tools/build_airframe_batch.py -- --export kingair260 kingair360 kingair360er`。再以 `tools/check_kingair_motion.py -- 190 kingair260 kingair360 kingair360er` 驗證尺寸及機構行程，以 `tools/check_light_glb.py -- kingair260 kingair360 kingair360er` 重讀匯出動畫。測試確認收妥後三軸輪組遮蔽、四段襟翼、引擎蓋、舵面和艙門相交，僅接受明列的裝配接點。網站起飛示範及 ER 梯門與主門互鎖另由 `tools/check_takeoff.cjs` 驗證。

## Piper PA-44-180 Seminole（v335）

- 參考 [Piper VB-2636 圖 1-1](https://www.thrustflight.com/wp-content/uploads/2026/04/PA44-2023-seminole-poh.pdf#page=18)、[2023 規格表](https://www.piper.com/wp-content/uploads/2023/03/2023_Seminole-Single-Spec-Sheet_no_price.pdf)、[外部塗裝](https://www.piper.com/wp-content/uploads/2019/01/Seminole-scheme.png)、[正面照片](https://www.piper.com/wp-content/uploads/2019/01/Seminole-Trainer-Class-Piper-Aircraft-1-1-e1559309238916.jpg) 和 [實機側面](https://commons.wikimedia.org/wiki/File:Piper_PA-44_Seminole_(8736186034).jpg)。長 8.412 m、高 2.591 m、翼展 11.75 m，主輪距 3.212 m，軸距 2.56 m，全動平尾展長 3.048 m。採 IO-360-B1G6 和 LIO-360-B1G6，左右各一具 74 吋雙葉槳，槳盤上緣向機身轉。
- [舊型零件圖](https://mxdocs.thrustinstitute.com/wp-content/uploads/2025/06/Piper-PA-44-IPC.pdf#page=120) 與 [機構圖](https://mxdocs.thrustinstitute.com/wp-content/uploads/2025/06/Piper-PA-44-IPC.pdf#page=201) 輔助判讀構造，未直接移植到新機型。對照 [主輪收妥外觀](https://www.australianflying.com.au/news/a-seminole-moment)，內折主輪在翼下露出胎側，支柱有護板，前輪向後收進雙門。右側前座艙門帶側窗，後行李門上掀。翼襟翼與引擎下方兩片獨立冷卻襟翼分開，起飛示範開啟冷卻襟翼、機翼襟翼維持收起。座艙、引擎內部、輪艙、局部曲面、連桿尺寸與時序為展示近似。
- 以 Blender 背景執行 `tools/build_airframe_batch.py -- --export seminole`，再執行 `tools/check_seminole_motion.py -- 241`、`tools/check_light_glb.py -- seminole`。檢查車輪十方向遮蔽、收輪末段、艙門、T 尾與配平、槳距與旋轉掃掠。共用 GLB 動畫中前輪轉向保持回中到 2.26 秒後，重讀檢驗須含地面偏轉。

## Diamond DA42-VI 與 DA62（v337）

- DA42-VI 依 [Diamond 規格](https://www.diamondaircraft.com/en/private-owners/aircraft/da42/tech-specs/)、[尺寸圖](https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/da42/DA42-tech-specs-dimensions.png)、[原廠型錄](https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da42/DA42-VI_Product_Folder_2025_SCREEN.pdf) 及 [DA42 NG AFM 7.01.16-E 修訂 5 三視圖](https://clearflight.co.uk/wp-content/uploads/2024/01/DA42VI_AFM.pdf#page=38)。8.56 × 13.55 × 2.49 m，主輪距 2.95 m，軸距 1.735 m。採 [EASA A.005](https://www.ikaros.dk/wp-content/uploads/Filer/Diverse/OYJNK/TCDS_EASA_A_005_DA42-Series-issue_43_page19topage26.pdf#page=6) 的 NG 操縱面範圍。副翼上偏 25°、下偏 15°，升降舵上偏 15.5°、下偏 13°。起飛展示使用 [短場 APP](https://clearflight.co.uk/wp-content/uploads/2024/01/DA42VI_AFM.pdf#page=298)。168 hp AE300、雙 1.90 m 三葉槳。[座艙](https://www.diamondaircraft.com/fileadmin/_processed_/e/a/csm_DA42-VI_Highlight_2_Airframe_Bild_3_47c6087a03.jpg)、[機腹實照](https://www.diamondaircraft.com/fileadmin/_processed_/f/7/csm_DA42-VI_DSC8712b_4d8cd58d38.jpg) 和 [前輪](https://www.diamondaircraft.com/fileadmin/_processed_/e/0/csm_DA42-VI_landing-taxi-lights_DSC_3789_40948885b0.jpg) 用於判讀。主輪收起後從下方仍可見胎側。
- DA62 依 [原廠規格](https://www.diamondaircraft.com/en/private-owners/aircraft/da62/tech-specs/)、[尺寸圖](https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/da62/DA62-tech-specs-dimensions.png)、[機體與內裝](https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da62/DA62_Exterior_and_Interior_Design_2024_SCREEN.pdf)、[俯視照片](https://www.diamondaircraft.com/fileadmin/_processed_/3/7/csm_DA62-gallery_DSC1123_a_8a8ce90855.jpg)、[輪組](https://www.diamondaircraft.com/fileadmin/_processed_/2/2/csm_DA62-mt-propeller-airframe_DSC4254_a7d873640d.jpg)、[機鼻艙蓋](https://www.diamondaircraft.com/fileadmin/_processed_/d/b/csm_DA62_nose-compartment-DSC_9437_7d88c8ecd9.jpg) 及 [發動機](https://www.diamondaircraft.com/fileadmin/_processed_/7/e/csm_DA62-engine_DSC7981_fb23e41304.jpg)。採目前原廠 9.19 × 14.55 × 2.82 m，並非 [早版 AFM 7.01.25-E](https://manuals.plus/m/d055fa0269eeb5d80ed5c7f31ad5ad30e431c874649aa5cb0267d82c1533e3d2.pdf#page=37) 的長 9.17 m、翼展 14.57 m。三排 2+3+2、前風擋固定、三扇上掀門、AE330 每具 180 hp、雙 1.94 m 三葉槳。[EASA IM.A.629](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA_IM.A.629_DA62_Iss-8.pdf#page=8) 的升降舵上偏 18°、下偏 15°，方向舵左右各 30°。起飛檔 20°，全襟翼 42°。
- 限制：兩型為公開資料重建的外觀和機械示意。DA62 俯視以原廠照片配合尺寸圖，收妥主輪露出範圍依輪組結構估算。塗裝非特定註冊號。內部結構、配平連動、連桿、曲面與動畫秒數非製造資料。未模擬高速限幅、液壓故障或實際發動機轉速，不能作飛行操作參考。
- Blender 背景依序執行 `tools/build_airframe_batch.py -- --export da42 da62`、`tools/check_diamond_motion.py -- 241 da42 da62` 和 `tools/check_light_glb.py -- da42 da62`。最後重跑站內起飛示範驗證。以第 0 格為 GLB 角度基準，兩端角度採平台取樣，反向時穿過中立。前輪十方向不可見，主輪上方遮蔽、下方可見。

### Tecnam P2006T NG · I-EASC ／ v341

- 構型與尺寸採 [EASA.A.185，第 19 版 §B，頁 10–13](https://www.easa.europa.eu/sites/default/files/dfu/EASA_TCDS_P2006T_issue_19__1__0.pdf#page=11)。NG 型長 8.70 m、翼展 11.40 m、高 2.85 m。後者與 [Tecnam 產品頁](https://tecnam.com/aircraft/p2006t-ng/) 及早期基本型三視圖的 2.58 m 不同。取 NG 章節，機寬與高度分別檢查。四個獨立開口、翼尖燈與座艙另見 [原廠公告](https://tecnam.com/tecnams-game-changing-p2006t-ng-achieves-easa-certification/)。按原廠 I-EASC 的機腹、側面、俯視、開門、短艙與槳葉照片重建，具體圖源列在 `tools/fleet44_references.json`。
- [原型飛行手冊 Fig. 1](https://c3p.pf/wp-content/uploads/2023/11/P2006T-AFM-4ed-Rev9.pdf#page=16) 提供幾何起點，[IN-008/2020 報告](https://tm.lrv.lt/uploads/tm/documents/files/dokumentai/TAITS%20dokumentai/in-008-2020_final_report_nm.pdf#page=31) 用於辨識兩側主輪內折 90°，主輪槽下側開放。鼻輪向前收，先關前緣小門，再合兩側長門。不得將主輪和鼻輪套用相同的封閉條件。伸縮缸與活塞由各自的端點求解、圓筒中空，檢查兩者軸線偏差。原型系列資料沒有提供 NG 全套機械圖紙，連桿支點、門形、收放時間、機身截面及內裝為照片推估。模型不供操作、製造或維護使用。
- 雙具 912 iSc3 Sport、MTV-21 直徑 1.78 m 雙葉可變距槳。開前門前先停槳至直立、關前門後才能旋轉是展示防干涉措施。轉速、順槳角、反伺服片跟隨比與起飛襟翼 15° 為動畫設定。EASA 明列襟翼全放 40°，全動平尾上 15°、下 4°，副翼上 20°、下 17°，方向舵左右 26°，方向舵配平左右 20°。
- Blender 背景依次執行 `tools/build_airframe_batch.py -- --export p2006t`、`tools/check_p2006t_motion.py -- 241` 與 `tools/check_light_glb.py -- p2006t`。再用 Python 執行 `tools/check_gear_timing.py`。直接比對 GLB 內每一格的局部旋轉四元數及網頁分段曲線，匯入的時間從 1/60 秒算起。單靠 Blender 偏好選項未能確保插值一致，需在已建立的 F-Curve 上明確設成線性。BelugaXL 的收輪、放輪結束點各為 1.52 與 3.20 秒，其餘已列入此測試的型號為 1 與 2.26 秒。

### ICON A5 · 1,510 lb 三葉推進槳（v344）

- 依 [ICON 外觀及規格](https://www.iconaircraft.com/design-and-specs)、[飛行手冊 ICA013115 B 圖 1-1](https://iconaircraft.com/wp-content/uploads/2021/06/ICA013115-C_POH-A5-ALL-CHAPTERS-ISSUE-B.pdf#page=15) 及 [收納示範依據](https://iconaircraft.com/wp-content/uploads/2021/06/ICA013115-C_POH-A5-ALL-CHAPTERS-ISSUE-B.pdf#page=133) 放樣。長 23 ft、展 34.8 ft、地面高 7.5 ft、輪距 5.8 ft、軸距 7.7 ft。槳直徑 68 in，槳尖軌跡最高點 8.3 ft，與停槳高度不同。舵量參考 [維修手冊](https://www.iconaircraft.com/wp-content/uploads/2019/08/ICA000833-P_Maintenance-Manual-A5-ISSUE-C3.pdf#page=262)、[升降舵](https://www.iconaircraft.com/maintenance-manual-A5/ICON%20A5%20MM/ElevatorRigging.html) 及 [方向舵](https://www.iconaircraft.com/maintenance-manual-A5/ICON%20A5%20MM/ControlSurface_Rudder.html)。一般陸上起飛採 [ICON 檢查表](https://www.iconaircraft.com/wp-content/uploads/2020/02/ICA014502-B_CHECKLIST-PILOT-A5-ISSUE-B.pdf#page=11) 的 0° 襟翼展示。參考照片及連結在 tools/fleet44_references.json，無引用照片像素或第三方機模。
- tools/build_icona5.py 產生船底斷階、舭線及水舵、雙人座與上掀艙罩、踏板、主輪轉軸曲面和機背可掀上罩。主輪向外翻入 Seawings，前輪在前艙門間收妥。收納先外拉約 0.533 m，再翻轉、向後旋、向前推至尾部支座。手動折翼為同步展示，真機由人逐翼操作。座艙、內構、支座與機構造型依照片推估，展示時間、螺旋槳速率及互鎖供網頁觀察，非飛行或維修程序。
- Blender 背景分別以 -P 執行 `tools/build_airframe_batch.py -- --export icona5`、`tools/check_icona5_motion.py -- 241` 與 `tools/check_light_glb.py -- icona5`，再用 `python tools/check_gear_timing.py icona5`。檢查主翼收納跨度、支座位置、三輪弧線與遮蔽、螺旋槳掃掠、正負舵量和節點回讀。機翼折疊時燈光及熱點隨翼移動。

### Antonov An-8 · CCCP-13361（v347）

- 以 [Antonov 型錄](https://www.antonov.com/en/history/an-8) 尺寸和 [三視圖](https://www.antonov.com/media/airplanes/airplane-schema-2-406.jpg) 量測站位。參考 [原廠側照](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559654736831.jpg) 與 [機頭照片](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559654678349.jpg) 重新放樣領航員玻璃鼻、駕駛艙、下巴雷達罩、主輪整流罩、漆帶、紅色尾標和機身編號。照片只用於比對，模型不嵌入原照。長 30.74、翼展 37、高 10.05 m。註冊字及配色重建，未複製商標。
- [An-8 構造資料](https://ru.wikipedia.org/wiki/Ан-8)、[技術歷史資料](https://wofmd.com/2019/01/09/antonov-an-8/) 與 [量產型裝卸差異](https://www.answorld.net/index.php/samolety-an/an-8) 。雙 AI-20D 配直徑 5 m 的 AV-68D 四葉槳、雙縫襟翼和分段副翼。後貨門寬 2.95、長 7.4 m，中央門朝上收，地面另架裝卸軌道。十個輪胎分別為 2 × 900 × 300 mm、8 × 950 × 350 mm，前輪轉向 ±35°。輪架均向後旋轉，主輪收進機身兩側。幾何為原創展示用重建，機身截面、門片分段、輪架樞軸、內裝和液壓機構未取得工程圖，台車保持水平、動作時間及控制角度均有示意，不能用於操作或維修。
- Blender 背景執行 `tools/build_airframe_batch.py -- --export an8`、`tools/check_an8_motion.py -- 241`、`tools/check_light_glb.py -- an8`，再以 Python 執行 `tools/check_gear_timing.py an8`。收放門和後貨門行程分別檢查，十方向射線查輪胎外露，GLB 逐格核對各鉸鏈及主台車兩軸的絕對位置與間距。固定內構還須對外皮做相交檢查。主輪艙弧頂、地板收邊及座艙窗框另由檢視器複查。

### Antonov An-10／An-12 四發姊妹型（v349）

- [An-10 原廠資料](https://www.antonov.com/en/history/an-10)、[三視圖](https://www.antonov.com/media/airplanes/airplane-schema-4-406.gif)、[CCCP-11172](https://www.antonov.com/media/airplanes/airplane-image-4-1100.jpg) 及 [An-10A 技術說明第二冊，圖 43–45](https://djvu.online/file/UBg0RkFEncTJR)。選早期水平尾翼端板和一片腹鰭，沒有混用後期雙腹鰭。左前後客門為 0.80 × 1.48 m，右前行李艙與右後貨艙滑門為 0.79 × 0.98 m、1.30 × 1.50 m。兩組客艙座位只示意開門區周圍的配置。外觀使用原廠型錄 An-10 長 34 m、展 38 m、高 10.35 m，非特定機號的出廠測繪。
- [An-12 原廠資料](https://www.antonov.com/en/history/an-12)、[三視圖](https://www.antonov.com/media/airplanes/airplane-schema-6-406.jpg)、[CCCP-11935](https://www.antonov.com/media/airplanes/airplane-image-6-1100.jpg) 及 [結構資料](https://military.wikireading.ru/h9Rlr8Zpnf)。長 33.11 m、展 38.02 m、高 11.44 m。依民用貨機重建藍色腰線、上翹尾腹、後部觀察窗、不同尾翼及貨艙。後扇向上、前兩扇向內折。開啟先後順序、艙門鉸鏈和門幅依間隙推估。照片只用於外觀比對，機身編號以自製線段貼合曲面，沒有嵌入照片或重製商標。
- [An-10 構造](https://ru.wikipedia.org/wiki/%D0%90%D0%BD-10) 與 [An-12 構造](https://ru.wikipedia.org/wiki/%D0%90%D0%BD-12) 可交叉核對軸距 9.58 m、主輪距 4.92 m、十輪和收放方向。主輪成對繞縱軸向內，前輪向後。輪艙內側折門與外側窄護板分時動作。護板邊緣用短截面封口，以免凹多邊形的封蓋跨出曲面。輪艙密封唇、液壓件、樞軸、轉速、導軌、外皮截面和機械時序是可視化估計。
- 兩型使用 AI-20 與直徑 4.50 m 的四葉槳。參照 [An-12 飛行手冊的飛控表](https://ru.scribd.com/document/1096117431/An-12-RLYE-pdf) 取襟翼全放 35°、副翼配平 6°、升降舵配平 12°、方向舵配平 15°。An-10 沿用這些展示角度，兩型的起飛襟翼取 25°，無法由此推斷各改型、重量與環境下的實際操作。依[片狀擾流板說明](https://www.biysk-liceum.ru/odarennie-deti/proekty/Bel_avia/aircraftbuilding/an/an10/an10.html) 製作副翼單側連動。行程、彈簧助力及空氣動力未作工程模擬。
- 在專案根目錄以 Blender 背景模式依序執行 `-P tools/build_airframe_batch.py -- --export an10 an12`、`-P tools/check_an10_an12_motion.py -- 241 an10 an12` 與 `-P tools/check_light_glb.py -- an10 an12`。再用一般 Python 執行 `tools/check_gear_timing.py an10 an12` 和 `tools/check_antonov_geometry.py`。檢查五組輪軸的 26 向遮蔽、收放路徑、主架輪軸間距、片狀擾流板、固定內構和作動件的掃掠。此為抽樣驗證，不能保證所有連續姿勢均無干涉。

### Antonov An-24／An-26 雙發姊妹型（v354）

- [An-24 原廠型錄](https://www.antonov.com/en/history/an-24)、[原廠線圖](https://www.antonov.com/media/airplanes/airplane-schema-11-406.jpg)、[46815 實機](https://www.antonov.com/media/airplanes/airplane-image-11-1100.jpg)、[An-24／An-24RV 飛行手冊](https://www.airwar2.ru/other/bibl/an24rle.pdf)。採長 23.53 m、翼展 29.20 m、高 8.32 m、軸距 7.85 m、輪距 7.90 m、平尾展 9.09 m。保留連續客窗、左前與右後行李艙、左後登機門、雙藍色帶、腹鰭與收尖尾段。標註尺寸優先。小圖的翼根部分被短艙遮擋，側視 98/306 機長和俯視 99/273 機長分別約 7.54、8.53 m，暫採 8.035 m。同一系列的門、中央襟翼和動力配置會隨批次不同。
- [An-26 原廠型錄](https://www.antonov.com/en/history/an-26)、[原廠線圖](https://www.antonov.com/media/airplanes/airplane-schema-14-406.jpg)、[CCCP-27205 實機](https://www.antonov.com/media/airplanes/airplane-image-14-1100.jpg)。長 23.80 m、翼展 29.20 m、高 8.58 m。技術說明[第 1 章](https://an-26.com/An-26/Chapter-1.php)、[第 2 章圖 2.3](https://an-26.com/An-26/Chapter-2.php)供核對右側 RU19A-300 排氣口、左領航員凸窗、右前門、每側四個貨艙圓窗、雙腹鰭、平尾展 10.135 m 和尾坡道雙向行程。尾坡道滑桿中點關門，右端後段導軌連坡道落地，左端放平後沿機腹前移 3.777 m。以一條前導軌、兩側導軌及可動後段呈現基本關係，液壓缸、鎖扣、滾輪與軌道完整內構未有實測尺寸，未重建全部零件。照片中的外接登機梯未建入。
- [第 5 章](https://an-26.com/An-26/Chapter-5.php)供核對三組雙輪前收、軸距 7.65 m、輪距 7.90 m、短艙主輪 1050 × 400 mm 與前輪 700 × 250 mm。An-26 前輪有三對門，前對外開，另兩對內開。An-24 採兩對門和 900 × 300 mm 主輪。以兩段定長連桿求解肘點，收放初段降低角速度以減少動畫格之間的偏移。輪架、斜撐、副門與輪艙為示意幾何，展示時程比實機快。
- [第 6 章](https://an-26.com/An-26/Chapter-6.php)供核對分段副翼上下 24°／16°、升降舵上下 25°／20°、方向舵左右 25°。模型使用 15° 起飛示範及 38° 全襟翼，內單縫、外雙縫，兩型以同一套展示角度運作。直徑 3.90 m 四葉槳逐葉變距。翼根、弧形機鼻、玻璃、色帶、發動機罩、艙門鉸點與艙內配置參照照片和間隙估算。字樣為自行繪製的線段，未嵌入照片。無原廠 CAD 尺寸鏈，不供飛行操作或工程量測。
- 在專案根目錄用 Blender 背景執行 `-P tools/build_airframe_batch.py -- --export an24 an26`、`-P tools/check_an24_an26_motion.py -- 241 an24 an26` 與 `-P tools/check_light_glb.py -- an24 an26`。再用一般 Python 執行 `tools/check_gear_timing.py an24 an26` 與 `tools/check_antonov_geometry.py`。除機構掃掠、閉合後輪組 26 向遮蔽外，沿翼展各側 11 處以 2 mm 間距向下投射，檢查襟翼與副翼中立縫。門片和機艙隔板一併比對。GLB 重新匯入後在半格間隔量測兩段主輪撐臂的接點及檢查尾坡道兩種終點。所有檢查均為離散抽樣。

### Antonov An-30、An-32 與 An-132D（2026-12-24 12:32 臺北，v358）

- [An-30](https://www.antonov.com/en/history/an-30)，長 23.80 m、翼展 29.20 m、高 8.32 m。以[原廠三視圖](https://www.antonov.com/media/airplanes/airplane-schema-16-406.gif)對準 An-30B 側影，對照[機鼻](https://www.antonov.com/media/airplanes/airplane-image-16-1100.jpg)和[另一角度](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559656232783.jpg)。上層駕駛艙、下層三排玻璃與中央兩片觀測窗分開放樣。機鼻下方整流罩和輪艙、右側艙門、兩道藍線、尾部色塊、左右不對稱的[AI-24VT 和 RU19A-300](https://airspot.ru/catalogue/item/antonov-an-30)配置均另做。航測窗依[航測作業手冊 §3.1 表 2](https://rags.ru/documents/prod/akt_forma/3/rukov_72923.html)設定，機腹三個淨開口依序為 810 × 785、370 × 390、390 × 390 mm，斜攝窗各 280 × 280 mm，與地板夾角 28°。滑蓋與導軌參考[維修資料](https://an-26.com/TU-24/25-27/TU-26.pdf#page=172)。相機中心站位、玻璃厚度、驅動行程為推估，未建照相機內部。網頁「空中攝影」通道 photo_ports 操作五扇外蓋。
- [An-32](https://www.antonov.com/en/history/an-32)，長 23.68 m、翼展 29.20 m、高 8.75 m。[原廠圖](https://www.antonov.com/media/airplanes/airplane-schema-17-406.gif)側面略去引擎和輪架，結合[左前方照片](https://www.antonov.com/media/airplanes/airplane-image-17-1100.jpg)與[技術說明](https://airspot.ru/catalogue/item/antonov-an-32)，左舷領航員凸窗直徑約 700 mm，輪距 7.9 m，軸距 7.6 m。高置 AI-20、[四葉槳](https://uk.wikipedia.org/wiki/Ан-32)直徑 4.7 m，主輪艙在下方。外翼各兩段自動縫翼、內雙縫外三縫襟翼、水平安定面固定縫參照[機翼與尾翼說明](https://armysymbol.ru/gP2x4s1rANM)。示範襟翼取 15° 起飛及 38° 全放。左右收輪斜撐用連桿解算，地面與空中兩種坡道動作參照 An-26。依運輸型實拍製作字樣與色帶，未套用消防型外觀。
- [An-132D](https://www.antonov.com/en/history/an-132d)，長 24.53 m、翼展 29.20 m、高 8.80 m。以[出廠展示照](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559738695533.jpg)為準，白色雷達罩、兩側前門、黃色外框、機身色塊、紅色槳盤警示線、側向排氣。[試飛照片](https://www.antonov.com/media/airplanes/airplane-image-26-1100.jpg)另有鼻端測試設備，未混搭。[三視圖](https://www.antonov.com/media/airplanes/airplane-schema-26-406.png)俯視機鼻受裁切，用側視定位前輪、主輪和槳盤，再從俯視量槳盤到翼根，正視估槳軸高度。兩具 PW150A 配 [Dowty R408 六葉槳](https://www.dowty.com/news/an-132d-debut-at-paris-air-show)。槳盤直徑 4.115 m 採[英國 CAA 的 R408 系列資料](https://www.caa.co.uk/Documents/Download/3940/77d2f18a-4292-443a-8980-607aade5d45a/3401#page=4)，未取得這架展示機所裝序號的尺寸。翼面動作與坡道參考 An-32／An-26，採展示時序。前輪外開長短四片門，各兩組固定銷與可動軸套。前後搭接、內襯、前輪中心距與軸蓋依可用空間推估。
- 三型的鉸鏈軸、液壓機構、艙內設備與文字塗裝依照片和淨空重建，尺寸表以外的部位含推定。未使用原廠 CAD 或照片貼圖，無法保證實機逐件尺寸或用作操作依據。網頁的圓形殘影為即時顯示效果，GLB 保留實體槳葉及旋轉與變距動畫。
- Blender 背景執行 `-P tools/build_airframe_batch.py -- --export an30 an32 an132`，再跑 `-P tools/check_an24_an26_motion.py -- 241 an30 an32 an132` 及 `-P tools/check_light_glb.py -- an30 an32 an132`。另跑 `tools/check_antonov_geometry.py`、`tools/check_gear_timing.py` 和 `tools/check_takeoff.cjs`。閉合後 26 向遮蔽、結構掃掠和連桿半格抽樣各自獨立。An-30 另驗五個光學孔的開關，An-132D 另驗銷軸與軸套同軸及搭接長度。所有動態檢查均為離散取樣。

### 兩批起落架複核（2026-12-24 12:46 臺北，v359）

- 本機先以 `-P tools/check_fleet94_wheels.py -- models_src/qa317/wheelsfinal359.json` 輸出初篩。輪軸圖取網站匯出資料的 3D 輪軸中心，虛線表示起訖直線，斜向射線用來找收妥後可看到胎面的方向。接觸區間僅記首末樣點，不推定其間持續碰撞。開放式輪井、安裝重疊與固定輪架應獨立判讀。
- BelugaXL 的主輪艙整流罩墊邊、An-8 的兩側後輪艙口、Vision Jet 的前門前緣、ICON A5 的前輪艙邊及後門搭接在斜向有通視，調整接縫後再量。ICON A5、Vision Jet 主輪開口保留。四型分別執行專用 `check_<id>_motion.py` 與 `check_light_glb.py`，封閉部位須覆蓋至少 26 個正交和斜向的射線方向。這些是輸出模型的幾何驗收，封邊量屬美術近似。

### An-22A 和 An-70 尾翼試裝 v360（2026-12-24 13:04 臺北）

- An-22A 依 [Antonov 運輸手冊三視圖及實拍](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=7) 的安裝位置、平尾和雙垂尾輪廓建模。平尾橫跨兩片垂尾，升降舵分內外段，方向舵在平尾上下各一片。由圖面估計平尾全展 22.48 m、垂尾中心距約 13.96 m，舵角 24° 供展示。
- An-70 對照 [Antonov 的 UR-NTK](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559655724163.jpg) 與 [Jane’s 技術說明](https://janes.migavia.com/ukr/antonov/an-70.html)。改低位平尾、藍色單垂尾、白色頂端整流罩和三節方向舵。四組升降舵各有兩軸，前段兩端 28°／20°、後段相對 22°／20°，測試分別量軸，不以角度相加取代最終姿態。方向舵兩軸 20° 和 13°，平尾縫翼 19°，後兩項使用示意值。自動縫翼借用主翼縫翼控制，未實作真機自動控制律。翼型、分縫和軸位按照片推定。
- 以 Blender 背景執行 `-P tools/build_airframe_batch.py -- --export an22 an70` 後，跑 `-P tools/check_antonov_tails.py -- 241`、`-P tools/check_light_glb.py -- an22 an70` 及兩型獨立輪架篩檢。前後舵面用凹槽、圓軸和端面間隙留出轉動空間。後續修改機身、貨艙門或坡道時重驗平尾接合、活動件與開口淨空。這一版僅完成尾翼，機身、動力、主翼、起落架和輪艙仍待重製。

### An-22A UR-09307（v364）

- 站內 v2、含動畫的 Blender 和 GLB 由 `tools/build_airframe_batch.py -- --export an22` 叫用 `build_an22.py`。兩側尾翼用 `antonov_tails.py`，四組反轉槳用 `antonov_contra.py`。機身、短艙、導航員下窗、增壓艙門與起落架按 An-22A 單獨建立。
- [Antonov 歷史頁](https://www.antonov.com/en/history/an-22) 為長 57.84、翼展 64.4、高 12.54 m 的外形控制值。[營運商圖冊](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=7) 標示長 57.9、高 12.5 m，用來核對平直地板 26.4 m、寬 4.4 m 和坡道 6.3 m。對照 [UR-09307 裝運實拍](https://www.ruudleeuw.com/an22-apr03.htm)、[機腹](https://www.flightradar24.com/blog/antonov-an-22-schedule-29-november-6-december/)、[起落架](https://ipms.nl/walkarounds/walkaround-vliegtuigen-props/walkaround-antonov-an22)、[收輪方向 p.76](https://www.scribd.com/doc/177797965/1968-John-Stroud-Soviet-Transport-Aircraft-Since-1945)、[機翼及螺槳](https://testpilot.ru/russia/antonov/22/index_1.php)、[原廠側面](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559657418668.jpg) 與[飛行照片](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559657424947.jpg)。採後期白灰、黃藍帶與機號，標記為比例示意。導軌、支柱、艙梯收納、內部結構、動作角度和時序依圖估算。
- 主輪三軸各向後折，前輪往前，外艙門與向內開的增壓門之間穿過兩側主輪艙前方。用 Blender 背景跑 `tools/check_an22_motion.py -- 240` 抽查機構和耦合、翼面投影、坡道接地、穿艙開閉與閉艙遮蔽。搭配 `tools/check_antonov_tails.py -- 240 an22 an70`、`tools/check_engine_access.py -- --detail an22`、`tools/check_light_glb.py -- an22`，再跑 Python `tools/check_gear_timing.py an22`。翼面投影反映模型接縫，不代表原機製造公差。

### BelugaXL 翼面再次核對（v366）

- 用 [Airbus AC A330-700L 的俯視圖（2-2-0，第 2 頁）](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330-700L_20251201.pdf#page=27) 量測平面比例；縫翼分段參照 [A330/A340 機翼結構說明](https://www.scribd.com/document/1101524395/ATA-51-57-Structures-A330-A340-pdf)。僅套用 A330 的結構部分。實機照片與塗裝基準同本檔白鯨章。XLWing 專用前後緣、固定翼尖、翼根讓位、弧形舵面鼻緣與後樑凹槽，每翼七段縫翼、兩段襟翼、兩段副翼和六片擾流板。四組整流罩各含固定前段、連接座、套筒、伸縮導桿、移動鞋和活動後罩。內外襟翼用不同位移。導軌內構和角度時序屬機械示意。
- `tools/build_airframe_batch.py -- --export belugaxl` 重建 v2、Blender 和 GLB。Blender 執行 `tools/check_belugaxl_motion.py -- 240` 檢查單一及相鄰聯動、八支滑軌在兩端有無接合、收輪遮蔽、接縫。最後執行 `tools/check_light_glb.py -- belugaxl` 和 Python `tools/check_gear_timing.py belugaxl`。翼面中立掃描可執行 Blender `tools/check_fleet94_wings.py -- <輸出路徑.json> [機型代碼…]`，資料為沿弦可見的投影，斜切會高估法向寬度，機翼另與短艙等部件接合，應回頭看相鄰部件及實際飛行構型。

### Antonov An-70 · UR-NTK 原型機（2026-12-24 14:44 臺北）

依 [安托諾夫歷史型錄](https://www.antonov.com/en/history/an-70)、[原廠三視圖](https://www.antonov.com/media/airplanes/airplane-schema-19-406.jpg)、[前視實機](https://www.antonov.com/media/airplanes/airplane-image-19-1100.jpg)、[機身側面與舷窗](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559655724163.jpg)、[槳扇及後門](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559655730810.jpg)與[翼面及輪艙外觀](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559655737030.jpg)取第二架原型機改裝前的藍尾、紅翼尖、低位平尾及反轉槳扇構型。全長 40.65 m、翼展 44.06 m、高 16.40 m。原廠圖版與後來增裝機鼻感測器等構型需分開比對。

- [Jane’s 機型技術資料](https://janes.migavia.com/ukr/antonov/an-70.html)列出 SV-27 雙排 8＋6 葉、內段前緣襟翼、中外段縫翼、每側三片擾流板、雙縫襟翼 60° 和 80°、前輪轉向 ±55°、14 個 1120 × 450 mm 機輪及四具貨艙吊具。槳徑 4.5 m，槳距及反推互鎖。平尾自動縫翼在模型內接上同一組前緣控制。
- [機場道面荷載表](https://www.tehnorma.ru/normativbase/58/58195/index.htm)與[機型尺寸彙表](https://es.scribd.com/document/735970442/Group-1-Antonov-an-70)補輪位。前輪至三排主輪 12.48、13.98、15.48 m，主輪中心線間距 5.21 m，同軸雙輪中心距 0.72 m。18.6 × 4 m 平甲板，後方另設坡道、搭板與側門。翼根和引擎位置以圖面估測，未使用原廠母模。收放方向與行程、輪艙外罩、連桿、艙門鉸鏈、尾門順序、止擋、機械內構、塗裝字樣與轉速屬展示近似，不能用作維修或性能數據。
- 以 Blender 背景模式執行 `tools/build_airframe_batch.py -- --export an70`。檢查 `tools/check_an70_motion.py -- 120`、`tools/check_fleet94_wheels.py -- report.json an70`、`tools/check_antonov_tails.py -- 240 an70`、`tools/check_engine_access.py -- an70`、`tools/check_light_glb.py -- an70`，再以系統 Python 執行 `tools/check_gear_timing.py an70`。外形與機構的檢查分開進行。示範使用 60 fps，前輪左側的接縫片先入座。

- 2026-12-24 14:58（臺北） An-70 的主襟翼、後段襟翼、前緣分別設 8、8、12 組支承。`tools/check_an70_motion.py` 逐組量 121 個位置，另查套筒咬合長度、接銷中心及軌道與翼盒蒙皮、擾流板槽的交錯。重建後同時回讀 GLB 及檢查收放時序。

### 2026-12-24 15:32（臺北）｜An-124-100 起落架獨立試件

- 連同上掀機鼻的輪艙部分獨立試裝。圖鑑中的 An-124 仍待整機換裝。以 [Antonov 三視圖](https://www.antonov.com/media/airplanes/airplane-schema-23-406.png) 比對站位，[飛行學校教材第 10 頁](https://lib.ulstu.ru/venec/disk/2014/Behtir_6.pdf#page=10) 的輪距 8 m、軸距 22.9 m 優先於不同機場荷載表的概括數值。五排主輪按 [CAPTG 道面荷載表](https://www.captg.ca/docs/pdf/AircraftLoadTables.pdf#page=41) 設列距 1.65 m、同組輪距 0.995 m。輪架中心至機鼻的距離以圖面估計。
- 依 [Jane’s](https://janes.migavia.com/ukr/antonov/an-124.html) 和[實機腹部](https://www.airplanes-online.com/images/contributors/edel/An-124-100%20UR-%2082029%20Antonov%20Design%20Bureau%20%20-%202016%20-%202.JPG)，左右主輪各 5 組獨立內折，前兩排可轉向。雙前輪架向前收，上下門與前輪門分段收合，放輪後下門和前輪門歸位。前叉周圍採帶凹口的貼合門片，小補片移動方式係推估。主輪直徑 1.27 m、寬 0.51 m，前輪直徑 1.12 m、寬 0.45 m。
- [Linz 裝載照片](https://www.austrianwings.info/2011/05/fotobericht-an-124-in-linz/)可見 UR-82029 的機鼻輪架、機腹支腳、輪艙輪廓和坡道。依[營運商裝載方法](https://antonov-airlines.aero/methods/ramps)和[貨運手冊](https://www.volga-dnepr.com/files/com-vda-edition-4-en.pdf#page=59)區分裝載前傾和飛行收輪。模型以中間兩組主輪中心線作全機俯仰軸，前輪向前折，五排主輪分別壓縮或伸展。3.5° 俯角、支腳行程和四節內構、止擋與門片細部、液壓及連桿時序均為展示重建。支腳底盤與地面預留 3 mm。
- 以 Blender 背景執行 `-P tools/ruslan_gear.py`，輸出到本地 `models_src/qa317/ruslan/models/`，不得用該試件覆寫圖鑑整機。再執行 `-P tools/check_ruslan_gear.py -- --fixture 180`。比對 v2 和重新開啟的 Blender 在收放及俯仰前後的輪軸與支腳位置，另查 24 輪收妥遮蔽、各行程接觸、支腳水平和輪胎接地。整機匯入時機腹、前貨門和坡道仍需重新檢查。

### An-124-100 機身、裝載和操縱面試裝｜2026-12-24 16:30（臺北）

- 機身與輪組依 [Antonov An-124](https://www.antonov.com/en/history/an-124-ruslan)、[UR-82029 在 Linz 的實機照片](https://www.austrianwings.info/2011/05/fotobericht-an-124-in-linz/) 和 [UR-82009 正面參照](https://cdn.plnspttrs.net/40013/ur-82009-antonov-airlines-antonov-an-124-100m-150_PlanespottersNet_442125_4ac98b108b_o.jpg) 比例製作。保留側窗及下視窗、固定飛行甲板、獨立機鼻罩、機腹收輪凹口、藍色腰線及早期藍色尾翼。機鼻電話及郵址小字以 ANTONOV DESIGN BUREAU 識別代替，徽章簡化。參照圖僅供量測，未烘入紋理。
- [裝載手冊 p.59](https://www.volga-dnepr.com/files/com-vda-edition-4-en.pdf#page=59) 標出艙門和機首 B 門位置。建模只開放 B 門及其伸縮梯，其餘逃生、檢查口以外觀分縫表示。[機身技術說明](https://tech.wikireading.ru/19579)、[營運商裝載圖錄](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=13) 和 Linz 裝載照片用於核對前傾裝載與後貨門。前部上掀、分節油缸、支腳、前輪、五排主輪壓縮與四節前橋共用 loading。後部 cargo_aft 依次收折壓力門和搭接片、打開側扇、下降主坡道並上掀中央門，再攤開壓力門及伸出尾板。內部尺寸、液壓、支點、前傾和時間均為展示重建。以未裝載水平機身驗後門，未開放前傾同時操作後橋。
- [飛行學校教材 §1.2、§1.4](https://lib.ulstu.ru/venec/disk/2014/Behtir_6.pdf#page=9) 提供平尾面積 166.7 m²、展弦比 4.05、四分之一弦後掠 32°、安裝角 −1°，垂尾面積 95 m²、展弦比 1.3、根尖比 3.02、後掠 40°。依 [Jane's](https://janes.migavia.com/ukr/antonov/an-124.html) 分左右各兩段升降舵及上下兩段方向舵，採教材的上偏 30°／下偏 20°、左右 25°，以翼面幾何和公開面積反求弦長比例，非原廠剖面座標。
- Blender 背景執行 `-P tools/build_an124.py -- --stage` 產生獨立預覽 `models_src/qa317/airlift/`，再執行 `-P tools/check_an124_motion.py -- --stage 145`。可用 `--quick` 省去全行程碰撞巡檢。前後開口射線只查中央通道的代表區域。起落架遮蔽、登機梯及坡道觸地、舵面止擋、後門與兩舵合併姿態、存檔回讀均另驗。圖鑑 An-124 尚未替換。

### An-124-100 機翼及 D-18T｜2026-12-24 16:47（臺北）

- [烏里揚諾夫斯克飛行學校 An-124 教材](https://lib.ulstu.ru/venec/disk/2014/Behtir_6.pdf#page=9) 的後掠、下反、安裝角、厚弦比與彎度用來建立三區翼形。每側 6 段縫翼、3 組單縫襟翼、7 個軌道整流罩、2 段副翼。擾流板分段採教材每側 6 段，與部分較早期型錄有別。開槽、滑軌、襟翼移量、翼下反光、外段滾轉片在地面展開的角度為示意。起飛襟翼 30°、全放 40°，縫翼 17°。
- [Motor Sich 引擎型錄](https://motorsich.com/files/92-D-18T.pdf)、[葉片數](https://www.faqs.org/docs/air/v2003m09.html)、[風扇直徑參照](https://en.wikipedia.org/wiki/Progress_D-18T) 及[進氣道外觀照片](https://www.militaryaircraft.de/pictures/civilian/aircraft/An-124/An-124_ILA2014_PG_1532_800.jpg) 用於四組 D-18T。每具 33 片扭轉葉片，直徑 2.33 m，外引擎最低點離地約 1.40 m。依相近年代原色錐實拍做金屬錐，未確認本機該日期的錐面標記。風扇罩、旁通反推格柵、移動套筒、梁和安裝節點均為外觀展示近似。

### An-124-100 圖鑑整合｜2026-12-24 17:03（臺北）

- 整機取代早期平移輪組版。背景執行 `blender -b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an124`，重建 v2、Blend、GLB。批次入口移除量化後重合的三角面。網格 3,986 件、216 個樞軸（包含中段兩個零行程支柱參照）。原生及 GLB 動畫 9 秒，開頭 5 秒依序展示收放與操縱、後門及登機梯，最後 4 秒另演示全機前傾與前橋裝載。GLB 以 60 Hz 烘焙，匯回時按秒數取樣。
- 驗證使用 `tools/check_an124_motion.py -- 144`、`tools/check_an124_motion.py -- --wing 145`、`tools/check_light_glb.py -- an124`、`tools/check_engine_access.py -- an124`（均由 Blender 背景執行），另執行 `python tools/check_gear_timing.py an124` 和 `node tools/check_takeoff.cjs`（需 Three.js r128）。機身原點繞第三排主輪軸前傾。前艙裝載與後橋、登機梯、收輪、轉向、反推在網站互鎖。GLB 和 Blender 回讀差值僅用於核對格式轉換。
- `models_src/qa317/airlift/` 為本機獨立對照，使用滑桿及播放檢視部位動作，轉子控制的是相位。圖鑑的引擎控制使用百分比。光照、配色、外板與艙內設備、鉸鏈軌跡、收放用時和地面姿勢均有簡化，不能作為維修或實際裝載資料。

### An-72 輪架試件（2026-12-24 17:40）

- [Antonov](https://www.antonov.com/en/history/an-72) 原型照片不能直接當成量產機側視圖。輪胎與收放方向依 [Jane’s](https://janes.migavia.com/ukr/antonov/an-72.html)，輪距及軸距借用 [An-74-200 手冊 §1.2](https://ru.scribd.com/document/923625540) 指定地面狀態。參看 [量產型](https://commons.wikimedia.org/wiki/File:Transaviaservice_Antonov_An-72-2.jpg)、[An-72P 收輪](https://commons.wikimedia.org/wiki/File:Antonov_An-72_(21625305056).jpg)、[An-74 主輪艙](https://commons.wikimedia.org/wiki/File:An-74-main-landing-gear-bay.jpg)、[Авиация и Время 2008-03](https://aviadejavu.ru/Site/Arts/Art4945.htm) 確認機構外觀。無實機 CAD，門葉分割、支點、支柱長度與時序按照片回推，非製造數據。
- 背景執行 blender -b -t 3 --python-exit-code 1 -P tools/coaler_gear.py -- --fixture 及 blender -b -t 3 --python-exit-code 1 -P tools/check_coaler_gear.py -- --fixture 180。產物留在 models_src/qa317/coaler。檢查包括極限轉向後收輪、連桿端點、輪胎遮蔽和雙向支腳。

### An-72 量產機身與後艙（2026-12-24 18:11）

- 左前門、座艙、輪架與後艙參看 [Авиация и Время 圖集](https://aviadejavu.ru/Site/Arts/Art4945.htm) 以及 [量產機](https://commons.wikimedia.org/wiki/File:Transaviaservice_Antonov_An-72-2.jpg)。[Jane’s](https://janes.migavia.com/ukr/antonov/an-72.html) 記錄坡道兩種行程，[結構資料](https://c-stud.ru/work_html/look_full.html?id=248408&razdel=170) 與 [同系列滑車原理](https://poleznayamodel.ru/patent/220/2206474.html) 供樑和導軌參考。機身截面、儀表及連桿均為視覺重建，採用 An-74-200 的部分共通尺寸。獨立試裝不列入正式機隊或 GLB。
- 在專案根目錄以 blender -b -t 3 --python-exit-code 1 -P tools/build_an72.py 產出本機試裝，再以 blender -b -t 3 --python-exit-code 1 -P tools/check_an72.py -- 180 --blend 驗證。貨艙選正值放下到地面，負值收至機腹。上滑門與密封板為獨立樞軸。尺寸與動作不作裝卸或飛行依據。

### An-72 T04 尾翼試裝及主翼參數（2026-12-24 18:23）

- [原廠三視圖](https://www.antonov.com/media/airplanes/airplane-schema-21-406.jpg)、[實機側照](https://commons.wikimedia.org/wiki/File:Transaviaservice_Antonov_An-72-2.jpg)、[Jane’s](https://janes.migavia.com/ukr/antonov/an-72.html) 及 [О. В. Флоринский，Ан-74 實用氣動學（2007）](https://djvu.online/file/rrdiPKsF9XXj6) 第 5–12 頁。校準量產機平面比例，尾錐站位估為 25.436 m，上整流罩末端為 28.07 m。T 形結構採用雙關節方向舵、後段上下分離及下配平片，兩側升降舵含平衡角、配平和補償片。倒置翼型前緣裝四條導軌，翼盒開槽。展示用舵量與同動時序不等同實機全套控制律。深藍幾何色帶取色於實機，不複製公司標誌。
- 執行 blender -b -t 3 --python-exit-code 1 -P tools/check_coaler_tail.py -- 130，可在主合裝檔中單獨測試尾翼雙向極限、反配平、軌道及 Blender 與網頁的姿勢。請先重建 tools/build_an72.py。
- 主翼參數可用 python tools/coaler_planform.py 核算。機身橫向第 20 肋位置依俯視圖估算，外段前緣與後緣均後掠。優先保留長翼展、翼面積、根梢弦與兩段前緣折角，算出的副翼區後緣角 7.19° 與書中概述約 4° 並不完全吻合。Jane’s 描述內段雙縫、外翼下反約 10°。同系 An-74 氣動資料詳細描述內段為承接噴流的兩節連續曲面、外段三縫，外翼下反 5°。採後者建立待試裝參數，仍須以量產 An-72 放襟翼照片核對。起飛、中間、落地各組數值為參考書中的 An-74 工況，兩段之間的過渡值及滑桿百分比為展示插值。

### An-72 量產型全機 v370（2026-12-24 19:04）

- 站內 an72.json、an72.blend 和 an72.glb 由 `blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an72` 產生。機長、翼展及總高依 [Antonov](https://www.antonov.com/en/history/an-72)，量產特徵對照 [實拍](https://commons.wikimedia.org/wiki/File:Transaviaservice_Antonov_An-72-2.jpg)、[上翼面](https://aerospaceweb.org/aircraft/transport-m/an72/pics06.shtml) 和 [進氣口](https://aerospaceweb.org/aircraft/transport-m/an72/pics07.shtml)。機身由連續截面、切窗、艙門、貨艙內裝與雙向坡道組成。保留示意色帶，未複製特定營運商的機號與商標。
- 兩具 D-36 參照 [烏克蘭航空產業型錄第 25 頁](https://progress.gov.ua/wp-content/uploads/2020/08/aviation-industry.pdf#page=25)、[維修及反推實拍](https://aviadejavu.ru/Site/Arts/Art4945.htm)、[上翻反推說明](https://aerotim.world/posts/braking-systems)、[導流葉資料](https://djvu.online/file/qCXEriwUphyEX)。進氣口到扁平出口分站放樣，風扇直徑參考 1.333 m，前排按實拍約 32 片重建，49 片屬後排導流葉。葉型、動作角度、管線、光照、材質與轉速為展示估值。未憑空添加螺旋塗裝。主翼三段縫翼、吹氣襟翼、三段外襟翼、滑軌和罩分開，四片擾流板下方留出作動筒及連接空間。內襟翼、下反角及平尾前緣採 [同系 An-74 氣動學教材](https://djvu.online/file/rrdiPKsF9XXj6) 的詳細剖面，沿用前節所記載的差異。
- 成品驗證命令見 AGENTS.md。站內 3,468 組幾何、875,010 三角面、169 軸，實際繪製分為 184 組。試裝時八片外罩於約 88% 行程擦到固定弧頂回邊，修改回邊向外翻，保留內側遮蔽條，增加 9,608 次角度掃描。全機 49,993 次姿態取樣僅發現已列明的接點，GLB 24,210 次跨格式空間比對最大偏差 0.00749 mm。這些差值只代表模型檔間的一致性，無法用來推定與真機的誤差。

## An-74 早期翼上極地型與 An-72 二次檢查（2026-12-24 19:31）

- 依 [Antonov 原廠型錄與極地任務介紹](https://www.antonov.com/history/an-74) 使用 28.01 × 31.89 × 8.65 m。對照 [原廠右側實拍](https://www.antonov.com/media/airplanes/airplane-image-22-1100.jpg)、[UR-74010 下視輪廓](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559655503249.jpg)、[Air Force Magazine 1987-02 第 104 頁的 Jane’s／Mike Keep 三視圖與 Paul R. Duffy 拍攝的左側](https://www.airandspaceforces.com/app/uploads/2024/09/AFmag_1987_02.pdf#page=106)。以 CCCP-58642 作外觀識別，沒有複製營運商商標。原廠頁上的翼下掛發線圖是 TK-300，不作這一型的幾何依據。
- 早期兩扇凸窗只在左側，前方為領航員，後方為水文觀測席。外皮與襯板都切出通孔，透明泡罩、窗框、緊固件、工作桌、機鼻分色、艙口、型號、編號與舵面分色由 tools/build_an74.py 建立。工作席及開關依用途重建。紅色腰帶在前門與四片維修罩分開，兩側緊急出口配置不同。前輪向後、主架分四支、後艙門與支腳運動沿用同系統的 An-72 工具。
- 差異與估測。同期刊物的機長 28.07 m 與圖鑑原廠值相差 0.06 m，以平尾整流罩尾端調整模型總長。機翼標示原廠 102 m²，翼型平面建構沿用 [An-74 氣動教材第 5–14 頁](https://djvu.online/file/rrdiPKsF9XXj6) 的 98.78 m²、根弦 4.45 m 和尖弦 1.47 m。引擎軸間距由兩份正視圖及機腹照片推估 4.98 m。風扇葉片數 32 及內部管線為示意。[An-74-200 手冊 §1.2](https://ru.scribd.com/document/923625540) 在指定重量及重心下的輪距 4.15 m、軸距 8.12 m、地板門檻 1.172 m 用作比例參考。引擎軸高 4.385 m 與上述重量下的 4.33 m 不同。前輪站位 3.8 m 依同系[量產實機](https://commons.wikimedia.org/wiki/File:Transaviaservice_Antonov_An-72-2.jpg)推估，比 1987 線圖按比例推得的 3.10 m 靠後約 0.7 m，未有初期機身站位圖可定案。勿將模型當作精密原廠 CAD。
- 用 Blender 背景模式 `-b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an74`。可用 `-P tools/build_an74.py -- --stage` 單建檢查件。驗證使用 `-P tools/check_an72.py -- 192 an74 --site --blend`、`-P tools/check_coaler_wing.py -- 100 an74 --site --blend`、`-P tools/check_light_glb.py -- an72 an74` 及 `python tools/check_gear_timing.py an72 an74`。站內的機鼻方向為 +X，兩不同長度的母體應各自使用模型的縮放因子。
- 兩機都調整了輪艙頭端、底裙及尾段內側折返，並核對內襯、側座、支架、甲板及引擎與機身交疊。螢幕或數值測試只代表抽查到的幾何狀態與格式之間的同步。

## An-71 第 03 號飛行原型機（2026-12-24 19:58）

- 辨識依據為 [Antonov 型錄](https://www.antonov.com/en/history/an-71)、[原廠三視圖](https://www.antonov.com/media/airplanes/airplane-schema-20-406.gif)、[右側出廠照](https://www.antonov.com/media/airplanes/airplane-image-20-1100.jpg)、[烏克蘭國家航空博物館介紹](https://aviamuseum.com.ua/en/news/museum-news/1502-40-years-ago-the-an-71-took-to-the-skies)、[保存機左右及機腹照片](https://commons.wikimedia.org/wiki/Category:An-71_at_Ukraine_State_Aviation_Museum) 及 [研製歷史](https://testpilot.ru/rossiya/antonov/an-71/)。建模目標為基輔保存的第二架飛行原型機 CCCP-780361（03），1986-02-28 首飛。01 號機 1985-07-12 首飛，僅用於機型首飛日。博物館機下方的紅色塞蓋是靜置防護用品。站內模型使用開口狀態。未將參考照、公司徽標或第三方模型打包。
- 全長 23.50、展長 31.89、機高 9.20 m。前輪 3.55、串列主輪中心 11.67、進氣口 5.028、翼根 8.702、盤罩中心 17.54 m，均自機鼻起算。線圖用側視 x49–347、俯視 y134–432，翼根用側面 x159 與俯視 y245，避開擋住機翼的短艙。線圖輪距讀值約 3.98 m，取同系輪架 4.15 m，差約 17 cm。引擎軸距 4.98 m，與線圖估算差約 5 cm。盤罩約直徑 7.79 m、高 0.84 m。廠圖像素有限，無法確認站位到毫米。
- 保留同系高翼、飛行甲板、雙前輪向後折收及四支主架內翻的運動。調整翼面和引擎的互相安裝位置，改寫後機身、腰線、右側進氣口、RD-38A 尾噴口、分段前掠垂尾、盤罩與低置上反平尾。無運輸型尾門、滑軌及裝載支腳。盤罩控制為手動轉角一周；GLB 用 5 秒一周展示。D-436K 以兩具翼上型風扇、短艙和藍色腰帶呈現。風扇前列 29 片由 [博物館正面實拍](https://commons.wikimedia.org/wiki/File:Antonov_An-71_Kiyv_2019_14.jpg) 讀圖估計。內部導流、維修管件、襟縫翼、反推斗與機輪聯動依同系機具近似。沒有取得 03 號機精密站位、氣動曲線、機內配置尺寸、維修或行程表。操作席、設備架和紅旗標記均簡化。助推引擎僅展示外型、噴口和尾管，無獨立轉速。
- Blender 背景重建用 `-b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an71`。獨立驗證件用 `-P tools/build_an71.py -- --stage`。檢查用 `-P tools/check_an72.py -- 192 an71 --site --blend`、`-P tools/check_coaler_wing.py -- 96 an71 --site --blend`、`-P tools/check_light_glb.py -- an71` 及 `python tools/check_gear_timing.py an71`。機腹上收曲面要留出助推管與出口，檢查噴口 1,440 條射線、輪罩內襯、雷達盤罩支座、升降舵和尾尖。抽樣結果是模型內部的一致性，無法視為實機認證數據。

### An-140-100（2026-12-24 20:46 臺北，本機 v374）

- 站內 `an140` 使用長翼型。尺寸見[烏克蘭國家航空大學教材圖 1.1、表 1.1](https://er.nau.edu.ua/bitstream/NAU/31759/1/An-140.pdf#page=8)。機長 22.605 m，翼展 25.505 m，機身外徑 2.82 m，平尾展 9.126 m，主輪距 3.18 m，軸距 8.125 m。圖上機高 8.232 m，表列空機高 8.225 m，模型沿用圖示高度。另比對 [Antonov](https://www.antonov.com/en/history/an-140)、[製造廠 Aviacor](https://www.aviacor.ru/services/samolety/an-140/)、[起落架廠](https://yuzhmash.com/products/agregaty-shassi/komplekt-agregatov-shassi-an-140/)、[前輪](https://commons.wikimedia.org/wiki/File:Antonov_An-140-100._Forward_chassis.jpg)、[槳葉與登機梯](https://commons.wikimedia.org/wiki/File:Antonov_An-140-100._Propeller.jpg)、[順槳特寫](https://commons.wikimedia.org/wiki/File:Feather-of-AV-140-propeller-on-Antonov-140-100-plane.jpg)。更多資料在 tools/fleet44_references.json。網站無嵌入本次研究照片。
- 52 席、前後門和艙口按表列開口配置。參考第 3、4、5 及第 8 章區分主輪收折及艙門、前向收輪、垂尾安裝偏角、升降舵、差動副翼、配平、單側攔截板、兩段雙縫襟翼、整流罩的固定段與活動段。兩組 3.72 m 槳盤各六葉。網站在同中心反槳節點下找到各變距樞軸，轉速提高時保留槳轂，槳葉漸變成槳盤。反槳及順槳互斥。
- 按三視圖與不同實機照片重建，無特定註冊號。機鼻、窗框、螺槳扭轉、機艙內部與塗色是外觀擬合。門鉸鏈、扶手連桿、液壓、排氣道內壁及發動機管線為可視近似。未取得原廠 CAD、維修公差、實測運動曲線和分站資料。左右攔截板由手動滑桿分側展示，無單發故障判斷，轉速、變距及收放時間均為動畫參數。
- 重建用 Blender 背景 `-b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an140`。以 `-P tools/check_an140.py -- 100 --site --source`、`-P tools/check_light_glb.py -- an140`、`-P tools/check_engine_access.py -- --detail an140` 及 `python tools/check_gear_timing.py an140` 檢驗。每份 301 格、95 個節點，每節點測樞軸與一個偏移位置。檢測數值衡量格式轉換誤差，不能代表模型對實機的公差。

### Antonov An-148-100（2026-12-25 02:58 臺北）

本地重建以 [Antonov](https://www.antonov.com/en/history/an-148) 原廠圖照、[標準規格書](https://www.airwar.ru/other/bibl/an148.pdf) 06、32、52、53、55–57、78 章、[飛行手冊](https://an148xp.ucoz.ru/RLE/R1.pdf#page=4) 圖 1.1-1、[實機登機梯](https://www.wing.com.ua/images/stories/news/1021/an148_301021_03.jpg) 和 [拆罩照片](https://www.redstar.gr/images/Aero_Engines/D_436_148/DSC08174.jpg) 為參考。來源索引在 tools/fleet44_references.json。沒有把照片當貼圖。長、展、高依 29.13、28.91、8.19 m 重建。3,698 個網格、136 個活動節點、9 個部位錨點。75 席，兩具 D-436-148，雙縫襟翼與聯動滑軌整流罩，左右各五片擾流板和液壓作動筒。六輪以旋轉及折疊連桿收放，主輪外側護板朝下。左前門具七級台階與扶手，另有後登機門、兩扇服務門、前後下行李艙門與側滑門。
- Blender 背景執行 `blender -b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an148`。以相同前綴執行 `-P tools/check_an148.py -- 100 --site --source` 及 `-P tools/check_light_glb.py -- an148`。一般 Python 執行 `python tools/check_gear_timing.py an148`，縮圖加 --solid。
- 方向舵上緣依 55-02 及側視圖做斜切。操縱面交叉測試與門梯、轉子、反推、輪罩、客艙和艙門的檢測針對網站匯出版本。測試代表有限姿態的網格結果。實機製造公差、內部連桿、艙內配置、扇葉數量、塗裝與動作時序為展示近似，不能由檔案回讀精度推斷與實機的誤差。

### Antonov An-158 · UR-NTN（本機 v376）

機身延長按 [Ruslet 的兩處加長段](https://ruslet.webnode.cz/technika/ruska-technika/letecka-technika/o-k-antonov/an-158/) 及 [實拍](https://commons.wikimedia.org/wiki/File:An-158_UR-NTN_(6086048444).jpg) 處理，機翼與主輪相對機鼻後移 1.15 m，舊版尾段另後移 0.55 m，總長 30.83 m。v449 按原廠全長 31.63 m 配置，額外 0.80 m 暫列在翼後，並非經原廠確認的局部尺寸。[安特諾夫歷史頁](https://www.antonov.com/en/history/an-158) 另列 31.63 m，翼展 28.91 m、高 8.20 m。[家族型錄](https://www.antonov.com/en/file/G7YmHkcC8tbwk?inline=1) 第 3、15 頁為航程和座位配置依據。99 席客艙展示與 UR-NTN 外觀並用，無法證明原型機當日實際內裝。輪距、門梯、飛控幅度、發動機和艙內機構按家族資料及照片估算。色帶以原創幾何重建，參考照未嵌入模型。

`blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an158` 匯出三種格式。用 `-P tools/check_an148.py -- 100 --an158 --site --source` 及 `-P tools/check_light_glb.py -- an158` 測站內網格、Blender 和 GLB。調整方向舵裝飾時，別放寬干涉容許值，應修正彩帶在鉸鏈附近的貼合。

### An-178 UR-EXP（2026-12-25 03:48，灰色原型機）
- [Antonov 英文運輸型錄](https://antonov.com/en/file/hADqQn7lEwEJs?inline=1) 第 5、9 頁。32.23 × 30.57 × 9.57 m。主貨艙平段 13.20 m、連坡道 16.54 m、地板寬及最大高度 2.73 m。引擎為 D-436-148FM。標準載荷／超載規格和早期試飛照片的長測試桿分別記錄。外觀依灰色展示機；參考網址在 tools/fleet44_references.json，沒有將實拍照片貼進模型。
- 3.9 m 貨艙筒段、機組梯門、圓形舷窗及 UR-EXP / 197 字樣。An-148 衍生的高翼新增中央段、調整縫翼起點與吊架、支撐 T 尾。安裝站位與圓角以公開線圖和相片擬合。三面資料互有偏差，不作製造與維修依據。機鼻資料沿用同系列，駕駛艙、機匣管線、扇葉、艙內襯及鎖具為展示配置，未裝選配吊車。
- 主輪 1,120 × 450 mm，分成四副支柱、護板和拖臂。兩排主輪分別解算繞鼻輪軸俯仰的輪心高度。坡道關閉時 +17°，示範採下跪時相對地板 −10°，不另設一般裝卸的 14° 模式。雙板總行程依地面交點求得。下跪俯角、收輪與門鎖順序、護板開度、機械支點和各飛控極限均為估測。演示動畫 60 fps，後 5 秒含上下尾門及滑板。測試數值反映匯出精度，不能解讀為與實機的誤差。
- D:/blender.exe -b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an178。完成後依序執行 tools/check_an178.py -- 100 --site --source、tools/check_light_glb.py -- an178、tools/check_engine_access.py -- --detail an178，另以 Python 執行 tools/check_gear_timing.py an178。單獨以 --stage 重建部件時是未清理量化面的試裝檔，整機驗收以批次工具的輸出為準。

### Antonov An-2 客貨運雙翼型（2026-12-25 04:19 臺北，本機 v379）
- [PZL 飛行手冊圖表](https://aeroklub-czestochowa.org.pl/wp-content/uploads/2017/04/Strony-od-An-2_Instrukcja_uzytkowania_w_locie_SP-AOU_-cz1.pdf#page=22)、[結構參數](https://djvu.online/file/Wos4ElaMcW95P)、[機身與艙門、翼面及操縱系統](https://studylib.net/doc/28386223/an-2)、[手冊數據](https://aviatus.ru/aircraft/an_2/flight_manual/data/)、[實機外觀](https://www.aex.ru/images/ii/3b0/cad/3b0cad30b0539cf357a26c58cdd2d350_900.jpg)、[原廠圖](https://www.antonov.com/media/airplanes/airplane-schema-1-406.jpg)。僅用作比例參考。藍白條紋不代入機號。
- 後期 7.2 m 平尾。機身基準水平的幾何投影長 12.735 m、翼展 18.176 m。停機主輪 800×260、尾輪 470×210 mm，輪距 3.40 m、軸距 8.23 m、仰角 11.5°。停機槳盤到尾部約 12.401 m，算入前伸槳葉的整體包絡為 12.717 × 4.242 m（長 × 高）。部分資料列高 4.13 或 5.35 m，量測姿態及基準未必一致，未強制拉伸至該高度。
- 襟翼 40°、起飛 25°，全襟翼副翼下垂 16°，左右滾轉極限 12° 上偏、30° 下偏。AV-2 四葉 3.6 m，1 m 半徑處槳距演示 17°–32°。外殼、座椅、鉸鏈、引擎附件、配平、縫翼行程、尾輪偏轉、起飛動作與間隙均為展示近似。小門與貨門共用雙向滑桿。
- Blender 背景重建用 `tools/build_airframe_batch.py -- --export an2`，驗證 `tools/check_an2.py -- 100 --site --source`、`tools/check_light_glb.py -- an2`。母子鉸鏈不要混用不同通道的轉折點，聯動副翼和內嵌門都需查極限。另補縮圖、水平剪影及全庫起飛測試。

### Antonov An-14A（2026-12-25 04:42 臺北，本機 v380）
- [安托諾夫型錄](https://www.antonov.com/en/history/an-14) 與 [小線圖](https://www.antonov.com/media/airplanes/airplane-schema-9-406.jpg) 的數字不同。採 [Aviaexport 三視圖與座艙配置](https://collectionerus.ru/media/items-large/h/hb/hb7vksg0a0vfrfnl.jpg) 全長 11.36 m、翼展 21.99 m、高 4.632 m、後門 0.85 × 1.90 m。保留型錄翼展 22.06 m 於機型資訊；[原廠 81550 彩照](https://www.antonov.com/media/airplanes/airplane-image-9-1100.jpg)、[側面](https://www.antonov.com/media/airplanes/airplane-gallery-1100-1559657549223.jpg)、[尾部](https://kpopov.ru/military/ulk_avia_museum_13/dsc_3102.jpg)、[內裝參考](https://bibimot.ru/uploads/posts/2022-07/1659026973_2022-07-28_19-46-44.png) 用來判讀輪廓。保留紅白銀分色，不複製標誌或機號。內裝是六席加右前座的示意，未證實為 81550 的座艙。
- [AV-14 槳盤](https://itexts.net/avtor-aleksandr-artemev/56820-krylya-sverhderzhavy-aleksandr-artemev/read/page-11.html)、[翼面構型](https://djvu.online/file/yvUeZsapZ5TPw)、[後門結構](https://vipdossier.ru/an-14/)。2.9 m 三葉槳變距、兩具 AI-14RF 九缸、上下分色的整流罩、下垂副翼及前後緣滑座分件。維修板以移開方式展示，兩排氣出口在固定段。雙扇門沿斜軸外開。輪胎、上反角、滑座、門位、附件、偏轉、起飛與配平的角度及時序為照片和圖解推估，不是維修尺寸或程序。
- 用 Blender 背景執行 `tools/build_airframe_batch.py -- --export an14`，以 `tools/check_an14.py -- 100 --site --source --engine --detail`、`tools/check_light_glb.py -- an14`、`tools/check_fleet44.py` 及 Node 起飛測試驗收。試裝版 `tools/build_an14.py -- --stage` 僅寫入本機 QA 目錄。模型內的樞軸行程不代表原廠允許限值。

### An-28（2026-12-25 05:06 臺北，本機 v382）

- `blender -b -t 3 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an28`。背景執行 `tools/check_an28.py -- 100 --site --source --engine --detail`、`tools/check_light_glb.py -- an28`，再驗證起飛與反槳。
- [原廠資料與三視圖](https://www.antonov.com/en/history/an-28) 的 12.95 × 22.06 × 4.50 m 保留在型錄。實作取 [Титков《Самолет Ан-28. Устройство и эксплуатация》§§1–3、5](https://djvu.online/file/GI6ReXNfDAqUQ) 量產圖，全長 13.10、空機高 4.90 m、輪距 3.40、軸距 4.40、主輪 720×320、前輪 595×185 mm、17 席、平尾展長 5.14 m。外觀依 [UR-28768](https://aircrafttotal.nl/assets/images/UR-28768_Antonov_An.28_%287724173412%29.jpg)、[風擋](https://www.redstar.gr/images/Aircraft/Antonov/An_28/28/DSC06549.jpg)、[支柱](https://www.wing.com.ua/images/stories/news/1120/korot101120.jpg)、[客艙骨架](https://www.airwar.ru/image/idop/aliner/an28/an28-14.jpg)，外部圖只作參照，不打包。未複製廠徽。
- [EASA.SAS.A.091 p.4](https://www.easa.europa.eu/sites/default/files/dfu/EASA%20SAS%20A%20091%20An-28%20Iss%202.pdf#page=4) 規定 AV-24AN 在半徑 1 m 的飛行小槳距 8°、順槳 83°、反槳 −16°。手動控制變距及反槳互斥，網站的 18/70% 是展示用限速，非引擎操作程序。技術書記錄的副翼下垂量逐點內插，15° 襟翼時副翼向下的差動行程在掃描資料中模糊，暫沿用 16°。內側兩節與外側擾流板用一個滑桿合併展示。
- 登機時左門及梯子放下。實機裝貨會移除梯子，展示版以另一組鉸鏈把梯子保留在打開的左門內側。短艙開罩、管路、起落架支點、翼型、配平片、裝卸時序和客艙內裝是依公開資訊的近似，不作維修依據。

### An-38-100，3810001（2026-12-25 05:25 臺北）
- [原廠歷史頁](https://www.antonov.com/en/history/an-38)及[配置圖](https://www.antonov.com/media/airplanes/airplane-schema-18-406.jpg)只提供型錄及站位參考。按 [An-38-100 維修手冊 006](https://ru.scribd.com/document/1100256203/Samolet-An-38-100-rukovodstvo-po-tekhnicheskoi-ekspluatatsii-c-2) 15.67 × 22.07 × 5.05 m 建模，前後軸距取 6.21–6.29 m 的中點，輪距 3.434 m，貨門前後寬 1.40／1.00 m。[原廠空拍](https://www.antonov.com/media/airplanes/airplane-image-18-1100.jpg)與[3810001 側面](https://aerotur.aero/storage/app/media/uploaded-files/An-38-5.jpg)核對外觀。塗裝使用近似字體與拉丁轉寫，座艙及 26 席客艙是[佈局示意](https://janes.migavia.com/ukr/antonov/an-38.html)。照片不納入網站資產。
- [手冊 027](https://ru.scribd.com/document/1100948913/Samolet-An-38-100-Rukovodstvo-po-tekhnicheskoi-ekspluatatsii-c-7)配合襟翼 0／15／25／30° 插值下垂量及差動行程。內外擾流板分別 45／60°，方向舵外 27° 內 18°，升降舵上 30° 下 23°。[Hartzell 資料](https://hartzellprop.com/antonov-selects-hartzell-five-bladed-propellers-for-an-38/)與[159 號手冊 IDS 1064](https://intaerotechamt.com/Props/159.pdf#page=191)列 HC-B5MA-5A、42 吋半徑反槳 −15°／順槳 82°。初始 7° 為展示值。
- [手冊 052](https://ru.scribd.com/document/1100250963/samolet-an38100-rukovodstvo-po-tekhnicheskoi-ekspluatatsii-c-1-pdf)與地勤章節說明乘客與機組門的反向開法、主貨門沿三軌滑向腹部。模型取 106° 側門展示角度，滑座以兩段運動近似，後方快拆板只標示界面，未展示另行裝上的梯子或裝貨防傾支撐。管路、維修罩拆卸、支柱、配平片、縫翼行程及翼型供辨識。An-28 與 An-38 共用高升力機構的建置函式，翼弦、外段根部、偏角、支柱與塗裝各自指定。

## DHC-6 Twin Otter Series 400｜v385
- 以 [Viking 2015 技術規格第三至九頁](https://dh0f9za0kua5m.cloudfront.net/uploads/2019/07/Fixed-wing-Viking-DHC6-400.pdf#page=3)、[FAA A9EA 第 14–16 頁](https://paracleteaviation.com/wp-content/uploads/2017/10/Twin-Otter-DHC-6.pdf#page=14) 與 [PSM 1-64-POH 第 7 章](https://www.scribd.com/document/686379921/Dhc-6-400-Rev-3-Poh) 建立長鼻陸用型。對照 C-GVKI 2015 年五十週年[左側](https://twinotterarchive.com/897_C-GVKI_TIM_MARTIN_VICTORIA_26-JUN-2015_EJC_1024a.jpg)、[右側](https://www.ainonline.com/cdn-cgi/image/width%3D1200%2Cformat%3Dwebp%2Cquality%3D85/https%3A/backend.ainonline.com/sites/default/files/styles/original/public/uploads/2015/11/324_ain324-93-15-076.jpg?itok=M4pNNQ-d)、[9N-AKL 前視](https://twinotterarchive.com/921_9N-AKL_TARA-AIR_KATHMANDU_17-SEP-2015_1024a.jpg)。站內附原圖網址，未將實拍貼入模型。標誌文字、楓葉與配色為辨識性重繪，沒有取得品牌授權。
- 機長 15.77、翼展 19.81、垂高 5.94、平尾 6.29 m。軸距 4.53、輪距 3.70 m。三葉槳直徑 2.59、最低槳尖距地 1.52 m。依認證表半徑 30 英吋設定角度。反槳 −15°、順槳 87°，展示從起飛低槳角 17° 起。內側兩片行程為 40° 和相對主翼 62.5°，外側前片 26°。右升降舵配平片初始下 12°、終點上 12°。起飛取前片下 20° 作為展示。門、扶手、罩蓋軸線、翼型及中間行程依照片與示意近似，沒有模擬柔性拉索，內部機件、儀表及 19 座座位排列為結構示意。貨門後折和行李艙蓋交替開啟是防穿模規則，未驗證實機有連鎖裝置。
- Blender 背景重建用 tools/build_airframe_batch.py -- --export dhc6-400。檢查 tools/check_otter.py -- 100 --site --source --engine --detail、tools/check_light_glb.py -- dhc6-400。後門時序及飛控聯動另由 tools/check_takeoff.cjs 驗證。

### Cessna 408 SkyCourier Freighter · N408FE（2026-12-25 06:12，臺北）

- [Textron 貨機原廠尺寸、外觀及滾輪選件](https://cessna.txtav.com/en/turboprop/skycourier-freighter)、[客機另列性能](https://cessna.txtav.com/en/turboprop/skycourier-passenger)、[原廠交付實拍](https://media.txtav.com/214172-textron-aviation-celebrates-first-delivery-of-the-new-cessna-skycourier-to-launch-customer-fedex-express/)、[貨門開啟與地板俯視，第 5 頁](https://absoluteaviation.co.za/wp-content/uploads/2023/02/skycourier_freighter_brochure.pdf#page=5)、[FAA A00016WI，第 2–3 頁，鏡像](https://openairdocs.org/files/sha256/39/5f/395fb11926b51a3d393d2da84a43495d3f3d7a33d564009b0cfc4e987781ed13#page=3)。採 N408FE 的識別字與配色，字形用 Blender 內建字近似，原廠商標歸原權利人。參考圖未打包。
- 16.80 × 22.02 × 6.30 m，翼面積 40.97 m²。固定輪距 3.76、軸距 6.07 m，斜撐根部在主輪上側。2.20 × 1.75 m 上開左貨門、兩扇側窗駕駛門。比對 [Boeing LD3/AKE 外包尺寸](https://www.boeing.com/content/dam/boeing/boeingdotcom/company/about_bca/pdf/CargoPalletsContainers.pdf#page=3)，用 2.007 × 1.562 × 1.626 m 全矩形包絡，不扣去斜角，測試側向送入、前移及三站停放的淨空。這是幾何檢查，不模擬裝載操作或適航限制。
- A00016WI 操縱面行程、110 吋四葉槳。滑桿連續展示，襟翼典型位置 0/10/20/35°，展示離地取 10°。中立槳距取 15°，順槳 88°、反槳 −9°，視覺轉速已降低。殼體曲率、肋位、槳葉扭角、轉向和開門角、維修罩開法與 PT6 內構、座艙和貨艙滾輪排列依公開資料估製。貨艙採選配滾輪，未確認交付當日內裝。本站未採用原廠 CAD。
- Blender 背景模式執行 `tools/build_airframe_batch.py -- --export c408`、`tools/check_courier.py -- 100 --site --engine --source --detail`、`tools/check_light_glb.py -- c408`。源檔為 build_courier、courier_frame、courier_power、courier_surfaces。

### Tecnam P2012 Traveller 和 P2012 STOL（2026-12-25 06:39，臺北）
- [EASA.A.637 Issue 14](https://www.easa.europa.eu/en/downloads/69841/en) 註 11 的 STOL 動力選項，未選註 13 加長升降舵配平片。[飛行手冊](https://www.capeair.com/flying_with_us/p2012config.pdf) 圖 1-1、7-16，[門梯示意](https://www.aeropolis.it/workshop2017/Seminario%202017_ENRICO_FERMI/2Incontro/TECNAM%202017%20-%20FERMI.pdf#page=33)，[維修手冊公開副本](https://www.scribd.com/document/988982100/AMM-P2012-Ed-5-Rev-2)。相片與規格見 [Traveller](https://tecnam.com/aircraft/p2012-traveller/)、[STOL](https://tecnam.com/aircraft/p2012-stol/)、[原廠手冊](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=6) 和 tools/fleet44_references.json。
- 長採型證與飛行手冊 11.80 m（網站另列 11.9），高 4.40 m，輪距 2.50、軸距 4.80 m。2+9。標準翼 14 m、25.4 m²，I-PDVD 藍線、Lycoming TEO-540-C1A、1.95 m 四葉槳。STOL 16.6 m、30.6 m²，紅金線、Continental GTSIO-520-S、2.26 m 三葉槳。STOL 型錄最大航程 1100 海里和產品頁 905 海里分列。
- 六片開縫襟翼 0/15/30°、0/30/35°。副翼上 20 下 15，僅左側配平。升降舵上/下 23/13 與 24/11，配平 8/21 與 2/38，方向舵 ±22 與 ±26。機身曲線、門的驅動、應急出口鉸鏈、梯級、內裝、曲軸箱、塗裝及配平片尺寸部分依照片估製，未模擬扶手拉索。視覺槳速已降低。
- Blender 背景模式執行 `tools/build_airframe_batch.py -- --export p2012 p2012stol`、`tools/check_traveller.py -- 100 --site --source --engine --detail p2012 p2012stol`、`tools/check_light_glb.py -- p2012 p2012stol`。來源為 build_traveller、traveller_frame、traveller_power、traveller_surfaces。

### CubCrafters XCub / Carbon Cub SS（2026-12-25 07:00，臺北）
- [XCub](<https://cubcrafters.com/xcub>) 指 N200XC 外觀的 CC19-180 尾輪版。依 [EASA.IM.A.638 Issue 3](<https://www.easa.europa.eu/en/downloads/44663/en>) A.III 的 7.2644 × 10.4648 × 2.56032 m，水平基準。O-360-C1G、78 吋 Hartzell 槳 10–30°，副翼上 20 下 14，襟翼 0/16/33/46，方向舵左 22.5 右 25，安定面前緣上 4.9 下 2.5。未取得此版原廠完整三視圖，使用公開尺寸、照片。
- [Carbon Cub SS](<https://cubcrafters.com/carboncub/ss>) CC11-160 標準輪架，參考水上型黃色塗裝。[飛行手冊](<https://cubcrafters.com/c/wp-content/uploads/2018/11/SSC10000AFM-Rev-H-Statement.pdf>) 圖 1-1 和 7.6、[維修手冊](<https://cubcrafters.com/c/wp-content/uploads/2018/11/SSC10000AMM-Rev-E-1.pdf>) 5.2、[零件目錄](<https://cubcrafters.com/c/wp-content/uploads/2018/11/CC11-160_IPC_-_Rev_NC.pdf>) 52/55/56/57/71。舊手冊長高與現售型不同，外廓選現行 7.0866 × 10.4394 × 2.54 m，輪距 75.74、軸距 199.4 吋。CC340、Catto 80×50 定距槳，副翼 ±18，襟翼 0/15/35/50，方向舵 ±25，安定面前緣上 2.5 下 4。兩型升降舵上 25 下 15。
- 建模來源 build_cubpair、cubpair_frame、cubpair_power、cubpair_surfaces。停機仰角、撐線接頭、座艙及開窗範圍、導管、排氣、XCub 輪胎與塗裝依照片近似。未模擬鋼纜滑輪與升降舵推桿。開上罩是拆卸示意。驗證用 check_cubpair.py -- 100 --site --source --engine --detail xcub carboncub 與 check_light_glb.py。

### Extra NG D-EXNG 三葉版（2026-12-25 07:18，臺北）
- [原廠規格及照片](https://extraaircraft.com/ng/)、[側視圖](https://extraaircraft.com/wp-content/uploads/2023/11/NG.webp)、[原廠型錄](https://extraaircraft.com/wp-content/uploads/2024/01/EXTRA-NG_Lookbook.pdf)、[EASA.A.620 Issue 04](https://www.easa.europa.eu/en/downloads/104842/en)、[AMM 06-10 圖 2 尺寸與配平片位置](https://www.scribd.com/document/927336973/AMM-EXTRA-NG-2-6-20220516-BEH-1)、[SB-NG-2-22](https://extraaircraft.com/wp-content/uploads/2024/02/SB-NG-2-22A.pdf)、[PKBWL 2022/1097 圖 4–5](https://pkbwl.gov.pl/wp-content/uploads/2023/01/2022_1097_RK_EN.pdf)、[AOPA 試飛](https://aopa.org/news-and-media/all-news/2020/december/pilot/extra-ng-mild-to-wild)。
- 全長採製造商及手冊 7.11 m（EASA 簡列 7.1 m），翼展 8.30、高 2.52、水平尾翼展 3.30、輪距 1.80、軸距 4.90 m。機身高度依側視圖校正。機翼 10.94 m² 為參考平面積，圓端和舵縫另處理。照三葉 1.98 m MTV-9-B-C/C198-25 版，AEIO-580-B1A 315 hp。主輪 5.00-5，尾輪 125/50-75。副翼 ±30、方向舵 ±30、升降舵 ±25、右側配平片 ±35°。
- 三個右鉸鏈、雙左鎖扣、前乘客後駕駛，輪架固定。座艙罩角度、槳距與轉速、尾輪跟隨量、機身截面、開口、機腹、輪罩、助力片、支點細節及塗裝按實拍估製。未模擬控制索、彈簧受力與座艙儀表動態。上整流罩採拆卸展示。
- 來源為 build_extrang、extrang_frame、extrang_power、extrang_surfaces。背景 Blender 執行 tools/build_airframe_batch.py -- --export extrang、tools/check_extrang.py -- 100 --site --engine --source --detail extrang 與 tools/check_light_glb.py -- extrang。

### C929 早期尺度／C939 假想概念（2026-12-25 07:41）
- C929 輪廓依 [中國商飛早期訪談](https://m.comac.cc/mt/202104/08/t20210408_7312816.shtml) 的 63.3 × 61.2 × 17.9 m 作圖。[2026 年新加坡航展縮尺模型](https://commons.wikimedia.org/wiki/File:C929_model_at_2026_Singapore_Airshow_1.jpg) 作為低機鼻、座艙窗、前後艙門分區、翼梢和紅尾藍腰帶的外觀依據。這是跨階段的重建，並未取得定型資料。[近年廠方說明](https://english.comac.cc/news/latest/202607/24/t20260724_7405767.shtml) 與早期方案分開看。
- [C939 預研](https://www.cenr.com.cn/qyyw/gyqy/2024/12/20/201533.html) 無足夠公開定型尺寸與實機照片。長橢圓前機身、三軸主輪架、五對客艙門、深青色尾翼與 CONCEPT 字樣皆為本站假想。兩款機體的控制角、機構、輪艙、扇葉、引擎、貨艙、標記只作教學展示。
- 重建用 Blender 背景執行 tools/build_airframe_batch.py -- --export c929 c939，抽驗 tools/check_comac_studies.py -- 100 --site --engine --source c929 c939，回讀 tools/check_light_glb.py -- c929 c939。獨立部件檢查另外覆蓋前輪回中、輪架收妥、操縱面聯動和罩內機件。

### Airbus H125／AS350 B3e 高滑橇（2026-12-25 07:56）
- 依 [Airbus 救援資料](https://www.airbus.com/sites/default/files/2025-01/master-ground-rescue-booklet-h125.pdf#page=3) 第 3、12 頁及 [技術資料](https://mediaassets.airbus.com/pm_38_379_379561-fmldw2vvut.pdf?fileName=airbus-h125-technical-description.pdf#page=3) 第 3、4 頁，配色與機鼻窗參考[產品圖冊](https://mediaassets.airbus.com/pm_38_715_715255-0j0kby2y0k.pdf?fileName=airbus-h125-brochure.pdf#page=5) 第 5 頁實照。固定機身長 10.93、高滑橇寬 2.17、平尾寬 2.53、主旋翼直徑 10.69、尾槳直徑 1.86 m。主槳至尾槳掃掠包絡長 12.94 m，三片主槳靜止時橫寬不等於槳盤直徑。
- 模型為右座駕駛、左右前門、左後滑門、右後鉸接、左右及左後行李艙。槳轂及傳動機構為外觀近似，未模擬週期變距、彈性形變、實際維修程序。紅藍塗裝為無註冊號展示版。角度、座椅、艙內、罩體、燈位、截面及展示轉速依照片估算。
- 重建 tools/build_airframe_batch.py -- --export h125。背景 Blender 驗收 tools/check_h125.py -- 100 --site --source、tools/check_airframe_batch.py -- --glb h125 與 tools/check_light_glb.py -- h125。網頁另以 tools/check_takeoff.cjs 驗證快速切換互鎖。

### Airbus H130 EC130 T2（2026-12-25 08:07）
- [Airbus 救援手冊](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master-ground-rescue-booklet-h130.pdf#page=4) 頁 4、13、16，[H130 型錄](https://mediaassets.airbus.com/pm_38_715_715258-rfh9v52r2m.pdf?fileName=airbus-h130-brochure.pdf#page=6) 及[左座配置](https://heliavion.com/H130-Base-Configuration-2026.pdf#page=1)。機身長 10.68 m、寬 2.03 m、含旋翼 12.64 m、高 3.61 m、平尾寬 2.73 m、主槳直徑 10.69 m、尾槳直徑 1 m。
- 以左座駕駛 1+6 雙滑門配置建模，獨立風擋、檢查罩、三行李艙、滑橇及十葉涵道尾槳。深色金線為示意塗裝，艙內、門角度、槳距、葉片間距、傳動與展示轉速取近似值，未模擬液壓、週期變距與槳葉撓曲。
- 匯出 tools/build_airframe_batch.py -- --export h130，驗收 tools/check_h125.py -- 100 --site --source h130 及 check_light_glb.py -- h130、check_airframe_batch.py -- --glb h130。

### Airbus H135 T3H（2026-12-25 08:20）
- [Airbus 現行規格](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h135/h135-technical-information)，[T3H/P3H 圖 2.1–2.3](https://www.omnibrasil.com.br/assets/home/pdf/H135.pdf#page=21)，[H135 實機照片](https://mediaassets.airbus.com/pm_38_379_379525-we7d9s71ws.pdf?fileName=brochure-h135.pdf) 與 [EC135 救援手冊](https://www.airbus.com/sites/default/files/2025-01/2868-s-00_en-1.pdf#page=14)。12.26 m 含旋翼，10.25 m 機身，高滑橇配置高 3.90 m，主槳直徑 10.40 m，尾槳 1 m，平尾寬 3.13 m。採救護配置，黃紅展示色，艙內與引擎配管、門角、槳葉間距按照片近似。無軸承旋翼以剛體鉸鏈示意，沒有實機彈性變形。
- tools/build_airframe_batch.py -- --export h135。check_h125.py -- 100 --site --source h135 檢查收放、變距、擔架以固定高度沿縱軸平移，另以 check_light_glb.py -- h135 及 check_airframe_batch.py -- --glb h135 驗收。

### H140 與 H145（2026-12-25 08:32）
- [H140 發表](https://www.airbus.com/en/newsroom/press-releases/2025-03-airbus-introduces-the-light-twin-engined-h140-to-its-range)、[Rotor 137 圖片和配置](https://mediaassets.airbus.com/pm_38_688_688050-syo442m7bq.pdf#page=9)。採 2025 開發展示機外形、救護艙與 T 尾。含旋翼長 13.30 m、高 3.89 m、滑橇寬 2.25 m。尾槳約 1.09 m，平尾約 3.39 m，尺寸按公開資料與照片估算，非量產定案。
- [H145 救援手冊](https://www.airbus.com/sites/default/files/2025-01/3061-s-00-rev1_2.pdf#page=6)、[八座構型](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h145/h145-technical-information)、[實機照](https://mediaassets.airbus.com/pm_38_379_379528-yay86tech1.pdf?fileName=brochure-h145.pdf)。BK117 D-3 機身 11.69 m，含主槳 13.54 m，機寬 1.73 m，滑橇 2.40 m，高 4 m，尾槳 1.15 m，雙頂窗、低平尾、2+8 座及分扇尾門。
- 兩型均為 10.8 m 五葉主旋翼。內部設備、檢查蓋、座椅、門角與變距為展示近似，未模擬彈性變形、週期變距與液壓。build_airframe_batch.py -- --export h140 h145，分別執行 check_h125.py -- 100 --site --source h140 或 h145，再用 check_light_glb.py -- h140 h145。

### H160（2026-12-25 08:45）
- [原廠救援手冊](https://www.airbus.com/sites/default/files/2025-01/h160_ground_rescue_booklet_original-issue-february-2021.pdf#page=3)、[EASA.R.516](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA_R516_AH_H160_Issue_05.pdf#page=6)、[ANAC 槳軸角度](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOp_H160_B.pdf#page=13)、[Airbus 實機照片](https://mediaassets.airbus.com/pm_38_379_379531-jleg6b4eug.pdf?fileName=brochure-h160.pdf#page=2)。13.96 m 機身，含主槳長 15.70 m，主槳 13.40 m，傾斜 12° 涵道尾槳 1.20 m，雙層平尾寬 3.55 m。裝配 12 席離岸運輸客艙，雙前輪、單主輪；主槳前傾 4°、右傾 2°。收放路徑、檢修艙內構、塗裝與槳葉曲線依照片示意，無可驗證的實機支點與精確收放角度。
- tools/build_airframe_batch.py -- --export h160。tools/check_h125.py -- 100 --site --source h160，check_light_glb.py -- h160 與 check_airframe_batch.py -- --glb h160。

### H175（2026-12-25 08:57）
- [原廠外型圖](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master_ec175_ground_rescue_booklet.pdf#page=3)、[ANAC EC175 B](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOp_EC_175_B.pdf#page=14)、[EASA](https://www.easa.europa.eu/en/downloads/16512/en#page=6)、[原廠實拍](https://mediaassets.airbus.com/pm_38_379_379534-me2hgd9vsv.pdf?fileName=brochure-h175.pdf#page=3)。海上客運版，2+16 席、後滑客艙門、獨立行李門、雙 PT6C-67E、五葉主旋翼 14.80 m，左側三葉尾旋翼 3.20 m。主輪輪距約 2.85 m，軸距 4.00 m，槳盤最外長 18.06 m。結構支點、輪艙與引擎內部、塗裝為示意，無槳葉彈性或液壓模擬。
- tools/build_airframe_batch.py -- --export h175，tools/check_h125.py -- 100 --site --source h175，check_light_glb.py -- h175 與 check_airframe_batch.py -- --glb h175。

### Airbus H215、H225（2026-12-25 09:12）
- [EASA R.002 第 10、17、22 頁](https://www.easa.europa.eu/en/downloads/7955/en#page=10)。H215 依 [AS332 L1 三視圖](https://www.aviatorsdatabase.com/wp-content/uploads/2013/07/AS332-L1.pdf#page=6)、[原廠實拍](https://mediaassets.airbus.com/pm_38_379_379537-bi15bmaais.pdf?fileName=brochure-h215.pdf#page=1)、[英國 AAIB 收輪描述](https://assets.publishing.service.gov.uk/media/5422f526ed915d1374000531/dft_avsafety_pdf_501962.pdf#page=2)，19 席，主槳 4 × Ø15.60 m，尾槳 5 × Ø3.05 m，含旋翼全長 18.70 m，軸距 5.25 m。
- H225 依 [Airbus 救援圖冊](https://gama.aero/wp-content/uploads/AH-Ground-Rescue-Booklet_EC225.pdf#page=4)、[原廠照片](https://mediaassets.airbus.com/pm_38_379_379546-kkc8jtj990.pdf?fileName=brochure-h225.pdf#page=2)。EC225 LP 搜救構型，5 × Ø16.20 m，4 × Ø3.15 m，軸距 5.28 m。含旋翼 19.50 m，依圖冊特定機鼻至尾槳後緣 16.79 m，EASA 標準機長標示為 16.49 m，基準分列。兩型輪架、槳根機構、門軸與引擎內構均為展示近似。H225 吊車與擔架為固定件，未模擬絞盤、氣動撓曲、救生浮筒充氣。
- 以 tools/build_airframe_batch.py -- --export <id> 重建，tools/check_h125.py -- 100 --site --source <id>、check_light_glb.py -- <id> 和 check_airframe_batch.py -- --glb <id> 驗收。

### Bell 505、407GXi（2026-12-25 09:25）
- [Bell 505 原廠規格](<https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb538ffc72fa88d62ad45c_bell-505-product-specifications.pdf#page=12>)，PDF 第 12、14–15、23–24、29–30 頁。標準滑橇 1.98 m、三扇門、右行李艙、五席。主旋翼 Ø11.28 m，主軸前傾 3.5°。
- [Bell 407GXi 原廠規格](<https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb30a60c9120b092852edf_bell-407gxi-product-specifications.pdf#page=10>)，PDF 第 10、13、24、26、29–30 頁。高滑橇 2.64 m、五扇門、左行李艙、七席。主旋翼 Ø10.67 m，主軸前傾 5°，預錐 2°。兩機尾槳 Ø1.65 m。剖面、配色、槳根、引擎附件與行程依圖估製，未模擬彈性變形。重建與檢測同上。

### Bell 429、SUBARU Bell 412EPX（2026-12-25 09:39）
- [429 原廠規格](<https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a05b857633c289d7ecb2392_bell-429-product-specifications.pdf#page=12>) PDF 第 1、12、28、33、46 頁，[EASA 429 報告](https://www.easa.europa.eu/sites/default/files/dfu/EASA-OEB-Bell_429-00-05072012.pdf#page=10)。低噪音後掠槳尖，標準滑橇寬 2.67 m、主軸前傾 5°、主旋翼直徑 10.97 m，兩對重疊的 1.65 m 尾槳錯相，角度為示意。
- [412EPX 原廠規格](<https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb552895598378b6a59070_subaru-bell-412epx-product-specifications.pdf#page=10>) PDF 第 10、19、24、25 頁，[實拍](https://commons.wikimedia.org/wiki/File:%281%29Police_Helicopter_039.jpg)。低滑橇寬 2.89 m、前排 2 席及後艙 13 席。14.02 m 主旋翼，2.61 m 右側尾槳。平尾手動展示 ±11°，未計算彈簧或空速，登機踏板連動為展示時序。尾樑行李艙、轉軸及動力艙依圖估製。重建與驗證接續前項。

### Bell 525 Relentless（2026-12-25 09:50）
- [Bell 規格](<https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a298485fab9449211e4f119_bell-525-fact-sheet.pdf>)、[原廠外形圖](https://worldaviationtrader.com/wp-content/uploads/2021/04/525-SAR-.pdf#page=6)、[N525TY 實拍](https://www.icaf.aero/icaf2023/proceedings/presentations/120-Beltempo.pdf#page=5)、[NTSB 構型](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateFactualReport/93553/pdf#page=6)。總長 19.75 m，輪距 3.542 m，軸距 5.72 m，主軸前傾 5°，主、尾槳直徑 16.62／3.05 m，平尾全寬 3.58 m。依 2+16 人離岸客運版估製，輪艙內部及作動路徑、傳動及設備位置、滑門行程和色帶未取得製造尺寸。

### AW109 Trekker、AW119Kx（2026-12-25 10:01）
- tools/agusta_light.py、agusta_drive.py。[EASA 型別證書](https://www.easa.europa.eu/cs/downloads/7951/en#page=45)第 45 及 50 頁提供兩型主尾槳與固定機體尺寸。四槳主旋翼 10.83 m，左側二葉尾槳 1.94 m。機體站位依各自三視圖，滑座、角度、動力艙與色帶為估製，未複製標誌。
- [Trekker 原廠](https://helicopters.leonardo.com/en/products/aw109-trekker)、[A109S 加裝 Trekker 套件外形圖](<https://kaanair-depo.online/MANUALS/OPERATIONS/OM-B-AW109-Rev-9%202026-10.pdf#page=17>)、[實拍及座椅](<https://www.sloanehelicopters.com/_/uploads/body_BROCHURE_AW109Trekker.pdf#page=6>)。旋轉全長 12.96 m，固定機高 3.53 m，官網全高 3.60 m。黃色雙發版，平尾幅 3.294 m。
- [Kx 原廠](https://helicopters.leonardo.com/en/products/aw119kx)、[Mk II 三視圖](<https://kaanair-depo.online/MANUALS/MAINTENANCE/RFMs__QRHs/RFM%20AW119%20MkII%20Rev-22%20%282024-06-21%29-unlo.pdf#page=22>)、[N319PD 照片](https://commons.wikimedia.org/wiki/File:NYPD_helicopter_N319PD_%28cropped%29.jpg)。旋轉全長依目前官網 12.92 m（舊手冊圖 12.984 m），平尾幅 2.88 m。機型塗裝參考外觀，未裝警用選配設備。

### AW169、AW189（2026-12-25 10:18）
- [AW169 短鼻三視圖](https://sloanehelicopters.com/_/uploads/AW169_Brochure.pdf#page=16)、[EASA.R.509](https://www.easa.europa.eu/en/downloads/18869/en#page=6)、[原廠實拍與 2025 年性能](<https://helicopters.leonardo.com/documents/16114711/0/LDO_AW169_Brochure_2025.pdf/7f0a85a8-65cb-1b08-ce1e-b2be5637ea9d?t=1742381221152#page=7>)。輪式短鼻，機身 12.19 m、旋轉總長 14.65 m、全高按目前手冊 4.50 m，採 3.21 m 安定面。航程用 PW210A1 版 785 km。
- [AW189 OEB 三視圖](https://www.easa.europa.eu/sites/default/files/dfu/certification-experts-docs-oeb-reports-agusta-AW189-Draft-OEB-Report-10-01-14.pdf#page=16)、[EASA.R.510](https://www.easa.europa.eu/en/downloads/16509/en#page=6)、[原廠海上人員運輸照片與性能](<https://helicopters.leonardo.com/documents/16114711/0/BROCHURE%2BAW189%2BEnergy%2BServices.pdf/52c92220-2d38-b9c6-460d-5ad57b19957c?t=1742377594180#page=7>)。機身 14.60 m、旋轉總長 17.57 m。尾槳 2.90 m。標準航程版，收輪後仍可見少量主胎。
- 以 build_h125.py / check_h125.py -- 100 --all <id> 建置及檢查。座位與管線、門軸、旋翼角度、支柱收放路徑、輪艙內部與地面示範轉速皆為估製。動畫檢查為各輸出格式之間的差值。

### Kopter AW09（2026-12-25 10:27）
- [Leonardo THI 01/2025 尺寸與三視圖](https://heliflite.com.au/wp-content/uploads/2025/07/BROCHURE.pdf#page=28)、[艙門與配置](https://heliflite.com.au/wp-content/uploads/2025/07/BROCHURE.pdf#page=31)、[試驗機照片](<https://helicopters.leonardo.com/documents/16114711/0/BROCHURE%2BAW09.pdf/92a4e520-7cd7-fc11-9528-4fc4d3702265?t=1694165614584#page=2>)、[Kopter](https://koptergroup.com/sh09/)。機身 11.04 m，旋轉總長 13.10 m，主旋翼直徑 10.96 m，尾槳直徑 1.21 m，平尾寬 3.12 m。選用開發機外形、高能見度下窗和 1+5 席配置。不同試驗機有差異。門鉸鏈、涵道葉片間隔、內部機械、塗裝和轉速為示意。

### Robinson R22 Beta II、R44 Raven II、Cadet 與 R66 NxG（2026-12-25 10:47）
- Robinson POH §1、§7，詳見各型資料來源。依 [R22](https://www.heliczech.cz/wp-content/uploads/2025/09/R22_POH_09.2025.pdf)、[R44 II](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_II_POH_09.2025.pdf)、[Cadet](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_Cadet_POH_09.2025.pdf)、[R66 NxG](https://www.robinsonheli.com/helicopters/r66-nxg-riviera) 後期對稱平尾。尾槳直徑 42、58、58、60 吋。R66 參照原廠 2026 年 2 月型錄 Riviera 展示機，站內部分舊實拍是較早構型。R44 與 Cadet 共用獲證外形，後排用途與動力分開。
- 槳距行程、罩門鉸鏈、系統管路、字型和色值為展示近似。滑桿滿格對應 R22 / R44 的動力接通上限 530 / 408 rpm、R66 額定 408 rpm，滑桿百分比不可當機上轉速表讀數。GLB 刻意慢轉，網站用 mainRpm、tailRatio、blowerRatio。

### MD Helicopters MD 500E 與 MD 530F（2026-12-25 11:01）
- [500E](https://www.mdhelicopters.com/wp-content/uploads/2023/05/MD-500E_Product-Spec_May-2023.pdf) §3 表格與側視圖採不同高度，以側視圖 9.02 ft、2.14 ft 構型建模。[530F](https://www.mthuttaviation.co.nz/wp-content/uploads/2023/07/MD_530F_Product_Spec-2023.pdf) 依標準滑橇、全長 9.80 m、主旋翼 8.38 m。造型取自 G-SSCL 與 MDHI 530F 封面，不複製註冊號及機關標誌。
- 500E 網站演示採 [NASA 表 1](https://ntrs.nasa.gov/api/citations/19880002069/downloads/19880002069.pdf#page=10) 的 492／2933 rpm。530F 主旋翼用 [CSP-FF-1](https://doczz.net/doc/6549588/md-helicopters-inc.--csp-ff-1-rotorcraft-flight-manual-530f) 動力接通上限 477 rpm，尾槳傳動比借用 500E 作示意。噴漆線條、斜盤連桿、門軸角度及動力艙內構為估製。

### Sikorsky S-92A+ 海上運輸（2026-12-25 11:19）
- [Sikorsky 三視圖](https://lockheedmartin.com/content/dam/lockheed-martin/rms/documents/s-92/9244_S-92%20MM_Brochure_2024_1.pdf#page=14) 與 [S-92A+ 說明](https://news.lockheedmartin.com/2026-03-06-Sikorsky-Ramps-Up-Production-of-New-Variant-S-92-Helicopter)。主旋翼直徑 17.17 m、旋轉全長 20.88 m。19 座、Phase IV、CT7-8A6。艙門窗配置參照 [Offshore Norge 074 附錄 E3](https://www.offshorenorge.no/contentassets/8925fa2f287f498a9210f1204205bf45/074---recommended-guidelines---helideck-manual-rev.-05---01.10.26.pdf#page=87) 的 S-92A。藍紅白色帶參考實拍，不複製登記及標誌。
- [尾槳及右平尾](https://www.aircraftrecognitionguide.com/sikorsky-s-92)、[輪架方向](https://www.aviastar.org/helicopters_eng/sik_s-92.php)、[主旋翼 105% 轉速](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA_IM_R001_Sikorsky_S92A_Issue_09.pdf#page=5)。展示用 258 rpm，尾槳比 5.1 為估值。拆卸窗停在艙外供檢視。鉸鏈、輪井、機械內構和收放行程為示意。

### Schleicher ASK 21 B（2026-12-25 11:32）
- [原廠三視圖](https://www.alexander-schleicher.de/wp-content/uploads/2019/02/21B-3SA.jpg)、[實機及儀表照片](https://www.alexander-schleicher.de/wp-content/uploads/2019/04/AS-Einzelprosp-21-B-d-e-03-2019-u-k.pdf) 和 [維修手冊](https://ddsc.org.au/wp-content/uploads/2023/06/ASK-21B-Maintenance-Manual-2023-6-5.pdf#page=47) §§1.4、2.2.5、2.3.1、3.2。取 17 × 8.35 m、4° 上反與 3.1 m 平尾，升降舵上 22.6° 下 16.2°、副翼上 33.9° 下 12.4°，方向舵 ±27.8°。檢查減速板全伸時下緣距翼面 25–35 mm。
- 使用紅白教練機配色。翼型和線條由圖面擬合，開罩時序、儀表、擺桿尺寸與輪罩內構為示意。未複製機號。

### Alexander Schleicher AS 33 Me（2026-12-25 11:51）
- [原廠三視圖](https://www.alexander-schleicher.de/wp-content/uploads/2019/01/33-3SA-blau.jpg)、[首飛照片](https://www.alexander-schleicher.de/the-as-33-me-is-airborne/)、[共用動力構造](https://www.alexander-schleicher.de/en/the-as-33-will-become-an-electric-self-launcher/)、[EASA.A.656 第 5 版](https://www.easa.europa.eu/en/downloads/119201/en#page=11) 的 18 m 版本，面積 10 m²，機長 6.50 m，EA911/1-35LK、35/25 kW、AS2F1 雙葉槳直徑 1.20 m，四片式上翼面減速板。
- 彎度與滾轉疊加，著陸偏角內外 48°／12° 參考同系列 [AS 33 Es 手冊 §7.3](https://www.a-glider-for-renting.com/Dedicated/pdf/AS-33%20D-KTJL%20Flight%20Manual.pdf#page=125)。Me 的實際操縱曲線、桿件、翼型剖面、內裝、輪艙和艙門作動時間為展示估值。

### Schempp-Hirth Ventus-3 Sport 與 Arcus（2026-12-25 11:57）
- [Ventus-3 Sport 三視圖](https://www.schempp-hirth.com/fileadmin/user_upload/3Views-V3S-18m.png)、[單座座艙與實機照片](https://www.schempp-hirth.com/fileadmin/schempp-hirth/Resources/Documents/Prospekte/Ventus-3_Prospekt_alle_Modelle_Einzelseiten.pdf#page=15)、[原廠參數](https://www.schempp-hirth.com/en/sailplanes/ventus/)、[同系 3T 的減速板資料](https://www.easa.europa.eu/en/downloads/47847/en#page=5)。以無動力 18 m／10.84 m²、機長 6.63 m、單座右掀罩為準。
- [Arcus 2013 年飛行手冊](https://vinon-soaring.fr/en/preparing-your-flights/downloadable-documents/48-useful-documents/49-flights-manuals?download=7%3Aarcus-aava-en#page=18) §1.4、§1.5 及[原廠照片](https://www.schempp-hirth.com/en/sailplanes/arcus)。取無動力原版、固定前輪選配，20 m／15.59 m²、長 8.73 m、前進內翼轉後掠、三片減速板，雙座共罩右開。未混入後期 Arcus 20 換裝平尾。兩型翼型、座艙內構、操作偏角與動作時序為展示近似。

### Pipistrel Explorer（2026-12-25 12:14）
- [原廠照片](https://www.pipistrel-aircraft.com/wp-content/uploads/2026/09/Pipistrel_Explorer.pdf#page=4)、[EASA.A.573](https://www.easa.europa.eu/en/downloads/20704/en#page=18)、[飛行手冊](https://skymaster.com.pl/wp-content/uploads/2025/10/POH-121A-00-40-050_C01-Pilot-Operating-Handbook-1.pdf#page=12) §1.4、1.5、7.2–7.5。取 6.42 × 10.70 × 2.08 m，水平尾翼展 2.18 m，MTV-33 雙葉槳直徑 1.70 m，四段襟副翼定位 −5/0/9.5/20°，起飛展示 9.5°。前輪最大轉向 45°，輪距／軸距 1.60／1.58 m。轉速、槳距、差動偏角、開門角度、連桿、翼型與螺旋槳截面為示意。

### Sling 2 與 Explorer 翼根複驗（2026-12-25 12:22）
- [維修手冊 Rev 2.9](https://slingaircraft.com/wp-content/uploads/wpfd/preview_files/Sling-2-LSA-Maintenance-Manual-Rev-2.9%287a1bc993c84aa757a165fbc2984ae42f%29.pdf#page=22) 三視圖、§1.13 的行程及[飛行手冊 Rev 2.7](https://fcrs.co.za/documents/3/Sling-2-Pilot-Operating-Handbook-Rev-2.7.pdf#page=16) §1.4 與 §7。[原廠配備](https://slingaircraft.com/aircraft/sling-2/) 及[側窗、機鼻、尾翼和輪罩照片](https://commons.wikimedia.org/wiki/File:Airplane_Factory_Sling_2_%E2%80%98OO-SON%E2%80%99_(34209337312).jpg)。外形按 6.675 × 9.165 × 2.50 m、主輪距 1.95 m、軸距 1.41 m、2.825 m 水平尾翼。舊 POH 圖標 2.45 m，§7.2 襟翼表末段 32°，本版以較新版維修手冊的 2.50 m、30° 為準。左配平上 5／下 25，升降上 28／下 20，副翼 ±22，方向舵 ±25°。座艙罩行程、發動機艙內構、槳徑、轉速、舵面截面和鉸座依圖估製。

### Daher Kodiak 100 Series III（2026-12-25 12:40）
- [Daher 三視圖](https://huginnaviation.com/wp-content/uploads/2025/05/K100-and-K900-Comparison.pdf#page=3) 採標準輪與四葉槳配置，10.30 × 13.72 × 4.48 m，主輪距 3.48 m，投影面積 22.30 m²。[EASA.IM.A.632](https://www.easa.europa.eu/es/downloads/22488/en) 第 5、8–9 頁 A 節列的全長 10.42 m 和廠方圖冊不同，此處以圖冊外形尺寸為準。PT6A-34 配 96 吋槳，副翼上 28°／下 15°，左配平 ±30°，方向舵 ±26°，升降上 30°／下 22°，雙配平上 15°／下 12°。
- [POH 第 7 章](https://studylib.net/doc/27735545/kodiak100-poh) 電動開縫福勒襟翼 0、10、20、35°，每側三副雙槽滑軌。[後門實拍](https://www.australianflying.com.au/flight-tests/jack-of-all-trades)、[黃黑塗裝 N491KQ](https://commons.wikimedia.org/wiki/Category:N491KQ_%28aircraft%29)。後門分兩片，上扇帶兩窗，下扇展開雙踏板。比例取自圖冊，槽線按行程反算。引擎艙管線、槳距、轉速、舵軸、艙門角度、座位及漆線依可見細節估製。

### Diamond DA50 RG（2026-12-25 13:03）
- [Diamond 外形圖](https://www.diamondaircraft.com/fileadmin/diamondaircraft/documents/da50/DA50_DiamondAircraft_4pager_2026_digital.pdf#page=3)、[EASA.A.639](https://www.easa.europa.eu/en/downloads/119306/en) 第 5–7 頁、[DA50 AFM 9.01.01-E rev 20](https://www.scribd.com/document/1043985391/DA50-AFM-Rev-20) 第 1、7 章。機長 9.24、翼展 13.41、高 2.95 m，翼面積 16.43 m²。主輪距 2.87 m、軸距 2.77 m。前輪向後，主輪向內。[收放中](https://www.diamondaircraft.com/fileadmin/_processed_/8/d/csm_DAI-Fyl-in_6a_2508a2b42b.jpg)、[機腹近照](https://www.diamondaircraft.com/fileadmin/_processed_/d/2/csm_DA50RG_DSC1388a1_393b1fb1af.jpg)可見兩主輪底面。[後排登機](https://www.diamondaircraft.com/fileadmin/_processed_/e/1/csm_DA50_DSC2170_cc9da1fcea.jpg)用左後門，右後窗是可移除出口。
- CD-300 三葉 2.10 m。襟翼 0／20／38°，差動副翼上 25°下 15°，升降舵上 18.5°下 15°，方向舵左 20°右 25°，前輪左右 42°。鉸鏈、主輪蓋曲面及前輪門錯時、氣動外形截面、引擎管線與配色按公開照片和尺寸估製。

### Piper M700 Fury（2026-12-25 13:26）
- [原廠圖集](https://www.piper.com/wp-content/uploads/2024/02/2026_M700_Brochure.pdf)、[Piper 767-120](https://www.scribd.com/document/1091992664/AMM-1-767-120-PA-46-701TP-MM-20250919-Vol-1) 第 6 與 32 章、[EASA.IM.A.077 F.III](https://www.easa.europa.eu/en/downloads/7370/en#page=46)、[FAA A25SO §VI](https://openairdocs.org/tcds/A25SO) 與 [N701FY 實拍](https://www.aopa.org/news-and-media/all-news/2024/june/pilot/piper-m700-fury-unleashed)。採型別資料 9.05 × 13.15 × 3.44 m，翼面積 19.42 m²。三視圖標示輪距 4.14、軸距 2.49 m。五葉 Hartzell 在 30 吋處低槳距 17.7°、順槳 83.2°、反槳 −11°。
- 收前輪時輪叉轉平 90°，主輪向內折，主輪側面外露。旋轉方向參照 [M600 前輪資料](https://ntsb-reports.com/data/20200703X24852/2020-07-03-Piper-PA46-600TP-N89MA-D-W-Associates-Fl-Titusville)。襟翼 0／15／35°，副翼上 24.7°、下 20°，升降舵上 13°、下 14°，方向舵左 20°、右 30°。外皮截面、座艙及配色按照片估製，鉸鏈、艙門及維修動作供辨識示範。

### Daher TBM 910 與 960（2026-12-25 13:50）
- [910 PIM](https://www.flythetbm.com/pims/pim_910.pdf#page=17)、[960 PIM](https://www.tbm.aero/documents/file/123#page=12) §1.2、7.2–7.5、[EASA.A.010](https://www.easa.europa.eu/en/downloads/16508/en#page=18)、[HB-KRC](https://www.zupimages.net/up/24/12/8ix0.jpeg) 及 [960 登機實拍](https://www.aeronavesavenda.com/wp-content/uploads/2023/11/daher-tbm-960-2023-5.jpg)。兩型採 10.736 × 12.833 × 4.355 m，軸距 2.914 m、主輪距 3.874 m、翼面積 18 m²。PT6A-66D 搭 NC8834K 和 PT6E-66XT 搭 86DB01B，30 吋站位順槳 85°／86.1°、反槳 −9°／−9.3°。
- 連動滾轉擾流板、襟翼 0／10／34°，前輪向後，主輪向內，收輪後均覆蓋。右側緊急出口只示範向內解鎖。外皮、塗裝、輪罩連桿、踏板與座艙按公開照片估製。

### Pilatus PC-12 PRO 與 Kodiak 100 複查（2026-12-25 14:17）
- [Pilatus PC-12 PRO](https://www.pilatus-aircraft.com/assets/files/Brochures/PC-12-PRO/PC-12-PRO-Brochure.pdf#page=41)、[EASA.A.089 Issue 11](https://www.easa.europa.eu/en/downloads/7348/en#page=34)、[AOPA](https://www.aopa.org/news-and-media/all-news/2025/march/28/pilatus-moves-to-garmin-for-new-pc-12-pro)、[HB-FSG](https://img.onespotter.com/v/pPlxlp/dpKxvo/2932KWAYwRv4MNGoNya.jpg)、[HB-FPA](https://cdn.jetphotos.com/full/5/606968_1754688677.jpg)。PC-12/47G 採 14.40 × 16.28 × 4.26 m，主輪距 4.53 m，主翼面積 25.81 m²，PT6E-67XP 搭 Hartzell 105 吋五葉槳，42 吋參照站位低槳距 14.7°、順槳 80°、反槳 −17.5°。
- 參照 [NGX POH §7](https://studylib.net/doc/27610947/pilatus-pc-12-ngx-pilot-s-information-manual) 與 [POPA](https://pilatusowners.org/wp-content/uploads/2014/09/POPA-FALL-2014.pdf#page=25) 示意家族機構。兩側主輪保留外露輪面，前輪包覆；右翼出口只展示解除定位。軸距 3.746 m、槳形、舵角、輪架路徑、曲線塗裝及內裝依照片估製。
- Kodiak 100 左貨門開口前緣站位調到 5.676 m，維持原門寬與開角，階梯安裝位置隨之調整。屬模型淨空修正，非原廠實測站位。

### Beechcraft Denali（2026-12-25 14:37）
- [Textron 尺寸](https://beechcraft.txtav.com/-/media/beechcraft/files/product-card/denali_product_card.ashx#page=2)、[原廠簡介](https://cessna.txtav.com/-/media/beechcraft/files/brochures/txtav_beechcraft_denali_brochure.pdf)、[貨門與撐桿](https://fly.txtav.com/2020_02_CN_TP-Denali-Insider-Landing-Page_Landing-Page.html?values=Denali)、[試飛機](https://cdn.jetphotos.com/full/6/91463_1638537057.jpg)、[輪架](https://www.airdatanews.com/uploads/aviation/2025/02/beechcraft-denali-textron-aviation-pcyr9cv.webp)、[兩門開啟](https://photorecon.net/wp-content/gallery/beech-denali/DSC_0062.JPG)。14.86 × 16.54 × 4.65 m，GE Catalyst，直徑 105 英寸的五葉槳。左右四窗，左後窗隨 53 × 59 英寸貨門上掀。依試飛機估製輪架、螺旋槳剖面、控制角度、內裝及塗裝，非原廠 CAD。

### Pilatus PC-24（2026-12-25 15:08）
- [Pilatus 三視圖](https://www.pilatus-aircraft.com/assets/files/Brochures/PC-24/Pilatus-Aircraft-Ltd-PC-24-Factsheet.pdf#page=3)、[規格](https://www.pilatus-aircraft.com/assets/files/PC-24-Just-The-Facts_2026-05-22-083119_osoc.pdf#page=4)、[BCA 試飛](https://oldwww.pilatus-aircraft.com/data/news/BCA_PC-24_Flight_Review_2018_Non-Printable.pdf)、[AIN](https://oldwww.pilatus-aircraft.com/data/news/AIN-Article-PC-24-Pilatus-Aircraft-Ltd.pdf)、[輪艙](https://oldwww.pilatus-aircraft.com/data/document/6253d442abb7c814236797.pdf#page=21)、[HB-VSA 兩門全開](https://2.bp.blogspot.com/-iQWUIhzWoWA/WuDpwwSQqMI/AAAAAAAATx4/dz2KykLBDHw86cuYN1N6oEM5HvPp3pB6wCLcBGAs/s1600/MG_PC-24_3.%2BPrototyp_Pilatus%2BAircraft%2BLtd._HB-VSA_19.04.18_FDH_6589.JPG)、[左前視角](https://cdn.jetphotos.com/full/6/15451_1574617827.jpg)、[右側](https://www.flugzeug-bild.de/1200/cat-aviation-hb-vga-pilatus-pc-24-173717.jpg)、[起落架伸出](https://airwar2.ru/image/idop/aliner/pc24/pc24-2.jpg)、[HB-VSA 機腹](https://cimg8.ibsrv.net/gimg/www.rcuniverse.com-vbulletin/1475x936/38471329_1890312204345028_5105148353096712192_o_c1cb1e01cd2c93a3478e51eab8728e6c788491c6.jpg)、[收輪輪廓](https://cdn.nur.kz/images/1200x675/38d4b7c082a2399d.jpeg?version=1)。16.80 × 17.00 × 5.30 m，翼面積 30.91 m²，水平尾翼跨度 6.80 m，雙 Williams FJ44-4A。左舷貨門與登機梯，機翼上方緊急出口只示範鬆脫。網站示範 15° 起飛襟翼與 8° 以上滾轉輔助，GLB 分別演示各通道。輪艙門時序、剪式連桿、葉片與塗裝依公開圖文估製。

### HondaJet Elite II（2026-12-25 15:35）
- [Honda 規格圖](https://www.hondajet.com/-/media/HondaJet/Documents/Technical-Papers/Elite-II/HondaJet-Elite-II-Brochure_091126.pdf#page=12)、[研發資料圖 18–21](https://global.honda/en/technical-review/PDF/016-2/016-2_37e.pdf#page=7)、[Elite II 地面擾流板](https://hondanews.com/en-US/releases/release-5f4d29bb498c578206758b63b10b609d-honda-aircraft-company-reveals-latest-aircraft-the-hondajet-elite-ii)、[Elite 操作手冊](https://www.scribd.com/document/849495841/EASA-POM-Elite-compressed)、[HA-420 POM](https://studylib.net/doc/28056477/hondajet-model-ha-420-pilot%E2%80%99s-operating-manual-revision-b...)、[T7-VRF](https://img.onespotter.com/v/Y455GZ/VZkzNY/4730dKWAYwvaOQmoNya.jpg)、[側視](https://elasticbeanstalk-us-east-1-921481824325.s3.us-east-1.amazonaws.com/tailimages/N902TH_external.jpg)、[主輪與襟翼](https://d2xgqyuql1olth.cloudfront.net/assets/Uploads/2023-10/HondaJet.jpeg)、[尾部](https://image.carnews.com/2025/11/image-20.jpg)、[早期三視圖](https://doc8643.com/static/img/aircraft/3D/HDJT.jpg)、[俯視](https://dbr.bg/media/002/hoje1~1.l.webp)、[排氣與後行李艙](https://9d34f34766b82f91ce87-fa905c8c11750b1ef1f5c9ae1c86dbf6.ssl.cf2.rackcdn.com/6856/MhcPyPevA2lPnryEZtG9m4wx8DWIw6YwRoGGmj8grqUsE.jpg)、[前門](https://static.wixstatic.com/media/90c2ac_eb091cf7fb2144c39619d5f41bb5cdfd~mv2.jpg/v1/fill/w_940%2Ch_519%2Cq_90/90c2ac_eb091cf7fb2144c39619d5f41bb5cdfd~mv2.jpg)、[HF120](https://c.flyradius.com/images/thumbnails/images-honda-hondajet-honda-hondajet-engine-hf120-h1a-fit-600x600.jpg)、[短艙](https://www.aopa.org/-/media/Images/Legacy/AOPA/Home/News/All/2013/October/NBAA/1021_hondajet_engine.jpg)、[離地](https://cdn.shopify.com/s/files/1/0506/8010/3100/files/UAE.png?v=1752850553)。12.99 × 12.12 × 4.54 m。以量產型外形和雙片主輪門為準，技術圖為早期型，15.7°／50°、機構節點、混合器、維修罩和尾錐開度依圖文估製。

### Embraer Phenom 100EX / 300EV（2026-12-25 16:17）
- 100EX [原廠三視與規格](https://embraer.com/media/03xjembo/114-2024-brochure-phenom-100ex-40-fb-digital.pdf#page=21)、[原廠照片](https://www.embraer.com/media/nskpj2xy/phenom-100ex_exterior_1.jpg?v=1dbaf9f72212fc0)、[N6032F](https://pbs.twimg.com/media/GptOtuwaAAAAJI1.jpg)、[型別資料](https://www.scribd.com/document/853621020/FAA-2018-0088-0011-attachment-6)、[系列差異](https://www.easa.europa.eu/sites/default/files/dfu/20131017%20EMB%20500_505%20OEB%20Report.pdf)。12.82 × 12.30 × 4.35 m，PW617F1-E，10°／26°／36° 後緣襟翼。
- 300EV [原廠資料](https://www.embraer.com/executive-jets-our-aircraft/phenom-300ev/en/)、[原廠側視](https://www.embraer.com/media/zccbi4pw/p300ev-sideview-01-cr-02.png)、[N373EE](https://aeromagazine.uol.com.br/media/_versions/embraer-phenom-300ev-n373ee_widelg.jpg)、[電傳致動器](https://www.liebherr.com/fi-fi/n/liebherr-supplies-electromechanical-rudder-actuator-for-phenom-300ev-%E2%80%93-a-milestone-in-civil-aviation-295040-4121348)。15.64 × 15.91 × 5.10 m，PW535E1。[300E 系列圖](https://embraer.com/media/prehi32t/114-2025-brochure-phenom-300e-18-fb-eletronic.pdf#page=10) 用於共同外形基準，EV 尾舵及塗色以新版為準。[系列訓練資料](https://www.scribd.com/document/858967976/Phenom-300-EPTM-Rev-3) 用來估算 8°／26°／35°、滾轉輔助、安定面與自動配平。模型展示機械關係，未複製飛控律。兩型風扇、行李艙、內部配管、密封邊與連桿長度、非公開行程為示意。

### Embraer Praetor 500E / 600E（2026-12-25 16:41）
- [500E 規格與三視](https://www.embraer.com/media/a1ubdore/brochure-praetor-500e-electronic.pdf#page=28)、[N509EE](https://embraer.com/media/gv4ayvam/p500e_exterior-1.jpg?v=1dd145cc600c970) 與 [600E 規格與三視](https://embraer.com/media/szcn4t4f/brochure-praetor-600e-electronic.pdf#page=20)、[N645EE](https://cdn.privatejetcardcomparisons.com/uploads/Praetor-600E-photo-Cleveland-OH.jpeg?fit=crop&h=628&w=1200)。機長 19.68／20.74，翼展 21.50，機高 6.43／6.41，水平尾翼 7.34 m。共用 EMB-545、550 家族的機構，分開校對機身、舷窗、門、翼根與發動機位置。
- [FAA TC00062IB 轉載](https://openairdocs.org/tcds/TC00062IB) 控制面表，[Safran 反推](https://www.safran-group.com/products-services/embraer-praetor-500600-thrust-reversers)，[試飛報告](https://cfsjets.com/2021/12/02/pilot-report-embraer-praetor-600/)，[同系翼下和輪艙](https://cdn.jetphotos.com/full/6/576060_1681159634.jpg)、[尾錐及短艙](https://media.sandhills.com/img.axd?c=True&checksum=TVvZTwluYx0RH%2BT7MlU3G%2Fx5Xyh%2FAkuF12wgMOMzm7g%3D&ext=&h=460&id=8001089672&lp=&p=&rt=0&rwl=False&sz=Max&t=&w=614&wid=6072144879&wt=False)。襟翼分三格，內側 6.77／20.11／35.72°，外側 6.56／19.72／36.58°。擾流板滑桿 70% 對應空中 30°，到頂為地面 40.5／43／40.5°。內部管線、反推偏角、風扇幾何、門片時序和支柱運動依照片與淨空估算，沒有原廠飛控律。

### Dassault Falcon 2000LXS / 900LX（2026-12-25 17:05）
- 2000LXS 20.23 × 21.38 × 7.11 m，900LX 20.21 × 21.38 × 7.55 m。依 [2000LXS 原廠側面](https://images.dassault-aviation.com/f_auto%2Cq_auto%2Cg_center%2Cdpr_auto/wp-auto-upload/1/files/2017/05/DA00028574M.jpg)、[機翼與短艙](https://cdn.jetphotos.com/full/5/572017_1710252195.jpg)、[2000EX 結構](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/DASSAULT_FALCON_000DX-EX-Structure.pdf#page=21)、[輪艙](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/DASSAULT_FALCON_000DX-EX-Landing_Gear_and_Braking_System.pdf#page=8)、[FAA A50NM 轉載](https://openairdocs.org/tcds/A50NM)、[900LX 原廠規格](https://www.aerocontact.com/public/img/aviaexpo/produits/catalogues/83/aircraft_specification_falcon_900lx.pdf#page=8)、[900EX 結構](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Structure.pdf#page=20)、[FAA 型別資料](https://drs.faa.gov/api/content/alf/18bdedbd-bb1e-4c8e-8c26-46eac76df81f#page=12)、[ES-SLS 左側](https://img.onespotter.com/v/ZBzzqZ/9ZlEGp/1112P1NoJnLy4rzoBEJ.jpg)、[右側](https://md.aviapages.com/media/2019/01/15/Falcon_900LX.jpg) 和 [NASA TFE731-60 風扇](https://ntrs.nasa.gov/api/citations/20020045236/downloads/20020045236.pdf#page=27) 估製。前後輪距 7.39／7.90 m，主輪距 4.45 m，雙輪。900LX 仿照 ES-SLS 色帶，2000LXS 雙藍線與型號為示範。
- 襟翼 40°、方向舵 ±29°、升降舵上20°下16°、配平抬頭10°低頭2°。2000LXS 內段縫翼轉角按同系估計。剪式襟翼機構、支柱、行李梯、開門時序、維修細節、PW308C 葉數與座艙為展示近似。模型以平滑滑桿展示端點，不模擬飛控律。

### Falcon 6X、8X、10X 與五型 Falcon 主輪艙（2026-12-25 17:48）
- 6X F-WAVE 外廓 25.546 × 25.942 × 7.856 m，主輪距 4.156 m，前後輪距 10.792 m。依 [EASA A.580](https://www.easa.europa.eu/sites/default/files/dfu/EASA.A.580_-_Dassault_Falcon_6X_-_TCDS_Issue_3.pdf#page=11)、[FAA T00065IB 轉載](https://openairdocs.org/tcds/T00065IB)、[原廠介紹](https://www.dassaultfalcon.com/news/falcon-6x-2-2/)、[試飛評論](https://www.bjtonline.com/business-jet-news/a-pilot-reviews-dassaults-falcon-6x) 和 [實機](https://images.dassault-aviation.com/w_2000%2Cf_auto%2Cq_auto%2Cg_center%2Cdpr_auto%2Cc_fill/wp-auto-upload/1/files/2021/06/DA00044598_S-1.jpg)。每側 14 窗、入口天窗，主襟翼全放 48°，襟副翼由彎度與滾轉兩軸合成。雙 PW812D 反推。
- 8X F-WWQA 外廓 24.46 × 26.29 × 7.94 m，主輪距 4.32 m，前後輪距 10.30 m。[地勤手冊尺寸圖](https://www.luxaviation.com/wp-content/uploads/2020/11/LXA_Ground_Handling_Manual_2.1_181120.pdf#page=90)、[FAA A59NM 轉載](https://openairdocs.org/tcds/A59NM)、[英國型別資料](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3875#page=17)、[Safran 反推構形](https://www.safran-group.com/news/falcon-8x-business-jet-enters-service-nacelle-systems-safran-nacelles-2016-10-28) 和 [實機](https://www.aviontourism.com/en/media/luxurypost/images/1920-900-fix/89cb05ac-1f76-4ed5-acca-27d3b3554e36)。每側 16 窗，三發 PW307D，中央進氣道彎曲且只有中央反推。7X 改裝型的舵面端點用於展示，未實作飛控律。
- 10X F-WINS 取 33.4 × 33.6 × 8.4 m，依 [達梭高升力構形](https://www.dassaultfalcon.com/news/falcon-10x-2/)、[首飛紀錄](https://www.dassaultfalcon.com/news/dassaults-falcon-10x-makes-maiden-flight/)、[Pearl 10X](https://www.rolls-royce.com/products-and-services/civil-aerospace/business-aviation/pearl-10x.aspx)、[Liebherr](https://www.liebherr.com/en-gb/aerospace-and-transportation-systems/markets/engines-and-nacelles/case-studies/pearl%C2%AE10x-engine-7172839)、[實拍](https://static.wixstatic.com/media/b7a7e5_5b05ff37c4eb42c1a99902e268c956cb~mv2.jpg/v1/fill/w_764%2Ch_430%2Cal_c%2Cq_80%2Cenc_avif%2Cquality_auto/b7a7e5_5b05ff37c4eb42c1a99902e268c956cb~mv2.jpg)。雙側出口、T 尾、綠色底漆、單推力桿，每側 19 窗、4 片縫翼、2 片襟翼、6 片擾流板。依公布機長不含試飛探桿。試飛階段的配置、舵角與輪距含估值。
- 三型的艙門連桿、座艙內裝、襟翼軌跡、發動機內部、反推驅動、葉數、字樣與塗色屬外觀與動作示意。五型主輪內門先開再合，外側板隨支柱，另有肩門與內縮遮縫邊條。Blender 背景執行 tools/build_airframe_batch.py -- --export <id>、tools/check_bizjets.py -- --source 100 <id>、tools/check_light_glb.py -- <id> 和 tools/check_airframe_batch.py -- --glb <id>。

## A220-100、A220-300 客運版（cs100、cs300）

- 參照 [Airbus ACP Issue 013 尺寸表及三視圖](https://mediaassets.airbus.com/pm_38_945_945825-4xwkn1oo4y.pdf?fileName=a220-aircraft-characteristics-publication-acp-oct-2026.pdf#page=152) 圖 1 與表 2–5、兩型機門距機鼻圖（101、142 頁）。機身寬 BB 3.5052 m、高 B 3.7211 m。翼展採載油狀態 35.0855 m。-100 軸距 13.0988 m，-300 為 15.2324 m。兩型分開放樣圓筒段、輪艙開口、舷窗、翼上出口及後貨艙。實拍參考 [ITA -100](https://commons.wikimedia.org/wiki/File:ITA_Airways_A220-100_EI-HLE_2024-06-15_Munich_Airport_p02.jpg) 及 [Air Canada -300](https://commons.wikimedia.org/wiki/File:Air_Canada_A220-300.jpg)，機身塗裝為自製。窗列按照片示意，實際封窗與天線選裝隨機隊變動。
- 使用本站 BD-500 部件庫，保留 PW1500G 轉子、反推、四片風扇罩、翼面、主輪外露圓形輪窩、前輪門復閉、客艙勤務門及前後貨艙。機構、開度、展示轉速與飛行時序為近似。翼上緊急出口為外觀分件。原有 FR24 靜態機體由本站新幾何取代。
- Blender 背景執行 `-b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export cs100 cs300`。分別用 `-P tools/check_acj220_motion.py -- 100 cs100 cs300` 及 `-P tools/check_light_glb.py -- cs100 cs300` 驗收，再執行 `python tools/check_gear_timing.py cs100 cs300`。

### A318 / A319 / A320 ceo（本機 v430）
- 依 Airbus AC [A318](https://www.airbus.com/sites/g/files/jlcbta136/files/2023-05/Airbus-techdata-AC-A318_0523.pdf#page=32)、[A319](https://mediaassets.airbus.com/pm_38_916_916263-0hxcf0237y.pdf#page=42)、[A320](https://www.airbus.com/sites/default/files/2023-05/Airbus-techdata-AC-A320_0523.pdf#page=41) 三視圖、輪距和艙門站位。實拍對照各機 data/ 的 overview 照片 F-GUGJ、G-EUOG、VH-XNJ。機身長度 31.45 / 33.84 / 37.57 m，軸距 10.25 / 11.04 / 12.64 m。前二者採翼尖端板（34.10 m，A319 另有 35.80 m 選裝），A320 採 Sharklet（35.80 m）。機型選配與識別塗色不代表特定註冊號。
- 依 [CFM56](https://www.cfmaeroengines.com/wp-content/uploads/2017/08/FICHES_CFM56_170x260H-v8.pdf#page=2)、[V2500](https://filecache.mediaroom.com/mr5mr_prattwhitney/180603/download/ce_v2500_pCard.pdf#page=2) 與[訓練資料](https://studylib.net/doc/27192592/a320-training-part-2-of-2) 區分 36 片帶中段支撐與 22 片寬弦風扇、四扇翻門與滑套。A320 前後貨門向外開，[散裝貨門](https://www.scribd.com/document/234571045/52-DOORS)向內上收。支臂、行程、曲面及時間依公開外觀近似。
- Blender 背景執行 build_airframe_batch.py -- --export a318 a319 a320，再執行 check_classic_motion.py -- 100 a318 a319 a320、check_light_glb.py -- a318 a319 a320，以及 python tools/check_gear_timing.py a318 a319 a320。

### Airbus A330-343（a333）
- [Airbus AC A330 2025-12，pp.60–61、118–119](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf#page=60) 定位 63.67 × 60.30 m、輪距 10.68 m、軸距 25.38 m、四對門、前後艙和散裝艙。採 Trent 700 選型，雙輪架各雙軸，輪架離地後傾轉再回正收起。引擎和翼箱參照同系統 A330-743L，安裝站位、尖端短翼、機身與尾段另外建構。窗框、輪艙內構及開度為視覺還原。
- 對照 [9M-XXQ](https://commons.wikimedia.org/wiki/File:AirAsia_X_Airbus_A330_9M-XXQ_Perth_2024_(02).jpg)、[正面風擋](https://commons.wikimedia.org/wiki/File:Airbus_A330_Front_View.jpg) 及[翼端](https://commons.wikimedia.org/wiki/File:Wingtip_device_on_a_China_Eastern_Airlines_Airbus_A330-343.jpg)。使用同上批次、classic_motion、light_glb、gear_timing 指令，機型參數改為 a333。

### 初代白鯨 A300-600ST（beluga）
- [Airbus A300-600ST 救援資料](https://www.airbus.com/sites/g/files/jlcbta136/files/2021-11/Airbus-Commercial-Aircraft-ARFC-A300-600ST-Jun-2007.pdf#page=7) pp.4、7、14、16 和 [A300-600 機場規劃圖](https://www.aircraft.airbus.com/sites/default/files/2023-02/Airbus-Commercial-Aircraft-AC-A300-600-Dec-2009.pdf#page=22) pp.22–23、[STAC 主輪架](https://www.stac.aviation-civile.gouv.fr/sites/default/files/stac/chaussee/abaques/a300_600bel.pdf)、[NASA 高升力裝置報告](https://ntrs.nasa.gov/api/citations/19960052267/downloads/19960052267.pdf#page=78)。56.15 × 44.84 × 17.24 m，以母型軸距及外觀估算輪位，非 XL 等比縮放。翼後緣採內側副翼、單縫襟翼，分開處理差動與下垂。
- 實拍 [F-GSTA](https://commons.wikimedia.org/wiki/File:Airbus_Beluga_Airbus_A300B4-608ST_F-GSTA_(28858044414).jpg)、[F-GSTB](https://commons.wikimedia.org/wiki/File:Airbus_A300-600ST_Beluga_F-GSTB_44675.jpg) 及[機腹](https://commons.wikimedia.org/wiki/File:Airbus_A300-600ST_Beluga_F-GSTA.jpg)。貨艙內襯、滾輪、短艙管道、門軸與動作行程為展示近似。重建與測試同 a333，參數 beluga。額外檢查主貨門的內框、補強件和內襯對外蒙皮的接觸。

### 757-300 與 747-8（客運）｜批次 429

- `tools/build_b753.py` 採 [757 Rev H](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=21) PDF 頁 21、23、35、117 的未加裝翼尖小翼版，長 54.43 m、翼展 38.06 m，22.35 m 軸距，7.32 m 主輪距。RB211-535E4 長外涵、反推滑套、兩段襟翼、每側六擾流板。輪架角度參考 [AAIB](https://assets.publishing.service.gov.uk/media/542303cbe5274a1314000bb7/dft_avsafety_pdf_501109.pdf#page=6)。[N78866](https://commons.wikimedia.org/wiki/File:United_Boeing_757-300_N78866_take_off_from_Runway_27_Boston_Feb_2025.jpg) 及 [N77867](https://commons.wikimedia.org/wiki/File:United_Boeing_757-300_N77867_on_final_approach_to_Boston_Feb_2022.jpg) 用於核對座艙、客艙和離地外形，照片中的後裝翼尖不套用。
- `tools/build_b748.py` 採 [747-8 Rev E](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-8_Rev_E.pdf#page=16) PDF 頁 16、18、25、28–30、48、99。76.25 × 68.40 × 19.35 m，延長上層客艙、斜削翼尖、克魯格前緣、翼下和機身兩組不同的主輪架，身輪依前輪轉向反向偏轉。翼輪離地姿態與身輪前折連桿為外觀近似。四具 [GEnx-2B](https://www.geaerospace.com/sites/default/files/datasheet-genx.pdf#page=2) 採 104.7 英吋、18 葉風扇。比對 [SFO 實機](https://commons.wikimedia.org/wiki/File:Lufthansa_Boeing_747-8i_at_San_Francisco_September_2023.jpg)、[風擋](https://commons.wikimedia.org/wiki/File:Lufthansa_Boeing_747-8_20180513_3722.jpg)、[開罩實機](https://commons.wikimedia.org/wiki/File:General_Electric_GEnx_on_747-8I_prototype.jpg)。

### DC-9-32、MD-82、717-200

`tools/build_dc9_family.py` 按 [DC9](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf#page=15) PDF 頁 15、20、33–34、[MD80](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD80.pdf#page=11) 頁 11、13、19–20、[717](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/717.pdf#page=12) 頁 12–13、18–19 的三視與門位圖配置。逐型實拍比對來源在各 data/<id>.json 的 overview、windshield、engine、gear 圖說。相同前段截面，軸距各 16.22、22.05、17.60 m；分別為 JT8D-9、JT8D-217、[BR715](https://www.rolls-royce.com/products-and-services/civil-aerospace/narrowbody-and-regional/br715.aspx)。後機身收束、T 尾、左貨艙、反推斗、窗列分開設定，MD-82 多一扇中貨門。DC-9、MD-82 的腹部登機梯為 `classic_stairs.py` 的剛性簡化，717 未加後梯。反推、檢修罩開角、風扇葉數和梯扶手為視覺近似。

### 707-320B、727-200

- [707 D6-58322](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf#page=16) PDF 頁 15–16、19、25。採客運 -320B，無側面大型主艙貨門。四具 JT3D 的風扇反推環和核心翻門分開，保留三個進氣口上方的增壓器進氣罩，克魯格襟翼避開四個吊架。取 12.80 m 高度和展示用 9° 離地輪架俯仰。
- [727 D6-58324](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf#page=19) PDF 頁 19–22、28。使用 -200 基本貨艙配置，中央機體內進氣道、三具 JT8D，機尾梯，內側克魯格襟翼及外側縫翼，後緣三段相連。風扇藏在彎管內。相同鼻部基本截面依機身離地高度調整，主翼、尾翼、引擎與起落架另做。實拍來源見 data/b707.json 和 data/b727.json 對應部位。進氣道、翼面傳動、扇葉數及反推為機構示意。

### DC-10-30 與 MD-11

- 依 [Boeing DC-10 ACAP](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC10.pdf#page=15) 頁 15、19、36–45、147 與 [MD-11 ACAP](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD11.pdf#page=14) 頁 14–15、29–38、98 調整機身長 55.35／61.62 m、軸距 22.06／24.61 m、平尾跨度 21.69／18.03 m 和三處下貨艙。對照 [DC-10](https://commons.wikimedia.org/wiki/File:KLM_DC-10-30_(6068067445).jpg) 與 [MD-11](https://commons.wikimedia.org/wiki/File:KLM_McDonnell_Douglas_MD-11_PH-KCK_Ingrid_Bergman.jpg) 實機。分別採 CF6-50 與 CF6-80C2D1F 客機，後者有上下翼尖。
- [中央輪](https://bst.gc.ca/eng/rapports-reports/aviation/1998/a98h0003/dit-sti/dit-sti-31.html) 向前收起，輪軸比左右主架中心靠後 0.762 m。起飛抬頭時依軸距差補償中央支柱。兩側輪架 6.4°、客艙門先內移再向上收入天花板的軌跡、發動機內構均為展示近似。

### Dash 8-402 Q400
- [D84APM 第 5 版](https://dehavillandportal.com/assets/public-documents/D84APM-R5.pdf#page=27) 頁 27–30、58–69、146 與 [DHC 規格表](https://dehavilland.com/wp-content/uploads/2025/01/DHC_Dash8_SpecSheet_v9_DIGITAL.pdf)。依總圖取 32.83 × 28.42 × 8.34 m，軸距按總圖 13.99 m，輪跡圖約 13.94 m，輪距 8.80 m。核對 [正面 S2-AGU](https://commons.wikimedia.org/wiki/File:S2-AGU_head_on_US-Bangla_Airlines_Q400_(24846202901).jpg)、[側面 9A-CQC](https://commons.wikimedia.org/wiki/File:Croatia_Airlines_Bombardier_DHC-8-402_Q400_9A-CQC_MUC_2015_01.jpg)。雙 PW150A、六葉 R408、獨立變距與地面反槳、[每側兩段襟翼與兩片擾流板](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Q400-Flight_Controls.pdf#page=43)、主架向後收入短艙、鼻輪向前、登機梯和扶手。槳葉扭轉、引擎管線、梯級數、檢修罩開角、輪艙機構及槳速為展示近似。檔案修訂號 3 啟用槳盤效果。

### British Aerospace 146-200

- [EASA A.182](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA.A.182_BAe_146_Avro_146RJ_Iss_03_20150115.pdf#page=7) PDF 頁 7、10 載明 28.55 × 26.34 × 8.61 m、輪胎及艙門尺寸。[法國 STAC 轉載 British Aerospace Airport Planning 10/89](https://www.stac.aviation-civile.gouv.fr/sites/default/files/dimension_vol_2b_1993.pdf#page=56) 標示 11.20 m 軸距、4.72 m 輪距、0.413／0.71 m 成對輪距。未取得原廠完整三視圖原件，採用 [HAW Hamburg 圖 6.3](https://reposit.haw-hamburg.de/bitstream/20.500.12738/17733/3/Reverse_engineering_of_passenger_jets.pdf#page=118) 比例、[CC-ACO](https://commons.wikimedia.org/wiki/File:BAe_146-200_Ping%C3%BCino_Rey_CC-ACO.jpg) 側面與 [G-JOTR](https://commons.wikimedia.org/wiki/File:BAe_146_G-JOTR_IMG_8067_(31347110881).jpg) 正面。
- 四具 ALF 502R-5，無反推。機翼卸升板和 [機尾減速板](https://pdfcoffee.com/bae-146-technical-training-manual-mechanical-amp-avionics-course-b1b2-lvl-2amp3-flight-controls-air-brake-ata-27-pdf-free.html) 分兩組展示。左右尾瓣各開 60°，兩端同步反轉，使單支作動筒維持同軸。前輪前收，兩具主輪架向內折入整流罩。輪架連桿、艙門折法、風扇葉數、尾瓣支承與外觀細節為展示近似，並非維修或操作依據。
- 重建這批 18 型使用 Blender 背景模式執行 `tools/build_airframe_batch.py -- --export <ids>`。A220 用 `tools/check_acj220_motion.py -- 100 cs100 cs300`，另 16 型用 `tools/check_classic_motion.py -- 100 <ids>`。以 `tools/check_light_glb.py -- <ids>` 回讀 GLB，`python tools/check_gear_timing.py <ids>` 驗證與網站時序，最後 `node tools/check_takeoff.cjs`。碰撞檢查包含可動件相對固定件及鄰件，允許指定的軸銷和支座等機械接觸，不涵蓋任意控制組合的連續碰撞證明。

### 機腹開口及俯仰配平（v443，本機）

- [BD-500 機型教材](https://www.scribd.com/document/492445630/Airbus-A220-Technical-Training-Manual-General-Familiarization-Bombardier-CSeries-CS300)與上文 Airbus ACP。cs100、cs300、acj220 主輪內收，外側輪面局部可見。輪窩邊、鉸軸罩和支柱罩共用輪廓，前輪艙閉合。安定面連同升降舵樞軸轉動。a318、a319、a320 補上翼根輪艙頂板。
- [EASA 2010-0224](https://ad.easa.europa.eu/ad/2010-0224)涵蓋 A300-600ST 的可調平尾作動器。模型左右端板跟著平尾轉動。[Q400 Flight Controls](https://www.smartcockpit.com/docs/Q400-Flight_Controls.pdf#page=16)的配平作動器作用於俯仰操縱系統，模型用同軸升降舵疊加偏轉表達中立位置變化，保持固定平尾。[英國 AAIB 146/RJ 俯仰控制說明](https://assets.publishing.service.gov.uk/media/5422efa040f0b613460002c7/dft_avsafety_pdf_027207.pdf#page=3)對照 BAe 146 升降舵後緣配平片。站內為機構示意，配平行程、配平片尺寸及整流罩曲面是建模近似，未模擬氣動載荷或飛控律。
- Blender 背景執行 `tools/check_transport_trim.py`，或用 `-- cs100 q400 bae146` 指定機型。測升降舵三個位置的配平全程 21 點及左右後緣位移，以多方向平行射線區分面板縫與較大透空。A220 特有的可見輪面另用 `tools/check_acj220_motion.py` 檢查輪窩外緣及軸罩。正常根部埋入機身與轉軸的安裝接觸按零件名辨識。上述測試不保證任意組合無干涉。

### 30 型獨立俯仰配平（2026-12-26 02:04，臺北）

逐架原廠、實機、機構來源與尺寸對照、重建及驗收方法見 [配平記錄](pitch-trim.md)。An-158 全長已對齊原廠 31.63 m，局部配長依據見[複檢表](detail-inspection.md)。各機體以公尺建模，未將照片估算值當成原廠尺寸。

### v446 近看修訂（2026-12-26 05:12 臺北）

30 型複核、19 型修改、照片與取樣範圍見 [機構複檢表](detail-inspection.md)。An-225 若從頭重建，先執行上方 build_an225.py，再依序用 Blender 背景執行 build_an225_blender.py、add_ground_access.py、fit_spoiler_bays.py（均位於 tools/，參數為 `-- an225`）。已有 v444 配平及開蓋、擾流板槽的 JSON 可從下列步驟開始。

```powershell
python tools/detail_an225.py
python tools/check_an225_model.py
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/build_an225_blender.py -- an225
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_an225_clearance_blender.py -- an225
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_detail_motion.py -- models_src/qa445/verified 100
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_pitch_trim.py
```

detail_an225.py 會辨識已加工的 detailRevision 447，避免重複疊加。若要改細節後重跑，須從加工前的資料重建。機鼻開口與門片共用 skin_partition.py，保留 UV。站內模型更新後以 build_an225_blender.py 同步 .blend 與 GLB 的旋轉和平移。其他模型分別由 build_ga_blender.py、build_belugaxl.py、build_l410ng.py 產生。

### v448 近看複檢（2026-12-26 16:27 臺北）

截至 v450 累計修訂 22 型，另檢查 8 型。前輪角度來源與限制、An-158 長度差及取樣方式見[機構複檢表](detail-inspection.md)。模型的 detailRevision 是加工程序識別碼，與網頁快取版號分開。An-225 重建順序同上，請先從新轉換的機體開始。An-70 與 An-124 共用 rail_socket，GLB、Blender、v2 要同步重建。

```powershell
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export an70 an124 ventus3 as33me c172 c182 c182t c206 c208 c208b sr20 sr22 sr22t da20 da40 kodiak900 rv10 rv14 slingtsi velise
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_detail_motion.py -- models_src/qa447/verified 100
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_an70_motion.py -- 100
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_an124_motion.py -- 100
& 'D:/blender.exe' -b --python-exit-code 1 -P tools/check_engine_access.py -- --detail c172 c182 c182t c206 c208 c208b sr20 sr22 sr22t da20 da40 kodiak900 rv10 rv14 slingtsi velise
```

### Airbus A330-243（a332，改裝編號 48979 後的 A330-200）

- [Airbus A330 Aircraft Characteristics，2025-12，頁 63–64](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf#page=63) 與[客貨艙門圖，頁 117 起](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf#page=117)。以公尺建模，全長 58.82、翼展 60.30，示範高度 17.39，輪距 10.68、軸距 22.18。頭端起算前輪 6.67、主架 28.85、進氣唇 18.08，雙發中心距 18.74。四對客門中心 5.85／14.56／32.77／45.63，右舷前、後及散裝貨艙門 9.53／38.98／42.01。翼尖後端 39.04，保留 ceo 短翼梢。
- 實拍參考有[同型 Air Transat A330-243](https://commons.wikimedia.org/wiki/File:Air_Transat_Airbus_A330-243.jpg)、[Trent 700 短艙](https://commons.wikimedia.org/wiki/File:Trent_700_-_DSC_8123-F-WWCR_-_MSN_1462_%2810513329855%29_%28cropped%29.jpg) 和站內 `assets/reference/a332/` 的機身與輪組。引擎照片另保留 A330-223 的 PW4000 作對照，並以三語註明差異。模型選用 Trent 700，每發四片反推門。翼箱、發動機、輪架沿用本站 A330 系列建構法，機身前後分段調整。舷窗配置、門內飾、貨艙裝卸設備、管線、動作角度與離地輪架姿態依外型示意，未取得原廠內構 CAD 或精確作動時間。
- `check_classic_motion.py` 從量化網格核對門板、進氣唇、翼尖、輪轂軸孔。左右主輪艙收妥時以 10 mm 網格檢查，門面至首個交點深差超過 85 mm 會回報。外側鉸鏈讓位處另依凹槽斷面檢查至半展長 6.804 m，共檢查 510,000 條射線。鉸鏈和支柱蓋板對兩側翼板每 0.1% 取樣一次。每側四支滑軌逐一測試套筒及活動後罩，預定機械接合另行辨識。以下指令在專案根目錄執行。

```sh
blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export a332
blender -b --python-exit-code 1 -P tools/check_classic_motion.py -- 100 a332 a333
blender -b --python-exit-code 1 -P tools/check_light_glb.py -- a332
python tools/check_gear_timing.py a332
python tools/make_thumb.py models/a332.json assets/thumb_a332.png --solid --elevation=4
python -c "from tools.build_silhouettes import silhouette; silhouette('a332')"
python tools/check_model_inventory.py
```

## 舊式展開機型整備（v452）

[24 型逐機規格、實機照片與匯出步驟](legacy452.md) 列出每架採用的構型、尺寸來源和驗收方式。ATR 42 另循 FlightGear 衍生模型流程，保留來源與授權。網頁、Blender、GLB 的起落架時序須同步複驗。

## 24 型第二輪複檢（v453）

[逐架核對表和重跑方式](legacy453.md) · [初掃及複掃接觸明細](legacy453-contacts.csv)。第二輪修改原建模工具並加入 `tools/review_legacy453.py`。有改動需從來源重建 Blender、站內模型和 GLB，不能只更新網頁模型。

## v454 全庫複檢

[逐批處理狀態、來源與重跑方式](fleet454.md)。

## Dreamlifter 與 A321neo v456

### 重建順序

用 Blender 背景模式從專案根目錄執行，兩個機型各自生成站內 v2、可編輯的 Blender 檔和含動畫 GLB。Dreamlifter 須跑完第二步才有地勤開口與反推。A321neo 的站內 ID 是 a321n，兩個可攜檔以 a321neo 命名。

```powershell
& D:/blender.exe -b --python-exit-code 1 -P tools/build_lcf454.py -- dreamlifter
& D:/blender.exe -b --python-exit-code 1 -P tools/add_ground_access.py -- dreamlifter
& D:/blender.exe -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export a321n
& D:/blender.exe -b --python-exit-code 1 -P tools/check_transport456.py -- dreamlifter a321n
& D:/blender.exe -b --python-exit-code 1 -P tools/check_legacy_interfaces.py -- dreamlifter a321n
& D:/blender.exe -b --python-exit-code 1 -P tools/check_ground_access.py -- dreamlifter
& D:/blender.exe -b --python-exit-code 1 -P tools/check_engine_access.py -- dreamlifter a321n --detail
python tools/check_jet454.py dreamlifter a321n
```

### 對照基準與可見細節

- **747-400 LCF** 參考 [波音母型尺寸圖](https://www.boeing.com/content/dam/boeing/boeingdotcom/company/about_bca/startup/pdf/freighters/747-400f.pdf)、[LCF 規格與實機照片](https://www.flugzeuginfo.net/acdata_php/acdata_boeing_747lcf_en.php)、[波音 Everett 照片](https://secure.boeingimages.com/archive/Dreamlifter-Large-Cargo-Freighter-at-the-Everett-Production-Facility-2F3XC5SLTAZ.html)、[艙內實拍](https://trafficnews.jp/photo/121831)、[Triumph 2007 年報第 6 頁](https://www.sec.gov/Archives/edgar/vprr/0706/07069263.pdf#page=6)及圖鑑原有機鼻、輪組與短艙實拍。保留 71.68 m 機長和 21.54 m 全高。站內翼展以 64.4 m 建構，與 64.44 m 的資料相差 4 cm。母型僅用於共通結構，不套用其機鼻貨門與翼尖小翼。
- **LCF 機構** 21 組鎖銷作動器分別有軸套與接座。共用擺尾滑桿，先退銷，再讓尾段、尾翼及配平件繞左側樞軸轉開。關閉時相反。檢查主貨艙的滾輪軌、側牆面板、固定座、管路和下層貨艙的束網。四台 PW4062 各依 [GKN 的 PW4000-94 資料](https://www.gknaerospace.com/media/wcflcnw4/pw4000-94-fan-blade.pdf#page=1)建構 38 片葉片，有獨立風扇、開罩管線、接頭和扣件。兩組機身主輪與兩組翼下主輪有分開的支撐、煞車與管路。左右翼內外襟翼各有三段，滑軌從固定前罩接到隨動後罩。
- **A321neo** 參考 [Airbus 尺寸](https://www.aircraft.airbus.com/en/aircraft/a320-family/a321neo)、[ACF 救援圖](https://www.aircraft.airbus.com/sites/default/files/2025-09/airbus-commercial-aircraft-arfc-a321-acf.pdf)、[Airbus AC 技術圖](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-02/Airbus-techdata-AC_A321_0322%20%282%29.pdf?pubDate=20250731#page=78)、[CFM LEAP](https://www.cfmaeroengines.com/leap)、[航空公司客艙圖例](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/321/202603_A321neo_215.pdf)及圖鑑原有的 A321neo 出口、機窗和發動機照片。長 44.51 m、翼展 35.80 m、高 11.76 m，主輪距 7.59 m、軸距 16.90 m。選用 LEAP-1A、ACF、啟用第三對艙門的配置。每具 LEAP 有 [18 片葉片](https://www.safran-group.com/pressroom/cfm56-reaches-record-production-rate-cfm-delivers-30000th-engine-2016-10-13)。
- **A321neo 機構** 開啟客艙門可見入口、廚房、分隔板、座椅、行李櫃與走道。翼上兩處出口及第三對艙門位置留空。示意客艙 35 排共 210 席，並未複製某家航空公司的實際座位表。前後貨艙與散裝艙有裝載面、固定網、燈和定位件。另補主輪煞車、扭力連桿、支柱管路、滑行燈、引擎內側小翼與開罩附件。保留 A321neo 雙縫襟翼配置。
- **驗收範圍** 站內網格逐通道每 1% 檢查並加入動作轉折點，旋轉件抽樣一週期，另檢查 51 個位置的組合動作。共用軸、鉸接、導軌等預期接合列於 `transport456-contacts.csv`，任何新增或消失的接合都需重查。用 `--report` 取得明細。以 `--geometry` 單獨檢查可見通道、翼根與地板和全收輪時每個輪胎頂點的上下左右遮蔽。另測試滑軌出入口和 GLB 動畫對位。裝配細節、截面輪廓、機匣附件、鎖銷分布及行程時間取展示近似。抽樣不涵蓋全部連續姿態，也不等於工程公差認證。
- **收合與展開分開驗證** Dreamlifter 左右翼各兩片固定上蓋板銜接後樑和襟翼，收合時以兩側共 12 個翼展位置、各 14 條射線查漏光。滑軌行程另從翼下確認固定罩與隨動罩的間隙；滑軌插入罩內屬於導引接合。主貨艙入口從機尾朝前做 9 條視線檢查，A321neo 則沿客艙走道做 4 個高度的檢查。

## v457 重型運輸機複檢｜2026-12-27

- **An-225** 依 [Antonov 機史與尺寸](https://antonov.com/en/history/an-225-mriya?pubDate=20250916) 保留 84 × 88.4 × 18.2 m。[貨運手冊第 5 頁](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=5) 圖面高度 18.1 m，兩者相差 0.1 m。採機史頁的高度。保留雙垂尾及前端進出，補吊車、側壁機件、雨刷、28 個主輪煞車組、六具 D-18T 附件，前輪艙前段各自帶封邊。保留原模型及授權聲明。
- **An-124-100** 以 [Antonov 貨運手冊第 3 頁](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=3)、[UR-82029 實拍](https://www.austrianwings.info/2011/05/fotobericht-an-124-in-linz/) 和本檔前述三視圖為準。保留前後貨橋與 24 輪，補吊車捲筒、滾輪、鋼索、繫留座、扶手、控制箱、引擎接頭與轉向管路。
- **C-5A／B** 沿用 69-0014、86-0024 各自外觀及 TF39。[AMC 機型資料](https://www.amc.af.mil/About-Us/Fact-Sheets/Display/Article/977534/c-5-abc-galaxy-and-c-5m-super-galaxy/)、[TF39 實拍](https://faculty.ucr.edu/~chappell/INW/oldplanes/enginecase.shtml)。**C-5C** 按[太空貨運改裝](https://www.amc.af.mil/News/Article-Display/Article/872526/unique-c-5-completes-major-inspection/) 選擇換發前構型，後艙提高，沒有後段運兵艙。**C-5M** 按[美國空軍規格](https://www.af.mil/About-Us/Fact-Sheets/Display/Article/104492/c-5-abc-galaxy-c-5m-super-galaxy/)和[橫田裝載實拍](https://www.21af.amc.af.mil/News/Article-Display/Article/2820673/yokota-airmen-train-with-the-colossal-c-5m-super-galaxy/) 保留四具 F138／CF6 和五組起落架。四型均有 28 輪，補煞車盤、貨艙照明、繫留、防滑地板、掀鼻支座、門內框、雨刷和引擎罩內部。避開升降舵根部與方向舵、後貨門骨架與固定艙頂的交會區。
- 內襯、吊車、燈具、管路、操作箱、鉸接及行程依可見外形和空間推估。吊車與開關為靜態細節。A／B／M 的上層以 10 排共 60 席局部示意，不能當作實機載客數。C 型艙頂高度與加寬曲面也為示意。參考照片未當作新貼圖散布。

在根目錄用 PowerShell 重建。An-225 從上述 v454 完成版開始。An-124 已整合起落架與 D-18T。四型 Galaxy 的機組入口需在建模後補裝。

```powershell
function Invoke-AirliftBuild($scriptName, $aircraft) {
    & D:/blender.exe -b --factory-startup --python-exit-code 1 -P "tools/$scriptName.py" -- $aircraft
    if ($LASTEXITCODE) { throw "$scriptName $aircraft failed" }
}
python tools/mriya457.py
Invoke-AirliftBuild build_an225_blender an225
Invoke-AirliftBuild check_an225_clearance_blender an225
Invoke-AirliftBuild build_an124 an124
& D:/blender.exe -b --python-exit-code 1 -P tools/check_an124_motion.py -- 144
foreach ($variant in 'c5a','c5b','c5c','c5m') {
    Invoke-AirliftBuild build_c5m_blender $variant
    Invoke-AirliftBuild add_ground_access $variant
    & D:/blender.exe -b "models/blender/$variant.blend" --python-exit-code 1 -P tools/check_c5m_blender.py
    Invoke-AirliftBuild check_ground_access $variant
}
& D:/blender.exe -b --python-exit-code 1 -P tools/check_engine_access.py -- an225 c5m an124 c5a c5b c5c --detail
& D:/blender.exe -b --python-exit-code 1 -P tools/check_airlift457.py -- an225 c5m an124 c5a c5b c5c
```

檢查按每 1% 行程與轉折點取樣，風扇與輪胎另取 25 個位置。六組聯動各 51 個位置，包含襟翼、滑軌、縫翼、擾流板、副翼、收輪、反推、開罩和尾翼配平。每架查九條貨艙通道視線、全收輪胎面頂點四向遮蔽與 GLB 軌道。可加 --portable 或 --geometry 分開檢查。--report 供比較新版本，輸出至 models_src/qa457。以 airlift457-contacts.csv 核對預期機構接合，包含轉軸、套筒、滑軌、固定結構嵌合與門緣。測試無法涵蓋所有連續姿態、同一網格內部的自交或還原工程公差。

## v458 裝載設備與座艙局部精修

在 v457 基礎上保留機體、起落架及原有時間軸。新增的 120 格依序展示控制箱旋鈕、吊車走行、放鉤與復位。C-5 只示範選擇旋鈕，H225 只示範外吊鉤，未裝設不存在的艙內吊車。站內從「可動部位 → 裝載設備」進入近看，管線、護架及其他儀表和按鍵為靜態。

| 機型 | 配置依據及模型處理 |
|---|---|
| An-225、An-124 | [An-225 貨艙實拍與四點吊運說明](https://www.aviationwa.org.au/aircraft-photos-movements/2016-2/antonov-an-225-mriya-visits-perth-and-australia-for-the-first-time-15-17-may-2016/)、[An-124 營運商](https://group.volga-dnepr.com/en/fleet/an-124/)、[原廠裝載方式](https://antonov.com/file/V5hQc2hGrJGRs?inline=1#page=13)。前後各兩鉤，An-225 隨機身俯仰，An-124 保留機鼻作動筒。 |
| An-22、An-70 | [An-22 原廠型錄](https://www.antonov.com/en/file/V5hQc2hGrJGRs#page=7)、[An-70 裝載機構](https://www.globalsecurity.org/military/world/ukraine/an-70.htm)。利用原雙軌，分別依各型截面安排四個吊點。 |
| An-8、An-12 | [喀山聯邦大學航太論文集](https://kpfu.ru/portal/docs/F1444234243/APAAS.1_42_.V21.2016.rus.pdf#page=92)、[An-12 貨運資料](https://procharter.com/aircraft/aircraft-guide/cargo-aircraft-guide/antonov-an-12/)。示意上部吊運路徑，模型各展示一組。 |
| An-26、An-32、An-132 | [聯合國報告圖 18](https://www.securitycouncilreport.org/atf/cf/%7B65BFCF9B-6D27-4E9C-8CD3-CF6E4FF96FF9%7D/s_2014_87.pdf#page=42)、[An-132 原廠型錄頁 5](https://www.antonov.com/en/file/lRX4O5ENZDN1s?inline=1#page=5)。軌道避開中央翼盒。An-132 單軌兩台，保留三型機腹尾門滑車。 |
| An-72、An-74 | [系列機體說明](https://gvgoebel.nekoweb.org/av/avan72.html)。沿既有軌道移動，吊鉤走中央，保留兩側收折的座位。 |
| An-178 | [原廠型錄頁 5](https://antonov.com/en/file/hADqQn7lEwEJs?inline=1#page=5)列出選配兩組吊車，不能推論每架均裝備。 |
| C-5A／B／M、C-5C | [空軍後向座位實拍](https://www.afrc.af.mil/News/Photos/igphoto/2000982061/)、[裝載員操作盤](https://www.amc.af.mil/News/Photos/igphoto/2002245666/)、[太空貨運型](https://www.amc.af.mil/News/Article-Display/Article/872526/unique-c-5-completes-major-inspection/)。A、B、M 按 73 席示意，12 排各 6 席加一單席的位置為展示安排。C 型只收邊前段上層地板，維持後段淨高。 |
| H225 | [Airbus 任務型錄](https://mediaassets.airbus.com/pm_38_379_379546-kkc8jtj990.pdf?fileName=brochure-h225.pdf#page=3)。沿用模型右側搜救配置，只展示停機時的短行程。 |

資料用於辨識設備與配置，無法確定各批次的管線路徑、座椅間距、艙壁斷面、捲筒尺寸或控制盤電路。造型、走行、同步吊鉤與互鎖按本模型展示空間設定，不可用於實機操作。客運配置的 An-28／38 只有軌道，不加穿過座椅的吊鉤。其他機型若未裝設此類設備，不自動套用。

### 重建及檢查

以 5d49bba 的同一份原始 JSON 和 .blend 為輸入。將該版模型放到另一目錄，設定 SKY_EQUIPMENT_BASE 指向包含 models/ 的根目錄。輸出至目前工作樹。若省略環境變數，先以既有建模程序重建未加裝的基底。以 Blender 背景模式執行下列指令。

```powershell
& D:\blender.exe -b --python-exit-code 1 -P tools/fit_airlift_equipment.py -- an225 an124 an22 an70 an72 an74 an26 an32 an132 an12 an178 an8 h225 c5m c5a c5b c5c
& D:\blender.exe -b --python-exit-code 1 -P tools/check_airlift_equipment.py
& D:\blender.exe -b --python-exit-code 1 -P tools/check_airlift457.py -- --geometry an225 an124 c5m c5a c5b c5c
```

行程檢查在 31 個軌道位置檢查索長與鉤組，另加 21 個聯動位置及 15 個相鄰艙門或跪姿樣本。只接受同一組鋼索與捲筒、吊塊的接合。Blender 比對 10 個時間點的新增活動頂點，GLB 核對各通道的位移、旋轉或縮放。另以 tools/check_takeoff.cjs 驗證 Three.js 實際動作，檢查收輪前復位。


## v460 · 裝載操作盤與六型貨機

本次使用 v458 的 16 型操作盤基底及六架原有貨機。每型的外部尺寸與裝備配置沿用各自的來源。參照前節逐型資料及下列公開資料，沒有匯入參考照片的像素、商標或原廠網格。座距、內襯厚度、站位、電氣邏輯、燈具數及操縱刻度為示意，沒有可逐型確證的工廠佈線與校準資料。

| 機型 | 參考與對應處理 |
|---|---|
| An-225、An-124 | [實機裝載走訪](https://www.speakinglogistics.com/taking-a-tour-of-an-antonov/)和上節各型貨艙資料。保留原吊點及行程。兩型各七個分站，分別為四列與三列。主箱黑、綠、紅鍵控制回程、作動、停止。分站綠、白、紅鍵由上往下控制作動、回程、停止。An-225 另有照明列。 |
| An-22、70、26、32、132、8、12、72、74、178 | 保留上節逐機的天車、單軌、鉤組和可用淨空。另對照 [An-22 貨艙](https://commons.wikimedia.org/wiki/File:Antonov_an-22_cargobay.jpg)、[An-132](https://antonov.com/en/aircraft/an-132)與 [An-178](https://antonov.com/en/aircraft/an-178)。共用按鍵邏輯，沒有複製大型機的分站。 |
| C-5A、B、C、M | [美國空軍裝載員訓練設備](https://www.amc.af.mil/News/Photos/igphoto/2002245666/)。兩側操作盤連動 14 個燈區。四枚指針跟隨機鼻、前坡道、左後瓣門與後坡道的鉸鏈。C 型維持特殊貨艙。刻度是位置百分比。 |
| A300-600ST | [實機貨艙](https://commons.wikimedia.org/wiki/File:Cargo_bay_A300-600ST_Beluga.jpg)。依原有四軌與艙內斷面補骨架、運輸架止擋、燈帶與線槽。 |
| A330-743L | [Airbus 說明](https://www.airbus.com/sites/g/files/jlcbta136/files/e71804a5b731355ed435e0740bb0d900_BelugaXL_FF_Media_Presentation.pdf#page=10)、[技術簡報與貨艙照片](https://www.raes-hamburg.de/media/files/Text_2020_01_23_BelugaXL-2.pdf#page=11)。依 XL 原有六軌與較寬斷面另作定位。兩型都將垂尾根部移到艙頂內襯外。 |
| 767-300F | [Boeing 767](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=41)、[Telair 貨物裝載系統及照片](https://telair.com/wp-content/uploads/2020/02/Telair_infosheet_196100_B767.pdf)。前段左側門內有萬向滾珠及動力滾輪。 |
| 777F | [Boeing 777](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/airports/acaps/777_2lr_3er_f.pdf#page=32)、[Lufthansa Cargo 照片](https://www.lufthansa-cargo.com/documents/20184/38783/LCAG_777_en.pdf/2bd0950f-3b7f-45d8-807c-bc6f94f9480f?t=1425509175000#page=5)。左後側門、較高斷面。兩種波音都移除淺背板、限縮門框、清除伸入通道的翼根及輪艙頂面，重建門區與延伸艙段。模型範圍有限，沒有模擬完整配載或貨物移動。 |
| ATR 72-600F | [原廠貨機資料](https://www.atr-aircraft.com/wp-content/uploads/2022/06/ATR_Fiche72-600F-3.pdf#page=2)。既有兩件示範貨物增加獨立綁網與鎖扣，補門檻滾輪及照明。 |
| Cessna 408 | [Textron 貨運型選配滾輪地板](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/skycourier_freighter_product_card.ashx#page=2)。加裝側面繫留、貨櫃止擋、照明與端牆。 |

在上節的 5d49bba 乾淨基底執行同一組 Blender 指令可重建 16 型（H225 救援絞車無此操作盤，本次未變）。六型貨機可用 dfb7074 對應的 models 目錄當基底，將 SKY_EQUIPMENT_BASE 指到它的上層目錄。

```powershell
& D:\blender.exe -b --python-exit-code 1 -P tools/fit_airlift_equipment.py -- beluga belugaxl b763f b77f atr72f c408
& D:\blender.exe -b --python-exit-code 1 -P tools/check_freight_decks.py
node tools/check_takeoff.cjs ../models_src/qa309/node_modules/three/build/three.js
```

最後一行可改給 Three.js r128 CommonJS 檔案的絕對路徑。檢查器分開處理置入基座的燈罩、按鈕與軸心和真正的穿模，另查主貨門 101 個姿態、相鄰通道 17 個姿態以及波音兩型主通道翼根。匯出三種格式都保留同一網格。Blender、GLB 保留時間軸示範，按鍵互動與燈光狀態由網頁執行。

## 經濟艙剖段（v462）

[40 型逐機配置、參考與重建步驟](passenger-cabins.md)。左側第二排的走道座有獨立餐桌鉸鏈，旋轉範圍為 0 至 90 度，保留原機身的動畫長度。Blender 與 GLB 含機械動作，示範螢幕和閱讀燈由網站控制。另有 21 型用椅背置物架代替螢幕。新增時保留原機的機窗站位、車輪、門與翼面幾何，若已存在 `equipmentViews`，先處理鏡頭整合，請勿直接套用工具覆蓋。

### 局部客艙、雙層座席與活動櫃門（v464）

[19 型客艙對照表與重建指引](cabin-decks.md) 收錄單層及雙層的配置來源、可操作項目與限制。這批的 v2 JSON、Blender 與 GLB 採用同一組客艙幾何。重建時指定 1c4cc0f 版本的基底。A321 的 Blender 與 GLB 檔名沿用 a321_gear。

### 25 型商務機雙艙模組（v471）

以 [逐型資料與重建指引](executive-interiors.md) 為準。圖鑑資料 `interior: "executive"` 啟用 `js/executive.js`，由外部檢視器進入，網址 `viewer.html?model=g700&cabin=1` 直接進駕駛艙，6 是客艙。兩個獨立段使用公尺，與外部共用操縱狀態，保留原機身。重建順序為 `tools/executive_interiors.py`、Blender 背景執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`。同步保存 `models/interiors/<id>.json` 和以 `_interior` 結尾的 Blender 及 GLB 檔。每次驗證五段俯仰與滾轉、兩側操縱器和套管、桌板全程、窗框開口、頂板開關、螢幕及機外聯動。不可用早期同名機或展示席數取代真機規格。

### 通航雙艙、商務機複檢（2026-12-27）

- `interior: "light"` 的 30 型駕駛艙和客艙是一個連續艙內展示空間。製作步驟、實機與選配限制見 [逐型資料](light-interiors.md)。以 `python tools/light_interiors.py` 重建，和前批 25 型共用 Blender 驗收與匯出工具。網址 `viewer.html?model=pc12pro&cabin=1` 的視角 6 看客艙，8 看可動出風口。
- 各批先跑 `python tools/check_interior_reuse.py`，再按照片覆核接近的儀表、備用表、動力控制、座位及窗距。須區分同系合理共用和跨型誤用，不能只換色、改滾邊或以網格不同當成驗收證明。發現近似時記錄差異與仍共用的部分。另驗證 101 個位置、雙座俯仰及滾轉、遮擋、窗口、網頁聯動和重讀匯出檔。


### 單走道與支線客機 34 型雙艙（v480）

- `data/<id>.json` 新類別 `interior: airliner`，使用 `viewer.html?model=cs100&interior=1`。1 至 5 為駕駛艙、6 至 11 為客艙。33 型原有的機身剖視 `?cabin=1` 保留，A321neo 直接使用獨立內艙。light 與 executive 仍走 `?cabin=1`。原生 dialog 與全機共用畫布，網址在內艙模式由 executive.js 維護。
- 開始前讀 `models/blender/airliner-interiors.md` 和 `deck-airbus.md`、`deck-boeing.md`、`deck-regional.md`、`deck-classic.md`。以 `python tools/airliner_interiors.py <id>` 組裝指定駕駛艙、客艙，Blender 背景執行 `tools/export_executive_interiors.py`、`tools/check_executive_interiors.py` 並在 `--` 後指定機型。與外部模型分檔，網頁動態儀表不烘進 GLB。
- 椅列及側壁沿 Z 軸重複的網格用 repeatZ，網站採 InstancedMesh，Blender 共用底層網格。碰撞、重用檢查均需展開各站。每扇舷窗需同時檢查視線中心暢通與兩側內襯朝向艙內，窗邊鏡頭要避開頭枕。翻斗與掀蓋的行李櫃使用不同支點，行李必須跟對機構。每次檢查 `python tools/check_interior_reuse.py`，另核對高度相近的跨型座椅、窗位、頂板和儀表，排數、顏色或塗裝變化不能單獨證明結構差異。

### 22 型廣體客機雙艙（v482）

- 先讀 [廣體雙艙逐型對照](widebody-interiors.md) 及其中連結的四組駕駛艙、上層和特殊艙段紀錄。客艙採節段展示，真機或樣艙、試飛站與不同營運商選裝各自標明。C929、C939 仍保留概念模型。獨立雙艙現為 111／210 型，原有外部模型內的座椅與 A350-900 專用駕駛艙不重算。
- 重建用 `python tools/widebody_interiors.py <id>`，接著以 Blender 背景模式執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`，在 `--` 後傳入相同機型。側窗實際開孔、雙走道及所有座椅站位必須檢查。787 調光玻璃僅在網站改變透光度，DC-10 有額外十二支表針。可攜動畫遇到跨度超過半圈的樞軸須補途中關鍵格。
- 入口 `viewer.html?model=a380&interior=1`。廣體的 1–11 鏡位與單走道一致，第 12 位起從 `extraLabels` 依序取得三語標題。保持既有 `cabin` 連結及獨立 A350-900 舊座艙。修改共用基底後比對單走道回歸。以 `python tools/check_interior_reuse.py` 分查主板、中央台、整艙、單排座位與中央櫃。排數、配色或機身加長不能單獨當成結構差異。

### 27 型直升機雙艙（v485）

- [直升機內裝索引](rotor-interiors.md) 連到六份逐型資料。圖鑑外部 210／210，獨立雙艙模組 138／210。兩座機保留雙座和置物區，醫療、搜救、勤務、海上運輸、商務與試展示配置分開標示。席次含駕駛，不能用最大載客量推算座椅排數。
- `python tools/rotor_interiors.py <id>` 建立公尺制艙內模型。`data/<id>.json` 用 `interior: "rotor"`，以 `viewer.html?model=h145&interior=1` 進入。各型依 `labels` 和 `views` 配對，後段可有額外飛控或艙門鏡位。旋翼轉速、總距、腳蹬與已綁定的門沿用外模通道。週期變距桿兩軸只在艙內使用，勿誤接外部水平安定面。
- 驗收用 Blender 背景執行 `tools/check_executive_interiors.py`、`tools/export_executive_interiors.py`，在 `--` 後附機型。斜鉸鏈用單一軸角，雙軸桿另按駕駛艙 X 軸疊加俯仰。用 `node tools/check_rotor_interiors.cjs <Three.js r128 CommonJS 路徑>` 比對網頁變換，用 `python tools/check_interior_reuse.py` 檢查整艙、儀表台、中央台與原點移到鉸鏈後的操縱桿。安全帶跨越椅背時逐段調整帶面方向，窗框各角參數與門的開孔、行程要分開檢查。

### 32 型商務、通航與滑翔機內裝（v487）

- `data/<id>.json` 的 `interior: "ga"` 啟用逐型鏡位，`viewer.html?model=pc24&interior=2` 開啟 PC-24 全景。第六鏡為客艙、貨艙、座椅或後座。完整索引、參考照片、配置及重建方式見 [雙艙文件](ga-interiors.md)。本機獨立內裝共 170／210，未接這套入口的 40 型中包含舊式內部幾何及兩型概念示意。
- `tools/ga_interiors.py` 依組別呼叫六支 `ga_*.py`。使用外模通道、實際正負範圍與門名。無動力滑翔機不顯示動力。串列雙座分開判斷副螢幕，`js/ga-instruments.js` 只以靜止展示配合目前操縱量，網頁才有動態儀表。維護時先檢查是哪個次型及哪一套選配，不能以載客上限決定展示座數。
- 變更要同步重建內裝 JSON、Blender 和 GLB，跑 `check_executive_interiors.py`、`check_interior_reuse.py` 和 `check_rotor_interiors.cjs`（同時涵蓋 rotor 與 ga）。除駕駛艙、客艙完整幾何外，須把操縱件移回局部支點比較。保留同系硬體要註明依據，檢查前後座、側板的凹截面封端、門框、活動手柄與座墊間隙。

### 40 型歷史客機、貨機、安托諾夫與概念內裝（v491）

- 全庫 210 型都有機內入口。這批 40 型包含 38 型實機或原型配置、C929 的 2018 珠海 CR929 實尺寸展艙，以及 C939 的分區線框。後兩者不能標為量產實機。An-71 任務艙缺可信內部照片，An-74 展示跨次型配置，C-5C 有同系航電推估。逐型限制、照片和規格見 [40 型對照表](archive-interiors.md) 及八份來源文件。
- `data/<id>.json` 的 `interior: "archive"` 指向 `tools/archive_interiors.py` 及八支 `arc_*.py`。第六鏡位進客艙、任務區或展廊。操縱盤、推力、艙門和裝卸設備依外模通道連動，協和號俯仰沿用 elevons。An-178 吊鉤平移、索身伸縮，An-148／158 餐桌與 C-5A／B／M 第十九鏡位設備由內裝獨立驅動。C939 只開放剖面操作。
- 變更需同步更新站內 JSON、Blender 及 GLB。使用 `check_executive_interiors.py` 的 101 點檢查、`check_interior_reuse.py` 的去色幾何比較和 `check_rotor_interiors.cjs` 的外模通道與儀表驗證。抽查不同站位，避免機械件和儀表開關誤連，近緣機型保留有依據的相同硬體。網頁動態儀表不隨 GLB 匯出。

### 機內第二輪複檢（v494）
[210 型操作、逐型來源、共用和驗收索引](interior-review.md) 包含各組展示限制、直接拖曳、輸出回讀及從預設鏡位重投影的測試命令。A350 獨立展示的互動在網頁端處理。

### 機內推力台（v496）

[操作、範圍及逐型取材](thrust-controls.md) 包含 177 型機內推力操作和 123 型反推／反槳。A350-900 獨立 GLB 亦含兩支活動反推柄。

## ATR 42、CRJ100／200、Dash 8 早期型與前批舷窗（v512）

本批以實機公開資料和實拍圖建立展示用模型。各型另有三語資料、實拍來源與影像授權，見 `data/<id>.json` 和 [實機照片署名](../../assets/reference/ATTRIBUTION.md)。機體來源及原有授權沿用各自的上游紀錄。

| 構型 | 參考 | 主要辨識及建模範圍 |
|---|---|---|
| 42-200、-300、-320 | [EASA 型別證書](https://www.easa.europa.eu/en/downloads/7358/en)、[ATR -300](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-300.pdf)、[-320](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-320.pdf) | 四葉 14SF、傳統 EFIS。-200 與 -300 機體相同，按核准重量區分，-200 外觀採 -300 圖片明示參照。 |
| 42-400、-500、-600 | 同一 EASA 證書、[ATR -500](https://www.atr-aircraft.com/wp-content/uploads/2020/07/42-500.pdf)、[-600](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_42-600.pdf) | 六葉 568F。-400 用 PW121A，-500 用 PW127E，-600 取 PW127M 及五面顯示器構型。-600 為改進型商業名稱。 |
| CRJ100／200 | [Bombardier APM，第 2 章](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATT1ES4H.pdf/CRJ200APMR8.pdf#page=25) | 短機身、每側一個翼上出口、固定前緣、六面顯示器。兩型共用同一基本機體，採 CF34-3A1 及 -3B1。 |
| DHC-8-102／202／311 | [CAA 證書](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3941)、機場規劃手冊 [100](https://dehavillandportal.com/assets/public-documents/D8100-APM.pdf)、[200](https://dehavillandportal.com/assets/public-documents/D8200-APM.pdf)、[300](https://dehavillandportal.com/assets/public-documents/D8300-APM.pdf) | 兩種機身長度，依構型設定翼展、軸距、槳盤、逃生窗及起落架。四葉槳，主架收入短艙。採用原廠文件所列代表尺寸，文件版本的地面高度及尺寸進位有差異。 |

### 重建與複查

1. ATR 42 用既有 FlightGear 衍生機體（GPL-3.0）。用 Python 以二進位保存 `subprocess.check_output(['git','show','fbaaced:models/atr42.json'])` 至工作目錄的 `atr42base.json`。執行 `python tools/build_atr_family.py <工作目錄>/atr42base.json` 後再逐架以 Blender 執行 `tools/build_an225_blender.py -- <id>`。不可把已完成舷窗或座艙的成品當成來源再加工，也避免用舊 `build_atr42.py` 覆蓋新版 -500。
2. 背景 Blender 逐架執行 `tools/build_dash8.py`、`tools/build_widebody_c909.py`（CRJ、777）、`tools/build_airbus_quad.py`（A340）或 `tools/build_e175_blender.py`（E195），以 `-- <id>` 傳入。CRJ 先保存當次輸出至 `beforeFit` 後用 `tools/fit_flight_clearances.py` 處理前架淨空。將三種輸出按原路徑放入基底目錄，設定 `SKY_EQUIPMENT_BASE`，再以 `tools/fit_airlift_equipment.py` 補艙段。駕駛艙與獨立客艙執行 `python tools/airliner_interiors.py <ids...>`，再用 Blender 執行 `tools/export_executive_interiors.py -- <ids...>`。
3. 網頁姿態由 `tools/flight_poses.cjs` 取得。依序執行 `scan_flight_motion.py`、`sync_flight_motion.py`、`check_regional_windows.py`、`check_passenger_cabins.py`、`check_engine_access.py` 與艙內視線和匯出檢查。用 `make_thumb.py <src> <dst> --depth --elevation=-6` 輸出本批渦槳機縮圖，噴射機使用 10 度。新增型號時重建剪影與盤點。
4. 本批重核 A340-200／500、777-200ER／200LR／300ER、E195、CRJ1000。玻璃與密封圈使用完整的圓角輪廓。舷窗測試從一般客艙玻璃的頂點及三角面中心向外尋找壓力殼遮擋，不涵蓋所有觀察角度、貼圖反光或艙門小窗。機身內嵌與獨立客艙均取代表性座段。引擎內部、儀表邏輯、輪艙門展開角和鉸鏈外罩依公開外觀近似，實際營運座數、封窗及改裝可能不同。

## ATR 42 曲面修正與英國四發區域客機（v514）

### 既有 11 型

- 六款 ATR 42 保留已核對的 FlightGear 衍生機鼻、尾端、機翼接合截面和操縱機構。舊機身在舷窗附近有原窗槽，後登機門附近還有內外兩份蒙皮。直接再覆一層玻璃或平面門板會讓兩套幾何互相遮蔽。現在改用連續截面重建中段，門扇、門框與內襯共用橫截面，保留實際開口。翼根保留左右翼型接線，重建上拱和向下收尾的曲面，將收尾深度限在蒙皮附近。樓梯六階、鎖扣與密封條按比例近似。
- CRJ100／200 的短機身輪艙上緣曾切進後段側壁，現只調整短型的開口高度。三款早期 Dash 8 的主輪艙端部補入封板，保留實際輪組開口。沿用 v512 重建順序。
- Blender 背景執行 `tools/check_atr_barrel.py`，檢查重建中段和翼根相鄰面法線、門扇相對模型截面的閉合誤差（0.25 mm 門檻僅供網格一致性檢查），逐門 0–100% 每 1% 檢查一次。另執行 `tools/check_passenger_cabins.py`、`tools/check_regional_windows.py`，並從 [原來的左後視角](http://localhost:8000/viewer.html?model=atr422&cam=-2.55,1.48,5.4,0) 核對側光。前輪減震筒與配合件在轉向時仍有接合接觸。

### 新增 BAe 146-100、146-300、Avro RJ70、RJ85、RJ100

按 [英國 CAA UK.TC.A.00134](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811) 第 2、3 節及 [EASA.A.182](https://www.easa.europa.eu/en/downloads/7266/en) 核對尺寸、引擎選項、重量與出口。原廠規格表轉載見 [Bradford 表 12](https://knowledge.lancashire.ac.uk/id/eprint/52981/1/PhD%20Thesis_Tracy%20Bradford%20Submission%20September%202023.pdf#page=94)，軸距及客艙長依該表三種機身分開。長度及高度的進位採 CAA。重量採基本構型，不混用各改裝單項上限。首飛年份見 [Airliners Now 機種沿革](https://airlinersnow.com/British-Aerospace-BAe-146/BAe-146.htm)，代碼見 [機型代碼表](https://arg-intl.com/resources/iata-icao-aircraft-type-codes/)。舊有 `bae146` 保持原模型與網址，圖鑑明確列為 146-200（B462／142）。

| 次型 | 機長／機高／軸距（m） | 比對實拍及構型 |
|---|---|---|
| b461 | 26.19／8.61／10.09 | Dan-Air 146-100，短型，ALF502R-5，傳統儀表 |
| b463 | 31.00／8.59／12.52 | Meridiana 機身及 Eurowings 機尾減速板，模型選配 HCM40301A 左右翼下 Type III 出口 |
| rj70 | 26.19／8.61／10.09 | Air Baltic 短機身，LF507-1F，上下排列的電子飛行儀表 |
| rj85 | 28.55／8.61／11.20 | CityJet 中型，中央四列發動機讀數與雙控制顯示元件 |
| rj100 | 31.00／8.59／12.52 | Swiss 長機身、Mahan 駕駛艙，無 RJ115 的翼下緊急出口 |

五型均為自行建立的比例模型。主翼、引擎與主輪沿同一站位移動，機尾使用另一偏移量。翼展 26.34 m。保留四具轉子、維修罩、雙片機尾減速板、起落架連桿及輪艙門時序，無反推。BAe 傳統儀表參考 [挪威事故調查報告中的 146-200 座艙](https://nsia.no/Aviation/Aviation/Published-reports/2012-04-eng?attach=1&pid=SHT-Report-ReportFile)。RJ 採兩側各兩面顯示、中央引擎儀表、四支聯動推力桿。實拍來源與授權見 [照片清單](../../assets/reference/ATTRIBUTION.md)。照片使用網頁取景，不改寫原檔。BAe 的 RJ70 照片是後繼世代對比，RJ85 使用同系列座艙參考。實拍機可能採其他選配。座椅 2+3 為示範段，窗距、配色、艙內電氣、管路、維修扣與鉸鏈位置依公開資料近似。

重建順序（從專案根目錄執行，每型分開，保留未裝設內裝的中間檔）：

1. Blender 背景執行 `tools/build_bae146.py -- <id>`，將輸出的 `models/<id>.json` 與 `models/blender/<id>.blend` 依相同相對路徑另存於暫存目錄。把 `SKY_EQUIPMENT_BASE` 指向該目錄，背景執行 `tools/fit_airlift_equipment.py -- <id>`。
2. `python tools/airliner_interiors.py <id>`，Blender 背景執行 `tools/export_executive_interiors.py -- <id>`。使用 `node tools/flight_poses.cjs <Three r128 CJS> <qa>/poses <id>` 取得網頁實際矩陣。Blender 執行 `tools/scan_flight_motion.py -- <qa> <id>` 和 `tools/sync_flight_motion.py -- <qa> <id>`。檢視接觸紀錄時，原始未套鉸鏈的姿態會把折門放在放下的輪胎上，實際檢查要從套用網頁曲線後的 0% 開始。
3. 依 v512 檢查舷窗、頭頂櫃、餐桌、引擎罩、駕駛艙拖曳與可攜檔。用 `tools/make_thumb.py` 的深度模式輸出縮圖，更新剪影、機型總表與庫存。

### Boeing 707 與 727 民用系列 · v515

- 依 [707 原廠規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf)、[727 原廠規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf)、[707 翼型辨識](https://airlinercafe.com/aviation-articles/ultimate-boeing-707-guide-84957/)、[727 構型辨識](https://www.aircraftrecognitionguide.com/boeing-727) 與 [各型實拍表](arc-classic.md#v515-各型對照) 建立。原網頁代號 b707 明確指向 -320B，原 b727 為 -200。
- 707 共七型，短機身、早期洲際、後期渦扇的代表翼展為 39.88、43.41、44.42 m。-120／-220 以同系列短機身放樣，-220 外觀用 44.22 m 近似手冊比較表 44.20 m。機高約 12.8 m，未逐架還原接地載重、早期小尾翼或加裝時間。JT3C、JT4A、JT3D 及 Conway 的進排氣與翼下吊架依配置分開。起飛輪架的 9° 為展示用估計。
- 727 六型分 40.59、46.68 m，軸距 16.23、19.28 m。前後機身加長段分開處理。中央進氣道有橢圓／圓形口，機尾登機梯與三段後緣襟翼可動。-320C、-100C、-100QC、-200F 有獨立貨門與真開口，門板與舷窗依鉸鏈一起抬起。展示行程並非機務放行值。
- 重建時用 Blender 背景模式執行 `tools/build_b707.py -- <id>` 或 `tools/build_b727.py -- <id>`。立即將乾淨的 `models/<id>.json` 與 `models/blender/<id>.blend` 按同名相對路徑備份到工作目錄，設定 `SKY_EQUIPMENT_BASE` 指向其中包含 models 的目錄。再由 Blender 執行 `tools/fit_airlift_equipment.py -- <id>`，避免重複疊加內裝。執行 `python tools/archive_interiors.py <id>`，用 Blender 跑 `tools/export_executive_interiors.py -- <id>`。
- 使用 `node tools/flight_poses.cjs <Three r128 CJS> <qa>/poses <id>`，接著用 Blender 執行 `tools/scan_flight_motion.py -- <qa> <id>` 及 `tools/sync_flight_motion.py -- <qa> <id>`。按 ID 分別跑 `check_classic_motion.py -- 60 <id>`、`check_boeing_skin.py`、`check_engine_access.py`、`check_interior_exports.py`、`check_interior_sightlines.py` 與客機的 `check_passenger_cabins.py`。起飛程式和 `check_takeoff.cjs` 內須同步登記有輪架鉸鏈的型號。
- 圖片授權和來源見 [ATTRIBUTION.md](../../assets/reference/ATTRIBUTION.md)。站內保留原圖，以視窗框選對應部位。圖片不作三維貼圖，匯出檔不含網頁的動態儀表或操作介面。

### Boeing 707／727 第二輪精修 · v517

- 各型站位與推定範圍見 [近看重點](arc-classic.md#v517機體對位與近看重點)。沿用 v515 流程。機鼻十片窗、壓力殼、飾線、艙門、引擎罩和翼上走道檢查以匯出的 v2 為準。新增機身飾線時保持固定／活動段分離，禁止在整個艙門上覆蓋固定貼片。
- Blender 背景模式執行 `tools/check_boeing_skin.py`（無參數查 13 型），`tools/check_classic_motion.py -- 100 <id>`（逐型）。`flight_poses.cjs` 另取貨門、輪架、反推、翼面交錯動作，更新姿態檔後重新執行掃描和動畫匯出。檢查第一幀已開的輪艙門位置。基準接觸包含軸套、導軌、反推支架等，需比對接觸部件，不能僅由接觸對數判定有無穿模。
- `fit_airlift_equipment.py` 完成並同步 GLB 後，對 12 型客機執行 `check_passenger_cabins.py`，全貨機單獨檢查艙框與外皮。座艙視線檢查需等內裝與外觀成品都已匯出再執行拖曳測試。

### DC-9 Series 10、20、30、40、50（v519）

本次取 dc91、dc92、dc9、dc94、dc95。逐型尺寸、網址、照片、機內配置與資料限制見 [arc-classic.md](arc-classic.md#dc-9-五系列--v519)。原廠依據為 [DC-9 Airplane Characteristics for Airport Planning](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf#page=13)。全機網格用機長 12 的站內尺度，Blender 來源以公尺建模。機身採對合放樣，門框、活動門、窗列分段上色。翼面保留逃生標線及檢修接縫。引擎有可動風扇、罩蓋、機匣和反推。外形、液壓管路、窗位、輪架及鉸鏈角度為展示近似。

1. 在專案根目錄逐型執行 `D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/build_dc9_family.py -- <id>`。下列 Blender 指令都沿用同樣的背景啟動參數。
2. 把初次輸出的 `models/<id>.json` 和 `models/blender/<id>.blend` 按原目錄結構保存在獨立的工作目錄。將 `SKY_EQUIPMENT_BASE` 指向該目錄的絕對路徑，裡面第一層是 models。執行 `tools/fit_airlift_equipment.py -- <id>`。修改展示段後從這份未裝艙的底稿重做，以免重疊。
3. 以 `python tools/archive_interiors.py <id>` 產生獨立艙內，再以 Blender 執行 `tools/export_executive_interiors.py -- <id>`。全機展示段和獨立模型需對照排數、座距和行李架。工具設定分別在 cabin_decks.py 和 arc_classic.py。
4. 以 `node tools/flight_poses.cjs <Three r128 CJS> <qa>/poses <id>` 收集站內矩陣。Blender 依序執行 `tools/scan_flight_motion.py -- <qa> <id>`、`tools/sync_flight_motion.py -- <qa> <id>`。先確認接觸的是滑軌、支座或套筒等接合件。同步後再驗證輸出。
5. 每架執行 `tools/check_classic_motion.py -- 100 <id>`、`tools/check_boeing_skin.py -- <id>`、`tools/check_engine_access.py -- <id>`、`tools/check_passenger_cabins.py -- <id>`、`tools/check_interior_exports.py -- <id>`。以 `tools/check_interior_sightlines.py -- <id>` 輸出的紀錄交給 `node tools/check_cockpit_drag.cjs <Three r128 CJS> <log>`。縮圖用 make_thumb.main 的 elevation=10、depth=True，剪影用 build_silhouettes.silhouette(id)。核對 data/silhouettes.json，執行 check_model_inventory.py。
6. 全機確認前後貨艙門、登機梯、起落架與輪艙門、翼根及襟翼滑軌。-15 不裝縫翼；-21 同機長但增加縫翼；-51 有機鼻導流片、擋水板及傾斜安裝的反推門。模型不模擬實際液壓或氣動負荷。

### MD-81、MD-82、MD-83、MD-87、MD-88、MD-90-30（v521）

依上一節步驟 1 至 5，逐型使用 `md81 md80 md83 md87 md88 md90`。模型與資料索引保留 MD-82 的 md80 名稱。參見[逐型參考與限制](arc-classic.md#md-80-與-md-90--v521)。機體與獨立內裝都需重新匯出，保留各自的 Blender 及 GLB。

- 動作測試同時檢查雙側襟翼與整流罩、縫翼和翼根、起落架和輪井、艙門、反推與風扇罩、升降舵與方向舵。MD-87 額外檢查後貨艙門與腹部銜接，MD-90 檢查內側罩板與短吊架。檢查翼根上方和側方的射線與窗列。
- 拖曳驗證包含手輪、推力、反推、TO/GA、配平及艙內餐桌。動作掃描須另判讀初始接觸，各型的固定接合包括縫翼導軌、平尾配平軸、前輪減震筒、反推手柄座和 TO/GA 接點。

#### v522 第二輪驗收

- 以上六型以 `tools/check_classic_motion.py -- 120 <id>` 提高抽樣密度。先核對主翼末段與翼尖接合、翼下蓋板、主輪固定座、天線及鼻罩，特別注意前輪艙門、反推與尾舵的掃掠範圍。控制滑軌與整流罩的檢查仍要獨立通過。
- 完成所有站內模型後執行 `python tools/check_md_family.py`。主機與獨立客艙共用 `tools/cabin_decks.py` 的 MD_MIXED 座椅站位。MD-87 和 MD-90 的備用姿態儀用圓形顯示。MD-90 的下方引擎表以站內即時畫面覆蓋實體底盤，Blender／GLB 保留無供電的造型，CMD、EGT 的顯示邏輯在 `js/ga-instruments.js`。
- 核對家族入口時執行 `python tools/sync_variants.py --check`。MD-82 的 ID 沿用 md80。

## 747 Classic v523

適用 b741、b742、b743、b74s。請從根目錄執行。下列 Blender 腳本均使用背景模式 `blender -b --factory-startup --python-exit-code 1 -P tools/<腳本> -- <參數>`。站內模型使用機長 12 單位，原始外型以公尺建模。選型和限制見 [構型表](arc-classic.md#747-classic-v523)。

1. 每個 ID 各執行一次 `build_classic747.py -- <id>`。於初次產生的機體上執行 `fit_airlift_equipment.py -- <id>`，嵌入上下層客艙剖段並清除壓縮後零面積三角形。環境變數 SKY_EQUIPMENT_BASE 留空，或指定只含本次第一步原始 models/ 的快照根目錄。重做時務必從第一步開始，勿重複裝入客艙。
2. 用一般 Python 執行 `python tools/archive_interiors.py b741 b742 b743 b74s`，再以 Blender 執行 `export_executive_interiors.py -- <id>`。確認每型主檔與 _interior 檔均已產生。
3. 使用 `node tools/flight_poses.cjs <Three r128 CJS> <qa>/poses b741 b742 b743 b74s`。接續以 Blender 執行 `scan_flight_motion.py -- <qa> <id>`、`sync_flight_motion.py -- <qa> <id>`。同步會重讀 Blender 和 GLB 並驗證旋轉。逐項檢查 <qa>/scan 內既有接合件和運動新增接觸。
4. 在 Blender 執行 `check_classic747.py -- b741 b742 b743 b74s`、`check_classic_motion.py -- 100 <id>`、`check_engine_access.py`、`check_passenger_cabins.py`、`check_interior_exports.py` 與 `check_interior_sightlines.py`。最後四支均可在 -- 之後傳入四個 ID，視線記錄交給 `node tools/check_cockpit_drag.cjs <Three r128 CJS> <視線記錄>`。全庫另跑 `check_takeoff.cjs` 與 `check_flight_motion.cjs`。
5. 依既有流程用 `make_thumb.py` 的 --depth、--elevation=10 參數建立縮圖，更新 `build_silhouettes.py` 的剪影輸出、圖鑑盤點及機型家族。

### 747 Classic 第二輪 v524

- 四型選配與依據見 [747 Classic 逐型精修](arc-classic.md#四型逐架精修-v524)。沿用上方的重建順序。修改 `tools/arc_jumbo.py` 的座椅或沙發時，需同時重建 `tools/passenger_cabins.py` 安裝的外觀內嵌區段與獨立內裝。不可在已裝好座椅的模型上重複安裝。
- `check_classic747.py` 需一次傳入四型，以驗證座椅幾何差異、上層排列、通道寬度、延長上層內襯、尾翼分段、風扇及全部輸出三角面。旋轉、滑移及安裝接點另用上方的動作檢查與姿態掃描驗證。

## DC-10-10 與 DC-10-40（v525）

構型、照片、座位數與示意限制見 [DC-10 雙型對照](arc-classic.md#dc-10-10--dc-10-40--v525)。保留原來的 dc10。以下從專案根目錄執行，BL 指 Blender 背景模式 `blender -b --factory-startup --python-exit-code 1 -P`。兩個 ID 各跑一次。

1. 以 `BL tools/build_dc10_md11.py -- ID` 產生裸機。把裸機 `models/ID.json` 和 `models/blender/ID.blend` 依原相對路徑複製到新的暫存目錄，讓 `SKY_EQUIPMENT_BASE` 指向該目錄。不要拿已經有座椅的成品作為第二次輸入。
2. 執行 `BL tools/fit_airlift_equipment.py -- ID` 嵌入座椅及行李櫃並匯出外部 GLB。獨立內裝另跑 `python tools/widebody_interiors.py ID` 和 `BL tools/export_executive_interiors.py -- ID`。
3. 執行 `node tools/flight_poses.cjs THREE_JS QA/poses dc1010 dc1040`。THREE_JS 按 tools 目錄解析，QA 為驗證目錄。接著執行 `BL tools/sync_flight_motion.py -- QA dc1010 dc1040` 校正可攜檔，及 `BL tools/scan_flight_motion.py -- QA dc1010 dc1040` 檢查接觸。
4. 以 `BL tools/check_classic_motion.py -- 100 dc1010 dc1040` 抽查起落架、翼面、尾舵、反推與開口。另逐項執行 `BL tools/檔名.py -- dc1010 dc1040`，檔名為 check_boeing_skin、check_engine_access、check_passenger_cabins、check_executive_interiors、check_interior_exports、check_interior_sightlines。
5. `python tools/check_dc10_series.py` 檢查解碼後三角面、門上腰線、風扇、中央輪、機內外座椅、三語及參考圖。幾何集合比較只能辨識原樣複製，不能替代實拍、尺寸與視覺查核。機體改動後更新縮圖、剪影、盤點並執行全庫動作測試。

### DC-10 第二輪驗收 v526

- 保留上述流程。再執行 `BL tools/check_dc10_series.py`，在 Blender 中才會對四片方向舵與固定垂尾做 401 個位置的交叉檢查。手動檢視時分別看兩型的方向舵偏轉、內外升降舵和配平、三具發動機、客貨門、機腹、工程師席、頭枕及窗框。動作抽樣不能證明任意控制組合都無干涉。
- 共用檢查以公尺長度還原網格尺寸，忽略名稱、顏色與位置，以量化頂點、索引和毫米尺度的外框分組。相同機件多次出現只算一次。此數值辨識原樣複用，不能量化所有輪廓的相似程度。來源和示意限制見 [雙型第二輪](arc-classic.md#dc-10-第二輪-v526)。

## Piper PA-28 · v528

[Warrior II、Dakota、Arrow III 的來源、構型、驗收及重建](piper-classics.md)

## Cessna CitationJet · v530–532

[CJ1、CJ2、CJ3、CJ4 的構型、資料來源、外部及內裝重建與驗收](citation-classics.md)

## Citation X、X+ 與 C909 客改貨（本機 v533–536）

本機圖鑑 268 型，含 266 型機體和兩個概念示意，均有 3D。Model 750 的早期無小翼版和加長版分列 c750、c750p。ARJ21-700 P2F 與 C909 客改貨共用 c909f 一個條目，獨立於客機。來源、構型差異、重建和驗收指令見 [三型製作紀錄](c750-c909f.md)。檢查最終量化網格的面積、全長、接地與動態干涉，保留既有型號的輸出精度。主貨艙入口用 `viewer.html?model=c909f&interior=8`，須核對門板、控制按鈕和機外狀態。

## v556 民用機型 A、B、C 三組

[逐型來源、選型與已知限制](../../docs/civil556.md)涵蓋 30 架。站內每架各有一份外觀及內裝，在 Blender 與 GLB 各自匯出 `<id>` 與 `<id>_interior`。視角、即時指示、拖曳與狀態傳遞由網頁負責，移植 GLB 時需自行綁定互動。保留各原始基底與自製幾何的來源及授權，實機照片只作觀察。

### 重建與核對順序

1. 從 `tools/catalog556.py` 的 IDS 取本批清單。依來源使用 `tools/civil556_{airbus,boeing,rotor,special,sport,uac,utility}.py` 的相應產生器。每組規格在同名 JSON。基底取站內現有模型，需保留其版本。執行 `python tools/detail556.py` 整理配平、操縱件間隙、輪胎、支架與儀表材質。
2. 另執行 `python tools/contact556_boeing.py --apply` 校正 737 及 Airbus 的整流罩與互鎖，`python tools/contact556_rotor.py` 校正 Superjet、Tu-214、Il-96 和 Big Twin。以 Blender 背景模式執行 `tools/contact556_sport.py -- --apply` 校正輕型機。先保留原始姿態以供接觸對照，修正後重新採樣。
3. 設定工作區為 `models_src/civil556`，準備對應站內版本的 Three.js。更新 `python tools/catalog556.py --fleet`。用 `node tools/flight_poses.cjs <three.js> <工作區>/poses <id> --transport-sweep` 產生矩陣。以下 Blender 腳本皆用 `blender -b --factory-startup --python-exit-code 1 -P tools/<腳本> -- <參數>`。
4. `scan_flight_motion.py` 接受工作區與機型 ID，`check_interior_sightlines.py` 接受機型 ID。要以實際變換量檢驗，包括維修開罩互鎖及螺旋槳收折。將視線檢查日誌交給 `check_cockpit_drag.cjs`，另跑 `check_flight_motion.cjs` 與 `check_takeoff.cjs`。抽樣只檢查可達的示範姿態。
5. `export_civil556.py` 接受工作區的 poses 目錄與機型 ID，`export_executive_interiors.py` 接受機型 ID。MD 520N 另在最後以 `sync_cyclic550.py -- md520n` 同步五片主旋翼的變距動畫。
6. 以 `make_thumb.py models/<id>.json assets/thumb_<id>.png --depth --elevation=13`、`build_silhouettes.py --only <ids>`、`check_model_inventory.py` 更新圖資及盤點，執行 `sync_variants.py --check`、`verify_civil556.py --report`。每次改動幾何或樞紐後，重算相關姿態與匯出。預覽機庫及中間報表保留在本機工作區。

### 後期 JT8D 與其他反推斗支點

- 737-100、737-200 示範後期改裝的尾管反推斗。依 [FAA 的 737-275 說明與照片](https://www.faa.gov/lessons_learned/transport_airplane/accidents/C-FPWC)及 [737 Technical Guide](https://studylib.net/doc/27119724/the-boeing-737-technical-guide-) 設計，兩側支架承載前後連桿，斗面向後移動並轉向。上斗朝內、下斗朝外，兩側裝配角鏡像。早期出廠配置不同。連桿半徑、收合間隙、動作時間和翼下滑軌位置為展示用近似值。
- 以 `civil556_boeing.py`、`detail556.py`、`contact556_boeing.py` 產生兩架後，按上節重算矩陣與三種輸出。執行 `node tools/check_jt8d_target.cjs <three.js>` 比較網頁與 GLB，並以 Blender 背景執行 `tools/check_jt8d_clearance.py -- models_src/civil556/poses`。每側將反推及內側襟翼各 101 個位置交叉比對，含活動後罩和滑軌。另以完整機體掃描檢查固定前罩、噴口和支架。
- 協和號與 Falcon 2000LXS、900LX、6X、8X、10X 重建後可執行 `blender -b --factory-startup --python-exit-code 1 -P tools/fit_bucket_bearings.py -- --apply`。省略 `--apply` 只試算。協和號的上下斗共軸，Falcon 依各機原有軸銷和固定樑定位。參考 [Heritage Concorde](https://www.heritageconcorde.com/variable-exhaust-nozzles)、[Falcon 900 實機](https://commons.wikimedia.org/wiki/File:Falcon_900_thrust_reverser_system.jpg)及 [Safran 的 Falcon 短艙資料](https://www.safran-group.com/products-services/falcon-f7xf8x-nacelles-and-duct)。僅補可見支承結構，未重建完整作動筒或液壓系統。

## v557 反推機構

[11 型照片、原廠規格與示意範圍](../../docs/reverse557.md)。外部模型的增量建模使用 `tools/refine_reversers557.py` 與 `tools/cascade557.py`。基底為 8aa40039 的機外 JSON、Blender、GLB，各自以檔名存入 `models_src/reverse557/original/`（同一層，不含子目錄）。第一次在 v556 上執行會自動留底。已更新的 v557 模型不可再疊一次。若從新工作目錄重建，先從該提交另外取得這三種基底，勿覆蓋現有模型。在 v539 貨機等舊腳本重建後，須重新套用對應機構並核對資料頁的發動機欄位。

在專案根目錄執行，可將 $ids 縮小到單一機型。Blender 須完整輸出每架的 READY，然後再複製模型與核對。以本機 Three.js r128 的實際路徑替代 $three。

```powershell
$ids = 'a318 a332 a333 a332p2f a333p2f belugaxl a338 a339 an148 an158 an178'.Split(' ')
$work = 'models_src/reverse557'
$three = (Resolve-Path 'models_src/qa309/node_modules/three/build/three.js').Path
$bl = 'D:/blender.exe'
& $bl -b -t 3 --factory-startup --python-exit-code 1 -P tools/refine_reversers557.py -- --export $ids
if ($LASTEXITCODE) { throw 'Export failed' }
foreach ($k in $ids) {
    Copy-Item -LiteralPath "$work/$k.json" -Destination "models/$k.json"
    Copy-Item -LiteralPath "$work/glb/$k.glb" -Destination "models/glb/$k.glb"
    Copy-Item -LiteralPath "$work/blender/$k.blend" -Destination "models/blender/$k.blend"
}
$env:REVERSE557_POSES = $work
node tools/check_reversers557.cjs $three $ids
if ($LASTEXITCODE) { throw 'Animation mismatch' }
& $bl -b -t 2 --factory-startup --python-exit-code 1 -P tools/refine_reversers557.py -- --clearance $ids
node tools/check_flight_motion.cjs $three $ids
node tools/check_takeoff.cjs $three $ids
```

- 先按每 1% 檢查反推活動網格彼此及固定短艙，排除作動筒與本身叉耳接合。另按每 5% 交叉檢查反推與固定翼、襟翼、縫翼、檢修罩。只有反推與鄰件的篩檢，不涵蓋所有部件任意組合。
- 滑套式使用 `linearTravel` 分離平移和非線性轉角，`tether` 的 `fixedEnd` 追蹤內涵道固定點。翻門式在原 GLB 讀取首格時間並按鉸鏈設計角換算，避免從第 2 格才開始或把未到止點的取樣強制放大。
- 外形有變的 a333p2f、a338、a339 用 `python tools/make_thumb.py models/<id>.json assets/thumb_<id>.png --depth --elevation=13` 及 `python tools/build_silhouettes.py --only a333p2f a338 a339` 重建縮圖和剪影。

## v558 反推內構

見 [A330neo 與 An-178 逐機來源與示意範圍](../../docs/reverse558.md)。以下三架以這套流程取代 v557 單獨輸出。重建仍取自 8aa40039。請使用專案根目錄與 Blender 5.2，將 $three 設成可用的 Three.js r128。若已備妥相同的原檔，跳過擷取階段。

```powershell
$work = 'models_src/reverse558'
$ids = 'a338','a339','an178'
$bl = 'D:/blender.exe'
$three = (Resolve-Path 'models_src/qa309/node_modules/three/build/three.js').Path
New-Item -ItemType Directory -Force "$work/original" | Out-Null
foreach ($k in $ids) {
    foreach ($src in "models/$k.json","models/blender/$k.blend","models/glb/$k.glb") {
        $out = Join-Path "$work/original" (Split-Path $src -Leaf)
        if (!(Test-Path -LiteralPath $out)) {
            python -c "import pathlib,subprocess,sys; pathlib.Path(sys.argv[1]).write_bytes(subprocess.check_output(['git','cat-file','blob',sys.argv[2]]))" "$out" "8aa40039:$src"
            if ($LASTEXITCODE) { throw "Missing v556 $src" }
        }
    }
}
& $bl -b -t 3 --factory-startup --python-exit-code 1 -P tools/refine_reversers557.py -- --v558 --export $ids
if ($LASTEXITCODE) { throw 'Build failed' }
# Confirm READY for each aircraft before replacing site assets.
foreach ($k in $ids) {
    foreach ($file in "$k.json","glb/$k.glb","blender/$k.blend") {
        Copy-Item -LiteralPath "$work/$file" -Destination "models/$file"
    }
}
& $bl -b -t 2 --factory-startup --python-exit-code 1 -P tools/check_nacelle558.py -- $ids
if ($LASTEXITCODE) { throw 'Mesh or parent mismatch' }
$env:REVERSE557_POSES = $work
node tools/check_reversers557.cjs $three $ids
if ($LASTEXITCODE) { throw 'Animation mismatch' }
& $bl -b -t 2 --factory-startup --python-exit-code 1 -P tools/refine_reversers557.py -- --v558 --clearance $ids
if ($LASTEXITCODE) { throw 'Contact with adjacent structure' }
node tools/check_flight_motion.cjs $three $ids
node tools/check_takeoff.cjs $three $ids
```

`reverseDetail: 557` 保留既有關節協定，`nacelleDetail: 558` 標記這三型的補件。固定支座與活動件應分屬不同父節點。An-178 固定件須跟隨機體裝卸姿態。彎折葉片與薄壁固定梁的端面使用剖面三角化，避免從凹多邊形首點扇形封面造成虛假相交。

## v559

[逐型資料和限制](../../docs/reverse559.md) · [全部機型](../../docs/reverse559.csv)

重建須使用 `d78b0d63` 的原始三檔。使用乾淨的舊版工作樹並帶入本版 tools 和 docs，或在本版工作樹預先把原檔放到 `models_src/reverse559/original/`（只放檔名，不含子目錄）。第一次執行匯出會補存缺少的底檔。不要把已改的 v559 網格當成底檔。A321 的 Blender 和 GLB 使用 a321_gear，三架 neo 使用 a319neo、a320neo、a321neo。

下例在專案根目錄執行。先存放在 `models_src/reverse559/`。加上 `--install` 才會用檢查通過的輸出替換來源仍一致的專案檔；已有額外修改時停止。每型測試及安裝獨立，前一型成功後不會因下一型失敗而回復。僅 `--quick` 時測 11 點，正式驗收必須以 101 點重跑。

```powershell
$ids = @("f70", "a320p2f", "b738")
# 全批可改為以下清單
# $ids = (Import-Csv docs/reverse559.csv | Where-Object { $_.'三格式核對網格' }).id
$three = (Resolve-Path 'models_src/qa309/node_modules/three/build/three.js').Path
$env:REVERSE559_POSES = "models_src/reverse559"
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/reverse559.py -- --export --install $ids
node tools/check_reverse559.cjs $three $ids
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/reverse559.py -- --clearance $ids
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_reverse559.py -- $ids
node tools/check_thrust.cjs $ids
node tools/check_flight_motion.cjs $three
node tools/check_takeoff.cjs $three
```

三檔位於 `models/`、`models/blender/`、`models/glb/`。站內動作位置以 Three.js 測試產生。上列 Three.js 是本機相依套件的完整路徑，換環境時應指定可用的相容版本。保留既有非反推動畫，對 An-124／225 保留裝卸根節點、滑套與塗裝，另比對新增門片。教學示範保留原本的反推時間軸，未模擬各型液壓時序或 FADEC。

## v560 EMB-203 手動油門與可攜動畫

[Embraer CIP 203/019 Rev.05 圖 9-1 及零件表](https://www.embraer.com/media/0k1c45mc/cip_203-2016_rev_05.pdf#page=229) 的控制箱、三支桿與拉索，以及第 13 章銘牌（PDF 308、311 頁）。[2018 年實機照片](https://aviationstore101.com.br/aeronave/aviao-agricola-embraer-ipanema-emb-203-ano-2018-3-100-h-t/) 的[左側控制台近照](https://aviationstore101.com.br/wp-content/uploads/2024/09/Embraer-Ipanema-EMB-203-2018-21.jpg)用於辨識顏色、順序及輪廓，照片未散布。實機黃桿設定螺旋槳轉速，網站沿用槳距示意。紅桿為後拉行程，未實作熄火／混合比計算。手柄尺寸、弧度、臂長、拉索與軸孔為近似值。百分比及響應速度為展示參數。

```powershell
$three=(Resolve-Path 'models_src/qa309/node_modules/three/build/three.js').Path
$poses='models_src/emb560/poses'
python tools/ipanema560.py
node tools/flight_poses.cjs $three $poses emb203 --transport-sweep
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/export_civil556.py -- $poses emb203
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/export_executive_interiors.py -- emb203 --poses $poses
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_ipanema560.py -- $poses
node tools/check_thrust.cjs
node tools/check_flight_motion.cjs $three emb203
node tools/check_takeoff.cjs $three emb203
```

機外和內裝分檔。匯出共用 181 格、每秒 30 格，採用網站手動動力控制器建立示範曲線。第 109 格螺旋槳停轉，第 136 格開始開蓋。每個桿 101 點，與其餘兩桿交叉測試，並對照 21 個升降舵配平輪位置和固定件。此檢查不涵蓋所有連續姿態。

## v561–562 反推門與反槳行程

完整命令及限制見 [重建與驗收](../../docs/reverse561.md)，機型清單見 [逐型表](../../docs/reverse561.csv)。以 `59c57136` 的原始三格式及目前工具重建。噴射反推用 `reverse561.py`、`verify_reverse561.py`，螺旋槳用 `beta562.py`、`check_beta562.py`。前者按既有門片座標繫結補件並保留既有動畫，後者需連同新增反槳父軸一併保留。兩組先輸出至 `models_src/reverse561`，通過檢查才由 `--install` 寫回三種資產。若只要瀏覽已安裝的機體，直接啟動網站即可。

### v563–564 之 717、727 與反推動畫校時

七型由 tools/jet563.py 在 c2c9113c 模型上重建，tools/check_jet563.py 檢查 101 個網站姿態、軸向通視及 301 格雙格式動畫。BR715 用兩組獨立剛體表示每支作動筒的缸體及活塞。另有 124 型外部 Blender 修正反推與螺距動畫慢一格，GLB 沿用原始時序。完整重建方法、取樣範圍與來源見 [尾置引擎與校時](../../docs/jet563.md) 和 [逐型紀錄](../../docs/frames564.csv)。
