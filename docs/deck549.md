# 27 型內裝及 P.180 推力控制 · v549

[本機逐型預覽](http://localhost:8000/models_src/deck549/index.html#p180) · [逐型控制與相同幾何對象](deck549.csv) · [原始批次範圍](fleet-review-547.md)

## 操作與範圍

- 第三批 15 型窄體機和第四批 12 型支線機、公務機。切換機型後選「直接前往視角」，由腳蹬、主儀表、起落架或配平特寫檢查。握住部件拖曳，按「返回全機」可在同一頁檢查機外狀態。重新載入、改機型會重設狀態。
- 27 型各有四具腳蹬、起落架手柄與俯仰配平控制。A320 家族和 737 雙側配平輪同動，737 及本批其他駕駛盤機型另有隨盤運動的配平開關。NG 保留 OFF 刻線，收放用連續行程，沒有獨立模擬解除液壓。綠燈和橙色過渡燈表達展示的放下與移動狀態，各型真機燈組及告警邏輯有差異。
- P.180 左組黑桿調動力，上方有反槳提片，右組紅白桿連動槳距。兩邊發動機共用動力和槳距命令，未模擬單發故障或燃油切斷。以 [Piaggio AMM 第 76 章](https://intaerotechamt.com/PIAGGIO/AMM/CHAPTER%2076%20-%20ENGINE%20CONTROLS%20.pdf#page=19) 對照動力機構。由 MAX 選反槳，先退慢車，再進入反槳行程。重飛按鈕是指引。顯示的百分比為模型動畫使用的相對轉速。
- 採 [EASA.A.059 第 6.2 節](https://www.easa.europa.eu/sites/default/files/dfu/EASA.A.059_Issue_19.pdf#page=18) 的 EVO 構型。朝前看左順右逆，每側五葉。30 吋站位標稱地面最小 14°、反槳 −8°、順槳 87.6°。視窗顯示已套用的槳角。地面展示不計算真機飛行時的定速調速器。原廠直徑範圍為 2.184 至 2.197 m，模型上界 2.19502 m。葉截面及後掠外形為近似。
- 原廠機場規劃手冊用於確認型別、外形和配置，飛控依適用的飛行文件與實拍補足。部分文件是系列手冊、節錄、主管機關資料或第三方代管。少數次型只查到同系座艙，依表列明。機艙為展示段，座數、檢查卡與內裝選配不代表所有營運人的配置。未取得各機原廠工程圖，操控件行程與安裝位置按參考資料近似。保留無控制通道的面板按鍵、備用表和固定設備。照片僅作比對，不隨模型散布。

## 逐型索引

| 本機檢查 | 規格、手冊或系統依據 | 實機或系列對照 | 檢查重點 |
|---|---|---|---|
| [P.180 Avanti EVO](http://localhost:8000/models_src/deck549/index.html#p180) | [EASA第6.2節](https://www.easa.europa.eu/sites/default/files/dfu/EASA.A.059_Issue_19.pdf#page=18)、[原廠尺寸](https://www.piaggioaerospace.it/yep-content/media/P180-AvantiEVO-brochure.pdf#page=1) | [EVO 3009](https://www.orionfly.it/vis_modello_pdf.php?id=99#page=5) | 地面槳角、順槳、反槳互斥，雙側旋向相反，三主屏和橢圓窗。 |
| [Citation Ascend](http://localhost:8000/models_src/deck549/index.html#ascend) | [原廠規格卡](https://cessna.txtav.com/-/media/cessna/files/product-cards/citation/citation_ascend_product_card.pdf#page=2)、[原廠型錄](https://txtav.com/-/media/cessna/files/brochures/citation/txtav_cessna_ascend_brochure.pdf#page=6) | [原廠相簿](https://media.txtav.com/assets/231202/) | G5000三主屏、觸控單元，採1.52公尺平地板版，檢查反推全行程。 |
| [Citation XLS Gen2](http://localhost:8000/models_src/deck549/index.html#citationxls) | [原廠實機規格](https://txtav.com/en/preowned/used-2024-citation-xls-gen2-5606355)、[560XL系列操縱](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Cessna_Citation_Excel-Flight_Controls.pdf#page=1) | [N504WG](https://flyalliance.com/wp-content/uploads/2024/11/Spec-Sheet-N504WG-1.pdf#page=12) | 四主屏，三枚備用儀表獨立成列，確認輪形握柄淨空。 |
| [CRJ100](http://localhost:8000/models_src/deck549/index.html#crj100) | [系列FCOM](https://pdfcoffee.com/crj-100-200-fcom-vol-1-5-pdf-free.html)、[CL-600-2B19](https://www.easa.europa.eu/en/downloads/111175/en#page=9) | [OD-TAL](https://commons.wikimedia.org/wiki/File%3AOD-TAL_Canadair_CRJ.100LR_Flight_Deck_%287608261422%29.jpg) | 六屏與高位中央雙屏，左座卡夾，確認腳蹬避開立柱。 |
| [CRJ200](http://localhost:8000/models_src/deck549/index.html#crj200) | [系列FCOM](https://pdfcoffee.com/crj-100-200-fcom-vol-1-5-pdf-free.html)、[機身及儀表](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Bombardier_CRJ_200-Airplane_General.pdf#page=43) | [CRJ200](https://commons.wikimedia.org/wiki/File%3ABombardier_CRJ200_-_cockpit.jpg) | 雙座檢查卡與原有Pro Line 4，手柄不覆蓋備用表。 |
| [ERJ135](http://localhost:8000/models_src/deck549/index.html#erj135) | [原廠APM](https://www.embraer.com/media/2q1d040a/erj-emb-145_apm_140.pdf#page=18)、[起落架摘要](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LANDING_GEAR_and_BRAKES_1.pdf#page=2) | [135BJ同系列](https://commons.wikimedia.org/wiki/File%3AEmbraer_135BJ_flight_deck.jpg) | 五屏與中央EICAS，備用錶左置，客艙保留1＋2配置。 |
| [ERJ140](http://localhost:8000/models_src/deck549/index.html#erj140) | [原廠44席](https://www.embraer.com/media-center?detail=31765&mediatype=NEWS)、[飛控摘要](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/FLIGHT_CONTROLS_E1.pdf#page=7) | [N827AE](https://www.jetphotos.com/photo/6448079) | 雙側航電、中央單屏、備用儀表，核對44席型客艙展示段。 |
| [ERJ145](http://localhost:8000/models_src/deck549/index.html#erj145) | [原廠APM](https://www.embraercommercialaviation.com/download/51/apm/3588/apm_erj_145.pdf#page=17)、[起落架摘要](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LANDING_GEAR_and_BRAKES_1.pdf#page=2) | [145LR](https://cla.aero/wp-content/uploads/2017/01/ERJ-145-LR-ANAC-Solenta-Spec-Sheet-30Jan2017.pdf#page=2) | 三枚備用錶與告警面板，抬高窗側視角避開座椅。 |
| [C909](http://localhost:8000/models_src/deck549/index.html#c909) | [原廠ACAP](https://www.comac.cc/fujian/acap.pdf#page=1)、[民航局資料](https://aeg.caac.gov.cn/aeg/site/projectFileById/57e601730aea4c4a9995571aa2712afb#page=7) | [B-3322](https://www.jetphotos.com/photo/11184276) | 四側屏與中央顯示器，修正推力桿後方三支拉柄和底座。 |
| [C909客改貨](http://localhost:8000/models_src/deck549/index.html#c909f) | [主貨門尺寸](https://www.comac.cc/fujian/acap.pdf#page=106)、[原廠救援文件](https://www.comac.cc/fujian/arj21rsoi.pdf#page=64) | [商飛交付照片](https://m.comac.cc/cp/202310/30/t20231030_7371924.shtml) | 駕駛艙沿用客型，核對主貨門、地板和貨櫃，貨艙以CCF資料為準。 |
| [Fokker 70](http://localhost:8000/models_src/deck549/index.html#f70) | [型別資料](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA.A.037_Fokker_F28_Iss_08.pdf#page=1)、[AOM附錄](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/loss_of_all_braking_pressure_fokker_70_report.pdf#page=41) | [F70座艙](https://legacy.gscdn.nl/archives/images/foldertjealtea.pdf#page=9) | AFCAS、上下多功能顯示器、方形主屏和2＋3展示段。 |
| [Fokker 100](http://localhost:8000/models_src/deck549/index.html#f100) | [AOM附錄](https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/loss_of_all_braking_pressure_fokker_70_report.pdf#page=41)、[配平資料](https://ad.easa.europa.eu/blob/easa_ad_2006_0195_NL2006010.pdf/AD_NL-2006-010_1#page=1) | [F100座艙](https://commons.wikimedia.org/wiki/File%3AFokker_100_Cockpit.JPG) | 操縱盤卡夾、上下多功能顯示器、兩側EFIS與長客艙展示段。 |
| [A319](http://localhost:8000/models_src/deck549/index.html#a319) | [A319原廠AC](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A319_20250715.pdf#page=202)、[配平輪](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/documents/archives/incorrect-pitch-trim-setting-at-takeoff.pdf#page=4) | [A319-112](https://commons.wikimedia.org/wiki/File%3AA319-112_flight_deck.jpg) | 早期機型儀表板、左腳蹬、中控台配平輪與手柄。 |
| [A320](http://localhost:8000/models_src/deck549/index.html#a320) | [A320原廠AC](https://aircraft.airbus.com/sites/g/files/jlcbta126/files/2024-06/AC_A320_0624.pdf#page=94)、[配平輪](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/documents/archives/incorrect-pitch-trim-setting-at-takeoff.pdf#page=4) | [A320-211](https://commons.wikimedia.org/wiki/File%3ACockpit_of_Airbus_A320-211_Air_France_%28F-GFKH%29.jpg) | 分立式備用表與左右輪槽，實際拖曳收輪後返回全機檢查。 |
| [A321](http://localhost:8000/models_src/deck549/index.html#a321) | [A321原廠AC](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2024-06/AC_A321_0624.pdf#page=35)、[配平輪](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/documents/archives/incorrect-pitch-trim-setting-at-takeoff.pdf#page=4) | [A321客機](https://commons.wikimedia.org/wiki/File%3ACockpit_of_Airbus_A321_of_Thomas_Cook_Airlines.jpg) | 雙側腳蹬行程、起落架手柄與襟翼手柄鄰近空間。 |
| [A319neo](http://localhost:8000/models_src/deck549/index.html#a319n) | [A319原廠AC](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-07/AC_A319_20250715.pdf#page=202)、[系列資料](https://www.airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a320-family) | [ACJ319neo同系列](https://globaljet.aero/sites/default/files/2024-05/Airbus%20ACJ319%20Neo_sn10897.pdf#page=19) | 駕駛台參考同系公務型，保留窄體客艙與雙側配平。 |
| [A320neo](http://localhost:8000/models_src/deck549/index.html#a320n) | [A320原廠AC](https://aircraft.airbus.com/sites/g/files/jlcbta126/files/2024-06/AC_A320_0624.pdf#page=94)、[配平輪](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/documents/archives/incorrect-pitch-trim-setting-at-takeoff.pdf#page=4) | [A320neo](https://commons.wikimedia.org/wiki/File%3ACockpitA320Neo.jpg) | 整合備用儀表、側面設備和配平輪白色位置標記。 |
| [A321neo](http://localhost:8000/models_src/deck549/index.html#a321n) | [A321原廠AC](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2024-06/AC_A321_0624.pdf#page=35)、[系列資料](https://www.airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a320-family) | [N2017J](https://www.jetphotos.com/photo/9602110) | 手柄與指示、雙輪旋向、左右腳蹬和扶手間距。 |
| [A321XLR](http://localhost:8000/models_src/deck549/index.html#a321xlr) | [A321原廠AC](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2024-06/AC_A321_0624.pdf#page=35)、[系列資料](https://www.airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a320-family) | [Qantas機隊](https://50skyshades.com/pdf/news/airlines/qantas-a321xlr-fleet-takes-to-the-skies-with-first-commercial-flights?action=download#page=3) | 座艙共用neo控制架構，核對長程版展示段和通道。 |
| [737-600](http://localhost:8000/models_src/deck549/index.html#b736) | [原廠NG手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=2)、[系列QRH](https://public.kuperkorner.net/airplane_stockpile/B737/B737%20QRH.pdf#page=336) | [737-600座艙](https://www.flickr.com/photos/datguybrent/32979277744/) | 短身NG，手柄行程標記、雙配平輪及駕駛盤配平。 |
| [737-700](http://localhost:8000/models_src/deck549/index.html#b737) | [原廠NG手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=2)、[系列QRH](https://public.kuperkorner.net/airplane_stockpile/B737/B737%20QRH.pdf#page=336) | [737-700](https://commons.wikimedia.org/wiki/File%3ACockpit-737-700-by-RalfR.jpg) | 六屏配置及副駕駛腳蹬，手柄與輪槽分離。 |
| [737-800](http://localhost:8000/models_src/deck549/index.html#b738) | [原廠NG手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=2)、[800型QRH](https://allafricanairways.com/wp-content/uploads/2023/07/737-800-Quick-Reference-Handbook-QRH-1.pdf#page=234) | [KLM 737-800](https://commons.wikimedia.org/wiki/File%3ABoeing737cockpit.JPG) | 檢查配平輪、兩軸操縱盤與隨盤轉動的雙片配平鍵。 |
| [737-900](http://localhost:8000/models_src/deck549/index.html#b739) | [原廠NG手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=2)、[系列QRH](https://public.kuperkorner.net/airplane_stockpile/B737/B737%20QRH.pdf#page=336) | [737系列照片](https://commons.wikimedia.org/wiki/File%3ABoeing_737_cockpit_during_flight.jpg) | 長身NG，共用系列機械配置，保留機型的客艙展示段。 |
| [737 MAX 7](http://localhost:8000/models_src/deck549/index.html#b37m) | [原廠MAX手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf?pubDate=20261122#page=25)、[首飛記錄](https://boeing.mediaroom.com/2018-03-16-Boeing-737-MAX-7-Completes-Successful-First-Flight) | [MAX系列照片](https://commons.wikimedia.org/wiki/File%3A737_MAX_cockpit.jpg) | 四大屏，中央手柄及無NG中間定位標記的面板。 |
| [737 MAX 8](http://localhost:8000/models_src/deck549/index.html#b38m) | [原廠MAX手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf?pubDate=20261122#page=25)、[機師對照](https://www.flightradar24.com/blog/aviation-explainer-series/737-max-vs-737-ng-a-pilots-perspective/) | [XA-MAG](https://www.jetphotos.com/photo/8899205) | 與NG對照顯示器、雙配平輪和中央手柄位置。 |
| [737 MAX 9](http://localhost:8000/models_src/deck549/index.html#b39m) | [原廠MAX手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf?pubDate=20261122#page=25)、[機師對照](https://www.flightradar24.com/blog/aviation-explainer-series/737-max-vs-737-ng-a-pilots-perspective/) | [N37513](https://www.jetphotos.com/photo/9804124) | 手柄位於中央顯示器間隙，雙側腳蹬與配平輪同步。 |
| [737 MAX 10](http://localhost:8000/models_src/deck549/index.html#b3xm) | [原廠MAX手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737MAX_RevK.pdf?pubDate=20261122#page=25)、[機師對照](https://www.flightradar24.com/blog/aviation-explainer-series/737-max-vs-737-ng-a-pilots-perspective/) | [MAX 10照片](https://www.gettyimages.co.uk/detail/news-photo/the-cockpit-of-a-boeing-737-max-10-airliner-the-news-photo/1242031141) | 長機身客艙展示段、四面大屏與中央起落架控制。 |

## 第二輪

- 第一輪以 11 點行程找出踏板與底板、配平輪與中央台的干涉，重做支點和輪槽。第二輪分離不同家族的飛行儀表與中央台，取消疊在原螢幕前的 ERJ 及 Ascend 面板。修正 ERJ145 窗邊鏡位、XLS 手柄碰備用錶、Ascend 反推碰旋鈕，為 P.180 增加有槽的四桿基座。客貨衍生型改以名稱尋找主貨門和艙件，避免增設鉸鏈後依固定索引取錯。
- 先不計顏色比較幾何。本批駕駛艙、客貨艙及整套內裝均未與 291 型中的另一型完全同形。部分同系列仍共用儀表或中央台，完整艙不同也可能只差檢查卡等小件。跨系列按 1 公分頂點格比較，最高儀表和動力組相似率為 XLS 與 P.180 的 76.9%，兩者仍沿用部分駕駛艙骨架、座椅和側台。三款公務機的客艙由完全相同降為任兩架至多 38.1%。這些比值用於發現重複件，不能評定實機還原度。
- 全部 27 型以 101 點檢查指定活動件與相關姿態組合，未再報干涉。P.180 額外檢查旋轉包絡，取 201 個槳角樣本，以弧長補足樣本間隙，用三角面裁切後的包圍範圍求下限。相對固定機身、機翼、垂尾和平尾的模型間隙下界左 6.30 mm、右 5.81 mm。未涵蓋所有可能的多軸組合或材料變形。
- 531 個內裝目標的射線、拖曳極值、回中、第二指取消與位姿測試通過，包含 54 組雙軸操作、31 個轉向手輪。CSV 的數量依內裝檔，機外連動欄另合併執行時裝入的方向舵配平，燈光、窗簾等室內項目獨立。全庫通過推力測試 570 項、飛控檢查 11,770 項、起飛 291 型與 191 套反推或反槳檢查。內建網頁實測 P.180 動力至反槳及順槳、A320 駕駛艙拉起手柄後回機外為 100% 收輪。
- Blender 與 GLB 保存分件、手柄和燈號動畫及方向舵配平，座艙 LCD 為靜態參照，互動指令與即時顯示在網站執行。回讀 27 組內裝的網格、視角、鉸鏈、首末及最大姿態、兩組燈號、GLB 動畫與配平節點。P.180 機外保留原動畫並加入 10 個反槳樞軸，共 59 個動畫目標。

## 重建及檢查

用專案 Python 和 Blender 背景模式。PowerShell 的 $three 指向 Three.js r128 CommonJS，$bl 為 Blender 執行檔，$work 為本機工作資料夾。逐次執行。勿讓兩個程序同時匯出同一機型。

```powershell
$a='p180 ascend citationxls crj100 crj200 erj135 erj140 erj145 c909 c909f f70 f100 a319 a320 a321 a319n a320n a321n a321xlr b736 b737 b738 b739 b37m b38m b39m b3xm'.Split(' ')
python tools/avanti549.py
python tools/check_avanti549.py
& $bl -b --python-exit-code 1 -P tools/export_avanti549.py -- "$work/stage"
# 確認驗證成功後，以 stage 中的 blender/p180.blend 與 glb/p180.glb 更新對應成品。
python tools/airliner_interiors.py @($a[3,4,8]+$a[12..26])
python tools/c909f_interior.py
python tools/executive_interiors.py citationxls
python tools/interior539.py p180 ascend erj135 erj140 erj145 f70 f100
python tools/check_interior_reuse.py @a
& $bl -b --python-exit-code 1 -P tools/check_executive_interiors.py -- @a
& $bl -b --python-exit-code 1 -P tools/check_interior_sightlines.py -- @a *> "$work/sight.log"
node tools/check_cockpit_drag.cjs $three "$work/sight.log"
node tools/yaw_poses.cjs $three "$work/poses" @a
& $bl -b --python-exit-code 1 -P tools/export_executive_interiors.py -- --poses "$work/poses" @a
& $bl -b --python-exit-code 1 -P tools/check_interior_exports.py -- @a
node tools/check_thrust.cjs
node tools/check_takeoff.cjs $three
node tools/check_flight_motion.cjs $three
```
