# P3 城市条件分析（P3-v1）

**范围说明（2026-09-26）**：城市因果识别已放弃，不纳入项目结论（原因见[决策报告](decision-report-v2.zh-CN.md)附录 A5）；三本账与敏感性保留为管理层审查合同的工具，算例见该附录。

信息截止 2026-09-25；本文件的输出均为**研究假设下的条件结果**，不是 Austin/Atlanta 的实际订单、真实合同、因果利润或集团 FCFF。规则沿用 [技术规格 §6、§9](model-design-and-staged-plan.zh-CN.md)、[三本账定义](technical-note.zh-CN.md)与 [P1 输入登记](p1-input-register.zh-CN.md)；不修改冻结资料、RGV-v1、原 city() 五个 P1 接口或 P2 正式 R/G 裁决。

## 入口与口径

[phase1_scenarios.py](../phase1_scenarios.py) 新增：

- `city_ledger(...)` 的所有参数须显式给出，按单个车队、同一城市/期间、同一去重订单口径计算全年 USD。vehicles 为同一批车，Uber/直销日单分别为 uber_trips_per_day、direct_trips_per_day（单/车/日）；hours_per_day×availability 为每车可用小时/日，availability 在 [0,1]；两个 cycle_hours（小时/单）均含载客、接驾、必要再平衡。按 `vehicles×(Uber 日单×Uber 周期+直销日单×直销周期)≤vehicles×hours_per_day×availability` 检验，车辆数量不会因增加 app 翻倍。小时约束仅为必要上界，不证明调度可行或乘客候车时长；停运不可又在可用率又在周期内扣减。
- uber_price、direct_price 是不含代收税费的实收 USD/单；settlement=x 为车队每 Uber 单付 Uber 的 USD/单；uber_variable_cost、fleet_variable_cost、direct_variable_cost 分别是三方相应单笔成本，直销成本含相应获客/支付/客服。fixed_transfer=B 为车队向 Uber 的年度净固定转移，负值为 Uber 向车队付保底；不得再并入按单 x 或 fixed cost。uber_fixed_cost、fleet_fixed_cost 为各自年度非重叠固定/资本/责任成本，仅各扣一次。human_contribution=CH_s、human_baseline=CH_0 为情景与 S0 的 Uber 人工单总贡献 USD/年，差额包含蚕食；两个 outside_profit 是同一竞争环境下双方各自最佳替代方案的全年利润，缺失时**不能拿 0 代入当事实**。数值输入拒绝空值、布尔值、NaN/Infinity；时间、量、价和成本边界在入口检查。零 AV 单时平均贡献和盈亏单价是 null，不把未知当零。
- `city_sensitivity(...)` 扫描日单/车 × Uber 每 AV 单净贡献（USD/单）的二维格子；沿用 P1 city() 的人工单蚕食率 κ、每车固定成本与 Uber 净保底。超共享小时的格子标 INFEASIBLE，利润/阈值为 null；格子可行也仅表示未突破物理上界。无公开证据定义有限可辩护参数集合，identified_bounds=null 且有缺口理由；格子的最小/最大值不是已识别区间。
- `causal_readiness()` 返回 NO-GO 及尚无可核公开证据的同城同期间共同 ODD、渠道去重、真实价格/补贴、有效共享小时、人工单替代、结算及责任成本、可比未处理组与前趋势/重叠。Austin/Atlanta 都是合作城市，Phoenix 的历史混合渠道不可直接作纯直销组，加州 CPUC 样本不能替代 TX/GA。NO-GO 意味着**未识别**，不是平台无效；未来新证据应另作资格核验，不由该静态函数自动放行。

账本恒等式（Q_A、Q_d 为全年完单）：Uber AV 贡献 CA=Q_A(x−cU)，Uber 利润 ΠU=CA+CH_s+B−FU；车队 Uber 渠道贡献 Q_A(p−x−cF)，直销贡献 Q_d(pd−cd)，车队利润 Πf=两项之和−B−FF。故双方合计的 x/B 均抵销，不再从车队按单贡献重复扣 X=Q_Ax+B。Uber 对 S0 的增量是 ΠU−CH_0（示例取 S0 其他增量固定成本/转移为零的研究假设）。当 Q_A>0，Uber AV 净贡献盈亏线为 (CH_0−CH_s−B+FU)/Q_A，否则 null。收费区间令 X=Q_Ax+B、AU=ΠU−X、Af=Πf+X，则 Xmin=ΠU0−AU、Xmax=Af−Πf0、S=Xmax−Xmin；即使 S>0，也不说明 βU、消费者效益或因果利润。改变 x/B 如影响报价、供给或订单须重新输入方案。

输出 `track=city`、`rule_version=P3-v1`、`as_of=2026-09-25`、`output_identity=conditional_scenario`，并附输入及假设 ID。输入名/单位见本页，P1 假设 ID 家族 A-CITY-PARAM；新增车队报价/结算/成本/固定转移、直销、可用率、人工总贡献及外部利润为 A-CITY-P3-LEDGER（P3-v1，均非公开事实）；数据的有限锚仅在 [阶段报告 §2](phase1-estimate-report.zh-CN.md)及 [来源清单](../data/frozen/2026-09-25/sources.csv)有各自历史时点，**没有**公开同口径结算/真实车队成本/去重日单/同 ODD 对照。调用方须登记自己的情景编号与期间，勿将此函数的默认 as_of 当成观测日。

## 可复算的条件敏感性

以下只演示调用，不校准城市：

```sh
python3 -c 'from phase1_scenarios import city_sensitivity; print(city_sensitivity(175,[0,6,8,10],[2,3,4],4,.5,1000,100000,12,1.5))'
```

假设 175 辆、人工贡献 $4/单、κ=50%、每车固定 $1,000/年、Uber 净保底 $100,000/年；每车每日可用 12 小时、AV 周期 1.5 小时。数值为 Uber 增量 **USD 千/年**（对应 av_contributions 列的 USD/单），不是统计区间：

| 日单/车 | $2/单 | $3/单 | $4/单 | 盈亏线 USD/单 | 小时/车/日 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | −275 | −275 | −275 | 不适用 | 0 |
| 6 | −275 | +108.25 | +491.5 | 2.718 | 9 |
| 8 | −275 | +236 | +747 | 2.538 | 12（边界） |
| 10 | 不可行 | 不可行 | 不可行 | 不适用 | 15>12 |

如果 Uber/直销两 app 使用同一车队，还需用 city_ledger 校验两渠道**合计**车辆小时；单渠道表不能默许直销在已满载的 8 单/车之外继续使用同一批车。例如完全虚构的可复算账本见 [P3 测试输入](../test_phase3_city.py)：10 辆、9 可用小时/辆/日、Uber 4 单×1.5 小时＋直销 2 单×1 小时，共 80≤90 小时/日；Q_A=14,600、Q_d=7,300；按单 x=$5、固定转移 B=−$1,000，双方合计年度利润 $137,700，净结算 $72,000。该账本的“双方不劣区间”另假设外部利润 Uber $0、车队 $10,000 才有 Xmin=$27,200、Xmax=$154,900、S=$127,700；这些外部选项没有逐城证据，故 **不能**将区间和正 S 当成真实可得收益。

管理层可以用所需每单净贡献、零单保底风险及共享运力边界反推合同谈判条件；投资者不能将两城条件利润乘全国订单或直接并入 V 的 FCFF。真实成本/结算及行为参数无法给出有据的有限上下界，当前只报告阈值、条件表和 NO-GO。验证：`python3 -m unittest -v test_phase1_scenarios test_phase2_group test_phase3_city` 与 `python3 verify_readiness.py`。
