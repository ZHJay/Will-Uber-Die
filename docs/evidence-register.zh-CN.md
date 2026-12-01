# 公开证据台账与参数字典

**范围说明（2026-09-26）**：本台账的来源仍是全部分析的证据底座；但文中为 R/G/V 判定和城市因果识别所列的缺口与可比性门槛，已随这两部分一起不纳入结论（原因见[决策报告](decision-report-v2.zh-CN.md)附录 A5），只作过程记录。

版本：2026-09-25。研究设计的事实截止日为 2026-09-25；下表每项本轮归档状态见行内，完整来源版本见 manifest。公司新闻稿是公司主张，监管报告有其申报/删节限制；两者都不是因果识别。

## 公开入口（每行标明本轮捕获等级）

V-input-v2 证据更新：下段 E2=403 属于第一次抓取的历史状态。现已在 [来源清单](../data/frozen/2026-09-25/sources.csv) 添加同一 SEC 2026Q2 10-Q 的完整字节快照 SEC-Q2-26-V、发行票据说明书与 8-K、ECB 汇率、Delivery Hero 2026H1 报告及 Uber 7 月交易演示；其范围和点时限制见 [V 条件桥](v-reference-and-scenarios.zh-CN.md)。Uber 8 月 27 日 IR 要约网页仍只可网页检索读取、未冻结本地字节。新来源的 6/30/7/31 数字不是 9/24 实时资产负债表。

**2026-09-25 冻结包的复核边界：**下表 E1–E13 为原设计阶段登记的入口，并非本轮所有原始页面均成功归档。本轮逐来源的成功、失败、日期和 SHA-256 见 [来源版本清单](../data/frozen/2026-09-25/sources.csv)；实际历史值见 [集团季度表](../data/frozen/2026-09-25/group-history.csv)。E1/E2 的 SEC 原址和 E3/E4 的 Uber 新闻页在当前自动访问中返回 403；这些既有叙述保留为公司公告待原件核实的线索，**不得当作已冻结的字段级事实**。2026Q2 等原始业绩 PDF 已由 Uber IR 文件站下载，能独立支持对应财务字段。冻结截止日只有日期精度、并未指定盘中时刻，9 月 25 日美股收盘价不能当然视为当时可知。下载的静态 PDF 有早于截止日的发行日期；Waymo 动态服务页的本次字节快照只证明抓取时的页面，不能证明更早的运营历史。

