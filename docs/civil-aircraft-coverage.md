# 民用機收錄進度

## 本機 v509

原有 210 個圖鑑條目，新增 7 個民用次型，共 217 個。既有軍用機與兩個概念示意都留在圖鑑內。總數不代表現役民航機種數。圖鑑的 3D 覆蓋率和世界機型的收錄率分開統計。

| 機型 | 判讀重點 | 規格與配置依據 |
|---|---|---|
| [A340-200](../data/a342.json) | 短機身、CFM56、中央雙輪 | [Airbus A340-200/-300](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A340-200-300_20251201.pdf) |
| [A340-500](../data/a345.json) | 加大翼面、Trent 500、中央四輪 | [Airbus A340-500/-600](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A340-500-600.pdf) |
| [777-200ER](../data/b772er.json) | 與 -200 共用代碼，分開重量、燃油及艙內範例。此處選用 GE 發動機構型 | [Boeing 777-200/-200ER/-300](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf) |
| [777-200LR](../data/b77l.json) | 短機身、延伸後掠翼尖、GE90 | [Boeing 777-200LR/-300ER/F](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200LR-300ER-F_Rev_G.pdf) |
| [777-300ER](../data/b77w.json) | 長機身、五對客艙門、後軸抬頭支點 | 同上 |
| [E195](../data/e195.json) | 第一代 ERJ 190-200LR，與 E195-E2 分列。2+2、翼上出口、上翹翼尖 | [Embraer APM 1997 手冊轉載](https://www.scribd.com/document/1054831984/E195-APM-APM-195-1)、[Air Dolomiti 122 席範例](https://cms.airdolomiti.it/wp-content/uploads/2026/11/Seatmap-E195-EN.pdf) |
| [CRJ1000](../data/crj1000.json) | 前門登機梯、兩扇前貨艙門、每側兩個翼上出口、尾置雙發及 T 尾 | [Bombardier CSP D-020 第 00-02-02 節](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATT82VLY.pdf/CRJ1000APMR8.pdf)、[MHI RJ 規格](https://www.mhirj.com/themes/bca/pdf/MHIRJ_Factsheet_CRJ1000_EN_web.pdf?x=https) |

每型有全機、獨立駕駛艙及客艙、起飛、三語解說、零件實拍、剪影和兩套可攜檔案。機體輪廓、手輪角度、作動與客艙樣本是比例示意。座艙沿用相同航電家族的元件，獨立客艙只建示範段。資料表的座位數對應所引構型。E195 的機身長度採航空公司 38.65 m，與 Embraer 所列含突出物的總長 38.67 m 有別。CRJ1000 高度採用手冊表 1 的 7.47 m。實拍裁切及系列座艙參考見 [圖片來源](../assets/reference/ATTRIBUTION.md)。

## 先處理家族頁

按 [機型家族頁](../variants.html) 未連結標籤拆出 **46 個候選名稱**。同一個框可列多個衍生型，需核對現有條目、原廠型號、代碼、重複名稱和年代，再決定是否獨立收錄。不能把 46 直接加到圖鑑總數。此階段不新增軍用機。

| 系列 | 尚待核對／建模 | 候選數 |
|---|---|---:|
| Boeing | 707-120、707-220、707-320B、707-320C、707-420、727-100、727-100C、727-100QC、727-200 Advanced、747-100、747-200、747-300、747SP | 13 |
| Douglas / McDonnell Douglas | DC-9-10、DC-9-20、DC-9-40、DC-9-50、MD-81、MD-83、MD-87、MD-88、MD-90、DC-10-10、DC-10-40 | 11 |
| COMAC | ARJ21-700 P2F (C909) | 1 |
| Bombardier / De Havilland Canada | CRJ100、CRJ200、Dash 8-100、Dash 8-200、Dash 8-300 | 5 |
| ATR | ATR 42-300、ATR 42-600 | 2 |
| British Aerospace / Avro | BAe 146-100、BAe 146-300、Avro RJ70、Avro RJ85、Avro RJ100 | 5 |
| Cessna | Citation CJ1、Citation CJ2、Citation CJ3、Citation CJ4、Citation X、Citation X+ | 6 |
| Piper | Warrior、Dakota、Arrow | 3 |

- 先拆解現有 ATR 42 的型別混用。索引及規格指向 -500，外模來源及獨立座艙含 -600 的特徵。核對後再區分 -300、-500 和 -600 的儀表、動力、螺旋槳及座位配置。下一組為 CRJ100／200 與早期 Dash 8。
- 707-320、727-200、Citation、PA-28 為概括條目，須先核對實際代表哪個次型。CJ3/CJ4 的 Gen3 已有獨立機型，早期版本須另查。ARJ21F 與 C909 客改貨型須核對識別名稱。
- 另表追蹤家族頁的 A350F、777-8，後續依實機及可用資料判定能否收錄。排除取消的 A380F 及軍用 KC-46A。既有軍機只參與本輪全庫維護。

## 再查原廠現役型錄

初查以下來源。這些是線索，沒有加入圖鑑數字。仍需逐廠核對含通航、公務機、旋翼及其他製造商的現役產品。

- [ATR 42-600](https://www.atr-aircraft.com/regional-mobility/regional-aircraft/atr-42-600/) 已算在上一表內。
- [De Havilland Canada Twin Otter Classic 300-G](https://dehavilland.com/wp-content/uploads/2025/03/DHC_Twin_Otter_300-G_WHEELS_Spec_Sheet_v1_DIGITAL.pdf) 與現有 Series 400 分開核對。
- [Airbus 客機](https://www.airbus.com/en/products-services/commercial-aircraft/passenger-aircraft) 的長程選配及 [Airbus 貨機](https://www.airbus.com/en/products-services/commercial-aircraft/freighter) 的 A320P2F、A321P2F、A330P2F。
- [Boeing Converted Freighters](https://services.boeing.com/modifications/converted-freighters) 的 737-800BCF、767-300BCF，需和原生貨機區分。

新型驗收須同時包括實機規格和照片、獨立外型與艙內差異、三語及來源、可動細節、起飛、站內 JSON、Blender、GLB、接觸紀錄、縮圖、剪影、家族及對比入口。已發布的 v508 與本機 v509 分開追蹤。
