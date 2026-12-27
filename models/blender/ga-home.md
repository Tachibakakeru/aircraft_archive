# 四款套件機的座艙與行李區

[建模腳本](../../tools/ga_home.py) 以公尺建構獨立艙內場景，向右為 +X、向上為 +Y、向機鼻為 −Z。由 [GA 組裝器](../../tools/ga_interiors.py) 呼叫。第 1 至 5 鏡依序看左座、全板、航電、動力控制及操縱桿與腳蹬。第 6 鏡在四座機看後排，在雙座機回看並排座椅。其餘四鏡查看肩帶、側窗、行李區及出入口。

| 圖鑑 ID | 含駕駛席 | 模型最大寬 × 地板至頂部（公尺） | 鏡位 | 關節 | 動態顯示面 |
|---|---:|---:|---:|---:|---:|
| rv10 | 4 | 1.226 × 1.323 | 10 | 14 | 6 |
| rv14 | 2 | 1.168 × 1.185 | 10 | 12 | 2 |
| sling2 | 2 | 1.180 × 1.205 | 10 | 11 | 2 |
| slingtsi | 4 | 1.180 × 1.264 | 10 | 14 | 4 |

表中寬度按原廠公開值取近似，模型高度含低於座墊的腳坑。不同量測站位不能直接互換。各機逐一查看下列實機照片，再由截面、弧框與管件重建，未將照片或商標貼入幾何。電子畫面由網站繪製，按鍵刻字與部分小錶簡化。僅供觀察配置與動作，飛行操作請以個別機的手冊為準。

## Van’s RV-10

