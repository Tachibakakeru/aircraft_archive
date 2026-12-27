# Airbus H125、H130、H135、H140、H145 機內建模紀錄

`tools/rotor_ec.py` 由共用的 `Rotor(k).build()` 呼叫。在每型自己的座標系內，前排、後艙和尾端相通。前方為 −Z，右方為 +X，地板為 Y = 0。座位數含駕駛，不計擔架。下表寬高取自模型的側壁基準線與地板至頂板距離，用於定位鏡頭與內裝。窗框、天花板通風道及設備會減少局部淨空。原廠和營運商對艙寬、艙高的量測位置不同，表內公尺數是依照片、圖面與本站外型估出的展示尺寸。

| 機型 | 模型內寬 × 高（m） | 本次配置 | 動態顯示 | 可動組 |
|---|---|---|---:|---:|
| H125 | 1.498 × 1.245 | 右駕、左前乘客、兩組雙人椅，6 席 | 6 | 8 |
| H130 | 1.782 × 1.318 | 左駕、右前兩人、後排四人，7 席 | 6 | 8 |
| H135 | 1.502 × 1.267 | 雙駕駛、右側一名隨機醫護、左側低床擔架，3 席 | 4 | 12 |
| H140 | 1.578 × 1.386 | 雙駕駛、右側兩名醫護相向、左側高床擔架，4 席 | 4 | 12 |
| H145 | 1.602 × 1.351 | 雙駕駛、後艙三排 3＋2＋3，10 席 | 4 | 12 |

## H125 · AS350 B3e

