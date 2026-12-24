# 全文阅读记录：升级失败研究（SOSP'21）— 2026-12-11

**阅读范围**：`/tmp/agent-repair-literature-20261211/DUPTester.txt`，**952 行全文读完**（摘要、§1–§9、表 1–6、致谢与参考文献头部）。
论文：Zhang, Yang, Jin, Sethi, Rodrigues, Lu, Yuan，*Understanding and Detecting Software Upgrade Failures in Distributed Systems*，SOSP '21。

> **这篇是本项目被反复列为「未读」却最承重的一篇。读完的结论是：我原来的一个核心主张是错的。纠正之后，定位反而更硬。**

---

## 1. 它到底做了什么

| 项 | 内容 |
|---|---|
| 对象 | **123 个真实升级失败**，来自 8 个广泛使用的分布式系统（Cassandra 44、HDFS 38、HBase 13、Mesos 8、Yarn 8、Kafka 7、ZooKeeper 4、MapReduce 1） |
| 选样 | issue tracker 中已解决且有效的问题；2018 年前按标题含 "upgrade" 检索，2018 年后按全文含 "upgrade"；逐轮随机抽样 + 人工剔除非升级失败；MapReduce、Mesos、Yarn、ZooKeeper 已穷尽 |
| 标注 | **每个失败至少两人独立检查**，统一书面分类方法，分歧讨论至共识 |
| 产出 | 严重性、根因、触发条件、**以及修复策略**的研究；外加测试框架（找到 20 个新失败）与静态检查器（找到 878 个不兼容） |

**关键数字（我已逐条核对原文）**

- **63% 的升级缺陷在版本发布前没有被发现**（112 个有版本信息的里，只有 42 个发布前被抓住）—— Fable 引的这个数是对的
- **约 2/3 的升级失败由两个版本之间不兼容的交互造成**；其中 **60% 经由持久数据、40% 经由网络消息**
- 不兼容里 **约 2/3 是语法差异、1/3 是语义差异**
- **超过 80% 的失败可由两个连续的大/小版本触发**，另外 9% 由相隔两个版本触发
- **超过 70% 可由系统已有的压力测试或单元测试在升级场景下触发**
- **接近 90% 是确定性的**，不需要特殊时序
- 38% 被标为最高严重级（非升级失败只有 10%）；67% 影响全部或多数用户

---

## 2. 致命发现：它**确实**研究了「修复挂在什么条件上」

摘要原话就写了研究 **"fix strategies"**。具体在 §4.1：

**§4.1.1（语法不兼容）两种修复策略，一种有条件、一种无条件：**
> "These problems are fixed by either **checking the version and rejecting the received data** (as in CASSANDRA-4195), or **implementing a correct deserialization function**"

并给出防御性实践：
> "A good defensive practice is to **insert version IDs in any data that is written to storage or sent over network and always check the version ID in the deserialization function**."

**§4.1.2 Finding 8：**
> **"Close to two thirds of data semantics incompatibilities are caused by incomplete version checking and handling."**
（表 3 里 "incomplete version handling" = 16 例）

> "Incorporating a version identifier, typically an integer number, in the data being exchanged and checking it during deserialization is **a common strategy** to avoid cross-version incompatibility. However, **it is difficult to conduct proper version handling**."

**而且方法和我一样：**
> "We summarize the following lessons and good-practice suggestions about how to properly conduct version checking and version handling **by studying developers' patches and discussions**."

**它给出的四条经验，逐条就是「条件该怎么设计」：**

1. **每个版本的源码都应有自己独立的版本标识**（KAFKA-10173 就是改了数据格式却没改标识）
2. **连续标识之间要留足空间**（CASSANDRA-5102 开发者原话：*"there's no space between VERSION_117 and VERSION_12"*）
3. **每个版本标识应映射到解析逻辑所支持的一组特性** —— HDFS-1936。原文：
   > "it is hard to keep track of the semantic meaning of each version identifier and handle each version identifier differently in the parsing logic. Instead, developers propose to **decouple supported features in the deserialization function using feature sets** and each version identifier can be mapped to a set of such features."
   → **这正是「从按身份判断迁移到按能力判断」，而且已经被推荐过了。**
4. **版本标识应出现在所有可能跨版本交换的消息里** —— CASSANDRA-6678。原文：
   > "The fix to this problem is to simply **add the version ID into the gossip message**, so that version checking can be easily conducted."
   → **这正是「按消息来源」那个键 —— 往 payload 里加来源标记，也已经被推荐过了。**

> ### 所以：我的五个键里，**至少两个（按能力表、按消息来源）在 SOSP'21 已被作为推荐实践提出，而且是从开发者的补丁里总结出来的。**
>
> **「没有人研究过修复挂在什么条件上」这句话，在版本对那个设定里是错的。必须撤回。**

---

## 3. 但差异是真的，而且现在更锋利 —— 因为它来自论文自己的前提

