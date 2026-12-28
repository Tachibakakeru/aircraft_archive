# GA 32 型推力控制複核

## 操作與取材

[建模程式](../../tools/thrust_ga.py)在完整內裝裝配後執行。依所選次型、年份與航電配置解讀原廠規格、操作手冊、實機照片。展示機、設計圖和同系列借用均於各型註明。照片僅作目視參照，桿體、刻字、提片及槽壁均以幾何建立。

| 模式 | 架數 | 對應行為 |
|---|---:|---|
| `button` | 2 | 瞬時鍵可發出推力指令，展示已滿足自動油門接管條件的情形 |
| `ga` | 13 | 按下只作飛行指引，保留手動功率。不能據此斷言該型沒有自動油門 |
| `detent` | 1 | 以桿端代表最大起飛需求，不假設有獨立按鍵 |
| `manual` | 11 | 油門或功率桿自低端到全開，兩端止點不代表中間有鎖槽 |
| 原有滑翔機控制 | 5 | 4 型無動力、1 型電動收放桿，保留原操作 |

刻度依正向桿行程 0–1 排列。中間位置、反向角度及按下行程是展示比例，不能當成引擎轉速、真實桿角或性能數據。靜態刻字供近看，動態數值與狀態交由共用檢視器。多發機可從左右可動件各自點取，網站以同一通道同步變化。

七型有外模 `reverse`。Citation 和 10X 使用 `lift`，A220 採 `latch`，四款渦槳採 `beta`。後五型用 `aft` 表示越過慢車時相對於前向行程的角度比。主桿回慢車後，噴射機提柄先解鎖，再隨外部反推展開取得完整行程。渦槳機以提閂後的負槳距行程連動。共用端以地面配置、慢車、移動中及定位狀態示範互鎖。未取得各機一致的實測秒數，採共用展示時間，沒有將計時值當作原廠規範。

## 商務噴射機

### citation Citation XLS+