[Airbus H125 技術說明第 3、4 頁](https://mediaassets.airbus.com/pm_38_379_379561-fmldw2vvut.pdf?fileName=airbus-h125-technical-description.pdf#page=3) 列出兩張高背前椅、後方兩組雙人椅、左右不同的後門、兩片頂窗、雙轉速表和 VEMD。[International Aviation Marketing 機號 8948 照片第 2 頁](https://assets-global.website-files.com/654192fd301bf5831eb0f6d3/66466c4a44eb896660067acb_H125%20-%20SN%208948.pdf#page=2) 可辨識右側寬屏、中央上下兩頁、左側電路板位置與後排肩帶。另核對 [Airbus 救援手冊第 3、11、14–17 頁](https://www.airbus.com/sites/default/files/2025-01/master-ground-rescue-booklet-h125.pdf#page=14) 的機門和緊急控制位置。

本型採單套右座操縱、G500H TXi、分離式轉速顯示、下視窗、前門下窗和雙頂窗。左後門向後滑，右後窄門繞後緣外開。椅下加設置物箱、滅火器，前方有文件袋。椅背形狀及配色綜合參考不同照片，折椅與滅火器為固定件。未選用前排三人配置。

## H130 · EC130 T2

[Airbus EC130 T2 救援手冊第 4、13–18 頁](https://www.airbus.com/sites/default/files/2025-01/master-ground-rescue-booklet-h130.pdf#page=17) 提供門軌、側視比例、後排座椅與兩支頂部手柄的實照。[Pacific AirHub 2023 H130 T2 第 3、4 頁](https://pacificairhub.com/wp-content/uploads/2024/01/2023-H130-T2.pdf#page=3) 有點亮的 TXi、VEMD、通訊台和綠色座椅近照。載客選項另見 [Airbus H130 型錄第 7 頁](https://mediaassets.airbus.com/pm_38_715_715258-rfh9v52r2m.pdf?fileName=airbus-h130-brochure.pdf#page=7)。

寬艙採偏左儀表罩，主屏置於 VEMD 左側。右前兩席共用扶手，腳邊各有腳踏架。座椅用橄欖色面料與橙色滾邊，頂板有寬通風罩，兩側滑門窗下緣向後上揚。手冊中的早期圓表板只用來判斷控制位置，本機呈現後期玻璃儀表。前排三席與本站外型一致，未採四人前排選項。耳機、線圈及踏架為示意。

## H135 · EC135 T3H 救護艙

[Airbus H135 型錄 PDF 第 10 頁](https://mediaassets.airbus.com/pm_38_379_379525-we7d9s71ws.pdf?fileName=brochure-h135.pdf#page=10) 可見三屏 Helionix、左側地圖、右側飛行顯示、上置雨刷與深色開關板。[Bucher H135 HEMS 實機資料第 1、2 頁](https://bucher-group.com/wp-content/uploads/2023/05/BUCHER_HEMS_H135_factsheet_en.pdf#page=1) 顯示低位擔架板、尾端橫把、側置急救袋與盤繞管線。[Airbus H135 技術頁](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h135/h135-technical-information) 另列雙駕駛救護配置。

沿用本站外型可見的單一醫護椅與前置醫療櫃，醫護座朝前，後方留放紅色急救袋。左側藍色擔架採低導軌、頭部支撐墊、黃邊護欄與三條束帶。另有頂部供氣接頭、監視器及抽屜。配置只取實機特徵，座位數和設備組合與原廠另一款兩名醫護的範例有別，未模擬特定套件的鎖定機構。

## H140 · 開發展示機救護配置

[Airbus《ROTOR》137 期內頁 7、12–17](https://mediaassets.airbus.com/pm_38_688_688050-syo442m7bq.pdf#page=4) 與 [後續報導的空艙照片，PDF 第 5 頁](https://mediaassets.airbus.com/pm_38_776_776763-jqv0h2inll.pdf#page=5) 是從尾門向前看的角度，能看見白色內襯、四道頂軌、雙燈帶、灰色椅背上方的開孔、左側支架和三屏儀表。[Airbus 救護設計訪談](https://www.airbus.com/en/newsroom/stories/2025-05-airbus-h140-designed-by-lifesavers) 說明高尾樑、尾部裝載和多種擔架佈置。

依本站外型與救護展示構想選左側推床、升起的靠背、交叉輪架、輸液掛架，右側配置兩席、雙氣瓶及橫向監視器。空艙照片中的左前椅已拆下，本次依本站外型補回。醫療架、管路、座椅間距、後門傾角及開關位置為估製，無法據此推斷最終量產規格。

## H145 · BK117 D-3 八乘客運輸型

[Airbus H145 技術頁的運輸配置](https://www.airbus.com/en/products-services/helicopters/civil-helicopters/h145/h145-technical-information) 列出八名乘客的選項。[Avpro H145 D-3 機號 21059 第 16–32 頁](https://www.aircraftdealer.com/dealers/a/avproinc/87615/zz.pdf#page=20) 有正面三屏、雙觸控台、頂板開關、操縱把手、四點式肩帶、窗邊護板與尾門照片。[Airbus H145 型錄 PDF 第 8 頁](https://mediaassets.airbus.com/pm_38_379_379528-yay86tech1.pdf?fileName=brochure-h145.pdf#page=8) 另提供飛行中的視角。

採 D-3 雙頂窗、深遮光罩、兩側主飛行屏、中央系統屏和偏左備用儀表。三排位置依本站外型，前排朝後，中間左席朝後、中央席朝前，右方留通路，末排朝前。客艙使用米色高背椅、淺色束帶、側壁收納和中央出風箱。照片中個別飛機的座數與選配不同，只取其內裝細節。兩片後門的窗和固定鉸鏈可見。

## 操作與驗收範圍

- 每型 9 個三語鏡位。前 5 個依序看全景、主駕、另一側前席、中控台和頂板。後 4 個依艙型查看座椅、滑門、擔架或專用設備。全艙採實際開孔，從窗內可直接看向網站停機坪。未製作折射、著色玻璃或窗外主旋翼。
- 週期桿可同時俯仰、滾轉，總距桿繞橫軸抬升，腳蹬左右反向平移。頂板兩個翹板分別連動顯示與燈光。兩側後客艙門依 `cabin_doors` 開合。滑門以單一斜向位移近似外移再後滑的機構，H125 右側為鉸接門。前門和尾部對開門固定。活動行程與安全間隙只適用這組展示網格。
- 儀表畫面交由網站繪製，面板按鍵與座椅調整件、醫療波形、氧氣、照明、收納、擔架均為幾何示意。這些圖形不能作為飛行、醫療操作或裝載依據。所有照片只供目視比對，模型僅使用自行建立的幾何與材質色，未嵌入照片或品牌貼圖。
- 以暫存目錄重建五份 JSON 並在 Blender 5.2.1 背景模式執行 `check_executive_interiors.collision(k, 101)`。五型全部通過。週期桿交叉 5 段俯仰，偏航含正負端點，同時檢查動件與靜件三角面相交、動件之間的掃掠範圍。另抽查每側前後窗各一條水平射線，並從第一鏡位檢查所有動態顯示器中心視線。這是離散取樣，未驗證任意連續姿態、所有靜態裝飾交界或實體人員通行。
- 單型 JSON 約 0.84–1.29 MB，任一材質分組最多 4,848 頂點。正式資產由共用產生器輸出，網站顯示及匯出檔另由整合流程驗收。

## 操縱桿外形補充

- **H125** 依 [Aero Asset 9419 號機第 15–18 頁](https://www.aeroasset.com/img/file_pdf_specs/Airbus-H125-sn9419-specs-230424.pdf#page=17) 的正面及側面照重做先向前彎再朝右座回折的桿管、彎握把、偏置拇指台及上下紅鍵。照片為雙操縱配置，本機只取右座。總距桿局部受中控台遮擋，套筒、止環與小型鍵台沿用同系概略輪廓。
- **H130** 依 [Pacific AirHub 第 3–4 頁](https://pacificairhub.com/wp-content/uploads/2024/01/2023-H130-T2.pdf#page=4) 左座近照保留與 H125 相似的週期桿頭，另按側視照調整回彎管，補總距桿外露折套、縱紋握筒及黃色端部件。[EC130 維修圖文第 2 頁](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=AMM+EC130+-+Collective+Main+Rotor+Controls+-+Removal++Installation-Rel.pdf&ID=12578724#page=2) 亦可核對防塵套和旋轉握筒。
- **H135** 依 [原廠型錄內頁 16–17](https://mediaassets.airbus.com/pm_38_379_379525-we7d9s71ws.pdf?fileName=brochure-h135.pdf#page=10) 的右手握姿與中控台旁桿頭，補彎頸、指槽、總距握筒縱紋、橫向滾輪與下排控件。手掌遮住的區域按輪廓估製。
- **H140** 的 [展示艙實照](https://mediaassets.airbus.com/pm_38_776_776763-jqv0h2inll.pdf#page=5) 無法辨認兩支握把的鍵位。採 H135 外形作暫代，鍵面簡化為嵌板，省略指槽、滾輪和個別鍵帽。未確認兩型零件通用。
- **H145** 依 [Avpro 21059 號機第 18、24、25 頁](https://www.aircraftdealer.com/dealers/a/avproinc/87615/zz.pdf#page=18) 補總距桿弧頸、兩階開關台、下方紅色護圈，以及週期桿斜紋握面、側鍵和不對稱多鍵頂座。

握把截面、管徑、折彎半徑及局部鍵帽位置均為目視估計。新增細件隨整支桿移動，無獨立按鍵或旋轉油門操作。保留原支點及控制行程。前段的碰撞與檔案大小紀錄為本次握把修訂前的版本，修訂後由共用流程重建及驗收。
