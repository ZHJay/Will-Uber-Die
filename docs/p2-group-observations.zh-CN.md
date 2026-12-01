# P2 集团 R/G 观察与判定（RGV-v1）

**范围说明（2026-09-26）**：R/G 正式判定已不纳入项目结论（原因见[决策报告](decision-report-v2.zh-CN.md)附录 A5）；`evaluate_r`／`evaluate_g` 保留在代码中，只作过程记录。

信息截止仍为 2026-09-25。目前没有登记评估期 2026Q3—2027Q2 的未来同口径实际，空列表调用两个入口均返回 UNDETERMINED。合成测试行绝非发行方实际披露。

入口为 [phase1_scenarios.py](../phase1_scenarios.py) 的 evaluate_r(rows, as_of="2026-09-25") 和 evaluate_g(rows, as_of="2026-09-25")。不修改原五个 P1 接口或冻结 CSV。固定 LR 从 history() 的 2025Q3—2026Q2 同指标实际求和，G 路径取 forecast_g() 的未缩放值；单位均为 USD million。R 反向警戒线为 194059.8／5360／7818，G 的每季下行 5% 线由结果的 lower_line 给出。

输入是季度字典列表，每季每指标最多一条，仅限 2026Q3—2027Q2。R 的 metric 为 gross_bookings、gaap_operating_income、operating_cash_flow；G 只接受 gross_bookings。每条含 period、metric、value（有限数值或 None）、unit="USD million"、kind（actual 或 scenario）和 comparable（布尔值）。缺值或不可比须有非空 reason；不能补零。actual 另需可核对的 source_id、locator、ISO available_on；日期晚于 2026-09-25、对应季末，且不晚于 as_of。程序仅验证元数据形式和日期，不会替研究者证明原件真实或经营口径可比。scenario 另需 assumption_id；一次调用不混合 actual 与 scenario。并购、汇率、会计口径改变时需要带来源的桥，否则 comparable=false 并写理由。

最小示例：以 Python 调用 evaluate_r([]) 和 evaluate_g([])，两者状态均为 UNDETERMINED。若构造四季 gross_bookings 各为 forecast_g() 对应值的 94% 的 scenario 行，evaluate_g(rows) 的 status 是 CONDITIONAL，conditional_result 为 FAIL，而非正式 G 失败。

输出包含 track、rule_version、data_version、as_of、output_identity、quarters、missing；R 另有 baseline、reverse_lines 和每季四季滚动窗口、TTM、严格越界标志；G 另有 path、每季相对缺口和 lower_line。已观察到同一 R 指标／G 主指标连续两季严格越界即可正式 FAIL；否则全部四季可比才 PASS，缺必需项则 UNDETERMINED。合成路径只能 CONDITIONAL，其 conditional_result 是模拟规则结果，绝不升级为事实裁决。尚未执行 F6/F7 的事后验收，不涉及城市 AV 因果或 V；未来事实另立只追加版本，绝不回填旧冻结包。

验证命令：python3 -m unittest -v test_phase1_scenarios test_phase2_group；python3 verify_readiness.py。
