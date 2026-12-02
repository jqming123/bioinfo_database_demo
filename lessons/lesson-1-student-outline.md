# 第 1 次课学生大纲：从生信数据到 Web 服务 —— 数据层设计与全局请求链路

- **课时长度**：60 分钟
- **适用对象**：已完成课前自学与本机 `starter` 环境搭建的同学（见 [课前自学指导手册](pre-class-study-guide.md)）
- **使用版本**：本节课全程使用 `starter/` 版
- **本课学习目标**：
  1. 理解真实 Ensembl 原始文件（FASTA / GTF）是如何离线清洗建模并导入 MySQL 的。
  2. 学会用 **Navicat** 查看 `chrom_table` 与 `gene_table` 的表结构、索引与数据，并理解导入后 SQL 质控的意义。
  3. 建立“浏览器（5173）↔ Vite 代理 ↔ Spring Boot 后端（8080）↔ MySQL（3306）”的三端全局架构认知。
  4. 能看懂 [HTTP 接口说明](../docs/api.md)，并独立使用浏览器 `F12 -> Network` 面板追踪每次查询的请求 URL、参数、状态码和 JSON 响应。

---

## 课前确认清单

上课前请确认你已完成以下准备（遇到报错可查 [常见问题](troubleshooting.md)）：

- [ ] 本机 MySQL 已导入 `bioinfo_database_demo` 库，且执行 `database/verify.sql` 前 8 个结果页均为 `PASS`、第 9 个结果页为空表。
- [ ] 已安装并能用 **Navicat**（或 MySQL 命令行）连接 `127.0.0.1:3306`。
- [ ] 在仓库根目录已能正常启动 `starter` 后端（`8080`）和前端（`5173`），浏览器可打开 `http://localhost:5173/`。

---

## 课堂内容大纲

| 阶段 | 预计时间 | 学习主题 | 随堂查阅文件 / 工具 |
|---|---|---|---|
| **模块一** | 10 min | 为什么生信注释要做成 Web 数据库？了解真实数据来源与离线入库流程 | [`README.md`](../README.md), [`database/DATA_SOURCE.md`](../database/DATA_SOURCE.md), [`docs/ensembl-workflow.md`](../docs/ensembl-workflow.md) |
| **模块二** | 20 min | 数据层设计与 Navicat 实操：读懂两张表、主键/索引规范与 SQL 校验 | Navicat, [`database/schema.sql`](../database/schema.sql), [`docs/data-dictionary.md`](../docs/data-dictionary.md), [`database/verify.sql`](../database/verify.sql) |
| **模块三** | 12 min | 三端运行架构与 HTTP 接口契约 | [`docs/api.md`](../docs/api.md), [`docs/environment.md`](../docs/environment.md) |
| **模块四** | 15 min | 随堂实操：用浏览器 `F12 -> Network` 追踪 `starter` 完整请求链路 | [`lessons/request-walkthrough.md`](request-walkthrough.md), 浏览器 DevTools |
| **模块五** | 03 min | 本课小结与课后预习任务 | 下节衔接 [`lesson-2-student-outline.md`](lesson-2-student-outline.md) |

---

## 核心知识点速览

### 1. 数据来源与离线入库原则
- **真实数据来源**：Ensembl release 116，人类参考基因组 **Homo sapiens GRCh38.p14**，教学范围截取 **1 号与 2 号染色体**的 `feature == "gene"` 记录。
- **数据规模**：
  - `chrom_table`：2 条染色体记录（chr1 长度 `248,956,422` bp，chr2 长度 `242,193,529` bp，来自 FASTA 统计）。
  - `gene_table`：共 **12,795** 条基因（chr1 `7,108` 条，chr2 `5,687` 条）。
- **离线构建原则**：原始大体积 FASTA/GTF 仅在数据构建阶段由 `scripts/build-ensembl-demo.py` 解析为结构化 SQL；**Web 服务运行时只查询 MySQL，绝不实时解析原始 GTF 文件**。

### 2. 数据库表设计的 5 个关键要点
结合 [`database/schema.sql`](../database/schema.sql) 与 Navicat「设计表」，重点理解以下 5 点：

1. **内部整型主键 `gene_id_int_pk` ≠ 生物学 ID `gene_id`**：
   - `gene_id_int_pk` 是导入时生成的 `1 ~ 12795` 连续整数主键，用于高效排序分页和详情路径 `/api/genome/genes/{genePk}`；`gene_id` 是外部 Ensembl ID（如 `ENSG00000223972`）。**两者含义不同，不可混用。**
2. **尊重真实数据缺失（`NULL`）**：
   - `gene_name` 和 `biotype` 允许为 `NULL`（部分非编码或新预测基因没有标准基因名），后续写查询 SQL 时必须注意 `NULL` 处理（如 `COALESCE(gene_name, '')`）。
