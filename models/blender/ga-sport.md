# 運動及訓練機雙座內裝

[建模程式](../../tools/ga_sport.py) 由 [GA 組裝器](../../tools/ga_interiors.py) 呼叫。六架各有兩個座位，前五個視角看操縱與儀表，第六個從前方回看座椅。照片僅用於比對，未複製成貼圖。下列 PDF 頁碼採檔案順序。

## XCub · xcub

- 依 [原廠 XCub](https://cubcrafters.com/xcub)、[型別資料](https://www.easa.europa.eu/en/downloads/44663/en) 及 [2019 訂購表第 2 頁](https://cubcrafters.com/pdfs/XCub_OrderForm_7-15-19.pdf#page=2) 選 CC19-180 尾輪式。前座駕駛，後座另設桿、腳蹬和油門。左翼根的襟翼桿往下、往後拉，左壁另有藍色槳距柄。
- [玻璃儀表實拍](https://cubcrafters.com/assets/breakthrough/xcub-glass-autopilot-960-1d29107b1e1cca2dee3185c0b5bebc44da0b11f7accf30f832caf5aadd8097b4.jpg) 可見中央橫式主屏、左下備援表、兩側翹板與下緣控制器。[座椅與腳艙實拍](https://cubcrafters.com/assets/xcub_slides/cross-country-cub-flying-960-b7ce48222e785e16e83cbacfb91cc1a997f4796a5737fb3e3ee859615b594cae.jpg) 用來對照皮椅肩部嵌片、四點帶、後座可見的小螢幕與前腳蹬。該組圖亦有圓表版，主板依第一張選配。
- [內裝選配](https://cubcrafters.com/xcub/configure) 有多種組合。此處將後座螢幕與皮椅一起展示，放映地圖示意。後艙網、螢幕支架和置物袋位置為估計，未重現每個袋口及充電埠。

## Carbon Cub SS · carboncub

- 以 [原廠 SS](https://cubcrafters.com/carboncub/ss) 的 CC11-160、CC340 引擎與 [Standard 儀表配置](https://cubcrafters.com/assets/carbon-cub/carbon-cub-standard-panel-1224-8214020f79c3b84c88d93a8592c69aa7b0dba5e8c5874e11ad9ae70d3cc7dacb.png) 建模。四圓表、中央安裝座及下方無線電，上緣一列開關。左下轉速表隨動力變動。保留直管握把與單油門，沒有槳距桿。
- [駕駛艙實拍](https://cubcrafters.com/assets/ss_slides/g3x-garmin-panel-960-804e40a0cb29754b6a1e4031c43f9381851c93844bbd33ef07d47ff7baf70d24.jpg) 為 G3X 選配，用來看左壁油門槽、腳艙導軌、桿和風擋支撐。機械表間距另依上面的 Standard 圖。
- [飛行手冊第 149 頁](https://cubcrafters.com/c/wp-content/uploads/2018/11/SSC10000AFM-Rev-H-Statement.pdf#page=149) 記載左上襟翼桿與單人從前座操縱的限制。[第 157 至 160 頁](https://cubcrafters.com/c/wp-content/uploads/2018/11/SSC10000AFM-Rev-H-Statement.pdf#page=157) 有右側分扇門、左掀窗、後座橫管及吊帶照片。採後座裝妥的雙人配置，附織帶與前緣支承，省略拆座、摺收及鎖片行程。

## Extra NG · extrang

- [原廠規格](https://extraaircraft.com/ng/) 與 [型錄第 2、3 頁](https://extraaircraft.com/wp-content/uploads/2024/01/EXTRA-NG_Lookbook.pdf#page=3) 顯示雙座單殼、315 hp、可調後椅、雙套腳蹬。按紅色皮革實機照片做菱格縫線、深側墊、胯帶、紅色操縱握把、左壁動力柄與雙風口。整組座艙罩向右掀，用外模的 `cabin_doors` 通道。
- [AAIB 的 G-MIIL 報告](https://assets.publishing.service.gov.uk/media/65d61630188d77001103883c/Extra-NG_G-MIIL_04-24.pdf) 說明由後座駕駛，前座儀表簡化。航電另選 [2021 年雙屏配置紀錄](https://www.globalplanesearch.com/aircraft/4614189-2021-extra-ng-for-sale-in-krak-w-) 的後席 G3X、前席 G5。後座沿用型錄中的 Trig 堆疊與兩側備表。兩席操縱桿、腳蹬與油門均連動，無襟翼。
- 前座墊面延用後座縫線意象。降落傘空間、束帶走向、藍色槳距旋鈕推拉量與風擋弓曲率為近似，未模擬座椅調整、煙霧或逃生機構。

## ICON A5 · icona5

- [原廠規格](https://www.iconaircraft.com/design-and-specs) 與 [駕駛實拍](https://cdn1.zohoecommerce.com/ICON-A5_TabbedCarousel_mobile_Garmin_Auto.png?v=1781098268&storefront_domain=www.iconaircraft.com) 顯示並排雙人、低儀表罩、左座上方獨立迎角表、雙大表與中央 G3X。保留右側置物蓋、圓風口、船型下殼、前掀罩框與頂部整機傘握把。
- 依 [手冊第 110 至 112 頁](https://iconaircraft.com/wp-content/uploads/2021/06/ICA013115-C_POH-A5-ALL-CHAPTERS-ISSUE-B.pdf#page=110) 配置中控台的輪形起落架開關、翼形襟翼開關與座間油門。下排左邊是油量，右邊為連動轉速表。迎角貼色弧和小型引擎表為靜態圖例。
- [第 123 至 126 頁](https://www.iconaircraft.com/wp-content/uploads/2021/06/ICA013115-C_POH-A5-ALL-CHAPTERS-ISSUE-B.pdf#page=123) 記載三點捲收式肩帶和電動水舵。[原廠問答](https://www.iconaircraft.com/faq) 說明置物區在雙座後方。以單斜帶、架台、繫網示意，肩帶錨點及內襯分件為推估。水舵開關僅有外觀，外部原有水舵功能保留。

## Velis Electro · velise

- [原廠](https://www.pipistrel-aircraft.com/products/velis-electro/) 與 [規格第 4 頁](https://www.pipistrel-aircraft.com/wp-content/uploads/2026/09/Pipistrel_VelisElectro.pdf#page=4) 列雙座、57.6 kW 電動機。採 [EASA 列出的 Virus SW 128](https://www.easa.europa.eu/en/downloads/20704/en)。依 [儀表實拍](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electropit-scaled.jpg) 排列左六圓表、右側上下螢幕、下方兩個通訊單元、窄面板的四個開關和斷路器。右下 EPSI 使用電力顯示通道。
- [藍色座椅實拍](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/electroseats-scaled.jpg) 可見近中線的雙肩帶及獨立頭墊。[飛行手冊第 7 節](https://www.domergue.aero/wp-content/uploads/Manuel-de-vol-Pipistrel%20-Velis-Electro.pdf#page=179) 說明並排雙操縱、共用功率與襟副翼桿、鷗翼門及無行李艙。保留後隔板和座間握把，沒有活塞機油門組或行李門。功率桿依 [操縱說明](https://old.santamonicaflyers.com/wp-content/uploads/2022/01/POH-Velis-Pilot-operating-handbook.pdf#page=103) 做前後弧形行程。
- 電池資訊與儀表讀值供展示，未模擬電池管理、回充、溫度及實際續航。椅背後未剖開電池組。

## Explorer · explorer

- [原廠 Explorer](https://www.pipistrel-aircraft.com/products/explorer/) 及 [規格第 4 頁](https://www.pipistrel-aircraft.com/wp-content/uploads/2026/09/Pipistrel_Explorer.pdf#page=4) 的 Virus SW 121A 為雙座、100 hp Rotax 912 S3。[儀表實拍](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerpit-scaled.jpg) 的直式雙 G3X、上排雙備表、中央通訊堆疊和黃色拖曳釋放柄與 Velis 不同。[座椅實拍](https://www.pipistrel-aircraft.com/wp-content/uploads/2023/04/explorerseats-scaled.jpg) 對照紅黑分片、黑頭枕和肩帶。
- [飛行手冊第 154 至 159 頁](https://skymaster.com.pl/wp-content/uploads/2025/10/POH-121A-00-40-050_C01-Pilot-Operating-Handbook-1.pdf#page=154) 與 [第 174 頁](https://skymaster.com.pl/wp-content/uploads/2025/10/POH-121A-00-40-050_C01-Pilot-Operating-Handbook-1.pdf#page=174) 可見頂部減速板桿、座間襟副翼握把、黑油門和藍色定速槳柄。襟副翼通道使用 −1 到 1，涵蓋負角端。真機有 −5°、0°、9.5°、20° 四段，模型握把採連續插值。左側獨立行李門連動，另有置物區鏡位。
- 點火、阻風門、拖曳釋放與燃油選擇器只做外觀。行李艙取選配底板，繫網、門框與後隔板尺寸依可用空間估計。

## 共用範圍與驗證

- 腳蹬組平移回樞軸後，XCub 與 Carbon Cub SS 的網格相同。兩張 CubCrafters 照片都能看到橫向止滑條和金屬踏面。SS 的孔位較清楚，XCub 前艙較暗，兩型採同一近似踏面，後席沿用前席硬體，座距與腳蹬站位各自設定。
- Velis 與 Explorer 的原廠近照都可見單直臂、往外伸的銀色橫管及上方短煞車片。兩型共用這組可動件，包含同一示意樞軸與行程。未查到足以區分同系腳蹬料號、臂長或連桿的資料。上述兩組的幾何相同不代表實機零件可互換。
- 同廠機型另共用部分艙架、門框和座椅斷面。六型均共用開關、螢幕邊框、帶扣、部分繫網及桿件生成方法。窗戶與座艙罩只建不透明的框、柱和門片，透明區留空。幾何採公尺，寬高為展示段包絡，未取得各機內部工程圖。操縱角度、鉸鏈位置與儀表符號為示意。
- 以 `GA(k).build()` 在隔離目錄生成六份模型，另複製對應外模。Blender 背景模式載入 `check_executive_interiors` 後覆寫其 `ROOT` 至隔離目錄，逐機抽樣 101 個位置，雙軸桿另交叉五段俯仰。六機共 61 個鏡位、82 個動件通過檢查，並以離線幾何試算圖複查代表鏡位。抽樣未檢出被測干涉，未涵蓋全部靜態接縫與連續姿態。網頁儀表、整合匯出與成品回讀由主流程驗證。
