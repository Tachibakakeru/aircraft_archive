# v571｜操縱面與周邊結構

基線 `2563f505`，大型資產基線 `model-assets-v570`。對照檔見 [全 321 型逐機紀錄](controls571.csv)。CSV 的欄位是每一個操縱通道在模型中驅動的節點數，0 也可能代表聯動、非適用或模型未獨立分件，不能據以推論實機沒有該部件。

## 檢查與判讀

- 以網站實際鉸鏈、止點、連動和滑移輸出 24,615 個姿態。初檢包括原位、每 10% 單項行程、左右極限、襟翼收起／一半／全放、縫翼與擾流板組合，以及升降舵搭配兩端配平。比對 5,802 個 Blender 和 GLB 節點，Phenom 300EV 的兩片配平片在起始幀有預設偏角，兩種格式一致。
- 9 型修整實際交疊。另 31 型保留機構間隙，縮窄過大的接縫。13 型涉及升降舵、7 型涉及副翼、20 型涉及襟翼。40 型合計 128 個分件，保留原有拓撲、材質、UV、控制角度、支點及動畫。以線性剪切調整翼樑，避免非線性位移使狹長端面折返。ATR 短艙各層共用連續的縱向變形，保持排氣口各層前後次序。
- 擾流板通道共 202 型。這輪沒有找到可確認的擾流板反向或板片穿模，不更動其行程。An-225 的活動後罩與內部導軌有接合，與 `tools/check_detail_motion.py` 記錄的允許組合一致。接觸不一律等於干涉。
- 40 型對修改區加密至每方向 30 等分，共 4,840 個姿態。碰撞以不同活動組之間的網格交面判定，無法排除兩個取樣點之間、完全包覆或同組內隱藏的干涉。逐型規格、側視及實拍協助確認外形和構型，公開資料未標註的間距依本機模型估算，不是生產公差。沒有逐架取得維修手冊或拆解照。
- 各型參考資料見下表。BAe 146／RJ 及 A300B2／B4 使用主管機關型別資料。部分原廠頁是系列規格，次型號、貨機、相同尾翼的其他構型僅作外觀對照。來源圖片未封裝或重新散布。

## 修整對照

