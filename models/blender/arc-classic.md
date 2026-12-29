# 經典噴射客機的駕駛艙與客艙

[arc_classic.py](../../tools/arc_classic.py) 以公尺建模，座標依次為右、上、後。下表列的是內裝截面與本次展示的座位，寬度取客艙內襯間的代表值，高度取走道附近淨高。模型只做入口及若干排客席，前後隔板用於收尾，不能用來推算全機載客量。

| 機型 | 艙寬 × 高（公尺） | 左＋右、排數與排距 | 旅客＋工作席 | 視角 |
| --- | --- | --- | --- | --- |
| 707-320B | 3.540 × 2.192 | 3＋3，5 排，864 mm | 30＋3 | 17 |
| 727-200 | 3.560 × 2.110 | 3＋3，6 排，864 mm | 36＋3 | 17 |
| DC-9-10（-15） | 3.142 × 2.057 | 2＋3，4 排，838 mm | 20＋2 | 16 |
| DC-9-20（-21） | 3.142 × 2.057 | 2＋3，4 排，813 mm | 20＋2 | 16 |
| DC-9-30（-32） | 3.142 × 2.057 | 2＋3，5 排，838 mm | 25＋2 | 16 |
| DC-9-40（-41） | 3.142 × 2.057 | 2＋3，6 排，864 mm | 30＋2 | 16 |
| DC-9-50（-51） | 3.142 × 2.057 | 2＋3，6 排，864 mm | 30＋2 | 16 |
| MD-82 | 3.142 × 2.057 | 2＋2，2 排，998 mm；2＋3，4 排，812 mm | 28＋2 | 14 |
| Concorde 102 | 2.630 × 1.960 | 2＋2，5 排，965 mm | 20＋3 | 15 |

## Boeing 707-320B · b707

