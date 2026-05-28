# 量子密钥分发（QKD）相关文献｜arXiv 相关性排序

## 排序说明

arXiv 官方查询接口**不提供**按引用数、下载量或社交媒体指标的「流行度」排序。本仓库所用 MCP 检索工具仅支持：

- **相关性（relevance）**：与检索式的文本匹配程度；
- **日期（date）**：按提交／更新日期。

用户所称「流行度」在缺少外部文献计量数据源时，实践中常以 **全时段检索下的相关性排序** 近似：排在前列的条目往往包含短语匹配度高、在摘要与标题中反复讨论 **quantum key distribution** 的奠基性论文、安全性分析与协议变种，与社区「高频讨论／教学引用」存在一定重合。**本文档明确采用 `sort_by: relevance`，不设起始日期，覆盖 arXiv 全库，共 20 条。** 若需严格按引用数排序，应叠加 Semantic Scholar、OpenAlex 等接口单独建表。

## 检索参数（2026-05-07）

| 项目 | 取值 |
| --- | --- |
| 检索式 | `"quantum key distribution"`（短语） |
| 类别 | `quant-ph`，`cs.CR` |
| 排序 | `relevance`（相关性，近似高关注度） |
| 条数 | 20 |

## 本地 PDF

与本列表条目同版本的 PDF 若已存在于 `papers/PDF/`，下载脚本将**跳过**；否则追加保存。文件名取自 PDF URL 路径末段并加后缀 `.pdf`（例如 `quant-ph/0411004v4` → `0411004v4.pdf`）。

**例外：** 第 9 条 `0809.2252` 已被作者撤回，arXiv **不提供**该条目 PDF（HTTP 404）。仓库内改为存放同一批工作中发表于 *Phys. Rev. Lett.* 102, 110504 (2009) 的预印本 **`0809.2243v1.pdf`**（标题与 `0809.2252` 不同，主题为 de Finetti 表示与量子密码应用），供对照阅读。

---

## 文献列表（按相关性排序，序号 1 为检索排名第一）

### 1. arXiv:0903.3448（2009-03-20）

**标题：** Comment on "Quantum Key Distribution with Classical Bob"

**作者：** Yong-gang Tan, Hua Lu, Qing-yu Cai

**类别：** quant-ph

**摘要：** 对「经典 Bob」类双向 QKD 给出频移攻击评论，并指出该攻击思路也应纳入其他双向 QKD 协议的安全考量。

- 摘要页：https://arxiv.org/abs/0903.3448  
- PDF：https://arxiv.org/pdf/0903.3448v1  

---

### 2. arXiv:1804.07003（2018-04-19）

**标题：** Synchronization in Quantum Key Distribution Systems

**作者：** Anton Pljonkin, Konstantin Rumyantsev, Pradeep Kumar Singh

**类别：** quant-ph，cs.CR

**摘要：** 讨论 QKD 系统中同步过程的一般描述、相位编码双纤系统、探测器参数对同步帧检测的影响及同步算法仿真，并概述移除部分光辐射等信道攻击思路。

- 摘要页：https://arxiv.org/abs/1804.07003  
- PDF：https://arxiv.org/pdf/1804.07003v1  

---

### 3. arXiv:2212.13089（2022-12-26）

**标题：** New protocols for quantum key distribution with explicit upper and lower bound on secret key rate

**作者：** Arindam Dutta, Anirban Pathak

**类别：** quant-ph，cs.CR

**摘要：** 提出两类无需纠缠与理想单光子源的新 QKD 方案，分析对截获重发及一类集体攻击的安全性，给出密钥率上下界，并与 SARG04 等资源—效率权衡对比。

- 摘要页：https://arxiv.org/abs/2212.13089  
- PDF：https://arxiv.org/pdf/2212.13089v3  

---

### 4. arXiv:2109.14600（2021-09-29）

**标题：** Experimental quantum key distribution certified by Bell's theorem

**作者：** D. P. Nadlinger, P. Drmota, B. C. Nichol, G. Araneda, D. Main, R. Srinivas, D. M. Lucas, C. J. Ballance, K. Ivanov, E. Y-Z. Tan, P. Sekatski, R. L. Urbanke, R. Renner, N. Sangouard, J-D. Bancal

**类别：** quant-ph，cs.CR

**摘要：** 结合有限统计、纠错与隐私放大理论与离子阱事件就绪纠缠方案，实验实现由 Bell 定理认证、具备设备无关（Device-Independent）保证的完整 QKD 流程。

- 摘要页：https://arxiv.org/abs/2109.14600  
- PDF：https://arxiv.org/pdf/2109.14600v2  

---

### 5. arXiv:2210.01204（2022-10-03）

**标题：** Randomized ancillary qubit overcomes detector-control and intercept-resend hacking of quantum key distribution

**作者：** Salem F. Hegazy, Salah S. A. Obayya, Bahaa E. A. Saleh

**类别：** quant-ph

