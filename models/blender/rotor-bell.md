# Bell 五型直升機的駕駛艙與客艙

`tools/rotor_bell.py` 由 `tools/rotor_interiors.py` 呼叫。各型從機鼻到後壁是同一個連續空間，單位為公尺，地板為 Y = 0，右為 +X，前為 −Z。右座為主駕駛。雙駕駛配置含左座操縱裝置，前排左座計入全機座位，不能在表列人數之外再加乘客。

| 站內 ID | 選用配置 | 前排＋客艙 | 展示艙寬 × 高（m） | 動態顯示面 |
|---|---|---:|---:|---:|
| bell505 | Jet Ranger X，G1000H NXi | 2＋3 | 1.420 × 1.35 | 3 |
| bell407 | 407GXi，G1000H NXi | 2＋5 | 1.364 × 1.20 | 2 |
| bell429 | 429，BasiX-Pro 雙駕駛 IFR | 2＋6 | 1.520 × 1.24 | 5 |
| bell412 | SUBARU BELL 412EPX，BasiX-Pro | 2＋13 | 2.400 × 1.35 | 7 |
| bell525 | 525 Relentless，G5000H 海上運輸配置 | 2＋16 | 2.190 × 1.37 | 7 |

寬高為建模基準，取客艙主截面的名義寬度與中央高度。機鼻收窄、弧形頂棚、內襯、滑門和地板鋪面都會影響局部淨空。尺寸表以外的前後站位、椅背曲線、窗角、導軌、握把、踏板和儀表罩依照片及圖示估算。下列頁碼採 PDF 檢視器頁序，自封面算第 1 頁。產品規格書同時包含實拍、示意圖及選裝圖，分別用於判讀形狀及配置。所有幾何、配色、標線和實體按鍵都以程式建立，沒有把照片或規格書截圖作為材質。

## 505 Jet Ranger X

