# 波音 737 NG、737 MAX 與 757 駕駛艙

[建模程式](../../tools/deck_boeing.py) 的 `build(o, k)` 只建立雙人駕駛艙。以公尺建模，X 向右、Y 向上、機鼻朝 −Z，地板面為 Y = 0。最後方隔板留在 Z = 1.9 m 之前。客艙、機身、封裝與發布由呼叫端處理。

## 逐型資料與照片

表中全長用來核對機型。機身加長的比例不套用到駕駛艙。照片只供確認空間與部件關係，建模程式不讀圖，也不帶入相片像素、原廠圖紙、航司標誌或第三方模型。各列實拍均已查看畫面，機型辨識的限制另列於表內。

| 站內 ID、機型 | 原廠規格與全長 | 實拍、比對結果與採用範圍 |
|---|---|---|
| `b736` 737-600 | [Boeing NG 規劃圖 §2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/737NG_REV_C.pdf#page=30) · 31.24 m | [瑞典事故調查委員會第 12 頁圖 4](https://shk.se/download/18.2d6f089b18faca29dc81cf24/1699873195263/RL2010_08e.pdf#page=12) 顯示兩側警示窗、中央左側三具備用圓表、上排五屏、下方一屏與黑色配平輪。庫內圖為 -700，僅補看頂板。 |
| `b737` 737-700 | [Boeing NG 機型表](https://www.boeing.com/commercial/737ng) · 33.6 m | [Ralf Roletschek 拍攝的 -700](https://commons.wikimedia.org/wiki/File:Cockpit-737-700-by-RalfR.jpg) 從兩椅之間看前方。採用斜頂板、前緣開關列、兩 CDU 之間的下顯示器、中央台後段通訊面板與三支紅色手柄。 |
| `b738` 737-800 | [Boeing NG 機型表](https://www.boeing.com/commercial/737ng) · 39.5 m | [Miami Air International N734MA](https://commons.wikimedia.org/wiki/File:The_Flight_Deck_of_the_Boeing_737-800._%282956276002%29.jpg) 正面可見雙側時鐘、兩座各一對方屏、左駕駛盤上的白色紙卡、雙推力桿、反推手柄及中央的輪形起落架手柄。紙卡是當次拍攝配置。 |
| `b739` 737-900 | [Boeing NG 機型表](https://www.boeing.com/commercial/737ng) · 42.1 m | [Alaska N302AS，文中第 5 張，非 ER](https://community.infiniteflight.com/t/the-front-pilot-cockpit-looking/861148) 可見機長側、三列圓表與中央台。右座受構圖限制，以 -800 的 N734MA 補足。庫內的 -900 圖亦為這架 -800。 |
| `b37m` 737 MAX 7 | [Boeing MAX 機型表](https://www.boeing.com/commercial/737max) · 35.6 m | [2018 Farnborough 駕駛艙照](https://commons.wikimedia.org/wiki/File:737_Max_Cockpit.jpg) 的網頁摘要寫 MAX 8，內嵌攝影圖說卻寫 MAX 7。[波音當年參展紀錄](https://boeing.mediaroom.com/2018-07-09-Boeing-to-Showcase-the-Future-of-Aerospace-at-Farnborough-International-Airshow) 可確認 MAX 7 參展，無法僅憑照片確認機號。取其試飛設備、頂板及中控比例，並與 MAX 10 試飛照互證。 |
| `b38m` 737 MAX 8 | [Boeing MAX 機型表](https://www.boeing.com/commercial/737max) · 39.5 m | [Aeroméxico XA-MAG，Eduardo Perusquia Jr.](https://www.jetphotos.com/photo/8899205) 的[攝影者貼文與照片預覽](https://community.infiniteflight.com/t/aeromexico-737-max-8-welcome-event-pictures-xa-mag/194164) 顯示四片大屏、中央備用儀表及頂板。依這次拍攝讓右內屏並列引擎與導航，沒有加裝試飛控制盒。 |
| `b39m` 737 MAX 9 | [Boeing MAX 機型表](https://www.boeing.com/commercial/737max) · 42.1 m | [Alaska Airlines 首班商業航班，Brian M. Westbrook 攝](https://www.geekwire.com/2021/like-fly-land-alaska-airs-first-commercial-737-max-9-flight/) 可見左內屏分區、中央小屏、下方兩台 CDU、配平輪與紅色手柄。兩位機師遮住部分側台，參照 MAX 家族照片補足。 |
| `b3xm` 737 MAX 10 | [Boeing MAX 機型表](https://www.boeing.com/commercial/737max) · 43.8 m | [UK Aviation News，Nick Harding 拍攝的 Farnborough 試飛機](https://ukaviation.aero/boeing-737-10-up-close-and-personal-in-pictures/) 顯示遮光罩頂的附加設備、左內屏分區、備用顯示器及下方手柄。配合 [Aviation Week 的四型共通性說明](https://aviationweek.com/aerospace/gallery-inside-boeing-737-10-paris)。沒有重現測試艙與配重設施。 |
| `b752` 757-200 | [Boeing 757 規劃圖 §2.2.1](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=20) · 47.32 m | [757-200 駕駛艙全景](https://commons.wikimedia.org/wiki/File:Boeing_757-200_flight_deck.jpg) 可見棕色操縱台、兩側窗柱、深色駕駛盤、雙層螢幕、座椅滑軌及後段斷路器。保留所攝左白右橘紙卡。暗屏區的錶面配置亦參照 -300。 |
| `b753` 757-300 | [Boeing 757 規劃圖 §2.2.2](https://www.boeing.com/content/dam/boeing/v2/airports/acaps/757_Rev_H.pdf#page=21) · 54.43 m | [Condor D-ABOA，JHenryW 攝](https://commons.wikimedia.org/wiki/File:Boeing_757-300_Cockpit.JPG) 清楚呈現 EFIS、EICAS 的三組上下屏，圓表與中央備用表、推力桿兩側控制區、雙側配平指示及深色檢查卡。後段布局以 -200 全景補充。 |

## 共用界線與操作

- **737 NG** 採用照片所見的六個顯示器位置與傳統備用表。四型共用這組主儀表及中央台，沒有依機身長度改鍵數或移動儀表。[Boeing NG 設計資料](https://www.boeing.com/Commercial/737ng/737-next-generation-design-highlights) 也說明航司可選擇不同設備。本例不涵蓋後期整合備用顯示器等其他配置。
- **737 MAX** 依[原廠說明](https://www.boeing.com/commercial/737max/by-design)採四片對角約 38 cm 的大屏。外側兩片為主要飛行顯示，內側其中一片分兩區共用一個邊框。MAX 8 與 MAX 9 呈現不同照片裡的頁面選擇，兩型的硬體可以相同。MAX 7、10 示範試飛機上的控制盒，沒有據此推定量產選配。庫內四型的 `cockpit.jpg` 都是上述型號標示有疑義的同一張照片。
- **757** 另建較外展的窗框、棕色儀表台、三對上下排列的顯示器、非對稱圓表列、雙側控制台及較寬的中控與頂板。兩款採用同系傳統航電，沒有涵蓋現代大屏改裝。照片中的紙卡與顏色差異不代表次型號必備設備。
- **機構** 兩支駕駛盤可同步滾轉、沿中空軸套前後移動，推力桿連同反推握把成對動作，左側減速板桿和右側襟翼桿可各自移動。頂板左紅右白兩鍵用於站內電源和照明，位置與顏色為操作提示。其餘按鍵、配平輪、起落架手柄、腳蹬、座椅及兩側操舵裝置為靜件。
- **限制** 依照片估算艙內站位、曲率和機械行程。頂板分區、旋鈕、刻度、紙卡線條與開關陣列有簡化。NG 兩片中央顯示器與 757 上下 EICAS 沿用同一種站內引擎畫面，CDU 畫面及各螢幕內容為展示用途。未模擬各頁的真實控制邏輯、特定航司程序或試飛紀錄系統。

## 串接與驗證

呼叫端準備空白的 `meshes`、`rig`、`displays` 與 `views`，並提供 `Interior` 的儲存、鉸鏈、顯示與視角方法。回傳的 `deck` 為 `737NG`、`737MAX` 或 `757`，各型均為雙發和駕駛盤。前五個視角依序為全景、機長、副駕駛、中央台與頂板。合併客艙後須再以完整模型檢查機構、視線和匯出。

十型量化後的駕駛艙均已通過獨立 Blender 檢查。每組動件抽樣 101 個位置，雙駕駛盤滾轉各交叉五段俯仰，檢查動件與靜件表面、不同動件的三角形掃掠包圍盒、視角前方 14.5 cm 及網格索引。離散抽樣不能證明所有連續姿態，也不包括客艙或網站操作。
