# Uber 会被 Robotaxi 取代吗？——决策报告 v2：值不值得投资、该警惕什么

**P8-v2｜咨询实习申请作品｜受众：Uber 管理层与投资者｜撰写：2026-09-26｜信息截止：2026-09-25｜现价锚：2026-09-24 收盘 $69.22。**

本报告回答两个问题：
1. 以现价投资 Uber 是否值得；
2. 什么现象意味着 Uber 正被 Robotaxi 取代或萎缩，管理层与投资者该如何应对。

新增的「战略补充」进一步回答：管理层如何主动防御、Uber 已有哪些公开行动、以及 AV 多方竞争在什么条件下会加强或削弱平台整合价值；它不改动原两问的冻结判断。

报告所用的情景参数、判断规则（INV-v1）和预警阈值（EW-v1）已由作者于 2026-09-26 批准并冻结，冻结记录见 [inv-ew-v1-freeze.json](../data/derived/2026-09-25/inv-ew-v1-freeze.json)。此后每份财报只用于佐证或修正；任何改动都须另立版本。所有数字都是研究假设下的条件结果，不是目标价、未来实际或个人投资建议。

## 第一页｜两个问题的答案

### Q1 以现价投资 Uber 值得吗？——按冻结规则读作「观望」

**$69.22 的价格已计入相当乐观的前景，却没有为最主要的风险留出余量。**

- 在「双渠道共存」情景下，Uber 每股约值 $80.99，按现价买入的隐含年化回报为 11.2%，只略高于 10% 的门槛。
- 若走向「被绕开／压缩」，每股约值 $54.36。
- 目前抽成率亮起黄灯，按冻结规则「值得投资」需要 20% 的安全边际，即加权价值至少 $83.06。只在 B、C 两个情景之间加权时，无论 C 的概率多低都达不到这一要求；同时也远未到「回避」的程度。

| 情景（统一以 10% 折现） | 每股价值 | 相对现价 | 按现价买入的隐含年化回报 |
| --- | ---: | ---: | ---: |
| A 聚合器胜出：多家 AV 车队接入 Uber，AV 带来增量需求 | $97.05 | +40% | 12.8% |
| B 双渠道共存：直营与 Uber 渠道并存，议价力逐步下降 | $80.99 | +17% | 11.2% |
| C 被绕开／压缩：核心城区份额流失、抽成下降、AV 投入无回收 | $54.36 | −21% | 8.3% |

本报告不设主观概率，改为给出盈亏平衡权重，读者可以对照自己的判断：

| 你对 A 与 B 的相对看法 | 「值得（条件）」要求 C 的概率不超过 | C 的概率超过多少即「回避」 |
| --- | ---: | ---: |
| 只信 B（A 的权重为 0） | 不可达 | 44.2% |
| A:B = 1:3 | 6.3% | 51.5% |
| A:B = 1:1 | 17.2% | 57.1% |

**什么会改变这个答案：**

- **转为「值得」**，有两条路：
  - 抽成率黄灯解除，安全边际回到 10%。此时只信 B 的读者在价格低于 $73.63 时即满足；A:B = 1:1 时，C 的概率不超过 37.2% 即可。
  - 黄灯仍在，但股价跌到 $67.49 以下（只信 B 时）。
- **转为「回避」**，也有两条路：
  - M1—M3 任一亮红灯（论点破裂），除非股价已跌到 C 情景价值 $54.36 以下；
  - 读者判断 C 的概率超过约 44%—57%。

在「只信 B」的视角下，现价 $69.22 恰好落在 $67.49 与 $73.63 之间。**也就是说，抽成率这一个信号，正好决定了结论是「值得」还是「观望」。**不过这个信号本身离黄灯线只有 0.27pp，落在调整误差之内，见附录 A4。

### Q2 什么现象意味着 Uber 正被取代或萎缩？——盯利润率，而不只是订单量

**Robotaxi 对 Uber 最大的威胁不是订单被抢，而是分成被压缩。**把 C 情景的设定逐项单独施加到 B 上，每股价值的变化如下：

