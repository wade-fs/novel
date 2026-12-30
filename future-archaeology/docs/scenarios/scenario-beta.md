---
id: Scenario-Beta
type: scenario
title: "生物重構"
depends_on: [H-027, H-055]
driver: Driver-Biotech
status: active
last_updated: 2026-07-05
identity_layer: individual
---

# Scenario Beta：生物重構

## 說明

本情境是六條主線中，第一個明確標記為 `identity_layer: individual` 的 scenario——它挑戰的不是「人類作為物種是否特殊」，而是「我這個主體的邊界在哪裡」。依 Axiom-006，這一層危機沒有歷史先例可借用解法，因此本 scenario 的節點時間軸雖然可以具體到年份（生物技術的進展本身是可追蹤的），但每個節點背後隱含的哲學問題，遠比 Scenario-Alpha 或 Scenario-Delta 更難收斂成一個明確的「結果」。

## 節點時間軸

```
2029  AI輔助設計的藥物首次進入大規模臨床試驗
        └─ 對應 Driver-AI 耦合關係（AI作為meta-technology加速本Driver）
↓
2033  實驗室培養器官移植成為常規醫療選項（非僅實驗性）
        └─ 對應 H-027 早期階段
↓
2036  首個單基因遺傳疾病的客製化基因治療取得主流臨床核准
        └─ 對應 H-055
↓
2040  H-027 若成立，此年可能是某類器官移植以培養器官為主要來源的時間點
↓
2047  首個「身體主要部分已被替換」的法律人格案例——法院被迫正面回應：
      當一個人的器官、部分神經組織甚至肢體都已替換，法律上的「本人」認定依據是什麼？
        └─ 直接對應 Axiom-006 個體層身份問題，且無歷史先例可循（不同於 Scenario-Alpha/Delta 在物種層問題上仍能借用「邊界收縮」的舊解法）
```

## 對應 Chronicle 條目

- chronicle/2029-04-biotech.md
- chronicle/2033-07-biotech.md
- chronicle/2047-02-biotech.md

## 對應 Narrative

- narratives/2047-organ-recipient-identity.md

## 與其他 Scenario 的關係

- **Scenario-Alpha（AI加速）**：本scenario的2029節點直接依賴AI能力擴張，若H-001大幅下修，本scenario的早期節點時間軸需同步檢視。
- **Scenario-Delta / Scenario-Omega**：目前無直接依賴關係，但物種層與個體層危機理論上可能疊加——例如：若氣候遷移（Delta）導致醫療資源分配壓力增加，是否會讓「客製化基因治療」（本scenario）的可及性進一步不均？此為尚待建立的跨scenario hypothesis。

## 開放問題

- 2047節點是本研究所目前唯一明確處於「無解法可循」狀態的節點——是否應該保持這種不確定性，還是嘗試在narrative層給出一個（非結論性的）文學回應？目前narrative層的處理方式是呈現問題本身，不給答案，符合Axiom-005的精神。
