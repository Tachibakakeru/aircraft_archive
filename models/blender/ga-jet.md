# 六型噴射機的雙艙模型

由 `tools/ga_interiors.py` 呼叫 [ga_jet.py](../../tools/ga_jet.py)。座標為公尺制，右方 +X、上方 +Y、機尾 +Z。所有座椅、設備、窗框與織帶均以幾何建構，照片只用來核對形狀和位置。下表的寬與高採用公開客艙尺寸，模型的艙段長、窗距、椅距、駕駛艙截面、操縱行程和視點由圖像推估。座位數只計入實際建出的展示位置，含兩張前座。

| 機型 | 客艙寬 × 高（m） | 展示位置 | 鏡位 |
|---|---|---|---|
| citation | 1.68 × 1.73 | 前座 2、側座 2、獨立椅 6 | 11 |
| hondajet | 1.52 × 1.47 | 前座 2、側座 1、對坐 4 | 11 |
| f10x | 2.77 × 2.03 | 前座 2、會客椅 4，臥鋪另計 | 12 |
| pc24 | 1.69 × 1.55 | 前座 2、獨立椅 5、長椅 3 | 11 |
| acj220 | 3.30 × 2.10 | 前座 2、餐椅 8、休息區 5 | 12 |
| visionjet | 1.50 × 1.20 | 前座 2、中排 2、後排 2 大 1 小 | 11 |

## Cessna Citation 560XL XLS+

