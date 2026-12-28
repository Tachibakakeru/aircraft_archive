# 三十型可動部位複檢 · v450

下表「更新」為本次重製 JSON、Blender、GLB 的 22 型。「複核」8 型保留配平批次的幾何。前一輪的尺寸、機種選擇和控制依據見 [配平紀錄](pitch-trim.md)。照片用來比對外觀，有些是同家族或不同年份的構型，未導入貼圖。管線走向、檢修附件、輪叉接頭、艙內骨架、裝載和滑軌行程為展示用近似，不能用作維修圖。固定式輪架未模擬壓縮負載。

## An-225

- 機身、翼展與高度沿用 84、88.4、18.2 m。參考 [Antonov](https://www.antonov.com/en/file/V5hQc2hGrJGRs?inline=1#page=5)、[Linz 機場裝載照片](https://www.linz-airport.com/de/Magazin/Mythos-Antonov-An-225-Mrija-die-fliegende-Legende_bba_580916)、[D-18T 實照](https://commons.wikimedia.org/wiki/File:D-18T_Engines.jpg)及下表的起落架照片。沿用既有 FlightGear 機體與 UV，見 [來源授權](README.md)。
- 八片襟翼分段沿局部鉸鏈後移、下偏。十六組滑軌前罩留在機翼，後罩跟隨翼面。外側縮短導桿並下移，避開接近全放時的蒙皮。輪轂和輪胎同軸，煞車管路留在輪架。前輪分片門、缺口小門與折轉避開彼此。主輪艙上緣降到裝載地板以下。
- 機鼻開啟時核對兩側斜板、吊車、坡道、滾道及伸縮支腳。六具短艙保留葉片，新增機匣、附件、管路和反推格柵。未依維修件號逐一複製。

## v450 近看修訂與資料界線

- An-225 兩側第一片上門在原始行程 401 個位置均碰到輪艙鼓包，另有 14 片下門在完全關閉時碰觸外殼。調整前緣與閉合邊後，執行 Blender 背景測試 `tools/check_an225_doors.py`，原輪艙內襯因整體壓低而穿出關閉的上門，改成獨立的內壁、頂板與端面。28 片門在 401 個取樣位置均未與鼓包、機身或左右內襯交疊。另以 `tools/check_an225_clearance_blender.py -- an225` 核對 32 輪在 401 個位置都未碰到門及內襯。閉合邊間距 0.794–1.789 mm 是壓縮後模型的量測值。

- An-225 的兩側上斜撐改掛收放支柱。下叉轉向時斜撐不再掃入門片，收放及跪姿仍連動。缺口遮板延後滑入，內門邊緣獨立著色。12 片罩板按局部截面配置內框、縱肋和扣座，貨艙有 D 形繫留環。小圓件平滑著色，硬邊保留。
- An-70 與 An-124 分別切出 8 與 14 個主襟翼滑軌入口，設內襯和導環。開口、內部件與行程為機構示意。Ventus 3 與 AS 33 Me 的輪艙膠條在鉸鏈處分段。
- DA40 補冷卻器、管束和加油口，Velis Electro 補電動機接頭、線束與冷卻管。以檢修蓋表面積取樣 128 條雙向法線，先碰到附件的條數由 17、25 增至 117、98。此為幾何指標，不等同於照片中可見面積。參考 [DA40 系列檢查資料](<https://cockpitseeker.com/wp-content/uploads/goodies/ac/DA40/POH_DA40_en.pdf#page=317>)、[Pipistrel 產品說明](<https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/Pipistrel_VelisElectro.pdf#page=2>)。未取得逐件定位圖。
- An-158 依 [Antonov 歷史資料](https://www.antonov.com/en/history/an-158) 和 [An-158-100 規格](https://www.antonov.com/en/aircraft/an-158-100) 全長 31.63 m。[前後機身加長資料](<https://abovetenthousand.com/en/aircraft/antonov-an-148/an-158/>) 按 29.13 + 1.15 + 0.55 得到 30.83 m。現按原廠 31.63 m 建模。機鼻到前輪、翼盒、主輪的相對站位維持不變，0.80 m 差額集中在翼後等截面機身。後門、後廚、隔框、尾段與窗列一併調整，99 席、762 mm 椅距不變。此為模型配長假設，不能證明原型與量產機有 80 cm 差距。

### 前輪轉向依據

滑桿表示輪叉角度。腳舵與煞車數字分別代表單邊腳舵範圍與配合煞車的單邊角度。自由偏轉機型僅展示腳輪姿態。未模擬輪胎受力、踏板連桿全程或煞車液壓。序號和年份有別，數字以各連結版本為準，不能當成其他批號的操作數據。

| 機型與參考文件 | 展示方式 |
|---|---|
| [C172](<https://www.purdueaviationllc.com/storage/app/media/Forms/172S%20POH%20and%20AFM.compressed.pdf#page=235>) | 172S 腳舵 10°，含煞車 30° |
| [C182](<https://spartanflightacademy.com/wp-content/uploads/2025/10/182T-poh.pdf#page=247>) | 182T 腳舵 11°，含煞車 29° |
| [C182T](<https://americanflightschools.com/wp-content/uploads/2020/10/Cessna-182T-POH.pdf#page=191>) | 原連結為 182T 手冊。T182T 只採示意比例，見 [v504](steering-17.md) |
| [C206](<https://manualzz.com/doc/26615557/model-t206h>) | T206H 腳舵 15°，含煞車 35° |
| [C208](<https://c-98.vilsystem.com/INSP_C-98/operacoes/POH%20C-98%20Caravinha/section%207%20-%20Airplane%20and%20Systems%20Descriptions.pdf#page=19>) | 208 腳舵 [15°](<https://pdfcoffee.com/mtm-cessna-c208-caravan-i-pdf-free.html>)，含煞車 56°，依手冊版本 |
| [C208B](<https://africair.com/wp-content/uploads/2016/03/SD-Grand-Caravan-EX-Unit-5265-to-TBD-2016-Feb.pdf#page=12>) | 208B EX 腳舵 15°，含煞車 51.5° |
| [SR20](<https://atlasaviation.com/wp-content/uploads/2025/09/Cirrus-SR-20-G6-POH.pdf#page=251>) | 自由偏轉 85°，參照 G6 |
| [SR22](<https://www.cirrus-sr22-net.com/wp-content/uploads/2013/06/Online-SR22-POH-13772-002.pdf#page=204>) | 自由偏轉 85°，參照手冊所列後期序號 |
| [SR22T](<https://pilot.aeroprague.cz/wp-content/uploads/2020/05/SR22T-G3-POH.pdf#page=226>) | 自由偏轉 85°，參照同系列手冊 |
| [DA20](<https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=06+-+DA20-C1+AMM+Excerpts+%28Nose+Landing+Gear%29-Rel.pdf&ID=19749721#page=1>) | DA20-C1 自由偏轉 64° |
| [DA40](<https://studylib.net/doc/27944301/60215-r5-da40-ng-amm-complete>) | DA40 NG 依 AMM 地面移動限制採左右各 30°，前輪自由偏轉，與方向舵分開 |
| [Kodiak 900 試飛報告](https://www.ainonline.com/aviation-news/business-aviation/2022-12-01/pilot-report-daher-kodiak-900) | 腳舵單側 17°，超出後自由偏轉。滑桿只重現腳舵段 |
| [RV-10 前叉裝配圖](https://www.vansaircraft.com/wp-content/uploads/2020/10/46_10.pdf#page=6) | 自由偏轉。繞內側主輪轉動的示意角 51.7° |
| [RV-14A POH](https://www.advancedaviation.com.au/wp-content/uploads/2022/12/VH-JBR-POH-A5-v1.0.pdf#page=44) | 自由偏轉。繞內側主輪轉動的示意角 49.0° |
| [Sling 4 TSi POH](https://post747.org/media/sling/Sling-4-TSi-Pilot-Operating-Handbook-Rev-3.5.pdf#page=145) 與 [維修手冊](https://www.scribd.com/document/782184702/Sling-4-TSi-Maintenance-Manual-Rev-1-3) | 腳舵經推桿連動，半翼展半徑示意 18.4° |
| [Velis Electro POH](https://santamonicaflyers.com/wp-content/uploads/2025/03/POH-Velis-Pilot-operating-handbook.pdf#page=92) | 腳舵連動，半翼展半徑示意 13.0° |

後四型未查到可靠的實機止擋角。為便於明確重現示範姿態，在主輪軸線上選轉心。RV 用半輪距，Sling 和 Velis 用半翼展，都是由兩主輪中點到轉心的距離 R。設 B 為主輪軸線至前叉樞軸的縱向距離，d 為前輪軸落後樞軸的距離。前輪無側滑時，前輪軸線延長經過轉心，故 B cos θ − R sin θ = d。轉向、方向舵的連動使用相同百分比，未按實機連桿比校準。Blender 執行 `tools/check_ga_steering.py` 檢查六型各 201 個姿態的轉角、輪軸、接地、回中及適用的舵面方向。

## 驗證範圍

由 Blender 背景執行 `tools/check_detail_motion.py -- models_src/qa447/verified 100`。依構型對匯出後的站內幾何，從 0 到 100% 每 1% 取樣，轉向檢查正負方向。表中只列有參與的通道。檢查蓋對固定引擎、輪組對輪艙門、襟翼對翼面和滑軌、指定客貨門對地板與內襯。An-225 加測支柱對艙門、跪姿與裝載、左右相鄰襟翼和擾流板收起時的淨空。固定輪組與滑橇另看外觀。有適用通道的 28 型按 5% 步距掃描襟翼，配合 5 檔副翼偏轉，其中 12 型另配 5 檔擾流板。兩組分別測試，不涵蓋全部控制項的排列。

每型的 .audit 保留命中。僅按機型與零件名辨認導桿與套筒、銷接及 Velis 同側襟副翼與共軸件。An-70、An-124 已移除滑軌對翼盒的接觸豁免。重建方式見 [README](README.md)。

| 機型 | 本輪 | 近看重點 | 取樣通道 | 外觀資料 |
|---|---|---|---|---|
| Antonov An-225 Mriya (`an225`) | 更新 | 重建主輪艙內襯，28 片艙門完成 401 個姿態檢查，閉合邊距約 0.8–1.8 mm。前輪斜撐分離、開罩內框與貨艙繫留環。 | 襟翼 · 整流罩 · 輪艙門 · 輪組 · 裝載 | [參考照片](https://www.flightradar24.com/blog/flight-tracking-news/special-aircraft-tracking/tracking-the-antonov-an-225-the-worlds-largest-cargo-aircraft/) |
| Airbus BelugaXL (`belugaxl`) | 複核 | 輪轂與煞車管路、主輪架連桿銷、Trent 700 開罩附件。前上艙門開啟時檢視上層貨艙。 | 襟翼 · 整流罩 · 輪艙門 · 後艙門 · 前上艙門 · 散貨門 · 輪組 | [參考照片](https://www.aeroweb-fr.net/actualites/2018/07/airbus-premier-vol-du-beluga-xl) |
| Aircraft Industries L 410 NG (`l410ng`) | 複核 | 主輪斜撐及扭力連桿補管路、接頭，H85 維修口增濾筒、凸緣細節。後貨門與客門共用控制。 | 襟翼 · 檢查蓋 · 輪艙門 · 客門 · 輪組 | [參考照片](https://www.e15.cz/byznys/doprava-a-logistika/aero-vodochody-bude-dodavat-podvozky-pro-kunovicke-letouny-l-410-1362026) |
| Cessna 172 Skyhawk (`c172`) | 更新 | 輪罩內的前叉與軸套、減震支柱剪式連桿、主輪煞車管及行李艙繫留點。腳舵 ±10° · 含差動煞車 ±30°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.controller.com/listing/for-sale/255069401/2019-cessna-172s-skyhawk-sp-piston-single-aircraft) |
| Cessna 182 Skylane (`c182`) | 更新 | 核對前輪叉與轉向間隙，補輪圈、剪式連桿、煞車卡鉗及行李艙地板。腳舵 ±11° · 含差動煞車 ±29°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://pilotweb.aero/aircraft/flight-test-cessna-182c-8377762/) |
| Cessna Turbo Skylane (`c182t`) | 更新 | 轉向環與剪式連桿隨輪叉旋轉，腳蹬行程示意。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://commons.wikimedia.org/wiki/File:Cessna_T182T_Turbo_Skylane_cockpit_AERO_Friedrichshafen_2025-0675.jpg) |
| Cessna Turbo Stationair HD (`c206`) | 更新 | 外露輪圈、前叉與支柱、煞車管夾及後艙繫留點。腳舵 ±15° · 含差動煞車 ±35°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.hangar67.com/aircraft/1967-cessna-p206/39996) |
| Cessna Caravan (`c208`) | 更新 | 前輪減震柱、叉臂與煞車管路。重定位引擎檢修蓋鉸鏈，複查後艙內襯。腳舵 ±15° · 含差動煞車 ±56°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.aopa.org/news-and-media/all-news/2025/december/pilot/tricked-out-caravan) |
| Cessna Grand Caravan EX (`c208b`) | 更新 | 加長機身與貨艙繫留點、前叉與剪式連桿。修正開蓋末段擦碰。腳舵 ±15° · 含差動煞車 ±51.5°。 | 襟翼 · 檢查蓋 · 前艙門 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.arrowtrading.com/product-page/cessna-caravan-208b?lang=pt) |
| Cirrus SR20 G7+ (`sr20`) | 更新 | 前輪軸套與罩內叉架、輪轂、主輪管線和行李艙。前輪自由偏轉 ±85°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.planesalesusa.com/details/Listing/Single-Engine-Propeller/12627/2025-Cirrus-SR20-SR20---G7) |
| Cirrus SR22 G7+ (`sr22`) | 更新 | 前輪腳輪軸套、煞車及支腿外形，複查行李門對內襯。前輪自由偏轉 ±85°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://aircraft.steelaviation.com/aircraft-single-new.cfm?aircraft=5131) |
| Cirrus SR22T G7+ (`sr22t`) | 更新 | 核對渦輪型的維修口、主輪管路、轉向前叉和行李艙門。前輪自由偏轉 ±85°。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.hangar67.com/aircraft/2012-cirrus-sr22g3-turbo/39396) |
| Diamond DA20 Series (`da20`) | 更新 | 檢查輪罩內的前叉與軸套、輪轂、內側卡鉗和引擎檢查口。前輪自由偏轉 ±64°。 | 襟翼 · 檢查蓋 · 輪組 | [參考照片](https://aircraft.steelaviation.com/aircraft-single-new.cfm?aircraft=6825) |
| Diamond DA40 Series (`da40`) | 更新 | 檢修口補管路、束環與加油口。前輪自由偏轉 · 地面移動 ±30°。 | 襟翼 · 檢查蓋 · 輪組 | [參考照片](https://www.lifestyleaviation.com/aircraft-for-sale/n642dz-2023-da40-diamond-u0011893-23191) |
| Daher Kodiak 900 (`kodiak900`) | 更新 | 核對輪罩、前支柱與剪式連桿、主輪管線、前後貨艙開口及內襯。前輪腳舵 ±17° · 超出後自由偏轉。 | 襟翼 · 檢查蓋 · 前艙門 · 後艙門 · 輪組 | [參考照片](https://www.aopa.org/news-and-media/all-news/2022/july/25/larger-faster-kodiak-unveiled) |
| Subaru Bell 412EPX (`bell412`) | 複核 | 滑橇、橫樑、踏板與發動機檢修蓋。沒有輪架收放和襟翼。 | 檢查蓋 · 後艙門 · 客門 | [參考照片](https://digital.library.unt.edu/ark%3A/67531/metadc949907/) |
| Van's Aircraft RV-10 (`rv10`) | 更新 | 前輪叉、轉向軸套、彈性減震環、主輪卡鉗與後艙地板。單主輪樞轉 ±51.7° (示意)。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://operationrv10.blogspot.com/2017/06/engine-mount-landing-gear.html) |
| Van's Aircraft RV-14 / 14A (`rv14`) | 更新 | 前叉、彈性減震環、罩內輪轂與主輪煞車油管。檢查轉向及維修口。單主輪樞轉 ±49.0° (示意)。 | 襟翼 · 檢查蓋 · 輪組 | [參考照片](https://www.rv14a.com/landing-gear-and-engine-mount---sec-40a.html) |
| Sling TSi (`slingtsi`) | 更新 | 前支柱剪式連桿、叉臂、卡鉗、行李艙地板及繫留點。腳舵轉向 · 半翼展半徑 ±18.4° (示意)。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://slingtsibuild.weebly.com/blog/nose-and-main-gear) |
| Pipistrel Velis Electro (`velise`) | 更新 | 檢修口補馬達接頭、橘色線束與冷卻管。腳舵轉向 · 半翼展半徑 ±13.0° (示意)。 | 襟翼 · 檢查蓋 · 輪組 | [參考照片](https://aeroclub-atcf.com/index.php/la-flotte/les-pipistrel-velis-electro) |
| Pipistrel Explorer (`explorer`) | 複核 | 固定起落架有輪罩、板簧、煞車管。上罩打開可看動力組件。 | 襟翼 · 檢查蓋 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.pipistrel-aircraft.com/products/explorer/) |
| Schempp-Hirth Ventus 3 (`ventus3`) | 更新 | 輪艙膠條分段避開鉸鏈套筒。主輪收放、雙片輪艙門、尾輪、襟翼。滑翔構型。 | 襟翼 · 輪艙門 | [參考照片](https://www.schempp-hirth.com/en/sailplanes/ventus/) |
| Schempp-Hirth Arcus (`arcus`) | 複核 | 檢查單主輪、前後輔輪與雙片輪艙門、襟翼。 | 襟翼 · 輪艙門 | [參考照片](https://www.schempp-hirth.com/en/sailplanes/arcus/) |
| Alexander Schleicher AS 33 Me (`as33me`) | 更新 | 輪艙膠條分段避開鉸鏈套筒。主輪收放與輪艙門。電動自起飛機構另見可動部位。 | 襟翼 · 輪艙門 | [參考照片](https://www.aerokurier.de/segelflug/alexander-schleicher-as-33-startet-zum-erstflug/) |
| Alexander Schleicher ASK 21 B (`ask21b`) | 複核 | 固定單主輪與輔輪、減速板。無獨立襟翼。 | 輪組 | [參考照片](https://www.flugzeug-bild.de/bild/kleinflugzeuge~segelflugzeuge~schleicher-ask-21/97194/schleicher-ask-21-d-5349-am-seil-beim.html) |
| Antonov An-70 (`an70`) | 更新 | 翼盒開孔、滑軌襯套與導環。三對主支柱、前輪、滑軌活塞、四具槳扇檢修蓋及後裝載口。 | 襟翼 · 檢查蓋 · 輪艙門 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.ainonline.com/aviation-news/air-transport/2013-06-19/70-spools-again) |
| Antonov An-124 Ruslan (`an124`) | 更新 | 翼盒開孔、滑軌襯套與導環。每側五對主輪、跪姿、前後貨艙、D-18T 風扇罩與三段式襟翼。 | 襟翼 · 整流罩 · 輪艙門 · 後艙門 · 裝載 · 客門 · 輪組 | [參考照片](https://barrieaircraft.com/antonov-an-124-ruslan.html) |
| Antonov An-148 (`an148`) | 複核 | 雙輪主架、扭力連桿、兩側引擎檢修罩與前後腹艙。 | 襟翼 · 檢查蓋 · 輪艙門 · 前艙門 · 後艙門 · 客門 · 輪組 | [參考照片](https://www.ainonline.com/aviation-news/defense/2013-06-29/antonov-148-prospects-boosted-russian-military-order) |
| Antonov An-158 (`an158`) | 更新 | 全長按 Antonov 公布值 31.63 m。翼後段 0.80 m 配長屬估算，保留 99 席及 762 mm 椅距。 | 襟翼 · 檢查蓋 · 輪艙門 · 前艙門 · 後艙門 · 客門 · 輪組 | [參考照片](https://spetstechnoexport.com/product/an-158-100) |
| Antonov An-178 (`an178`) | 複核 | 前後兩軸主輪、連桿、檢修罩、後裝載坡道及襟翼。 | 襟翼 · 檢查蓋 · 輪艙門 · 裝載 · 客門 · 輪組 | [參考照片](https://www.wing.com.ua/content/view/28934/55/) |