| ID | 来源、定位和事实/统计日期 | 可引用的事实与适用范围 | 不可据此推断 |
| --- | --- | --- | --- |
| E1 | [Uber 2025 Form 10-K](https://www.sec.gov/Archives/edgar/data/1543151/000154315126000015/uber-20251231.htm)，截至 2025-12-31；**本轮 SEC 原址 403，未冻结** | 待复核入口：公司及 Mobility 分部财务定义和背景；已冻结 IR 单季 PDF 仅支持其自身字段 | 公司汇总 MAPCs/Trips 不是美国某城市 AV 订单或合同收入 |
| E2 | [Uber 2026 Q2 Form 10-Q](https://www.sec.gov/Archives/edgar/data/1543151/000154315126000032/uber-20260630.htm)，截至 2026-06-30；**本轮 SEC 原址 403，未冻结** | 待复核的注释/风险入口；2026Q2 IR 公告 [IR-Q2-26] 已独立冻结部分财务指标 | IR PDF 不替代完整 SEC 注释；收入/Bookings 不等于 AV 净费率 |
| E3 | [Uber–Waymo 2024 合作公告](https://investor.uber.com/news-events/news/press-release-details/2024/Uber-and-Waymo-Expand-Partnership-to-Bring-Autonomous-Ride-Hailing-to-Austin-and-Atlanta/default.aspx)，2024-09-13；**本轮原件 403，未冻结** | 原设计登记的公司公告主张（Austin/Atlanta Uber 渠道及宣布的分工），待重新归档原件 | 宣布分工不等于实际成本/合同结算或全部调度责任 |
| E4 | [Austin 公告](https://investor.uber.com/news-events/news/press-release-details/2025/Ride-Into-the-Future-With-Waymo-on-Uber-in-Austin/default.aspx) 2025-03-04；[Atlanta 公告](https://investor.uber.com/news-events/news/press-release-details/2025/Atlanta-The-Future-is-Here-with-Waymo-and-Uber-2025-y1tuDCCSgu/default.aspx) 2025-06-24；**两篇本轮 403，未冻结** | 原设计登记为两城宣布的启用日/当时区域，仍需原件归档；另有 2025-03-25 Waymo 文章自述 Austin 当时已有运营，Atlanta 是其下一站 | 未归档的精确启用日与范围不得作为已冻结输入；“下一站”不独立证明当时绝无服务 |
| E5 | [Waymo on Uber 服务页](https://waymo.com/waymo-on-uber/)，动态网页、无固定统计期；**本轮捕获 WAYMO-UBER-LIVE** | 抓取时 FAQ 列 Austin/Atlanta 可在 Uber 匹配且有区域/附近车辆限制；只作抓取时公司自述 | 不能据此推断历史每季运营或两城实际订单 |
| E6 | [Uber–Zoox 公告](https://investor.uber.com/news-events/news/press-release-details/2026/Zoox-and-Uber-Announce-Strategic-Partnership/)，2026-03-11；**本轮未冻结** | 原设计登记的拟议双渠道，仅作为待核验的计划线索 | 计划未独立核验是否落地，不能记入完成订单 |
| E7 | [Tesla Robotaxi 支持页](https://www.tesla.com/support/robotaxi)，动态网页；**本轮未冻结** | 原设计登记的自有 app 流程线索，不能当作本轮已核实逐城服务 | 不提供同口径公开价格/等待序列或利润 |
| E8 | [CPUC AV 季度报告](https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting)；**本轮冻结 Deployment V2 字典及 Waymo 2026Q2 ZIP** | 字典要求 TripStart/Accept/PickupDate、VMTP 等；公开 ZIP Trips Part0 首条记录这些字段为 Redacted（见后文），非全卷可得性审计 | 车辆闲置不等于乘客候车 W；加州汇总不能外推 Texas/Georgia |
| E9 | [NHTSA Standing General Order 事故报告](https://www.nhtsa.gov/laws-regulations/standing-general-order-crash-reporting)；**本轮未冻结** | 原设计登记的安全资料候选入口 | 未配对暴露量和 ODD 的事故计数不能直接比较安全率 |
| E10 | [NYC TLC 行程公开数据](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)；**本轮未冻结具体月度数据/字典** | 原设计登记的人工驾驶字段方法候选 | 不可移植纽约需求到 Austin/Atlanta 或当完整 Uber 数据 |
| E11 | [Waymo One 官方服务页](https://waymo.com/waymo-one/)（现跳转 /rides）；**本轮捕获 WAYMO-RIDES-LIVE、另有 2025-03-25 日期化文章** | 抓取时 Serving Riders In 列 Phoenix/SF，Austin/Atlanta 列 Uber 入口；旧文章仅支持其明示日期的 Austin/Atlanta 状态 | 动态快照不能反推各城上线日期、纯直销或份额 |
| E12 | [Tesla Robotaxi 官方页面](https://www.tesla.com/robotaxi)；**本轮 403，未冻结** | 原设计记录的城市列表只保留为待核验线索，不能作为当期运营样本 | 不可推断各城订单、服务区、车型或利润 |
| E13 | [Uber 2026Q2 业绩公告](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-Announces-Results-for-Second-Quarter-2026/default.aspx)；**本轮网页版 403，但发行方 PDF IR-Q2-26 已冻结**（2026-08-05） | PDF 第 2 页集团财务与经营摘要、第 2 页分部 Gross Bookings/Revenue、第 3 页分部 Operating Income、第 1 页单列 Q3 指引与投资重估说明；其余七季 IR PDF 另列 manifest | 一季不能证明未来增长；Q3 指引不是实际，公司 FCF 不等于 FCFF |

## 公司—城市—渠道状态（原设计入口；以本轮冻结资格为准）

下表保留原设计时登记的渠道主张，用于查找候选案例；本轮独立抓取的证明强度依上述逐行状态、manifest 和后文可比矩阵。尤其 E3/E4/E6/E7/E12 原始网页未进入本轮冻结包，不能升级为已重新核实的运营事实。

| 公司与市场 | 原设计登记的渠道主张（冻结状态见上文） | 未确认的关键量 |
| --- | --- | --- |
| Waymo × Uber，Austin | 2025-03-04 上线公告 + 当前 Waymo 服务页称 Uber app 可匹配；限定服务区及可用车辆 [E4,E5] | 订单、有效覆盖、净结算、平台和车队利润 |
| Waymo × Uber，Atlanta | 2025-06-24 上线公告 + 当前服务页称 Uber app 可匹配 [E4,E5] | 同上；不得借 Austin 的观测替代 |
| Zoox 自有 app，Las Vegas / Los Angeles | 2026-03-11 公告称将在两城继续通过 Zoox app 提供服务 [E6]；为公告所述渠道 | 逐地实际运营状态和订单本轮未核验 |
| Zoox × Uber，Las Vegas / Los Angeles | 同一公告计划新增 Uber 渠道 [E6]；实际开通状态**未核验** | 是否按计划实际开通、真实可叫区域/车队和渠道份额，待逐地核验；未核验不等于未开通 |
| Waymo One，Phoenix | 当前 Waymo 服务页在 Serving Riders In 列 Phoenix，自有 app 流程 [E11] | 自有 app 实际渗透率、规模、利润和具体上线日期 |
| Tesla Robotaxi，自有 app（官方所述范围） | 官方页面自述 Austin、Dallas、Houston、Miami、Orlando、Tampa 提供行程 [E12]，支持页说明自有 app 流程 [E7] | 各城启动时间、商业/试点、服务区、车内安全员、车型及规模需另查城市级记录 |
| Waymo One，San Francisco Bay Area | 当前官方服务页在 Serving Riders In 列出该地区，自有 app 流程 [E11]；仅作为候选对照 | 自有渠道不是“只用自有渠道”的证明；服务期、覆盖和可比数据待核验 |

每条后续运营记录必须写明：公司、城市、观察日、渠道、试点/商业、是否收费、车内安全员/远程支持、ODD、服务时段和来源。“无人驾驶”不等于“无人监管”。技术供应商数不等于独立议价车队数。

## 输入与缺口处理

标记规则：**事实**为上列来源中的可定位披露；**推导**为用已披露数按显式公式计算；**假设**为未观测但可供阈值试验的值；**未知**分“未核验/未披露/删节/不可比”。所有事实量还需记录原单位、币种、地区、统计期、更新时间和版本；缺失不得写成 0。

| 变量组 | 理想公开来源及最小可比单位 | 当前身份 / 缺口 |
| --- | --- | --- |
| Uber 财务基准、Trips、Gross Bookings | E1/E2/E13 公司披露，期间和列报方法保持一致 | 八份 Uber IR 公告已按字节冻结并提取集团季度字段；E1/E2 SEC 原址本轮 403，财务附注和城市 AV 细分未获相同级别核验，不能校准合同费率 |
| AV 实际行程、可用车辆、接驾/空驶 | E8 的具体公开季度文件，逐字段确认；公司运营公告仅辅助 | 已检查 CPUC Waymo 2026Q2 Deployment 公共 ZIP 月汇总与 Trips Part0 首条公开记录；该行时空/车辆/里程字段删节，不代表全部记录；加州字段不对应 Austin/Atlanta。Pilot 车辆闲置不等于乘客候车 W，城市/渠道可比性未知 |
| 城市潜在需求、人工驾驶反事实 | E10 的可比城市字段；其他城市需当地公开数据 | 纽约仅方法参照，Austin/Atlanta 需求及跨渠道去重未知 |
| 乘客优惠后实付、报价、乘客候车 W、完单率、转化 | 城市/时段/ODD 一致的公开时间序列或可复验观察 | 目前未知；CPUC Pilot 的 idling/dwell 是车辆闲置，接驾里程也不是 W；Deployment 模板已查、Waymo 2026Q2 公共 ZIP 首条记录时间字段删节，尚未全量审计；app 即时报价不等于完整公开样本 |
| Uber ↔ AV 车队结算、最低保底、排他及订单优先级 | 双方合同或明确披露 | 未发现可用于校准的公开逐城市数值；保持未知，不用历史平台 take rate 代替 |
| 车辆完整资产成本、保险、清洁维修、充电、远程协助、获客和资本机会成本 | 可核对的运营商财务/监管/保险披露 | 多数城市×车队×渠道数值未知；普通车售价、未经核验研究估计不能顶替 |
| 安全和责任 | E9 + 配对的里程/ODD、严重度、同地基准与分工合同 | 事故计数可公开，暴露量和责任分摊不完整则结论未知 |

使用资料的下一步不是编造替代数，而是逐城市下载具体监管表、检查字段与删节，并给每个模型输入一个可重取的来源定位；找不到时仅做符号阈值与无界结果。任何未单独核验的媒体转述都不能升级为事实。

参数单位/域：vW、vT 为货币/小时，L、h 为货币/单；r、可用比例 a、渠道份额 s 为 [0,1]；Q 为完单车辆服务次数，N 为车辆数，H 为小时/车，tCycle 为小时/单，X、B、F、利润均为同币种/同期间。最小模型不含拼车；拆细需求单元不能复制车辆小时。动态页面的观察日期不等于上线日期。证据缺口应区分“已公开但未整理”“已查未发现披露”“公开版删节”和“口径不可比”。

## 本轮可复核的字段与限制

截至 2026-09-25 19:15 CST 的证据包在 `data/frozen/2026-09-25`（本段的日期是抓取时间，不是所有页面内容的发布日期）。原始 PDF/HTML/XLSX/ZIP 放在 `raw/`，manifest 的 SHA-256 锁定的是**抓取到的字节**而非真实性或历史时点。八份 Uber IR 季度公告覆盖 2024Q3—2026Q2；[group-history.csv](../data/frozen/2026-09-25/group-history.csv) 有 56 条季度原值、8 条逐季 CapEx 推导、14 条两个 TTM 候选参考值；每条季度事实以 `source_id` 绑定当季公告 PDF 第 2 页 Financial and Operational Highlights 的当季列，TTM 以四条季值求和，CapEx 则由 OCF－公司 FCF 推导，并与 PDF 合并现金流量表 Purchases of property and equipment 核对（**PDF 页码**：IR-Q3-24 和 IR-Q4-24 均第 10 页、2025Q1—Q3 第 8 页、2025Q4 第 9 页、2026Q1—Q2 第 8 页；部分页脚印刷页号比 PDF 页码小 1）。货币为名义 USD million，Trips 为 million consumer trips；MAPCs 是季度内月活均值，**不得相加为 TTM**。公司 FCF 不是无杠杆 FCFF；这些 TTM 是候选 LR，不是已批准 R 的指标或阈值。2026Q3 指引见 IR-Q2-26 第 1 页 Outlook，未进入历史实际 CSV。2026Q1/Q2 的 2025 同季分部经营利润由当季公告第 3 页重列，旧版 Segment Adjusted EBITDA 不得直接接续；集团收入 2026 年的英国业务列报改变降低了报告增长率，标记的名义收入不作为未经调整的 G 同口径增长轨迹。Q2 2026 的 $1.6bn 投资重估税前收益位于公告第 1、2 页，不能进入经营利润或机械年化。

CPUC 的 [Deployment V2 字典](../data/frozen/2026-09-25/raw/wud-cpuc-template.xlsx) 在 `Trip-Level Data Dictionary` 第 11、20–26 行规定请求/接单/接驾/下车日期及车辆里程字段；[Waymo 2026Q2 ZIP](../data/frozen/2026-09-25/raw/wud-waymo-2026q2.zip) 内 `AV_Trips_Part0-Deployment-Public.csv` 第 1 行有这些列名，**抽查第 2 行**的 `TripStartDate`、`TripAcceptDate`、`TripPickupDate`、VIN、里程与起终点为 `Redacted`；这不是全文件/全部分卷的删节率审计，其余行是否可用未解决。月度 `AV_Month_Part0-Deployment.csv` 可见加州总订单/车辆里程的月汇总，不能据此恢复乘客候车、城市×渠道、特定 ODD 或 Austin/Atlanta 实际。字典“要求报送”、公开表“有列”与“可用于本案”是三个不同门槛。[Uber 2025Q4 补充材料](../data/frozen/2026-09-25/raw/wud-q4-25-supp.pdf) 第 7 页宣称 AV trips/vehicle/day ~30% higher 和 ETA ~25% faster，其对照是外部数据及估计的加权平均，非公开同城随机对照，不据此估平台因果效应。

| 对比对象和时段 | 可复核线索 | 本轮资格与缺口 |
| --- | --- | --- |
| Austin Waymo×Uber，原 E4 公告声称 2025-03-04 启动；可冻结的历史观察为 2025-03-25 | [Waymo 2025-03-25 文章](../data/frozen/2026-09-25/raw/wud-waymo-2025-dc.html) Growing coast to coast 段称 Austin 已载客；E4 首发范围原件 403；[Waymo 服务页](../data/frozen/2026-09-25/raw/wud-waymo-uber.html) FAQ 是 2026-09-25 抓取时称 Uber app 匹配且限定车辆/区域 | **仅可描述两个证据时点的公司主张**。2025-03-04 的实际首发边界、商业/收费与否、车内/远程支持、ODD/时段/合格客群、价格补贴和公开完单/车辆小时均未绑定；不能延伸为逐季运营系列 |
| Atlanta Waymo×Uber，原 E4 公告声称 2025-06-24 启动 | 2025-03-25 Waymo 文章称 Atlanta 下一站；E4 原件 403；Waymo 服务页在 2026-09-25 抓取时 FAQ 称 Uber app 匹配且有限区域 | **仅可描述计划与抓取时自述**。2025-06-24 上线和当日 65 平方英里仍需原件；商业/收费、车内/远程支持、ODD/时段/资格、运力、价格和完单均未知；不能继承 Austin 证据 |
| Waymo Phoenix，自有 app 候选，2026-09-25 页面抓取时 | [动态城市页](../data/frozen/2026-09-25/raw/wud-waymo-rides.html) Serving Riders In 列 Phoenix；E3 为待复核的早期 Uber 合作线索 | **仅抓取时来源状态描述**，历史纯直销期与付费商业状态、ODD/时段、车内/远程支持、客群/价格和城市公开结果未冻结；不能做历史或因果对照 |
| Waymo San Francisco Bay Area，自有 app 候选，2026-09-25 页面抓取时 | 同一动态页列区域；CPUC ZIP 为加州 Waymo 汇总，其逐单公开字段抽样见上 | **仅抓取时状态描述**；纯直销、付费/试点、ODD/时段、人员支持、客群及同口径渠道结果未知。城市差异及公开删节均未解除 |
| Tesla Austin，同城不同厂商候选，无本轮可冻结观察期 | E7/E12 原件未入冻结包，既有设计稿仅登记官方 app 线索 | **资格未解决**；商业/试点、付费、车内/远程支持、ODD/时段、客群/车型、价格及同口径结果均待核。不能作为 Waymo×Uber 的因果对照 |

可讨论的**对比资格**：Austin 对 Atlanta 只能比较各自公告/抓取时的渠道主张，二者均已合作而不是未处理组；Austin 对 Phoenix/SF 是“同技术、异城渠道主张”的描述，Phoenix 混合渠道历史与 SF 公开删节使任何同期间实际结果对比资格未解决；Austin 对 Tesla Austin 只是“同城、异技术”的候选，Tesla 原始状态尚未冻结，结果对比资格未解决。上述均**不具因果资格**。所有“未解决”表示所查入口/字段不足，而不是 Uber 没有效用的反证；需要同期间同 ODD 的渠道去重订单、价/优惠、候车与完单、可用车辆小时、人工单替代、运营成熟度和可信反事实才可能升级为因果对比。当前缺城市×集团权重，AV 对集团变化的归因未识别；不妨碍用集团同口径历史做描述。

## 新增研究范围的冻结基线（仍是输入设计）

用户已选择集团业务无明显下滑、维持增长与股价有支撑为**待检验目标**，不是已证实事实。信息截止日为 2026-09-25；财务锚是截至 2026-06-30 的 2026Q2 [E13；E2 原 SEC 页面本轮未归档]；历史轨迹窗口为 2025Q3—2026Q2，同比对应的前一年季度已由八份 IR 公告单独摘取集团字段并标注口径。**作者已于同日批准 RGV-v1**，具体指标、四季评价期、连续两季、R 容忍度与 G 路径、V 安全边际见[冻结规则](pre-model-readiness.zh-CN.md)；这些是作者决策/研究假设，不改变历史数据来源身份，也不是已经通过三关。已摘取的集团历史只覆盖所列字段；公司分部全口径、城市合同和估值资本桥尚未完成。

判定参数身份仍须分开：R 的三个集团 LR_j 为历史事实推导值，采用它们和 10%/20%/25% 容忍线作正式 R 是 RGV-v1 **作者选择**；G 的 Q3 起点来自公司指引中点，而后三季名义增长机械延续是**研究假设**，5% 下行容忍线及连续两季也是作者选择。G 的同比增长率缺口用百分点报告但仅作诊断，未设置另一个数值拒绝阈值。V 的参考日规则与 10% 安全边际已冻结；**本轮新增参考价 69.22 USD（2026-09-24）及发行方现金流锚**，见 [V 输入文档](v-reference-and-scenarios.zh-CN.md) 与 sources.csv 的 V 子记录。基准/审慎未来参数是研究假设；估值日资本桥和 AV/收购资金回收仍未知。LR_j 不是未来增长路径 B，历史实际不是未来指引；缺逐城 AV 权重影响 AV 归因，不自动使公开集团历史无效。

| 指标与来源候选 | 用于什么判断 | 冻结与不可比风险 |
| --- | --- | --- |
| 集团及 Mobility 的 Gross Bookings、可披露 Trips/MAPCs [E1,E2,E13] | 规模和需求是否保持；集团和 Mobility 并列 | Gross Bookings 与收入不同；Trips/MAPCs 的范围、存量/流量和分部归属须核对，不把集团订单当 AV 单 |
| 收入、GAAP 经营利润及经对账的分部/非 GAAP 指标 [E1,E2,E13] | 经营质量与分部是否被其他业务掩盖 | 2026Q1 起分部业绩定义变化；收入总/净额列报变化；负值利润用金额或利润率差，不强算增长率 |
| 经营现金流、公司定义 FCF（经营现金流减 CapEx）[E13] | 现金生成与资本承受力 | 不自动等于无杠杆 FCFF；股权投资重估对 GAAP 净利润的影响另列 |
| 2026Q3 公司指引 [E13] | 当日已知的管理层预期 | 不得列为历史实际或无限外推；之后披露不得进入 2026-09-25 冻结基线 |
| 参考价 P_ref 与估值日股本/资本结构 | 股价支持条件 | NYSE UBER 2026-09-24 未股息复权常规 Close **69.22 USD** 及页面快照已登记；2026-06-30 财报的股数/资本不能冒充该日余额，不能声称“股价能维持” |

集团估值所需现金、净债务/租赁边界、非经营资产与投资、稀释股数、资本承诺、税与再投资从 SEC 文件逐项核验，估计的资本成本、终值和未来经营路径明确标假设，缺项标未知。股权激励及回购按现金流/稀释口径一致处理，不能只计一边；2026Q2 披露的投资重估税前收益不能机械年化 [E13]。公开来源能支持公司层观察，不提供逐城 AV 合作结算、集团归因权重或可信城市到股价弹性。

## 主案例与直销候选的可比性门槛

Austin、Atlanta 是原设计登记的 Waymo–Uber 合作主案例 [E4 公告原件本轮 403、E5 动态页仅本轮抓取状态]，不是彼此的未处理对照。Phoenix [E11] 与 San Francisco Bay Area [E11] 是 Waymo 自有 app **候选**；Tesla 自有 app 的 Austin 等城市 [E12 本轮未冻结] 是另一候选。原设计所引 Uber–Waymo 2024 公告称 Phoenix 曾有合作行程 [E3 原件待复核]，故不能先验称 Phoenix 全段“纯直销期”。无对照成立前，仅并列描述来源主张。

| 比较轴 | 必须逐城、逐期间核验 | 当前可比判断 |
| --- | --- | --- |
| 渠道历史与车队归属 | app、曾否混合分销、切换日期及车队/资产责任 [E3–E5,E11,E12] | Austin/Atlanta 合作状态有官方依据；Phoenix 历史混合渠道风险；其他状态待核 |
| 运营成熟度与可服务范围 | 上线/扩区日期、车辆数、ODD、天气、时段、机场/障碍服务 | 公告和现行服务页不能给出同口径面板；未知 |
| 需求和价格 | 人口/密度、行程结构、报价、补贴、候车、完单和重复叫车 | 尚未取得同口径公开对照；不能识别“Uber 分销效应” |
| 数据样本 | 城市×时段的公开报表字段、删节、试点或商业、是否有乘客等待 W | CPUC 加州字段不可直接移到 Texas/Georgia [E8]；只可描述或未识别 |

同技术跨城市仍有地域差异；同城市跨公司则混有驾驶技术和运营差异。观察到城市合作有效也不能直接乘全国城市数或订单数。来源访问时间不等于事实发生时间，所有后续信息都不能回填到冻结的信息截止日。
