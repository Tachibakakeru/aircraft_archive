# 推力台與反推查核 · v496

## 逐型索引

每型分開判讀推力控制、手動／自動推力、反推或反槳。控制件照片不足時，下列文件標示同系、選配、設計概念或示意的部分。[機內複檢](interior-review.md) 保留前次的機型、照片和規格對照。

| 資料組 | 逐型條目 | 機內推力 | 其中可反推／反槳 |
|---|---:|---:|---:|
| [窄體客機與區域客機](thrust-narrow.md) | 34 | 34 | 33 |
| [寬體機](thrust-wide.md) | 22 | 22 | 22 |
| [公務機](thrust-executive.md) | 25 | 25 | 20 |
| [輕型機](thrust-light.md) | 30 | 30 | 12 |
| [通用航空與特殊機型](thrust-ga.md) | 32 | 27 | 7 |
| [歷史機與運輸機](thrust-archive.md) | 40 | 39 | 29 |
| 合計 | 183 | 177 | 123 |

另有 [27 型直升機](review-rotor.md)，保留總距和旋翼展示。直升機飛行指引系統也可能有復飛模式，例如 [S-92A 調查報告](https://www.tsb.gc.ca/eng/rapports-reports/aviation/2011/a11h0001/a11h0001.html)，本輪只做固定翼推力台。四款牽引滑翔機及 AS 33 Me 自力起飛滑翔機沿用原控制。C939 僅有概念展館，外部反推僅為設計示意，沒有可操作的駕駛艙。C929 的推力台也屬概念展示。

## 操作及限制

1. 在檢視器進入駕駛艙，選中央台或推力桿鏡位。直接拖主握把、短反推桿、解鎖片或反槳操作件。可操作的按鍵可短按或拖動。保留鍵盤、推力定位按鈕及反推滑桿。拖空白處改變視線，雙指縮放。
2. 機內 JSON 的 thrust.mode 分成 button（57 型，按鍵送出展示推力指令）、detent（21 型，依機型在指定位置或前止擋作用）、ga（62 型，重飛指引，推力手動）及 manual（37 型，保留手動動力）。gates 也包含操作行程端點，畫面吸附不等於實機有實體卡槽。協和號採 MAX FWD。參考 [Airbus 重飛推力說明](https://safetyfirst.airbus.com/flying-a-go-around-managing-energy/) 及 [737 操作事件調查](https://www.atsb.gov.au/investigations/ao-2015-066)。
3. 71 型以反推柄抬升、27 型以解鎖機構、25 型以反槳呈現。其餘 54 型有推力台但未配反推。在高推力狀態請求反推，展示會讓主桿及轉速先退回慢車，展開途中限制行程，鎖定後才提高反向展示轉速。可中途取消，收妥前禁止正推。反槳可要求部分行程。顏色與狀態提示參考 [Airbus 反推說明](https://safetyfirst.airbus.com/thrust-reverser-selection-is-a-decision-to-stop/)。
4. A380 限內側兩具，Falcon 900LX／8X 限中央發動機。ATR 42、72、72F 與 An-132 的槳葉在檢視器內補反槳軸，不改原外模檔。[An-132D R408](https://www.dowty.com/news/the-antonov-an-132d-takes-off-with-dowty-propellers-r408-propeller-systems) 與展示版角度分開判讀。A340-300 依 [Airbus CFM56-5C](https://safetyfirst.airbus.com/app/themes/mh_newsdesk/documents/archives/a340-thrust-reverser-unlocked.pdf) 改為四具各四片翻門。
5. 共用座艙各發動機同步操作。A350-900 獨立展示可分推左右正推，反推為成對操作。網站引擎百分比、吸附寬度、聯鎖及時間為地面互動展示。除另註的參考值外，行程速度與角度為視覺近似。沒有實作完整飛控、FADEC、真實空速／接地感測或重飛航跡。GLB 含運動演示，互動和動態儀表由網頁執行。

## 重建與回歸

- 六組既有內裝產生器分別調用 tools/thrust_*.py。依 [機內複檢](interior-review.md) 重建後，用 Blender 背景執行 tools/export_executive_interiors.py，帶入機型代碼。動畫保留主桿、附屬按鈕、解鎖片及往後行程。獨立 A350-900 由 tools/build_a359_cockpit_blender.py 重建。A340-300 外模用 blender -b -P tools/build_airframe_batch.py -- --export a343。
- node tools/check_thrust.cjs 以 20、60、120 FPS 模擬卡位、指引、轉速、聯鎖、中途取消及收回。另以 Three.js r128 執行 check_takeoff.cjs、check_rotor_interiors.cjs、check_cockpit_drag.cjs。依前次索引提供視線結果路徑。新型號須同時比對機內 reverse 控制與外模實際關節。
- Blender 以 check_executive_interiors.py 驗證 101 個姿態，用 check_interior_sightlines.py 檢查主視線與命中點，再由 check_interior_exports.py 回讀 Blender 與 GLB 動畫。A340-300 另檢外部關節與殼面。抽樣通過僅代表所測行程與狀態。
