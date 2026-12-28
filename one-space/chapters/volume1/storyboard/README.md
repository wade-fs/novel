# 第一卷漫畫分鏡 — 給 agy 的處理規則

只讀本檔與 `prompts/chapNNN.jsonl`。**不要讀小說原文、不要讀 `chapNNN.yaml`、不要改任何檔案**（省 token）。

## 指令範例（人類用）
    agy -p "讀 chapters/volume1/storyboard/README.md，照規則生成第 1 章"

## 規則
1. 只處理指定章節的 `prompts/chapNNN.jsonl`，一行一格，依序進行。
2. 每行欄位：`id`、`aspect_ratio`（16:9 或 3:4）、`prompt`（英文，已含畫風與角色外貌）、`out`（輸出路徑，相對於專案根目錄）。
3. 用 `prompt` 原文生圖，不要改寫、不要翻譯、不要加字。圖片內**不得出現任何文字、對話框、字幕**，對白由後製疊加。
4. 依 `aspect_ratio` 出圖，存到 `out` 指定路徑（目錄不存在就建立）。
5. 可續跑：`out` 檔案已存在就跳過，不重生。
6. 角色一致性：第一次執行前，先在 `images/comic/vol01/refs/` 為顧淵、靈素、柳清虛各生成一張全身定裝參考圖（用 `characters_en.yaml` 的 characters 片段），之後每格若該格 prompt 含這些角色就附上參考圖。refs 已存在就直接用。
7. 遇到內容被拒絕的格，記到 `images/comic/vol01/chapNNN/_failed.txt`（一行一個 id）後繼續，不要中斷。
8. 全部完成後只回報：成功幾格、失敗哪些 id。

## 人類端流程（不花模型 token）
    cd chapters/volume1/storyboard
    python3 -I build_prompts.py chap001        # 重新由 chapNNN.yaml 產生 prompts/chap001.jsonl
    python3 -I build_prompts.py --all          # 全部章節（prompt 欄為空的格會被跳過並提示）

## 疊字與 PDF（人類端，圖片生成後）
    python3 -I compose.py chap001              # 疊字到 images/comic/vol01/chap001/lettered/，並產生 images/comic/vol01/chap001.pdf
    python3 -I compose.py chap001 --no-pdf     # 只疊字
缺圖的格會以灰底標示 id，PDF 仍可產生，方便看漏了哪些。對白、旁白一律由 `chapNNN.yaml` 的 dialogue 疊上去，改字不必重生圖。
