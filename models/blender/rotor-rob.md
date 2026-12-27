# Robinson 四型獨立座艙

`tools/rotor_rob.py` 由 `tools/rotor_interiors.py` 呼叫。各型都是一個連續空間，從踏板前方的鼻部內襯延伸至最後一排後壁。模型使用公尺，右、上、前依序為 +X、+Y、−Z，地板基準為 Y = 0。採站內機型資料表的動力和座位數，保留各例機選裝差異。

| ID | 對應構型與動力 | 含駕駛座位 | 展示艙寬 × 高 | 儀表與顯示區 |
|---|---|---|---|---|
| r22 | R22 Beta II，Lycoming O-360-J2A | 2 | 1.056 × 1.200 m | 六孔圓表，1 個動態區 |
| r44 | R44 Raven II，Lycoming IO-540-AE1A5 | 2 + 2 | 1.204 × 1.248 m | 雙 Aspen、右側 GPS、轉速表，共 4 區 |
| r44cadet | R44 Cadet，Lycoming O-540-F1B5 | 2 | 1.204 × 1.248 m | 單 Aspen、兩側導航設備、轉速表，共 4 區 |
| r66 | R66 NxG Riviera，Rolls-Royce RR300 | 2 + 3 | 1.392 × 1.267 m | Garmin TXi 引擎區、飛行區及下方導航，共 3 區 |

寬度量至模型左右最寬的門框基線，高度量至中央頂襯，兩者均為造型估計，局部有飾板、拉柄、空調和地毯占用。對照站內 `tools/robinson_frame.py` 的外殼斷面、各型 POH 的一般規格圖及照片比例，未取得原廠內裝站位或鉸鏈施工圖。此表不能用於乘員適配、裝載計算或零件製造。

## 逐型實機依據

### R22 Beta II

