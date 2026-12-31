# 裝備提升部分

2026-12-31 的紀錄，之後再看。角色是 `duelist-lv94.xml`（2026-12-29 存檔）。

**目標：** 弄清楚每件裝備在強者裡算不算主流；先抄主流，再做有創意的微調，不要自己發明一套完全不同的。防禦比輸出重要，輸出已經夠用。只跟強者比，不跟一般玩家比。

## 結論

- 武器、手套、腰帶、項鍊、戒指、護符已經是主流。
- 最大的差距是胸甲：79% 的強者穿 Morior Invictus，我穿純護甲的稀有胸甲。
- 防禦差在閃避和偏轉：我幾乎沒有，他們有 65% 和 73%。生命差不多。
- 還缺：Wind Dancer、Berserk、Heart of the Well、Atalui's Bloodletting、Heft、帶偏轉的鞋子。
- 模擬裡，Morior Invictus + Wind Dancer 讓 EHP +30%；再加天賦草案和新鞋子是 +131%，DPS 不變。
- 武器先換符文（約 2 混沌，對頭目 +16.1%），換劍放最後：16 神聖的劍在換好符文之後只再多約 9%。

## 跟誰比

poe.ninja，聯盟 Conquerors of Wraeclast，2026-12-31 讀取。Master at Arms + Eviscerate，EHP 至少 5 萬，DPS 至少 100 萬（poe.ninja 的數字），不含 Mageblood：**1,885 個角色**。

「前 41」是其中 EHP 最高的 41 個，裝備逐件看過。

如果允許 Mageblood，EHP 至少 10 萬、DPS 至少 1,000 萬的有 153 個角色，97% 戴 Mageblood。

## 逐個部位

沒特別註明的百分比都是 1,885 個角色裡的比例。

