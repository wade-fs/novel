# 《萬界風月樓》Gemini 省 Token 生圖與構圖指南

> **檔案定位**：配合根目錄既有規範 [GEMINI-for-image.md](../GEMINI-for-image.md)、寫作省流規則 [AGENTS.md](../AGENTS.md) 與人物設定總表 [docs/characters/README.md](../docs/characters/README.md)，整理 **Gemini 圖像生成省 Token 基礎設定**、**全書統一視覺／人物錨點**，以及 **四大場景類型的通用構圖公式**，供手動生圖與批次 Python 腳本共用。

---

## 一、Gemini 生圖省 Token 基礎設定（API 與工作流實戰）

在用 Gemini 生成插圖（如 `gemini-3.1-flash-image` / `gemini-3.1-flash-image-preview`）時，Token 消耗主要來自四個環節：**輸出圖片解析度**、**附加文字／思考輸出**、**多輪對話歷史重複計費**、以及**參考圖與冗長重複 Prompt**。以下為核心基礎設定建議：

### 1. API 請求核心參數定錨

| 設定項目 | 省 Token 建議值 | 實測消耗與說明 |
| :--- | :--- | :--- |
| **預設模型 (`model`)** | `gemini-3.1-flash-image` *(或 `-preview`)* | 日常章節插圖全面使用 Flash 圖像模型；避免每張都呼叫高單價的 `gemini-3-pro-image`（Pro 僅建議保留給書封或少數 2K 精修大圖，對應 [GEMINI-for-image.md](../GEMINI-for-image.md)）。 |
| **輸出解析度 (`image_size`)** | 試圖草稿 `"512px"` *(或 `"512"`)*<br>正式插圖鎖定 **`"1K"`** | 依據 `gemini-3.1-flash-image-preview` 規格，輸出圖片會換算為等價 Output Tokens：**`512p` = 747 tokens**、**`1K` = 1,120 tokens**、**`2K` = 1,680 tokens**、**`4K` = 2,520 tokens**（部分其他機型 4K 甚至更高；`"512px"` 在不同 SDK／preview 路由下亦可能寫作 `"512"`）。日常成圖鎖定 `"1K"`（1,120 tokens/張），需要反覆抽卡試構圖時可先用低解析度試出滿意構圖，**嚴禁常態開啟 `2K` / `4K`**。 |
| **回傳模態 (`response_modalities`)** | **`["IMAGE"]`** | 批次腳本只存圖檔時，不要使用 `["TEXT", "IMAGE"]`。單設 `["IMAGE"]` 可省略模型多寫一段圖片描述的輸出 Token，也避免部分實作中文字與圖像混排引發非預期解析度或額外耗能。 |
| **畫面比例 (`aspect_ratio`)** | `"16:9"` 或 `"3:4"` | 直接寫進 `image_config` 參數內，**嚴禁**將 `--ar 16:9`、`--v`、`--style` 等 Midjourney 指令塞入給 Gemini 的文字 Prompt 中。批次統一構圖可依 [GEMINI-for-image.md](../GEMINI-for-image.md) 全部鎖定 `16:9`。 |
| **思考輸出 (`include_thoughts`)** | 預設關閉（勿主動開啟文字思考回傳） | 思考（Thinking）Token 按輸出費率計費；除非遇到複雜多人物遮擋或空間透視糾錯，否則批次腳本不必開啟 `include_thoughts=True` 輸出長段推理文字。 |

### 2. 四大省 Token 工作流習慣（比單純縮短 Prompt 更有效）

1. **禁止多輪連續對話生圖，一律改用「單輪無狀態呼叫」**
   - 在對話框（Chat 模式）裡第 1 輪生圖、第 2 輪繼續生第 2 張圖時，前面已生成的圖片與對話歷史都會被留在 Context 中，在之後**每一輪都被重複當作 Input Tokens 計費**，越畫越貴。
   - 依 [GEMINI-for-image.md](../GEMINI-for-image.md) 鐵律：超過 2 張圖時，務必使用獨立單輪的 Python 腳本 (`client.models.generate_content`) 批次執行；若在網頁版手動生圖，每產生 1～2 張就應開新對話。
2. **大量整卷出圖直接走 Gemini Batch API（現省 50%）**
   - 若一卷一次整理數十至上百張圖、不需要幾秒內即時看到畫面，可改用 `client.batches.create(...)`（Inline 請求或 JSONL 檔，目標 24 小時內完成）。**輸入 Token 與圖片輸出 Token 皆為標準定價的 50%**。
