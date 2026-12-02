# 第 1 次课授课大纲：从生信数据到 Web 服务 —— 数据层设计与全局请求链路

- **课时长度**：60 分钟
- **面向对象**：已完成 20 小时课前自学与本机 `starter` 环境搭建的前后端零基础学员
- **核心目标**：
  1. 理解原始生信文件（Ensembl FASTA / GTF）是如何清洗、建模并导入关系型数据库（MySQL）的。
  2. 掌握图形化数据库工具 **Navicat** 的基本使用，并在 Navicat 中看懂 `chrom_table` 与 `gene_table` 的表结构设计（内部整型主键 vs 生物学 ID、索引、MyISAM 引擎与导入后校验）。
  3. 建立“浏览器（5173）↔ Vite 代理 ↔ Spring Boot 后端（8080）↔ MySQL（3306）”三端全局架构认知，并能用浏览器 F12 `Network` 面板独立追踪每一次 HTTP 请求与 JSON 响应。

---

## 课堂时间分配总览

| 阶段 | 时间 | 教学环节 | 依托的核心文件 / 工具 |
|---|---|---|---|
| **环节一** | 00:00 - 00:10 (10 min) | 课程导入：为什么生信数据需要做成 Web 数据库？ | `README.md`, `database/DATA_SOURCE.md`, `docs/ensembl-workflow.md` |
| **环节二** | 00:10 - 00:30 (20 min) | 数据层设计精讲与 Navicat 实操：两张表、主键规范与 SQL 校验 | Navicat, `database/schema.sql`, `docs/data-dictionary.md`, `database/verify.sql` |
| **环节三** | 00:30 - 00:42 (12 min) | 全局架构与 HTTP 接口契约 | `docs/api.md`, `docs/environment.md` |
| **环节四** | 00:42 - 00:57 (15 min) | 现场演示：用浏览器 F12 追踪 `starter` 版完整请求链路 | `lessons/request-walkthrough.md`, 浏览器 DevTools |
| **环节五** | 00:57 - 01:00 (03 min) | 课堂小结与课后观察任务 | — |

---

## 详细授课脚本与讲义

### 环节一：课程导入 —— 为什么生信数据需要做成 Web 数据库？（10 分钟）

#### 1. 痛点对比（3 分钟）
- **传统生信交付方式**：给合作者发一个几百 MB 甚至几个 GB 的 Ensembl `.gtf.gz` 和 `.fa.gz` 文件。非编程人员无法直接打开，用 Excel 打开会卡死，想按染色体或基因名查一个坐标极其困难。
- **Web 数据库交付方式**：把清洗好的结构化注释存进 MySQL，通过后端 API 提供毫秒级的分页与检索，前端浏览器打开网址即可点选染色体、翻页、查看基因详情弹窗。

#### 2. `bioinfo_database_demo` 的真实数据来源与入库流水线（7 分钟）
- 打开 [`database/DATA_SOURCE.md`](../database/DATA_SOURCE.md) 与 [`docs/ensembl-workflow.md`](../docs/ensembl-workflow.md) 展示数据血缘：
  - **数据版本**：Ensembl release 116，人类参考基因组 **Homo sapiens GRCh38.p14**。
  - **教学裁剪范围**：为了让大家笔记本电脑能秒级导入，只截取了 **1 号染色体（`1`）和 2 号染色体（`2`）** 的 `feature == "gene"` 记录。
  - **数据规模**：
    - `chrom_table`：2 条染色体记录（chr1 长度 `248,956,422` bp，chr2 长度 `242,193,529` bp，由真实 FASTA 序列统计得出）。
    - `gene_table`：共 **12,795** 条真实基因（chr1 `7,108` 条，chr2 `5,687` 条）。
  - **离线构建思想**（点出工程原则）：`scripts/build-ensembl-demo.py` 在开发阶段把原始 GTF/FASTA 解析转换成标准的 `database/seed.sql`；Web 服务运行时**只查 MySQL**，绝不去实时解析 GTF 大文件。

---

### 环节二：数据层设计精讲与 Navicat 实操 —— 两张表、主键规范与 SQL 校验（20 分钟）

#### 1. 认识数据库软件 Navicat 并查看表结构（10 分钟）
首先用 3 分钟向零基础同学演示 **Navicat** 的核心操作，并对照 [`database/schema.sql`](../database/schema.sql) 和 [`docs/data-dictionary.md`](../docs/data-dictionary.md) 拆解表结构：

