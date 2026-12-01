# P1 数据与情景输入登记（P1-v1）

**范围说明（2026-09-26）**：R/G/V 判定与城市因果识别已不纳入项目结论（原因见[决策报告](decision-report-v2.zh-CN.md)附录 A5）。本登记仍是代码输入的来源映射；其中 Q3 指引中点与 Q4 外推（D-G-Q3-MID）、资本桥（F-V-CAP、F-V-EUR、D-V-EUR、A-V-BRIDGE）和股数（D-V-SHARES）被投资判断借用。

信息截止 2026-09-25；本登记为 2026-09-26 的**代码输入身份映射**，不是新事实、RGV-v1 修订或 P2—P5 已实施。代码入口为 [phase1_scenarios.py](../phase1_scenarios.py)，冻结来源及其日期/哈希在 [sources.csv](../data/frozen/2026-09-25/sources.csv)，集团历史数在 [group-history.csv](../data/frozen/2026-09-25/group-history.csv)，研究参数原口径见 [V-input-v3](v-reference-and-scenarios.zh-CN.md) §3、§4、§7 和 [阶段报告](phase1-estimate-report.zh-CN.md) §1—3。下文「事实」只指来源注明的历史日期及披露口径；「推导」「代理」「假设」「冻结规则」均不能升级为未来实际。

数据版本：冻结包 `2026-09-25`（37 来源、78 行；不修改）；规则版本 RGV-v1；情景/假设版本 P1-v1，继承 V-input-v3 的点值代理。金额默认 USD；G 和 R 历史为 **USD million**，V 输入/EV/权益桥/A/D 为 **USD billion**，V 股数为 **billion shares**，V 每股为 **USD/share**，城市为 USD、USD/trip、USD/vehicle/year、USD/year 与 hours/day。读取 `history()` 时仅选 `status=actual` 行；它们的逐行 `record_id/source_id/locator/normalized_unit` 是原始身份，不把候选 TTM 或未来指引冒充 actual。这里的 ID 对应表达式/参数族，不在冻结 CSV 增列。