### 差异一（最硬）：它那四条经验里有三条**要求你拥有标识空间**，而外壳不拥有

| 它的经验 | 外壳能不能做到 |
|---|---|
| 1. 每个版本都有独立标识 | **不能。** 你无法要求第三方服务商给自己编号 |
| 2. 连续标识之间留空间 | **不能。** 服务商标识不是你发的，也不是有序的 |
| 4. 所有跨版本消息都带版本标识 | **不能。** 你无法要求对方在它生成的内容里盖上一个你能查的来源标记 |
| 3. 标识映射到特性集合 | **只有这一条可迁移** |

→ **四条推荐实践里有三条在我们的设定里根本不可用。** 这不是我说的，这是从它们各自的前提直接推出来的。

### 差异二：它唯一可迁移的那条经验，在我们的设定里已被试过，而且结果有意思

经验 3（标识映射到特性集合）就是「共享能力表」。而在我们这些仓库里它**被提议过四次、落地一次**，并且**有一次那张外化的表把错误默认值传播得比它所取代的手写分支更快**（goose 的 live catalog 把一个能力值推成某个角色设定，直接造成某服务商 400，修复是两行逐路由覆盖而不是改表）。

> **这是对 SOSP'21 那条推荐的一次直接实证检验，而且是在它的前提不成立的设定里做的。** 这比「没人研究过」强得多。

### 差异三：它的核心可行性结论依赖版本有序，而服务商标识无序

它的 Finding 9 是整篇的省力关键：
> "instead of enumerating O(N²) version combinations, one only needs to test the **O(N) combinations of consecutive versions** to expose a vast majority (over 80%) of the upgrade failures."

**这个降维依赖「版本是全序的、由一个厂家顺序发布的」。** 服务商标识**没有这个序** —— 没有「连续的两家」这种东西，而且新服务商每月在增加。
→ **所以它那个 O(N²)→O(N) 的省力办法在我们这里不可用。** 这是整个项目里最锋利的一条结构性差异，而且**出自论文自己**。

### 差异四：它给的是处方，不是分布；而且不往后追

- 它的「fix strategies」是**好实践建议**，**不是**「实际的修复各挂在什么条件上」的测量分布
- 它**不追踪**修复合并之后的命运：没有键的迁移、没有逆转率、没有「修 A 坏 B」的链
- 它的研究单位是**失败**，不是**修复**

→ 我们测的是**分布 + 迁移 + 命运**，这三样它都没有。

### 差异五：它自己承认的局限正好是我们的入口

§5.3 原文，讲这 8 个系统里有 4 个已经有升级测试脚本却没用：
> "The percentage of upgrade failures that are caught-after-release in these four systems are actually **not smaller** than other systems. In fact, **Cassandra has close to 80% of upgrade failures caught-after-release, the highest among all systems**"

以及开发者原话：
> CASSANDRA-10822: *"Our coverage of upgrade scenario is really bad (as exemplified by this) and we need to fix that ASAP."*
> KAFKA-10173: *"I've also just discovered that our system test that covers application upgrades had suffered an oversight that made it skip these versions."*

→ **「有测试脚本却不降低漏检率」这个现象它观察到了但没解释。** 我们问的「测试与修复的条件是否对应」正是一个候选解释。

---

## 4. 必须改的地方

| 位置 | 原来怎么写 | 改成 |
|---|---|---|
| v4 §3.3 | 「不声称『单位是一个对』是新的」 | **不够**。还要撤回「没人研究过修复挂在什么条件上」，并明确承认经验 3 与 4 已被提出 |
| v4 §4.1 升级测试那一行 | 「它是『一个对是单位』的经典先例」 | 改为：**它同时是「修复条件设计」的先例**，给了四条经验，其中两条对应我们的两个键 |
| v4 §4.2 对比表 | 升级测试那一行「修复挂在哪个键上」列为「–」 | **改为「部分」** —— 它给了处方，只是没给分布与命运 |
| v4 §4.3 差异 | 两条（上游是一群且无序；候选键集合不同） | **第二条要收窄**：候选键集合不是「不同」，而是**它推荐的四条里三条在我们这里不可用，因为我们不拥有标识空间**；并补上**第三条：它的 O(N²)→O(N) 降维依赖版本有序，服务商无序** |
| 新增 | — | 把「能力表被提议四次、落地一次、一次反噬」写成**对它经验 3 的直接实证检验** |

---

## 5. 一句话

> **升级失败那篇研究了「跨版本交互该怎么管」，并从开发者补丁里总结出四条关于条件设计的经验。
> 它的四条经验里有三条要求项目拥有标识空间；外壳不拥有。
> 它的省力关键依赖版本全序；服务商标识无序。
> 它给处方、不给分布，也不追修复的命运。
> 我们测的是：当你必须管理跨实现的交互、却既不拥有标识也没有序关系时，实际的修复挂在什么条件上、这个条件怎么迁移、以及后来怎么样。**
