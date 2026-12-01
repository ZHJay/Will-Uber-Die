# 市场刷新 MR-2026-10-28：股价跌破 B 情景黄灯门槛之后

- **口径**：经营数据仍截至 2026-09-25（2026Q3 财报 11 月 4 日美股开盘前才发布），市场数据截至 2026-10-28。INV-v1／EW-v1 的规则、参数和冻结数据都没有改动，这次只更新了三样东西：现价、渠道事件日志，以及一项新的政策敏感性。
- **复现**：`python3 market_refresh.py`；输入见 [market-refresh.json](../data/derived/2026-10-28/market-refresh.json)。
- 所有数字都是研究假设下的条件结果，不是目标价，也不是个人投资建议。

## 一句话

股价从 $69.22 跌到 **$65.27**（−5.7%，52 周新低），已经低于[决策报告 v2](decision-report-v2.zh-CN.md) 事先写好的翻转线 **$67.49**。按冻结规则，「只信 B」的读者应把结论从「观望」改为 **「值得（条件）」**。

这次复核还发现，冻结时的渠道事件日志漏记了一件事：**Waymo 已在 5 月退出 Phoenix 的 Uber 渠道**（6 月 29 日公开）。若按 EW-10 的字面规则计入，结论会变成「回避」。**作者已于 2026-10-29 裁定不计入，维持基线**（见第 3 节），所以本文的结论是上面这条。

## 1 什么变了、什么没变

| 项目 | 冻结（2026-09-24 价） | 刷新（2026-10-28 价） | 说明 |
| --- | ---: | ---: | --- |
| 股价 | $69.22 | $65.27 | Longbridge 常规时段收盘 |
| 情景价值 A／B／C | $97.05／$80.99／$54.36 | 不变 | 经营数据没有新季度；资本桥仍按 Q2 口径 |
| 按现价买入的隐含年化回报 A／B／C | 12.8%／11.2%／8.3% | 13.4%／11.7%／8.7% | 只因价格下跌 |
| 预警灯 | 只有 M2 黄 | 不变（Phoenix 裁定不计入） | 没有新季度数据 |

股价下跌的直接原因是一组短期消息：Q3 前的去风险操作、节假日司机激励可能压低利润率、DoorDash 与 Instacart 合并的传闻，以及市场对 AV 投入的担忧（见第 6 节）。这些都没有进入模型。**模型里结论的翻转，完全来自价格本身。**

## 2 重算结果（沿用冻结的预警读数：M2 黄灯，安全边际 20%）

| 你对 A 与 B 的相对看法 | 「值得（条件）」要求 C 的概率不超过 | C 的概率超过多少即「回避」 |
| --- | ---: | ---: |
| 只信 B（A 的权重为 0） | 10.0%（冻结时：不可达） | 59.0%（冻结时：44.2%） |
| A:B = 1:3 | 21.8%（6.3%） | 64.4%（51.5%） |
| A:B = 1:1 | 30.9%（17.2%） | 68.5%（57.1%） |

- **只信 B 时**：黄灯下的门槛价是 $67.49，现价比它低，所以成立「值得（条件）」。
- **反过来看**：右列就是「加权价值恰好等于现价」时 C 的权重。如果市场也按 10% 的回报要求、也用这三个情景价值来定价，那么现价相当于给了 C 约 59.0%—68.5% 的权重。冻结时这一数字是 44.2%—57.1%，说明一个月里市场明显更偏向「被绕开／压缩」。

## 3 已裁定：冻结日志漏记的 Phoenix 渠道退出不计入 EW-10

**裁定（作者，2026-10-29）：不计入，维持基线。** EW-10 监测的是基线之后的变化，Phoenix 退出发生在基线日之前，而且基线已把 Phoenix 记为 Waymo 自营。冻结文档里「未见合作方退出」的说法是事实遗漏，按本节更正；INV-v1／EW-v1 和冻结数据都不改。下表保留另一种读法，只供对照。