**摘要：** 在双向相位编码 QKD 中，通过 Bob 端对辅助偏振的自由随机化，使合法光子往返不受破坏而使窃听者的伪装态被路由至告警探测器，理论结合实验论证可有效对抗探测器控制与截获重发类攻击。

- 摘要页：https://arxiv.org/abs/2210.01204  
- PDF：https://arxiv.org/pdf/2210.01204v1  

---

### 6. arXiv:2311.00309（2023-11-01）

**标题：** Analysis for satellite-based high-dimensional extended B92 and high-dimensional BB84 quantum key distribution

**作者：** Arindam Dutta, Muskan, Subhashish Banerjee, Anirban Pathak

**类别：** quant-ph

**摘要：** 系统分析卫星链路下高维扩展 B92 与高维 BB84 的密钥率、QBER、天气与链路几何等因素，比较多维协议在上／下行场景的表现。

- 摘要页：https://arxiv.org/abs/2311.00309  
- PDF：https://arxiv.org/pdf/2311.00309v2  

---

### 7. arXiv:2406.04270（2024-06-06）

**标题：** Optimization of state parameters in displacement assisted photon subtracted measurement-device-independent quantum key distribution

**作者：** Chandan Kumar, Sarbani Chatterjee, Arvind

**类别：** quant-ph

**摘要：** 研究光子扣除与位移辅助的连续变量 MDI-QKD（CV-MDI-QKD）中 PSTMSC／PSTMSV 等资源态参数优化；结论指出在某些设定下光子扣除与位移未必优于常规 TMSV。

- 摘要页：https://arxiv.org/abs/2406.04270  
- PDF：https://arxiv.org/pdf/2406.04270v1  

---

### 8. arXiv:2406.04263（2024-06-06）

**标题：** No real advantage of photon subtraction and displacement in continuous variable measurement device independent quantum key distribution

**作者：** Chandan Kumar, Sarbani Chatterjee, Arvind

**类别：** quant-ph

**摘要：** 分析单光子扣除与位移对 CV-MDI-QKD 损耗容忍与密钥率的贡献，优化结果表明二者未必带来实质改进，呼吁重新审视非高斯操作在若干协议中的角色。

- 摘要页：https://arxiv.org/abs/2406.04263  
- PDF：https://arxiv.org/pdf/2406.04263v1  

---

### 9. arXiv:0809.2252（2008-09-12）

**标题：** Unconditional security of continuous-variable quantum key distribution

**作者：** Anthony Leverrier, Evgueni Karpov, Philippe Grangier, Nicolas J. Cerf

**类别：** quant-ph

**摘要：** 对基于信道损耗与超额噪声估计的 CV-QKD 方案建立无条件安全性：证明渐近意义上高斯攻击在相干攻击类中最优，并将此前针对集体攻击的密钥率界推广至一般相干攻击。

**状态说明：** 该稿已被作者在 arXiv **撤回**（证明路径存在缺陷），官方页面不再提供 PDF。无条件安全性后续由同主题工作完成并发表于 *Phys. Rev. Lett.* 102, 110504 (2009)，预印本为 **arXiv:0809.2243**。

- 摘要页（撤回条目）：https://arxiv.org/abs/0809.2252  
- 撤回稿 PDF：`0809.2252v3` **不可用**（404）  
- 推荐阅读（本地 PDF：`papers/PDF/0809.2243v1.pdf`）：https://arxiv.org/abs/0809.2243  

---

### 10. arXiv:0901.4646（2009-01-29）

**标题：** A Quantum Key Distribution Network Through Single Mode Optical Fiber

**作者：** Muhammad Mubashir Khan, Salahuddin Hyder, Mahmood K Pathan, Kashif H Sheikh

**类别：** cs.CR

**摘要：** 在约 25 km 单模光纤上给出 BB84 改进协议的实验密钥率与 QBER，并讨论大规模 QKD 网络设计及与经典网络融合思路。

- 摘要页：https://arxiv.org/abs/0901.4646  
- PDF：https://arxiv.org/pdf/0901.4646v1  

---

### 11. arXiv:quant-ph/0609065（2006-09-08）

**标题：** Hybrid Parallel Quantum Key Distribution Protocol

**作者：** Fabio Alencar Mendonca, Rubens Viana Ramos

**类别：** quant-ph

**摘要：** 将并行 QKD 与介观相干态物理加密结合，构造光学装置以提高「有用比特」传输率，宣称可比标准实现提升约四倍速率。

- 摘要页：https://arxiv.org/abs/quant-ph/0609065  
- PDF：https://arxiv.org/pdf/quant-ph/0609065v1  

---

### 12. arXiv:quant-ph/0505089（2005-05-12）

**标题：** Quantum key distribution with trusted quantum relay

**作者：** H. Bechmann-Pasquinucci, A. Pasquinucci

**类别：** quant-ph，cs.CR，cs.NI

**摘要：** 引入可信量子中继将 QKD 链路拼接为网络基本单元，思路与截获—重发思想相关，可扩展至多用户场景且无需纠缠。

