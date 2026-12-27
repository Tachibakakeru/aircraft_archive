# GA 組 32 型機內第二輪複核

本輪以原廠規格、手冊和照片判讀艙位、可見輪廓及相對位置。單座與並列雙座機的後方檢查涵蓋座墊、椅背、肩帶及可見的行李空間。沒有獨立客艙的機型不增設乘客位。引用照片僅供比對，所有新增造型均由幾何生成，無擷取照片作材質。尺寸、開關功能與運動行程沒有原廠圖紙時只供展示。

## 共用與驗證範圍

- 以實際輸出網格檢查，32 型各自的前艙、儀表區和後艙幾何摘要均相異。另比對局部體素與實拍，保留下列相同部件，不靠位移或換色改變檢測值。
- P2012 與 STOL 沿用相同機體與駕駛區，前艙體素相似度 90.5%，操縱盤、方向踏板及襟翼控制各為 100%。兩型依發動機配置區分測試板、動力桿組，客運與混載區分開重建。
- XCub／Carbon Cub SS 和 Velis Electro／Explorer 兩對機型的方向踏板局部體素各為 100%。以樞軸為原點比對，這一數字只代表踏板局部造型。兩對前艙整體分別為 8.2% 和 12.5%，功率控制及握把分開處理。各型條目列出比對照片與仍屬推估的地方。
- 以 Blender 背景模式分組執行 `tools/check_executive_interiors.py`，32 型通過每組可動件 101 點抽樣。覆核 344 個預設視角的取樣射線，窗心及透明罩視線 234 處暢通，352 處窗緣及立柱取樣命中。這些是離散抽查，未涵蓋所有操縱組合。
- Citation、HondaJet、10X 和 TwoTwenty 加入可選取的 `gear` 輪頭與獨立近景，AS 33 Me 新增 `mast` 拖曳區。從各新增視角向含儀表面的輸出網格投射 150 × 100 條射線，行程 0%、50%、100% 均可直接命中對應可動網格。另在 Node 搭配 Three.js 與專案的 `cockpit-drag.js`，於 1366 × 768、390 × 844 兩種尺寸，從上述三種位置直接拾取各控制件並測試上下拖至兩端，方向及端值均符合通道定義。燈座為固定幾何，未做故障邏輯。未操作瀏覽器，頁面拖曳及顯示交由整合驗收。
- 內裝 JSON 逐檔比對重建結果一致。共 434 個可動關節、122 個顯示面，最大檔 965,169 位元組，單網格最多 6,384 個頂點。

## 商務噴射機

### citation Citation 560XL XLS+

