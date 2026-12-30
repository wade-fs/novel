# 《未來考古學》專案目錄導航 (Manifest)
## 九卷制・667章・200萬字

本專案擁有龐大且複雜的世界觀設定。為了避免在寫作 200 萬字的正文時發生「設定吃掉故事」或「結構混亂」的問題，我們將核心文件分為**三個層次**，並以「篇」作為實際寫作的管理單位。

> **寫作前必讀的核心創作聖經 (Story Bibles)**（已歸類於 `docs/design/`，重要性高於卷綱）：
> 1. [`design/character_evolution.md`](design/character_evolution.md) — 人物關係演化圖與 POV 偏見矩陣（最重要）
> 2. [`design/civilization_chronology.md`](design/civilization_chronology.md) — 文明狀態日常年表
> 3. [`design/symbol_tracking.md`](design/symbol_tracking.md) — 象徵物與錯誤歷史(假文獻)追蹤表
> 4. [`design/character_souls.md`](design/character_souls.md) — 人物靈魂 + 蜘蛛網關係 + 考古學家團隊
> 5. [`design/dramatic_skeleton.md`](design/dramatic_skeleton.md) — 九卷骨架 + 有名字的反派 + 不可逆里程碑
> 6. [`design/core_symbol.md`](design/core_symbol.md) — 核心象徵（拍立得照片）跨九卷旅程

## 卷次總覽

| 卷 | 標題 | 時間線 | 章數 | 字數目標 | 節奏階段 |
|---|---|---|---|---|---|
| **卷一** | 黎明之前的微熱 | 2025–2029 | 70 章 | ~21 萬字 | 滯緩期 |
| **卷二** | 加速之始 | 2030–2033 | 75 章 | ~22.5 萬字 | 網狀並行・開始 |
| **卷三** | 替換之潮 | 2034–2038 | 80 章 | ~24 萬字 | 網狀並行・中期 |
| **卷四** | 雙重棄置 | 2038–2041 | 80 章 | ~24 萬字 | 網狀並行・高潮 |
| **卷五** | 流亡大地 | 2041–2045 | 85 章 | ~25.5 萬字 | 秩序重組 |
| **卷六** | 無人帝國 | 2045–2050 | 85 章 | ~25.5 萬字 | 壓縮與失控・開始 |
| **卷七** | 主體邊界 | 2050–2055 | 75 章 | ~22.5 萬字 | 壓縮與失控・高潮 |
| **卷八** | 文明分岔與新秩序 | 2055–2080 | 67 章 | ~20 萬字 | 餘燼期・前半 |
| **卷九** | 餘燼與回望 | 2100–2150 | 50 章 | ~15 萬字 | 餘燼期・終章 |
| **合計** | | 2025–2150 | **667 章** | **~200 萬字** | |

---

## 結構管理單位：篇（Arc）

每卷拆為 **5 篇**，每篇約 14～17 章，是實際的寫作執行單位。

```
全書結構：
9 卷 × 5 篇 = 45 篇
每篇 14-17 章 = 667 章
每章 3,000 字 = 200 萬字
```

**每篇標準節奏（14-17 章版）**：

| 章位 | 功能 |
|---|---|
| 1 | 銜接章（承接上一篇） |
| 2-3 | POV A（主視角） |
| 4 | 碎片頁（社會雜訊，無 POV） |
| 5-6 | POV B（第二視角） |
| 7 | Driver 事件（客觀推進） |
| 8-9 | POV C（感受衝擊） |
| 10 | Archive（2150 考古學家） |
| 11-12 | 人物深化（香菜原則） |
| 13 | 碎片頁（社會雜訊） |
| 14+ | Hook（本篇收束 + 下篇懸念） |

---

## 1. 核心設計層 (Design Layer)
**位置：`docs/design/`**

此處存放小說的核心骨架、人物生命力與象徵線索。

- **`character_evolution.md`**：人物關係演化圖與主觀 POV 偏見矩陣（最高指引）。
- **`civilization_chronology.md`**：文明狀態與背景數據逐年追蹤表。
- **`symbol_tracking.md`**：核心象徵物狀態追蹤與錯誤歷史（假文獻）範例庫。
- **`character_souls.md`**：人物靈魂、蜘蛛網關係表與人物核心設定。
- **`dramatic_skeleton.md`**：全書九卷大綱骨架與不可逆里程碑。
- **`core_symbol.md`**：核心象徵（拍立得照片）跨卷設計與呈現規範。
- **`revision_analysis.md`**：小說架構調整與修正分析報告。

