# v454 飛行器動作與細節複核

以 f88ffdb 為基準。全庫 210 型，v453 的 24 型已另列。此處的 186 型包含原先只驗過部分機構的機型和 2 款概念示意。全機取樣檢查是圖鑑展示品質檢查，不能作工程用途。所謂一組接觸指兩個機構的特定網格名稱組合有相交三角形，包含鉸接、嵌合與封口。紀錄的首末姿態不表示其間連續接觸。輪轂、軸承、密封圈、翼根與外殼接合不能以總數直接判定穿模。

## 初掃與複驗

先以原模型執行 `python tools/check_fleet454.py --workers 4`。每個通道每 1% 一次，帶符號時雙向取樣，旋轉通道以 23 等分檢查。另抽樣動作表轉折、輪艙門頭尾 4% 及部分相鄰通道組合。取樣數按受影響零件組計。以 SHA-256 辨識模型版本。首輪 1,570,104 次，10,351 組接觸。53 型原始匯出缺少部分名稱，執行 `blender -b -t 1 -P tools/map_fleet_meshes.py --` 對應源檔後，再以 `python tools/check_fleet454.py --stage named <對應的舊機型...>` 重新辨識接觸對，共 12,689 組。工作紀錄位於 models_src/qa454。更換檔案後只使用 `--stage after <機型...>`。

重建本輪通用飛機、Citation 與直升機時，以背景 Blender 執行 `blender -b -t 2 --python-exit-code 1 -P tools/build_airframe_batch.py -- --export <id...>`，再跑對應的幾何和時序檢查。以已發布的 JSON 為準核對，不保證抽樣間的任意姿態、所有獨立滑桿組合、封閉體內的包含關係或隱藏內部構造。

## AW139（heli）長鼻型

