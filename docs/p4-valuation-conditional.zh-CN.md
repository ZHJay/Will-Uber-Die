# P4 V 条件估值与证据门（P4-v1）

**范围说明（2026-09-26）**：正式 V 判定已不纳入项目结论（原因见[决策报告](decision-report-v2.zh-CN.md)附录 A5）；本阶段的资本桥与股数仍被投资判断借用，营收口径 DCF 只作交叉验证（决策报告附录 A2）。

信息截止 2026-09-25，估值日 2026-09-24 纽约常规收盘后；规则仍为 RGV-v1，情景沿用 [V-input-v3 §7](v-reference-and-scenarios.zh-CN.md)，冻结包不修改。本阶段代码见 [phase1_scenarios.py](../phase1_scenarios.py)，合成检查见 [test_phase4_valuation.py](../test_phase4_valuation.py)。以下数字均为 **条件研究代理**，不是实际点时净现金、实际完全稀释股数、交易已发生或目标价。旧接口 `valuation(case, av_net_pv, dh_net_pv, wacc)` 的返回键与纯净增量输入含义保持不变；新增接口把核算明细与正式证据门分开。

## 计算与来源

`valuation_scenario("base"|"prudent", av=None, dh=None, wacc=None)` 返回 `track=V`、`output_identity=conditional_scenario`、规则/假设版本、日期、单位、输入 ID、缺失理由、6 个现金流日期及 PV、终值 PV、存量资本桥分项、股份、A/D 净值、权益/每股、条件门槛所需增量。无 AV/DH 账本时 A=D=0 是**零额外增量情景**。金额/PV 为 USD billion、股份为 billion shares、每股为 USD/share；日期折现 actual/365；首期 98 天至 2026-12-31，其后为 2027—2031 年末。

| 情景及冻结门槛 | 经营 EV | 存量桥 | 股数 | A=D=0 每股 | 要求 A+D 额外净值 | 终值 / EV |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 基准 ≥$76.142 | 149.771 | +0.354 | 2.056327121 | $73.01 | +6.45 | 73.14% |
| 审慎 ≥$69.22 | 82.055 | −2.952 | 2.056327121 | $38.47 | +63.24 | 65.42% |

每期记录可直接核对 `fcff_bn=sum(fcff_components_bn)` 与 `pv_bn=fcff_bn×discount_factor`；明列税后 EBIT、D&A 加回、CapEx、ΔNWC 和推导日期。首期的营收/EBIT 年度点值为空（平稳 TTM 代理，不填造 2026E 实际），其缺失理由与其后每年预测的研究身份随记录返回。

来源/身份逐项见 [P1 输入登记](p1-input-register.zh-CN.md)：F-V-HIST 和 A-V-R26（55.227 收入、6.7 EBIT，TTM 被用作 2026E 代理），A-V-STUB 与 A-V-FCFF（税/折旧/再投资/折现/终值）；F-V-CAP、F-V-EUR、D-V-EUR、A-V-BRIDGE（现金 5.391、储备 1/1.5、其他投资 8.759、DH 股权 3.773+TRS 1.5 折扣 30%/50%、债务 12.723、少数权益 1.083、欧元票据净额 −0.0534249）；F-V-SHARES/D-V-SHARES（7/31 实股加 Q2 加权稀释差）。资本桥中特别单列 `dh_equity_and_trs_after_haircut`，基准 3.6911、审慎 2.6365，供未来收购分支**原额移出**。投资/票据/股数的历史日与估值日并不相同；其他变化设为零是假设 A-V-NO-CHANGE，不是不存在。条件缺口 `required_increment_bn=门槛×股数−(EV+存量桥)`，不预扣传入的 A/D；追加后的实际缺额再减 A+D。FCFF 内 EBIT 含 SBC、没有另行加回；公司历史 FCF 10.116 不是 FCFF。

## 成对增量与双计检查