---

## 2. 抽象層 (Abstract Layer)
**位置：`docs/abstract-layer/`**

這是歷史的「底層代碼」，只在幕後推動世界運轉，不可讓角色在正文直接說教。

- **`creative-outline.md`**：200 萬字大綱與結構指引。
- **`chronicle/`**：按歷史動力（AI、氣候、經濟、生技）分類的網狀歷史資料庫。

---

## 3. 實體層 (Physical Layer)
**位置：`docs/physical-layer/`**

這是寫作時的「物理限制感」與直接指引。

- **`writing_warnings.md`**：寫作指引與警惕備忘錄（已整合風格、連續性、模板規範）。**每次動筆前必讀**。
- **`appendices/`**：人物卡片、組織圖譜與專有名詞。

---

## 4. 章節安排層 (Volume Layer)
**位置：`docs/volumes/`**

這是實際寫作的導航藍圖，分為兩大層次：
- **卷大綱 (`vol1.md` ~ `vol9.md`)**：卷次基本方針與篇章概述。
- **篇章細節 (`vol1_arcs.md` ~ `vol9_arcs.md`)**：逐章寫作與導航的直接依據。

---

## 章節檔案命名規則

所有章節檔案位於 `chapter/` 目錄下，並依卷數建立子資料夾，命名格式為：

```text
chapter/{卷數%02d}/{全書遞增章號%03d}.md
```

| 卷 | 章號範圍 | 檔名範例 |
|---|---|---|
| 卷一（70 章）| 全書第 1-70 章 | `chapter/01/001.md` ~ `070.md` |
| 卷二（75 章）| 全書第 71-145 章 | `chapter/02/071.md` ~ `145.md` |
| 卷三（80 章）| 全書第 146-225 章 | `chapter/03/146.md` ~ `225.md` |
| 卷四（80 章）| 全書第 226-305 章 | `chapter/04/226.md` ~ `305.md` |
| 卷五（85 章）| 全書第 306-390 章 | `chapter/05/306.md` ~ `390.md` |
| 卷六（85 章）| 全書第 391-475 章 | `chapter/06/391.md` ~ `475.md` |
| 卷七（75 章）| 全書第 476-550 章 | `chapter/07/476.md` ~ `550.md` |
| 卷八（67 章）| 全書第 551-617 章 | `chapter/08/551.md` ~ `617.md` |
| 卷九（50 章）| 全書第 618-667 章 | `chapter/09/618.md` ~ `667.md` |

碎片頁命名：`chapter/{卷數%02d}/fragment_{序號%02d}.md`（例：`chapter/01/fragment_01.md`）

---

## 世界觀背景研究與素材

- **`scenarios/`**：四大情境推演設定檔案（Scenario Alpha、Beta、Delta、Omega）。
- **`future_signals/`**：未來世界之信號與素材收集。

---

## 設計核心文件快查

| 文件 | 功能 | 何時閱讀 |
|---|---|---|
| [`design/character_evolution.md`](design/character_evolution.md) | 追蹤人物關係變化、確保 POV 具備主觀偏見 | **寫人物互動時必讀** |
| [`design/civilization_chronology.md`](design/civilization_chronology.md) | 確保當前年份的背景設定（AI 普及、電價、壽命）不漂移 | **寫作新場景前必讀** |
| [`design/symbol_tracking.md`](design/symbol_tracking.md) | 確認象徵物的物理狀態；插入錯誤歷史假文獻 | **設計伏筆與諷刺點時** |
| [`design/character_souls.md`](design/character_souls.md) | 人物靈魂、蜘蛛網關係表、友情弧線、考古學家團隊 | 隨時查閱 |
| [`design/dramatic_skeleton.md`](design/dramatic_skeleton.md) | 九卷骨架、有名字的反派+哲學、不可逆里程碑 | **設計新篇/卷時** |
| [`physical-layer/writing_warnings.md`](physical-layer/writing_warnings.md) | 寫作指引與警惕備忘（隱藏 Driver、打破公式） | **每次動筆前** |