- **Navicat 四大高频操作演示**：
  1. **连接管理**：左上角「连接」→「MySQL」，主机填 `127.0.0.1`、端口 `3306`、账号 `bioinfo_demo`（或 `root`），双击展开 `bioinfo_database_demo` 库。
  2. **浏览表数据**：双击 `chrom_table` 和 `gene_table`，像看 Excel 表格一样直观看到行与列；注意观察底部状态栏的分页器，以及表中浅灰色的 `(Null)` 值。
  3. **查看表设计（右键 `gene_table` →「设计表 / Design Table」）**：
     - **「字段 (Fields)」标签页**：直观看到 9 个字段的名称、类型（`INT`、`VARCHAR`、`BIGINT`、`CHAR`）、是否允许为空（`不是 null` 勾选框）以及 `gene_id_int_pk` 旁边的小钥匙图标（主键）。
     - **「索引 (Indexes)」标签页**：看到 `uk_species_gene`（Unique 唯一索引）和 `idx_species_chrom_pk`（Normal 联合索引）。
     - **「选项 (Options)」标签页**：看到引擎 `MyISAM` 与字符集 `utf8mb4`。
  4. **执行 SQL 文件与新建查询**：右键数据库名点「运行 SQL 文件...」用于批量导入 `.sql`；顶部点击「查询」→「新建查询」用于手写和调试 `SELECT` 语句。

对照 `database/schema.sql` 的建表语句：

