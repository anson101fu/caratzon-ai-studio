CARATZON V4.7.0 — 本地珠寶幾何基準測試 / Geometry benchmark pilot
此包為獨立離線測試，不是網站更新包；不要覆蓋 public 或 local，不用重啟 Bridge。

包含：
- double_gallery_4prong: 四爪雙層石托，GLB/STL/STEP；另有獨立參考寶石的展示 GLB。
- five_stone_row_coupon: 五粒排石測試件（不是完整戒指）。
- T_stone_layout_coupon: T 字五粒石位測試件（不是完整戒指）。
- benchmark_report.json: 幾何建模及截面測試結果，六爪雙層版本未通過網格檢測，故不交付該模型。
- export_inspection.json: 重新讀取 STL 及 GLB 標頭的檢測結果，以及使用者 caratzon-review.glb 的標頭資料；原始使用者模型未包含在本包。
- build_benchmarks.py, verify_exports.py: 獨立測試程式。可選擇在已安裝 CadQuery、NumPy、Trimesh 的 Python 環境執行；無需 GPU 或收費 API。程式不修改現有服務。

GLB 使用米單位；STL/STEP 建模以毫米為單位。匯入切片軟件仍需確認尺寸。
四爪樣本：內徑16.5、寬2.5、厚1.7、參考主石6.5mm。1.7mm 是此基準採用的工廠參考值，不是將客戶原本1.5mm靜默修改。
排石及T字：1.2mm參考小石，0.65mm預鑽孔，1.9mm節距。孔數由實際截面核對；並不證明實際寶石能固定。
四爪參考寶石為理想化圓錐外形，並非客戶實物；尚有微量相交（見報告），不可視作已完成配石驗證。
尚未實裝：任意AI融合網格局部修復、碎石自動定位、完整交叉戒臂、六爪雙層石托通過網格檢測、真機打印/鑲石、支撐架及CTB。現有網站功能不變。

公開參考（未直接複製外部程式或模型）：
Stuller CAD Production Standards: https://stuller.scene7.com/is/content/Stuller/DAS/09b4e2e2-e12e-45f8-a2ed-a4f80104aa9f.pdf
JewelCraft: https://github.com/mrachinskiy/jewelcraft
Innerscene: https://www.innerscene.com/tools/library/3d-parts/solitaire-engagement-ring-with-pave-shoulders-openscad-d60ed9eb
外部模型下載未成功，所有此包樣本為獨立編寫的基準，不是第三方實體模型。Stuller 的尺寸為特定工廠規格，需按材質/加工方式/寶石實物調整。