3. **「基礎設定外掛 + 增量 Prompt」抽離重複詞綴**
   - 在 Python 批次腳本中，把**固定畫風前／後綴**與**常見主角外觀錨點**放進 `system_instruction` 或由腳本自動拼接模板；每張圖傳入的專屬段落 Prompt 就能輕鬆壓在 **40～60 英文單字**（符合 [GEMINI-for-image.md](../GEMINI-for-image.md) ≤60 詞規範）。
   - **正面描述取代否定堆砌**：Gemini 官方明確建議使用正面描述（例如寫 `empty desolate courtyard`，不要寫 `no pedestrians, no modern buildings, no text, no watermark`），可減少無效負面詞耗費。
4. **參考圖（Reference Images）按需傳入與縮圖節流**
   - Gemini 圖像模型雖支援傳入多張參考圖（官方建議單次至多 14 張、角色一致性核心約 4～5 張），但**每一張輸入圖片都會吃掉 Input Tokens**（雙邊 $\le 384\text{px}$ 固定約 **258 tokens**；大圖則切為 $768\times768$ 圖塊，**每個圖塊 258 tokens**）。
   - **省流作法**：遠景／建築／純情境圖**不要傳參考圖**；唯有需要嚴格鎖定角色臉型時，才附掛 **1 張**預先縮小裁切好的角色半身定裝圖，並視情況調整 `media_resolution`（`low` / `medium`）。

### 3. 最小省 Token 批次生圖 Python 範本（`google-genai` SDK）

> 執行前請確認已安裝 `pip install google-genai` 並設定環境變數 `GEMINI_API_KEY`；**提示詞差異部分**可從各章附錄讀取後精簡拼接（正式大批次建議改用 `client.batches.create` 享 5 折費率）。

```python
from google import genai
from google.genai import types

client = genai.Client()

BASE_STYLE_SYS = (
    "You are an illustrator for a Chinese Xianxia novel. "
    "Render in refined semi-realistic Eastern Xianxia fantasy digital painting, "
    "intricate Hanfu drapery, volumetric cinematic lighting, high detail, clean borderless art."
)

def generate_scene(prompt_body: str, out_path: str, aspect_ratio: str = "16:9", size: str = "1K"):
    response = client.models.generate_content(
        model="gemini-3.1-flash-image",  # 實測預覽環境亦可能為 gemini-3.1-flash-image-preview
        contents=prompt_body,            # 建議壓縮於 40~60 英文單字內
        config=types.GenerateContentConfig(
            system_instruction=BASE_STYLE_SYS,
            response_modalities=["IMAGE"],  # 僅輸出圖片，省去冗餘文字輸出 Token
            image_config=types.ImageConfig(
                aspect_ratio=aspect_ratio,  # "16:9" 或 "3:4"
                image_size=size,            # 正式圖鎖定 "1K" (1,120 tokens)；試草圖可用 "512px"
            ),
        ),
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data:
            with open(out_path, "wb") as f:
                f.write(part.inline_data.data)
            return out_path
    raise RuntimeError("No image returned in response.")
```

---

## 二、正文抽離與 Prompt JSON 雙軌銜接原則

為避免章節正文混入大量生圖指令導致後續讀檔浪費 Token，全書已改採**「正文與 Prompt 抽離」**架構：小說 `.md` 維持純閱讀正文，生圖設定統一存於 `images/prompts/volXX.json`（第一卷已完成抽離至 [vol01.json](../images/prompts/vol01.json)），並由統一腳本 [generate_images.py](../scripts/generate_images.py) 讀取執行：

| 模式 | 字數與格式 | 適用情境 | 與 `GEMINI-for-image.md` 關係 |
| :--- | :--- | :--- | :--- |
| **腳本省流模式** *(預設)* | 由 [generate_images.py](../scripts/generate_images.py) 透過 `system_instruction` 承載統一畫風（與可選 `--include-char-anchors`），單筆只傳核心場景描述 | 呼叫 Gemini API（`--mode sync` 或 5 折 `--mode batch-submit`）大批次生圖，預設 `1K`、`response_modalities=["IMAGE"]`、自動跳過已存在圖檔。 | 抽離重複畫風尾綴，對齊 `1K` 與批次腳本鐵律；後續卷二～卷十建議將單筆再壓至 `≤ 60` 英文詞。 |
| **完整獨立模式** | 傳入 `--no-system-instruction` 參數自動拼回 `default_style`（卷一約 80～107 詞） | 需把組裝好的完整 Prompt 複製到 Flux、Midjourney 或網頁版單次測試時使用。 | 保留完整細節供跨平台相容。 |

