# bioinfo_database_demo — solution v0.1.0

这是完整答案版（**solution**）：包含染色体筛选、分页、详情、错误状态和关键词搜索，前端使用 **Quasar (`2.17.2`)** UI 组件库（与 `starter` 版的原生 HTML 形成对比）。starter 与 solution 在完整仓库中共用 `database/`、`scripts/`、`docs/`、`lessons/`。

**数据为真实 Ensembl 注释。** 使用 Ensembl release 116 的 Homo sapiens GRCh38.p14（UCSC 称 hg38）1、2 号染色体 FASTA 和 GTF 的 gene 记录；范围仅限这两条染色体。来源、筛选与哈希见 `database/DATA_SOURCE.md`（位于 shared 共用材料包）。

从下载到解析、手工导入和接口验收的步骤见 `docs/ensembl-workflow.md`（位于 shared 共用材料包）。

## 本地运行（Windows / macOS / Linux）

以下命令在仓库根目录执行；请将本版代码包与 shared 共用材料包解压到同一个父目录，合并为 `bioinfo_database_demo/`；以下命令从该根目录运行。`--edition solution` 保持不变，脚本会自动识别包根目录。macOS 没有 `python` 命令时改用 `python3`。

1. 准备 Python 3.10+、JDK 8、Node 22、MySQL 8（推荐安装 Navicat 图形化客户端）。`java -version` 与 `javac -version` 应来自同一套 JDK 8。
2. 可选：需要从 Ensembl 重建数据时运行（完整工作区已附生成数据，课前可直接进入第 3 步）：
   ```bash
   python scripts/build-ensembl-demo.py
   ```
   脚本下载 chr1/chr2 FASTA 与 GTF（约 283 MB）到 `database/source/raw/`，流式解析并校验，生成 `database/source/genes.tsv`、`database/source/manifest.json`、`database/seed.sql`、`database/verify.sql` 和 `database/acceptance-cases.json`。已有完整压缩文件会复用；数据与 SQL 由 shared 包提供。
3. 配置本机教学库密码并导入数据（`database/` 由 shared 包提供；以下 SQL 路径相对仓库根目录）：
   - 先把 `database/create-local-user.example.sql` 第 3 行的 `'SET_A_LOCAL_PASSWORD'` 替换为本机教学密码；
   - 在 `solution/backend/config` 将 `application-local.example.yml` 复制为 `application-local.yml`，并将第 6 行的 `password: CHANGE_ME_LOCALLY` 改为同一个本机教学密码（或在当前终端设置 `BIOINFO_DEMO_DB_USER` 和 `BIOINFO_DEMO_DB_PASSWORD`；真实配置被 Git 忽略，不写入共享记录）；
   - 在 MySQL 客户端（**推荐使用 Navicat 图形化界面**，或 `mysql` 命令行）**手工**连接本机并执行 SQL：
     - **方式 A（Navicat 图形化界面，推荐）**：在 Navicat 中新建 MySQL 连接（主机填 `127.0.0.1`，端口 `3306`，使用本机管理员账号如 `root`），右键连接选择「运行 SQL 文件...」依次执行 `database/schema.sql` 和 `database/create-local-user.example.sql`；刷新连接展开 `bioinfo_database_demo` 库，右键该库选择「运行 SQL 文件...」执行 `database/seed.sql`；最后在「新建查询」中粘贴运行 `database/verify.sql`（前 8 个结果标签页的 `*_check` 列应为 `PASS`，第 9 个结果标签页查重复 `gene_id` 返回空表即通过）。
     - **方式 B（MySQL 终端命令行）**：先以本机管理员账号连接（不一定是 `root`，以实际安装为准）：
       ```bash
       mysql -h 127.0.0.1 -u root -p
       ```
       如果本机 `root` 只允许 socket 登录，可先用 `mysql -u root -p` 进入；创建教学账号后，仍用 `-h 127.0.0.1` 以 `bioinfo_demo` 连接。
       在 `mysql>` 提示符下用绝对路径执行（Windows 也可用正斜杠）：
       ```sql
       SOURCE /absolute/path/to/bioinfo_database_demo/database/schema.sql;
       SOURCE /absolute/path/to/bioinfo_database_demo/database/create-local-user.example.sql;
       ```
       然后改用教学账号连接：
       ```bash
       mysql -h 127.0.0.1 -u bioinfo_demo -p bioinfo_database_demo
       ```
       ```sql
       SOURCE /absolute/path/to/bioinfo_database_demo/database/seed.sql;
       SOURCE /absolute/path/to/bioinfo_database_demo/database/verify.sql;
       ```
   将 `verify.sql` 的 `PASS` 与 `database/source/manifest.json` 对照。不要重复导入种子；如需重置，仅由使用者手工执行 `database/reset-demo.sql`。MyISAM 不提供事务回滚。
