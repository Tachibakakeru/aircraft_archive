# 雙發直升機內裝｜H160、H175、H215、H225、S-92A+

本組由 [rotor_super.py](../../tools/rotor_super.py) 建模，透過 [rotor_interiors.py](../../tools/rotor_interiors.py) 匯出。每型有獨立的連續艙體，從風擋、兩個駕駛席一直延伸至後壁或尾艙。前後艙之間保留中央視線。窗框、儀表外殼、座椅、繫帶和設備均為程式建立的幾何。實拍、技術圖和型錄只用來比對，沒有把照片、原圖標誌或原廠模型打包進內裝。

## 展示配置

尺寸單位為公尺。表中寬、高指後艙代表斷面，燈具、內襯、窗框和安裝件會占用局部空間。座位含兩名駕駛，未計擔架。下表區分主顯示器、輔助儀表及任務裝備，螢幕數量不等於座位數。

| ID | 代表艙寬 × 高 | 駕駛艙布置 | 後艙 | 總座位 | 活動組 |
|---|---|---|---|---:|---:|
| h160 | 1.83 × 1.45 | Helionix 四面直式螢幕、中央凹槽、右下備用儀表 | ACH160 風格兩對相向座椅 | 6 | 12 |
| h175 | 2.13 × 1.40 | 四面直式螢幕、中央橫式任務屏、備用儀表 | 兩組相向四人排，16 席 | 18 | 12 |
| h215 | 1.80 × 1.47 | 雙側主飛行與導航屏、中央上下疊屏、圓表與備用儀表 | 兩段背靠背帆布長椅，共 14 席，加繫留貨物 | 16 | 12 |
| h225 | 1.80 × 1.45 | 四面寬屏、下方小型引擎與備用儀表、上緣圓表 | 1 個感測器操作席、7 個勤務席及三層擔架 | 10 | 12 |
| s92 | 2.00 × 1.83 | 五面主屏、上方備用表與中柱羅盤、下方雙控制顯示器 | 19 席海上接送、偏置走道、尾部行李隔網 | 21 | 11 |

## 逐型依據與取捨

### H160-B／ACH160