- [原廠機型資料](https://www.vansaircraft.com/rv-10/)、[座艙尺寸圖](https://www.vansaircraft.com/wp-content/uploads/2018/12/interior_rv-10.gif)及[原廠型錄第 1、2 頁](https://www.vansaircraft.com/wp-content/uploads/2019/01/10FLY-2-19-Screen.pdf#page=2)顯示四席、IO-540、左右上掀門與左側行李口。圖上前排寬 48¼ 吋、後排 46 吋。依此配置較窄的後排座位。型錄的 40½ 吋座艙高在尺寸圖上以座面附近為起點，模型前座墊至頂部約 1.04 公尺。
- 依型錄內頁 **N25CM** 儀表照片，左右橫屏之間再升高一片大地圖屏，中央下緣接小導航屏、下延設備台及三桿座。左外側另有小型備用儀表。雙桿下段彎曲、握把底座外擴，前風擋有中央細支柱。黑油門和藍槳距控制繞不同軸心前推，紅色混合比桿固定。
- 內頁另一張照片提供淺灰椅面、黑肩帶、肩墊、頂部風口與分開的高椅背。後排保留兩席及中央扶手，第 8、9 鏡可分別看旅行袋和活動行李門。座椅與儀表照片未證實為同一架。後座縫線、椅背收納袋、行李與門內把手造型依可見比例補足，未模擬拆椅或座椅滑動。

## Van’s RV-14 / 14A

- [原廠型錄](https://www.vansaircraft.com/wp-content/uploads/2019/01/14FLY-e-02012019.pdf)列 IO-390、雙座、定速槳與 46 吋艙寬。[原廠尺寸圖](https://www.vansaircraft.com/wp-content/uploads/2019/01/interior_rv-14.gif)另標前段 42½ 吋及椅背後行李區。這裡使用 **RV-14A** 的座艙選裝例。
- [KITPLANES 的 N214VA 試飛與儀表照片](https://www.kitplanes.com/vans-rv-14a/)呈現雙 Dynon SkyView HDX、中央兩直列控制器、橫式電台、五鍵開關排及上方紅白拉柄。[俯拍座椅與推拉桿](https://www.kitplanes.com/vans-rv-14/)可見黑油門、短備用進氣鈕、藍槳距、紅混合比、低中央隧道及選油閥。油門與槳距直線移入開孔套筒。備用進氣與混合比固定。
- [尾輪型實拍的行李區和桿座](https://www.kitplanes.com/taildragger/)補足防翻框、延伸至後艙壁的肩帶及金屬結構。採低椅背、五點式織帶、長彎桿與板金行李平台，後方加橫肋與鉚釘。座椅內襯與開關位置綜合不同年份，後艙行李袋是尺寸示意。保留固定後框，僅前段艙罩向上掀起。

## Sling 2

- [Sling 原廠規格](https://slingaircraft.com/aircraft/sling-2/)列雙座、46.5 吋艙寬及 Rotax 912 iS。[飛行手冊 2.3 版第 7.9 節](https://www.goflyaviation.com.au/wp-content/uploads/2025/08/Sling-2-POH-2.3-RSA-operating_handbook.pdf#page=109)提供座墊前凹口、雙桿、選油閥和中央兩桿的相對位置。
- 內裝選用 [KITPLANES〈Sling Shot〉](https://www.kitplanes.com/sling-shot/)拍攝的早期 **912S** 示範機。[雙 MGL 面板](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-mgl.jpg)中間上方為兩只圓錶，下方為電台，左右屏有直列按鍵。[中央操作台](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-brake.jpg)採左油門、右手煞車，保留橫向握把、彎金屬桿和分節泡棉握柄。只有油門活動，未加腳尖差動煞車。
- [座椅](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-seats.jpg)、[行李區](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-baggage.jpg)及[滑罩](https://www.kitplanes.com/wp-content/uploads/2019/05/sling-canopy.jpg)可見藍白獨立頭枕、四點式安全帶、椅後雙收納袋、地毯固定帶、後側窗和外側導軌。前風擋與後拱固定，活動框沿雙軌後滑。
- 襟翼採[早期試飛記述的上下撥鈕](https://planeandpilotmag.com/sling-2-the-soul-of-a-fighter/)。後期手冊另有四段旋鈕或按鍵配置。圖鑑引擎保留 912 iS，沒有將早期化油器機的儀表當成當代標配。圓錶指針、煞車和選油閥靜止。

## Sling TSi

- [原廠現行資料](https://slingaircraft.com/aircraft/sling-tsi/)列四座、46.8 吋／1.18 公尺艙寬及 Rotax 916 iS。模型取原廠公制值。內裝依 [KITPLANES 2019 年實拍](https://www.kitplanes.com/sling-tsi/)的 **915 iS** 示範機，保留圖鑑的 916 iS 規格。試飛稿列寬 44 吋，原文未說明量測基準，沒有用它改動圖鑑。
- [原刊 PDF 第 4–6 頁](https://nvav.nl/sites/default/files/aircraft_files_types/Sling-TSi.pdf#page=4)依序可見雙 G3X、上方小備用屏、中央導航與電台、左右下緣開關列，以及藍米色高背桶椅、兩席共用的後座墊、外側上掀門和行李區長件開口。保留座椅直向條紋、後座菱形車縫、降落傘設備包柱和可向後看入的選配滑雪板收納槽。後座固定直立，不示範折疊。
- [TSi 飛行手冊 3.5 版第 7.2 節](https://post747.org/media/sling/Sling-4-TSi-Pilot-Operating-Handbook-Rev-3.5.pdf#page=108)與[儀表清單](https://post747.org/media/sling/Sling-4-TSi-Pilot-Operating-Handbook-Rev-3.5.pdf#page=125)提供桿頭四鍵、頂部通話鍵、雙腳蹬、襟翼及螺槳控制器位置。採四段旋鈕式襟翼和藍色槳距控制器，網站以連續角度顯示。中央油門可推，右側手煞車固定。後排帶路、頭靠輪廓、長件槽深度和安全設備包形狀為近似。

## 聯動與複驗

- 四型各有兩支操縱桿，副翼帶動滾轉，升降舵疊加俯仰。四片腳蹬成對反向運動。紅、白開關分別控制顯示與照明。槳距通道 `pitch` 與操縱桿關節的俯仰角欄位同名，兩者用途不同。Sling 2 沒有槳距通道。
- RV-10、TSi 各兩扇上掀門用 `cabin_doors`，行李口用 `cargo_aft`。RV-14A 前掀罩也沿用外模的 `cabin_doors`，Sling 2 滑罩單用 `canopy`。框與窗柱圍出實際開口，省略透明殼。開啟方向按機構，78° 側門、72° 行李門、49° 前掀罩與約 0.70 公尺滑程依外模展示範圍，鉸鏈、開關行程、織帶錨點及座位站距皆有近似。
- 重建由主流程執行 `python tools/ga_interiors.py rv10 rv14 sling2 slingtsi`。以 Blender 背景執行 `tools/check_executive_interiors.py`，在 `--` 後指定同一組機型。另查第 6 至 10 鏡、門與框、桿套、電門及推拉桿套筒。三維站位與配色分開比對，RV-10 與 RV-14A 保留近似的短柄電動襟翼開關，兩款 Sling 都有中央手煞車。
- 本組在隔離目錄逐型建立 JSON，重新產生的位元組一致。Blender 逐動件抽樣 101 點，操縱桿交叉五段俯仰，四型均未回報干涉。40 個鏡位以靜止姿態 168 × 96 射線抽樣，未命中朝外反面。另查左右前後共 16 處窗口中心及 8 處固定框／窗柱。這些檢查不涵蓋無限多的中間角度或所有靜態裝飾件彼此的接觸。