- [Bell 505 原廠產品頁](https://www.bellflight.com/products/bell-505)與[實拍駕駛艙](https://cdn.prod.website-files.com/6978d5f2a9c9b84d0424a948/698de187280d1c82c8fe5507_bell-505-cockpit.webp)可見低窗沿、側滑小窗、彎折週期桿與前座之間的短中央台。[2026 年 2 月原廠規格書](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb538ffc72fa88d62ad45c_bell-505-product-specifications.pdf)第 8、14、16、22–23、29 頁列出雙 10.4 吋螢幕、電子備用姿態模組、內部尺寸、後壁座椅和三扇門。
- 依內部尺寸 A、D 建立寬高。主板左側為多功能頁、右側為飛行頁，兩屏之間有按鍵列，上方隆起處為備用屏。採駝色座墊、平地板、繫留環及三張壁掛式後座。第 8 鏡查看左後鉸門，右後方保留固定窗。後座未模擬摺收或拆卸。

## 407GXi

- [Bell 407GXi 產品頁](https://www.bellflight.com/products/bell-407)及[原廠規格書](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb30a60c9120b092852edf_bell-407gxi-product-specifications.pdf)第 13–15 頁的艙體圖、實拍和儀表板圖顯示雙螢幕上方為空速表與高度表。第 25 頁列出後向兩席與前向三席，第 29 頁區分左右後門。
- 灰色不對稱階梯主板配圓形備用表、外側雙風口、中央台、頂板斷路器和煞車柄。第 9 鏡可近看備用表，表針和刻度僅示意。座椅採灰綠雙色，客席為單肩帶，後向座之間保留雙杯架。左側加窄前扇，右側窄窗固定。艙寬依座位與圖面估算，高度取圖面約值，杯架依鏡位視線調整了高度。

## 429

- [Bell 429 產品頁](https://www.bellflight.com/products/bell-429)與[原廠規格書](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a05b857633c289d7ecb2392_bell-429-product-specifications.pdf)第 8 頁為座艙照片，第 18、21 頁區分單駕駛與雙駕駛儀表配置，第 27–30 頁提供艙寬、高度、門型、對坐與內裝選項。
- 依雙駕駛配置建立三具直式顯示器、偏右的上下導航機、兩具圓表和上緣控制列。原廠列出的主客艙長約 2 m。採兩排各三席對坐、橫向座軌及四點式束帶，淺色菱紋借鏡選配內裝。未複製特定 VIP 套件。第 6 鏡正看後排，第 7 鏡從左後方斜看後向席，第 8 鏡可看雙側門組中的左側延伸門與滑門。

## SUBARU BELL 412EPX

- [Bell 412 原廠產品頁](https://www.bellflight.com/products/bell-412)與[藍布座椅實拍](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a0c94d1328be7b88ff5ae39_69f9fa2405e89235c2e57cff_be412_interior-webstd.jpeg)可見橫向縫線、長椅支架、頭頂通風板與椅下滅火器。[原廠規格書](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb552895598378b6a59070_subaru-bell-412epx-product-specifications.pdf)第 7 頁為座艙照片，第 12–13、19、26 頁列出顯示器、導航機、標準座椅及肩帶。[較早版本規格書的醫療配置頁](https://manuals.plus/m/e7abcb7e698c91987f32e08abf46b240d3e144883c5509b472bed3a2d01b8fac.pdf#page=22)提供名義艙寬與高度。
- 保留上下分隔側窗、寬遮光罩、四具 6 × 8 吋主顯示器、中央 GTN 位置與上方電子備用表。採標準座椅選項 1，前向四席分成兩張雙人椅，第二排五席，傳動箱兩側各兩席向外。第 7 鏡查看右側外向椅，第 9 鏡看滅火器。滑門含雙窗和下部軟墊，未製作外側摺梯及傳動箱內部。

## 525 Relentless

- [Bell 525 原廠產品頁](https://www.bellflight.com/products/bell-525)、[試飛機中央台實拍](https://cdn.prod.website-files.com/6978d5f2a9c9b84d0424a948/69ca4d60cca6800e60d9bb76_cml_bh-525_interior-aq4u1724.webp)及[原廠資料表](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a298485fab9449211e4f119_bell-525-fact-sheet.pdf)可見四具橫屏、雙觸控器、側置操縱裝置與 16 席海上運輸客艙。[2019 年 Bell 規格書第 21–22 頁](https://www.jubilantenpro.com/Uploads/prospectus/25psf_Bell525ProductSpecifications.pdf#page=21)說明前座 J 形座軌、三排向前及一排向後、每席個別照明與送風。[SAR 型錄第 1、6 頁](https://worldaviationtrader.com/wp-content/uploads/2021/04/525-SAR-.pdf#page=6)補充前風擋與側桿位置。
- 前座右手週期桿與左手總距控制器各有側台。第一排客座向後，另三排向前，每排四席。寬度由每席 20 吋及兩側間距估算，高度採資料表的 137 cm。第 9 鏡查看最後排座下的救生衣袋。展示 J 形軌末段，座椅不旋轉。這是不同年份公開資料組合的試飛／展示配置，未推定為認證量產座艙。依 2019 年配置，駕駛與前排乘客共用前方出入口，內艙不為外模的 crew_door 通道另造前門。

## 操作及範圍

九個鏡位依序由駕駛艙全景、右座、左座、飛控、頂板進入各型客艙與設備特寫。週期桿有俯仰和側傾，總距桿抬升，兩側腳蹬反向動作，頂板有電源及燈光開關。前四型是地板週期桿，525 是短行程側桿。機械位移、轉角與儀表顯示供互動展示，不能據此操作飛機。無線電、消防、煞車柄、通風百葉及未綁定的按鍵為靜態。各型航電畫面由網站繪製，位置和比例參考實機，選單及讀數未逐項還原。

`cabin_doors` 連動左後門、雙側鉸門或延伸門與滑門。滑門同時向外、向後平移，簡化真機先脫離門框再沿軌後移的動作。側窗及前風擋保留實際開孔，供網站顯示停機坪，沒有實體透明玻璃。固定駕駛側窗、後壁和艙內門飾只描述內側形狀，不涵蓋外部蒙皮、行李艙、尾樑或動力系統。

## 重建及檢查

主控端可執行 `python tools/rotor_interiors.py bell505 bell407 bell429 bell412 bell525` 產生五個內艙檔，再用 `D:/blender.exe -b -t 2 --python-exit-code 1 -P tools/check_executive_interiors.py -- bell505 bell407 bell429 bell412 bell525` 檢查組裝成果。本組獨立測試以暫存目錄替代正式輸出目錄，未變動外模。

- 一般 Python 的 `Rotor(k).build()` 與 Blender 背景模式產生的五份壓縮 JSON 逐位元相同。單檔 702,073 至 2,107,054 位元組，最大單網格 2,944 頂點。五型合計 53 席、45 鏡位、66 組動件及 24 個動態顯示面。
- 11 與 101 個位置皆通過共用檢查。週期桿側傾另交叉五段俯仰，腳蹬涵蓋正負行程。412EPX 後門框已內縮，避免滑門下部軟墊在行程初段擦過。動件對固定件採取樣，動件彼此另查三角形掃掠範圍，不能推論所有連續姿態、固定裝飾件相交或真機安全間距。
- 背景模式逐鏡檢視幾何投影，抽查雙側共 34 個窗位的向外視線及 24 個動態顯示面中心前方 28 mm，未發現遮擋。網頁材質、動態頁面及可攜檔的最終驗收屬共用流程。

## 總距桿補充考證與近似

各型保留原來的橫向樞軸、總距行程與左右座站位。前四型共用下段支承管的近似走向，握把、接環、控制頭依下列資料另行建模。照片無法判定的銘牌、開關功能與精確尺寸不作推定。左右座以相同頭部配置示意，各型裝備選項和副駕駛桿實際差異未逐一還原。

- **505**　[原廠座艙照片](https://cdn.prod.website-files.com/6978d5f2a9c9b84d0424a948/698de187280d1c82c8fe5507_bell-505-cockpit.webp)和 [Vertical 試飛報導](https://verticalmag.com/features/back-in-the-game/amp/)顯示固定握把及控制頭右側的 IDLE／FLY 電氣撥桿。以細橫紋、收窄的桿頭和側面撥桿表達，沒有機械旋轉油門。
- **407GXi**　[原廠規格書第 15、26 頁](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb30a60c9120b092852edf_bell-407gxi-product-specifications.pdf#page=15)顯示總距桿上的油門及向左延伸的橫式開關盒。保留單段握筒、端環、上方開關分區與左下角紅色護蓋。握筒縱紋為材質示意。
- **429**　[原廠雙駕駛配置圖第 21 頁](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/6a05b857633c289d7ecb2392_bell-429-product-specifications.pdf#page=21)可辨兩段握筒、上端兩側紅色控制件及控制頭右側延伸部。[實機雙油門照片與觸感討論](https://rotarywinggeek.com/its-all-about-the-switch-how-helicopter-designers-need-to-think-about-the-human-in-the-cockpit/)支持兩段表面有別。以光面及環紋區分，未指定紋路對應的引擎序號。
- **412EPX**　[原廠規格書第 7 頁照片及第 17 頁設備說明](https://cdn.prod.website-files.com/69962e7c529fad1593d62066/69fb552895598378b6a59070_subaru-bell-412epx-product-specifications.pdf#page=7)用於寬矩形面板、面板四角、上下分區及桿頸亮色接環。[412 系列控制機構資料](https://www.scribd.com/document/991562808/412-76-Bell-412-Engine-Control-System)用於雙段旋握外形參考。EPX 照片未完整呈現下段，分界、開關輪廓及表面處理屬近似，未套用舊型引擎控制邏輯。
- **525**　依[原廠試飛機座艙近照](https://cdn.prod.website-files.com/6978d5f2a9c9b84d0424a948/69ca4d60cca6800e60d9bb76_cml_bh-525_interior-aq4u1724.webp)右座左手位置，採扶手上方的短曲柄、外展托面及偏側橘色區塊。照片視角有限，按鈕輪廓僅示意。

上述握把與按鈕隨總距桿整組運動，沒有新增油門旋轉或按鍵功能。前節的檔案大小與碰撞抽樣為這次細修前的紀錄，更新後以主流程重建和驗收為準。
