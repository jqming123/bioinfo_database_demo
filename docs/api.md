# HTTP 接口

本页为 starter 与 solution 共用的接口说明；两版路由和参数一致，差异仅在 `keyword`。`backend/`、`frontend/` 路径相对版本目录，`database/`、`scripts/` 路径相对仓库根目录。

后端监听 `127.0.0.1:8080`，上下文路径 `/api`。前端只向相对路径 `/api` 发请求，由 Vite 开发或预览代理转发。成功响应直接是业务 JSON。

| GET 路径 | 参数 | 结果 |
|---|---|---|
| `/api/health/live` | 无 | `{ "status": "UP", "application": "bioinfo_database_demo" }`；只确认 Web 服务可响应，不访问数据库 |
| `/api/genome/chromosomes` | `species_id`，默认 1 | 数组，元素含 `species_id`, `chrom`, `length`, `gene_count` |
| `/api/genome/genes/page` | 见下 | 无筛选时 `totalNumber=12795`；另含 `currentPage`、`pageSize` 和 `geneList` |
| `/api/genome/genes/{genePk}` | 正整数内部主键 | 单条基因；不存在为 404 |

分页参数：`species_id` 默认 1 且只允许 1；`chrom` 可省略、空白视为不筛选，非空只允许 `1` 或 `2`；`currentPage` 默认 1，范围 1–10000；`pageSize` 默认 10，范围 1–100。结果按 `gene_id_int_pk` 升序。超过最后一页返回空 `geneList`，同时保留真实 `totalNumber`。

**solution** 另支持 `keyword`：trim 后最多 100 字符，空串不筛选；在 `gene_id` 或 `gene_name` 中做不区分大小写的普通子串匹配。`%` 和 `_` 是普通字符，不是 LIKE 通配符。与染色体条件组合后仍按主键排序分页。**starter** 不提供关键词输入及后端关键词筛选。

错误统一为 `{ "code": "...", "message": "..." }`。参数格式/范围错误为 400 `INVALID_ARGUMENT`；有效主键未找到为 404 `GENE_NOT_FOUND`；数据库连接不可用为 503 `DATABASE_UNAVAILABLE`；其余意外错误为 500 `INTERNAL_ERROR`。前端只展示可读提示，不展示连接字符串或堆栈。实际数据库错误分类需要用户在本机 HTTP 验收。

第 3 课改造后的 starter 也应满足 solution 的 keyword 契约，使用 `python scripts/verify-api.py --edition solution` 检查当前运行的后端。参数只选择验收标准，不会启动 solution 服务。
