# 脚本使用说明

本目录的 6 个 Python 脚本供 starter 和 solution 共用，配合 `lessons/` 三次课使用。需要 Python 3.10+，脚本本身只使用标准库；启动 Java、前端时还需要 JDK 8、Node.js 22 和相应依赖。以下命令均在 `bioinfo_database_demo/` 根目录运行，macOS 没有 `python` 时改用 `python3`。

## 先看使用顺序

1. 课前从完整工作区获取两版代码、讲义和 `database/`。已有生成数据时无需重新下载 Ensembl。
2. 按课前手册配置本机密码，通过 Navicat 或 MySQL 客户端依次执行 `schema.sql`、`create-local-user.example.sql`、`seed.sql`、`verify.sql`。
3. 运行 `check-env.py`；在不同终端启动后端和前端。
4. 第 1、2 课使用 starter；第 3 课完成 6 个业务文件的关键词练习后，仍运行修改后的 starter 后端，但选择 solution 标准检查接口。
5. 停止 starter 前端，启动 solution 前端，对比 Quasar。两版端口相同，不能同时启动两个后端或两个前端开发服务。

两版后端各有少量自动化测试，可在对应 `backend/` 目录运行 `mvnw test`（Windows 使用 `mvnw.cmd test`）。SQL 校验、浏览器 Network 和接口检查继续用于观察真实数据与页面结果。脚本不会自动初始化、导入或重置 MySQL。

## 脚本总览

| 脚本 | 作用 | 何时使用 |
|---|---|---|
| `build-ensembl-demo.py` | 下载、解析 Ensembl 数据并更新教学数据文件 | 维护者需要重建数据时，可选 |
| `check-env.py` | 报告工具版本、必要文件和端口占用 | 课前启动服务之前 |
| `start-backend.py` | 启动后端或构建 JAR | 上课运行，或修改 Java/XML 后重启 |
| `start-frontend.py` | 启动 Vite 开发服务或构建预览 | 上课运行页面 |
| `verify-api.py` | 对运行中的 HTTP 接口核对课堂预期 | 课前及关键词练习完成后 |
| `package-release.py` | 将每个版本分别打成源码 ZIP | 维护者分发单版源码时 |

## 1. build-ensembl-demo.py：重建教学数据

```bash
python scripts/build-ensembl-demo.py
python scripts/build-ensembl-demo.py --raw-dir /absolute/path/to/raw
```

唯一可选参数 `--raw-dir` 指定原始文件目录，默认 `database/source/raw/`。目录中使用固定文件名 `chr1.fa.gz`、`chr2.fa.gz`、`Homo_sapiens.GRCh38.116.gtf.gz`。脚本复用符合检查的文件；缺失或不符合检查时会向该目录下载文件，因此该参数不表示只读或强制离线。

输入为 Ensembl release 116 的 chr1/chr2 FASTA 和全基因组 GTF，首次下载约 283 MB。仅提取染色体 1、2 的 gene 记录，检查 ID 唯一性、坐标与链方向并排序。会覆盖以下生成文件：

- `database/source/genes.tsv`、`database/source/manifest.json`；
- `database/seed.sql`、`database/verify.sql`、`database/acceptance-cases.json`、`database/DATA_SOURCE.md`；
- 已存在的两版前端 `src/assets/json/demoMeta.json`（单版包中更新根目录 `frontend/`）。

脚本不生成 `schema.sql`、账号示例 SQL 或重置 SQL，不执行数据库导入。已有完整数据的学生无需运行。生成失败会报错退出；完成后仍需按课前手册手工导入与核对 SQL。

## 2. check-env.py：启动前检查

```bash
python scripts/check-env.py --edition starter
python scripts/check-env.py --edition solution
python scripts/check-env.py
```

`--edition` 可选 `starter`、`solution`、`all`，默认 `all`。报告 Java、javac、Node、npm、Maven 版本，检查 Maven wrapper、npm lockfile、本机 `application-local.yml` 是否存在，并检查 8080、5173、4173 端口。

`[INFO]` 是信息，版本需人工核对；`[OK]` 表示对应文件存在或端口空闲；`[WARN]` 需要人工判断。它不检查配置内容或密码，不验证依赖已安装，也不连接 MySQL；有警告时仍可能正常退出，不能仅凭退出码认定环境通过。服务已运行时端口占用是正常现象。

## 3. start-backend.py：启动和打包后端

```bash
python scripts/start-backend.py --edition starter
python scripts/start-backend.py --edition solution
python scripts/start-backend.py --edition starter --action package
```

必填 `--edition starter|solution`；`--action run|package` 默认 `run`。

