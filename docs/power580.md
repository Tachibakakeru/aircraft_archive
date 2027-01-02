# Falcon 8X　PW307D 低壓風扇旋向複查

[本機雙向比較](http://localhost:8000/models_src/power580/index.html) · [候選全機](http://localhost:8000/models_src/power580/preview.html?model=f8x&cam=0,1.57,9.5,0) · [上一輪](power579.md)

## 結論與範圍

從機頭正視進氣口。v579 順時針，現有葉片幾何支持逆時針。仍欠可確認 D 型實機正常動力運轉方向的直接證據。v580 依使用者選定採用逆時針，同步發布 JSON、Blender、GLB。此為模型展示設定，不能作為實機維修依據。

## 原廠與監管資料

- [Dassault 原廠 8X 規格](https://www.dassaultfalcon.com/app/uploads/2023/02/Falcon-8X-backgrounder_-Sept-2020.pdf#page=7) 列三具 PW307D。[EASA 型別資料](https://www.easa.europa.eu/en/downloads/7735/en) 列 D 型維修手冊 30P3242、翻修手冊 30P3243 及安裝手冊 30P3400。[P&WC 技術出版品入口](https://www.rtx.com/en/prattwhitney/services/pwc-engine-services/technical-publications) 說明完整內容須透過客戶入口訂閱。沒有存取受限內頁。
- 在[公開可見的 30P3242 修訂 26 節錄](https://www.scribd.com/document/911156197/Content-Section-Handler) 核對到 05-20-00 定檢索引中的 72-30-01-320-801 及 72-30-01-220-805。索引指向葉片維護及出口靜子檢查，沒有風扇正常旋向。[P&WC SIL 索引](https://prd-sc102-cdn.rtx.com/-/media/pw/services/pratt-and-whitney-canada-engine-services/technical-publications/documents/sil_index.pdf?hash=629F54740035E868DE387BB7EEDC04B3&rev=0e566e3bca914c77adf51d3e5a72cced#page=55) 的 PW300-196 是風扇機匣襯層，適用 A、D 兩型不能據此認定同一旋向。[加拿大 CF-2026-44](https://ad.easa.europa.eu/ad/CF-2026-44) 涉及高壓渦輪盤，不能證明 N1 旋向。
- [FLYINGGROUP 實物照片](https://www.flyinggroup.aero/maintenance-news/) 顯示拆下的風扇葉片，沒有裝回後的觀察基準。7X 的 A 型訓練資料、附件傳動方向和模型的葉片傾角均不視為 D 型直接證明。

## 新查的實機影片

- [Bank Angle 黑色 8X](https://www.youtube.com/watch?v=ySeEZyNXXPY&t=76s) 抽看 0:19、0:38、0:57、1:16、1:36，1:16 機身標記對應 [OO-VSF](https://www.flightradar24.com/data/aircraft/oo-vsf)。左右側發進氣口可見，但陰影、畫面解析度與拍攝距離使單一葉片或錐帽記號無法可靠追蹤。
- [達梭巴黎航展 8X 示範](https://www.youtube.com/watch?v=qGzJG2OCxzQ) 抽查訪談、駕駛艙與飛行段落，沒有看見足夠的低速起轉特寫。[短版繞機影片](https://www.youtube.com/watch?v=L0uQZw7okL0) 所查片段以機內為主。不可用高速頻閃或停機受風吹轉來判定。
- 可解除保留的依據包括明列 PW307D 低壓軸正常旋向及觀察端的原廠資料，或可辨認 8X、無鏡像、由靜止進入正常動力運轉，且能連續追蹤同一特徵的進氣口近景。由後往前看與機頭正視的時鐘方向相反。

## 本機候選與驗收

模型鼻向 +X。按每片網格的跨距取 9 個截面，以樞軸為原點，取同一截面後緣向量與前緣向量的叉積。其 X 分量正值表示前緣在繞 +X 旋轉的方向上領先。左、右、中央各 22 片共 594 處都為正。v579 的局部軸指向 -X，展示轉速為 +541。試件只改三個轉速符號為 -541，保留原來的幾何、速度大小和其他動作。這是模型內部一致性檢查，不能驗證模型葉型與實物一致。

從專案根目錄以 Blender 背景執行 tools/power580.py。網站 JSON 解碼後只差三處。重開 Blender 比對 GLB 三條軌、1,119 點通過。檢視器在 3%、15%、75% 與 100% 各測 120 步，兩版每一軸的增量方向相反。啟動、停車、罩蓋、反推聯鎖均通過。停轉的五個開度與關罩的五個角度抽樣沒有風扇碰罩。離線檔以 model-assets-v580 封存。