- `av_increment(payments_pv_bn, recoveries_pv_bn, acquired_assets_pv_bn, included_in_fcff_pv_bn, included_in_bridge_pv_bn)` 返回 A=回收+所得资产−额外付款；这些项统一按估值日 PV 输入，且不得已在 FCFF/资本桥中。若支出已在两处之一，先拆出重叠部分再构造账本；未取得合同和残值时只给条件数，不当作损失下界。例如额外付款 8、回收 2、所得资产 3，A=−3（均为假设十亿美元 PV）。
- `dh_increment(business_pv_bn, residual_net_cash_pv_bn, disposal_pv_bn, purchase_pv_bn, fees_pv_bn, minority_pv_bn, ssw_loan_out_pv_bn, ssw_loan_recovery_pv_bn, old_investment_pv_bn)` 返回 D=取得业务归属现值+**偿债后**剩余净现金+出售净收益−未持股价款−费用−少数权益−SSW 贷款流出+其可回收值−旧 DH 股权/TRS。所有项在同一 t0 PV、同一交易边界；收入/支出不得已在经营 FCFF 另计。建账时必须移出与该情景资本桥分项**完全相同**的旧投资净额；未成交不传 DH 账本，保留旧投资。收购的 13.459bn 压力刻度不等于 D，也不能直接从 EV 扣除。出售款用于偿债时只计偿债后债务，不再从出售款重复扣偿还额；SSW 贷款只计风险调整可回收值。标的 FCFF、成交后净债及贷款回收未识别，因此本阶段不报告实际 D。
- 新 P4 入口只接受两种完整分项账本（显式 `USD billion PV`）并重新验算净值，禁止裸总价、拼装净值、NaN/Infinity、不同单位或重复流入旧资本桥。旧 `valuation` 保留既有净增量兼容入口；它不作 P4 的交易对账。账本没有外部来源真实性校验，使用者仍须审计原始证据、成交日和边界。

## SBC 与回购成对示例

口径已锁定为“预测 EBIT 已含预期 SBC，FCFF 不加回”。`share_event_ledger(2.056327121, 150.125, .1, .002, 1, .01)` 是一笔**预测期新授予** SBC 费用 0.1bn、潜在未来股份 .002bn 和一笔未来回购的假设示例：0.1bn 已在预测 EBIT 内，本期再扣权益 **0**，估值日分母额外加入这笔未授予股份 **0**；未来权益潜在归属/行权仍需另立完整稀释路径，不能宣称永不稀释。回购现金支出 1bn、股份实际减少 .01bn，账本后权益 149.125bn、股份 2.046327121bn；不能只缩分母不付现金。两者发生日、税、期权收益及归属都未知，示例不进入上表估值，也不证明点时股份桥闭合。

## 证据门与目前结论

`evaluate_v(base, prudent, bounds=None, capital_dilution=None)` 单列条件结果与正式状态。边界输入必须声明估值日、USD/share、证据 ID、基准及审慎**全参数集合下界**、全局上界；资本/稀释输入必须声明日期、USD billion / billion shares、来源 ID，并与两情景桥/股数逐项相符。不一致或非有限数字拒绝。在这些元数据之外，**模型不能证明边界可辩护或来源真实**；签署前仍要独立核验范围覆盖 FCFF、长期增长/WACC、资本、股数、A/D 及同一经济口径。合成测试中的证据 ID 不是现实放行。

若所有证据闭合且基准下界 ≥76.142 **且**审慎下界 ≥69.22，才给 PASS；全局上界 **严格小于** 69.22 才给 FAIL；其余 UNDETERMINED（含仅一档过线、跨价、未能证实边界）。当前只有两组点值，`conditional_result=BOTH_BELOW`，`status=UNDETERMINED`；缺可辩护全域边界和估值日实际资本/稀释桥。不能以代理两点失败代替正式全局拒绝；R/G 和城市因果门不由 V 改写。

复核：`python3 -m unittest -v test_phase1_scenarios test_phase2_group test_phase3_city test_phase4_valuation`，`python3 verify_readiness.py`；冻结来源不改。
