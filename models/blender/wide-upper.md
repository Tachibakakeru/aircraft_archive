# 雙層廣體客機的上層客艙

`tools/wide_upper.py` 的 `build(o,k)` 在原有 11 個視角之後增加上層走道、上層窗位兩個前視角，回傳兩組繁中、英文、日文短標籤。三段都以公尺製作，機頭朝 −Z，Y 向上，放在 Z 約 20 至 32 公尺的獨立空間。入口由視角切換，前後隔板、樓梯下端及舷窗均封閉。模型與螢幕圖形用幾何重建，未取用照片作材質。

| 機型 | 展示段 | 每側主窗 | 第 13 視角 |
|---|---|---|---|
| a380 | 8 排 2-4-2，共 64 席 | 12 扇 | 左窗，朝前排螢幕 |
| b744 | 第 82–86 排，共 18 席，第 86 排僅右側 | 出口前 6 扇、後 9 扇 | 左窗 85A |
| b748 | 第 83–88 排，共 24 席 | 出口前 3 扇、後 15 扇 | 右窗 88K |

## A380-800｜新加坡航空早期上層經濟艙

[新航舊版座位圖第 2 頁](https://www.singaporeair.com/pdf/seatmaps/airbus380.pdf#page=2) 的上層後段有 88 席經濟艙。依照兩邊各兩席、中間四席的標準排，重建雙走道、中央與兩側的行李櫃、閱讀燈、椅背螢幕、圓形杯架、收折桌面與書報袋。中央座椅用藍綠色，靠窗雙席用暖棕色，窗下連續置物櫃分蓋，尾端用扇形踏階表現轉彎方向。

對照 [2012 年 SQ12 搭乘紀錄](https://pointstopointb.wordpress.com/2012/07/22/wrapping-up-star-gold-with-one-trip-on-singapore-airlines/) 中的[上層窗框及櫃蓋實拍](https://i0.wp.com/i1167.photobucket.com/albums/q635/amolkold/IMG_1746.jpg)與[椅背袋和地毯實拍](https://i0.wp.com/i1167.photobucket.com/albums/q635/amolkold/IMG_1744.jpg)。另參考 [Paul Wallbank 的 71K 座位紀錄](https://paulwallbank.com/2013/10/28/singapore-airlines-flight-222-sydney-to-singapore/)。展示段採約 0.813 公尺排距，省去部分排、廁所與出口區，沒有照搬缺窗排或尾端縮排。配色與椅背介面為近似，僅代表早期產品。

## 747-400｜漢莎航空上層商務艙

[漢莎 67C／32P／272M 官方配置圖](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/74e/seatmap_747-400_67c32p22m.pdf) 顯示上層第 81–86 排，出口在第 83 與 84 排間。取後五排，左側末端留給直梯與隔櫃。較平直的櫃門、暖色長燈與窄窗框，搭配分隔式窗下儲物櫃。排距約 1.576 公尺。

對照 [Solemate Adventures 的 LH493 實拍紀錄](https://www.solemateadventures.com/lufthansa-747-400-business-class-review-vancouver-frankfurt/)，其中[走道與行李櫃](https://www.solemateadventures.com/wp-content/uploads/2026/05/Lufthansa-747-Business-Class-Upper-Deck.jpg)、[頭枕和橘棕色隔板](https://www.solemateadventures.com/wp-content/uploads/2026/05/Lufthansa-747-Business-Class-84H.jpg)、[雙螢幕、置物袋與分腳板](https://www.solemateadventures.com/wp-content/uploads/2026/05/Lufthansa-747-Business-Class-Upper-Deck-Leg-Room.jpg)分別用來判讀頂部、座椅正面與椅殼背面。

## 747-8 Intercontinental｜漢莎航空上層商務艙

[漢莎 8F／80C／32P／244M 官方配置圖](https://www.lufthansa.com/content/dam/lh/documents/discover-lufthansa/lufthansa-fleet/74h/201812_B748_8f80c32e244B.pdf) 的上層有八排、32 席。保留出口前一排及後五排，最後一排左右都有座椅，樓梯起點在左側末排之後。依 [The Points Guy 的座椅規格與艙內紀錄](https://thepointsguy.com/airline/reviews/lufthansa-747-8-business-class)採約 64 英吋排距。較長的後段以弧形頂櫃、冷色頂燈和較大窗框區分。

[Urban Escape Stories 的搭乘紀錄](https://urbanescapestories.com/lufthansa-747-business-class-review/)與[兩扇舷窗及側櫃通風格柵](https://urbanescapestories.com/wp-content/uploads/2025/07/Seat-1-576x1024.jpeg)、[銀色椅殼與螢幕側面](https://urbanescapestories.com/wp-content/uploads/2025/07/Drinks-576x1024.jpeg)用於比對。兩款 747 採同代漢莎家具，雙席肩部向外分開，腳端向中央腳台靠攏，共用扶手操作面板與獨立分腳板的設計。照片中的餐飲、布品與品牌標誌均省略。

## 適用範圍

- 上述排數、窗數是展示段的值。兩款 747 另有出口觀察窗。窗距、側壁斜度、窗洞尺寸、出口位置和家具外形由座位圖與實拍估算，未取得原廠內裝施工圖。舷窗由多層窗框、密封邊和內凹的淡藍色採光面組成，無即時外景。
- 每款只保留後樓梯的上端五階、扶手和圍板，樓梯未接通下層。艙門、櫃門、椅背、腳台、螢幕和桌板都是靜態外觀，沒有增加控制通道。所有網格以 `Annex ` 起名，同型座位與窗框等重複件用 `repeatZ` 放到各自站位。驗收與統計需展開這些站位。

## 獨立驗收

以空白的 `Airliner('a320')` 容器分別組裝三段，在 Blender 5.2.1 背景模式解碼並展開實例。檢查名稱唯一性、索引範圍、走道前後封板、90 扇主窗中心與六個前視角。走道視線先抵達前隔板或簾幕，座位視線先抵達前排螢幕，交點均在相機目標之後。這些是局部射線檢查，未驗證整機整合、實體手機效能或每一對家具的接觸面。

| 機型 | 材質分組 | 單組最多頂點 | 儲存三角面 | 展開三角面 |
|---|---:|---:|---:|---:|
| a380 | 58 | 960 | 14,868 | 83,736 |
| b744 | 81 | 896 | 14,288 | 47,264 |
| b748 | 82 | 1,072 | 14,612 | 59,796 |