- **份额流失**：Waymo 等在美国前 20 城拿走一半份额，每股只少 $3.85。原因是这部分市场约占 Mobility GB 的 15%，而 Delivery 不受影响。
- **抽成压缩**：Mobility 利润率每年下降 0.3pp，每股少 $16.36，因为它作用于全部 Mobility。
- **AV 投入**：从回收一半变为全无回收，每股少 $1.98。
- **长期增长**：永续增长从 2.5% 降到 1.5%，每股少 $7.56。

| 现象（机制） | 为什么意味着萎缩 | 盯什么、何时亮灯 | 当前读数（截至 2026Q2） |
| --- | --- | --- | --- |
| **抽成压缩（M2）** | AV 供给集中在少数公司手里，议价力从平台转向车队；AV 单越多，混合抽成越低 | 调整后 Mobility 抽成率同比低于 −1pp 为黄；连续两季如此、且 Mobility 分部利润率同比转负为红 | **黄灯**：抽成率同比 −1.27pp，自 2025Q2 的 +0.83pp 起连续走低；但分部利润率仍为 +0.36pp，靠成本效率抵消 |
| **直销绕开（M1）** | 车队所有者用自有 app，在最密集、最赚钱的城区直接获客 | 合作方在合作城市上线自有 app 为黄、退出 Uber 为红；公司对成熟 AV 市场份额的陈述反转为红；Mobility 固定汇率增速低于 13% 为黄、连续两季低于 8% 为红 | 绿灯：Mobility 增速 20%，公司称在 LA／SF／Phoenix 的份额同比上升。但抓取时 Waymo 已在 13 个美国城市自营，只有 2 城经 Uber |
| **资本加重（M3）** | 为锁定 AV 供给而买车、建场站、给保底，轻资产模式变重 | TTM CapEx／营收超过 0.8% 为黄、连续两季超过 1.2% 为红；FCF 转化率低于 80% 为黄 | 绿灯：CapEx／营收 0.56%；公司已宣布未来数年超过 $10bn 的 AV 资本承诺；TTM FCF 同比从 +79.7% 放缓到 +18.5% |
| **混合网络失血（M4）** | AV 拿走密集订单后，司机收入下降、流失，服务变差 | 月均使用频次同比转负为黄 | 绿灯：+2.4% |
| **集团掩盖（M6）** | Delivery 的增长让集团数字好看，掩盖 Mobility 恶化 | 集团增速达标，而 Mobility 指标亮黄或红 | 未触发 |
| **聚合器胜出（U1，反向）** | 若车队需要 Uber 的需求来填满车辆，Uber 就能获得新供给而不必自担资本 | Uber 渠道 AV 城市在 2026 年底达到 15 个为上行确认，少于 10 个为黄 | 待定：上线城市在 2025Q4 与 2026Q2 都是 7 个，下半年需净增 8 个 |

把信号换算成股价：
- Mobility 利润率每变动 0.1pp，约合 $0.92／股；
- 若当前 1.27pp 的抽成下行不再被成本抵消，约合 $11.7／股，相当于现价的 17%；
- 每 $1bn 无回收的 AV 投入，约合 $0.49／股。

### 管理层与投资者该做什么

**管理层**

- **现在就做（不论信号如何）：**
  - 每个主要区域至少保留 3 家 AV 合作方；
  - 合同设每单净贡献底线（计入被替代的人工单、保底和固定成本后测算，算例见附录 A5），保底只用于试点期，资本按利用率分阶段释放，并保留调度权、数据权和退出权；
  - AV 资本优先走第三方融资；
  - 把「AV + 人类司机」的混合网络当护城河经营；
  - 用 Uber One 和跨业务捆绑提高转换成本。
- **当前黄灯（M2）下：**查清 Mobility 抽成下行的来源（低价产品、激励、竞争，还是 AV 结算），在新的 AV 合同里守住每单净贡献底线，并放慢新的不可逆承诺。
- **若出现红灯：**停止新的不可逆承诺；重谈或退出低于盈亏线的合作；把资本转向 Delivery 与国际市场；在已被绕开的城市转向车队运营、融资等服务角色。

**投资者**（研究框架中的通用规则示例，不是个人投资建议）

