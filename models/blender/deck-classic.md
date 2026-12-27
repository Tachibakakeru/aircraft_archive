# 支線客機駕駛艙參考與取捨

`tools/deck_classic.py` 的 `build(o, k)` 只建立駕駛艙。以站內外部模型的次型號為準。下表把實際檢視的座艙照片和機型規格分列。所有網格由程式建立，照片只供觀察，未嵌入貼圖或匯出檔。

| 站內機型 | 實拍與判讀 | 規格依據 | 建模取捨 |
|---|---|---|---|
| `q400` · DHC-8-402 | [Q400 NextGen 正面全景](https://commons.wikimedia.org/wiki/File:Q400_NextGen_aircraft_cockpit.jpg)可見細橫臂駕駛盤、置中的引擎顯示器、弧形操縱台與頂板前緣的燈列。 | [De Havilland 400 系列規格表](https://dehavilland.com/wp-content/uploads/2025/03/DHC_Dash8_Spec-Sheet_v10_DIGITAL.pdf#page=2)，雙 PW150A。[航電資料](https://www.airport-technology.com/projects/dash8/)列五具 6 × 8 吋 LCD。 | 兩側各有一片長側窗。兩席外側飛行顯示器較低，中央引擎屏與兩旁儀表分開。雙功率桿、雙固定狀態桿和右側襟翼桿共用弧面。依[飛控圖 12.8-9](https://www.smartcockpit.com/docs/Q400-Flight_Controls.pdf#page=14)在遮光罩設 FLIGHT／TAXI 開關。實機為兩位開關，展示時以連續轉角對應網站擾流板滑桿，未模擬地面自動作動邏輯。 |
| `atr42` · ATR 42-600 | [ATR 交機紀錄](https://www.atr-aircraft.com/news/from-toulouse-to-kagoshima-in-7-stops/)中的[曼谷降落實拍](https://www.atr-aircraft.com/wp-content/uploads/2021/04/Touchdown-bangkok-1024x768.jpg)可辨識中央引擎屏、左側備用姿態儀、右側起落架燈、頂板與駕駛盤。站內 [UTair 42-300](https://commons.wikimedia.org/wiki/File:ATR_ATR-42-300,_UTair_Aviation_AN1525686.jpg)只用於辨認世代差異。 | [ATR 42-600 規格](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-42-600/)及[兩型比較](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/)，機長 22.67 公尺。 | 外部模型選用 -600，因此保留 Thales 五屏。交機照被機組員遮住的座椅、右側壁、後段操縱台與頂板以 72-600 原廠全景補足。沒有套用早期 -300 的中央圓表群。 |
| `atr72` · ATR 72-600 | [原廠座艙全景、夜間與右座特寫](https://www.atr-aircraft.com/innovation/cockpit/)，另見[全景圖](https://www.atr-aircraft.com/wp-content/uploads/2023/12/ATR72-600-Cockpit-1-1024x683.jpg)。可見兩邊的空支架、側台、雙鍵盤、中央台後排旋鈕與灰色座椅。 | [ATR 72-600 規格](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-72-600/)，機長 27.17 公尺。[兩型認證公告](https://www.atr-aircraft.com/presspost/atr-600-aircraft-certified-by-the-faa/)說明五具 LCD。 | 原廠[共通性說明](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/)確認兩型共用駕駛艙。兩架刻意共用同一套 `ATR600` 幾何和視角。中央兩支功率桿偏左，右邊有獨立狀態桿及淺色襟翼把手。支架、內裝色及後台配備依照片樣本取捨。 |
| `bae146` · BAe 146-200 | [挪威調查報告圖 4，印刷頁 15](https://nsia.no/Aviation/Aviation/Published-reports/2012-04-eng?attach=1&pid=SHT-Report-ReportFile#page=16)為 **OY-RCW** 實機，報告調查機為 OY-CRG。站內 [Avro RJ70 EI-CPJ](https://commons.wikimedia.org/wiki/File:Avro_RJ70_cockpit.jpg)只用於對照後繼機型。 | [EASA 型別資料](https://www.easa.europa.eu/sites/default/files/dfu/TCDS_EASA.A.182_BAe_146_Avro_146RJ_Iss_03_20150115.pdf#page=7)，146-200 為四發型。 | 依 OY-RCW 建四列五層獨立引擎圓表、右側警示格、雙側手輪、四支白色推力桿與兩邊配平輪。兩席姿態儀各有圓形遮罩，後方用網站的 PFD 畫面示意俯仰與滾轉。沒有將後期 RJ70 的雙層電子飛航儀表套到這架飛機。 |
| `b717` · Boeing 717-200 | [N938AT 駕駛艙實拍](https://commons.wikimedia.org/wiki/File:N938AT_Boeing_717_flight_deck.jpg)可見高低兩層屏框、外側下彎的操縱盤、窄正面風擋、中央雙推力桿與兩側鍵盤。 | [Boeing 歷史產品資料](https://www.boeing.com/content/dam/boeing/v2/company/history/pdf/Boeing_Products.pdf#page=4)，雙 BR715。[航電資料](https://www.airport-technology.com/projects/boeing717/)列六具 8 × 8 吋顯示器。 | 兩端主飛行屏低於中間四屏，中央兩具供引擎與系統資訊，另做鍵盤間的備用小屏、上眉窗和反推把手外形。網站兩個中央屏共用 `eng` 繪圖器，無法分別顯示實機的引擎和警告頁。 |

## 展示與驗證範圍

- 五個固定起始視角依序為總覽、機長、副駕駛、中央操縱台、頂板。公尺座標以右為 +X、上為 +Y、機鼻為 −Z，地板為 Y = 0。駕駛艙獨立成段，乘客艙由呼叫端建立。
- 每型兩座駕駛盤可同時滾轉與前後移動，動力桿成組動作，襟翼把手獨立。ATR 兩型外部沒有通用 `spoilers` 通道。其餘三型以開關或減速把手示意該通道。左紅、右白兩個頂板開關供網站儀表與燈光互動，為展示用途。
- 螢幕尺寸只在有資料的型號依標稱值換算。窗框角度、座艙尺寸、儀表與踏板位置、座椅、配電開關和機械行程由透視照片估算。座艙頂板未逐鍵復原。斜面鍵盤、指針、狀態桿、配平輪、把手附屬件與標線屬靜態細節。共用的網頁儀表顯示示範數值，不能用於操作訓練。