[560-6290 實機](https://cfsjets.com/wp-content/uploads/2025/10/2020-Citation-XLS-6290-Brochure-compressed.pdf#page=6)與[原廠構型](https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf)顯示雙桿、外側按鍵區、左側配平輪。[XLS+ 訓練資料第 18 章](https://www.scribd.com/document/817236725/Pilot-Client-Guide)要求按重飛鍵時另推油門至 TO。採 `ga`，左桿外端設瞬時鍵。弧槽標出 IDLE、CRU、CLB、TO，未延伸到手動備援或關車範圍。[560XL 系列引擎章](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Cessna_Citation_XLS-Engines.pdf#page=9)說明地面慢車才能提反推，完成部署才解除加力鎖。兩支反推拉桿各繞自己的橫軸，跟隨主桿。`lift` 兩側同動，未分別模擬 ARM、UNLOCK、DEPLOY 燈或液壓失效。

### hondajet HondaJet Elite II

[原廠規格](https://www.hondajet.com/-/media/HondaJet/Documents/Specifications/HondaJet-Elite-II-specifications.pdf)與[42000259 駕駛艙](https://www.banyanair.com/wp-content/uploads/2026/12/2023-HondaJet-Elite-II-42000259-FMG26.pdf#page=5)顯示短雙桿、兩側外露黑色握把。[HA-420 Elite 操作手冊](https://www.scribd.com/document/849495841/EASA-POM-Elite-compressed)列出外側兩枚 TO/GA 瞬時鍵、MCT 軟卡位及 TO 端止。採 `ga`，兩鍵按下均只給飛行指引。握把下方小提片是關車鎖，固定顯示，未當反推使用。[Elite II 自動油門認證](https://hondanews.com/en-US/hondajet/releases/release-5f4d29bb498c578206758b63b1099ea3-hondajet-elite-ii-autothrottle-certified-by-federal-aviation-administration)適用後續構型，不能證實圖中個機已裝，未把自動加推力套到本架。

### f10x Falcon 10X

[達梭技術說明](https://www.dassault-aviation.com/wp-content/blogs.dir/1/files/2026/06/Falcon-10X-backgrounder-information-19-June-26.pdf#page=5)確認一支 Smart Throttle 同時管理雙發，具整合式擾流板與柔和重飛模式。[NeXus 整板設計圖](https://irishflighttraining.com/wp-content/uploads/2023/02/flight_international_january2023_257258.pdf#page=76)及[媒體對整合反推的說明](https://flyift.com/wp-content/uploads/2023/02/flight_international_january2023_257258.pdf#page=74)用來定位單一寬掌托與指提件。本型採 `detent`，以全前端表示起飛需求，未發現獨立按鍵的可核位置。以一支共用 `lift` 提柄表示反推。未取得量產桿座特寫和重飛啟動邏輯，TOGA 字樣、指提形狀、行程與卡位是展示推估，不代表成品設計。

### pc24 Pilatus PC-24

[原廠規格](https://www.pilatus-aircraft.com/en/pc-24/technical-data)與[原廠面板圖第 48 頁](https://www.pilatus-aircraft.com/assets/files/PC-24-Brochure.pdf#page=48)標出左右 TO/GA、AT DISC、襟翼及減速板。[試飛報導](https://oldwww.pilatus-aircraft.com/data/news/AIN-Article-PC-24-Pilatus-Aircraft-Ltd.pdf#page=3)記載先選 TOGA、推至接管區才由伺服接手。[實飛巡航與復飛說明](https://www.aopa.org/news-and-media/all-news/2019/august/pilot/turbine-pilot-pilatus-pc-24-class-standout)可核 MCT。雙銀色握把各做一枚端鍵及分開的斷開鈕外形，弧槽標 IDLE、MCT、TO。採有自動油門的 `button` 配置，省略接管前手推過程。依[試飛紀錄](https://aopa.org/news-and-media/all-news/2025/september/pilot/pioneering-pilatus)不裝反推，勿把襟翼或機翼減速板當反推。

### acj220 ACJ TwoTwenty

[Airbus 專機資料](https://www.acj.airbus.com/sites/g/files/jlcbta131/files/2023-10/airbus_acj_twotwenty-9h-five-02.pdf)與[同平台 A220-100 駕駛艙實拍](https://airlinegeeks.com/2019/02/11/delta-air-lines-launches-airbus-a220-first-in-the-u-s-to/)有並列推力頭，兩側是游標控制器。[C Series 訓練手冊 ATA 76 第 2–5 頁](https://www.scribd.com/document/492445630/Airbus-A220-Technical-Training-Manual-General-Familiarization-Bombardier-CSeries-CS300)明列手柄背面的 TOGA 鍵、指提片與 MAX／IDLE／REV／MAX REV。採 `button`、`latch`，背面兩鍵各自跟桿，慢車後提鎖並讓整組主桿向後越過 IDLE。沒有套用 A320 的 CL、FLX 固定卡槽。指提量、地面段 21° 和 94% 的起飛指令位置為展示比例，未取得 9H-FIVE 的個機圖紙。

### visionjet Vision Jet G3

[原廠 G3 圖冊](https://cirrusaircraft.com/wp-content/uploads/2014/11/VisionJet_G3_ProductBrochure_2026_LOWRES.pdf#page=3)顯示中央單桿。[SF50 飛機手冊第 9 章](https://www.scribd.com/document/924929203/SF50-Pilot-s-Information-Manual-Perspective-Touch-Revision-9)標明慢車與起飛硬止點和最大連續推力卡位。[Garmin 飛行指引章](https://manualzz.com/doc/55788115/garmin-cirrus-perspective-touch--sf50-pilot-s-guide)指出 TO/GA 位在握把下側，左端圓鈕為其他控制。桿底新增向上按鍵，IDLE、MCT、T/O 刻在桿座。採 `ga` 表示飛行指引，未推定每次按鍵都會自動增加推力。位置取較早 Perspective Touch+ 的配置，未確認 G3 在不同自動油門狀態下的接管條件，無反推。

## 通勤與渦槳機

### dhc6-400 Twin Otter Series 400

[Viking 規格、封面駕駛艙照與第 7 頁動力說明](https://www.vikingair.com/sites/default/files/Viking-Twin-Otter-Series-400-Technical-Specifications-R-01-2018.pdf)可見頂置動力控制，前進與反向功率間以 Beta 區控制槳角。[事故調查報告的系列控制說明](https://aic.gov.pg/sites/default/files/2025-08/AIC%2025-1001%20P2-AXL%20Final%20Report.pdf#page=55)列出 MAX、IDLE 和反向 MAX。兩支吊桿各加指提鎖，弧槽刻度隨頂置方向翻轉。`beta` 自慢車向後約 19°，反槳按槳距變化展示。[Series 400 訓練程序](https://www.scribd.com/document/865563131/Pacific-Sky-SOP)要求按盤上的 GA 鍵並確認 ROL 和 GA。採 `ga`，重飛鍵位於駕駛操縱盤，隨盤轉動和前後推拉。手冊確認盤上位置，但未能核對哪一側握把、鍵形及雙側配置，取左座右握把展示。

### c408 Cessna 408 SkyCourier

[貨機規格](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/skycourier_freighter_product_card.pdf#page=2)與[原廠正面照](https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/skycourier-freight/interior-gallery/skycourier_freight_intgallery1.jpg)可見兩黑色動力頭、兩支槳控和兩支條件桿。[PT6A-65SC 調整資料](https://www.wwaog.com/academy/online-courses/sk408-076-cessna-skycourier-pt6a-65sc-engine-control-rigging-and-adjustment)提到 Beta 拉索、反槳起始及最大反槳，[自動飛行教材](https://www.wwaog.com/academy/online-courses/sk408-022-cessna-skycourier-autoflight-controls-servo-rigging-and-diagnostic-checks)確認重飛控制在 POWER 桿上。採 `ga`，左端鍵僅切換指引，兩支獨立慢車提片控制 `beta`，桿體後拉約 19°。照片無法清楚判定左右鍵數、地面細槳距與反槳之間的第二道鎖，地面區合併為可連續拖動的後段。

### l410ng L 410 NG

[NG 原廠駕駛艙照](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=7)可辨左側兩個帶綠邊的黑握把、右側槳控及慢車後方色塊。[原廠 GFC 700 配置](https://www.let.cz/documents/katalog-L410-NG_ang.pdf#page=25)確認航電世代。[UVP-E20 原廠通告第 56 頁](https://www.let.cz/bulletins/en/143ar2_e20_en%281%29.pdf#page=56)描述提起導銷跨越慢車止擋後進入 Beta 和反槳。每桿補雙連桿、橫提片及導銷，後段約 21°。[同系維護手冊](https://pdfcoffee.com/amm-9-pdf-free.html)將 GA 鍵列在左動力桿，採 `ga` 和 `beta`。舊手冊是 KFC 系統，NG 的按鍵位置、銷長及止擋未取得同型近照。

### p2012 Tecnam P2012 Traveller

[原廠九客席與動力資料](https://tecnam.com/aircraft/p2012-traveller/)和[下半幅 Lycoming 儀表台照片](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)顯示兩油門、兩槳控。[Garmin P2012 指南](https://manualzz.com/doc/60110981/garmin-g1000-nxi---tecnam-p2012-pilot-s-guide)指明左油門有 TO/GA，按下時給俯仰、滾轉指引。加左外端瞬時按鍵與圓座，隨原有 50° 油門擺動。採 `ga`，不自動給油，不裝反槳。既有四槽及推到底止點保留，未推定巡航卡位，按帽尺寸為估值。

### p2012stol Tecnam P2012 STOL

[STOL 原廠資料](https://tecnam.com/aircraft/p2012-stol/)列 GFC 700，[上半幅 Continental 座艙照](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)顯示較寬的六桿台及兩支紅色混合比桿。保留本型左移的雙油門和 46° 行程，依[系列飛行指引說明](https://manualzz.com/doc/60110981/garmin-g1000-nxi---tecnam-p2012-pilot-s-guide)在左油門外端加 `ga` 鍵。未證實這架 STOL 的開關料號及確切角度。短距性能不代表具反槳，未加反向區。

### denali Beechcraft Denali

[原廠航電與 FADEC 說明](https://beechcraft.txtav.com/en/denali)、[座艙型錄](https://cessna.txtav.com/-/media/beechcraft/files/brochures/txtav_beechcraft_denali_brochure.pdf#page=5)及[五葉可逆槳規格](https://tadistributors.com/wp-content/uploads/2021/08/0721-Beechcraft-Denali-PC.pdf#page=2)可辨單一淺色功率手柄控制引擎與槳。補銀色端軸、指提閂與步進刻度，`beta` 地面段約 17°。原廠列 Garmin 整合自動油門，但未核到量產手冊的 TO/GA 接管條件。採 `ga` 示意左端重飛指引，按鍵位置參考[同廠飛機選配圖](https://tadistributors.com/wp-content/uploads/2021/01/GetBeechOrHawkerAttachment-6.pdf#page=23)，無法證實樣機使用相同按鍵，未模擬自動增推或自動降落。

## 教練與旅行機

### pa28 Piper PA-28-181 Archer II

[早期配置與面板照片](https://aeroresourcesinc.com/uploads/197603-1976%20Piper%20PA-28-181%20Archer%20II.pdf#page=5)及[Archer II 操作手冊](https://stpeteair.org/wp-content/uploads/PA-28-181-Archer-II-POH-.pdf#page=76)顯示固定槳、並列油門及混合比桿。保留黑握把弧形油門、紅色混合比件和手拉襟翼。採 `manual`，前推到底給起飛功率。選定的早期儀表裝備未見 TO/GA 鍵或反槳，不推論現代改裝。

### da20 Diamond DA20-C1

[原廠 125 hp 構型](https://www.diamondaircraft.com/en/flight-school-solution/aircraft/da20/tech-specs/)、[G500 TXi 正面照](https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/da20/DA20_Cockpit_G500TXi.jpg)和[手冊 §7.9.2](https://epixaviation.com/wp-content/uploads/2024/09/POH-Diamond-DA20C1_125hp-Engine.pdf#page=191)可辨中央 T 形握把、旁側備用進氣及混合比控制。保留機械行程兩端，`manual` 全開油門，無反槳。未找到本構型配飛行指引重飛鍵的證據，未把觸控航電當成自動油門。

### pmentor Tecnam P-Mentor

[原廠規格](https://tecnam.com/aircraft/p-mentor/)及[雙屏前艙照](https://tecnam.com/wp-content/uploads/2022/04/P-Mentor-INT-3.jpeg)確定雙桿與 G3X 配置。[飛行手冊第 271 頁圖 4](https://blueskyaviation.cz/wp-content/uploads/2023/12/Tecnam_P-Mentor_OK-MNT.pdf#page=271)可辨油門左側的 TO/GA PUSH，指引章另說明需手動設定功率。依此做黑色動力桿左端按帽和套環，與藍色槳距桿分開。採 `ga`，無反槳。實機按壓深度及復位彈力未能量測。

### p2010 Tecnam P2010 TDI

[CD-170 原廠規格](https://tecnam.com/aircraft/p2010-tdi/)、[駕駛艙照](https://tecnam.com/wp-content/uploads/2020/12/2010-tdi-interior-1.jpg)顯示柴油單功率桿。[TDI 維護資料](https://www.scribd.com/document/1096891543/Tecnam-P2010-TDI-AMM-pdf)列出桿上 GA 開關，[P2010 飛行手冊](https://manualzz.com/doc/html/59140287/tecnam-p2010-aircraft-flight-manual)說明開關與飛行指引的關係。補單桿端面瞬時鍵，採 `ga`。FADEC 調節引擎不等同自動油門，未裝反向提片。端鍵左右及座圈直徑按同廠樣式推估。

### p2006t Tecnam P2006T NG

[NG 原廠配置](https://tecnam.com/tecnam-officially-launches-the-p2006t-ng-in-the-usa-canada/)列 GFC 700、G1000 NXi、GCU 477，[桿座照片](https://tecnam.com/wp-content/uploads/2024/04/P2006T-NG-AVIONICS-1-scaled-1.jpg)可見黑、藍兩組各兩支手柄。採 `ga`，在左黑色握把補一枚重飛鍵，保留兩軸同步油門及另一組調速控制，未加反槳。開關位置借用[同廠 P2012 飛行指引配置](https://manualzz.com/doc/60110981/garmin-g1000-nxi---tecnam-p2012-pilot-s-guide)，未確認 NG 每架都有相同鍵帽或接線。

## 輕型和運動機

### xcub CubCrafters CC19-180 XCub

[原廠構型](https://cubcrafters.com/xcub)與[前座 G3X 照片](https://cubcrafters.com/assets/breakthrough/xcub-glass-autopilot-960-1d29107b1e1cca2dee3185c0b5bebc44da0b11f7accf30f832caf5aadd8097b4.jpg)顯示左壁推力控制、藍色槳速控制和有拇指鍵的操縱桿。保留兩席同步油門及獨立藍桿，`manual`，無反槳。未核實圖中的拇指鍵為 TO/GA，沒有將其改作重飛鍵。

### carboncub Carbon Cub SS

[原廠規格](https://cubcrafters.com/carboncub/ss)與[標準面板](https://cubcrafters.com/assets/carbon-cub/carbon-cub-standard-panel-1224-8214020f79c3b84c88d93a8592c69aa7b0dba5e8c5874e11ad9ae70d3cc7dacb.png)是固定槳 VFR 配置。[選裝 G3X 機照片](https://cubcrafters.com/assets/ss_slides/g3x-garmin-panel-960-804e40a0cb29754b6a1e4031c43f9381851c93844bbd33ef07d47ff7baf70d24.jpg)可看左側油門的長槽、前排球頭和裸金屬操縱桿。保留左右分工與前後座連動，`manual` 無反槳。只借用選配機的機械位置，未增加自動駕駛按鈕。

### extrang EXTRA NG

[原廠規格](https://extraaircraft.com/ng/)與[座艙圖冊](https://extraaircraft.com/wp-content/uploads/2024/01/EXTRA-NG_Lookbook.pdf#page=3)顯示 315 hp、左側動力控制及紅握把，[G-MIIL 報告](https://assets.publishing.service.gov.uk/media/65d61630188d77001103883c/Extra-NG_G-MIIL_04-24.pdf)確認後席駕駛。保留前後不同長度的同步油門，`manual` 無反槳。未見專用自動增推鍵，煙霧系統或無線電按鈕未當 TO/GA 使用。

### icona5 ICON A5

[原廠規格](https://www.iconaircraft.com/design-and-specs)、[兩座間的中央握把實拍](https://globalaircrafts.com/wp-content/uploads/2019-ICON-A5-IN.pdf#page=6)及[操作手冊](https://www.iconaircraft.com/wp-content/uploads/2024/03/ICA015920-A_POH-A5-ALL-CHAPTERS-ISSUE-A.pdf#page=119)可見兩棲飛機採推進式配置和寬單把。採 `manual`，保留慢車、全開兩端。推進式槳不表示可變負槳距，未加反槳或重飛鍵。座艙照與手冊版本不同，未核實內部摩擦機構。

### velise Pipistrel Velis Electro

[電動系統規格](https://www.pipistrel-aircraft.com/products/velis-electro/)、[原廠座艙照片](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electropit-scaled.jpg)與[飛行手冊](https://old.santamonicaflyers.com/wp-content/uploads/2022/01/POH-Velis-Pilot-operating-handbook.pdf#page=103)顯示 EPSI、中央單一功率桿。電機採 `manual`，標成 ZERO 到 MAX，不以燃油機慢車命名。未見負推力或專用 TO/GA 控制。額定連續功率、溫度與電量限制沒有換算為實機桿角。

### explorer Pipistrel Explorer

[原廠規格](https://www.pipistrel-aircraft.com/products/explorer/)和[雙直屏面板](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerpit-scaled.jpg)顯示中央下排的小方鍵與燈鍵。[SW 121A 手冊第 174 頁](https://skymaster.com.pl/wp-content/uploads/2025/10/POH-121A-00-40-050_C01-Pilot-Operating-Handbook-1.pdf#page=174)及[第 177 頁](https://skymaster.com.pl/wp-content/uploads/2025/10/POH-121A-00-40-050_C01-Pilot-Operating-Handbook-1.pdf#page=177)確認飛行指引鍵位於儀表板、緊鄰燈光開關，無自動油門。新增獨立固定面板按鍵，`ga` 不推油門，槳速桿另動，不加反槳。鍵帽輪廓按可見位置簡化。

## 套材機

### rv10 Van’s RV-10

[原廠資料](https://www.vansaircraft.com/rv-10/)與[型錄 N25CM 實拍](https://www.vansaircraft.com/wp-content/uploads/2019/01/10FLY-2-19-Screen.pdf#page=2)顯示左黑、中藍、右紅的三支弧形控制。沿用黑油門與槳距分控制，`manual` 不加反向區。自製機有人另裝[桿上 TO/GA 鍵](https://vansairforce.net/threads/throttle-quadrant-with-mic-switch.202128/)，無法據此證明 N25CM 安裝，所以不增設。

### rv14 Van’s RV-14A

[原廠型錄](https://www.vansaircraft.com/wp-content/uploads/2019/01/14FLY-e-02012019.pdf)、[14A 面板](https://www.kitplanes.com/vans-rv-14a/)和[同系近照](https://www.kitplanes.com/taildragger/)可見黑色直推式油門、藍色變距和紅色混合比旋鈕。保留 83 mm 模型直線行程，`manual`，固定於拉出與推入端止點。未核到本例配備復飛按鍵，槳距控制無反向區。實機可換裝不同套件。

### sling2 Sling 2

[原廠雙座資料](https://slingaircraft.com/aircraft/sling-2/)、[早期 MGL 面板](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-mgl.jpg)及[油門旁手煞車](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-brake.jpg)可見並排的控制件。模型取 912 S，保留單油門，`manual` 不加反槳。[系列手冊的渦輪卡位](https://slingaircraft.com/wp-content/uploads/wpfd/preview_files/Sling-2-Pilot-Operating-Handbook-Rev-2.7%28a3c5e98cbfa4ee6526dd52b58feff672%29.pdf#page=157)只作為辨別 914 構型的依據，未套到本架。手煞車不作反推操作。

### slingtsi Sling TSi

[原廠資料](https://slingaircraft.com/aircraft/sling-tsi/)、[915 iS 配置照片](https://nvav.nl/sites/default/files/aircraft_files_types/Sling-TSi.pdf#page=4)與[操作手冊](https://post747.org/media/sling/Sling-4-TSi-Pilot-Operating-Handbook-Rev-3.5.pdf#page=108)可辨中央長桿和另一側煞車把。[改裝紀錄](https://sling4.jetshine.net/2021/01/16/rotax-915is-vs-914ul-cost-and-technical-differences/)另指出 TSi 手柄取消舊款渦輪卡位。採 `manual`，不加 914 的越閂控制或反槳。此紀錄不是全批次圖紙，不推論 916 iS 或其他自裝航電擁有相同控制。

## 滑翔機

### ask21 ASK 21

[原廠資料](https://www.alexander-schleicher.de/flugzeuge/ask-21/)與[前座](https://www.alexander-schleicher.de/wp-content/uploads/2015/03/21-Cockpit-002.jpg)、[後座](https://www.alexander-schleicher.de/wp-content/uploads/2015/03/21-Cockpit-005.jpg)可辨串列教練滑翔機的減速板與釋放裝置。採無動力版，兩艙均無起飛動力桿、反槳或 TO/GA，略過推力模組。未套用 ASK 21 Mi。

### ask21b ASK 21 B

[原廠規格](https://www.alexander-schleicher.de/flugzeuge/ask-21-b/)與[駕駛艙](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-026-Cockpit-010.jpg)、[側壁照](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-008-Cockpit-004.jpg)顯示無動力教練配置。保留減速板、配平及拖曳控制，沒有發動機推力可選，不建立 TO/GA 與反推。僅限所選 B 型。

### arcus Arcus

[原廠雙座 20 m 系列](https://www.schempp-hirth.com/en/sailplanes/arcus)、[座艙照片](https://www.schempp-hirth.com/fileadmin/schempp-hirth/Resources/Documents/Prospekte/Arcus_Version_2020pdf.pdf#page=6)和[手冊](https://vinon-soaring.fr/en/preparing-your-flights/downloadable-documents/48-useful-documents/49-flights-manuals?download=7%3Aarcus-aava-en#page=108)可辨側邊減速板及襟翼手柄。本機採純滑翔版，部分照片有其他自力或維持飛行選配，沒有將那些機型的動力控制移入。略過 TO/GA 和反推。

### ventus3 Ventus-3 Sport

[原廠系列資料](https://www.schempp-hirth.com/en/sailplanes/ventus/)與[座艙俯視](https://www.schempp-hirth.com/fileadmin/_processed_/f/4/csm_RS1648__MG_8371_Cockpit_Aufsicht_01b_216dc00fdc.jpg)、[減速板近照](https://www.schempp-hirth.com/fileadmin/_processed_/7/3/csm_Cockpit_Innen_Bremsklappenhebel_ee08796f98.jpg)可辨藍色減速板握把。選無動力 Sport，沒有地面反槳、TO/GA 或推力定位。保留原有減速板，排除其他帶動力的 Ventus 版本。

### as33me AS 33 Me

[35 kW 原廠電動規格](https://www.alexander-schleicher.de/as-33-wird-zum-elektrischen-eigenstarter/)、[D-KLME 試飛](https://nordicgliding.com/test-as-33-me-dreamglider/)及[短槽控制器近照](https://nordicgliding.com/wp-content/uploads/2023/04/Motorbetjening.jpg)顯示自力起飛由同一滑桿分段完成。第一卡位伸出馬達，往上調功率，底部收回。這是自力起飛電機的伸收與輸出控制，未發現另設 TO/GA 或反轉推力。保留原 `mast` 與 `power` 拖曳區，避免第二組慢車卡位蓋過原有用途。未重現電機互鎖與槳葉定位。

## 本輪檢測

- 32 型用 Blender 執行 `check_executive_interiors.py` 每通道 101 點。16 型新按鍵或反推件另跑新版的父子與同軸控制檢測。五款帶後拉行程者另以 101 點掃過後段，對照固定結構。
- `check_interior_sightlines.py` 檢查 367 個視角與 464 個操作目標，未發現鏡頭近切遮擋、完全無法點取或必須轉頭才能看見的目標。另對近景做網格射線檢查。
- 以 Node 呼叫共用推力程式檢查 59 個正向定位點、15 型按鍵模式，以及 7 型地面鎖止、反向行程與收回。再用實際網格命中座標呼叫 `cockpit-drag.js`，67 個動力、反推及指引目標均可觸發拖曳。此為本機離線資料與程式檢查，未操作瀏覽器，未逐架實測觸控手感。
- 初測時四款渦槳機在半行程顯示 BETA，轉速指令保留在 18%，滿行程才增加。這是測試當時共用端的展示邏輯，並非四款實機都具有相同的槳角與轉速曲線。