| ID／身份 | 代码数值入口或硬编码量 | 来源、推导及使用边界 |
| --- | --- | --- |
| F-G-25Q3…26Q2／事实 | `history()[quarter, gross_bookings]`，49,740 / 54,140 / 53,720 / 58,022，USD million | 分别 `G-2025Q3-gross_bookings`、`G-2025Q4-gross_bookings`、`G-2026Q1-gross_bookings`、`G-2026Q2-gross_bookings`；原始 Uber IR PDF、页/列见历史表。仅名义报告值。 |
| F-G-Q3-GUIDE／公司指引 | Q3 58,250—60,250，USD million；非脚本实际观测 | `IR-Q2-26` PDF p1 Outlook。公司预期范围，不是 Q3 实际，不能写入 `history()`。 |
| D-G-Q3-MID／作者路径起点推导 | `59250`，USD million | (58,250+60,250)/2，基于 F-G-Q3-GUIDE；`forecast_g` 后三季用 59,250/49,740 × 同季历史（F-G-25Q3…26Q2），是 RGV-v1 冻结的机械研究路径，并非公司指引。 |
| A-G-SCALE／研究假设 | `forecast_g(scale=1)`，无量纲；示例 0.95/0.94 | 1 表示路径本身；报告 §1 的 95%/94% 仅反向触发演示，不是实际或预测。负数与非有限值拒绝。 |
| RULE-R-PROXY／冻结规则的**终点压力代理** | `proxy_r` 下限 `(.90,.80,.75)`，输入 `factors` 为无量纲 TTM/LR 比例 | RGV-v1 容忍率 10%/20%/25%，对应 `C-TTM-2026Q2-{gross_bookings,gaap_operating_income,operating_cash_flow}`。例 `(.85,.75,.70)` 是阶段报告 §1 压力假设 A-R-STRESS；不算逐季滚动、不产正式 R 裁决。等于下限为不越界。 |
| F-V-HIST／历史推导 | `55.227` 营收、`6.7` EBIT，USD billion | `C-TTM-2026Q2-revenue` 和 `C-TTM-2026Q2-gaap_operating_income`，原值 USD million ÷1000。`55.227` 被用作 2026E 年营收是另一个**研究代理** A-V-R26，不是披露的全年预报；`6.7` 仅用于首期平稳运行率 A-V-STUB。 |
| F-V-CAP／历史事实 | `5.391`、`8.759`、`3.773`、`1.5`、`12.723`、`1.083`，USD billion | `IR-Q2-26` p6 与 `SEC-Q2-26-V` 资产负债表/附注：6/30 无限制现金及短投、投资、权益法投资、DH TRS 账面额、短长债、两类少数权益之和；并非 9/24 可直接支用/可收回净值。折扣另见 A-V-BRIDGE。 |
| F-V-SHARES／历史事实 | `2.042560121`、`2.050225`、`2.036458`，billion shares | `SEC-Q2-26-V` 10-Q 封面 7/31 实股及 Q2 稀释/基本**期间加权**数；位置及原单位见 V-input-v3 §7。 |
| D-V-SHARES／稀释代理 | 上三数作 `2.042560121+(2.050225-2.036458)`，billion shares | 得 2.056327121；以期间差额代理估值日潜在稀释，8—9 月净股数变动设 0 是 A-V-NO-CHANGE 情景，不是 9/24 点时事实。 |
| F-V-EUR／历史事实 | `4.453` 净募集、`4.5` 本金，EUR billion；`1.1367` USD/EUR | `SEC-EURO-PROSPECTUS` 用款与票据封面、`SEC-EURO-ISSUE` 已发行及 `ECB-0924-EURUSD` 当日参考汇率。 |
| D-V-EUR／机械资本桥 | `(4.453-4.5)*1.1367`，USD billion | 预计净额与全额债务成对，约 −0.0534249；假设募集款在现金中，实际用途/汇兑未识别。不可单扣全部票据。 |
| A-V-BRIDGE／研究代理 | `cash_reserve` 基准/审慎 1/1.5，USD billion；`investment_haircut` .30/.50，无量纲 | V-input-v3 §7：F-V-CAP 投资及 TRS 池折扣，资本桥其余未知变动统一设 0（A-V-NO-CHANGE）；不是披露的可回收金额或 9/24 净现金。 |
| A-V-FCFF／研究假设 | `SCENARIOS` 两组五年增长、EBIT margin、tax、capex、nwc、wacc、terminal | V-input-v3 §3 参数表；增长/margin 各五个无量纲年比率；税为 EBIT 的等效税率，CapEx 为当期营收比例，NWC 为营收增量率，WACC 与永续增长为年率。基准 growth=(.16,.14,.12,.10,.08), margin=(.145,.16,.175,.185,.19), tax=.24, capex=.008, nwc=.02, wacc=.105, terminal=.025；审慎 growth=(.13,.11,.09,.07,.05), margin=(.125,.135,.145,.155,.16), tax=.26, capex=.012, nwc=.03, wacc=.12, terminal=.015。不是管理层预测/已校准 WACC。 |
| A-V-DA-STUB／研究假设 | `.014` D&A/营收；首期 NWC=0；`98/365`；2027—2031 年末 | V-input-v3 §3—4：D&A 率、平稳首期及现金流年末到账约定；`T0=2026-09-24` 是参考价日期（`PRICE-0924`），98 天至 2026-12-31 是日期推导，365 是 actual/365 日计数约定。全部计价 USD billion。 |
| A-V-INCREMENT／研究假设 | `valuation(av_net_pv=0,dh_net_pv=0,wacc=None)`，可传 USD billion、年率 | A/D 0 表示**零额外增量情景**，并非真实净回收/并购价值=0；A 是 FCFF/存量桥之外的 AV **净**现值，D 是剔除旧投资后的 DH 收购**净**增量；`None` 表示使用该情景 WACC，显式 WACC 必须有限且 > 永续率。见 V-input-v3 §7。 |
| A-CITY-PARAM／研究假设 | `city`：vehicles、trips_per_day、uber_per_trip、human_per_trip、cannibalized、fixed_per_vehicle、guarantee、available_hours=16、cycle_hours=1.5 | 阶段报告 §2：数量为辆、单/辆/日、USD/单、USD/单、无量纲比例、USD/辆/年、USD/年、小时/辆/日、小时/单。`365` 为全年天数情景约定（非未来年闰日预测）；净贡献不是披露的结算 x，车辆小时只是必要上界。0 辆/保底 0 为情景选择，不是未披露合同字段的事实。 |
| A-CITY-THREE／研究假设 | `__main__` 压力 (100,6,2,4,.75,2000,100000)、中性 (175,8,3,4,.5,1000,0)、乐观 (350,10,4,4,.25,800,0) | 顺序对应 A-CITY-PARAM 前七项；阶段报告 §2 的两城拆分分别是 100+0、100+75、200+150；旧时点 Austin 100+ 辆来源 `AUSTIN-AV-JULY2025` 只作量级锚，不证明 2026 两城实际。无逐城合同/因果识别。 |

P1 的五个既有函数返回值/键和脚本输出格式不变；数值参数在入口拒绝 NaN/Infinity（包括可选 WACC 和城市小时），仍沿用原有非负/容量/WACC 边界。`history()` 的 `int` 转换拒绝非整数事实，冻结表由 [准备度校验](../verify_readiness.py) 做哈希、原件和推导检查。运行 `python3 -m unittest -v test_phase1_scenarios` 与 `python3 verify_readiness.py`；单一代理条件价或终点代理不得被解释为正式 R/G/V 裁决。未来观察另立版本，不追写旧冻结包。