> **AI 協作省 Token 提醒**：依據 [AGENTS.md](../AGENTS.md)，請 AI 整理後續各卷 `volXX.json` 或撰寫生圖腳本時，**一次只讀取根目錄速查表／目標單章或單一角色檔**，嚴禁一次掃描整個 `chapters/` 或 `docs/` 目錄，且不再將附錄寫入正文 `.md`。

---

## 三、全書統一視覺基調與諸界色溫表

### 1. 全書畫風尾綴（二選一）
- **標準複製版尾綴**（跨工具萬用）：
  `Chinese Xianxia fantasy illustration, refined semi-realistic painterly style, intricate Hanfu drapery, volumetric lighting, high detail, 8k`
- **Gemini API 省流版尾綴**（`system_instruction` 已載入畫風時可完全省略，或僅補 6 詞）：
  `Eastern Xianxia fantasy painting, volumetric lighting`

### 2. 界域色溫與建築／時代鐵律（防止串台）

| 界域／場景 | 核心視覺元素與材質 | 光影與色溫錨點 | 絕對禁區（防 AI 畫歪） |
| :--- | :--- | :--- | :--- |
| **萬界風月樓** *(前期 0～100/10000)* | 九層裂紋黑玉古樓、白玉主殿、太陰玄玉乾坤道台、九扇百丈青銅界門與漆黑道鏈 | 冷冽銀白星輝、孤寂混沌霧氣、局部暖金經文光 | 不可畫成完好無缺的金碧輝煌天宮（早期必須有歲月裂痕與荒涼感） |
| **萬界風月樓** *(中後期 100～1132/10000)* | 修復光滑的玄玉白石殿柱、萬法演武殿、茶亭、星軌萬象觀覽台、萬靈共鳴苑、太古夾層幾何紋 | 隨修復度漸暖的琥珀燈火與溫潤仙霧、一盞「此燈常溫」暖白星燈 | 卷十不得提前畫出未解鎖的新建華麗大殿 |
| **01 青玄界** | 青雲觀懸崖古觀、松石牌坊、長安青磚巷陌、西郊清心閣白菊庭院 | 清幽翠微山嵐、秋日薄霧暖陽、道觀古樸青灰 | 避免現代都市或西式尖塔 |
| **02 滄瀾界** | 江南越溪水閣、姑蘇水澤煙雨、太湖劍影、天劍山雪峰、大乾紫金皇宮 | 水墨煙雨靛青、清冷劍光銀白、皇朝紫金威嚴 | 避免仙俠漂浮島過度誇張（偏高武古典皇朝美學） |
| **05 九曜神域** | 廣寒太陰白玉月宮、星河垂落、太微玉京神闕、熒惑神殿青銅戰旗 | 太陰冷月銀輝 vs 熒惑赤金神火交映 | 避免低階凡俗草屋質感 |
| **文瀾界** *(卷五)* | 大胤末年江左書堂、四千卷線裝古籍、金石拓本齋室、秋雨渡口烏篷船、冬夜暖爐青瓷茶盞 | 寫實古裝歷史片質感、燈下墨香暖黃、江南煙雨灰青 | **嚴禁任何修仙靈光、法陣光圈、漂浮飛劍、金光特效** |
| **艾瑟蘭** *(卷七)* | 精靈銀葉古林月露亭榭、達拉然水藍奧術法陣與書塔、北境石砌獅鷲堡壘、沙漠星辰王庭露台 | 魔法銀綠螢光、冰藍奧術微粒、壁爐暖橘火焰 | 切換為古典奇幻繪畫質感（`high fantasy medieval / arcane illustration`），改換精靈／法袍／板甲服飾，不用漢服 |
| **諾瓦星** *(卷八)* | 晨弧城冷灰霓虹高樓雨夜、屋頂黑土玻璃溫室與紅熟番茄、分散式銀藍全息星網 | 賽博冷藍雨夜霓虹 vs 溫室泥土暖陽金光 | 改換近未來科幻寫實（`clean sci-fi concept illustration`），**靈素不可登場搶戲，零嚴禁畫成實體肉身** |
| **06 幽羅界** *(卷九)* | 西山冷梅青石幽居小院、城南染坊掛布深巷、古樸內斂世家門庭 | 低調沉鬱冷青與夜巷暖燈、寫實市井張力 | **嚴守無張揚修真光污染、無萬界樓跨界空間門直接落入人物場面** |

