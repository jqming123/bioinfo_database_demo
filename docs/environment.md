# 环境与版本记录

本页说明 `starter` 与 `solution` 共用的运行要求。以下版本以项目配置文件和脚本为准；实际安装版本可在课程开始前用 `python scripts/check-env.py` 查看（仅有 `python3` 的系统改用 `python3`）。脚本会报告工具版本、必要文件和端口状态，不会连接数据库或校验密码。

## 软件要求

| 工具 | 要求或项目版本 | 检查命令 |
|---|---|---|
| Java 运行时与编译器 | JDK 8；`java` 与 `javac` 使用同一套 JDK | `java -version`、`javac -version` |
| Maven | 两版后端均附 Maven Wrapper，固定 Maven 3.9.14；优先使用 `mvnw.cmd`（Windows）或 `mvnw`（macOS/Linux） | `python scripts/check-env.py --edition starter` |
| Node.js | 22.x | `node --version` |
| npm | 随 Node.js 安装；在每个前端目录执行 `npm ci` | `npm --version` |
| Python | 3.10 或更新版本；项目脚本仅使用标准库 | `python --version` 或 `python3 --version` |
| MySQL | 8.0；课程使用 `bioinfo_database_demo` 教学库 | 通过数据库客户端确认版本和连接 |

Maven 和 npm 首次安装依赖需要可用的软件仓库；从 Ensembl 重新生成数据时需要下载约 283 MB 的原始数据。完整课程包已提供生成后的 SQL 与数据文件，正常上课无需重新下载。

## 项目依赖版本

| 位置 | 主要依赖 |
|---|---|
| 两版后端 | Spring Boot 2.7.18、MyBatis Spring Boot Starter 2.3.1、PageHelper Spring Boot Starter 1.4.7、MySQL Connector/J 8.0.33、Java 8 |
| 两版前端 | Vue 3.3.8、Axios 1.9.0、Vite 6.3.5、`@vitejs/plugin-vue` 5.2.3 |
| solution 前端额外依赖 | Quasar 2.17.2、`@quasar/extras` 1.16.8、`@quasar/vite-plugin` 1.9.0、Sass 1.85.1 |

精确依赖声明见各版本的 `backend/pom.xml` 和 `frontend/package.json`；安装时以 `frontend/package-lock.json` 为准。不要跨操作系统复制 `node_modules`，应在对应版本的前端目录重新运行 `npm ci`。

## 开发配置

后端绑定 `127.0.0.1:8080`，接口上下文为 `/api`；Vite 开发服务使用 `localhost:5173`，构建预览使用 `localhost:4173`。两版使用相同端口，切换版本时先停止正在运行的服务。Vite 将 `/api` 请求代理到后端，页面无需填写后端地址。

数据库连接配置示例在各版本 `backend/config/application-local.example.yml`。按课前手册复制为 `application-local.yml` 并配置教学账号，或使用 `BIOINFO_DEMO_DB_USER`、`BIOINFO_DEMO_DB_PASSWORD` 环境变量。MySQL 客户端连接教学账号时显式使用 `127.0.0.1`；macOS/Linux 的 `localhost` 可能走 Unix socket。真实密码配置、`node_modules`、构建产物和原始 FASTA/GTF 不进入课程压缩包。

数据使用 Ensembl release 116 的 Homo sapiens GRCh38.p14，仅包含 1、2 号染色体的 gene 记录。来源及校验值见 [数据来源](../database/DATA_SOURCE.md)，运行步骤见 [脚本说明](../scripts/README.md)。两版后端各有少量不连接 MySQL 的自动化测试；课程仍通过 SQL 校验、接口脚本和浏览器操作核对真实数据结果。
