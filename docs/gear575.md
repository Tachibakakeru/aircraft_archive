# v575 側收起落架複查

基準為 2d22c504 與獨立標籤 model-assets-v574。見[八型判讀、原廠與技術資料、實照連結](gear575.csv)。照片用於判讀，未隨模型散布。此為機構展示，不用於操作、維修或間隙量測。

## 修正與限制

- H175。依 [Airbus 地面救援手冊](https://www.airbus.com/sites/g/files/jlcbta136/files/2025-01/master_ec175_ground_rescue_booklet.pdf)、[空中側照](https://verticalmag.com/news/despite-market-airbus-keeps-improving-h175/) 與[斜前照](https://www.defensa.com/mexico/mexicana-pegaso-firma-orden-h175) 比對。主輪保持直立、露在側面。以橫軸取代縱軸，從原放輪位置向後上方轉 54°，重排耳軸與支座。按 h175_frame 的原始機腹截面補回原本為翻平主輪挖出的空腔，內襯邊移回蒙皮內。相機透視、輪架行程及外露高度仍有近似。
- M‑22。對照 [M-22 操作手冊轉載](https://www.scribd.com/document/565003712/SeaMax-M-22-POH)、[N139SM 水面上方實拍](https://todosabordo.blogosfera.uol.com.br/2017/09/03/aviao-fabricante-brasileira-embraer-seamax-volato-inpaer-scoda-novaer-csa/) 及[機腹照片集](https://www.airwar2.ru/enc/la/seamax.html)。把向外停在翼下的主輪收至船身旁，移低支點、將斜拉桿根部往後移、增加固定支座及轉軸，補側面弧形輪穴輪廓。原試作 135° 在最後一段擦到船身，調為左右鏡像 128°。這兩型的角度是本站鉸鏈的擬合值，原廠並未提供可校準整段行程的尺寸。M‑22 未建立實機全深度輪穴及其內部結構。
- P2006T NG、AW169 可收輪型、H215 和 Bell 525 維持既有構型。H215 的突出量依同系 AS332L 資料推定。Bell 採試飛機照片。Denali 及 H160-B 尚待可辨識精確型別的機腹收輪照或維修剖面。沒有把缺乏反證等同於每個細節已獲確認。

## 複驗

從乾淨 v574 輸入，在專案根目錄背景執行。已有本機 v575 時，在建模指令末加 `-- --from-backup` 以 models_src/gear575/old/ 的平鋪 v574 檔案為輸入。先驗暫存區，再把 models_src/gear575/各機型/ 裡的三個檔案分別安裝至 models、models/blender、models/glb。正式版本標籤等核准再建。

```powershell
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/refine_gear575.py
& D:/blender.exe -b --python-exit-code 1 -P tools/check_gear575.py -- --stage
# 安裝後，$three 指向本機 Three.js r128
& D:/blender.exe -b --python-exit-code 1 -P tools/check_gear575.py
$env:STEPS = '400'
node tools/gear_poses573.cjs $three models_src/gear573/poses575 h175 seamax
& D:/blender.exe -b --python-exit-code 1 -P tools/gear_scan573.py -- poses575 scan575 h175 seamax
python tools/bench_viewer.py h175 seamax --channel gear --baseline 2d22c504
```

兩型各以 0.25% 間隔測 401 姿態。H175 維持原 14 組接觸。M‑22 移除左右拉桿碰翼撐的 2 組，新增左右銷軸與主腿、斜桿在支點的 4 組預期接觸，合計 12 組。這是指定動作與網格交疊篩查，不涵蓋所有複合動作或受力變形。複驗網站、Blender、GLB 兩側主輪位置、樞軸、幾何及離線動畫。H175 各側 361 個、M‑22 各側 181 個旋轉樣本，另在端點及中段檢查輪心世界座標。

八型均有可動件 CPU 新舊基準。本批兩型 JSON 合計增加 40,664 bytes。H175 三角面不變，M‑22 增加 3,300 面。固定支座及船身使用既有機身材質，兩型合併後網格各維持 51 與 33。內建瀏覽器取樣見 Progress.md。
