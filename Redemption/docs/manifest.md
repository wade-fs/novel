# Manifest — 知識的救贖

## Metadata

- title: 知識的救贖
- author: Wade
- cache_display_name: 知識的救贖聖經
- style: 第三人稱有限視角、沉穩觀察、重視歷史細節與文明邏輯

## Priority Order

### Priority 0 — Canon（最高權威，不可違反）
- docs/canon/novel_bible.md
- docs/canon/world.md
- docs/canon/characters.md
- docs/canon/timeline.md
- docs/canon/glossary.md
- docs/canon/master_outline.md
- docs/canon/chapter_skeleton_1800.md

### Priority 1 — Rules（AI 寫作規範）
- docs/rules/writing_style.md
- docs/rules/continuity.md
- docs/rules/naming.md
- docs/rules/chapter_template.md

### Priority 2 — Volume Plan（當前卷設定）
- docs/volumes/vol{XX}/volume_plan.md
- docs/volumes/vol{XX}/世界觀.md
- docs/volumes/vol{XX}/人物.md

### Priority 3 — Chapter Outline（當前卷章綱）
- docs/volumes/vol{XX}/chapter_outline.md

### Priority 4 — Previous Chapter（連貫性參考）
- docs/chapters/ch{NNNN}.md（前 1～3 章）

### Priority 5 — Lore（深度世界觀，按需載入）
- docs/lore/*.md

---

## Conflict Resolution

```
Canon > Rules > Volume > Outline > Chapter
```

衝突時以優先級高者為準。任何生成內容不得與 Canon 矛盾。

---

## Writing Workflow

1. **Load Canon** — 載入 docs/canon/* 建立世界觀基礎
2. **Load Rules** — 載入 docs/rules/* 確認寫作規範
3. **Load Volume** — 載入當前卷的 世界觀.md、人物.md
4. **Load Outline** — 載入當前卷的 chapter_outline.md
5. **Load Previous Chapters** — 載入前 1～3 章維持連貫
6. **Generate Chapter** — 依 chapter_template.md 結構生成

---

## Cache Strategy

快取（高頻不變）：
- docs/canon/*
- docs/rules/*

按需載入（每章不同）：
- docs/volumes/vol{XX}/*
- docs/chapters/ch{NNNN}.md

---

## File Naming Conventions

章節檔：`ch{NNNN}.md`（四位數，例：ch0001.md）
卷設定：`docs/volumes/vol{XX}/`（兩位數，例：vol01）