- **现在就做（不论信号如何）：**
  - 写下论点和论点破裂条件，即上表中的红灯；
  - 按安全边际决定是否参与、参与多少；
  - 单独评估 Delivery Hero 收购；
  - 每季更新盈亏平衡权重。
- **当前黄灯（M2）下：**安全边际达到 20% 之前不加码，重点看 Q3 的抽成率与分部利润率。
- **若出现红灯：**论点破裂，减持或退出，除非价格已不高于 $54.36；若出现上行确认（AV 城市达到 15 个、份额继续上升），则提高 A 的权重。

### 用接下来几份财报检验（事前主张，已冻结）

若「双渠道共存、且论点未破裂」成立，接下来应当看到：

| 编号 | 何时检验 | 应当看到 | 若没有看到 |
| --- | --- | --- | --- |
| H1 | 2026Q3 财报 | 集团 GB 不低于指引下限 $58.25bn | 低于指引中点的 95%（$56.29bn）即为反驳 |
| H2 | 2026Q3 起每季 | Mobility 固定汇率增速 ≥ 13% | M1 亮黄灯 |
| H3 | 同上 | Mobility 分部利润率同比 ≥ 0 | 抽成下行不再被抵消，M2 趋近红灯 |
| H4 | 同上 | 调整后抽成率同比不差于 −1.3pp | M2 恶化 |
| H5 | 2026Q4 财报 | Uber 渠道 AV 城市 ≥ 10 个 | U1 执行落后 |
| H6 | 2026Q3 起每季 | 公司继续称成熟 AV 市场份额同比上升 | 陈述反转即 M1 红灯 |
| H7 | 同上 | TTM CapEx／营收 ≤ 0.8%，且 AV 第三方融资有进展 | M3 亮黄灯 |

需要事先说清：未来一两季的财报主要能排除「近期突然恶化」，还不足以区分「聚合器胜出」与「被绕开」，因为 AV 目前体量很小。区分两者主要靠 H3、H4 的利润率信号，以及 H5、H6 这类 AV 专属信息。

## 战略补充｜Uber 如何在 AV 扩张时守住整合层（2026-09-26 检索；不回填 9 月 25 日冻结基线）

**结论：Uber 不必赌哪一家自动驾驶技术最终胜出，但必须让需要外部需求的车队发现：接入 Uber 的边际利润，高于因此损失的直营利润和接入成本。** 多家技术商、车辆厂商和本地运营方分工越细，统一获客、调度、售后与跨城复制的需求越强；这只是有条件的商业机会，不是“AV 越成功，Uber 一定越赚钱”的定理。现有 A/B/C 估值与 EW-v1 不因下列新材料重估；来源主要是发行方公告，规模与成效仍待独立核实。

### 1. 管理层该做什么：以净贡献而非签约数量为目标

1. **守住乘客入口、提高多供应商可替换性。** 在同一实际可服务区域争取多家**独立可运营**的 AV 车队，连同人工驾驶动态匹配；公告中的全球伙伴数、软件栈数或不同城市的车队，不能算作同一时段同一区域的三家备选。原报告的“每区三家”是目标，不是当前事实。优先接入不同技术栈与不同运营方，避免用永久排他换短期车源。
2. **签约按每单／每车辆小时算总账。** 仅当“平台从 AV 行程取得的净收入＋真正新增的订单贡献－被替代人工单贡献－激励与保底－平台承担的车队/客服/保险/场站/资金成本”在有意义的利用率下为正，才放量。直营与 Uber 双渠道的净新增订单、渠道分配和空驶率要能审计；未披露结算费率时不得拿历史 Mobility 抽成直接代替。保底要限时、按安全与利用率里程碑解锁，合同保留退出、服务水平、事故责任及隐私合规边界。
3. **把运营兼容性产品化，但不盲目买车。** 做统一上车点、清洁充电、异常接管、保险与客服的接口和可审计记录；依市场采用独立的合规车队运营方、第三方车辆融资。Uber 在东京选有牌照的出租车运营方，在美国与 Hertz/Oro 合作，已经显示本地履约和平台可以分开。对投资额逐项目计算回收，防止“不可替代的整合层”变成平台承担全部车辆残值风险。
4. **兑现混合网络的真实优势。** AV 受服务区、天气、机场规则及车队可用率限制时，人工司机及时补位；乘客应能明确看到可选车型、价格、等待、无障碍选项和客服责任。用跨出行／配送的频次、会员、机场和企业场景增加留存，但不要将会员效应说成已证明的 AV 渠道溢价。
5. **每季公开能否成功的证据。** 除合作数量外，争取按市场／合作方公布已上线可叫车城市、是否车内有安全员、AV 完单和重复使用、时空覆盖、独立车队数、单位经济与平台实际现金投入。对外至少按现有 H3/H4（利润率／抽成）、H5（上线城市）、H6（成熟市场份额）和 H7（资本）解释差异；披露不足就保持“未识别”，不能用公告车数证明盈利。