```sql
CREATE TABLE IF NOT EXISTS chrom_table (
  species_id INT NOT NULL,
  chrom VARCHAR(32) NOT NULL,
  length BIGINT NOT NULL,
  PRIMARY KEY(species_id, chrom)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS gene_table (
  gene_id_int_pk INT NOT NULL,
  gene_id VARCHAR(128) NOT NULL,
  gene_name VARCHAR(128) NULL,
  species_id INT NOT NULL,
  chrom VARCHAR(32) NOT NULL,
  `start` BIGINT NOT NULL,
  `end` BIGINT NOT NULL,
  strand CHAR(1) NOT NULL,
  biotype VARCHAR(128) NULL,
  PRIMARY KEY(gene_id_int_pk),
  UNIQUE KEY uk_species_gene(species_id, gene_id),
  KEY idx_species_chrom_pk(species_id, chrom, gene_id_int_pk)
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

**课堂必须讲透的 5 个数据库设计要点**：
1. **为什么要区分 `gene_id_int_pk`（内部整型主键）和 `gene_id`（`ENSG...` 生物学 ID）？**
   - `gene_id` 是外部生物学标识符（字符串，如 `ENSG00000223972`），而 `gene_id_int_pk` 是导入时按稳定顺序生成的 `1 ~ 12795` 连续整数主键。
   - 整型主键在分页排序（`ORDER BY gene_id_int_pk`）和详情接口路径（`/api/genome/genes/{genePk}`）中性能更好、URL 更干净，且能避免外部 ID 格式变动或带特殊字符带来的路由问题。**两者绝对不可混用！**
2. **为什么 `gene_name` 和 `biotype` 允许为 `NULL`，而其他字段都是 `NOT NULL`？**
   - 在 Navicat 里双击打开 `gene_table` 往下翻，很快就能看到真实 GTF 注释中，很多非编码基因或新预测基因只有 `gene_id`，`gene_name` 显示为 `(Null)`。建表时必须尊重真实生信数据的缺失情况，并在后续写 SQL 搜索时用 `COALESCE(gene_name, '')` 小心处理 `NULL`。
3. **为什么 `start` 和 `end` 要用 `BIGINT` 且加反引号 `` `start` ``？**
   - 人类 1 号染色体长度超过 2.48 亿，未来泛基因组或拼接坐标可能更大，用 `BIGINT` 更稳妥（且注意 GTF 是 **1-based 闭区间** 坐标）。加反引号是因为 `start` / `end` 容易与 SQL 保留关键字冲突。
4. **联合索引 `idx_species_chrom_pk(species_id, chrom, gene_id_int_pk)` 有什么用？**
   - 页面最常用的查询是：`WHERE species_id = 1 AND chrom = '1' ORDER BY gene_id_int_pk`。这个联合索引直接覆盖了“按物种+染色体过滤并按主键升序分页”，避免全表扫描与文件排序。
5. **为什么用 `ENGINE=MyISAM` 且必须跑 `verify.sql`？**
   - 本教学库使用 `MyISAM` 引擎。`MyISAM` **不执行外键约束**，也不支持事务回滚，`(species_id, chrom)` 只是逻辑关联。因此数据导入后，**必须**用校验脚本检查是否有孤儿基因、坐标反转或重复 ID。

#### 2. 在 Navicat「新建查询」中现场演示 `database/verify.sql` 与业务查询 SQL（10 分钟）
在 Navicat 中点击「查询」→「新建查询」，带学生打开并运行 [`database/verify.sql`](../database/verify.sql)（点击「运行」后，下方会同时生成 **9 个结果标签页**：「结果 1 ~ 8」的最后一列 `*_check` 均输出 `'PASS'`，「结果 9」检查重复 `gene_id` 返回 **0 行空表**即表示无重复、全部通过），现场拆解课前自学时大家可能觉得陌生的 2 个 SQL 质控简写技巧：
- **带读技巧 1：`SUM(条件)` 是什么意思？**
  - 例如第 4 行的 `SUM(chrom='1') AS observed_chr1`：在 MySQL 中，条件表达式 `chrom='1'` 成立时值为 `1`，不成立时值为 `0`。对其直接 `SUM(...)` 求和，就能在不写 `WHERE` 的情况下，在一条 `SELECT` 里同时统计出 chr1 的行数（`7108`）和 chr2 的行数（`5687`）！
- **带读技巧 2：`IF(条件, 'PASS', 'FAIL')` 与 `CASE ... WHEN ... END`**：
  - 当观测值等于期望值（如 `COUNT(*)=12795`）时直接输出字符串 `'PASS'`，否则输出 `'FAIL'`，让导入质控结果一目了然。
- 依次核对 `verify.sql` 的业务检查项：
  - 检查染色体条数（2 条）与 FASTA 长度是否吻合。
  - 检查基因总数（`12795` = `7108` + `5687`）。
  - 检查是否存在 `LEFT JOIN chrom_table WHERE c.chrom IS NULL` 的孤儿基因。
  - 检查是否存在 `start < 1` 或 `end < start` 或 `end > c.length` 的非法坐标。

接着在 Navicat 查询窗口现场执行项目中实际用到的 **3 条核心业务 SQL**（让学生提前眼熟第 2 次课会在 `GenomeMapper.xml` 里见到的语句）：
1. **查染色体列表并实时统计基因数**：
   ```sql
   SELECT c.species_id, c.chrom, c.length, COUNT(g.gene_id_int_pk) AS gene_count
   FROM chrom_table c
   LEFT JOIN gene_table g ON g.species_id = c.species_id AND g.chrom = c.chrom
   WHERE c.species_id = 1
   GROUP BY c.species_id, c.chrom, c.length
   ORDER BY c.chrom;
   ```
2. **按染色体分页查基因列表（第 1 页前 10 条）**：
   ```sql
   SELECT gene_id_int_pk, gene_id, gene_name, species_id, chrom, `start`, `end`, strand, biotype
   FROM gene_table
   WHERE species_id = 1 AND chrom = '1'
   ORDER BY gene_id_int_pk
   LIMIT 0, 10;
   ```
3. **按内部主键查单条基因详情**：
   ```sql
   SELECT gene_id_int_pk, gene_id, gene_name, species_id, chrom, `start`, `end`, strand, biotype
   FROM gene_table
   WHERE gene_id_int_pk = 1 AND species_id = 1;
   ```

---

### 环节三：全局架构与 HTTP 接口契约（12 分钟）

#### 1. 画出一张三端运行拓扑图（5 分钟）
在黑板或投屏上向学生明确本机运行的 3 个独立进程：

```text
[ 浏览器页面 ]  http://localhost:5173/
      │
      │ 1. 前端只发同源相对请求：GET /api/genome/genes/page?chrom=1&currentPage=1
      ▼
