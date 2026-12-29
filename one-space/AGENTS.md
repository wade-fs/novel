# 專案規範（AGENTS.md）

> 本檔只放「怎麼讀、怎麼改、去哪裡找」。**世界觀、系統機制與敘事規則一律以 [README.md](README.md)〈小說創作總綱〉為準**，不在此重複。

# 一、節省 Token 與讀檔原則

1. **禁止一次掃描或讀取所有章節與設定檔**（`chapters/`、`docs/`、`README.md`）。
2. 開始寫作或修改前，優先讀取**最新卷**的 `docs/arcs/<NN>/README.md`（總綱）與 `characters.md`（人物速查）；需要前情時再讀該卷或上一卷的 `summary.md`（有的話）。
3. 撰寫新章節時，原則上只讀：該卷 `README.md`、`chapters_outline.md` 中**該章段落**、人物速查與**上一章全文**；其餘設定檔按需查閱。
4. 每完成一章後，同步更新該卷 `summary.md`（3–5 句重點；沒有 `summary.md` 的卷，補在 `chapters_outline.md` 該章）與 `characters.md`（若有狀態變化），並建議開新對話或使用 `/compact`。
5. **不得未經使用者明確同意，呼叫任何付費 API（含 Gemini 等生圖服務）。** 生圖成本由使用者負擔；`images/prompts/` 的提示詞 JSON 僅供使用者自行處理。
6. **收線優先，暗線不得愈開愈多**：動筆前查 `MASTER_FORESHADOWING.md` 的收場表與兌現清單，順手收掉到期的項目；不隨手新開跨卷伏筆（每卷最多一條，且須註明回收卷）；小鉤子三到五章內收；收掉的在總表標「已收」。

# 二、單一事實來源（要查什麼，去哪裡）

| 主題 | 唯一來源 |
|---|---|
| 世界觀總綱、系統機制（陰陽本源、《太上玄奼真經》、獎勵、修復）、女主相遇與主動性、創作一致性憲章（R 系列）、全書進度 | [README.md](README.md) |
| 敘事規則與詞庫（依女主個性選詞、雙修去公式化、親密場景寫作） | [docs/arcs/writing_guide.md](docs/arcs/writing_guide.md) |
| 全書暗線與伏筆（S／A／B 級、功法線、延續線、修復度跨卷表、設施解鎖） | [docs/arcs/MASTER_FORESHADOWING.md](docs/arcs/MASTER_FORESHADOWING.md) |
| 人物個人檔案、人物總索引與矩陣 | [docs/characters/README.md](docs/characters/README.md) 及同目錄各檔 |
| 各世界設定與總覽 | [docs/worlds/README.md](docs/worlds/README.md) 及同目錄各檔 |
| 各卷總綱／逐章細綱／人物速查／劇情摘要 | `docs/arcs/<NN>/README.md`、`chapters_outline.md`、`characters.md`、`summary.md` |
| 專案中繼資料（卷數、章數） | [book.yaml](book.yaml) |

**維護規則**：新增檔案前先確認不與既有檔案重複；合併後**立即刪除來源檔**，不留備份、草案或「.bak」。

# 三、目錄結構

1. 正文章節放置於 `chapters/volume1/` ～ `chapters/volume18/`（第二部起續增）；檔名各卷獨立計數：`chap001.md` ～ `chapXXX.md`。人物番外（獨白、日誌、帳本等短篇，不入正傳）放 `chapters/extra/`，規則見該目錄 `README.md`。
2. 設定與分卷大綱收錄於 `docs/`；各卷資料夾 `docs/arcs/<NN>/` 的固定檔案為 `README.md`、`chapters_outline.md`、`characters.md`（`summary.md` 視需要）。
3. 插圖資源存放於 `images/`（`images/prompts/` 提示詞、`images/chapters/` 已生成插圖）。
4. 詳細說明見 [README.md](README.md) 第八章。