- 摘要页：https://arxiv.org/abs/quant-ph/0505089  
- PDF：https://arxiv.org/pdf/quant-ph/0505089v1  

---

### 13. arXiv:quant-ph/0609164（2006-09-21）

**标题：** Quantum Key Distribution with Screening and Analyzing

**作者：** Won-Ho Kye

**类别：** quant-ph

**摘要：** 提出利用筛选角与分析探测器以察觉窃听者存在的 QKD 改进方案，并讨论对冒充攻击与木马攻击等的安全性。

- 摘要页：https://arxiv.org/abs/quant-ph/0609164  
- PDF：https://arxiv.org/pdf/quant-ph/0609164v3  

---

### 14. arXiv:quant-ph/0411004（2004-10-31）

**标题：** Decoy State Quantum Key Distribution

**作者：** Hoi-Kwong Lo, Xiongfeng Ma, Kai Chen

**类别：** quant-ph

**摘要：** 提出诱骗态（Decoy-State）方法检测光子数分流攻击，在基本不改变实验硬件的前提下提升弱相干脉冲 BB84 类实验的安全性界限，属 QKD 里程碑工作之一。

- 摘要页：https://arxiv.org/abs/quant-ph/0411004  
- PDF：https://arxiv.org/pdf/quant-ph/0411004v4  

---

### 15. arXiv:1012.3878（2010-12-17）

**标题：** Device-independent quantum key distribution

**作者：** Esther Hänggi

**类别：** quant-ph，cs.CR

**摘要：** 学位论文性质综述：在非信号性 adversary 与量子 adversary 两类设定下讨论附加条件时的设备无关 QKD 安全性证明框架及应用。

- 摘要页：https://arxiv.org/abs/1012.3878  
- PDF：https://arxiv.org/pdf/1012.3878v1  

---

### 16. arXiv:2212.01876（2022-12-04）

**标题：** Passive continuous variable quantum key distribution

**作者：** Chenyang Li, Chengqiu Hu, Wenyuan Wang, Rong Wang, Hoi-Kwong Lo

**类别：** quant-ph

**摘要：** 提出被动源 CV-QKD 一般框架，论证被动源与离散调制 CV-QKD（DMCV）适配良好，经相空间重映射可与主动调制方案达到相同密钥率并削弱源端侧信道。

- 摘要页：https://arxiv.org/abs/2212.01876  
- PDF：https://arxiv.org/pdf/2212.01876v1  

---

### 17. arXiv:2511.18818（2025-11-24）

**标题：** Quantum Key Distribution Based on Systematic Polar Coding

**作者：** Georgi Bebrov

**类别：** quant-ph

**摘要：** 将系统极化码（Systematic Polar Coding）与 QKD 结合，在有限规模与低误码信道假设下报告相对 BB84、eBB84 更高的密钥率。

- 摘要页：https://arxiv.org/abs/2511.18818  
- PDF：https://arxiv.org/pdf/2511.18818v1  

---

### 18. arXiv:1710.07979（2017-10-22）

**标题：** Quantum key distribution with quantum walks

**作者：** Chrysoula Vlachou, Walter Krawec, Paulo Mateus, Nikola Paunkovic, Andre Souto

**类别：** quant-ph

**摘要：** 利用量子行走构造新型 QKD 方案，包含针对完全中间人攻击的校验流程、单向协议安全性证明及半量子变种。

- 摘要页：https://arxiv.org/abs/1710.07979  
- PDF：https://arxiv.org/pdf/1710.07979v2  

---

### 19. arXiv:2512.10351（2025-12-11）

**标题：** On the Optimality of a Quantum Key Distribution

**作者：** Georgi Bebrov

**类别：** quant-ph

**摘要：** 引入渐近意义下「最优性」度量以刻画 QKD 模型是否达到效率极限，并讨论达到最优的实现条件及 BB84、孪场（Twin-Field）类协议的最优版本。

- 摘要页：https://arxiv.org/abs/2512.10351  
- PDF：https://arxiv.org/pdf/2512.10351v1  

---

### 20. arXiv:1112.3439（2011-12-15）

**标题：** Microwave Photonics Parallel Quantum Key Distribution

**作者：** Jose Mora, Antonio Ruiz-Alba, Waldimar Amaya, Alfonso Martinez, Victor Garcia-Munoz, David Calvo, Jose Capmany

**类别：** quant-ph，physics.optics

**摘要：** 将微波光子学复用引入 BB84 强参考光系统，实验演示子载波与波分双域复用的四独立信道 QKD（约 11 km，每信道约 10 kb/s，QBER 小于约 2%）。

- 摘要页：https://arxiv.org/abs/1112.3439  
- PDF：https://arxiv.org/pdf/1112.3439v1  

---

## 与「日期排序」索引的关系

若需按投稿时间追踪前沿动态，请参阅同目录下 **`量子密钥分发-arXiv-近期文献.md`**（按日期从新到旧，含 2025 年起一批条目）。两套列表重叠度有限，可互为补充。