圖鑑名稱僅寫 Citation，機身說明列 XLS+，原座艙配圖涵蓋較早的 Excel／XLS。本艙選用 [2020 年 560-6290 的座艙及客艙實照，第 6–10 頁](https://cfsjets.com/wp-content/uploads/2025/10/2020-Citation-XLS-6290-Brochure-compressed.pdf#page=6) 和 [XLS+ 原廠規格及系統說明](https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf)。參照四面直式 Pro Line 21、中央備用表、兩組下置鍵盤、兩側斷路器、寬握把與左側配平輪。XLS+ 的減速板開關附於推力握把，隨握把移動，未獨立驅動。

客艙採下沉走道、木質桌板與窗下邊櫃、分離腰墊及頭枕。前右雙人側椅與左側茶水櫃另依 [2009 年 XLS+ 的配置說明](https://jlmaircrafts.com/2009-cessna-citation-xls-2/)。這是同型不同年份的綜合示範，後方盥洗室座位省略。

## HondaJet Elite II

依 [Honda Aircraft 規格表](https://www.hondajet.com/-/media/HondaJet/Documents/Specifications/HondaJet-Elite-II-specifications.pdf) 及 [2023 年 42000259 實機圖冊，第 5–11 頁](https://www.banyanair.com/wp-content/uploads/2026/12/2023-HondaJet-Elite-II-42000259-FMG26.pdf#page=5) 建立三面橫列 G3000、左右操縱盤的曲臂和圓心飾片、兩塊直向觸控面板、後方旋鈕列及短雙推力桿。尾錐減速板採小撥鈕，參考 [HA-420 操作手冊的中央台說明](https://studylib.net/doc/28046731/xxi-3-honda-h51-hdjt-o-pom-r2-3mar2017)，位置與行程按照片近似。

前右單側座、四席縱紋座墊、深色雙桌、頂燈槽與窗間直燈參照圖冊和 [Honda 航空型錄，第 5–9 頁](https://honda-air.co.jp/wp-content/uploads/2026/01/HondaJet_brochure.pdf#page=5)。展示採桌面展開狀態，後方以隔板收尾。未計入盥洗室的選配座位。

## Dassault Falcon 10X

[達梭規格及飛控說明](https://www.dassaultfalcon.com/news/falcon-10x-2/) 列出雙發共用 Smart Throttle、雙 HUD、側桿及數位次飛控。依 [NeXus 設計圖](https://www.chi-athenaeum.org/good-design-awards-transportation-2024/2024/12/17/nexus-flight-deck-for-falcon-10x-2023/) 和 [Flight International 剖視與儀表配置，第 76 頁](https://irishflighttraining.com/wp-content/uploads/2023/02/flight_international_january2023_257258.pdf#page=76) 製作三面主屏、兩面外側直屏、中央下屏、側桿、推力桿、掌托、HUD 框與頂板。擾流板控制整合在推力頭，搖臂隨推力頭移動。襟翼通道僅移動數位狀態標記，無可靠資料可定位獨立襟翼手柄。

[Aviation Week 在 NBAA 拍攝的實體樣艙](https://aviationweek.com/shownews/nbaa/gallery-new-look-dassault-falcon-10x-cabin) 可見窗邊短燈、雙色帶扶手座椅、橙色抱枕、桌面平板與分隔臥室。選取會客及臥鋪兩區，中間區域縮短。駕駛艙圖為設計階段資料，客艙為展品，無法據此確認交付布局。

## Pilatus PC-24

依 [原廠型錄，第 13–15、22–24、45、48 頁](https://www.pilatus-aircraft.com/assets/files/PC-24-Brochure.pdf#page=22) 的實拍與編號圖，ACE 上三屏、中央下屏與更低的觸控器分層，兩側白色 Y 形輪轂、向下的黑色握把、銀色雙推力頭、左減速板、右襟翼與左前起落架手柄分件。另見 [原廠技術資料](https://www.pilatus-aircraft.com/en/pc-24/technical-data)。

依型錄第 45 頁上方平面圖，平地板上有前四席對坐、左後一席與右側長椅。另做腳托、菱格縫線、包覆頭枕、邊櫃與後方螢幕。長椅分成三個展示位，未模擬展床、重配座椅或後貨艙。

## Airbus ACJ TwoTwenty

[Comlux 的 9H-FIVE 資料](https://comlux.com/comluxaircraft/acj220-9h-five/) 與 [Airbus 機艙規格](https://www.acj.airbus.com/sites/g/files/jlcbta131/files/2023-10/airbus_acj_twotwenty-9h-five-02.pdf) 為機型與尺寸依據。客艙按 [Fly FIVE 圖冊第 3–6 頁](https://comeplayfly.com/wp-content/uploads/2023/11/FLY-FIVE.pdf#page=3) 選八人用餐區、長沙發、低桌、單椅、紫色燈帶和大螢幕。用餐區以兩張四人桌示範，桌距、燈槽和休息區座位為推估。營運資料另列高 2.0 m，此處採 Airbus 資料表的 2.1 m。完整 15 客座與臥室未全數建出。

駕駛艙採同平台的 [Delta A220-100 實機座艙照](https://airlinegeeks.com/2019/02/11/delta-air-lines-launches-airbus-a220-first-in-the-u-s-to/)，保留四塊並排大屏、中央第五屏、外側桿、雙推力頭、後置襟翼與減速板、兩側游標控制器及腳艙中央通風柱。專機選裝儀表無法逐項確認。前左門以向外、向前的合成平移近似外模兩段門臂，未重建門臂連桿。

## Cirrus Vision Jet G3

[原廠型錄第 3、4、6、10 頁](https://cirrusaircraft.com/wp-content/uploads/2014/11/VisionJet_G3_ProductBrochure_2026_LOWRES.pdf#page=3) 顯示兩大屏、三面下排觸控器、單推力桿、淺色側桿與寬大側窗。依 [SF50 選擇器位置示意，第 6 頁](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/194931/pdf#page=6) 在推力桿右前方設襟翼開關。跨代借用開關相對位置，細部外形與撥動幅度為推估。頂部紅色緊急設備只作外觀展示。

[Cirrus 的 G3 客艙介紹](https://cirrusaircraft.com/story/cirrus-g3-vision-jet-a-new-standard-in-comfort/) 與實照可見兩張中排椅、後排一體長椅及兩側頭枕。第三排中央為較小乘員位置。保留椅背桌板、中央杯座、後方收納和上下分離門。採原廠表列的公制約數，後艙收窄與斜門軸簡化，跳傘系統不作動。

## 操作與檢查

- 每型第六鏡位進入客艙。前五位供左座、駕駛艙全景、主儀表、推力與操縱器，後續含桌板、座椅或臥鋪、登機門及腳蹬特寫。10X 與 ACJ 另有頂板鏡位。
- 操縱盤以套筒伸縮表示俯仰，側桿以第二旋轉軸表示俯仰。腳蹬左右反向。前左門接外模 `cabin_doors`，四型階梯門採外模終角，階面及扶手隨門移動。操縱器角度、推力位置、開關和儀表內容只用於互動示意。桌板、櫃門、織帶、安全設備及非指定鍵帽均固定。
- 依序以 `ga_interiors.py` 建立模型，再用 Blender 背景模式執行 `check_executive_interiors.py`。核對動件的 101 點及五段俯仰交叉取樣、窗口與兩邊窗柱射線、鏡位視線及反面。取樣無法保證任意控制組合或裝飾件之間的全部淨空。