### 2. Uber 已经做了什么：按运营状态核对公开原件

下表均为**截至 2026-09-26 可获得的公开公告**，不是每项今天的实时运营验证；“上线”是双方公开声称服务已向所述乘客开放，“测试／计划”不能计为已运营的无人车。项目既有冻结季度表另见附录 A1。

| 行动与日期 | 已公开的具体内容、分工 | 证据等级／尚不能推断 |
| --- | --- | --- |
| [Waymo × Uber（2024-09；2025-03／06）](https://waymo.com/blog/2024/09/waymo-and-uber-expand-partnership) | Austin、Atlanta 在 Uber app 匹配；Uber 管理/调度、清洁、维修和场站，Waymo 负责 Driver 与部分道路／乘客支持。两城后来分别[公告 Austin 上线](https://investor.uber.com/news-events/news/press-release-details/2025/Ride-Into-the-Future-With-Waymo-on-Uber-in-Austin/default.aspx)和[Atlanta 上线](https://investor.uber.com/news-events/news/press-release-details/2025/Atlanta-The-Future-is-Here-with-Waymo-and-Uber-2025-y1tuDCCSgu/default.aspx)。 | 已发布上线公告；Waymo 自有 app 在其他城市营业，合作不证明全国独家或逐城净贡献。 |
| [WeRide（2025-05；2026-02）](https://investor.uber.com/news-events/news/press-release-details/2026/WeRide-and-Uber-to-Deploy-1200-Robotaxis-in-the-Middle-East-2026--kIzNfL9kh/default.aspx) | Abu Dhabi 已有无人商业服务；Dubai/Riyadh 有乘客运营；双方拟在中东三城逐步部署至少 1,200 辆、受监管与绩效里程碑制约。另有[15 城扩展协议](https://investor.uber.com/news-events/news/press-release-details/2025/Uber-and-WeRide-Expand-Strategic-Partnership-to-Bring-Autonomous-Vehicles-to-15-More-Cities/default.aspx)。 | 区分已运营与预计最早 2027 年完成的车辆数；15 城不是已开通。 |
| [Uber × May Mobility（2025-05）](https://investor.uber.com/news-events/news/press-release-details/2025/Uber-and-May-Mobility-Announce-Strategic-Partnership-to-Scale-Autonomous-Vehicles/default.aspx)、[Uber × Momenta（2025-05）](https://investor.uber.com/news-events/news/press-release-details/2025/Uber-and-Momenta-Announce-Strategic-Agreement-for-Robotaxi-Deployment/default.aspx) | 分别拟从 Arlington 和美国、中国以外的欧洲市场接入；Momenta 首次部署计划带安全员。 | 签约／计划；所引首发公告不能证明当前已上线或无安全员。 |
| [Baidu Apollo Go（2025-07；2026-02）](https://investor.uber.com/news-events/news/press-release-details/2026/Baidu-and-Uber-Partner-to-Bring-Apollo-Go-Autonomous-Ride-hailing-to-Dubai-in-Collaboration-with-Dubais-Roads-and-Transport-Authority/default.aspx) | Dubai Jumeirah 地区宣布拟通过 Uber app 叫车，后续扩区取决于运营与许可；[原全球协议](https://investor.uber.com/news-events/news/press-release-details/2025/Baidu-and-Uber-Join-Forces-to-Accelerate-Autonomous-Vehicle-Deployment-2025-OfJR8lmv7m/default.aspx)涉及美国和中国以外市场。 | 2026-02 原文仍用“预计下月上线”；不能只凭计划记为商业完单。 |
| [Lucid × Nuro × Uber（2025-07；2026-06）](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-Nuro-and-Lucid-to-Bring-Robotaxi-Service-to-Houston-in-2027/default.aspx) | Uber 独家乘客入口、与第三方车队合作运营；后续披露 Houston 约 50,000 平方英尺场站和当地带安全员道路测试，商业服务拟于 2027 年中；[原协议](https://investor.uber.com/news-events/news/press-release-details/2025/Lucid-Nuro-and-Uber-Partner-on-Next-Generation-Autonomous-Robotaxi-Program/default.aspx)宣布多年大规模采购与投资意向。 | 场站／测试有公告，车辆计划和不同日期的目标不能相加当作在役规模；Uber 也可能承担车资产。 |
| [Uber Autonomous Solutions（2026-02）](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-Unveils-Uber-Autonomous-Solutions-to-Accelerate-Autonomous-Mobility--Delivery-Worldwide/default.aspx) | 对外发布训练数据、地图/上车点、监管支持、融资、车内体验、Mission Control、现场支援和 AV 保险等三组能力；称现场支持已在多个市场运行。 | 产品发布与公司能力陈述；远程协助新平台仍在设计，不等于所有功能已规模化产生收入。 |
| [Zoox × Uber（2026-03）](https://investor.uber.com/news-events/news/press-release-details/2026/Zoox-and-Uber-Announce-Strategic-Partnership/default.aspx) | 计划在 Las Vegas、其后 LA 接入 Uber；Zoox **继续保留自有 app**。 | 双渠道的明确实例，也是对“Uber 独占入口”的反例；公告不单独证明接入已上线。 |
| [Motional × Uber（2026-03）](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-and-Motional-Launch-Robotaxi-Service-in-Las-Vegas/default.aspx) | Las Vegas 指定区域开始在 Uber app 匹配，乘客可接受或换人工车。 | 上线时车内**有安全操作员**；年末无人车只是预期，不能记为已完全无人。 |
| [NVIDIA × Uber（2026-03）](https://investor.uber.com/news-events/news/press-release-details/2026/NVIDIA-to-Launch-L4-Software-Driven-Robotaxis-on-Uber-Across-28-Cities-by-2028/default.aspx)、[Rivian × Uber（2026-03）](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-and-Rivian-Partner-to-Deploy-up-to-50000-Fully-Autonomous-Robotaxis-2026-TViR4R05gi/default.aspx) | NVIDIA 路线规划 2027 年先试点、2028 年覆盖 28 城；Rivian 路线计划 2028 年始发、到 2031 年有条件投资最多 $1.25bn、首批拟 10,000 辆且有再采购选择权。 | 均为多年条件目标而非现有城市／车辆；Rivian 首笔 $300m 的承诺还以监管批准为条件。 |
| [MOIA/Volkswagen（2026-04）](https://investor.uber.com/news-events/news/press-release-details/2026/MOIA-America-to-deploy-autonomous-ID--Buzz-vehicles-on-the-Uber-platform-in-Los-Angeles-by-the-end-of-2026-2026-sJHS8F1vOr/default.aspx)、[Hertz/Oro（2026-04）](https://investor.uber.com/news-events/news/press-release-details/2026/Hertz-and-Uber-Partner-to-Power-Autonomous-Robotaxi-and-Driver-Led-Fleet-Operations/default.aspx) | 前者在 LA 带人测试，Uber 乘客服务计划 2026 年末；后者将为 Lucid/Nuro 计划提供场站、充电、维修等，2026 年内预计开始。 | 测试/履约能力签约不等于无人车已营运；Oro 人工车队的上线不能混入 AV 城市数。 |
| [WeRide × AVOMO 马德里（2026-06）](https://investor.uber.com/news-events/news/press-release-details/2026/WeRide-Uber-and-AVOMO-Bring-Robotaxis-to-Madrid/default.aspx)、[Pony.ai × Uber 欧洲（2026-08）](https://investor.uber.com/news-events/news/press-release-details/2026/Pony-ai-and-Uber-Expand-Partnership-to-Deploy-Over-2000-Robotaxis-in-Europe/default.aspx) | 前者技术、当地车队与 Uber 渠道三方分工，马德里**公开运营预计当年稍后**；后者基于 Zagreb 的既有商业服务，计划在欧洲部署 2,000 多辆，Zagreb 接入 Uber 仍称“即将”。 | 是分工可复制的证据，不是 2,000 辆已在 Uber 运营；Zagreb 原有商业服务不是 Uber 已上线。 |
| [Wayve × Nissan 东京（2026-03；08）](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-Partners-with-Hinomaru-Kotsu-for-Robotaxi-Pilot-Deployment-in-Tokyo/default.aspx)、[Wayve 伦敦（2026-08）](https://investor.uber.com/news-events/news/press-release-details/2026/Wayve-and-Uber-Move-a-Step-Closer-to-Autonomous-Rides-in-London/default.aspx) | 东京选择 Hinomaru Kotsu 为法定运营与维护方，拟于 2026 年末试点；伦敦车辆取得牌照，计划在 Uber 牌照下试行。 | 两者初期均有车内安全员/驾驶员；牌照和运营协议不是已开展的无安全员服务。 |

截至 2026Q2，公司[季度披露](https://investor.uber.com/news-events/news/press-release-details/2026/Uber-Announces-Results-for-Second-Quarter-2026/default.aspx)和项目已归档的管理层材料称 Uber 渠道 AV 覆盖 **7 城**、年末目标最多 **15 城**，合作方有约 **120,000 辆承诺车辆**、未来数年 AV 相关股权/设施/采购资本承诺**超过 $10bn**；这是“在役／目标／承诺／未来资金”四种不同口径，详见[披露登记](../data/derived/2026-09-25/disclosures.csv)。[2026-08 伦敦公告](https://investor.uber.com/news-events/news/press-release-details/2026/Wayve-and-Uber-Move-a-Step-Closer-to-Autonomous-Rides-in-London/default.aspx)自称合作方超过 30 个，仍不能推导同城有 30 家可替换运力。所有这些公告都不能揭示结算费率、平台独立增量或资本投资回报。

### 3. “越多极化，越需要整合”的严格版本及反例

**正向链条（待验证）：**多技术栈＋多车厂＋多本地车队 → 单家 AV 在某些地区／时段供给不足，乘客跨多个 app 搜寻成本上升 → 能同时接人工车和多家 AV 的入口提升匹配率和每车有效利用率 → 车队愿意支付不超过其**可归因增量利润**的分销/运营费用 → Uber 在扣除人单蚕食和资本投入后取得正净贡献。东京需要持牌运营方、马德里采用三方分工、Zoox 愿意在自有 app 外另接 Uber，分别支持“协调有价值”的不同环节；**没有一个公告单独证明最后一步“Uber 获得持久净利润”**。特别是只有在同城、同 ODD、相近时段有独立供给时，多供应商才降低单一车队的议价力；全球签约数不能替代这一条件。

**反向链条也真实存在。** [Waymo 于 2026-02 披露](https://waymo.com/blog/2026/02/waymo-raises-usd16-billion-investment-round/) 2025 年 1,500 万次行程、当时每周逾 40 万次，且[2026-02 新城市](https://waymo.com/blog/2026/02/dallas-houston-san-antonio-orlando)继续通过 Waymo app 招募乘客：强势车队可以直接获取需求，不一定依赖 Uber。Zoox 明示双渠道。技术越多也可能推高用户切换、车队议价和价格竞争，Uber 的单量上升但每单佣金下降；本报告现有 M2 黄灯**不能归因于 AV**，却指明应优先检验哪条利润传导是否发生。竞争学术[研究简介](https://www.rhsmith.umd.edu/research/why-ubers-business-model-gives-it-edge-against-robotaxis-ride-hailing-race)也提醒：新供给降价可能吸引需求、延长等候并压低双方利润；不能把行业扩张等同价值捕获。

**决策检验：**若同城引入第二家独立车队后，Uber 可叫车覆盖/完单及合作车利用率提高，调整后每单净贡献与 Mobility 分部利润率不恶化，且第三方承担主要车辆资本，则“多极化有利于整合”得到支持。若 AV 城市数增加而自有 app 吃掉密集订单、Uber 抽成/利润率继续下行或资本承诺无法回收，则聚合层只是替车队承担营销和资金成本，切回 B/C 而非 A。逐城合同、渠道去重与订单反事实目前未公开，故该命题仍为**有边界的战略论证，未被实证证明**；不能机械上调 A 的权重或修改冻结价格。

## 附录

### A1 证据分层

| 身份 | 内容 | 来源 | 不能被当作 |
| --- | --- | --- | --- |
| 公开事实 | 2024Q3—2026Q2 集团与分部的 GB、营收、分部利润、FCF 等（346 格）；10-Q 地区营收；CPUC 的 Waymo 加州月度行程；2026-09-24 收盘价 | 冻结的 Uber IR 公告第 2—4 页、SEC 10-Q、CPUC 公开包、PRICE-0924；[派生数据](../data/derived/2026-09-25/segment-history.csv)已逐格对照原件 | 未来实际或逐城经营数据 |
| 公司陈述 | AV 上线城市与目标、资本承诺、合作车辆、成熟 AV 市场份额、美国前 20 城敞口、AV 利用率、业务模式影响、税率指引 | [披露登记](../data/derived/2026-09-25/disclosures.csv)，每条原文已对照所引页面 | 独立核实的事实 |
| 抓取时状态 | Waymo 服务城市与渠道（13 城自营、2 城经 Uber、17 城为下一站）；Uber 的 AV 城市页 | [渠道基线](../data/derived/2026-09-25/av-channel-events.csv) | 上线日期或历史运营序列 |
| 推导 | 2026E 起点（235.483bn）、分部利润占 GB、公司费用与调节项、预警指标、美国占比代理 | [P6](p6-investment-conditional.zh-CN.md) §2、[P7](p7-early-warning.zh-CN.md) §2 | 公司披露的单一科目 |
| 冻结规则 | INV-v1（门槛 10%；安全边际 10%，黄灯时 20%；不设权重；统一折现）；EW-v1 阈值 | [冻结记录](../data/derived/2026-09-25/inv-ew-v1-freeze.json) | 统计拟合出的最优阈值 |
| 研究假设 | A/B/C 的增速、利润率、AV 现金与永续增长；C 的夺取率 50%；税负路径；营运资本取 0 | P6 §3 | 管理层指引或概率 |
| 未知 | 抽成下行的原因；AV 对 Uber 抽成与份额的因果影响；Waymo 与 Uber 的真实结算；Uber 幻灯片未写明的 AV 运营方；Delivery Hero 成交后的净价值 | — | 默认为零 |

### A2 交叉验证：营收口径 DCF

项目早期另做过一版以营收为驱动的 DCF：以 TTM 营收 55.2bn 为起点，10.5% 折现，税负 24%，基准情景每股 $73.01。本报告改以 GB 为驱动，是因为 2026 年英国业务模式变化使营收跨期不可比（Mobility 收入利润率因此下降约 400bp）。B（$80.99）比这一版高约 $8，差异可以逐项对账：
- 抬高 B 的因素：起点更接近 2026 全年（约 +$7.0）；门槛率低 0.5pp（约 +$5.4）；税负按管理层现金税指引（约 +$2.5）。
- 部分被抵消：更保守的利润率路径，以及 AV 现金流出。

### A3 版本与复核

版本：
- **数据：**冻结包 2026-09-25（37 个来源、78 行）；派生数据 2026-09-25（346 格分部数据、24 条披露、47 行渠道基线）。
- **规则：**INV-v1、EW-v1（2026-09-26 冻结）。
- **报告：**P8-v2（2026-09-26）：在 P8-v1 的基础上，把集团层面的事后验收与城市因果识别移出结论（见 A5），并在 A4 补充抽成率读数的误差说明；数值未变。

复核命令：

```sh
python3 -m unittest -v test_phase1_scenarios test_phase2_group test_phase3_city test_phase4_valuation test_phase5_report test_phase6_investment test_phase7_warning test_phase8_report
python3 verify_readiness.py
```

P8 的对账检查确保两件事：本报告的数值和状态与代码输出一致；冻结记录中的参数、数据哈希和冻结时的输出没有被改动。检查通过只说明计算一致，不代表假设为真。

### A4 主要局限

- 终值占 EV 的 67%—74%，结论高度依赖长期利润率与增长。
- C 的冲击只计入美国前 20 城；美国占比用营收代理（含加拿大）；夺取率 50% 是纯假设。
- 抽成率的调整依赖公司所称「约 400bp」这一近似值，残差可能有 ±0.5pp 的误差。当前读数 −1.27pp 只比黄灯线（−1pp）低 0.27pp，落在这一误差之内：若英国业务模式的实际影响在约 427bp 以上，M2 就回到绿灯，只信 B 时的结论也随之从「观望」变为「值得」。因此 Q3 财报最先要确认的，是公司能否给出更精确的调整数。
- 预警以季度披露为主，存在约一个季度的滞后；Waymo 与 Uber 的逐城经济没有公开数据。
- Delivery Hero 收购（预计 2027 年下半年交割）不在情景之内，需单独评估。

### A5 考虑过、但未纳入结论的两项分析

研究初期还设计过两项检验，但它们所需的数据要么尚未发生、要么没有公开，因此不纳入本报告的结论；Q1、Q2 的答案不依赖它们。

**1. 集团层面的事后验收（R/G/V 三关）**

- **设计：**以 2025Q3—2026Q2 为基准，用之后四个季度的实际检验三件事：
  - R 集团韧性：滚动十二个月的 GB、GAAP 经营利润和经营现金流，是否有一项连续两季跌破其基准的 90%、80%、75%（依次对应）；
  - G 增长保持：季度 GB 是否连续两季低于预设路径的 95%，路径以 Q3 指引中点为起点，其后三季按同比外推；
  - V 价格支撑：基准估值不低于现价的 1.1 倍，且审慎估值不低于现价。
- **为什么没有纳入：**
  - R、G 要等实际财报：最早到 2026Q4 财报（约 2027 年 2 月）才可能判「失败」，判「通过」要等 2027Q2 财报（约 2027 年 8 月）。
  - V 的正式判定需要可辩护的参数上下界，以及估值日的实际股本与净现金，公开资料给不出来。早期按 V 规则算出的两档价值（基准 $73.01、审慎 $38.47）都低于各自门槛（$76.14、$69.22），与 Q1「现价没有足够安全边际」的方向一致；但审慎档同时压低现金流、又把折现率提高到 12%，存在双重惩罚，所以 Q1 改用统一 10% 折现的 A/B/C 情景和盈亏平衡权重。
- **本报告的替代做法：**集团指标是滞后信号，Mobility 的恶化可以被 Delivery 的增长掩盖一段时间。因此本报告用 Mobility 与 AV 专属的领先指标做预警（见 Q2），并给出 H1—H7，供每份财报发布后检验。

**2. 城市层面的因果识别（Austin／Atlanta）**

- **设计：**以 Waymo 经 Uber 运营的 Austin、Atlanta 为处理组，以 Waymo、Tesla 自营的城市为对照，估计「接入 Uber」对订单和利润的因果影响。为此搭建了 Uber、车队、直销三本账，并加上共享车辆小时约束：同一辆车不会被两个 app 重复计算，双方之间的结算款相互抵销。
- **为什么没有纳入：**这需要同城、同期、同一服务区的去重订单、实收价格、真实结算和车辆小时，以及可比的对照城市，这些都没有公开。Austin 与 Atlanta 都是合作城市，不能互为对照；加州监管公开数据的逐单时间和地点在抽查中被删节，而且只覆盖加州，不能移植到德州和佐治亚州。
- **保留的部分：**三本账可以作为管理层审查 AV 合同的工具。算例：假设两城共 175 辆车、每车每日 8 单，每个 AV 单平均替代半单人工单（每单贡献 $4），每车每年固定成本 $1,000，那么每个 AV 单至少要给 Uber 带来 $2.34 的净贡献才不亏。若每单实际贡献 $3，两城每年约为 Uber 带来 $0.34m 增量；即使永续，也只折合约 $0.002／股。这些是假设下的算例，不是实际费率，也不并入集团估值。
- **什么会改变这一点：**若出现可核实的同城对照数据或合同披露，可以重新开展这部分检验。