- [波音 707 機場規劃資料，PDF 第 21、23 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf#page=23)提供座艙剖面與旅遊艙配置。取 34 吋排距。
- [9T-MSS 駕駛艙近照](https://www.flickr.com/photos/gsairpics/24895320867)可辨中央四列引擎表、右側起落架手柄與襟翼指示。另從[駕駛艙廣角](https://www.flickr.com/photos/peteredin/9111579924)和[博物館保存機 G-APFJ](https://commons.wikimedia.org/wiki/File:Museum_of_Flight_Boeing_707_cockpit.jpg)比對眉窗、頂板、操縱盤與工作席關係。G-APFJ 屬 707-436，只作家族外觀參考。模型用四支推力桿、兩側配平輪及右後工程師台，工程師分區按可見範圍推定。
- [舊金山機場博物館典藏的泛美航空 707 客艙照](https://collection.sfomuseum.org/objects/1847515137/)可見白頭巾、低扶手、開放式置物架。模型加入行李、架下照明及入口木色櫃面。黑白史料無法確認織物原色。

## Boeing 727-200 · b727

- [波音 727 機場規劃資料，PDF 第 24–26 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf#page=26)列有不同內裝截面。本作採 Superjet-Look 的較低頂棚及六座一排的客運配置。
- [727-200 主儀表板實拍](https://www.flickr.com/photos/billmorrow/7686937892)可見三列引擎圓表、三支淺色推力桿、深色配平輪與操縱盤上的檢查表夾。[工程師席近照](https://www.flickr.com/photos/swfphotos/7296917410/)用於比對斜面、直立灰板、三組藍色控制件及右側壓力表。保留與 707 不同的操縱盤輪廓、油門握把及後段操作台。
- [達美 N518DA 客艙實拍](https://www.flickr.com/photos/28042007%40N07/3290455475/)提供深藍座椅、頂部矩形燈與行李櫃比例。以立體接縫代替布紋。照片中打開的櫃蓋在模型預設收起，右側一扇可翻動。本站機型以客運艙展示，未重現貨運改裝。

## Douglas DC-9-30 · dc9

- [道格拉斯 DC-9 機場規劃資料，PDF 第 24、31 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf#page=24)以系列內的 DC-9-32 為配置依據，取 33 吋排距。左二右三，走道中心偏左，駕駛艙只有兩個常設工作席。
- [Midwest Express DC-9-30 駕駛艙](https://www.flickr.com/photos/kb2qqm/4278499228/)用來定位三片前窗、帶夾板的操縱盤、雙發圓表和推力桿。[西北航空 DC-9-40 彩色照片](https://commons.wikimedia.org/wiki/File:DC-9_Cockpit.jpg)補充藍綠面板配色。配平雙握柄輪廓另參照下節 MD 系列照片，早期型細部與行程仍有不確定性。
- [達美飛行博物館保存的 1965 年道格拉斯型錄，第 5–6 頁](https://deltamuseum.org/docs/site/aircraft-pages/delta-aircraft/douglas_dc-9_brochure1965.pdf#page=5)可見暖橘椅面、淺色側板、開放置物架和椅背餐桌。這裡採早期家族的設計語彙，未按 Midwest Express 的實際客席編排。

## McDonnell Douglas MD-82 · md80

- [MD-80 機場規劃資料，PDF 第 15、17 頁](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD80.pdf#page=17)提供機身截面及客席配置。採 32 吋經濟艙排距，前艙大座椅的排距依截段空間估算。
- [SAS LN-ROT 飛行中照片](https://commons.wikimedia.org/wiki/File:ARNOSD5_(4679033164).jpg)、[MD-82 儀表實拍](https://www.flickr.com/photos/swfphotos/7315964048/)和[N223AA 駕駛艙](https://www.flickr.com/photos/perspectivephotography/2940125444)可見不同批次與改裝差異。選灰色面板、左右電子姿態及航向顯示器搭配中央類比儀表，保留反推小桿、推力桿端鈕和鍵盤。依[前中央台照片與編號 9、10 說明](https://www.hilmerby.com/md80/md_pedfwd.html)將縱向配平做成左側同步雙握柄。無線電、控制顯示單元數量及位置有簡化。
- [N223AA 客艙](https://www.flickr.com/photos/perspectivephotography/2933051416/)作為兩級艙依據。前段是寬扶手、深色包覆頭枕與成對座椅，隔板前設衣架，後段改偏置走道。頂燈、櫃蓋與座椅分區取照片可辨的形狀。

## BAC／Aérospatiale Concorde 102 · concorde

- [Heritage Concorde 機體尺寸](https://www.heritageconcorde.com/airframe-dimensions)提供客艙斷面、門寬與高度。[機身窗結構](https://www.heritageconcorde.com/concorde-fuselage-windows)配合[搭乘記錄的窗孔尺寸](https://medium.com/theaerodrome/i-flew-first-class-at-mach-2-e7e008e687e4)，將可視孔近似為 102 × 178 mm，窗距另按側壁比例估計。
- [Heritage Concorde 駕駛艙](https://www.heritageconcorde.com/flightdeck-detail)與[英航協和號主板及工程師台照片](https://www.flyian.net/cockpit/pits/conc.htm)顯示黑色雙峰操縱盤、四支短推力桿、四列發動機指示、頂部紅柄及右後長台。模型另設油箱小表群和左側條紋配平輪，配平輪固定，未重建燃油轉移系統。依[機鼻與風擋操作資料](https://www.heritageconcorde.com/nose-and-visor-operations)用 `nose` 帶動前窗外框，簡化實機分段收放與檔位。無襟翼桿，操縱盤輸出滾轉與俯仰，外部升降副翼混控由檢視器處理。
- [Jetliner Cabins 的協和號內裝年表，第 3、6 頁](https://jetlinercabins.com/pdf/jlc_ConcordeTimelines.pdf#page=3)用於比對英航後期藍色椅面、深色圓頭枕和低矮行李櫃。取約 38 吋的展示排距。前隔板的七段馬赫數固定顯示 2.00。

## 操作與驗證範圍

照片、型錄和剖面僅供量比與辨認，未擷取貼圖。外殼、窗框、座墊、織帶、儀表及操作件均以幾何構成。相同座排沿縱向實例化。前窗和側窗保留通孔，沒有用黑色面片封窗。駕駛艙與客艙分別自成一段，窗柱斜率、座軌、櫃體深度、門框和控制件行程均為教學近似。

- 第一個視角是機長席，第六個進入客艙。兩側操縱盤以轉動及前後位移表達兩軸操作，踏板反向聯動。推力桿成組動作，起落架、頂板儀表電源與照明開關提供局部連動。兩架波音及兩架道格拉斯另有配平、襟翼和擾流板。
- 五型左前門均接 `cabin_doors`，以外移兼前移展示開口，省略解鎖、塞式門內收及連桿。四架亞音速機各有一張活動椅背桌，727 與 MD-82 另設一扇可動行李櫃蓋。
- 姿態、航向與逐具引擎儀表提供動態繪製位置。其餘刻度、告警窗、工程師系統圖與大部分旋鈕為靜態辨識細節，不具實機操作或訓練功能。

整合端可用下列命令重建及檢查。分工作業在獨立暫存根目錄驗證，另用射線檢查各視角背面、儀表中心、舷窗中心及兩側窗柱。

```powershell
python tools/archive_interiors.py b707 b727 dc9 md80 concorde
blender -b -t 2 --python-exit-code 1 -P tools/check_executive_interiors.py -- b707 b727 dc9 md80 concorde
```

## v515 各型對照

[波音 D6-58322](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf) 的 707-120B、-320、-420、-320B、-320C 表與 [D6-58324](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf) 的 727-100、-100C、-200 與 Advanced 表提供主要幾何及艙內剖面。按實機照片比對，型別尾碼含客戶代號。對照不同年代拍攝的照片時須考慮改裝、塗裝和消音套件。

| 網站 ID | 顯示型號 | 代表動力 | 獨立艙內場景 | 實機參照 |
|---|---|---|---|---|
| b701 | 707-120 | Pratt & Whitney JT3C-6 | 3 排 2＋2、2 排 3＋3 | [707-121](https://commons.wikimedia.org/wiki/File:Boeing_707-121,_Pan_Am_JP6888703.jpg) |
| b701b | 707-120B | Pratt & Whitney JT3D-1 | 5 排 3＋3 | [707-131B](https://commons.wikimedia.org/wiki/File:Boeing_707-131B,_Trans_World_Airlines_%28TWA%29_JP5932450.jpg) |
| b702 | 707-220 | Pratt & Whitney JT4A-3 | 5 排 3＋3 | [707-227](https://commons.wikimedia.org/wiki/File:Boeing_707-227_9Y-TDQ_BWIA_MIA_17.04.72_edited-3.jpg) |
| b703 | 707-320 | Pratt & Whitney JT4A-11 | 3 排 2＋2、2 排 3＋3 | [707-328](https://commons.wikimedia.org/wiki/File:Air_France_Boeing_707-328_%28cropped%29.jpg) |
| b707 | 707-320B | Pratt & Whitney JT3D-3B | 5 排 3＋3 | [707-321B](https://commons.wikimedia.org/wiki/File:Boeing_707-321B,_Pan_American_World_Airways_-_Pan_Am_AN0938388.jpg) |
| b703c | 707-320C | Pratt & Whitney JT3D-7 | 5 排 3＋3 | [707-321C](https://commons.wikimedia.org/wiki/File:Ecuatoriana_Boeing_707-321C_Hoppe.jpg) |
| b704 | 707-420 | Rolls-Royce Conway RCo.12 | 3 排 2＋2、2 排 3＋3 | [707-420](https://commons.wikimedia.org/wiki/File:BEA_Airtours_707-400_%28cropped%29.jpg) |
| b721 | 727-100 | Pratt & Whitney JT8D-7 | 5 排 3＋3 | [727-22](https://commons.wikimedia.org/wiki/File:Boeing_727-22,_United_Airlines_AN0224285.jpg) |
| b721c | 727-100C | Pratt & Whitney JT8D-7 | 5 排 3＋3 | [727-25C](https://commons.wikimedia.org/wiki/File:Boeing_727-25C,_FedEx_JP110728.jpg) |
| b721qc | 727-100QC | Pratt & Whitney JT8D-9 | 5 排 3＋3 | [727-30C](https://commons.wikimedia.org/wiki/File:Lufthansa_Boeing_727-30C_Fitzgerald.jpg)、[快換操作](https://commons.wikimedia.org/wiki/File:Boeing_727-30_Quick-Change,_b%29_loading_passenger_seat_pallets_F147-14-b.jpg) |
| b727 | 727-200 | Pratt & Whitney JT8D-9 | 6 排 3＋3 | [727-284](https://commons.wikimedia.org/wiki/File:Boeing_727-284,_Olympic_AN0200668.jpg) |
| b722a | 727-200 Advanced | Pratt & Whitney JT8D-15 | 6 排 3＋3 | [727-247 Advanced](https://commons.wikimedia.org/wiki/File:Boeing_727-247-Adv,_Delta_Air_Lines_AN0200778.jpg) |
| b722f | 727-200F Advanced | Pratt & Whitney JT8D-17A | 貨盤、網繩、側鎖與滾輪 | [727-2S2F](https://commons.wikimedia.org/wiki/File:Federal_Express_Boeing_727-2S2F_N203FE_%28cn_22925-1819%29_%22Jonathan%22._%284210437848%29.jpg) |

- 座艙依系列共用基本結構，四發／三發分開製作。對照 [707-123B 操縱台](https://commons.wikimedia.org/wiki/File:Boeing_707-123_B_%281959%29_Cockpit.jpg)、[727 飛航工程師席](https://commons.wikimedia.org/wiki/File:B727_Flight_Engineer's_Station_%287296917410%29.jpg) 搭配保存機照片。兩型均有雙操縱盤、中央台、頂板、工程師席與系統台。網頁另加一個手輪視角，共 17 個檢視位置。第六個視角為客艙或主貨艙。
- 獨立內裝、外觀模型內的局部可動設備及規格表的整機載客量是三種不同範圍。樣艙件數、排距、配色、駕駛艙儀表標線與開關布局均為示例。共用的風擋、駕駛艙及翼尖照片附系列說明。-100QC 搭配 -30C 外型參照及兩張裝卸照，托盤地板固定，沒有模擬全機換裝。
- 727-100C、-100QC 的年表顯示 -100 首飛年。-100QC 的裝卸方式可對照 [1966 年報導](https://time.com/archive/6834242/transportation-this-strip-is-necessary/)。-200 Advanced 採 [1972 年首飛紀錄](https://www.fzt.haw-hamburg.de/pers/Scholz/arbeiten/TextCheema.pdf#page=75) 與規劃表高重量選配欄，-200F 採 [FedEx 的 1983 年機隊資料](https://s21.q4cdn.com/665674268/files/doc_financials/annual/1983/1983annualreport.pdf#page=15) 和原廠貨機實拍。貨盤是示例裝載，貨網固定於托盤，地板有止擋與導軌。

## v517｜機體對位與近看重點

依上表各次型實拍比對。門站位以機鼻向後的公尺數計，下面列中心站位，門寬另計。機場規劃圖沒有提供每道門的完整機構圖與每個營運人的客艙選裝單，以下為選定構型。

| 構型 | 對位與檢查重點 |
|---|---|
| 707-120、-120B、-220 | 參照 [D6-58322 §2.7](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/707.pdf#page=26) 的短機身。左前門 5.03、左後門 34.19，右側服務門 7.59、32.89，右下前貨門 10.77，門內移後沿內軌後滑。-120 以兩種座距分段，-120B、-220 保留各自的引擎與客艙配色。|
| 707-320、-420 | 左後門 36.22、右後門 34.92，前 3 排為 2＋2，後 2 排為 3＋3，取一段客艙展示。分別使用 JT4A 與 Conway 的外形。|
| 707-320B、-320C | 左後門 36.20。-320C 左側主貨門中心 10.67，開口 3.40 × 2.31，獨立掛載 6 個窗位，機翼後另有一對出口。|
| 727-100、-100C、-100QC | [D6-58324 §2.7](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/727.pdf#page=31) 短機身右服務門 13.40，左右後段不另開客門，尾梯加止滑條。兩種轉換型上掀主貨門 3.40 × 2.18。QC 另有托盤止擋。|
| 727-200、-200 Advanced | 右服務門 6.78，兩側後門 29.60，右下貨艙門 11.68、27.20。重新放樣三段襟翼，固定上唇和下方滑軌行程分開。|
| 727-200F Advanced | 原廠全貨示例。維持無客窗，前段大貨門開口參照 100C，燈具向內移，兩側框架跟隨機身曲率。貨物、繫網及地板滾輪為裝載示例。|

兩系列使用本站設計的時代風格藍金飾線。玻璃厚度、雨刷、輪轂螺栓及標記、管線走向、艙門與襟翼曲線、儀表弧線與內裝顏色皆為教學近似，不能視為特定註冊機的原廠漆圖或維修資料。

### 最終匯出檢查表

客窗以外側玻璃計，包含活動主貨門的窗位，不計駕駛艙或客門小窗。每型另有 10 片駕駛艙玻璃。開孔數是壓力殼網格的邊界環，包含門及輪艙等開口。外部和內部是檢視器姿態樣本，最後一欄為獨立的零件掃描次數，不能視為單一部件有相同數量的角度。

| 機型 ID | 客窗 | 翼區及附加出口 | 開孔 | 活動維修罩 | 外部 | 內部 | 零件掃描 |
|---|---:|---:|---:|---:|---:|---:|---:|
| b701 | 100 | 4 | 9 | 8 | 374 | 90 | 13118 |
| b701b | 100 | 4 | 9 | 8 | 374 | 90 | 15294 |
| b702 | 100 | 4 | 9 | 8 | 374 | 90 | 13118 |
| b703 | 108 | 4 | 9 | 8 | 374 | 90 | 13118 |
| b707 | 108 | 4 | 9 | 8 | 374 | 90 | 15294 |
| b703c | 107 | 6 | 10 | 8 | 430 | 90 | 15959 |
| b704 | 108 | 4 | 9 | 8 | 374 | 90 | 13118 |
| b721 | 70 | 4 | 7 | 4 | 382 | 100 | 14420 |
| b721c | 69 | 4 | 8 | 4 | 438 | 100 | 14521 |
| b721qc | 69 | 4 | 8 | 4 | 438 | 100 | 14521 |
| b727 | 86 | 4 | 9 | 4 | 382 | 100 | 14824 |
| b722a | 86 | 4 | 9 | 4 | 382 | 100 | 14824 |
| b722f | 0 | 0 | 8 | 4 | 422 | 90 | 14319 |
| 合計 | 1,111 | 50 | 113 | 80 | 5,118 | 1,220 | 186,448 |

既有接觸為襟翼滑軌與後罩、導軌和翼盒、尾翼根部與軸套、支柱及輪軸、鉸鏈和反推支架等機械連接。抽樣目的在於找出額外碰撞，未涵蓋任意同時操作或每個觀看角度。

## DC-9 五系列 · v519

同一系列可有不同重量、引擎和座椅選項。表中採用[波音保存的 DC-9 機場規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf#page=13)第 2 節，一般配置見 PDF 第 13–17 頁、離地尺寸見第 18–22 頁，座位和剖面見第 23–26、31 頁。下表按機長、翼展、軸距列公尺值。每個連結直達該次型的實機照片。

| 圖鑑系列／示範次型 | 長 × 展 | 軸距 | JT8D | 檢查重點 |
|---|---|---|---|---|
| -10 [N300ME，-15](https://commons.wikimedia.org/wiki/File:Douglas_DC-9-15_N300ME_Midwest_Expr_TOR_21.09.99R_edited-5.jpg) | 31.82 × 27.25 | 13.32 | -7 | 前緣連續無縫翼，單側一個翼上出口，左翼尖紅燈 |
| -20 [SE-DBR，-21](https://commons.wikimedia.org/wiki/File:SAS_DC-9-21_SE-DBR.jpg) | 31.82 × 28.44 | 13.32 | -11 | 機身與前型等長，翼展增加 1.19 m，前緣有可伸出的縫翼 |
| -30 [N940ML，-32](https://commons.wikimedia.org/wiki/File:Douglas_DC-9-32_%28c-n_47102,_N940ML%29_1988-05-15_Andre_Gerwing_Collection_ID_011184.jpg) | 36.37 × 28.44 | 16.22 | -9 | 每側兩個翼上出口。圖鑑另收錄 MM62012，展架不計入輪組 |
| -40 [SAS，-41](https://commons.wikimedia.org/wiki/File:McDonnell_Douglas_DC-9-41,_Scandinavian_Airlines_-_SAS_AN0452558.jpg) | 38.28 × 28.44 | 17.10 | -11 | 在翼前、翼後分別加長，重排艙門與窗列 |
| -50 [N406EA，-51](https://commons.wikimedia.org/wiki/File:Douglas_DC-9-51_N406EA_EAL_DCA_26.06.82_edited-2.jpg) | 40.72 × 28.45 | 18.57 | -17 | 機鼻導流片、前輪擋水板、[反推安裝角](https://en.wikipedia.org/wiki/McDonnell_Douglas_DC-9#Series_50)與長機身 |

- [DC-9-40 儀表台](https://commons.wikimedia.org/wiki/File:DC-9_Cockpit.jpg)用於五型雙人座艙的共同基準。保留雙發儀表刻度、雙操縱盤、推力台與手輪。-15 省去縫翼指示。每型有 15 個固定機位，檢視器另補手輪近景。儀表、桿位和聯鎖供機構示範。
- [北歐航空早期客艙](https://commons.wikimedia.org/wiki/File:SAS_DC-9,_interior_of_cabin.jpg)可見開架和白色椅背頭巾。-51 用[另一架 -32CF 的內裝照片](https://commons.wikimedia.org/wiki/File:Douglas_DC-9-32CF_Airliner_Interior_EASM_4Feb2010_%2814611154213%29.jpg)對照封閉式行李櫃。圖說標明借用。全機展示段與獨立近看各用 4 至 6 排。座距、配色、設備細節和腰線採展示配置，未依特定機籍逐座還原。
- 圖片授權及作者見[照片清單](../../assets/reference/ATTRIBUTION.md)。機身與翼面標示採自訂藍金塗裝，不使用業者商標。

### DC-9 第二輪校正 · v520

[波音保存的原廠機場規劃圖](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC9.pdf)第 2.2、2.3、2.7 節是比例依據。下表是模型靜態站位的目標值，單位為公尺。採各型離地高度範圍內的代表值，地面載重、輪胎及支柱壓縮量會影響實機高度。

| 代表機型 | 機翼外端 G | 平尾外端 H | 發動機軸線 J |
|---|---:|---:|---:|
| -15 | 2.255 | 7.50 | 2.96 |
| -21 | 2.347 | 7.45 | 2.96 |
| -32 | 2.257 | 7.50 | 2.96 |
| -41 | 2.250 | 7.65 | 3.15 |
| -51 | 2.249 | 7.75 | 3.15 |

- [FAA 的 DC-9-31 引擎解說](https://www.faa.gov/lessons_learned/transport_airplane/accidents/N1335U)及 [NASA 反推作動器整流罩資料](https://ntrs.nasa.gov/api/citations/19830003881/downloads/19830003881.pdf)用於理解 JT8D 短艙與反推構造。罩內肋條跟著門片走，外側作動器罩留在機體，-51 保留傾角。油管、接頭、固定件和煞車疊片為示意配置，無維修級尺寸。
- 主翼上方用展向及弦向兩段收斂銜接輪井。內側前緣縫翼和整流罩留有行程。主輪煞車留在輪軸，輪轂隨輪胎轉。行李艙內設隔網，前門內側加踏面與扶手固定座。
- 參照上列 -40 座艙照片修訂圓形備用姿態儀、動力儀表、雙側燈列及中央設備。-41、-51 以後期綠色導航面板示意，非所有機籍的出廠選配。刻字、燈列、導航按鍵和機上服務設備為靜態造型。客艙閱讀燈與服務面板依展示段座距定位。獨立內裝展示五型各自的座椅、置物架與廚房細節。

## MD-80 與 MD-90 · v521

機身站位由鼻端起算。採用 Boeing 的 [MD-80 系列規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD80.pdf#page=10) 和 [MD-90 規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD90.pdf#page=16) 第 2.1–2.7 節。下表的外廓為機長 × 翼展 × 建模高度，單位為公尺。各架的照片用於定位外觀，模型採用無航空公司標誌的示範塗裝。照片所示機籍與座艙示例不一定相同。

| 模型 | 外廓、軸距 | 外觀參考及構型 | 駕駛艙和客艙展示 |
|---|---|---|---|
| md81 | 45.06 × 32.85 × 9.11，22.05 | [SAS OY-KHN](https://commons.wikimedia.org/wiki/File:Sas.md-81.oy-khn.arp.jpg)，JT8D-209 | 類比飛行儀表、2+3，展示段座距 33 吋 |
| md80 | 45.06 × 32.85 × 9.11，22.05 | [Alitalia I-DANW](https://commons.wikimedia.org/wiki/File:Alitalia.md-82.i-danw.arp.jpg)，JT8D-217 | MD-82 保留舊網址。電子儀表選配，2+2 和 2+3，經濟艙段 32 吋 |
| md83 | 45.06 × 32.85 × 9.11，22.05 | [Spanair EC-FXA](https://commons.wikimedia.org/wiki/File:McDonnell_Douglas_MD-83_%28DC-9-83%29_-_Spanair_-_EC-FXA_-_LEMD_-_20050305.jpg)，JT8D-219 | 傳統儀表、2+3、33 吋，副油箱防護隔板示意，選用 28.7 m³ 貨艙版 |
| md87 | 39.75 × 32.85 × 9.40，19.18 | [Iberia](https://commons.wikimedia.org/wiki/File:MD-_87_Iberia.jpg)，JT8D-217C，後段服務門省略、36 吋後貨艙門、加高尾冠 | 電子儀表、2+3、31 吋 |
| md88 | 45.06 × 32.85 × 9.11，22.05 | [Delta N991DL](https://commons.wikimedia.org/wiki/File:Delta_Air_Lines_MD-88_N991DL_KCMH.JPG)，JT8D-219 | 電子儀表、2+3、32 吋，重量按標準油箱。4,720 km 引用另配副油箱的航程範例 |
| md90 | 46.50 × 32.87 × 9.40，23.52 | [Delta N935DN](https://commons.wikimedia.org/wiki/File:N935DN_-_McDonnell_Douglas_MD-90-30_-_Delta_Air_Lines_%2831936328950%29.jpg)，V2525-D5、滑套反推 | 電子飛行及引擎儀表。[原廠 2.4.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/MD90.pdf#page=19) 前三排 36 吋、共 12 席，再接 32 吋經濟艙段。完整範例 158 席，航程按 153 人 |

- 共用與分型。長機身四型有相同的承力幾何，僅看外廓不足以辨認晚期 -82 與 -88。-87 分別縮短翼盒前後段，保持兩對翼上出口，尾部窗距按實拍調整。-90 的進氣口、吊架、短艙和反推另建。JT8D 與 V2500 分別作上下反推門及後移露出導流葉柵，參照 [NTSB Operations Group 報告](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=.PDF&FileName=Operations+Group+Chairman%27s+Factual+Report-Master.PDF&ID=40440475#page=17)。
- 實拍對照。[Zagros MD-83](https://commons.wikimedia.org/wiki/File:Cockpit_of_a_Zagros_Airlines_McDonnell_Douglas_MD-83.jpg)、[SAS MD-82](https://commons.wikimedia.org/wiki/File:ARNOSD6_%284678401597%29.jpg)、[MD-90 飛行甲板](https://commons.wikimedia.org/wiki/File:MD-90_Flight_Deck.jpg)、[MD-90 開罩](https://commons.wikimedia.org/wiki/File:Air-ftd-md90-02-ar-8.jpg)、[Super 80 客艙](https://commons.wikimedia.org/wiki/File:Super_80_Main_Cabin_%283970228297%29.jpg)。同系列照片在圖說標明，詳見[作者與授權](../../assets/reference/ATTRIBUTION.md)。補充性能條件見 [MD-80](https://en.wikipedia.org/wiki/McDonnell_Douglas_MD-80#Specifications)、[MD-90](https://en.wikipedia.org/wiki/McDonnell_Douglas_MD-90#Specifications)。
- 原廠圖以配置與尺寸為主。座艙按儀表世代選一種代表配置，客艙只建展示段。管路、鉸鏈、窗距、部分貨艙站位、燈具與塗裝為近似，儀表刻字及部分按鍵採靜態細節。使用者可操作機構的抽樣測試無法涵蓋所有連續姿態。

### 六型近照與網格複查 · v522

以 [Aircraft Recognition Guide](https://www.aircraftrecognitionguide.com/douglas-dc-9-mcdonnell-douglas-md-80-md-90)、上表實拍、波音機場規劃圖及 [MD-90 反推照片](https://www.jetphotos.com/photo/7118848) 交叉檢視。機身等長的四型保留實機共通的主翼和基本短艙外廓。雷達罩塗裝、尾錐改裝、電子儀表和座椅屬所選範例，不能單憑其中一項辨認所有機籍。部分艙內參考同系列實拍。

| 機型 | 機外檢查重點 | 艙內展示段 | 行程抽樣 |
|---|---|---|---:|
| MD-81 | 早期尖尾錐。上表 SAS 照片有後期尾錐，僅對照窗列及機身 | 圓表、布質頭枕套、六排 2+3 | 12,389 |
| MD-82 | 深色鼻罩尖端收口及前輪艙避讓 | 電子飛行儀表、前兩排 2+2 再四排 2+3 | 12,389 |
| MD-83 | 後部貨艙副油箱隔板與門片 | 傳統儀表、雷達距離環、六排 2+3 | 12,389 |
| MD-87 | 短機身、高尾冠與加長短艙邊條 | 圓形備用姿態儀、五排 2+3 | 12,147 |
| MD-88 | 腰線、翼尖與主輪細節 | 雙列指示燈、側翼頭枕、六排 2+3 | 12,389 |
| MD-90-30 | V2500 短邊條跟隨反推滑套 | 圓形備用姿態儀、雙列引擎表、雙 CDU、三排 2+2 再三排 2+3 | 12,099 |

- 依 [MD-90 駕駛艙照片](https://commons.wikimedia.org/wiki/File:MD-90_Flight_Deck.jpg) 排列中央引擎表及右側輔助面板。CMD 為展示推力指令百分比，未模擬排氣溫度、滑油或燃油量的讀值以短橫線表示。艙內展示、鉸鏈間隙與短艙邊條尺寸皆為教學近似。
- 實際匯出的 12 份網格共 3,567,093 個索引三角面，逐面檢查未見壓縮造成的退化。共 73,802 次行程抽樣，另以站內矩陣掃描 1,476 個機體及 600 個艙內姿態。原有的軸、導軌、手柄座和開關接點等固定接合保留，未遇新增意外干涉。無法排除未抽樣的組合動作。

## 747 Classic v523

以 [波音四型輪廓與各型尺寸](https://www.boeing.com/content/dam/boeing/v2/company/startupboeing/historical/747-100_-200_-300_-SP_passenger.pdf) 頁 1–5 對照主翼、短艙、駝峰、輪距和機尾。引擎、重量及三艙等座數取自[同書第 19 頁](https://www.boeing.com/content/dam/boeing/v2/company/startupboeing/historical/747-100_-200_-300_-SP_passenger.pdf#page=19)的客運範例。另查 [747 系列辨識](https://www.aircraftrecognitionguide.com/boeing-747)、[747SP 規格](https://www.747sp.com/747sp-specifications/) 和 [SP 開發沿革](https://www.747sp.com/story-b747sp/)。實機照片及授權詳見 [圖庫紀錄](../../assets/reference/ATTRIBUTION.md)。

|型號與外觀實拍|長 × 展 × 高（公尺）|選用 JT9D、原廠範例座數|模型的辨識點與內裝選擇|
|---|---|---|---|
|[747-100 泛美](https://commons.wikimedia.org/wiki/File:Boeing_747-100_(Pan_Am)_(8664189574).jpg)|70.66 × 59.64 × 19.58|-7A，366|早期三窗短上層，圓錶組、螺旋梯、上層交誼廳和吧台|
|[747-206B 荷航](https://commons.wikimedia.org/wiki/File:Boeing_747-206B,_KLM_Royal_Dutch_Airlines_JP6103354.jpg)|70.66 × 59.64 × 19.58|-7R4G2，366|以客運 -200B 為代表。十窗短上層、帶狀引擎儀表組、螺旋梯及上層雙人座。部分 -100 也有十窗|
|[747-300 瑞航](https://commons.wikimedia.org/wiki/File:Swissair_Boeing_747-300_at_Zurich_Airport_in_May_1985_version2.jpg)|70.66 × 59.64 × 19.58|-7R4G2，400|延長駝峰、上層中段兩側出口和後方直梯，上層 52 席。輔助模式窗為示例|
|[747SP 伊朗航空](https://commons.wikimedia.org/wiki/File:Iran_Air_747SP_at_LHR_(24030737462).jpg)|56.31 × 59.64 × 19.94|-7J，276|前後機身分別縮短、四對主艙門、25.22 m 平尾、加高垂尾、單片後緣襟翼、上層短客艙及附加時鐘|

### 展示方式與限制

- 外觀內嵌客艙為剖段，獨立內裝的主艙依表格順序展示 7、8、9、6 排，3+4+3 雙走道。上層與主艙在內裝場景用開口、踏梯及平台銜接。早期交誼廳與表列三艙等配置是不同時期範例。三人駕駛艙參考 [PH-BUK](https://commons.wikimedia.org/wiki/File:Cockpit_of_Boeing_747-200_%28PH-BUK%29_at_Aviodrome_Lelystad.JPG)、[工程師席](https://commons.wikimedia.org/wiki/File:B747-200SF_FE_Panel.JPG)，內裝亦參考 [SAS 747 照片](https://commons.wikimedia.org/wiki/File:SAS_Boeing_747-B_Huge_Viking_Interior_of_cabin_%28cropped%29.jpg)。舊型儀表、座椅、飾帶和設備位置為年代示例，不能按這些照片推定各機號的特定改裝。旋鈕、線路及部分儀表為靜態。
- 同系列保留共同翼型、前段機鼻、駕駛儀表零件及轉向與反推操作邏輯。四型另定窗列、駝峰或尾段、色帶、艙內站位與設備。SP 使用四組單片後緣襟翼，省去八條長整流罩。長身型有十二組後緣動件和八組滑軌整流罩。機腹主輪的多段伸縮和水平保持為可見運動近似，支柱內部、角度曲線、襟翼連桿、輪架及反推時序不作維修或飛行依據。
- 以壓縮後的實際頂點和索引比對，同時忽略名稱、材質與顏色後，四型外部、駕駛艙和客艙各有四組不同幾何簽章。原有共用元件保留。舷窗、風擋框、門上條紋、艙門開口、機身三角形繞序及角度檢查見 check_classic747.py。動作檢查屬抽樣，不能排除所有未測的連續設定組合。

### 四型逐架精修 v524

[波音客艙規劃圖第 6 至 8 頁](https://www.boeing.com/content/dam/boeing/v2/company/startupboeing/historical/747-100_-200_-300_-SP_passenger.pdf#page=6)列出多種選配。這批選用下列四種代表內裝，機身顏色為本站示意。翼型、駕駛艙基本結構及同系統操縱件仍共用，座椅外形、頭靠、開口和工程師席細節分型處理。

|機型|獨立內裝上層|特別檢查|
|---|---|---|
|747-100|對坐沙發八席、圓角桌、吧台與腳踏桿|三窗駝峰與螺旋梯，桌面與沙發之間留空|
|747-200B|14 席頭等艙，左三排右四排雙座，排距 62 吋|前後錯排、扶手之間 53.9 公分|
|747-300|52 席商務艙，2+3，排距 38 吋|中段留出橫向通道，後移直梯，增加上層出口視角，扶手之間 51.3 公分|
|747SP|27 席商務艙，3+2，排距 38 吋|五排三座與六排雙座，扶手之間 51.3 公分。螺旋梯另參考[實機內裝](https://samchui.com/2019/10/13/flying-on-a-vip-boeing-747-sp/)，該機已改裝，沒有沿用其 VIP 座位|

走道數字為模型量測值。外觀內嵌區段與獨立內裝共用本型的椅組或沙發輪廓，外觀不重複裝入完整內裝。自動駕駛讀數、麥克風、慣導面板、頂板及工程師席部分設備供辨識，沒有模擬整套航電。

機身再加密截面，分離上下方向舵及左右內外升降舵的轉軸。進氣唇、風扇、整流錐、內襯及排氣段分開建模，整流罩鎖扣隨罩移動。扇葉使用 [NASA 收錄 JT9D 技術報告](https://ntrs.nasa.gov/api/citations/19800016837/downloads/19800016837.pdf?attachment=true#page=9)的早期 -3A／-7 參考形式，46 片扭轉葉片配兩道阻尼凸台。未分別確證 -7A、-7J 和 -7R4G2 的葉型與片數，不能用展示模型辨識特定引擎批號。

## DC-10-10 / DC-10-40 · v525

[原廠 DC-10 機場規劃手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/DC10.pdf#page=10) 的 PDF 頁 10 是重量和客位表，頁 12–13、16–17 是兩型外形，頁 18–19 是地面姿態，頁 20 起列出客艙選配。尺寸以公尺、重量以公斤記錄。兩型主輪距 10.67、軸距 22.07、機身寬 6.02。-40 表中空重 270,213 磅是 JT9D-59A 的數值，依註減 515 磅再換算，JT9D-20 約 122,333 公斤。[NASA 表 2](https://ntrs.nasa.gov/api/citations/19780002092/downloads/19780002092.pdf#page=15) 是選用發動機的海平面靜推力基準。航程採[機型資料的典型載重值](https://en.wikipedia.org/wiki/McDonnell_Douglas_DC-10)，不同載重與油箱會改變航程。

| 項目 | dc1010 | dc1040 |
|---|---|---|
| 長 × 展 × 高 | 55.55 × 47.35 × 17.53 | 55.54 × 50.39 × 17.55 |
| 客機 MTOW、原廠座位範例 | 195,045、270 席 | 251,744、255 席 |
| 引擎與推力指示 | GE CF6-6D、40,100 lbf、N1 | 普惠 JT9D-20、49,400 lbf、EPR |
| 引擎細部 | 短風扇罩，尾管外徑較平均 | 翼下搭架與套筒加長，尾部進氣口與風扇段外擴 |
| 主架 | 兩組四輪主架，無中央輪艙 | 兩組四輪主架，另有前收雙輪中央架 |
| 客艙展示 | 2+4+2、34 吋、8 排、64 席，橫向椅背襯墊 | 2+5+2、32 吋、9 排、81 席，深藍直紋、側墊、白色椅巾 |

- -10 的機首、客門分隔及 GE 後段分別參照 [N119AA](https://commons.wikimedia.org/wiki/File:N119AA_DC-10-10_American_Airlines_ORD_24DEC86_%2812714457895%29.jpg)、[N161AA](https://commons.wikimedia.org/wiki/File:American_Airlines_DC-10-10_%28N161AA_162_46942%29_%289477383754%29.jpg)、[N103AA](https://commons.wikimedia.org/wiki/File:N103AA_American_DC-10-10_at_KSFO.jpg)。[N450AX](https://commons.wikimedia.org/wiki/File:McDonnell_Douglas_DC-10-10_N450AX_T-910_flight_deck.JPG) 已改裝為消防機，用來比對駕駛艙。
- -40 選用[西北航空歷史中心](https://northwestairlineshistory.org/aircraft-mcdonnell-douglas-dc10/)的長程構型。比對[西北東方航空側視](https://commons.wikimedia.org/wiki/File:Northwest_Orient_DC-10-40_%286142354648%29.jpg)及[西北航空斜前視](https://commons.wikimedia.org/wiki/File:McDonnell_Douglas_DC-10-40,_Northwest_Airlines_JP6455468.jpg)。[N141US](https://www.planespotter.org/?aid=13005&app=aircraft&pid=view) 可核對首飛年份。[OH-LHA](https://commons.wikimedia.org/wiki/File:DC10_OH-LHA_cockpit.jpg) 是 -30，僅用於三人座艙共通配置。各張原照的作者與授權見[來源清單](../../assets/reference/ATTRIBUTION.md)。
- 兩款共用壓力艙基本斷面、機組位置、操縱盤與部分工程師面板。另建三發短艙剖面、尾管、引擎儀表標記、工程師席燈列、機腹、客窗分段、腰線及客艙。保留原有 dc10 的 -30 機體。前後客門的色帶跟隨活動面，翼面和腹部從實際收放行程檢驗。
- 座距和內裝是分段示例，機身內另展示五排。機身條紋不含航空公司商標。客窗封堵位置、扇葉數、支管細節、工程師面板、6.4 度輪架俯仰、引擎表針讀數和開關行程有示意成分，不能當成特定註冊號的維修或飛行資料。

### DC-10 第二輪 v526

- [DC-10-40 飛航手冊，第 197 頁](https://randomflightdatabase.fr/docs/Manuel%20Aviation/DC10/dc10fcom1976.pdf#page=197) 和 [DC-10-10 調查附件](https://news.ncac.mn/uploads/bookSubject/2022-08/6306e5c49c368.pdf#page=157) 供分段舵面構型比對。兩組方向舵各有第二條鉸鏈，升降舵每側兩片。模型以同一組輸入帶動，前後段 19° 加 11°、升降舵 22° 為展示行程，未模擬液壓冗餘、空速限制或失效模式。
- 對照兩型原廠外形圖及上列實拍，修整機鼻、雷達罩接縫、風擋雨刷、尾發動機進氣道與機背過渡，保留各自的 CF6／JT9D 罩體、管線和機身色帶。支座與安裝面為裝配交接。管路、貨艙燈、導軌、起落架線束依可見結構示意。
- 參照 [2000 年 DC-10-40D 實拍](https://commons.wikimedia.org/wiki/File:DC10cockpit.jpg) 修整中央顯示、起落架選擇器和三發機組佈局。-40D 僅供同系列對照。保留西北航空 JT9D-20 示意機，與原有 -30 參考照分開標註。-10 有三組輪燈，-40 另有中央輪燈。面板刻字、開關、廚房抽屜與烤箱為靜態細節。
- 客艙分段保留各自座位與間距。分開建模橫向襯墊與縱向滾邊、頭枕、單旋鈕和雙按鍵扶手。下艙廚房採兩種不同設備配置展示選配差異。面料及廚房設備不代表某一特定航班或機號。
