# v574 主輪收納與輪艙門複查

基準為 main 9a77be25 和 model-assets-v573。這輪檢查 v573 的 35 型待判讀機型及兩款 Piper。[逐架判讀、資料與測試數字](gear574.csv)包含 12 型修正、17 型維持及 8 型待證。保留代表沒有發現足以更改收納方式的證據。技術欄包含原廠手冊、同系教材、型錄或試飛資料，照片欄包含機型專頁及同系實照。未取得逐型的工程尺寸。

## 判讀原則

- [PA-46-350P](https://manuals.plus/m/c99984501b941ba6d9a81d94e6252b07a7524387d3703b6646c58117bbb9271e.pdf#page=200) 和 [PA-46-500TP](https://data.ntsb.gov/Docket/Document/docBLOB?FileExtension=pdf&FileName=Piper+-+PA-46+POH_AFM+Excerpts-Rel.pdf&ID=19362052#page=3) 都記述向翼根收納以及與支柱連動的門。[同系 Meridian 機腹照](https://www.privatefly.ch/private-jets/turboprop-hire/Piper-PA46T-Meridian)支持保留外露輪面。M350、M500 按各自輪心、支柱位置修整門肩與輪緣。缺少兩款收妥正投影，外露量仍屬示意。
- [VL3 試飛資料](https://www.kiwiflyer.co.nz/KiwiFlyer-Issue-90-Complete.pdf#page=7)指出收輪後由單片門遮住輪和支柱。補整片罩、邊壁及連桿淨空，保留既有鉸鏈與示意行程。主輪朝下、朝外和朝上抽樣射線均已遮住。Arrow III 仍可見輪面。
- Citation 八型處理開口方角及門緣，保持各自輪徑、鉸鏈和行程。部分採同系構型，不能當作 Gen3／Gen2 或 Ascend 量產門板的實測尺寸。
- 待證為 Denali、P2006T NG、H160、H175、H215、Bell 525、AW169 與 Seamax M-22。還需對應構型的收妥機腹／正側視或維修圖，尤其 H175 的收輪翻轉角和 AW169 的配置差異。

## 驗證與重建

37 型以 0.5% 行程與轉向抽樣共 7,541 姿態。12 型修改後以 0.25% 及轉向抽樣 4,860 姿態。逐型比對三角面 BVH 接觸對（樞軸、零件名），未發現新增接觸對。既有輪軸、襯套或連接件仍有接觸，沒有量測承載變形、全部複合動作或每一接觸深度。射線只看指定方向遮蔽，不代表外露面積。重新載入 12 套 Blender 與 GLB，比對更新的門片與邊框幾何、父節點、樞軸和動畫。

以專案根目錄、Blender 5.2.1 背景模式執行。以 v573 的 JSON 及同版來源為輸入，若已安裝 v574，建模指令末加 `-- --from-backup` 使用 models_src/gear574/old/ 的平鋪備份。先驗證暫存目錄，再將每型目錄下的 json、blend、glb 分別複製到 models、models/blender、models/glb 並重新驗證。model-assets-v573 仍為正式標籤。

```powershell
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/refine_gear574.py
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_gear574.py -- --stage
# 安裝三種檔案後，$three 指向本機 Three.js r128
& D:/blender.exe -b --factory-startup --python-exit-code 1 -P tools/check_gear574.py
$keys = 'm350 m500 citation citationm2 cj1 cj2 cj4 citationcj4 citationxls ascend arrow3 vl3'.Split(' ')
$env:STEPS = '400'
node tools/gear_poses573.cjs $three models_src/gear573/retest574 $keys
& D:/blender.exe -b --python-exit-code 1 -P tools/gear_scan573.py -- retest574 scan574 $keys
& D:/blender.exe -b --python-exit-code 1 -P tools/gear_exposure573.py -- retest574 exp574 $keys
```

## 本機效能

12 型 JSON 合計增加 342,601 bytes，合併後網格數不變。VL3 固定邊框併入同材質機翼，活動門仍獨立。M350、CJ1、VL3 在內建瀏覽器 1280×720、390×844、844×390、820×1180 交替兩輪共 48 組。新舊繪製呼叫與幾何／紋理數一致。首屏中位 453 → 465 ms，各組同步繪製 P95 的中位 3.65 → 4.10 ms，新版 504 次提交中 0 次達 50 ms。視窗尺寸模擬受分頁節流，無可靠 FPS 或實機記憶體讀數，不能據此推斷手機持續幀率。檢查頁和測試檔僅供本機使用。
