# Leonardo 與 Kopter 六型直升機內裝

`tools/rotor_leo.py` 以公尺建立連續艙室，從前方腳部觀察窗到後艙壁都在同一個座標系。機體右側為 +X，上方為 +Y，機鼻為 −Z。各型依實拍和公開尺寸重新放樣。照片只用於觀察，幾何、刻字、織帶和顏色均由程式建立，無照片貼圖。這些模型供圖鑑觀察，不能用於操作訓練、裝備安裝或適航判定。

## 展示配置

尺寸依序為客艙寬、高、長。表內前座包含左前席，後座由前往後列，箭頭指乘客面向機鼻 ↑ 或機尾 ↓。座位數包含前座，與同型機最大載客量分開計算。

| ID | 展示型 | 客艙尺寸（m） | 前座與客艙 | 總席數 | 動態顯示面 |
|---|---|---|---|---:|---:|
| `heli` | AW139 | 2.10 × 1.42 × 2.70 | 2 ＋ 4↓、4↑、4↑ | 14 | 5 |
| `aw109` | AW109 Trekker | 約 1.56 × 1.29 × 2.08 | 2 ＋ 3↓、3↑ | 8 | 4 |
| `aw119` | AW119Kx | 1.61 × 1.28 × 2.10 | 2 ＋ 3↓、3↑ | 8 | 3 |
| `aw169` | AW169 | 2.05 × 1.32 × 2.77 | 2 ＋ 4↓、4↑ | 10 | 5 |
| `aw189` | AW189 | 2.43 × 1.42 × 3.47 | 2 ＋ 4↓、4↑、4↑、4↑ | 18 | 5 |
| `aw09` | AW09 開發構型 | 1.59 × 1.42 × 2.13 | 2 ＋ 4↑ | 6 | 3 |

