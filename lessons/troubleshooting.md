# 常见问题

本页为两版共用；`database/`、`scripts/` 路径相对仓库根目录，`backend/`、`frontend/` 路径相对版本目录（`starter/` 或 `solution/`）。

| 现象 | 检查办法 |
|---|---|
| 8080、5173 或 4173 已占用 | 运行 `python scripts/check-env.py`（macOS 可用 `python3`）。先找到已有服务并由使用者决定处理；启动脚本不会自动结束进程。若改端口，需同步后端配置、Vite 代理和文档。 |
| `python: command not found`（macOS） | 改用 `python3 scripts/check-env.py`，并确认版本 ≥ 3.10：`python3 --version`。 |
| `java` 与 `javac` 版本不同 | 分别运行 `java -version`、`javac -version`，检查 PATH/JAVA_HOME 指向同一套 JDK 8；Apple Silicon 需使用支持 arm64 的 JDK 8，或通过 Rosetta 运行 x86_64 版本。 |
| macOS 上 `./mvnw: Permission denied` | 运行 `chmod +x <版本目录>/backend/mvnw`（源码包中为 `backend/mvnw`），或直接用 `sh <版本目录>/backend/mvnw -v`。`python scripts/start-backend.py` 已处理这种情况。 |
| 启动前端报 `node_modules is missing. Run npm ci ... first.` | 首次启动前端前，需先进入前端目录安装依赖：依次运行 `cd starter/frontend`、`npm ci`、`cd ../..`（solution 版把 `starter` 换为 `solution`）。 |
| Maven 或 npm 无法下载依赖 | 检查网络、镜像和本机缓存。首次安装需要网络；课前完成下载。使用本项目的 lockfile，不要复制其他平台的 `node_modules`。 |
| 连接 MySQL 失败或查询返回 503 | 检查 MySQL 服务是否启动、端口是否为 `127.0.0.1:3306`、是否已把 `create-local-user.example.sql` 第 3 行的 `'SET_A_LOCAL_PASSWORD'` 改为真密码并同步复制 `<版本目录>/backend/config/application-local.example.yml` 为 `application-local.yml`（将第 6 行 `password: CHANGE_ME_LOCALLY` 改为同一密码）。注意 `/health/live` 成功只说明 Web 服务可响应。在 Navicat 或命令行连接时，主机请填 `127.0.0.1`（避免 macOS/Linux 走 Unix socket 导致 `'bioinfo_demo'@'127.0.0.1'` 匹配失败）。 |
| 改了后端 Java 或 XML 代码但浏览器刷新没变化 | **后端代码不会自动热更新！** 修改 `.java` 或 `.xml` 后，必须在运行 `start-backend.py` 的终端按 `Ctrl + C` 停止后端，再重新运行 `python scripts/start-backend.py --edition starter` 重新编译启动。前端 `.vue` / `.js` 保存后由 Vite 自动热更新，无需重启。 |
| 500、SQL 映射错误 | 核对 XML namespace、Mapper 方法名、`resultMap` 列名和实际两张表；项目统一使用 `&gt;` 表示大于号；不要把 `<if>` 标签或参数绑定改坏。缺表或拼写错误应按代码/SQL 故障排查。 |
| 页面 404 或 API 404 | 浏览器打开 `localhost:5173/` 或 `localhost:4173/`；在 Network 核对请求为 `/api/genome/...`，且 Vite 代理保留 `/api`。 |
| 页面空白或无结果 | 打开浏览器 Console 和 Network；区分 0 条正常结果（表格显示“没有匹配结果”）与失败提示（红色错误横幅）。可在 Navicat 中打开 `bioinfo_database_demo` 库核对是否已执行 `seed.sql` 和 `verify.sql`。 |
| 源码包中找不到 `database/` 或 `acceptance-cases.json` | 把 shared 包与所选代码包解压到同一父目录；`database/` 和 `scripts/` 位于合并后的仓库根目录，再执行建库、导入和 `verify-api.py`。 |
| 第二次执行 seed 报主键冲突 | 预期行为。先在 Navicat 或命令行查当前数据；若确需重置，使用者手工运行 `reset-demo.sql`，再重新导入。MyISAM 不保证导入失败时回滚。 |
| `verify-api.py` 报连接失败 | 先确认后端已启动、端口是 8080；`--edition` 选择验收标准：原始 starter 用 starter；完成关键词练习后的 starter 和完整 solution 都用 solution。它不负责选择或启动后端。连接失败返回 503，缺表等 SQL 错误通常返回 500，已建表但未导入数据通常返回 200 空结果，均需结合响应排查。 |