[ Vite 开发服务器 (端口 5173) ]
      │
      │ 2. vite.config.js 代理转发 (/api -> http://127.0.0.1:8080/api)
      ▼
[ Spring Boot 后端 (端口 8080, context-path: /api) ]
      │
      │ 3. JDBC / MyBatis 执行 SQL 查询
      ▼
[ MySQL 8.0 数据库 (127.0.0.1:3306 / bioinfo_database_demo) ]
```

#### 2. 精读 `docs/api.md` 接口契约（7 分钟）
打开 [`docs/api.md`](../docs/api.md)，告诉学生：**前后端之所以能分工开发，全靠事先约定好的“接口契约”**。
- 逐一过一遍 4 个 GET 接口：
  1. `GET /api/health/live`：仅证明 Web 服务可响应，**不访问数据库**（返回 UP 不代表 MySQL 连上了）。
  2. `GET /api/genome/chromosomes?species_id=1`：返回染色体下拉框所需的数组（含 `gene_count`）。
  3. `GET /api/genome/genes/page`：核心分页接口，接收 `species_id`、`chrom`、`currentPage`、`pageSize`（`solution` 版多一个 `keyword`），返回 `{ totalNumber, currentPage, pageSize, geneList }`。
  4. `GET /api/genome/genes/{genePk}`：点“详情”按钮时调用，传内部整型主键 `gene_id_int_pk`。
- 强调错误码契约：
  - `400 INVALID_ARGUMENT`（比如传了 `chrom=3` 或 `pageSize=999`）
  - `404 GENE_NOT_FOUND`（比如查 `genes/999999`）
  - `503 DATABASE_UNAVAILABLE`（比如 MySQL 没启动或密码配错）

---

### 环节四：现场演示 —— 用浏览器 F12 追踪 `starter` 版完整请求链路（15 分钟）

依托 [`lessons/request-walkthrough.md`](request-walkthrough.md)，讲师带着学生同步操作：

1. **确认 `starter` 前后端已启动**，打开浏览器访问 `http://localhost:5173/`。
2. **按 `F12` 打开开发者工具 → 切换到 `Network`（网络）面板 → 勾选 `Fetch/XHR`**。
3. **动作 1：刷新页面，观察初始化请求**
   - 引导学生看到页面一打开就自动发出了两条请求（下节课讲 `GenomePage.vue` 的 `onMounted(init)` 时会揭晓这两条请求是怎么在页面加载瞬间触发的）：
     - `chromosomes?species_id=1`（状态码 `200`，点开 `Preview`/`Response` 看返回的 2 条染色体 JSON，跟刚才在 Navicat 里跑第 1 条业务 SQL 的结果一模一样！）。
     - `page?species_id=1&currentPage=1&pageSize=10`（状态码 `200`，看到 `totalNumber: 12795` 以及 `geneList` 里的 10 条基因对象）。
4. **动作 2：在下拉框选择染色体 `2（5687）`，点击“查询”按钮**
   - 在 `Network` 面板点开新发出的请求：
     - 看 `Headers` → `Request URL`：`http://localhost:5173/api/genome/genes/page?species_id=1&chrom=2&currentPage=1&pageSize=10`
     - 看 `Payload`（参数）与 `Preview`（返回 `totalNumber: 5687`，且第一条基因的 `chrom` 变成了 `"2"`，`gene_id_int_pk` 从 `7109` 开始）。
5. **动作 3：点击“下一页”，再点击第一行基因右侧的“详情”按钮**
   - 观察翻页请求 `currentPage=2`。
   - 观察详情请求 `GET /api/genome/genes/7119`，对应页面弹出的 `GeneDetailDialog` 弹窗内容。
6. **动作 4：故意在浏览器地址栏测试错误契约**
   - 直接访问 `http://127.0.0.1:8080/api/genome/genes/page?chrom=99` → 观察返回的 400 JSON：`{"code":"INVALID_ARGUMENT","message":"chrom must be 1 or 2"}`。
   - 直接访问 `http://127.0.0.1:8080/api/genome/genes/999999` → 观察返回的 404 JSON：`{"code":"GENE_NOT_FOUND","message":"Gene not found"}`。

---

### 环节五：课堂小结与课后观察任务（3 分钟）

- **一句话总结本节课**：生信原始 GTF/FASTA 经脚本清洗入库为 `chrom_table` 和 `gene_table`（我们用 Navicat 就能直观查看表结构与运行 SQL）；用户在网页上的每一次点击，本质上都是通过 HTTP 向后端发送查询参数，后端去 MySQL 执行一条 `SELECT` 语句并把结果打包成 JSON 返回。
- **课后 10 分钟小任务（为第 2 次课预热）**：
  - 打开 [`lessons/request-walkthrough.md`](request-walkthrough.md) 的第 1 ~ 6 步，在编辑器（VS Code / IDEA）里依次点开文中提到的 6 个源码文件，看看刚刚在浏览器 `Network` 和 Navicat 查询结果里看到的字段，在代码里长什么样。