| 部位 | 強者 | 我 | 判斷 |
|---|---|---|---|
| 武器 | 雙持雙手劍 80% | 一樣 | 主流（底子見[換劍](#換劍)） |
| 胸甲 | Morior Invictus 79%、稀有 15%、Pragmatism 4% | 稀有 Abyssal Cuirass（純護甲） | **不是主流，差距最大** |
| 頭盔 | Decree of Acuity 42%、稀有 26%、Constricting Command 19%、Blood Price 12% | 稀有 Masked Greathelm（純護甲，帶稀有度） | 常見，但不是最常見 |
| 手套 | 稀有是常態（153 人那組 98%，1,885 人沒讀）；前 41 有 35 個帶近戰技能等級 | 稀有，近戰等級 +2 | 主流 |
| 鞋子 | 稀有 91%；前 41 有 18 個帶「偏轉值等於閃避值的 %」，22 個帶護甲和閃避 % | 稀有 Bulwark Greaves，沒有閃避和偏轉 | 類型對，防禦詞綴不對 |
| 腰帶 | 稀有 66%、Headhunter 19%、Ryslatha's Coil 12% | 稀有 Double Belt | 主流 |
| 項鍊 | 前 41 有 39 個帶近戰等級；塗油 Fervour 37%、Bestial Rage 36% | 稀有，近戰等級 +2，Fervour | 主流 |
| 戒指 | 稀有 100% | 兩個稀有 | 主流（稀有度是我自己要的） |
| 護符 | 魔法 74%、For Utopia 47%、Nascent Hope 31%、The Fall of the Axe 21% | For Utopia + 三個魔法護符 | 主流 |
| 珠寶 | 稀有 77%、Heart of the Well 74%、Pale Sovereign's Demand 44% | 兩顆稀有 Ruby | 缺 Heart of the Well |
| Eviscerate 輔助 | Close Combat II 92%、Atalui's Bloodletting 86%、Heft 79%、Momentum 73%、Vampirism 42%、Rageforged II 31%、Heavy Swing 22% | Close Combat II、Momentum、Rageforged II、Heavy Swing、Lifetap | 缺 Atalui's Bloodletting 和 Heft |
| 精魂技能 | Berserk 86%、Wind Dancer 78%、Scavenged Plating 74%、War Banner 26%、Herald of Ash 14% | Scavenged Plating、War Banner、Herald of Ash | 缺 Berserk 和 Wind Dancer |

## 他們為什麼比較硬

| | 前 41 中位數 | 我 |
|---|---|---|
| 生命 | 2,837 | 2,856 |
| 護甲 | 21,774 | 16,037 |
| 閃避 | 65% | 3% |
| 偏轉 | 73% | 2% |
| EHP | 約 297,000（poe.ninja） | 18,892（Path of Building） |

兩邊的 EHP 設定不同，只能粗略比較。DPS 不能比：我的 48,271 是 Path of Building 算的，poe.ninja 的幾百萬是另一種算法。

## 模擬結果

用我的存檔在 Path of Building 裡算，目標是 Pinnacle 頭目。**遊戲裡都還沒試過。**

### 防禦

每一列都疊加在上一列上，模擬的 DPS 一直是 48,271。

| | EHP | 比現在 |
|---|---|---|
| 現在 | 18,892 | |
| Morior Invictus，並用 Wind Dancer（3 層）換掉 Herald of Ash | 24,614 | +30% |
| 再點 Saqawal's Talon、Saqawal's Hide、Backup Plan、Tolerant Equipment（**草案**） | 37,503 | +99% |
| 再換稀有護甲／閃避鞋 | 43,591 | +131% |

- **Morior Invictus** 假設詞綴不錯：防禦 350%、4 個插槽，每個插槽 +52 生命、全域防禦 10%、全元素抗性 +9%。符文是 2 個 Greater Iron、Soul Core of Jiquani、Soul Core of Tacati。
- 它需要 41 智慧，我只有 39。
- 換掉 Herald of Ash 會失去爆炸，DPS 數字裡沒算這個損失。
- **天賦是草案，不要照著洗點。** 刪掉的點是最大怒氣 14，還有擊殺後的攻速和移速，模擬沒算到這些損失。
- **鞋子**是假設的：移速 35%、護甲和閃避 90%、生命 130、閃電抗性 40%、偏轉為閃避的 20%、護甲的 40% 對元素傷害生效。還沒查價。

### 頭盔

都是替換現在的頭盔。

| | DPS | EHP | 稀有度 |
|---|---|---|---|
| 只換 Constricting Command | +10% | -26% | 99 → 65 |
| 只換 Decree of Acuity | 不變 | -11% | 99 → 65 |

先有 Morior Invictus + Wind Dancer，再換 Decree of Acuity，EHP 是 27,978，但稀有度和抗性還是比較低。

### 技能寶石

| | DPS | 比現在 |
|---|---|---|
| Lifetap → Atalui's Bloodletting | 60,331 | +25% |
| 再把 Heavy Swing → Heft | 63,365 | +31% |

EHP 不變。兩個都換，每次施放的生命消耗從 250 變 300。寶石的價格和需求還沒查。

### 武器符文

換掉 Greater Iron Rune；Astrid's Creativity 鎖在插槽裡，留著不動。

- 主手：Saqawal's Rune of the Sky
- 副手：Fenumus' Rune of Agony + Farrul's Rune of the Hunt

對頭目 +16.1%，對一般怪 +9.7%，總共約 2.1 混沌。Hunt 只對稀有和傳奇敵人有效。每種符文一個角色只能用一個。

### 換劍

**先換符文，再考慮換劍。** 2026-12-31 集市上的五把，都是換掉主手 Viper Bane，對 Pinnacle 頭目。

| 劍 | 底子 | 物理 DPS | 價格 | 只換劍 | 換好符文後再換劍，多出 | 差多少屬性 |
|---|---|---|---|---|---|---|
| **Hate Beak** | Holy Longsword | 677.5 | 16 神聖 | +11.5% | **+9.2%** | 不差，能直接穿 |
| Viper Barb | Khanda | 673.2 | 15 神聖 | +15.0% | +9.0% | 23 力量、17 敏捷 |
| Oblivion Edge | Flamberge | 626.25 | 10 神聖 | +3.5% | +3.3% | 不差，能直接穿 |
| Behemoth Song | Greatsword | 691.5 | 22 神聖 | +9.4% | +9.5% | 56 力量 |
| Soul Thirst（已腐化） | Holy Longsword | 753.75 | 28 神聖 | +12.2% | +10.4% | 11 力量 |

- 屬性不夠的，DPS 是假設補齊之後算的。
- 「換好符文」是上一節那三顆：Sky 在新劍上，Agony 和 Hunt 在副手。Soul Thirst 保留它自己的兩顆物理符文，所以沒有 Sky。
- **Viper Barb 只換劍時看起來最好，是因為它本來就插著 Agony。** 同一種符文一個角色只能用一個，自己先插了 Agony，它的優勢就沒了。
- 要換的話選 Hate Beak。我估它值 16–22 神聖，這是看約 100 個掛單價估的，不是成交價。
- 換上 Hate Beak 加三顆符文，合計 61,212，比現在 +26.8%。
- 價格是當天的掛單，很可能已經賣掉或改價。
- **底子：** poe.ninja 上 DPS 前 100 名的 Eviscerate（不是上面那 1,885 人），主手 Greatsword 65 個、Holy Longsword 21 個；副手 Greatsword 63 個、Holy Longsword 19 個。我的主手是 Greatsword，和主流一樣；副手 Lithe Blade 不在他們最常用的底子裡，副手也該列入以後的更換。

## 價格

poe.ninja，2026-12-31，會變。1 神聖 = 16 混沌。

| | 價格 |
|---|---|
| Morior Invictus | 5 神聖 |
| For Utopia | 13 混沌 |
| Constricting Command | 3 混沌 |
| Decree of Acuity | 0.4 混沌 |

## 待辦

都還沒開始。

- [ ] **A. 找 Morior Invictus：** 挑幾件詞綴合適的（生命、全元素抗性、全域防禦；智慧還差 2 點），逐件模擬 EHP。先不買。
- [ ] **B. 天賦先抄再細化：** 從上面 1,885 人那組挑一個裝備和等級跟我接近的強者，照他的天賦樹，跟我的逐點對比，列出差別和洗點清單。抄完再細化：怒氣和擊殺後攻速要算對，移速、稀有度和屬性需求不能掉。上面的天賦草案和 [README 的洗點計畫](README.md#待辦洗點)都是自己算的，只當參考。
- [ ] 模擬 Berserk 和 Heart of the Well，這兩個主流選擇還沒測。
- [ ] 找帶偏轉的鞋子。