3. **坐标类型与保留字转义**：
   - `start` / `end` 为 **1-based 闭区间**坐标，采用 `BIGINT` 存储；SQL 中用反引号 `` `start` ``、`` `end` `` 避免与关键字冲突。
4. **联合索引加速高频查询**：
   - `idx_species_chrom_pk(species_id, chrom, gene_id_int_pk)` 直接匹配“按物种和染色体筛选 + 按主键升序分页”的核心查询。
5. **`MyISAM` 引擎与 `verify.sql` 质控**：
   - `MyISAM` 不强制执行外键约束，也不提供事务回滚；因此导入数据后必须运行 `database/verify.sql`，校验染色体长度、基因总数、孤儿基因、坐标合法性与重复 ID。

### 3. Navicat 课堂练习：提前熟悉 3 条核心业务 SQL
在 Navicat 的「新建查询」窗口中，可以对照运行并观察以下 3 条 SQL（第 2 次课会在后端 `GenomeMapper.xml` 里见到它们的完整写法）：

1. **按染色体统计基因数量**（`chrom_table LEFT JOIN gene_table` + `GROUP BY`）
2. **按染色体分页查询基因列表**（`WHERE species_id = 1 AND chrom = '1' ORDER BY gene_id_int_pk LIMIT 0, 10`）
3. **按内部主键查询单条基因详情**（`WHERE gene_id_int_pk = 1 AND species_id = 1`）

> **小提示**：阅读 `verify.sql` 时，重点掌握 `SUM(chrom='1')`（条件成立记 1、否则记 0 再求和）和 `IF(条件, 'PASS', 'FAIL')` 这两种 SQL 质控简写。

### 4. 三端架构与接口契约
```text
浏览器页面 (http://localhost:5173/)
  │  发同源相对请求：GET /api/genome/genes/page?...
  ▼
Vite 开发服务器 (5173) ── vite.config.js 转发 /api 到 8080
  ▼
Spring Boot 后端 (127.0.0.1:8080, context-path: /api)
  ▼
MySQL 8.0 数据库 (127.0.0.1:3306 / bioinfo_database_demo)
```

对照 [`docs/api.md`](../docs/api.md) 记住 4 个 GET 接口与 3 类常见错误码：
- `GET /api/health/live`：仅检查 Web 服务可响应，**不访问数据库**（返回 `UP` 不代表 MySQL 连接正常）。
- `GET /api/genome/chromosomes?species_id=1`：返回染色体下拉框列表及基因数。
- `GET /api/genome/genes/page`：按条件分页返回 `{ totalNumber, currentPage, pageSize, geneList }`。
- `GET /api/genome/genes/{genePk}`：按内部整型主键返回单条基因详情。
- **错误码约定**：`400 INVALID_ARGUMENT`（参数非法）、`404 GENE_NOT_FOUND`（基因不存在）、`503 DATABASE_UNAVAILABLE`（数据库不可用）。

---

## 随堂实操观察清单（浏览器 F12）

打开 `http://localhost:5173/`，按 `F12` 切换到 `Network` 面板并勾选 `Fetch/XHR`，依次观察以下 4 个操作：

1. **刷新页面**：确认页面加载时自动发出了 `chromosomes?species_id=1` 和 `page?species_id=1&currentPage=1&pageSize=10` 两条 `200` 请求，并核对返回的 JSON 结构。
2. **切换染色体为 `2（5687）` 并点击“查询”**：观察请求 URL 中出现 `chrom=2`，响应里 `totalNumber` 变为 `5687`，首条记录 `gene_id_int_pk` 为 `7109`。
3. **点击“下一页”与任意一行的“详情”按钮**：观察 `currentPage=2` 的分页请求，以及 `/api/genome/genes/{genePk}` 的详情请求与弹窗展示。
4. **在浏览器地址栏测试错误响应**：
   - 访问 `http://127.0.0.1:8080/api/genome/genes/page?chrom=99` → 观察 `400 INVALID_ARGUMENT` JSON。
   - 访问 `http://127.0.0.1:8080/api/genome/genes/999999` → 观察 `404 GENE_NOT_FOUND` JSON。

---

## 本课自检与课后任务

### 学完自检
- [ ] 我能在 Navicat 中打开 `chrom_table` 与 `gene_table`，解释 `gene_id_int_pk` 与 `gene_id` 的区别。
- [ ] 我能画出请求从浏览器（5173）经 Vite、Spring Boot（8080）到 MySQL（3306）的完整路径。
- [ ] 我能用浏览器 `Network` 面板定位任意一次页面操作对应的接口 URL、请求参数、HTTP 状态码与返回 JSON。

### 课后预习任务（约 10 分钟，衔接第 2 次课）
打开 [`lessons/request-walkthrough.md`](request-walkthrough.md)，通读第 1 ~ 6 步，并在编辑器（VS Code / IntelliJ IDEA）中提前打开 `starter/` 下对应的前后端文件，初步观察浏览器里看到的 JSON 字段在源码中长什么样子。
