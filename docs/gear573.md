# v573 起落架與輪艙門檢查

本機版，基線為 main 58fe5fd0 與 model-assets-v572。詳見 [321 型逐型表](gear573.csv)。模型單位機長為 12，幾何與動作適合機構展示，不能作為維修、操作或間隙量測依據。

## 檢查與判讀

- 321 型依檢視器的實際控制通道計算。248 型包含收放，279 型包含轉向，兩組有重疊。73 型無收放通道，其中 46 型另測轉向，27 型檢查基本姿態。先以每 5% 初篩 6,397 個姿態，再以每 1% 掃 26,237 個姿態，兩次有重複，不合計。取正常地面姿態與獨立收放、轉向，沒有窮舉所有控制件同時作動或著陸受力狀態。
- 使用模型三角面 BVH 交疊測試。檢查停放時就有的接觸、動作新出現的接觸、輪胎收起後從外部是否可見。桿套、銷軸、減震筒、連接點仍有幾何接觸，不直接當成穿模。CSV 中的 final_contact_pairs 是取樣有交集的網格名稱對數，不等於錯誤數。only_during_motion 則排除起始就接觸的對。
- 18 型修正後另測 4,686 個姿態。CRJ100、CRJ200、Bonanza、P.180、SSJ100 每 0.25%，其他 13 型每 0.5%。沒有新增接觸對，修正目標的碰撞不再出現。三種格式逐檔回讀，227 個收放樞軸檢驗 Blender 與 GLB 的旋轉取樣。網頁門片的開度、軸點與形狀依原有網格調校，離線動畫沿用各自的時間軸。
- down_ray_max、outboard_ray_max、up_ray_max 是各輪胎朝指定方向射線無遮蔽比例的最大值。下視比例逾 0.04 的 67 型含開放式輪井、窄接縫及待辨識構型，無法據此判定缺門。逐型表保留 35 型為待核對，M350 和 M500 本次修正前輪，主輪覆蓋亦仍需次型資料。滑翔機 Ventus 3、Arcus、AS 33 Me 的中央細縫可透視，保留兩片門各自的門縫。
- 既有近似仍包含 S12 的簡化擺臂路徑、門臂與內襯交接、P.180 的主輪艙位置及連桿、SSJ100 的分段護板與側面間隙。S12 本次處理放輪時門片的狀態，未改成真機完整折疊機構。未將所有模型視為逐架有原廠尺寸驗收。

## 機型與來源