**事实**（均早于 9 月 25 日的信息截止日）：

- 2026-06-29，[TechCrunch](https://techcrunch.com/2026/06/29/waymo-and-uber-quietly-part-ways-in-phoenix/) 和 [Bloomberg](https://www.bloomberg.com/news/articles/2026-06-29/uber-waymo-have-ended-robotaxi-tie-up-in-phoenix-uber-to-announce-new-partner) 报道：Waymo 已不在 Phoenix 的 Uber app 上提供服务，合作 5 月按合同到期结束。原先十余辆专用车辆已收回 Waymo 自有 app。Uber 表示将在 Phoenix 换一家 AV 合作方，但没有说是谁。
- 2026-07-24，Uber 向 [CNBC](https://www.cnbc.com/2026/07/24/uber-and-waymo-to-end-exclusivity-arrangement-in-atlanta-and-austin.html) 确认：Waymo 将于 2028 年 1 月在 Austin、Atlanta 上线自有 app，与 Uber 渠道并行；Waymo 车辆至少在 Uber 上保留到 2028 年 5 月。两城的独家安排就此结束。

**规则怎么说**：EW-10 规定「合作城市出现合作方自有 app 并行为黄；合作方退出或限制 Uber 渠道为红」，规则里没有规模门槛。冻结文档写的是「冻结材料中未见合作方退出」，这与事实不符。

| 读法 | M1 | $65.27 下的结论 |
| --- | --- | --- |
| **采用** — 不计入：退出发生在基线日之前，基线里 Phoenix 已记为 Waymo 自营 | 绿 | 只信 B：值得（条件）；其他视角见第 2 节 |
| 未采用 — 按字面计入：EW-10 为红 | 红 | **回避**（论点破裂；只要现价高于 C 情景的 $54.36，就不看权重） |

- **支持计入**：这正是 M1 机制本身，即车队所有者把车收回自有 app。规则没有设规模门槛。再加上 Austin、Atlanta 的独家安排也将结束，Waymo 在 Uber 渠道上的退出已经不是孤例。
- **支持不计入**：EW-10 设计上监测的是基线之后的变化，而 Phoenix 的状态已经反映在基线里。这次退出规模只有十余辆车，又是合同到期；公司在 Q2（退出之后）仍表示 Uber 在 LA、SF、Phoenix 的份额同比上升（EW-09 为绿）。
- 这项裁定不影响后续：**Austin、Atlanta 自有 app 上线时（2028-01），EW-10 会按规则亮黄灯**。

## 4 11 月 4 日 Q3 财报的事前判定（按冻结规则与第 3 节裁定；M1、M3 维持绿灯，股价按 $65.27）

| Q3 读数 | M2 | 安全边际 | 只信 B | A:B = 1:1 时「值得」要求 C 不超过 |
| --- | --- | ---: | --- | ---: |
| EW-02（Mobility 利润率同比）> 0，且 EW-03（调整后抽成率同比）≥ −1pp | 绿 | 10% | 值得（门槛价 $73.63） | 49.7% |
| 其余情形 | 黄 | 20% | 值得（门槛价 $67.49） | 30.9% |
| EW-03 < −1pp，且 EW-02 < 0（抽成率连续两季低于黄线，利润率同时下降） | **红** | — | **回避** | — |

- 第三行是需要警惕的情形：Q2 的 EW-03 已经是 −1.27pp，所以只要 Q3 抽成率再次低于 −1pp，同时分部利润率同比转负，M2 就直接变红，结论变为回避。
- 事前主张 H1（集团 GB）：BofA 预计 Q3 GB 约 $59.78bn，落在公司指引 $58.25—60.25bn 之内，高于证伪线 $56.29bn。

## 5 新风险：英国从 2028 年起对全额车费征收 VAT

- **政策**：英国 2026 年预算案提出，自 2028-01-02 起，大型网约车运营商须按全额车费缴纳 VAT（拟议门槛为年车费 £50m）。财政部预计税收为每年 £385m—£425m（2028-29 至 2031-32 财年）（[Taxi Point](https://www.taxi-point.co.uk/post/budget-bombshell-for-private-hire-firms-as-government-plans-full-20-vat-on-fares-but-smaller-operat)）。这条政策针对的是 Uber 在伦敦以外改用的代理模式。
- **上界估算**：假设 Uber 承担全行业的全部税收，且不向乘客转嫁一分（汇率按 2026-10-28 ECB 的 1.3288），A、B 每股各减少 $2.35，C 减少 $2.13。
- **对判断的影响**：B 降到 $78.64，黄灯门槛价随之降到 $65.54。现价 $65.27 仍然低于这条线，但只差 $0.27。所以即使取上界，「只信 B → 值得」也还成立，只是几乎没有余量。
- 这项冲击与原报告的判断一致：价值风险主要来自利润率（M2），而不是份额。

## 6 9 月 25 日以后的事件登记

| 日期 | 事件 | 对预警的影响 |
| --- | --- | --- |
| 10-08 | Uber × Pony.ai 宣布将在伦敦开始路测，未定载客日期（[TechCrunch](https://techcrunch.com/2026/10/08/uber-and-chinas-pony-ai-plan-to-launch-robotaxis-in-london/)） | 无：属于测试；伦敦在基线里已列为计划城市 |
| 10-14 | Waymo 在 San Antonio、San Diego、Tampa 向所有乘客开放自有 app（[driverlessrider](https://www.driverlessrider.com/waymo-cities/)） | 无：基线里这三城已是自营 |
| 10-21 | Tesla 公布下一批 Robotaxi 城市（Las Vegas、Phoenix、Jacksonville、San Antonio）；已在 6 城提供无监督的自营服务（[Basenor](https://www.basenor.com/blogs/news/tesla-names-next-4-robotaxi-cities-las-vegas-phoenix-jacksonville-san-antonio)，第三方追踪） | 无：Tesla 不是 Uber 的合作方，但它在 Uber 的核心城市直营，属于 C 情景的背景 |
| 10-27 | Waymo 在 5 城扩大约 250 平方英里服务区，未开新城（[Electrek](https://electrek.co/2026/10/27/waymo-expansion-250-square-miles-five-cities/)） | 无：Uber 渠道没有变化 |
| 10-27 | 传 DoorDash 与 Instacart 达成约 $17bn 交易，Uber 已退出 Instacart 谈判（[Longbridge](https://longbridge.com/news/303271917)） | 无：属于 Delivery 竞争，不在 AV 机制范围内 |
| 10-28 | Alphabet Q3：Other Bets 经营亏损约 $2.04bn（上年 $1.42bn），盘后跌约 10%（[Benzinga](https://www.benzinga.com/markets/earnings/26/10/62683676/googl-stock-headed-for-worst-single-day-decline-in-over-six-years-as-waymo-other-bets-widens-q3-loss-to-over-2-billion)） | 无：反映 Waymo 扩张的成本 |
| 10-28 | 英国预算案：2028 年起对全额车费征收 VAT | 无；已在第 5 节做敏感性估算 |

## 7 局限

- **经营数据没有更新**。资本桥（股数、净现金、被投公司公允价值）仍是 Q2 口径：Q3 的回购会减少股数、抬高每股价值；Grab、Delivery Hero 等持仓的市值变化也没有重估。11 月 4 日后应按 Q3 财报重跑。
- **价格只是单日收盘价**。价格跌破门槛不代表基本面变了；这次结论翻转完全来自价格。
- **来源质量参差**：Tesla 的城市信息来自第三方追踪站；VAT 收入是财政部的全行业预测，Uber 实际承担多少、转嫁多少都还不知道。
- 本文不是个人投资建议。

## 复核

```sh
python3 -m unittest -v test_market_refresh
python3 market_refresh.py
```