---

## 四、核心人物英文視覺錨點（Character Visual Anchors）

> 使用原則：**精簡版只需擷取「髮飾＋主衣色＋標誌道具」約 10～15 英文詞**，切勿每次把整段設定全貼上去；服裝與傷勢必須順應章節實際劇情微調。其餘界域角色的詳細外觀若需生成對應卷數附錄，先單獨查閱 [docs/characters/README.md](../docs/characters/README.md) 指向之個人設定檔再補齊。

### 1. 萬界樓中樞（貫穿多卷）
- **顧淵 (Gu Yuan)**
  - *精簡錨點*：`Gu Yuan, handsome Chinese Xianxia young scholar-cultivator, black hair in plain wooden hairpin, flowing moon-white Hanfu, calm starry eyes`
  - *狀態變體*：若行樓主威儀可換 `obsidian black-gold Hanfu`；唯有啟動「破妄真視」時加 `faint golden runes in eyes`；卷五文瀾界可呈現素淨儒衫微霜與左臂／肩背隱約舊痕。
- **靈素 (Ling Su)**
  - *精簡錨點*：`Ling Su, translucent snow-fair Xianxia spirit maiden, waist-length black hair, flowing aqua-white feather-silk dress, faint starry glow`
  - *狀態變體*：卷八～十可強調眼神漸趨溫潤生動，卷十身畔伴有一盞柔和常明暖星燈（`holding a soft warm-white star lantern`）。

### 2. 青玄界重點角色（卷一已驗證一致）
- **柳清虛 (Liu Qingxu)**：`Liu Qingxu, cold-elegant Xianxia beauty, black hair in green-jade hairpin, moon-white cloud-patterned Daoist Hanfu, emerald-blue lotus sword Qiushui`（重傷時改 `tattered robes, bloodied wrist`；居室溫存時換 `lake-blue sheer silk gown`）
- **沈玄清 (Shen Xuanqing)**：`Shen Xuanqing, regal mature Xianxia immortal beauty, flowing black hair, moon-white Taiji cloud-patterned wide-sleeved Daoist robes, barefoot on white jade`（初遇重傷時可帶 `faint dark purple frost miasma`）
- **慕容玥 (Murong Yue)**：`Murong Yue, alluring noble merchant beauty, elaborate bun with golden-jade swaying hairpins, dark-crimson and deep-purple gold-embroidered silk gown, holding white-jade gold abacus`（觸發殘月古玉時改持 `glowing crescent moon ancient jade`）
- **貂蟬 (Diao Chan)**：`Diao Chan, serene classical Chinese young woman, unadorned pure white Hanfu robes, plain wooden hairpin, carrying bamboo basket of white autumn chrysanthemums`

### 3. 後續各卷核心女主識別錨點（摘要版，生成該卷前對照專檔微調）
- **洛寒衣 (Luo Hanyi, 卷二/滄瀾)**：清冷白衣女劍仙，雪膚冷眸，佩銀冷斷星古劍；動情卸防換淡藍羅裙，雪峰相依。
- **姬明月 (Ji Mingyue, 卷二/滄瀾)**：高冷監國女帝，紫霄金紋帝袍、金冠玉簪，鳳眸威儀；私下卸冠時黑髮散落。
- **西施 (Xi Shi, 卷二番外/卷六)**：越溪清麗江南女子，淡青／水白素雅襦裙，藏水月軟劍、捧心纖柔卻目光澄靜。
- **羲凰 (Xi Huang, 卷四/九曜)**：清聖太陰神女，銀白月華神袍，周身清冷太陰月輪與星輝。
- **赫拉迪雅 (Heladia, 卷四/九曜)**：豪爽英武戰伐女武神，**標誌飛揚赤髮**、赤金神甲與戰神重戟。
- **文瀾五才女 (卷五)**：嚴守宋／亂世寫實儒雅古裝，無任何神光：蔡琰（素雅布裙＋焦尾素琴）、李清照（清麗宋制襦裙＋金石拓本卷）、薛濤（端麗溫婉女冠／文士裙＋十二色小詩箋匣）、上官婉兒（幹練宮廷女官服＋烏木梅印密卷）、魚玄機（不羈道袍／行旅披風＋詩稿酒壺）。
- **艾瑟蘭三女＋克麗奧佩脫拉 (卷七)**：艾琳諾（**精靈尖耳**＋銀綠月露祭司紗裙）、塞拉菲娜（銀藍奧術法袍＋冰霜法杖與暗赤魔法陣微光）、菲奧娜（銀白獅鷲聖殿騎士甲＋長劍）、克麗奧佩脫拉七世（沙漠古王朝金飾亞麻禮服、王冠或星夜卸冠長髮）。
- **諾瓦星三女 (卷八)**：雷婭（冷白瓷肌高級仿生人，可見銀灰機械關節紋理與**左臂微有差異的副廠補丁**）、薇薇安（暖象牙膚色溫柔白大褂醫師，置身栽滿紅番茄與迷迭香的玻璃溫室）、零（**嚴禁畫成實質肉身**！一律以半透明銀藍光點構成的分散式星網輪廓或三道細小光影投影表現）。
- **幽羅界雙女主 (卷九)**：閻玄霜（素雅冷清世家閨秀常服，西山冷梅石階）、夜千羅（深色幹練民間市井布衣，城南染坊長布與燈籠暗影）。