AW169、AW139、AW189 的客艙基準、駕駛艙與座椅照片見 [Leonardo《AWFamily》共同座艙、客艙及尺寸對照](https://helicopters.leonardo.com/documents/16114711/18087930/body_BROCHURE_AWFamily_Mk217.pdf?t=1548263523032#page=4)。表中為名義包絡，各處可用淨寬、淨高會受弧形頂棚、內襯和設備影響。AW09 採中央艙地板寬與全艙最大高度，長度合計中段及後段。Trekker 的三項為依外型、滑門和座距推估。

### AW139

參考 [原廠駕駛艙照片](https://helicopters.leonardo.com/o/adaptive-media/image/32219158/w_960/AW139%2031907%20C5D_7457.jpg?t=1745847398452)、[Primus Epic 航電配置表](https://helitrader.com/wp-content/uploads/2023/05/AM604_AW139-Year-2010.pdf#page=7) 及 [原廠醫療版圖冊第 5、6 頁](https://helicopters.leonardo.com/documents/16114711/32177167/AW139_LDO_brochure-new.pdf?t=1791985657451#page=5)。

左右各一組直式雙屏，兩組之間留較寬的備用儀表、檢查單夾及按鍵區。中台為雙鍵盤、中央控制列和後段小屏，前座用淺色椅墊。後段沿用本站外模的 12 席配置，設三排橫向底架、長扶桿、雙窗滑門、固定尾窗與後壁通風帶。醫療版照片用於核對色調、門框與座椅結構，展示艙沒有擔架或醫療架。

### AW109 Trekker

依 [Leonardo 機型資料](https://helicopters.leonardo.com/en/products/aw109-trekker)、[三屏座艙近照](https://helicopters.leonardo.com/o/adaptive-media/image/32216186/w_960/AW109%20Trekker_Medical%20rescue%202.jpg?t=1681814157132)、[正面全景](https://helicopters.leonardo.com/o/adaptive-media/image/32216382/w_960/AW109%20Trekker_Security%20Services_Advanced%20technology%20and%20safety_new.jpg?t=1688552072345) 及 [Sloane 收錄的原廠圖冊第 6 頁](https://www.sloanehelicopters.com/_/uploads/body_BROCHURE_AW109Trekker.pdf#page=6)。

選用 Genesys Aerosystems 三面直屏，左右主飛行顯示間的引擎屏偏向右座，左屏旁保留備用小屏及圓表。高拱遮光罩下方為窄台與成對紅色控制柄。後艙有雙窗滑門、門後實心風口板、窄長中央頂燈與藍色獨立椅。取三對三相向六席，照片中的其他任務選配未列入。

### AW119Kx

依 [AgustaWestland 舊版 AW119Kx 圖冊第 3、4 頁](https://kaigaibussan.co.jp/wp-content/themes/kaigaibussan/pdf/aw119kx.pdf#page=3) 的皮革客艙、Garmin 儀表及尺寸表，並對照 [Leonardo 航電選項](https://helicopters.leonardo.com/en/products/aw119kx) 與 [兩種面板的實拍對照](https://helicopters.leonardo.com/o/adaptive-media/image/32217906/w_960/AW119KX_MEDICAL%20AND%20RESCUE%20SERVICES_Outstanding%20technology%20and%20safety.jpg?t=1680609326445)。

採舊版 Garmin G1000H 的右偏雙橫屏、下置備用屏及窄台。左側圓表、無線電與旋鈕位置為示意。現行資料另列 Garmin G1000NXi 與 Genesys IFR 方案，請勿把本模型當作 IFR 版的面板。兩側各有一大片滑門窗，後方留一片固定窄窗。米色對座、皮革滾邊、木色飾條及座下櫃採商務配置，非警用任務設備。

### AW169

依 [Leonardo《AW169 Energy Services》第 5、6 頁的實拍與配置](https://helicopters.leonardo.com/documents/16114711/0/LDO_AW169_Brochure_2025.pdf/7f0a85a8-65cb-1b08-ce1e-b2be5637ea9d?t=1742381221152#page=5) 及 [短鼻型三視圖](https://sloanehelicopters.com/_/uploads/AW169_Brochure.pdf#page=16)。

主板採三面橫屏、兩組下置旋鈕、右側備用儀表和外掛導航平板。雙觸控台以分格亮面表示。客艙依照片取兩排各四席相向，保留中央寬敞空間、淺灰坐墊、高背開口框、懸架、雙頂軌、雙窗滑門及較高的小尾窗。未配置吊掛、風場人員轉運或醫療裝備。

### AW189

依 [Leonardo《AW189 Energy Services》第 5、6 頁](https://helicopters.leonardo.com/documents/16114711/0/BROCHURE%2BAW189%2BEnergy%2BServices.pdf/52c92220-2d38-b9c6-460d-5ad57b19957c?t=1742377594180#page=5) 的四面 8 × 10 吋顯示器、中央控制台、藍色座椅和海上運輸艙內實拍，外形另參考 [EASA AW189 評估報告三視圖](https://www.easa.europa.eu/sites/default/files/dfu/certification-experts-docs-oeb-reports-agusta-AW189-Draft-OEB-Report-10-01-14.pdf#page=16)。

升高的中央眉罩、兩組寬屏、中央小圓表、下方散熱片與線束、雙鍵盤及分列控制板均單獨配置。四排座椅每排分成左右兩對，中間留通道。兩側均為前固定窗、雙窗滑門及後固定窗。高背織帶、座椅導軌與頂部個人燈組依海上人員運輸照片估製。後壁小蓋只表示內飾，不連通行李艙，也未模擬救生筏。

### AW09

依 [Leonardo 型錄及 G3000H 說明](https://helicopters.leonardo.com/en/products/aw09)、[開發機座艙照片](https://helicopters.leonardo.com/o/adaptive-media/image/32210481/w_960/AW09_next_generation_final.png?t=1722521434733)、[紅色肩帶座椅](https://helicopters.leonardo.com/o/adaptive-media/image/32210530/w_960/Superior%20flying%20experience.jpg?t=1678267921565)、[原廠試飛圖冊](https://helicopters.leonardo.com/documents/16114711/0/BROCHURE%2BAW09.pdf/92a4e520-7cd7-fc11-9528-4fc4d3702265?t=1694165614584#page=3) 及 [THI 01/2025 的內部尺寸與艙門表](https://heliflite.com.au/wp-content/uploads/2025/07/BROCHURE.pdf#page=30)。

前艙中央窄雙屏、低窗、扇形前框、頂板和座椅取自開發階段影像，航電名稱依公開型錄。兩者可能屬不同批次。採前二後四席，左前座保留示範用雙操縱，因此與單人駕駛載五客的選配仍有差異。滑門設上下窗，後方保留裝載地板、繫固環及兩扇斜背門。原廠前、中、後艙地板長分別為 1.27、1.09、1.04 m，後門開口為 1.27 × 0.98 m。後段收束和門框角度以近似斜面表現，內裝後門固定，僅側滑門可動。

## 動作和驗收範圍

每型 10 個三語鏡位。前五個為全景、右座、左前座、中央台及頂板。其後可看客艙、側滑門、機型專屬區域和踏板。每型 12 組關節，包含兩支雙軸週期變距桿、兩支總距桿、四個成對反向踏板、兩個頂板開關及兩扇側滑門。兩側滑門隨外部 `cabin_doors` 聯動，內部以一段外偏後滑近似外模的分段滑座。兩者的門緣軌跡不逐點相同。前門、後裝載門、座椅調整柄、收納櫃和其餘開關屬固定細節。

網頁動態顯示面由共用檢視器繪製。水平控制台、備用圓表指針、無線電與燈號有靜態示意，無航電選單或飛行物理。窗框為實際開孔並保留密封條與厚度，背景由網站提供。座椅與窗框站位、玻璃曲面、開關數量、配色、儀表內容及操縱行程均有估製成分。

由共用入口 `tools/rotor_interiors.py` 傳入上述 ID 建立模型，背景驗收使用 `tools/check_executive_interiors.py`。幾何抽樣針對動件相對靜件、動件彼此掃掠範圍及鏡位前方淨空。另以射線核對兩側滑門主窗中心、窗框內面和開門後下方空間。抽樣未涵蓋所有連續姿態、每一個固定飾件的相接面或實際乘員的活動空間。

### 本機驗收紀錄

六型合計 64 席、60 個鏡位、72 組關節和 25 個動態顯示面。原始 JSON 單機約 0.72～1.44 MB，單一網格最多 4,816 個頂點。第一次 11 點檢查發現 Trekker 左總距桿與門框、Kx 和 AW09 外側腳蹬與下窗的干涉。調整窗框放樣、總距桿橫向位置與腳蹬站位後，101 點檢查又發現 AW169、AW189 的滑門扶手在起步時擦到後框。縮小內側扶手突出量後，六型均通過 101 點檢查，週期變距桿另交叉五段俯仰。12 扇側滑門均通過主窗與下方通道射線檢查。此處僅記背景幾何測試，網站和可攜檔由共用流程另驗。

### 操縱桿外形補充

本次沿用各型原鉸點及行程。依上列原廠照片，AW139 採側彎桿、偏置握把和分列紅色開關，Trekker 採寬扁桿頭、側撥桿與不對稱總距桿護邊。Kx 的外側紅色按鈕及淺色開關座取自同型另一航電配置，Garmin 照片未完整顯示兩桿，不能確認兩版零件相同。

AW189 依 [英國 AAIB G-MCGT 附錄 B 圖 B-2](https://assets.publishing.service.gov.uk/media/65cb8411103de2000eb8f3a6/AW189_G-MCGT_03-24.pdf#page=35) 表現帶凹口的週期桿頭、雙圓控件、總距桿三護蓋和下側按鈕。AW169 參照 [AAIB G-UNIB 圖 9](https://assets.publishing.service.gov.uk/media/6501c2305b0738000d029e23/AW169_G-UNIB_10-23.pdf) 的分段套筒和斜置開關座。本展示艙未裝吊掛，省略該機吊掛專用切斷護蓋及升降開關。

AW09 依開發機照片採短小週期桿頭，總距桿的帶護蓋選擇開關依 [RotorHub 試飛紀錄](https://www.rotorhub.com/flying-the-aw09-first-through-the-door/)。照片遮蔽處、護蓋位置、桿徑、握把剖面及按鈕配置均為近似，無獨立開關功能。前述 101 點驗收紀錄屬本次握把修訂前版本，修訂後由共用流程重驗。