- [原廠規格及六孔儀表說明](https://www.robinsonheli.com/helicopters/r22-beta-ii)、[R22 POH 7-21，後期面板圖](https://www.heliczech.cz/wp-content/uploads/2025/09/R22_POH_09.2025.pdf#page=113)、[7-27，座椅與收納](https://www.heliczech.cz/wp-content/uploads/2025/09/R22_POH_09.2025.pdf#page=119)。上排由左至右為升降率、空速、轉速，下排採選裝姿態儀、高度和歧管壓力。化油器溫度與小鐘在下方斜板。
- 實拍比對 Sloane Helicopters 的[標準儀表](https://sloanehelicopters.com/_/uploads/51-r22_standard_avionics_cmyk.jpg)、[灰色皮椅與教練側總距桿](https://sloanehelicopters.com/_/uploads/51-r22_gray_leather_interior.jpg)、[上方小窗、耳機與斜肩帶](https://sloanehelicopters.com/_/uploads/51-r22_interior_cmyk.jpg)。採短艙、低椅背、分格椅墊、外側耳機插座和兩個座墊下方的箱體。後壁緊接前排，沒有額外客座。收納箱以閉合的前鉸鏈與箱體呈現。

### R44 Raven II

- [原廠 Raven II](https://www.robinsonheli.com/helicopters/r44-raven-ii-clipper-ii)、[R44 II POH 選配航電 9-14.5](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_II_POH_09.2025.pdf#page=219)、[座椅與空調 7-28 至 7-29](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_II_POH_09.2025.pdf#page=112)。展示採 EFD 500H 在左、EFD 1000H 在右的組合，保留左右機械表、中央雙針小表和噴射引擎的混合比拉鈕。
- 依 Sloane 的[雙屏實拍](https://sloanehelicopters.com/_/uploads/53-raven_2_dual_avionics.jpg)、[奶油色座椅、頂部風口](https://sloanehelicopters.com/_/uploads/53-r44_raven_2_interior.jpg)、[前後排位置與橫桿](https://sloanehelicopters.com/_/uploads/53-r44_interior.jpg)設計。示例另裝雙操縱，照片中單操縱的左端塞由教練握把取代。後排左右獨立座箱、中間窄隆起、靠背置物袋與地板杯座採展示配置。

### R44 Cadet

- [原廠 Cadet 雙座與載物配置](https://www.robinsonheli.com/helicopters/r44-cadet)、[Cadet POH 7-17 標準面板](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_Cadet_POH_09.2025.pdf#page=101)、[7-24 後部兩個地板下收納艙](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_Cadet_POH_09.2025.pdf#page=108)。
- 實機採 [Sloane 單 Aspen 訓練儀表](https://sloanehelicopters.com/_/uploads/130-r44_cadet_instrument_panel_landscape_hi_res.jpg)的選裝範例，左側大平板、右側小導航機、前端三燈、中央單直屏、周圍四顆圓表，另有化油器加熱和混合比拉鈕。原廠標準型為六孔。另查 [Vertical 2016 年 8–9 月號第 90 頁](https://assets.verticalmag.com/digital/2016/v15i4/V15I4_low.pdf#page=90)的實機試飛照片。
- 依[拆除後排後的載物區實拍](https://sloanehelicopters.com/_/uploads/130-r44_cadet_cargo_compartment_hi_res.jpg)建出前低後高的地板、左右兩塊掀蓋、前鉸鏈與固定扣、中央窄台。放一只示意軟包，留出另一側蓋板。袋子、織帶、繫留點位置僅說明空間，不表示核准裝載或固定方式。前艙與 Raven II 沿用同一外形基準，座面、儀表、操縱臺、頂板與後部用途分開。

### R66 NxG Riviera

- [原廠 Riviera 配備](https://www.robinsonheli.com/helicopters/r66-nxg-riviera)、[原廠 NxG 型錄第 2–3 頁座艙與細部照片](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/RH_R66_Nx_G_Digital_Dealer_Brochure_2c476f4846.pdf#page=2)、[R66 POH 7-26，座椅與行李艙](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r66_poh_full_book_rev_e4398f06e3.pdf#page=116)。沿用站內選定的 Riviera，面板以 NxG 實拍為準。上排左側直屏放引擎資訊，右側為寬飛行屏，下方導航螢幕與實體旋鈕獨立成組。
- 對照 Midnight + Umber 的皮革、絨面、椅徽、踏板和木質外觀地板。以深藍座椅、直向嵌紋、褐色手把、錯接地板、三個後座和後排中央空調格柵區分。後排間距、中央位置的肩帶錨點與頂棚設備為估算。後壁以外、須經右側外門進入的主行李艙不屬於本連續乘員艙。

## 操作與驗證

每型 10 個三語鏡位。前五個依序為全景、右座、左座、操縱與中央台、儀表近景。後五個依型別看座位與置物、由後向前或 R22 耳機、頂棚和側門。窗框與通風小窗保留實際開口，窗外景物由網站提供。所有材質、刻度、織線與配件均以幾何產生。實拍只在暫存目錄供觀察，沒有貼圖、裁圖或照片嵌入成品。

- T 形週期桿包含左右及俯仰，橫桿固定為右低左高的展示姿勢。兩支總距桿同步抬起，四個踏板成對反向動作。舵量、旋轉中心、操縱行程與握把角度為示意。旋轉油門、座箱蓋、通風片、安全帶和頂部拉柄固定。
- `display` 與 `light` 各有一個可動開關。R22、兩型 R44 的實機雙針轉速表位置採網站單一旋翼百分比動態圓表。其餘機械表、告警燈、電台讀值與標記為靜態示例。玻璃儀表用網站共用地面展示畫面，未重現航電軟體、飛行物理或各機操作程序。
- 左右前門連結 `crew_door`，R44、Cadet、R66 左右後門連結 `cabin_doors`。沿前緣斜軸向外開至 69°。網頁與 Blender 均依同一根斜軸旋轉。門縫、風擋曲線、內襯與開口以獨立座艙視角調整，沒有與外觀網格對接。

### 重建與檢核

整合時可在專案根目錄執行下列指令。分工測試時改在 `models_src/qa483/rob/` 呼叫 `Rotor(k).build()` 並將檢查器的 `ROOT` 指向該測試目錄，避免對共用目錄寫入成品。

```powershell
python tools/rotor_interiors.py r22 r44 r44cadet r66
& D:/blender.exe -b -t 2 --python-exit-code 1 -P tools/check_executive_interiors.py -- r22 r44 r44cadet r66
```

| 機型 | 網格組 | 頂點 | 單組頂點上限實測 | 三角面 | 關節 | JSON 位元組 |
|---|---:|---:|---:|---:|---:|---:|
| R22 | 114 | 46,098 | 4,832 | 85,088 | 11 | 1,078,837 |
| R44 | 133 | 58,558 | 4,606 | 108,868 | 13 | 1,373,531 |
| Cadet | 137 | 57,422 | 3,766 | 107,000 | 13 | 1,350,493 |
| R66 | 147 | 51,384 | 4,840 | 96,676 | 13 | 1,221,721 |

2026-12-27 以 Blender 5.2.1 背景模式執行 `collision(k,101)`，四型通過。檢查動件對固定件的三角面、動件間逐三角形掃掠範圍、相機正前方 0.145 m、頂點與索引、關節與網格名稱。週期桿每個滾轉樣本另交叉五個俯仰位置。另在閉門中立姿態用 BVH 對 40 個鏡位各投射 121 × 81 道視線，未發現朝內翻面遮擋。這些為離散抽樣，未窮舉所有視角、姿勢、同一固定件內的裝飾接縫或網頁實際呈色。四份暫存 JSON 皆經 PowerShell 解析，與 Python 重建及整合目錄內當次輸出逐位元一致。

### 總距桿細分補記（2026-12-27）

沿用原鉸鏈、抬升行程和安裝位置。左座可拆桿用護套包覆鎖銷，前端封口。右座桿根加摩擦調整柄，末端依動力系統分配開關。握把、摩擦柄與開關隨桿升降，沒有獨立旋轉或按壓動畫。

- **R22 Beta II** 依[原廠維修手冊的後期固定掌托說明](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r22_mm_book_6eaf5686aa.pdf#page=277)、[POH 7-5 至 7-8](https://www.heliczech.cz/wp-content/uploads/2025/09/R22_POH_09.2025.pdf#page=97)和前述灰色皮椅實拍，分開固定塑膠掌托、窄接頸與前方旋轉握把。右端為調速器撥桿，啟動用鑰匙。
- **R44 Raven II 與 Cadet** 保留相同的左座可拆桿、接套和橡膠握把輪廓。兩者右桿都有調速器開關。[Raven II POH 7-5 至 7-8](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_II_POH_09.2025.pdf#page=89)明列駕駛總距桿啟動鈕，因此加上獨立按鈕座。[Cadet POH 3-10](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_Cadet_POH_09.2025.pdf#page=42)與[7-5 至 7-8](https://www.heliczech.cz/wp-content/uploads/2025/09/R44_Cadet_POH_09.2025.pdf#page=89)對應鑰匙啟動，省去該鈕。
- **R66 NxG Riviera** 依[R66 POH 7-6 至 7-9](https://robinsonstrapistorprod.blob.core.windows.net/uploads/assets/r66_poh_full_book_rev_e4398f06e3.pdf#page=96)呈現右桿啟動鈕和置中的瞬時轉速微調撥桿。握把用收邊包覆與分段端座，沿用型錄的褐色內裝配色。型錄清楚呈現的是週期桿握把，總距桿皮面、接縫和配色為展示推估。

照片和手冊未完整標示各桿截面、開關朝向與安裝尺寸。護套摺線、接環、端座與按鍵輪廓均為示意。上方統計及碰撞紀錄屬細分前版本，本次僅在記憶體檢查八支桿的幾何與關節，後續重建與碰撞驗收由整合流程統一執行。