- [Airbus H160 型錄，PDF 第 6、7 頁](https://mediaassets.airbus.com/pm_38_379_379531-jleg6b4eug.pdf?fileName=brochure-h160.pdf#page=6) 提供白色獨立座椅、深色座間櫃、波紋地毯、大側窗和天花燈列的參考。第 7 頁醫療艙照片另用來看前後艙銜接及滑門輪廓。[AERO 2025 展出實機的座椅照片](https://commons.wikimedia.org/wiki/File:ACH160,_AERO_2025,_Friedrichshafen_(P1046416).jpg) 可對照商務版座椅。
- [Airbus H160 地面救援手冊，第 26、27 頁](https://www.airbus.com/sites/default/files/2025-01/h160_ground_rescue_booklet_original-issue-february-2021.pdf#page=26) 提供右座椅背急救包、主板中央空位、下排通風口與頂板分區。[BLAK Aviation 列出的客艙參考尺寸](https://www.blakaviation.com/featured-aircraft/airbus-h160) 為長 2.44、寬 1.83、高 1.45。
- 駕駛艙採 H160-B 基本布置，後艙採 ACH160 造型。照片可直接辨識一對座椅，前方反向一對和座間控制面板為依照片延伸的四席展示方案。側櫃、椅距及地毯曲線均為近似，四席不代表 H160 的載客上限。

### H175／EC175 B

- [Airbus H175 型錄，PDF 第 7 頁](https://mediaassets.airbus.com/pm_38_379_379534-me2hgd9vsv.pdf?fileName=brochure-h175.pdf#page=7) 的進場實拍可見中央寬屏、其右上方小表、左右直式顯示器、雙鍵盤和中央掌托。主板上緣在中間升高。
- [Airbus H175 早期型錄，PDF 第 4、7、18 頁，公開存本](https://s3728f283e85acd32.jimcontent.com/download/version/1613816670/module/9055155220/name/Airbus%2520H175%2520Helicopter%2520Brochure.pdf#page=7) 的實拍顯示藍色椅套、開框頭枕、淺色肩帶和錯列對坐。第 18 頁給出 4.10 × 2.13 × 1.40 的客艙長寬高。[原廠地面救援手冊第 3 頁](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master_ec175_ground_rescue_booklet.pdf#page=3) 列出油氣勤務 16 人。
- 選配中央任務螢幕。兩組對坐以略為橫移的四人排表現，實機另有不同排法。座下橘色包、吸能座架、肩帶調節器和通風頭為外觀示意，椅架不模擬吸能變形。

### H215／AS332 L1e 長機身

- [Airbus H215 型錄，PDF 第 3、5 頁](https://mediaassets.airbus.com/pm_38_379_379537-bi15bmaais.pdf?fileName=brochure-h215.pdf#page=3) 顯示中央風擋下窄上寬、左右各兩大屏、中央上下儀表、頂部雙把手，另有多用途艙的長椅、金屬橫管和內襯實拍。
- [Eurocopter AS332 L1 Technical Data，PDF 第 7 頁](https://www.aviatorsdatabase.com/wp-content/uploads/2013/07/AS332-L1.pdf#page=7) 標示艙寬 1.80、前段高 1.47、後段局部高 1.55、門寬 1.30、長 6.81，並附繫留點與艙底開孔圖。採用 L1 的機身尺度，航電以較新的 H215 型錄為準。
- 模型以 5.15 平地板加 1.66 上斜尾段表現長度，未重現後段完整升高。背靠背椅每側分為 3 席和 4 席，後部留給貨箱。這是混合載運示例，座椅和貨箱的數量、間隔與綁帶路線沒有對應特定營運人的裝載表。

### H225／EC225 LP 搜救型

- [Airbus H225 型錄，PDF 第 3 頁](https://mediaassets.airbus.com/pm_38_379_379546-kkc8jtj990.pdf?fileName=brochure-h225.pdf#page=3) 的座艙實拍可見四面連續橫屏、左右圓形儀表和兩個下置小屏，旁圖顯示後艙任務操作員。門窗比例另參考同冊搜救照片。
- [Eurocopter EC225 Technical Data，PDF 第 5、7、9 頁](https://www.aviatorsdatabase.com/wp-content/uploads/2013/07/EC225.pdf#page=5) 列出搜救艙的 FLIR 操作台、機組或獲救者席位和三層擔架。剖面圖的主艙寬 1.80、高 1.45、平地板長 5.69、門寬 1.30。第 9 頁列出 AHCAS。
- 左前操作台有靜態瞄準畫面、鍵盤與搖桿，左側架設三層擔架，右側保留吊掛口、螺旋線手控器與急救用品。席位按示意圖取捨，束帶、氣瓶和操作台細節為建模推估。外側吊機由外模負責，內裝手控器和擔架保持固定。

### S-92A+ 海上接送

- [Sikorsky S-92 多任務型錄，PDF 第 7、12、14 頁](https://www.lockheedmartin.com/content/dam/lockheed-martin/rms/documents/s-92/9244_S-92%20MM_Brochure_2024_1.pdf#page=7) 提供載客實拍、19 席俯視布置、駕駛艙照片、尾坡道和行李艙。主艙採左二右一共六排，登機區對側另設一席，右側登機口後方保留偏置走道。
- [Sikorsky S-92A+ Offshore 技術頁，第 2 頁](https://sikorskyaircraftcorporation.net/content/dam/lockheed-martin/rms/documents/s-92/9106_S-92A%2B_TI_OffShore_2023.pdf#page=2) 標示寬 2.00、高 1.83。[Offshore Norge 直升機甲板手冊，第 88 頁起](https://www.offshorenorge.no/contentassets/8925fa2f287f498a9210f1204205bf45/074---recommended-guidelines---helideck-manual-rev.-05---01.10.26.pdf#page=88) 說明 S-92A 有多種進出門。本例選右側全高滑門，尾坡道固定在關閉狀態。
- 站內 ID 沿用 [S-92A+ 新造型](https://news.lockheedmartin.com/2026-03-06-Sikorsky-Ramps-Up-Production-of-New-Variant-S-92-Helicopter)。駕駛艙面板、客艙配置和尾部貨架主要取自 S-92 系列公開照片。沒有據以確認每架 A+ 的選配航電與門型。客艙座椅區長 5.96 為配合六排及前門的估值，後面另接行李區。

## 建模與驗證範圍

- 座標為右方 +X、上方 +Y、前方 −Z，地板 Y = 0，後艙自 Z = 0.80 開始。各型分別定義風擋上下緣、立柱位置、罩板、座艙寬度、後艙斷面及各窗站位。機身外模與內裝是獨立場景，窗孔直接看向網站停機坪。滑門共用外模的開度訊號，採外置直線軌道，省略先外移解鎖、連桿及門封壓縮，門數與行程依本組內裝配置。
- 每型九個三語鏡位。前五個依序為全景、右座、左座、中央台、頂板，後四個用於各型後艙及任務設備。兩根駕駛桿各有左右及俯仰軸，另有兩支總距桿、四個對向踏板、儀表與燈光翹板、客艙滑門。其餘扳鍵、圓表指針、布帶及裝備為靜態。動態螢幕由網站繪製，字樣與開關排列採示意，沒有復刻可供實機操作的航電邏輯。
- 整合重建可執行 `python tools/rotor_interiors.py h160 h175 h215 h225 s92`。幾何驗證使用 `D:/blender.exe -b -t 2 --python-exit-code 1 -P tools/check_executive_interiors.py -- h160 h175 h215 h225 s92`。本組開發測試將輸出與檢查器根目錄指向獨立暫存區。
- 2026-12-27 本機抽驗五型。101 點檢查含駕駛桿另交叉五段俯仰、左右踏板正負行程、動靜件相交、不同動件的三角面掃掠包絡及鏡頭前方淨空，均通過。另以射線檢查 48 個側窗中心及 9 扇滑門全開後各 35 個開口取樣點，均可穿過艙壁。這項測試只查內襯與門扇，沒有量測人員通行尺寸。取樣無法保證連續姿態、各靜態飾件相互間或任意角度的幾何完全無誤。
- 另以 460 × 292 畫幅、水平和垂直每 4 像素一道射線抽查 45 個鏡位。H175 第 8 鏡位曾有一道射線穿到固定窗右上緣的膠條背面。合併膠條材質後用相同取樣重驗，該點已經消失。未觀察到整片窗框反向或開口遭遮擋。此項使用幾何射線，沒有測試瀏覽器的實際光柵化。
- 五份 JSON 約 0.81–1.86 MB，單一分材質網格最多 8,960 個頂點。重新產生的位元組與測試檔及本次整合輸出一致。網站行為、外模同步呈現與可攜匯出由整合流程另驗。

## 總距桿外形補充

左右席保留原來的鉸鏈、行程與聯動。桿身、握把、下扳機與桿頭改在同一局部軸上組裝。扳機及鍵帽隨總距桿整體移動，沒有獨立操作。以下資料沒有提供製造尺寸，握把截面、鍵帽間距及顏色均為目視近似，不依外觀指定按鍵功能。

- **H160**　[巴西 ANAC H160-B 操作評估，第 15、29 頁](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOp_H160_B.pdf#page=15) 說明總距握把整合自動飛控、單發限制、雨刷、著陸燈與浮具控制，以及扳機與摩擦力的關係。以收腰握把、向前展寬的桿頭、方向帽及分開的翹鍵表現多組輸入。
- **H175**　[ANAC EC175 B 操作評估，第 33 頁](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOp_EC_175_B.pdf#page=33) 可核對握把扳機與摩擦力。搭配上列 Airbus 進場照片，採較直的握段與圓角頂板，將拇指操作區和前端按鈕分層。兩型 Helionix 的公開資料未完整顯示所有按鍵，這兩種分區是展示近似，不能據此判定原廠零件或開關數量不同。
- **H215、H225**　[歐洲旋翼機論壇資料，第 37 頁圖 24](https://dspace-erf.nlr.nl/server/api/core/bitstreams/5563a884-dc87-423a-a8bf-38871090c0d2/content#page=37) 的 AS332 L2 線圖可辨識彎頸、握根側盒、寬桿頭、滾紋開關及圓形方向控制。兩型均借用這套家族輪廓，沒有資料足以確認 L1e、EC225 LP 與 L2 的握把料號相同，也未按搜救任務推定額外選配鍵。
- **S-92A+**　依 [英國 AAIB G-IACC 報告圖 1](https://assets.publishing.service.gov.uk/media/5422f8d9ed915d13740006f9/Sikorsky_S-92A__G-IACC_09-11.pdf#page=2) 的 S-92A 實拍與配平說明，補方截面桿身、圓軸過渡、黑色握把與下方扳機。[加拿大 TSB A19A0055 第 36 頁](https://www.tsb.gc.ca/sites/default/files/rapports-reports/aviation/A19A0055/eng/a19a0055.pdf#page=36) 另提供桿頭控制圖。沿用 S-92A 參考，未確認 A+ 各批次的選配差異。

上述原始幾何驗證紀錄早於本次總距桿改形。本次只在記憶體檢查五型的頂點及鉸鏈參數，改形後的全行程檢查與匯出由整合流程執行。