舊通用直升機只分兩軸。新模型採 [Leonardo 三視圖](https://www.leonardo.com/documents/15646808/28062863/AW139_tre%2Bviste%2Bpulito.pdf/695c85ba-0f75-b0f2-43ea-3fc05a0ba9e8?t=1695717014431)、[EASA 型別證明](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA_R006_LH_AW139_Issue25.pdf#page=4)、[EASA 操作評估](https://www.easa.europa.eu/sites/default/files/dfu/AB%20139%20JOEB%20FINAL%20REPORT%20Rev%204-%2015_10_2012%20AWTAx.pdf#page=11) 與 [NSW 救護航空訓練手冊](https://sydneyhems.com/wp-content/uploads/2016/01/aw139-asnsw-training-notes-rev4-12-06-15.pdf#page=42)。採證書長鼻機身 13.73 m，含旋翼 16.66 m、高 4.98 m、水平尾翼展 4.22 m、輪軸距 4.34 m。5 葉主旋翼直徑 13.80 m、前傾 5°，4 葉尾旋翼直徑 2.70 m。標稱 296.4／1435.7 rpm，動畫為慢速檢視。

長鼻、風擋、機身、旋翼支柱與發動機艙採獨立站位，沿用同廠旋翼與起落架機構元件。兩具 PT6C-67C、油路、罩板、機組兩席、客艙三排共 12 席、滑門、行李艙、雙鼻輪與單主輪。浮筒末端縮至支點前。色彩、座椅、輪距、機罩行程與管路為展示擬合。`blender -b -P tools/check_h125.py -- 100 --site heli --source` 對照 18,772 點和 8,082 次掃描，30 組接觸在旋翼軸、槳根、軸承、連桿與輪軸等接合處。

## 16 型通用飛機

參考原型和規格見 [建模紀錄](README.md) 及 [配平與轉向複查](detail-inspection.md)。依各自輪徑建立轉動煞車盤，分開固定油管、卡鉗、扭矩板與輪側螺栓。輪緣改環形，前叉開距按輪轂凸出量計算。軸銷、軸承及輪轂保持套接。逐機以 `blender -b models/blender/<id>.blend -P tools/check_ga_blender.py` 核對 301 組聯動。

- C172、C182、C182T、C206，另調整 C206 右貨門開度到展示用 62°，避開活動襟翼支架。
- C208、C208B、Kodiak 900，抬高駕駛艙門皮下緣，避免刮過下機身。
- DA20 的後掀蓬與尾背留縫，DA40 上掀前蓬、後座側門及固定頂脊分離。RV-14 改前鉸鏈和後窗框接縫，避免旋轉途中蓬框掃入後窗或引擎罩。
- SR20、SR22、SR22T、RV-10、Sling TSi、Velis Electro 檢查輪迴轉時螺栓、前叉及卡鉗淨空。輪、軸與密封條仍有預期接觸。

## 10 型輕型與公務機

依 [原機型參考資料](README.md) 的 v302 區段。以 `blender -b models/blender/<id>.blend -P tools/check_light_aircraft.py -- --detail` 核對 101 組姿態。檢查器改在母座標系平移樞紐，與 viewer 和 Blender 一致。

- Citation M2、CJ3、CJ4、XLS、Latitude、Longitude 依輪距、輪徑、翼弦和輪組寬度開下翼面輪艙，分開前後壁與輪艙門。上下減速板機型沿固定滑軌分段，Longitude 另查內側襟翼對翼根與擾流板間隙。調整 T 尾或十字尾的方向舵開口。引擎內部加束帶、油濾、管路，避開反推門。登機口可見凹入式櫃體、扶手、照明及門鎖，行李艙加襯板和固定帶。
- M350、M500、Bonanza 輪艙與防火牆開口。Pilot 100i 保留固定起落架。四款補入口座椅、頭枕、肩帶、門內把手、踏板和輪軸細節。活動門與窗框分界、進氣口與槳帽間隙按各機型檢查。座椅、器材與登機口局部剖視為示意，並非整艙掃描。

## 直升機和四款訓練、旅行用機

- 27 型逐一使用 `tools/check_h125.py -- 100 --site <id> --source` 比對原檔，總計 424,536 個對照點與 201,563 次動件取樣。主旋翼頭的變距連桿依各自實際端點加接頭、護套與鎖緊螺帽。Bell 412 座艙兩側操縱桿的防塵套從環形底座內穿過，配平後不切入地板。旋翼示意含速度視覺縮放，旋轉殘影不當實體碰撞件。
- Archer LX／DX、P2010、P-Mentor 加入通用機輪軸、輪煞與檢修蓋細節。P-Mentor 的滑蓬在弧形剖面的法向外移，滑軌與弓框也跟著調整，避開固定後窗。四架各驗 301 個姿態。Swift 或滑翔機等其他使用不同骨架的機型不套用這套座艙。

## 34 型噴射機

- 737 MAX 四型、E175、E190-E2／E195-E2、A330-800／900、A350-1000、C919、C909、777-9／777F、767-300F、787-10 與 11 型大型商務機。按輪架構型補輪胎溝紋、輪圈、煞車管線、支柱與連桿，按引擎開口加管束與濾筒，依艙門配置加裝內側襯板、廚房或貨艙設施。輪組與大型附件尺度沿用原建模資料，小型管件為展示。調整方向舵底緣、MAX 反推淨空與翼根、777-9 翼尖、G500 行李門和 A350-1000 滑軌橫移。
- A319neo／A320neo／A321neo／XLR 用 `tools/build_neo454.py` 重建不同站位、艙門和後緣機構，採 [CFM LEAP](https://www.cfmaeroengines.com/leap) 選型，沒有把舊 4 個 v2 外殼直接套在 ceo 上。XLR 依較大的輪胎另調輪艙肩部。A220-100、-300 與 ACJ TwoTwenty 保留各自機身和艙內配置，與上列各型一併改用有滑動間隙的導軌。
- `tools/build_airframe_batch.py -- --export <id>` 重建單機。MAX、C919 與 A350-1000 另在 Blender 執行 `tools/fit_spinner_marks.py -- <id>`。上述 neo 四型已含開口與引擎，勿再執行舊式開門後處理。以 `python tools/check_jet454.py` 比較 GLB 與網站，限差 0.25 mm、0.005°。Blender 執行 `tools/check_legacy_interfaces.py -- <ids...>` 比對滑軌有無脫離、側壁穿透與配平接觸範圍。34 型通過，導軌端口與軸承的配合允許接觸。

## C-5A／B／C／M 和協和號

- C-5 的主輪不能橫收穿過貨艙。以 [C-5 系統概述](https://www.baseops.net/wp-content/uploads/2015/08/Section1.pdf) 及 [主輪收放實拍](https://theaviationist.com/2014/02/09/video-galaxy-mlg-pov/) 為依據，左右前輪先轉向內側，各六輪車架轉向後由橫樑向上收進機側艙。兩型發動機保留不同的前段，補附件、重做反推套筒避位。貨艙增加軌道、滾輪、止擋、長桁、照明、加高艙肋。C-5C 不將一般運輸型的上層甲板延伸到特貨空間。機首改成導桿支撐，伸縮套筒在跪姿分段收短。動作、液壓管路和裝載設備為外觀示意。四型先執行 Blender `tools/build_c5m_blender.py -- <id>`，再執行 `tools/add_ground_access.py -- <id>`；逐檔載入執行 `tools/check_c5m_blender.py`。每型 20 片艙門及 101 組翼面、46 組收輪、91 組裝載姿態通過。站內掃描還將跪姿換算回機身座標，確認伸縮支柱沒有頂入貨板。
- [Concorde SST 起落架資料](https://www.concordesst.com/gear.html) 描述前輪向前收及主支柱縮短。原前輪向後收進下行李艙，已改向。另開出前、主輪艙，六片門等輪組就位才關，新增輪艙隔板、管路、碳煞車片及輪胎溝紋。依序用 Blender 執行 `build_concorde_blender.py`、`add_ground_access.py -- concorde`、載入該 blend 執行 `add_engine_bays.py`。以 `python tools/check_concorde_model.py` 核對 18 組基礎機構，Blender `tools/check_ground_access.py -- concorde` 驗 22 組地勤和連桿、8 組反推與 101 個行程位置。全機掃描同步計入縮短前的延遲及子輪軸的位移。機鼻下垂接合處仍使用重疊滑動蒙皮。

## 另八型的結構、收放與開口

- ATR 72-600 及貨機版分開處理門框、扣件、前艙櫃體及貨物固定。保留貨版的棧板，修前輪艙斜邊、接縫、輪弧及襟翼。從 v453 基礎檔執行一次 `python tools/detail_atr454.py`，再用 Blender 跑 `tools/build_an225_blender.py -- <id>`。兩型均以 `check_atr72_blender.py` 及 `check_ground_access.py` 複驗，包含地勤行程及 101 個翼面姿態。
- Dreamlifter 保留擺尾、貨艙骨架與滾輪、四組反推，使用 747-400 系列輪架，翼端依 LCF 外形。Blender 依序執行 `build_lcf454.py -- dreamlifter` 和 `add_ground_access.py -- dreamlifter`，不再疊上舊輪架。檢查 131 個鉸鏈、18 輪、8 組滑軌和擺尾。
- A321（ceo）重建 V2500 外型、雙縫襟翼、翼尖圍籬與傳統出口，和 A321neo ACF 分開。依 [Airbus A321 AC 2-7-0](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-01/AC_A321_0624.pdf) 定位，傳統版門站位距鼻端 5.02、13.84、24.79、36.58 m。透過 `build_airframe_batch.py` 分派 `build_neo454.py`，勿再套用舊補輪腳本。
- A350-900 參考 [Airbus A350 AC](https://mediaassets.airbus.com/pm_38_916_916746-gxtwm2qvq4.pdf?fileName=a350-aircraft-characteristics-airport-and-maintenance-planning.pdf) 2026/07 版頁 50–51、110、120–123、472。依 -900 配置調整站位與翼根、XWB-84 外型、雙軸輪架與腹艙，保留座艙連動。-900 與 -1000 外襟翼導套加長孔，供滑軌橫移。-900 驗 18 片翼面、6 前罩、6 後罩與 10 條輪胎。Blender 以 `build_airframe_batch.py -- --export a359` 及 `fit_spinner_marks.py -- a359` 重建。A321 與 A350-900 改用本專案原生幾何、材質，未沿用舊 FR24 貼圖與塗裝。上列兩型與 LCF 加入噴射機匯出、滑軌檢查後共 37 型。
- An-225 從 v449 基礎檔用 `python tools/refine_an225.py` 補加工，Blender 以 `build_an225_blender.py -- an225` 匯出。機腹千斤頂開孔、跪低坡道先推出再轉動，六個吊架鞍座與反推滑筒分件。調整風扇外緣、縫翼與吊架間隙、擾流板和尾翼根部。修正內輪艙門方向、錯開中縫與輪艙內襯。用 `check_an225_doors.py` 抽查 401 個位置，14 支主架均避開內襯與外殼，28 片門的閉合邊距 0.794–1.789 mm，另查輪胎對艙門及地勤動作。
- 727 修正內輪艙門掃入龍骨，BelugaXL 修改進氣道內壁以避開風扇葉尖。各自執行專用測試，分別檢查 14,622、14,445 件次。

## 複驗結果與範圍

- [逐機摘要](fleet454-index.csv) 含 186 型，104 型重建，82 型保留原件。複驗共 1,621,776 件次，修前修後聯集見 [接觸明細](fleet454-contacts.csv)，共 13,932 列。複驗時 9,442 組接觸依機構及網格名稱分類，未分類 0 組。新舊件重新命名或拆分會改變配對，不能將差額當成修正的穿模數。原始 log 的 UNEXPECTED 在初篩不套排除規則，包含正常接合。執行 `python tools/report_fleet454.py --check` 驗證 SHA 與數目。重建 CSV 需要保留本機原始日誌。
- `python tools/measure_fleet454.py` 比較正規化點位與外形剖面，沒有完全相同的幾何或量化後的塌面。近似輪廓可共用基本機體，例如 R44 Cadet 與 Raven II 應看座席和設備，SR22 與 SR22T 看進氣，C-5C 與 M 看貨艙與短艙，King Air 360ER 看長程油箱。檢查結果不代表全部細節皆有原廠尺寸，無公開內部配置處為比例示意。C929、C939 仍為概念模型。
- 最終 210 型起飛示範回歸通過，含 154 型收放式、36 型定輪旋轉、120 型反推聯動。各項可能重疊。An-225 的 181 組包括 64 組輪軸、52 組跪低固定件、38 組滑軌、16 組撐腳、8 組輪架與 3 組掀鼻接合。整體抽樣與機型專項檢查併用，無法排除任意雙通道之間的所有交會。