---

## 五、四大場景類型構圖指南（Composition Playbook）

撰寫每段 Prompt 時，建議固定套用「**鏡頭景別 → 前景比例尺 → 中景主體動作 → 背景世界地標 → 光影色溫與情緒**」五步結構：

### 1. 場景與異界初臨（`場景` ｜ 建議 `16:9`）
- **鏡頭語言**：`Wide establishing shot`、`Panoramic aerial view`、`Low-angle wide shot`。
- **構圖關鍵**：
  - **前景留人作比例尺**：將顧淵或女主以背影／側身置於畫面左下或右下三分之一交點（佔畫面約 15%～25%），用來反襯萬界樓巨門、崇山雲海、大乾皇城、賽博雨夜都市的龐大尺度。
  - **景深引導線**：利用長階、溪流、迴廊、斷崖視線或街道燈火，自然把觀眾視線導向遠處焦點。

### 2. 建築奇觀與權限演化（`建築` ｜ 建議 `16:9`）
- **鏡頭語言**：`Symmetrical low-angle architectural view`、`Grand interior one-point perspective`。
- **構圖關鍵**：
  - 善用對稱軸線表現萬界樓黑玉柱、青銅界門、廣寒月宮或達拉然法陣塔的莊嚴感。
  - 必須寫清「**修復狀態細節**」：裂痕、青苔、鎖鏈代表低修復度；流光銘文、無瑕白玉、懸浮星軌與暖燈代表高修復度，避免全十卷畫出同一棟建築。

### 3. 人物立繪、情感張力與對峙（`人物` ｜ 單人特寫 `3:4` ／ 雙人對峙 `16:9`）
- **鏡頭語言**：`Vertical medium close-up`（`3:4`）、`Over-the-shoulder two-shot`、`Dramatic side-lit portrait`。
- **構圖關鍵**：
  - **單人情感瞬間用 `3:4`**：配合 `shallow depth of field` 虛化背景，將焦點鎖定在**眼神與手中關鍵道具**（如碎裂玉符、秋水劍、竹籃白菊、機械副廠補丁、一盞暖燈）。
  - **冷暖雙色對比講故事**：兩人立場試探或初次交鋒時，讓一方受冷月光／青藍霓虹照明，另一方置於暖茶燈／金霞餘暉中，不用文字旁白即可看出關係張力。

### 4. 雙修與親密意境場景（`雙修情節` ｜ 多用 `3:4` 意境構圖，含天地異象用 `16:9`）

為兼顧古典風月意境並**百分之百通過主流 AI 繪圖引擎（Gemini / Flux / Midjourney）安全審核**，所有親密與雙修畫面必須遵守以下「四字美學法則」與用詞紅線：

1. **年齡與安全鐵律**：一律明確呈現優雅成年人形象（`graceful adult lovers`）；**嚴禁出現** `nude`, `naked`, `breasts`, `nipples`, `genitals`, `explicit`, `nsfw`, `erotic`, `sex`, `intercourse`, `underage`, `teen`, `minor` 等高風險詞彙。
2. **「遮、透、光、韻」古典視覺替代寫法**：
   - **遮（層次掩映）**：利用半透明紗帳（`behind translucent sheer silk curtains`）、溫泉靈霧（`rising fragrant mist`）、屏風梅影遮擋直白身形，保留東方含蓄留白。
   - **透（衣襟與光影）**：用 `loosened flowing silk outer robes slipping gently off porcelain shoulder`（微鬆絲綢外袍輕垂滑落瓷白肩頭）與暖燭剪影替代暴露描寫。
   - **光（陰陽本源具象化）**：以能量流展現雙修核心——`swirling ribbons of warm golden pure-yang light intertwining with cool cyan water mist`（暖金純陽流光與清澈水藍靈霧交纏環繞），依各女主屬性替換色調（如沈玄清用寒玉淡藍與星輝、慕容玥用紫金瑞靄、洛寒衣用雪蓮清輝、赫拉迪雅用不焚赤金星火）。
   - **韻（肢體末梢與微表情）**：聚焦「深情相擁（`tender embrace`）」、「指尖緊扣（`interlocked fingers`）」、「雙眸微闔與微顫長睫（`closed eyes with trembling eyelashes`）」、「雙頰淡淡紅暈（`soft crimson blush`）」與「紛飛花瓣（`drifting spiritual lotus petals`）」。
