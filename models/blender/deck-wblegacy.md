# 767、DC-10 與 MD-11 駕駛艙實機對照

[建模程式](../../tools/deck_wblegacy.py) 的 `build(o, k)` 建立駕駛艙。以公尺建模，向右為 +X，向上為 +Y，前方為 −Z。以下各型照片均已開啟核對，供判讀窗柱、儀表及操縱器配置。幾何由程式產生，沒有使用照片貼圖、生成圖或航空公司標誌。

## 逐型依據

### b762 · Boeing 767-200

- [American Airlines N338AA，JFK 至 LAX 航班抵達後拍攝](https://commons.wikimedia.org/wiki/File:The_Flight_Deck_of_the_767-200_%283615228401%29.jpg)。[該機為 767-223ER](https://commons.wikimedia.org/wiki/Category:N338AA_%28aircraft%29)，用其傳統儀表代表 200 系列。中央台與三對上下排列的顯示器清楚可見。照片左緣截去部分機長儀表，另參照下列 300 系列的廣角照片補足。
- [波音 767 機場規劃手冊第 1.3 節](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=18)列出雙發、兩名飛行員。[FAA 767 飛行標準化委員會報告第 12 版草案第 8.1 節](https://www.faa.gov/aircraft/draft_docs/fsb/B767_Rev_12_Draft.pdf#page=7)把原始 200／300 系列顯示配置列為傳統型。草案僅用來辨識設備世代。
- 棕色主板，兩側上方為姿態、下方為導航，中央上下兩片 EICAS。兩位駕駛面前都把速度表放在姿態儀左方，避免左右整片鏡射。備用圓表在中央偏左，起落架桿在右。雙推力桿採淺色圓握把，前方另有兩支反推小桿，左右兩組 CDU 之間保留較小的暗色窗口。

### b763 · Boeing 767-300

- [Aeroméxico 767-3Q8ER 廣角照片](https://commons.wikimedia.org/wiki/File:AeroMexico_Boeing_767-3Q8ER_cockpit.jpg)可見遮光罩、頂板、駕駛盤及側台。[767-300ER 中央儀表近照](https://commons.wikimedia.org/wiki/File:Cockpit_of_Boeing_767-300ER_03.jpg)可見風擋中柱磁羅盤、備用三表、上下兩片 EICAS 與起落架桿。
- [波音 767 手冊](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=18)及 [FAA 機型關係與改裝分類](https://www.faa.gov/aircraft/draft_docs/fsb/B767_Rev_12_Draft.pdf#page=7)支持沿用雙發、雙人與傳統儀表配置。兩張照片均屬 ER，借用其傳統型駕駛艙。200 與 300 共用窗框、主板、頂板、座椅與中央台。盤上紙卡的有無是展示差別，兩者計作同一套結構。未涵蓋後裝大屏或 HUD。

### b764 · Boeing 767-400ER

- [Continental N67052 全艙](https://commons.wikimedia.org/wiki/File:Continental_Airlines_Boeing_767-400ER_flight_deck.jpg)與[同機較近視角](https://commons.wikimedia.org/wiki/File:Continental_Airlines_Boeing_767-424ER_flight_deck.jpg)顯示較大且並排的飛行與導航顯示器，以及頂板後端的斷路器排。兩圖為同機，不能代表所有營運人的選配。
- 站內簡寫 767-400 依[波音手冊的 400ER](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf#page=19)和 [FAA 767 報告](https://www.faa.gov/aircraft/draft_docs/fsb/B767_Rev_12_Draft.pdf#page=7)處理。仍為雙人雙發。保留 767 風擋、駕駛盤、雙推力桿及頂板骨架。主板改為五屏，中央上屏兩旁各留備用表列與起落架控制。第六屏嵌入兩部 CDU 之間的凹槽，後段另設第三部 CDU，模式控制板兩端改為旋鈕及按鍵組。

### dc10 · McDonnell Douglas DC-10-30

- [Monarch G-DMCA](https://commons.wikimedia.org/wiki/File:DC-10_flight_deck.jpg)用於核對三欄各四個引擎表、中央左側備用表、雙圓心盤、三支深色推力桿與三個紅色控制件。[Finnair OH-LHA](https://commons.wikimedia.org/wiki/File:DC10_OH-LHA_cockpit.jpg)補足前窗、遮光罩、頭枕背板及無線電台。兩架儀表細節有異，主板以 G-DMCA 為主。
- [EASA IM.A.210 第 1 節](https://www.easa.europa.eu/en/downloads/7242/en#page=8)列出正、副駕駛及飛航工程師。模型採三發、三人座艙。副駕駛後方設朝右的工程師座椅、工作檯、儀表、電路線、開關、警示燈和上方斷路器排。從全景向右後方旋轉可見。此區細節另依 [Finnair DC-10-30 全動模擬機工程師席](https://commons.wikimedia.org/wiki/File:Dc-10_ffs_fe_station.jpg)估算，未以該圖充當實機。
- 左右姿態儀以圓形實體遮框包覆站內 `pfd` 動態畫面，改繪連動的圓形姿態球。下方航向儀指示固定，中央 3 × 4 個引擎表的指針隨推力桿連動，偏角只為展示。中央台採分槽桿座、側輪和無線電控制盒，未裝 MD-11 的六屏與三部 CDU。未涵蓋 MD-10 雙人改裝。

### md11 · McDonnell Douglas MD-11

- [通電儀表及中央台照片](https://commons.wikimedia.org/wiki/File:Cockpit_of_McDonnell_Douglas_MD-11_%285306565461%29.jpg)顯示六片顯示器同列、中央起落架桿、三枚金屬推力握把與中央台後方的第三部 CDU。[另一張全艙照片](https://commons.wikimedia.org/wiki/File:MD-11_cockpit.jpg)補足窗柱、頂板、腳蹬及駕駛盤背夾。圖說未確定兩機註冊號和客貨配置，僅判讀駕駛艙。
- [EASA IM.A.210 的 MD-11 最低飛航組員規定](https://www.easa.europa.eu/en/downloads/7242/en#page=17)列正、副駕駛兩人。採三發雙人配置，移除工程師席，以兩側飛行與導航屏、中央引擎與系統屏、下移的兩個備用圓表和重新分區的頂板呈現。與 DC-10 共用近似的道格拉斯前窗、側台、腳蹬及彎曲盤把輪廓。盤心、座椅頭枕、主板、頂板、推力握把及燃油控制依照片區分。

## 機構與限制

五個視角依序為全景、機長、副駕駛、中央台、頂板。兩個駕駛盤各自繞軸轉動，升降舵輸入使雙軸在套管中前後滑動。推力桿隨同一推力通道聯動，反推握把跟隨主桿。減速板與襟翼各有獨立樞軸。頂板左紅右白兩個按鈕控制站內顯示電源及照明。以上為七組主要動件，DC-10 在整合時另添十二支引擎指針。

其餘鍵帽、起落架桿、腳蹬、配平輪、工程師席和備用儀表為靜態。前端借用現有導航、引擎及系統示意頁，電子顯示的位置為了配合畫布而略為直立，後方 CDU 只做外觀。結構位置、曲率、間距及行程由照片估算，部分標字以刻度、色條表示。各型共用基礎圓表、按鍵與旋鈕的幾何函式，未載入既有 757 駕駛艙。

## 駕駛艙獨立驗證

使用暫代的 Airliner 實例指定各型 ID，經站內封裝及解碼後，確認網格座標、索引、主要飛行顯示區、動件和視角數量。另從 Blender 背景渲染檢視五型及 DC-10 工程師席。過程中調高遮光罩、修正模式控制板畫面位置、調低傳統 767 的盤軸、抬高全景視角，並為 400ER 下屏留出凹槽。

| 機型 | 量化後三角面 | 站內動態顯示區（含模式控制與前排 CDU） |
|---|---:|---:|
| b762 | 104,196 | 9 |
| b763 | 104,004 | 9 |
| b764 | 96,240 | 9 |
| dc10 | 144,024 | 3 |
| md11 | 92,232 | 9 |

最後以 Blender 5.2.1 背景模式沿用專案碰撞檢查的幾何部分，逐組抽樣 101 個位置，兩支駕駛盤各交叉五段俯仰。五型均未發現動件與靜件相交、不同動件掃掠包圍盒衝突或視角正前方 14.5 公分內遮擋。另從全景及兩個駕駛眼位抽查中央及本側飛行、導航、引擎顯示區的中點與上下近邊緣，並檢查 DC-10 上排三個引擎表，最終抽樣射線均暢通。

檢查涵蓋獨立駕駛艙。離散位置與射線抽查無法涵蓋所有連續姿態及畫面像素。雙艙整合與可攜檔驗收見 [廣體雙艙](widebody-interiors.md)。
