CARATZON V4.7.0 Pilot / 四爪雙層石托試用整合版
1. 4090: 解壓全部，確認無客戶任務，雙擊 INSTALL_CAD470.bat，選 Y。
   安裝器只接受已安裝的 CAD469 原始模組；通過四個測試後才替換，保留 cad464.pre470.bak。
   若失敗請保留現有服務並截圖；可用 ROLLBACK_CAD470.bat 還原。
2. 安裝成功後，把 public 合併到 C:\Caratzon-Web（不是 GPU 運算資料夾），Commit + Push。
   保留其他檔案，不上傳 local/、Python 環境、Token 或測試模型。
3. Cloudflare 部署後 Ctrl+F5；頁面顯示 V4.7.0 Pilot。
   Bridge 仍顯示 4.6.4，無需改 Bridge、ComfyUI、Ollama、Tunnel。
4. 用清楚顯示雙層石托的普通圓形四爪戒指測試，輸入真實主石尺寸。
   免費工作台的生產用途中，若辨識並成功使用新模組，狀態會顯示 CAD470。
   只提供待復核的 CAD 草稿；候選 GLB 可以下載，生產下載審核仍保留。
範圍：四爪、圓石、無碎石、無雕花、無交叉戒臂；限制尺寸見程式。六爪及不適用的簡單款保留 CAD469。
不包括複雜原款局部修復、排石自動建模、六爪雙層石托、打印驗證或五人同時運算。
實測：本地 CadQuery 2.8.0 幾何測試；未驗證 Windows 安裝、Ollama 真實分類、Cloudflare 端到端。
前台基於 GitHub 已核對的 V4.6.8，另包含之前 V4.6.8a 候選 GLB 下載修正。不要將本 ZIP 整包推上 GitHub。
