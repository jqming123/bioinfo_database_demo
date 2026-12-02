# bioinfo_database_demo

## 许可证

本项目的原创代码和教学文档采用 [MIT License](LICENSE)。`database/source/genes.tsv` 来源于 Ensembl release 116；其来源、处理方法与原始数据使用说明见 [数据来源](database/DATA_SOURCE.md)，不由本项目重新授权。

一个可在 **Windows、macOS 和 Linux** 上运行的教学项目：用真实 Ensembl 注释演示「MySQL → Spring Boot/MyBatis → Vue/Vite」的最小查询链路。

## 目录

| 目录 | 用途 |
|---|---|
| [`starter/`](starter/README.md) | 学生练习版：染色体筛选、分页和详情已完成（前端使用原生 HTML 标签），关键词搜索留作练习；只含 `backend/`、`frontend/` |
| [`solution/`](solution/README.md) | 完整答案版：另包含关键词搜索，前端使用 Quasar UI 组件库；只含 `backend/`、`frontend/` |
| [`database/`](database/) | 两版共用的建库、导入、校验 SQL，真实数据表和验收预期 |
| [`scripts/`](scripts/README.md) | 两版共用的数据构建、环境检查、启动、验收和打包脚本 |
| [`docs/`](docs/) | 两版共用的手动建库指南、接口、字段、环境与数据来源说明 |
| [`lessons/`](lessons/) | 两版共用的请求链路、练习、答案与故障排查 |
| `release/` | starter、solution 代码包与 shared 共用材料包 |

`database/`、`scripts/`、`docs/`、`lessons/` 只维护一份。版本目录内的 `backend/`、`frontend/` 路径相对该版本目录；共享目录的路径相对仓库根目录。

## 教学路径

以 `lessons/` 的三次课为主线：课前按 `pre-class-study-guide.md` 跑通 starter；第 1 课（`lesson-1-student-outline.md`）认识数据与请求链路；第 2 课（`lesson-2-student-outline.md`）阅读 starter 源码；第 3 课（`lesson-3-student-outline.md`）修改 6 个业务文件实现关键词搜索，再切换 solution 前端对比 Quasar。完整课程请使用包含两版代码和共享目录的完整工作区。

两版后端均有少量自动化测试，可在各自的 `backend/` 目录运行 `mvnw test`（Windows 使用 `mvnw.cmd test`）；课堂仍需通过 `database/verify.sql`、浏览器 Network 和 `scripts/verify-api.py` 验证真实数据库及页面。脚本参数和使用顺序见 [脚本说明](scripts/README.md)。

## 快速开始

以下命令都在仓库根目录执行。macOS 没有 `python` 命令时改用 `python3`。

初次操作可按 [手动创建教学数据库与数据表](docs/manual-mysql-setup.md) 从打开 MySQL Shell 开始，逐条完成建账号、建库和建表。

```bash
# 1. 可选：从 Ensembl 重新生成数据（首次约 283 MB；已有 raw 会复用）
python scripts/build-ensembl-demo.py

# 2. 在本机 MySQL 手动创建教学账号、数据库和两张表，
#    再导入 database/seed.sql 并执行 database/verify.sql；
#    从打开 MySQL Shell 开始的逐条操作见 docs/manual-mysql-setup.md，
#    并将 starter/backend/config/application-local.example.yml 复制为 application-local.yml
#    （将第 6 行的 password: CHANGE_ME_LOCALLY 改为同一密码）

# 3. 只读检查工具版本、配置文件（application-local.yml）和端口
python scripts/check-env.py --edition starter

# 4. 启动某一版（首次启动前端前需先执行一次 npm ci 安装依赖）
python scripts/start-backend.py --edition starter
cd starter/frontend
npm ci
cd ../..
python scripts/start-frontend.py --edition starter

# 5. 接口验收（另开终端）
python scripts/verify-api.py --edition starter

# 6. 构建打包
python scripts/start-backend.py --edition starter --action package
```

把 `starter` 换成 `solution` 即可运行完整答案版。两个版本的端口相同（后端 8080、前端 5173、预览 4173），不要同时启动。

## 数据

两版都使用 Ensembl release 116 的 Homo sapiens GRCh38.p14，仅染色体 1、2 的 gene 记录，共 12,795 条（chr1 7,108 / chr2 5,687）。原始 FASTA/GTF 只放在 `database/source/raw/` 且不进入源码包；来源、筛选和 SHA-256 见 [`database/DATA_SOURCE.md`](database/DATA_SOURCE.md) 与 [`database/source/manifest.json`](database/source/manifest.json)。

## Windows / macOS 差异

- **Python 命令**：Windows 通常用 `python`，macOS 可能只有 `python3`。
- **Maven wrapper**：脚本自动选择 `mvnw.cmd` 或 `mvnw`；macOS 上若 `mvnw` 没有执行位，脚本会用 `sh mvnw`，也可以手工执行 `chmod +x starter/backend/mvnw`。
- **前端依赖**：不要在平台之间复制 `node_modules`，在目标机器上重新执行 `npm ci`。
- **MySQL 账号**：示例账号绑定 `'bioinfo_demo'@'127.0.0.1'`，连接时加 `-h 127.0.0.1`，避免 macOS 通过 Unix socket 连接导致账号不匹配。
- **JDK 8**：Apple Silicon 请使用支持 arm64 的 JDK 8，或通过 Rosetta 运行 x86_64 JDK；`java` 与 `javac` 必须来自同一套 JDK。

## 打包

```bash
python scripts/package-release.py --version 0.2.0
```

生成 starter 前后端代码包、solution 前后端代码包、shared 共用材料包及 SHA-256 清单。代码包只含对应版本的 `backend/`、`frontend/` 和版本 README；shared 包含 `database/`、`docs/`、`lessons/`、`scripts/` 与根 README。将三个包解压到同一父目录，会合并成完整的 `bioinfo_database_demo/` 课堂目录。`node_modules`、`target`、`dist`、本机密码配置和原始 FASTA/GTF 不进入包。详见 [脚本说明](scripts/README.md)。
