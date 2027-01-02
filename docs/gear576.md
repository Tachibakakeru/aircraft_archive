# v576｜Denali、H160 起落架幾何複查

## Beechcraft Denali

- [Textron 官方機型頁，Dimensions](https://beechcraft.txtav.com/en/turboprop/denali) 將 Wheelbase 列為 15 ft 1 in (4.60 m)，Tread 列為 16 ft 6 in (5.03 m)。採公制顯示精度，以模型輪軸中心計算。比對 [N220BT 起飛照](https://www.jetphotos.com/photo/10390299)、[N222NT 原廠試飛與製作紀錄](https://fly.txtav.com/2020_02_CN_TP-Denali-Insider-Landing-Page_Landing-Page.html?values=Denali) 和 [2025 展場實機](https://www.ainonline.com/aviation-news/business-aviation/2025-07-29/textron-aviation-upgrades-depend-customer-input)。
- 前輪總成向前 83 mm（軸距 4.517 → 4.600 m），左右主輪各外移 42 mm（中心距 4.946 → 5.030 m）。前輪轉向樞軸隨前架平移。按原收輪終點反算主架耳軸，修改支架、支柱罩上緣與四塊輪艙內襯，避免途中擦壁及共面閃爍。
- 原廠標示的兩個距離可核對。各支點如何分配修正量、3 mm 內襯偏移及罩緣避讓均為建模取值。公開試飛照缺清楚的垂直翼底視角，無法量出量產機主輪外露高度，保持收妥輪心與輪面方向。

## Airbus H160-B

- [Airbus H160 Ground Rescue Booklet，修訂 0，第 3 頁](https://www.airbus.com/sites/default/files/2025-01/h160_ground_rescue_booklet_original-issue-february-2021.pdf#page=3) 正視圖以標線 2.75 m 為基準，圖面主輪中心間隔約為該標線的 93%，採約 2.56 m（原模型 2.302 m）。印刷圖解析度、輪廓與透視限制使此值僅可用作外觀比對。2.75 m 是機身寬度。
- [巴西 ANAC 評估報告，第 58–59 頁](https://www.gov.br/anac/pt-br/assuntos/regulados/aeronaves/avaliacao-operacional/RelAvOp_H160_B.pdf#page=58) 核對雙前輪和兩支單輪主架。對照 [JA01NH 地面照](https://lien0523.doorblog.jp/archives/17419724.html)、[民用 H160 收輪側照](https://www.avbuyer.com/aircraft/helicopter/turbine/airbus/h160/374077) 及 [垂直飛行學會機腹實拍](https://gallery.vtol.org/image/Nvaj)。未用 H160M、AW139 或模擬器圖片推定民用機構。
- 修正兩側避震筒、叉架、軸座與輪心。首版支點碰到滑門下軌、後艙及側罩，已退回重算。模型支點每側外移 9 mm，行程 106.5° 為配合現有艙形、側向遮蔽與輪胎淨空選用的示意值。缺可核實的 AMM ATA 32 剖面及清楚的收妥正下方照片，無從認定真實角度、底部封閉方式或補設額外艙門。

## 重建、驗收

1. 從 v575 的站內模型及同版 model-assets-v575 的 Blender、GLB 執行 `blender -b --factory-startup --python-exit-code 1 -P tools/refine_gear576.py`。可改用 `-- --from-backup` 讀取 models_src/gear576/old 的平放三格式原檔。工具會拒絕再套用一次。
2. `blender -b --python-exit-code 1 -P tools/check_gear576.py -- --stage` 驗證暫存，再將各對應檔案放入 models、models/blender、models/glb。去掉 --stage 可重驗成品。兩型保留各自輪架和原有時間曲線。以 gear_poses573.cjs 和 gear_scan573.py 檢查前後姿態，另驗證收妥視線。
3. 站內格式、Blender、GLB 同步核對 Denali 93 件、H160 48 件。輪胎向下可見不等同穿透，射線通過率也不代表面積。網格離散抽樣只能排查已測姿態。兩型修改前後三角面和網格數維持相同，本次只改這兩型。發布時應先封存核對 4 件離線檔，再更新下載指向與 main。