- `run`：进入对应 `backend/`，运行 `spring-boot:run` 并激活 `local` profile，读取该版本 `backend/config/application-local.yml`。监听 `127.0.0.1:8080`，接口前缀 `/api`。也可使用配置中约定的 `BIOINFO_DEMO_DB_USER`、`BIOINFO_DEMO_DB_PASSWORD` 环境变量。
- `package`：运行 `clean package`，重新生成该版本 `backend/target/bioinfo_database_demo.jar`，不会启动服务。先停止正在使用该构建目录的后端。

优先使用 Windows 的 `mvnw.cmd` 或 macOS/Linux 的 `mvnw`；后者无执行权限时通过 `sh` 运行。找不到 wrapper 时尝试系统 Maven。首次使用可能下载 Maven 和依赖。脚本返回 Maven 的退出码，Ctrl+C 停止当前服务。修改 Java/XML 后需要停止并重新运行；没有 `test` 操作。

## 4. start-frontend.py：启动开发页面和预览

首次在根目录执行（每步成功后再执行下一步，兼容 Windows PowerShell）：

```bash
cd starter/frontend
npm ci
cd ../..
python scripts/start-frontend.py --edition starter
```

必填 `--edition starter|solution`；`--mode dev|preview` 默认 `dev`。

- `dev`：执行 `npm run dev`，访问 `http://localhost:5173/`，修改 Vue/JS 后由 Vite 热更新。
- `preview`：执行 `npm run preview`，访问 `http://localhost:4173/`，需要先构建：

```bash
cd starter/frontend
npm run build
cd ../..
python scripts/start-frontend.py --edition starter --mode preview
```

运行 solution 时将命令中的 starter 替换为 solution。脚本不自动安装依赖或构建，缺少 `node_modules/` 或预览所需的 `dist/` 会退出。开发与预览均通过 Vite 将 `/api` 转发至后端 8080，因此还需在另一个终端保持后端运行。脚本返回 npm 的退出码。

## 5. verify-api.py：核对课堂接口结果

```bash
python scripts/verify-api.py --edition starter
# 第 3 课：检查刚改好的 starter 后端，或完整 solution 后端
python scripts/verify-api.py --edition solution
```

必填 `--edition starter|solution` 选择验收预期，不选择代码目录，也不启动服务。可选 `--base-url` 默认为 `http://127.0.0.1:8080/api`，必须包含 `/api`：

```bash
python scripts/verify-api.py --edition solution --base-url http://127.0.0.1:8080/api
```

需要后端已启动、数据库已导入，以及根目录存在 `database/acceptance-cases.json`。starter 标准核对健康接口、染色体统计、分页、详情、404 和非法参数；solution 标准额外核对关键词大小写、前后空格、无匹配、`%`/`_` 字面量和组合分页。每项输出 `[OK]` 或 `[FAIL]`，汇总 `Failures: 0` 时退出码为 0，否则为 1。

该脚本只发送 GET 请求，不验证浏览器中“未提交草稿不影响翻页”、弹窗交互或构建预览。仍需按讲义在浏览器操作；`/health/live` 成功只说明 Web 服务可响应，不证明 MySQL 可用。

## 6. package-release.py：分别打包代码与共用材料

在完整工作区根目录运行：

```bash
python scripts/package-release.py --version 0.2.0
python scripts/package-release.py --version 0.2.0 --edition shared
```

`--version` 必填，仅决定文件名，不修改 POM 或 package.json。`--edition` 可选 `starter`、`solution`、`shared`、`all`，默认 `all`。`--output-dir` 指定输出目录，默认 `release/`。

默认生成三个 ZIP：starter 前后端代码、solution 前后端代码、共用材料（`database/`、学生用的 `docs/`、`lessons/`、`scripts/`、根 README 和忽略规则），以及记录三包 SHA-256 与大小的 `SHA256SUMS-<版本号>.txt`。代码包仅含各自 `starter/` 或 `solution/` 下的 README、backend 和 frontend，不含共用材料或构建产物。教学者专用文件（`docs/release-checklist.md`、`docs/validation-record.md`，讲师授课大纲 `lessons/lesson-1-data-and-architecture.md`、`lessons/lesson-2-fullstack-code-walkthrough.md`、`lessons/lesson-3-starter-to-solution-workshop.md`，以及打包脚本 `scripts/package-release.py`）只保留在教学者工作区，不进入学生 ZIP；学生包中包含对应的学生课程大纲 `lessons/lesson-1-student-outline.md` ~ `lesson-3-student-outline.md`。所有 ZIP 均以 `bioinfo_database_demo/` 为根目录，解压到同一个目录即可合并为讲义使用的完整结构。

打包会排除原始 FASTA/GTF（`database/source/raw/`）、真实 `application-local.yml`、`node_modules`、`target`、`dist` 和缓存。生成同版本文件时会覆盖同名 ZIP；单独选择 `--edition` 时，校验清单只列本次生成的包。分发整套课程时请使用默认 `all`。