4. 运行环境与配置文件只读检查（人工核对 `[INFO]` 中的工具版本，并检查配置文件存在、启动前端口可用；脚本不校验密码或数据库连接）：
   ```bash
   python scripts/check-env.py --edition solution
   ```
5. 启动后端（脚本会自动选择 `mvnw`/`mvnw.cmd`；macOS 上缺少执行位时用 `sh` 运行）：
   ```bash
   python scripts/start-backend.py --edition solution
   ```
   后端地址是 `http://127.0.0.1:8080/api`。
6. 另开终端安装前端依赖并启动：
   ```bash
   cd solution/frontend
   npm ci
   cd ../..
   python scripts/start-frontend.py --edition solution
   ```
   打开 `http://localhost:5173/`，检查染色体筛选、分页、真实基因详情和关键词搜索。不要从其他平台复制 `node_modules`。
7. 再开一个终端**手工**运行接口验收：
   ```bash
   python scripts/verify-api.py --edition solution
   ```
   按 Ctrl+C 停止两个服务；启动脚本不会结束其他进程。

构建发布产物时，先停止开发后端，再运行：
```bash
python scripts/start-backend.py --edition solution --action package
cd solution/frontend
npm run build
cd ../..
python scripts/start-frontend.py --edition solution --mode preview
```
通过 `http://localhost:4173/` 验证构建预览。预览仍需要运行后端与 Vite 代理；直接用浏览器打开 `dist/index.html` 不能作为验收。

后端打包后不会自动运行。若之前已停止后端，请另开终端重新运行 `python scripts/start-backend.py --edition solution`，再进行页面预览验收。

## 目录和教学路径

`backend/` 是 Spring Boot、Service、MyBatis；`frontend/` 是 Vue 页面。`database/`、`scripts/` 两版共用，位于仓库根目录：`database/` 有真实 Ensembl 来源记录、导入表格、SQL 和验收预期；`scripts/` 包含数据构建、环境检查、启动与验收脚本。教学练习和文档由两版共用，位于仓库根目录的 `lessons/` 和 `docs/`（均由 shared 包提供）：建议从 `lessons/request-walkthrough.md` 开始追踪，再做 `lessons/exercises.md`，最后对照 `lessons/answers.md`。

后端有少量自动化测试：在 `solution/backend/` 运行 `mvnw test`（Windows 使用 `mvnw.cmd test`），不需要连接 MySQL。MySQL 初始化、SQL 校验和 HTTP 验收仍由使用者在本机执行；测试与构建成功不能替代数据库和浏览器联通。故障排查见 `lessons/troubleshooting.md`。

## 打包说明

维护者在完整工作区根目录运行 `python scripts/package-release.py --version <版本号>`，分别生成 starter 代码、solution 代码和 shared 共用材料三个 ZIP。将三个 ZIP 解压到同一父目录即可得到讲义所用完整布局。当前版本的代码包只包含该版本的 README、`backend/` 和 `frontend/`；脚本、数据、文档及讲义都在 shared 包中。操作见 `scripts/README.md`。
