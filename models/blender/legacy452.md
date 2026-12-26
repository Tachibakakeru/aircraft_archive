# 24 型可動模型整備記錄

機型連結可看庫內實機照片，最右欄連至尺寸或構型參考。尺寸取自實際匯出網格的停機姿態，以公尺顯示。通道數指 JSON controls，另有檢視器驅動的引擎轉速。建模採機場規劃手冊、公開規格和照片，舵角、輪艙連桿、艙內佈置與維修附件為展示近似，不能用作維修、操作或量測依據。

| 實機照片 | 代號 | 模型長 × 寬 × 高 (m) | 通道 | 辨識與機構重點 | 參考 |
|---|---|---|---:|---|---|
| [Airbus A340-300](../../assets/reference/a343/overview.jpg) | `a343` | 63.69 × 60.30 × 16.85 | 16 | CFM56-5C、中央雙輪支柱、四組主客門 | [Airbus 2-2-0](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A340-200-300_20251201.pdf) |
| [Airbus A340-600](../../assets/reference/a346/overview.jpg) | `a346` | 75.36 × 63.45 × 17.22 | 16 | Trent 500、四輪中央輪架、五組主客門 | [Airbus 2-2-0](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A340-500-600.pdf) |
| [Airbus A380](../../assets/reference/a380/overview.jpg) | `a380` | 72.73 × 79.75 × 24.09 | 16 | 上下層門廳分開切孔、翼下與機腹輪組、內側兩具反推 | [Airbus 2-2-0](https://www.aircraft.airbus.com/sites/default/files/2025-12/AC_A380_20251201.pdf) |
| [Boeing 737-600](../../assets/reference/b736/overview.jpg) | `b736` | 31.24 × 34.31 × 12.57 | 15 | 短機身，標準翼尖，獨立輪井與 CFM56-7B | [737NG p.30](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf) |
| [Boeing 737-700](../../assets/reference/b737/overview.jpg) | `b737` | 33.63 × 35.79 × 12.57 | 15 | 混合式翼尖、翼根與緊急出口站位 | [737NG p.33](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf) |
| [Boeing 737-800](../../assets/reference/b738/overview.jpg) | `b738` | 39.47 × 35.79 × 12.55 | 15 | 雙翼上出口、機腹貨艙、可轉向前輪 | [737NG p.35](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf) |
| [Boeing 737-900](../../assets/reference/b739/overview.jpg) | `b739` | 42.11 × 35.79 × 12.55 | 15 | 加長筒段、後艙門與窗距、後機身外形 | [737NG p.37](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf) |
| [Boeing 747-400](../../assets/reference/b744/overview.jpg) | `b744` | 70.66 × 64.47 × 19.35 | 16 | 短上層客艙、翼尖小翼、四具 CF6、機身及翼下輪架 | [747 p.31](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/747-400_Rev_F.pdf) |
| [Boeing 757-200](../../assets/reference/b752/overview.jpg) | `b752` | 47.32 × 38.06 × 13.56 | 15 | 縮短前後客艙、RB211、獨立翼下輪架 | [757 p.20](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf?pubDate=20261126) |
| [Boeing 767-200](../../assets/reference/b762/overview.jpg) | `b762` | 48.51 × 47.57 × 15.85 | 15 | 短機身，主客門兩對，19.69 m 軸距 | [767 p.28](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf) |
| [Boeing 767-300](../../assets/reference/b763/overview.jpg) | `b763` | 54.94 × 47.57 × 15.85 | 15 | 主客門三對，22.76 m 軸距 | [767 p.29](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf) |
| [Boeing 767-400](../../assets/reference/b764/overview.jpg) | `b764` | 61.37 × 51.92 × 16.87 | 15 | 斜削翼尖、主客門四對、26.20 m 軸距 | [767 p.31](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/767_REV_K.pdf) |
| [Boeing 777-200](../../assets/reference/b772/overview.jpg) | `b772` | 63.73 × 60.93 × 18.51 | 15 | 每側三軸主輪、四組客門、後門廳避開平尾 | [777 p.20](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf) |
| [Boeing 777-300](../../assets/reference/b773/overview.jpg) | `b773` | 73.86 × 60.93 × 18.51 | 15 | 加長機身、五組客門、31.22 m 軸距 | [777 p.21](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/777-200-200ER-300_Rev_E.pdf) |
| [Boeing 787-8](../../assets/reference/b788/overview.jpg) | `b788` | 56.72 × 60.12 × 16.92 | 15 | 四片風擋、機翼及進氣口站位、22.78 m 軸距 | [787 p.20](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/787_Rev_P.pdf) |
| [Boeing 787-9](../../assets/reference/b789/overview.jpg) | `b789` | 62.81 × 60.12 × 17.02 | 15 | 重排客門及貨艙、平尾位置、25.83 m 軸距 | [787 p.21](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/787_Rev_P.pdf) |
| [Bombardier CRJ700](../../assets/reference/crj700/overview.jpg) | `crj700` | 32.48 × 23.25 × 7.56 | 15 | 尾置引擎、登機梯與舷梯門、15.01 m 軸距 | [CRJ700 APM](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTE8Q23.pdf/CRJ700APMR15.pdf) |
| [Bombardier CRJ900](../../assets/reference/crj900/overview.jpg) | `crj900` | 36.24 × 24.85 × 7.40 | 15 | 加長機身、翼展與尾段、17.37 m 軸距 | [CRJ900 APM](https://customer.aero.bombardier.com/webd/BAG/CustSite/BRAD/RACSDocument.nsf/51aae8b2b3bfdf6685256c300045ff31/ec63f8639ff3ab9d85257c1500635bd8/%24FILE/ATTQF1EY.pdf/CRJ900APMR11.pdf) |
| [Embraer 170](../../assets/reference/e170/overview.jpg) | `e170` | 29.90 × 26.00 × 9.85 | 15 | CF34-8E、立式小翼、5.20 m 主輪距 | [Embraer E170](https://www.embraer.com/e-jets/e170/en/) |
| [Embraer 190](../../assets/reference/e190/overview.jpg) | `e190` | 36.24 × 28.72 × 10.57 | 15 | CF34-10E、5.94 m 主輪距、12.08 m 平尾翼展 | [E190 APM 圖 2.1](https://embraer.com/media/jwsj1u1u/e190apm_apm_190-1.pdf) |
| [ATR 42](../../assets/reference/atr42/overview.jpg) | `atr42` | 22.67 × 24.57 × 7.59 | 17 | 8.78 m 軸距、六葉槳與槳距、煞車、登機梯及尾撐 | [ATR 42-600](https://www.atr-aircraft.com/wp-content/uploads/2020/07/Factsheets_-_ATR_42-600.pdf) |
| [Cessna Citation](../../assets/reference/citation/overview.jpg) | `citation` | 15.99 × 17.17 × 5.23 | 13 | PW545C、檢修口、前輪側移門、十字尾翼及行李艙 | [560XL XLS+](https://africair.com/wp-content/uploads/2016/03/SD-XLS-Unit-6172-to-TBD-2015-Oct.pdf) |
| [Piper PA-28](../../assets/reference/pa28/overview.jpg) | `pa28` | 7.25 × 10.67 × 2.21 | 10 | Archer II 代表型、固定輪架、引擎檢修口及行李艙 | [PA-28-181 POH](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=PA-28-181-Archer-II-POH--Rel.pdf&ID=18621021#page=9) |
| [Schleicher ASK 21](../../assets/reference/ask21/overview.jpg) | `ask21` | 8.35 × 17.00 × 2.19 | 7 | 前後座艙罩、減速板與彈簧配平，無動力滑翔機 | [Schleicher ASK 21](https://www.alexander-schleicher.de/en/flugzeuge/ask-21/) |

## 架構與重建

- 站內模型在 `models/<id>.json`，相同代號的可編輯檔在 `models/blender/`，含示範動畫的交換檔在 `models/glb/`。庫內引擎、機門、翼面、輪組採共用零件配合各機種站位，家族共用的模型不代表所有引擎選配或客艙配置。機門內側建到門廳、貨艙等可見區域，未建全艙每排座椅。CRJ 高度含突出構件，和名目垂尾高度有約 5 cm 差距。
- 除 ATR 42，逐型執行 `blender -b --python-exit-code 1 -P tools/build_airframe_batch.py -- --export <id>`。每次使用新的背景程序，避免跨型共用 Blender 模組常數。機身切孔按同一截面所有艙門的高度切分，上下層不得互相遮蔽。拼接部件時保留玻璃、風扇螺旋及不同滑移行程的獨立控制。
- ATR 42 以庫內 FlightGear ATR 72、原貼圖及既有 GPL-3.0 授權條件為基礎，詳見本目錄 README 的 ATR 72 來源。用 `python tools/build_atr42.py` 後執行 `blender -b --python-exit-code 1 -P tools/build_an225_blender.py -- atr42`。機身分段縮短，外翼縮短避開槳盤，內翼接縫三角形對齊並保留兩側 UV。此版仍沿用部分 ATR 72 的座艙、機身貼圖和機構。
- 用 `python tools/make_thumb.py models/<id>.json assets/thumb_<id>.png --solid --elevation=4` 產生縮圖。俯視圖以 `tools/build_silhouettes.py` 的 silhouette(id) 產生。執行 `python tools/check_model_inventory.py` 重建盤點。

## 驗收與限制

1. 用 `blender -b --python-exit-code 1 -P tools/check_legacy452.py -- 30 <id>` 對實際 JSON 檢查行程。輸出在本機 `models_src/qa452/` 的 .stats 與 .qa。接觸表包含輪軸、鉸鏈、液壓桿套接、蒙皮接縫，也包含要逐一判讀的交疊。這個工具提供檢查線索，不能只看返回碼判定完全無碰撞。
2. 用 `python tools/check_legacy_exports.py` 比對有收放功能的 GLB 每幀旋轉與位移，確認四元數、父節點座標、行程時序。PA-28 和 ASK 21 保留固定輪組，只驗證檔案與動畫存在。整機起飛以 `node tools/check_takeoff.cjs <three.js>` 回歸，包含抬頭時輪軸補償、接地、收輪、反推與狀態重設。
3. 開門檢查視線能否通到艙內。翼面檢查著重襟翼與滑軌前後罩、擾流板凹槽、縫翼和配平正負行程。輪艙除輪胎與門片，還要確認葉片互碰與收妥外皮。部分機型尾翼根部、輪艙封邊和整流罩接縫仍有接觸記錄。外觀與內部構件仍需對照照片持續校正。
4. A380 機腹輪架以中空套筒示意收納行程。壓縮時須檢查套筒對後輪轉向軸與煞車組。ATR 42 檢查前輪燈對後門片，並核對前門先開、再收前支柱的時序。兩型以 100 等分複檢。套筒段數、燈具避讓與門片角度是為模型淨空調整的展示參數。
5. 客艙以艙門開口可視範圍為主，保留門廳、隔板或相鄰服務區。貨艙與短艙內可見的網具、輸送機構和附件依構型製作。座椅排布、管線及維修細節未依特定航空公司的整艙實測資料復原。