| 機型 | 改動 | 參考 |
|---|---|---|
| Boeing 737-100 (`b731`) | 收短升降舵內端，避開後機身 | [規格／構型](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737_RevA.pdf#page=27) · [實機參照](https://ecnavi.jp/mainichi_news/article/f3fff5e24621598355f4ca6f6db4dd21/) |
| Boeing 737-200 (`b732`) | 按較長機身的尾段調整升降舵根部 | [規格／構型](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737_RevA.pdf#page=27) · [實機參照](https://www.travelbook.de/fliegen/nolinor-aviation-aeltestes-passagierflugzeug-der-welt) |
| ATR 72-600 (`atr72`) | 修短左右短艙尾唇，保留內襟翼行程 | [規格／構型](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_72-600.pdf) · [實機參照](https://flight-report.com/en/report/20473/Uni-Air-B7-8915-Kaohsiung-KHH-Kinmen-KNH/) |
| ATR 72-600F (`atr72f`) | 貨機短艙尾端與內襟翼分離 | [規格／構型](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-72-600f-freighter/) · [實機參照](https://newsroom.fedex.com/newsroom/europe-english/fedex-express-further-modernises-fleet-with-delivery-of-first-purpose-built-regional-atr-freighter) |
| Aircraft Industries L 410 UVP-E20 (`l410uvp`) | 縮回外側副翼末端，避開翼尖油箱 | [規格／構型](https://www.let.cz/documents/brochure_E20_ENG_web.pdf) · [實機參照](https://abpic.co.uk/pictures/registration/2721) |
| Air Tractor AT-802F Fire Boss (`fireboss`) | 收整四片輔助垂尾的後緣，讓出升降舵行程 | [規格／構型](https://firebossllc.com/specifications-and-performance/) · [實機參照](https://tangosix.rs/2017/14/08/foto-reportaza-vrhunac-borbe-sa-pozarima-u-makedoniji-bugarska-turska-izrael-salju-svoje-letelice/) |
| Sukhoi Superjet 100 (RRJ-95B) (`ssj100`) | 調整兩側內襟翼根部與機身間距 | [規格／構型](https://www.superjetinternational.com/wp-content/uploads/SSJ100_Datasheet.pdf#page=2) · [實機參照](https://hdpic.club/23673-rrj-95b-100-samolet-58-foto.html) |
| Piaggio Aerospace P.180 Avanti EVO (`p180`) | 修整前翼與前翼襟翼根部的活動空間 | [規格／構型](https://www.piaggioaerospace.it/yep-content/media/180307_Piaggio_Aerospace_Brochure_Avanti_Evo_printable_version_%28singles%29.pdf#page=9) · [實機參照](https://www.ainonline.com/aviation-news/business-aviation/2023-06-20/piaggio-claims-18-potential-buyers) |
| NZAero SuperPac 750XL-II (`pac750`) | 縮短襟翼內端並局部修整支柱根部 | [規格／構型](https://www.nzaero.com/aircraft/superpac-750xl-ii) · [實機參照](https://www.rova.nz/articles/revolutionary-kiwi-made-aircraft-built-with-unique-agricultural-lineage) |
| BAe 146-100 (`b461`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://www.doc8643.com/aircraft/B461) |
| BAe 146-200 (`bae146`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://www.jetphotos.com/photo/6138858) |
| BAe 146-300 (`b463`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://www.pinterest.com/pin/lufthansa-regional-eurowings-british-aerospace-bae-146300-daewa-1240--85357355407666130/) |
| Avro RJ70 (`rj70`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://aviapages.com/aircraft-type/bae-avro-rj70/) |
| Avro RJ85 (`rj85`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://www.flugzeug-bild.de/bild/flughaefen~deutschland~hamburg-ham/38300/brussels-airlines-oo-djx-avro-regional-jet.html) |
| Avro RJ100 (`rj100`) | 收窄 T 尾固定安定面與升降舵前緣間的空隙 | [規格／構型](https://www.caa.co.uk/Documents/Download/3934/ca692457-336e-4190-840e-cd26cf498935/3811#page=3) · [實機參照](https://www.baaa-acro.com/crash/crash-avro-rj100-london-city) |
| Boeing 717 (`b717`) | 修整水平安定面後緣與升降舵前緣的間距 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://aeroxplorer.com/viewphoto.php?id=6186) |
| McDonnell Douglas DC-10-30 (`dc10`) | 修整水平安定面後緣與升降舵前緣的間距 | [規格／構型](https://www.boeing.com/content/dam/boeing/boeingdotcom/commercial/airports/arff/arffdc10.pdf#page=5) · [實機參照](https://www.diecasttrading.com/en/aviationtag-mcdonnell-douglas-dc-10-n326fe-united.html) |
| McDonnell Douglas MD-11 (`md11`) | 修整水平安定面後緣與升降舵前緣的間距 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://commons.wikimedia.org/wiki/File%3AD-ALCI_McDonnell_Douglas_MD-11%28F%29_Lufthansa_Cargo_Landing_%288612145119%29.jpg) |
| Saab 340B (`sf34`) | 修整水平安定面後緣與升降舵前緣的間距 | [規格／構型](https://www.saab.com/products/saab-340) · [實機參照](https://www.flickr.com/photos/94442807%40N05/53392918527/) |
| Dassault Falcon 8X (`f8x`) | 微調外翼樑，保留副翼連桿空間 | [規格／構型](https://www.dassaultfalcon.com/news/falcon-8x/) · [實機參照](https://www.dassaultfalcon.com/news/falcon-8x-with-falconeye-combined-vision-system-to-receive-certification-for100-foot-minimum-decision-height/) |
| Embraer EMB-203 Ipanema (`emb203`) | 收整外翼盒後緣，避開副翼偏轉範圍 | [規格／構型](https://www.embraer.com/agriculture/ipanema203/en/) · [實機參照](https://www.rynek-lotniczy.pl/wiadomosci/embraer-dostarczyl-1600-samolot-rolniczy-ipanema-19822.html) |
| Airbus A300B2 (`a300b2`) | 延伸低速副翼前緣，保留鉸鏈位置 | [規格／構型](https://www.easa.europa.eu/en/downloads/17110/en#page=13) · [實機參照](https://www.jetphotos.com/photo/27887) |
| Airbus A300B4 (`a300b4`) | 延伸低速副翼前緣，保留鉸鏈位置 | [規格／構型](https://www.easa.europa.eu/en/downloads/17110/en#page=13) · [實機參照](https://www.planelogger.com/Aircraft/Registration/F-BVGG/398679) |
| De Havilland Canada DHC-6 Twin Otter Classic 300-G (`dhc6300g`) | 修整下垂副翼前段和上方塗層，避開擺臂 | [規格／構型](https://dehavilland.com/wp-content/uploads/2025/03/DHC_Twin_Otter_300-G_WHEELS_Spec_Sheet_v1_DIGITAL.pdf#page=2) · [實機參照](https://www.businessairnews.com/mag_story.html?ident=34420) |
| De Havilland Canada DHC-6 Twin Otter Series 400 (`dhc6-400`) | 修整下垂副翼前段和上方塗層，避開擺臂 | [規格／構型](https://dehavilland.com/twin-otter/) · [實機參照](https://www.twinotterworldseries400.com/msn-970) |
| Airbus A340-200 (`a342`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://mediaassets.airbus.com/pm_38_947_947439-n8sqa3xb3t.pdf?fileName=ac-a340-200-300-dec-2026.pdf) · [實機參照](https://www.jetphotos.com/photo/47839) |
| Airbus A340-300 (`a343`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://mediaassets.airbus.com/pm_38_947_947439-n8sqa3xb3t.pdf?fileName=ac-a340-200-300-dec-2026.pdf) · [實機參照](https://www.aero.de/news-52138/Airbus-A340-von-Swiss-landet-mit-blockierten-Flaps.html) |
| Airbus A340-500 (`a345`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-08/ac_a340-500_600_jul2023.pdf#page=29) · [實機參照](https://commons.wikimedia.org/wiki/File%3AEmirates_Airbus_A340-500%2C_A6-ERE%40ZRH%2C27.10.2008-495av_-_Flickr_-_Aero_Icarus.jpg) |
| Airbus A340-600 (`a346`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-08/ac_a340-500_600_jul2023.pdf#page=29) · [實機參照](https://x.com/flightradar24/status/805122956825333760) |
| Airbus A350-900 (`a359`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-02/Airbus-Commercial-Aircraft-AC-A350-900-1000.pdf) · [實機參照](https://www.airbus.com/en/newsroom/stories/2023-06-the-wonder-of-wings) |
| Airbus A380 (`a380`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-12/ac_a380_1223.pdf) · [實機參照](https://www.fenixaeronautica.com/post/destruir-la-sustentaci%C3%B3n-en-vuelo-todo-lo-que-debes-saber-sobre-los-spoilers) |
| Airbus A330-800 (`a338`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf) · [實機參照](https://www.jetphotos.com/photo/9952237) |
| Airbus A330-900 (`a339`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A330_20251201.pdf) · [實機參照](https://flight-report.com/en/report/71767/air-senegal-hc404-paris-cdg-dakar-dss/) |
| Airbus A350-1000 (`a35k`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2023-02/Airbus-Commercial-Aircraft-AC-A350-900-1000.pdf) · [實機參照](https://x.com/A350Blog/status/1059179464763031552) |
| Boeing 747-400 (`b744`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://commons.wikimedia.org/wiki/File%3AKLM_Boeing_747-400_PH-BFW_main_landing_gear_%2822046741773%29.jpg) |
| Boeing 767-200 (`b762`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://fr.flightaware.com/photos/view/11946055-8ed10ef1a576e36d3007d5effcf4b0a24ed8294e) |
| Boeing 777-9 (`b779`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://www.airhistory.net/photo/477151/N779XW) |
| Boeing 787-10 (`b78x`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://www.boeing.com/commercial/airports/plan-manuals) · [實機參照](https://www.flightaware.com/photos/view/12547446-0986d86838ba6700e0e674f7b5a9145a18fd3885/aircrafttype/B78X/sort/votes/page/1) |
| Tupolev Tu-214 (`tu214`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://uacrussia.ru/en/aircraft/lineup/civil/tu-214/) · [實機參照](https://hdpic.club/photo/1310-interceptor-tu-214-68-foto.html) |
| Ilyushin Il-96-300 (`il963`) | 收窄固定後樑至襟翼鼻部間的開口，保留展開槽縫 | [規格／構型](https://uacrussia.ru/en/aircraft/lineup/lineup/il-96-300-i-il-96-400m/) · [實機參照](https://www.planespotters.net/photo/201969/ra-96016-rossiya-russian-airlines-ilyushin-il-96-300) |

## 複驗

從儲存庫根目錄使用 Three r128 和 Blender 背景模式。先從 v570 基線執行 `blender -b --factory-startup --python-exit-code 1 -P tools/refine_controls571.py` 生成至本機 `models_src/controls571/<id>/`，每型會重讀二進位檔並核對修改區。只把驗證通過的三份檔案放回對應目錄。不要在已經修好的 JSON 再次套用。下列檢測使用已安裝檔案。

```powershell
$env:STEPS=30
$models=(Import-Csv docs/controls571.csv | Where-Object { [int]$_.edited -gt 0 }).id
node tools/control_poses571.cjs "$three" models_src/controls571/poses $models
blender -b --factory-startup --python-exit-code 1 -P tools/check_controls571.py
node tools/check_flight_motion.cjs "$three"
node tools/check_viewer_batches.cjs "$three" $models
node tools/check_takeoff.cjs "$three" $models
```

本機預覽不建立新資產快照。正式發布時先以 `tools/model_archive.py` 比對 80 個二進位差異，發布資產標籤及對應轉址，再發主分支。

## 端末與網頁抽測

ATR 72-600 及 A350-900 在內建瀏覽器以 1280×720、390×844、820×1180 三種尺寸各跑兩輪新舊比較。繪製批次與三角面數維持一致。390×844 的舊版／新版每秒幀數分別為 ATR 131／122、175／168，A350 71／67、88／91。第二輪 A350 新版有 1／275 幀達 50 ms，其他組沒有。是桌機瀏覽器的視窗尺寸抽樣，無法代替實機觸控、溫度或記憶體壓力測試。

## 改動清單

- `Progress.md`
- `assets/silhouettes/a300b2.png`
- `assets/silhouettes/a300b4.png`
- `assets/silhouettes/a338.png`
- `assets/silhouettes/a339.png`
- `assets/silhouettes/a342.png`
- `assets/silhouettes/a343.png`
- `assets/silhouettes/a345.png`
- `assets/silhouettes/a346.png`
- `assets/silhouettes/a359.png`
- `assets/silhouettes/a35k.png`
- `assets/silhouettes/a380.png`
- `assets/silhouettes/b461.png`
- `assets/silhouettes/b463.png`
- `assets/silhouettes/b717.png`
- `assets/silhouettes/b731.png`
- `assets/silhouettes/b732.png`
- `assets/silhouettes/b744.png`
- `assets/silhouettes/b762.png`
- `assets/silhouettes/b779.png`
- `assets/silhouettes/b78x.png`
- `assets/silhouettes/bae146.png`
- `assets/silhouettes/dc10.png`
- `assets/silhouettes/emb203.png`
- `assets/silhouettes/f8x.png`
- `assets/silhouettes/il963.png`
- `assets/silhouettes/l410uvp.png`
- `assets/silhouettes/md11.png`
- `assets/silhouettes/p180.png`
- `assets/silhouettes/pac750.png`
- `assets/silhouettes/rj100.png`
- `assets/silhouettes/rj70.png`
- `assets/silhouettes/rj85.png`
- `assets/silhouettes/sf34.png`
- `assets/silhouettes/ssj100.png`
- `assets/silhouettes/tu214.png`
- `assets/thumb_a300b2.png`
- `assets/thumb_a300b4.png`
- `assets/thumb_a338.png`
- `assets/thumb_a339.png`
- `assets/thumb_b461.png`
- `assets/thumb_b463.png`
- `assets/thumb_b731.png`
- `assets/thumb_b732.png`
- `assets/thumb_dhc6300g.png`
- `assets/thumb_emb203.png`
- `assets/thumb_fireboss.png`
- `assets/thumb_l410uvp.png`
- `assets/thumb_p180.png`
- `assets/thumb_pac750.png`
- `assets/thumb_rj100.png`
- `assets/thumb_rj70.png`
- `assets/thumb_rj85.png`
- `assets/thumb_sf34.png`
- `assets/thumb_ssj100.png`
- `assets/thumb_tu214.png`
- `compare.html`
- `distance.html`
- `docs/controls571.csv`
- `docs/controls571.md`
- `fleet.html`
- `js/theme.js`
- `models/a300b2.json`
- `models/a300b4.json`
- `models/a338.json`
- `models/a339.json`
- `models/a342.json`
- `models/a343.json`
- `models/a345.json`
- `models/a346.json`
- `models/a359.json`
- `models/a35k.json`
- `models/a380.json`
- `models/atr72.json`
- `models/atr72f.json`
- `models/b461.json`
- `models/b463.json`
- `models/b717.json`
- `models/b731.json`
- `models/b732.json`
- `models/b744.json`
- `models/b762.json`
- `models/b779.json`
- `models/b78x.json`
- `models/bae146.json`
- `models/blender/a300b2.blend`
- `models/blender/a300b4.blend`
- `models/blender/a338.blend`
- `models/blender/a339.blend`
- `models/blender/a342.blend`
- `models/blender/a343.blend`
- `models/blender/a345.blend`
- `models/blender/a346.blend`
- `models/blender/a359.blend`
- `models/blender/a35k.blend`
- `models/blender/a380.blend`
- `models/blender/atr72.blend`
- `models/blender/atr72f.blend`
- `models/blender/b461.blend`
- `models/blender/b463.blend`
- `models/blender/b717.blend`
- `models/blender/b731.blend`
- `models/blender/b732.blend`
- `models/blender/b744.blend`
- `models/blender/b762.blend`
- `models/blender/b779.blend`
- `models/blender/b78x.blend`
- `models/blender/bae146.blend`
- `models/blender/dc10.blend`
- `models/blender/dhc6-400.blend`
- `models/blender/dhc6300g.blend`
- `models/blender/emb203.blend`
- `models/blender/f8x.blend`
- `models/blender/fireboss.blend`
- `models/blender/il963.blend`
- `models/blender/l410uvp.blend`
- `models/blender/md11.blend`
- `models/blender/p180.blend`
- `models/blender/pac750.blend`
- `models/blender/rj100.blend`
- `models/blender/rj70.blend`
- `models/blender/rj85.blend`
- `models/blender/sf34.blend`
- `models/blender/ssj100.blend`
- `models/blender/tu214.blend`
- `models/dc10.json`
- `models/dhc6-400.json`
- `models/dhc6300g.json`
- `models/emb203.json`
- `models/f8x.json`
- `models/fireboss.json`
- `models/glb/a300b2.glb`
- `models/glb/a300b4.glb`
- `models/glb/a338.glb`
- `models/glb/a339.glb`
- `models/glb/a342.glb`
- `models/glb/a343.glb`
- `models/glb/a345.glb`
- `models/glb/a346.glb`
- `models/glb/a359.glb`
- `models/glb/a35k.glb`
- `models/glb/a380.glb`
- `models/glb/atr72.glb`
- `models/glb/atr72f.glb`
- `models/glb/b461.glb`
- `models/glb/b463.glb`
- `models/glb/b717.glb`
- `models/glb/b731.glb`
- `models/glb/b732.glb`
- `models/glb/b744.glb`
- `models/glb/b762.glb`
- `models/glb/b779.glb`
- `models/glb/b78x.glb`
- `models/glb/bae146.glb`
- `models/glb/dc10.glb`
- `models/glb/dhc6-400.glb`
- `models/glb/dhc6300g.glb`
- `models/glb/emb203.glb`
- `models/glb/f8x.glb`
- `models/glb/fireboss.glb`
- `models/glb/il963.glb`
- `models/glb/l410uvp.glb`
- `models/glb/md11.glb`
- `models/glb/p180.glb`
- `models/glb/pac750.glb`
- `models/glb/rj100.glb`
- `models/glb/rj70.glb`
- `models/glb/rj85.glb`
- `models/glb/sf34.glb`
- `models/glb/ssj100.glb`
- `models/glb/tu214.glb`
- `models/il963.json`
- `models/l410uvp.json`
- `models/md11.json`
- `models/p180.json`
- `models/pac750.json`
- `models/rj100.json`
- `models/rj70.json`
- `models/rj85.json`
- `models/sf34.json`
- `models/ssj100.json`
- `models/tu214.json`
- `tools/check_controls571.py`
- `tools/control_poses571.cjs`
- `tools/refine_controls571.py`
- `tools/scan_flight_motion.py`
- `versus.html`
- `viewer.html`
- 本機預覽、圖表、工作副本與檢測輸出位於 `models_src/controls571/`，不納入網站發布。
