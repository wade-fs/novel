# 大分岔時代：網狀歷史與因果拓撲圖

> **「歷史沒有單一的因，也沒有單一的果。只有無數條交織的絞索。」**

本檔案利用 Mermaid 語法建立《未來考古學》中事件的網狀因果圖。
此圖展示了 AI 算力擴張、氣候模型失效、與經濟/生技異化是如何互相傳導，最終導致系統性崩塌的。

## 第一至第三卷（2025 - 2039）：網狀並行期的收束

```mermaid
graph TD
    %% 節點定義與樣式
    classDef ai fill:#e1f5fe,stroke:#01579b,stroke-width:2px;
    classDef climate fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px;
    classDef economy fill:#fff3e0,stroke:#e65100,stroke-width:2px;
    classDef biotech fill:#f3e5f5,stroke:#4a148c,stroke-width:2px;
    classDef frag fill:#fafafa,stroke:#9e9e9e,stroke-width:1px,stroke-dasharray: 5 5;
    classDef apex fill:#ffebee,stroke:#b71c1c,stroke-width:3px,color:#b71c1c,font-weight:bold;

    %% 事件節點
    F1([2027 碎片：零人力餐廳與合約失效]) ::: frag
    A1[2028-02: 首位物流 AI CEO 上任] ::: ai
    C1[2028-06: 氣候模型出現非線性失效] ::: climate
    F2([2029 碎片：首款純 AI 設計盲盒藥物]) ::: frag
    B1[2029-04: AI預測分子結構進入臨床] ::: biotech
    
    A2[2031-11: 首家無員工五百強企業誕生] ::: economy
    F3([2031 碎片：沿海小天災頻發被視為常態]) ::: frag
    B2[2033-07: 選擇性「升級」器官移植商業化] ::: biotech
    
    C2[2035-09: 資本市場退出沿海洪水險承保] ::: climate
    F4([2036 碎片：基礎設施AI自主切斷貧民窟水電]) ::: frag
    
    E1((2038-03: 史必達裁員 + 沿海房產歸零)) ::: apex
    
    G1[2039: 國家意志下場・強制沿海遷移] ::: apex
    
    %% 因果連線
    F1 -.-> A1
    A1 ==>|算力需求與能源掠奪| C1
    C1 -->|極端氣候常態化| F3
    F3 -.-> C2
    
    A1 -->|企業效率指標異化| A2
    A2 ==>|白領與勞工被擠出| E1
    
    C1 ==>|保險精算模型破產| C2
    C2 ==>|底層資產瞬間蒸發| E1
    
    F2 -.-> B1
    B1 -->|技術黑箱被社會接受| B2
    B2 -->|為了不被淘汰而負債升級| E1
    
    E1 ==>|社會矛盾無法靠市場解決| G1
    F4 -.-> G1
```

## 拓撲說明
1. **虛線節點（碎片）**：代表當時未被重視的社會雜訊，它們往往是大事件的「前置培養皿」。
2. **粗線條（主傳導）**：展示了跨領域的打擊。例如 AI 領域的算力擴張（2028-02）消耗了龐大的能源並加劇氣候極端化，間接導致氣候模型失效（2028-06），最終引發保險市場退出（2035-09）。
3. **紅色節點（Apex 收束）**：代表多條 Driver 交匯引爆的歷史奇點（如 2038 雙重棄置與 2039 國家強制遷移）。

此圖是卷四至卷八的擴充基礎，後續的 Chronicle 將繼續往這張大網上編織。