[原廠系統說明](https://tadistributors.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf)與 [560-6290 實拍第 6–10 頁](https://cfsjets.com/wp-content/uploads/2025/10/2020-Citation-XLS-6290-Brochure-compressed.pdf#page=6)顯示四面直屏、風擋上方的方殼羅盤、木桌與攤開的讀物。補上懸吊式羅盤殼、刻線、基準線和固定頭，左桌用兩段曲面做攤開的書頁。保留對坐椅共用的旋轉座標，XLS+ 獨立腰墊及下沉地板照舊。[前側雙座](https://jlmaircrafts.com/2009-cessna-citation-xls-2/)來自其他年份，書頁是陳設，非可讀航圖。依 560-6290 實拍，在中央雙鍵盤右側補白色輪頭起落架手柄、直槽、三角排列的燈座與解鎖燈，腳蹬改為直紋踏面及橫管。[560XL 系列手冊](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=Pages+from+Operators+Manual+excerpts+pg+2-25+thru+2-31-Rel.pdf&ID=15794546#page=2)供確認指示燈，未重現鎖定邏輯。

### hondajet HondaJet Elite II

[雙發 HA-420 規格](https://www.hondajet.com/-/media/HondaJet/Documents/Specifications/HondaJet-Elite-II-specifications.pdf)與 [42000259 第 6–11 頁](https://www.banyanair.com/wp-content/uploads/2026/12/2023-HondaJet-Elite-II-42000259-FMG26.pdf#page=5)可見三面 G3000、上緣紅鍵、窗台杯孔旁狹長控制板。兩顆紅鍵增加凹框、按面及狀態格，在桌旁做嵌板和四個分立小鍵。保留通用杯圈及燈具，用 Elite II 的桌距和窗台定位。鍵位與文字無法從照片完全讀出，未模擬客艙服務功能。在左側主屏下、兩部觸控器左邊加入狹槽與小輪頭選擇器，位置參照同架正面及[早期 HA-420 第 4 頁](https://jlmaircrafts.com/wp-content/uploads/2022/07/2017-Hondajet-HA-420-Specs-site-2.pdf#page=4)，行程及軸深估算。

### f10x Falcon 10X

[達梭設計規格](https://www.dassaultfalcon.com/news/falcon-10x-2/)與 [NeXus 圖像](https://www.chi-athenaeum.org/good-design-awards-transportation-2024/2024/12/17/nexus-flight-deck-for-falcon-10x-2023/)有雙平視顯示器與單一推力操作頭。[NBAA 樣艙](https://aviationweek.com/shownews/nbaa/gallery-new-look-dassault-falcon-10x-cabin)可辨床頭的深淺雙層枕及閱讀燈。補兩具光學艙側面的轉軸、下方鏡筒、床頭第二層靠枕與兩支短臂燈。保留商務座椅骨架生成方式，實際剖面和床位另定。前艙採設計圖，後艙採展品，未確認量產光路、燈座或全艙長度。依 [NeXus 整板圖](https://irishflighttraining.com/wp-content/uploads/2023/02/flight_international_january2023_257258.pdf#page=76)在中央屏右側補淺輪頭、長槽與底板。上下撥動參照 [Falcon 7X 說明](https://www.jettairx.com.br/backup/wp-content/uploads/2015/07/Falcon_7X-Landing_Gear_and_Brakes.pdf#page=19)，未取得 10X 實機機構詳圖。

### pc24 Pilatus PC-24

[技術規格](https://www.pilatus-aircraft.com/en/pc-24/technical-data)和[原廠圖冊第 13–15、22–24 頁](https://www.pilatus-aircraft.com/assets/files/PC-24-Brochure.pdf#page=22)可辨淺色下排、兩側圓口與長腳托。增加出風口亮環與葉片、左右下排分立面板，腳托下緣增折返軟墊、連桿及側銷。共用按鍵和座墊放樣方法，保留 ACE 中央疊屏及平地板。腳托固定展示，未驗證伸縮機構或選裝長椅的實際可坐人數。第 22 頁可見打孔金屬腳蹬，改成有兩列三排真孔的框架。

### acj220 ACJ TwoTwenty

[Airbus 尺寸](https://www.acj.airbus.com/sites/g/files/jlcbta131/files/2023-10/airbus_acj_twotwenty-9h-five-02.pdf)和 [9H-FIVE 圖冊](https://comeplayfly.com/wp-content/uploads/2023/11/FLY-FIVE.pdf#page=3)顯示寬艙、用餐區與紫色燈槽。[Delta A220 前艙照片](https://airlinegeeks.com/2019/02/11/delta-air-lines-launches-airbus-a220-first-in-the-u-s-to/)可見腳艙立柱的圓風口。補環狀護邊、橫葉及下部條孔，兩側餐桌各四席加入刀叉、摺疊餐巾及束環。保留同平台五屏與側桿，無法確認專機選配差異。桌面擺設為示例，未重建全套房。同張前艙照片用來定位中央偏左、備用表下方的輪頭撥柄，重建開孔腳蹬及下橫管。[同系列 A220-300 文件](https://www.aircraft.airbus.com/sites/g/files/jlcbta126/files/2025-12/A220-300ARP-Issue106-00-27Nov2025.pdf#page=542)只輔助判讀收放，無 9H-FIVE 控制件近照。

### visionjet Vision Jet G3

[原廠型錄第 3、4、6、10 頁](https://cirrusaircraft.com/wp-content/uploads/2014/11/VisionJet_G3_ProductBrochure_2026_LOWRES.pdf#page=3)與 [G3 客艙說明](https://cirrusaircraft.com/story/cirrus-g3-vision-jet-a-new-standard-in-comfort/)顯示兩面大屏、側風口、中排分椅及後排一體座。補出風口撥片與亮邊、兩張中排椅背桌板的支撐短臂、轉軸及扣片。保留通用杯座與束帶截面，椅背收窄按 SF50 處理。桌板未作動，襟翼選擇器相對位置仍借用[早期 SF50 圖](https://data.ntsb.gov/carol-repgen/api/Aviation/ReportMain/GenerateNewestReport/194931/pdf#page=6)。

## 通勤與貨運

### dhc6-400 Twin Otter Series 400

[Viking 圖冊及規格](https://www.vikingair.com/sites/default/files/Viking-Twin-Otter-Series-400-Technical-Specifications-R-01-2018.pdf)有 Y 柱、四屏 T 形配置和 19 客位。[藍椅照片](https://manuals.aerosoft.com/files/Manual_Aerosoft-Aircraft-Twin-Otter_MSFS_eng.pdf#page=22)顯示薄型靠背與下方支架。左右副板增成對旋鈕、弧形刻度及底圈，座背補弧形袋口、文件和底部圓鉸座。通勤椅列重複使用相同管架，尾排支承另製。座照及[腳蹬照](https://manuals.aerosoft.com/files/Manual_Aerosoft-Aircraft-Twin-Otter_MSFS_eng.pdf#page=47)只能核到家族，旋鈕刻度不作讀值。

### c408 SkyCourier 408 貨機

[Textron 型錄及貨艙照片](https://cessna.txtav.com/-/media/cessna/files/product-cards/turboprop/skycourier_freighter_product_card.pdf#page=2)、[正面](https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/skycourier-freight/interior-gallery/skycourier_freight_intgallery1.jpg)與[局部照](https://cessna.txtav.com/-/media/cessna/images/aircraft/turboprop/skycourier-freight/interior-gallery/skycourier_freight_intgallery2.jpg)顯示兩列音訊鍵、突出金屬開關及帶滾輪的橘色地板。本輪補按鍵列側護條、指示格、外側撥桿及每組紅色鎖件的橫銷、底腳和擋塊。貨軌沿機身重複同節距，沒有借用通勤客艙。貨鎖細部與間距依圖估算，未還原 LD3 鎖定動作。

### l410ng L 410 NG

[原廠剖面](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=4)、[上部儀表與中央台](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=7)、[十九席客艙](https://www.let.cz/documents/katalog-L410-NG_nahled.pdf#page=8)顯示淺色上眉板、備用顯示和時鐘分居兩側，乘客椅頭為圓肩。加獨立安裝框、角螺栓及起落架指示短線，椅頭和後袋各依輪廓加包邊。保留同型重複椅列與照明模組。腳蹬仍參考 [UVP-E20 圖 7-21](https://x-plane.hu/L-410/download/L410%20Flight%20Manual.pdf#page=372)，無法辨識 NG 連桿細節。

### p2012 P2012 Traveller

[原廠九客席說明](https://tecnam.com/aircraft/p2012-traveller/)及[系列座艙照下半部](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)顯示 Lycoming 電控測試列，[客椅實拍](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=3)有棕邊及收腰黑襯。左側取消與測試模組疊合的通用鍵列，改做兩個紅鍵的凸側護板、軸頭及雙風口葉片。椅背增加開頂手機托側爪、鉚釘及收腰滾邊。兩款 P2012 保留 SPACE 主板與椅型，實物托槽深度和同系踏板連桿未能量得。

### p2012stol P2012 STOL

[原廠 STOL 規格](https://tecnam.com/aircraft/p2012-stol/)、[Continental 上半幅面板實拍](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=8)及[混載配置圖](https://tecnam.com/wp-content/uploads/2020/11/Brochure-P2012-series-250327-w.pdf#page=7)顯示手動混合比、獨立試驗區及左側貨位。清除左試驗面板下的重複按鍵，加測試燈座、圓旋鈕標記與面板緊固件。四個箱體各補束帶壓扣、凸輪與蓋緣導桿。保留與 Traveller 共用的乘客椅和操縱盤。後艙據原廠配置圖與系列椅照，缺這一混載配置的實機全景，扣具屬示意。

### denali Beechcraft Denali

[原廠資料](https://beechcraft.txtav.com/en/denali)及[型錄第 3–6 頁](https://cessna.txtav.com/-/media/beechcraft/files/brochures/txtav_beechcraft_denali_brochure.pdf#page=5)有 G3000 三屏、Catalyst 單桿、灰色獨立頭墊和對桌。補左右圓口中心與下方三鍵組，商務椅補頭枕托桿及腰背、頭墊分層嵌線。相向的兩排共用同款轉向椅及外側束帶。取樣艙的六席商務配置，量產設備、托桿和椅距未確認。

## 教練與旅行機

### pa28 PA-28-181 Archer II

[早期面板](https://aeroresourcesinc.com/uploads/197603-1976%20Piper%20PA-28-181%20Archer%20II.pdf#page=5)及[操作手冊](https://aacit.org/wp-content/uploads/2016/02/PA28-181-POH.pdf#page=123)可見圓表與手動襟翼桿，[翻修報導第 3 頁](https://aeroresourcesinc.com/uploads/198403-1976%20Piper%20PA-28-181%20Archer%20II.pdf#page=3)有前後排座椅。補左側紅色油箱選擇盤、風擋上羅盤殼與大表角螺絲，後排布面做縱槽、頭枕兩肩加滾邊。四座沿用相同軟墊曲面方法，保留前後排分件。採早期構型，翻修布料與配色無法回推交機狀態。

### da20 DA20-C1

[雙座規格](https://www.diamondaircraft.com/en/flight-school-solution/aircraft/da20/tech-specs/)、[原廠 G500 TXi 面板](https://www.diamondaircraft.com/fileadmin/diamondaircraft/products/da20/DA20_Cockpit_G500TXi.jpg)及[手冊](https://epixaviation.com/wp-content/uploads/2024/09/POH-Diamond-DA20C1_125hp-Engine.pdf#page=187)可辨主屏右側的兩排小表與中央台。補八個小表安裝座、螺釘和點火鑰匙，操縱桿兩旁重做大腿墊邊，椅背加肩帶孔緣。左右同殼座保留鏡射。[座面參考](https://www.0x4d.net/files/AF1/R11%20Segment%2015.pdf#page=11)為另一訓練機塗裝，未確認民用 G500 TXi 機的縫線與椅後收納形狀。

### pmentor Tecnam P-Mentor

[原廠規格](https://tecnam.com/aircraft/p-mentor/)、[雙 G3X 與下排紅罩](https://tecnam.com/wp-content/uploads/2022/04/P-Mentor-INT-3.jpeg)和[雙座照片](https://tecnam.com/wp-content/uploads/2022/04/P-Mentor-INT-4.jpeg)可見並排兩座淺色飾帶與內襯分段。加三具開關護罩側板、鉸軸和燈點，坐墊兩側做出長條隆起。依[飛行手冊](https://blueskyaviation.cz/wp-content/uploads/2023/12/Tecnam_P-Mentor_OK-MNT.pdf#page=175)保留與 P2010 相似的煞車踏面，座艙採本型雙桿。紅罩固定顯示，無法核定鉸軸內部及布套厚度。

### p2010 P2010 TDI

[原廠 CD-170 規格](https://tecnam.com/aircraft/p2010-tdi/)、[全板](https://tecnam.com/wp-content/uploads/2020/12/2010-tdi-interior-1.jpg)與[開關近照](https://tecnam.com/wp-content/uploads/2020/12/2010-tdi-interior-2.jpg)可辨分組黑色翹板、紅色選油盤及單功率桿。[右後門照片](https://tecnam.com/wp-content/uploads/2020/12/2010-interior-15.jpg)可見前座椅背及後座空間。補開關隔條與選油指示短畫，前椅背增彈性袋口、兩側摺邊與插入文件。依[手冊](https://www.fliegerclub-traunsee.at/download/80/tecnam-p2010/4392/afm_p2010_tdi-teil1.pdf#page=185)保留 Tecnam 踏面造型。右後門照片取自 P2010 系列，袋深及填充物為示意。

### p2006t P2006T NG

[雙發規格](https://tecnam.com/aircraft/p2006t-ng/)、[GCU 477 與主板](https://tecnam.com/wp-content/uploads/2024/04/P2006T-NG-AVIONICS-15-scaled-1.jpg)、[黑藍雙組桿座](https://tecnam.com/wp-content/uploads/2024/04/P2006T-NG-AVIONICS-1-scaled-1.jpg)及[菱格椅照](https://tecnam.com/wp-content/uploads/2024/04/P2006T-NG-INTERIOR-12-scaled-1.jpg)可見下排紅罩和頭靠內緣。加紅罩凸筋及轉軸、油門弧面刻度、頭靠襯框與固定釘。四席保留同款菱格軟墊，雙發台獨立建形。艙寬 1.22 公尺仍按[早期 P2006T 圖冊](https://tecnamair.com/wp-content/uploads/2020/05/P2006T-180910-w_compressed.pdf#page=6)估算，刻度不對應實際轉速。

## 運動與輕型機

### xcub CC19-180 XCub

[原廠規格](https://cubcrafters.com/xcub)、[大屏面板](https://cubcrafters.com/assets/breakthrough/xcub-glass-autopilot-960-1d29107b1e1cca2dee3185c0b5bebc44da0b11f7accf30f832caf5aadd8097b4.jpg)和[前排腳艙、座椅及後座地圖屏](https://cubcrafters.com/assets/xcub_slides/cross-country-cub-flying-960-b7ce48222e785e16e83cbacfb91cc1a997f4796a5737fb3e3ee859615b594cae.jpg)可見分段皮面、成排斷路器與擴口握把。補六位斷路器、握把拇指凹槽與按鍵、肩墊拼片及下緣縫線。保留恆速槳藍桿。照片中踏面明暗橫帶及兩側導桿與 SS 相符，故共用改為真開孔的踏板。XCub 足艙較暗，孔數與後座背面支承借用 [SS 近照](https://cubcrafters.com/assets/ss_slides/g3x-garmin-panel-960-804e40a0cb29754b6a1e4031c43f9381851c93844bbd33ef07d47ff7baf70d24.jpg)推估，未核到零件號。

### carboncub CC11-160 Carbon Cub SS

[原廠規格](https://cubcrafters.com/carboncub/ss)、[標準儀表配置](https://cubcrafters.com/assets/carbon-cub/carbon-cub-standard-panel-1224-8214020f79c3b84c88d93a8592c69aa7b0dba5e8c5874e11ad9ae70d3cc7dacb.png)、[G3X 實機](https://cubcrafters.com/assets/ss_slides/g3x-garmin-panel-960-804e40a0cb29754b6a1e4031c43f9381851c93844bbd33ef07d47ff7baf70d24.jpg)和[後座手冊](https://cubcrafters.com/c/wp-content/uploads/2018/11/SSC10000AFM-Rev-H-Statement.pdf#page=157)顯示左油門、細圓管桿頂、成對踏板孔及後座吊布。重建圓管頂端與單鍵、可拆支架固定鈕、吊布橫管和調節扣。與 XCub 保留同形方向舵踏板、補兩側支桿和端銷，孔改為貫穿。固定槳版不裝 XCub 藍桿。表板和腳艙分取兩套選配，未確認同架搭配及吊布受力曲線。

### extrang EXTRA NG

[原廠規格](https://extraaircraft.com/ng/)、[座艙圖冊](https://extraaircraft.com/wp-content/uploads/2024/01/EXTRA-NG_Lookbook.pdf#page=3)及[後座駕駛資料](https://assets.publishing.service.gov.uk/media/65d61630188d77001103883c/Extra-NG_G-MIIL_04-24.pdf)顯示串列分艙、後座主操作和多點束帶。加兩側出風口葉片、後座儀表固定件、兩席肩帶框和雙道縫線。沿用前後同式快扣與織帶截面，儀表及桿位各自定位。後座 G3X、前座 G5 依[另一架雙屏紀錄](https://www.globalplanesearch.com/aircraft/4614189-2021-extra-ng-for-sale-in-krak-w-)，未確認與型錄同機。

### icona5 ICON A5

[原廠規格](https://www.iconaircraft.com/design-and-specs)、[儀表配置](https://cdn1.zohoecommerce.com/ICON-A5_TabbedCarousel_mobile_Garmin_Auto.png?v=1781098268&storefront_domain=www.iconaircraft.com)、[操作手冊](https://www.iconaircraft.com/wp-content/uploads/2021/06/ICA013115-C_POH-A5-ALL-CHAPTERS-ISSUE-B.pdf#page=123)和 [2019 年機座艙第 6 頁](https://globalaircrafts.com/wp-content/uploads/2019-ICON-A5-IN.pdf#page=6)顯示汽車式儀表眉、圓風口、肩側白邊及金屬腳蹬的鏤空支架。補亮邊、多層風口和按鈕中心，兩席加肩部飾邊，腳蹬重建斜撐真孔及下緣止滑橫條。左右鏡射同款殼椅和踏架，孔斜率照右側實拍估算。座椅與航電不同年，未取得同一架椅後遮蔽區全貌。

### velise Velis Electro

[電動雙座規格](https://www.pipistrel-aircraft.com/products/velis-electro/)、[駕駛艙](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electropit-scaled.jpg)與[藍色雙座](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electroseats-scaled.jpg)可見左側六表、右側 EPSI、中央電功率單桿、圓頂泡棉握把及肩帶出口。增下方按鍵列、通風格柵、銀色桿頂單鍵、帶口與頭肩側墊。實拍腳艙同 [Explorer](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerpit-scaled.jpg) 的向外金屬橫桿、內側單臂與短上煞車片，故保留相同踏架，補止滑條和端帽。橫桿直徑與止滑紋數是估值，未將兩型動力控制共用。

### explorer Pipistrel Explorer

[原廠規格](https://www.pipistrel-aircraft.com/products/explorer/)、[雙直屏面板](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerpit-scaled.jpg)與[紅黑椅面](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerseats-scaled.jpg)可見黃色脫鉤件、中央黑藍雙桿和有環邊的深色握把。補屏側旋鈕、脫鉤座、握把上下環邊和中央單鍵，座墊以黑色中脊分出雙紅襯，補頭靠支承。保留 Rotax 油門與螺旋槳調速桿。依同角度的 [Velis 腳艙](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electropit-scaled.jpg)比對，方向踏架與上煞車片造型相符而沿用，未證實同料號或煞車機構完全相同。

## 套材機

### rv10 Van’s RV-10

[原廠四座資料](https://www.vansaircraft.com/rv-10/)、[座艙尺寸圖](https://www.vansaircraft.com/wp-content/uploads/2018/12/interior_rv-10.gif)及[N25CM 面板與另幅座椅照片](https://www.vansaircraft.com/wp-content/uploads/2019/01/10FLY-2-19-Screen.pdf#page=2)可見自裝三屏、下緣斷路器及高椅背。補斷路器帽緣與分組標記，後排補頭部側墊和椅背鉸座。共用套材機座墊放樣與表框，保留 RV-10 雙門與獨立後排。未確認座椅與面板是否同機。N25CM 是單架裝配範例，無法推論所有 RV-10 都有這套電裝。

### rv14 Van’s RV-14A

[原廠型錄](https://www.vansaircraft.com/wp-content/uploads/2019/01/14FLY-e-02012019.pdf)、[14A 面板實拍](https://www.kitplanes.com/vans-rv-14a/)可見雙 HDX 與中央兩具控制器。[雙座側視](https://www.kitplanes.com/vans-rv-14/)與[尾輪型行李艙](https://www.kitplanes.com/taildragger/)顯示座椅後方有低背折板。控制器角落加固定頭，下排加保險件接點，椅背後增加折緣和壓筋。沿用 RV 系列襟翼撥鍵與扣件截面。後方細節借用同家族尾輪型，鉚釘間距和特定套材選配未核實。

### sling2 Sling 2

[雙座規格](https://slingaircraft.com/aircraft/sling-2/)、[早期 MGL 面板](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-mgl.jpg)、[兩張座椅](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-seats.jpg)及[行李艙](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-baggage.jpg)可辨雙圓表、外露支管和行李網。新增圓表短刻度與讀值窗、頭靠管套及行李束網扣。保留 Sling 系列中央台成形方法，這型單屏、滑罩及後方置物面另建。取 912 S 時期照片，未把當前 912 iS 電裝視為這架的標準配備。

### slingtsi Sling TSi

[原廠四座資料](https://slingaircraft.com/aircraft/sling-tsi/)、[2019 年前後排報導](https://nvav.nl/sites/default/files/aircraft_files_types/Sling-TSi.pdf#page=4)和[操作手冊](https://post747.org/media/sling/Sling-4-TSi-Pilot-Operating-Handbook-Rev-3.5.pdf#page=108)可見左側動力控制、藍色選位和後座行李通道。補選位標記與告警燈格，後座坐墊延伸菱格，長物通道另加兩側導條。與 Sling 2 共用少量按鈕、帶扣及中央台截面，保留不同的後座與側門結構。照片以 915 iS 為主，916 iS 機型的告警燈數及後排內裝未核實。

## 滑翔機

### ask21 ASK 21

[原廠串列雙座資料](https://www.alexander-schleicher.de/flugzeuge/ask-21/)、[前艙](https://www.alexander-schleicher.de/wp-content/uploads/2015/03/21-Cockpit-002.jpg)、[後艙](https://www.alexander-schleicher.de/wp-content/uploads/2015/03/21-Cockpit-005.jpg)與 [EC-DUU 儀表](https://www.senasa.es/recursos/adobePDF/2020/pdf/veleros_venta_dic/Ficha%20t%C3%A9cnica%20DUU.pdf#page=4)可辨低而寬的後座表台、成組機械圓表及布面座艙。補大表四角固定頭、後座底板與操縱桿開口軟包邊。與 B 型沿用雙罩、固定輪和串列殼體建法。表位取特定教練機，不能代表全部儀裝。

### ask21b ASK 21 B

[原廠規格](https://www.alexander-schleicher.de/flugzeuge/ask-21-b/)、[前艙](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-026-Cockpit-010.jpg)和[後艙](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-005-Cockpit-003.jpg)可見加高後表台，[帶具](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-006-Cockpit-007.jpg)及[側壁特寫](https://www.alexander-schleicher.de/wp-content/uploads/2018/07/21B-008-Cockpit-004.jpg)可見肩帶出口和細長指標。補綠色配平標尺、帶孔外框與折回織帶。保留 ASK 21 同系艙殼結構及雙罩，後座儀表外形和側邊控制獨立。未確認帶孔背側固定方式，刻度只標相對位置。

### arcus Arcus

[原廠 20 公尺雙座資料](https://www.schempp-hirth.com/en/sailplanes/arcus)和[系列圖冊第 6 頁起](https://www.schempp-hirth.com/fileadmin/schempp-hirth/Resources/Documents/Prospekte/Arcus_Version_2020pdf.pdf#page=6)可辨兩座直式航電、兩側按鍵和寬紅色座墊。[飛行手冊](https://vinon-soaring.fr/en/preparing-your-flights/downloadable-documents/48-useful-documents/49-flights-manuals?download=7%3Aarcus-aava-en#page=108)供核對側邊控制。兩艙加航電按鍵與固定點、寬坐墊紅邊及手柄墊片。沿用同廠滑翔機的束帶和滑軌斷面。部分照片來自有動力版本，僅取前後座與表台位置，本架未加發動機控制。

### ventus3 Ventus-3 Sport

[單座家族資料](https://www.schempp-hirth.com/en/sailplanes/ventus/)、[黑色握把與儀表](https://www.schempp-hirth.com/fileadmin/_processed_/8/e/csm_RS1646__MG_8801-schwarzer-Griff_7c9f8d37f0.jpg)和[俯視座艙](https://www.schempp-hirth.com/fileadmin/_processed_/f/4/csm_RS1648__MG_8371_Cockpit_Aufsicht_01b_216dc00fdc.jpg)可辨窄座、紅色包邊和操縱桿下的 U 形凹口。新增插孔套環、下緣飾條、桿根 U 形座緣與側袋收口。保留 Schempp-Hirth 的側開罩和側壁附件生成方法。本架取 18 公尺 Sport，Performance 版的肩寬及個別航電選配未套用。

### as33me AS 33 Me

[原廠規格](https://www.alexander-schleicher.de/flugzeuge/as-33/)和 [D-KLME 試飛報導](https://nordicgliding.com/test-as-33-me-dreamglider/)核對[35 kW 電動自力起飛配置](https://www.alexander-schleicher.de/as-33-wird-zum-elektrischen-eigenstarter/)。[儀表](https://nordicgliding.com/wp-content/uploads/2023/04/AS-33-Me-cockpit-in-flight.jpg)、[控制器](https://nordicgliding.com/wp-content/uploads/2023/04/Motorbetjening.jpg)、[座墊](https://nordicgliding.com/wp-content/uploads/2023/04/IMG_0250.jpg)與[左側壁](https://nordicgliding.com/wp-content/uploads/2023/04/IMG_0252.jpg)可見單一垂直功率桿、護框、滾花旋鈕和綠邊絎縫。補旋鈕溝紋、啟動護架、面板固定頭及綠色包邊。保留通用滑翔機壓條與束帶，馬達控制另建。

實機把桿推到第一卡位伸出馬達，繼續往上才加功率，拉到底收回。檢視器每個可動網格只接受一個通道，因此同一滑槽分兩個拖曳區，帶箭頭的下段卡位向下 17 mm 對應 `mast`，上方握把向上 45 mm 對應 `power`。補專用近景。這是單桿分段操作示意，兩段行程為估值，實機沒有第二支伸收桿。模型未模擬連鎖、槳葉定位和自動收放時序。