3. **界域特例嚴防破戒**：
   - **文瀾界（卷五）**：**無任何金色靈光或花瓣仙氣**，純以「月下撫琴相依」、「春雨燈下並肩靠坐」、「冬夜暖爐相擁」表現凡俗歲月柔情。
   - **零（卷八／卷十）**：嚴禁生成肉體接觸畫面！改用「漫天銀藍星光數據流與一縷暖金意識光帶在沉睡城市夜空或識海星穹中溫柔相擁」表現無形共鳴。

---

## 六、結構化 Prompt JSON 格式與批次腳本指令

全書各卷 Prompt 統一收錄於 `images/prompts/volXX.json`（如 [vol01.json](../images/prompts/vol01.json)），每個章節大段落（`###`）對應一筆條目：

```json
{
  "volume": 1,
  "volume_name": "第一卷 仙門歸來・青玄風雲",
  "default_style": "Chinese Xianxia fantasy illustration, refined semi-realistic painterly style, intricate Hanfu drapery, volumetric lighting, high detail, 8k",
  "count": 107,
  "items": [
    {
      "id": "01-001-01",
      "chapter": 1,
      "chapter_file": "chap001.md",
      "chapter_title": "第一章　宿慧登樓，仙子入凡塵",
      "section_index": 1,
      "section_heading": "一、寂滅古樓，宿慧初醒",
      "category": "建築／人物",
      "aspect_ratio": "16:9",
      "characters": ["顧淵", "靈素"],
      "zh_summary": "1～2 句繁體中文說明構圖、人物神態、光影與劇情時刻。",
      "prompt": "純英文核心場景描述（後續卷數建議壓在 60 詞內；預設不重複畫風尾綴，由腳本注入 system_instruction）"
    }
  ]
}
```

### 常用執行指令（[scripts/generate_images.py](../scripts/generate_images.py)）

```bash
# 1. 事前乾跑檢查張數、字數與估算 Token（完全免費）
python3 scripts/generate_images.py --vol 1 --dry-run

# 2. 先用 512px 草圖測試第 1 章前 2 張（747 tokens/張，即時單輪）
python3 scripts/generate_images.py --vol 1 --chap 1 --limit 2 --size 512px --mode sync

# 3. 正式 1K 整卷走 Batch API 送件（5 折計費；可加 --wait 等待完成）
python3 scripts/generate_images.py --vol 1 --mode batch-submit --size 1K --yes

# 4. 稍後取回最新一筆 Batch 結果並自動依 MIME 副檔名存到 images/chapters/vol01/
python3 scripts/generate_images.py --mode batch-fetch
```

---

## 七、快速檢查清單（生圖與整理 JSON 前必看）

1. **正文與 Prompt 分離**：整理新卷 Prompt 時直接寫入 `images/prompts/volXX.json`，不污染 `chapters/` 小說正文；寫作 AI 讀檔嚴守 [AGENTS.md](../AGENTS.md) 一次一章原則。
2. **先 Dry-Run 再花錢**：執行生圖前先跑 `--dry-run` 確認張數、比例與 Token 預算；草圖抽卡用 `512px`（747 tokens），定稿鎖定 `1K`（1,120 tokens）＋ `response_modalities=["IMAGE"]`；整卷優先走 `--mode batch-submit` 省 50%。
3. **斷點續傳不重畫**：腳本預設會略過 `images/chapters/volXX/` 已存在之同 ID 圖檔，只有明確想重抽時才加 `--overwrite`。
4. **界域與雙修檢查**：文瀾／幽羅不帶修仙光污染，零不帶肉身，雙修必無高風險違禁詞、必以「遮、透、光、韻」呈現。