技術參考涵蓋公開手冊、原廠通告、適航指令及訓練或機型資料。有些文件為同系列或第三方轉載，SSJ100 門片資料為技術彙編。照片只用來核對可見位置與姿態。補充參考有 [Bombardier CRJ](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATT1ES4H.pdf/CRJ200APMR8.pdf#page=19)、[Embraer APM](https://www.embraer.com/media/2q1d040a/erj-emb-145_apm_140.pdf#page=175)、[Piaggio AMM 52](https://intaerotechamt.com/PIAGGIO/AMM/CHAPTER%2052%20-%20DOORS%20.pdf#page=102)、[Stemme S12](https://www.stemme.com/s12.html)、[UAC Superjet](https://uacrussia.ru/en/aircraft/lineup/civil/superjet-100/) 和 [Piper PA-46-500TP 調查紀錄](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateFactualReport/78135/pdf#page=2)。

| 機型 | 調整 | 對照 |
|---|---|---|
| De Havilland Canada Dash 8-100 | 後主輪艙門修弧，留出輪轂蓋的通過空間。看 68–70%。 | [技術資料](https://www.scribd.com/document/907721800/Dash-8-100-200-TM-Chap-32-1) · [實拍](https://www.baaa-acro.com/crash/crash-de-havilland-dhc-8-100-near-madang-28-killed) |
| De Havilland Canada Dash 8-200 | 後主輪艙門修弧，留出輪轂蓋的通過空間。看 68–70%。 | [技術資料](https://www.scribd.com/document/907721800/Dash-8-100-200-TM-Chap-32-1) · [實拍](https://www.aeroinside.com/10470/sata-dh8b-at-ponta-delgada-on-oct-27th-2017-lightning-strike) |
| De Havilland Canada Dash 8-300 | 後主輪艙門修弧，留出輪轂蓋的通過空間。看 68–70%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Dash8-200-300-Landing_Gear.pdf#page=11) · [實拍](https://avherald.com/h?article=4ce907f9) |
| Bombardier CRJ100 | 兩段外門同軸，調整內門與前輪艙門接縫。看 83–100%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Bombardier_CRJ_00-Landing_Gear.pdf#page=5) · [實拍](https://www.flugzeug-bild.de/name/galerie/kategorie/suchen/suchbegriff/D-ACLT.html) |
| Bombardier CRJ200 | 兩段外門同軸，調整內門與前輪艙門接縫。看 83–100%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Bombardier_CRJ_200-Landing_Gear.pdf#page=7) · [實拍](https://www.controller.com/listing/for-sale/248866261/2004-bombardier-crj-200-jet-aircraft) |
| Beechcraft Bonanza G36 | 新增成對內側輪門，輪組移動前先開，兩端關閉。前輪門收窄接縫。 | [技術資料](https://www.aeroelectric.com/Reference_Docs/Beech/beech_v35b_f33a_f33c_a36_a36tc_b36tc_g36_mm_v2005.pdf#page=448) · [實拍](https://planerange.com/aircraft/beechcraft-bonanza/) |
| Piaggio Aerospace P.180 Avanti EVO | 補上主輪艙的獨立後門。對照放輪、收輪和中間位置。 | [技術資料](https://intaerotechamt.com/PIAGGIO/AMM/CHAPTER%2032%20-%20LANDING%20GEAR%20.pdf#page=15) · [實拍](https://www.aviationtag.com/products/piaggio-p-180-avanti-d-izzy-schlusselanhanger-weiss) |
| Embraer ERJ 135LR | 修正外門共軸及後側門框的淨空。看 80–100%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LANDING_GEAR_and_BRAKES_1.pdf#page=3) · [實拍](https://www.aeroinside.com/10778/envoy-e135-near-dallas-on-dec-25h-2017-landing-gear-airground-fail) |
| Embraer ERJ 140LR | 修正外門共軸及後側門框的淨空。看 80–100%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LANDING_GEAR_and_BRAKES_1.pdf#page=3) · [實拍](https://www.pucara.org/post/la-fuerza-a%C3%A9rea-argentina-firm%C3%B3-la-compra-de-dos-embraer-140) |
| Embraer ERJ 145LR | 修正外門共軸及後側門框的淨空。看 80–100%。 | [技術資料](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/LANDING_GEAR_and_BRAKES_1.pdf#page=3) · [實拍](https://www.aeroinside.com/8930/envoy-e145-at-miami-on-jan-13th-2017-landing-gear-issue-on-departure) |
| Saab 340B | 機翼盒在短艙下留出輪艙，主支柱及前門通過時不再穿出翼盒。 | [技術資料](https://downloads.regulations.gov/FAA-2020-0840-0004/attachment_1.pdf#page=1) · [實拍](https://www.aircraft.com/aircraft/31990025/1986-saab-340a) |
| Saab 2000 | 機翼盒在短艙下留出輪艙，主支柱及前門通過時不再穿出翼盒。 | [技術資料](https://downloads.regulations.gov/FAA-2021-0023-0004/attachment_1.pdf#page=6) · [實拍](https://www.flugzeug-lexikon.de/Berlin_Tegel/Saab_2000/saab_2000.html) |
| Stemme S12 Twin Voyager | 放輪時保持輪門打開，避免門板穿過擺臂。 | [技術資料](https://www.creatrix-ideas.de/wp-content/uploads/L400_912810_00_I2_Aircraft-Flight-Manual-S12.pdf#page=197) · [實拍](https://www.aircraft.com/aircraft/224520821/n921gh-2023-stemme-s12) |
| Fokker 70 | 輪艙後側壁與鉸鏈門片修邊。看最後 2%。 | [技術資料](https://services.casa.gov.au/airworth/airwd/ADfiles/over/f100/F100-076.pdf#page=1) · [實拍](https://picryl.com/media/ph-kzk-klm-cityhopper-fokker-f70-landing-at-schiphol-eham-ams-runway-18r-pic1-2bf4f3) |
| Fokker 100 | 輪艙後側壁與鉸鏈門片修邊。看最後 2%。 | [技術資料](https://services.casa.gov.au/airworth/airwd/ADfiles/over/f100/F100-076.pdf#page=1) · [實拍](https://www.baaa-acro.com/crash/crash-fokker-100-dallas) |
| Sukhoi Superjet 100 (RRJ-95B) | 左右主輪補上機腹門，支柱護板前緣避開翼根。看 0%、50%、100%。 | [技術資料](https://superjet.wikidot.com/wiki%3Adoors) · [實拍](https://www.ixbt.com/news/2025/07/24/8-2025-2026.html) |
| Piper M350 | 前輪向後收的同時旋轉 90° 平放。檢查輪胎從直立轉成水平，放輪後可再轉向。 | [技術資料](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Maintenance+Manual+%28Excerpts%29-Master.PDF&ID=40437104#page=1) · [實拍](https://aircraftexchange.com/jet-aircraft-for-sale/details/7691/2019-piper-m350) |
| Piper M500 | 前輪向後收的同時旋轉 90° 平放。檢查輪胎從直立轉成水平，放輪後可再轉向。 | [技術資料](https://www.scribd.com/document/402779063/Piper-PA-46-M500-Manual) · [實拍](https://www.controller.com/listing/for-sale/252366647/2007-piper-meridian-turboprop-aircraft) |

保留外露輪胎的判讀參考包括 [A220 主輪](https://www.scribd.com/document/683804861/Ilovepdf-Merged)、[E190 摘要](https://www.flite.ch/Emb/Summary_E190.pdf#page=54)、[CJ3+](https://www.scribd.com/document/982107278/CJ3-Study-Guid-9-24)、[SF50](https://www.scribd.com/document/797651566/Sf-50-g1-Pim-Rev-1)、[PC-24](https://oldwww.pilatus-aircraft.com/data/news/BCA_PC-24_Flight_Review_2018_Non-Printable.pdf#page=5) 和 [PC-12 NGX](https://www.scribd.com/document/797865451/PC12NGX-SimCom-Pilot-Training-Manual-Revision-Original-06-20)。同系列的推定仍有適用性限制。

## 效能與重跑

- 網站端沒有增加逐幀掃描。保留 18 型全部控制件，兩個 Piper 新增軸但不增加網格。SSJ100 的成對門片由試作 2,544 面降為 688 面，Bonanza 從 608 降至 256 面，P.180 從 552 降至 312 面。全批比基線共多 2,152 個三角面與 6 個繪製網格。
- Node 使用真實 viewer 組裝，舊新各預熱 120 次後交錯取樣 500 次，收放與矩陣更新的 CPU P95 上限 0.2223 ms，見 CSV。沒有計入 GPU 與螢幕呈現時間。
- 內建瀏覽器連續更新測試 18 組均受約 1 秒的更新節流，無有效 FPS。改用固定步進另測 SF34、Bonanza、SSJ100、M350、M500。1280×720、390×844、844×390、820×1180 各跑新舊版，每組呼叫檢視器 0%→100%→0% 共 21 次。新版本程式提交 P95 1.4–3.4 ms，舊版本 1.6–4.0 ms，840 次均未達 50 ms。這是相同電腦不同視窗尺寸的負荷比較，不是實機觸控、PWA 或 GPU 幀率。
- 由基線重建時以 Blender 背景執行 tools/refine_gear573.py，輸出 models_src/gear573/<id>/ 的三種檔案。若已有 v572 的 old/ 備份則加 -- --from-backup。用 tools/check_gear573.py -- --stage 回讀，安裝後不加參數。請勿把整個本機檢查資料夾加入 Git。
- 以 STEPS=100 執行 node tools/gear_poses573.cjs <Three.js> models_src/gear573/dense。Blender 背景執行 tools/gear_scan573.py -- dense detail 與 tools/gear_exposure573.py -- dense exposure。tools/gear_perf573.cjs 的參數為 Three.js 與機型 ID，基線模型放 old/。發布時先依 model_archive.py 流程另行封存二進位資產，再推送 main。
