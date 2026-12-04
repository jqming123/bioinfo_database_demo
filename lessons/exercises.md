# 练习：从 starter 增加关键词筛选

本页为两版共用；`backend/`、`frontend/` 路径相对版本目录（`starter/` 或 `solution/`），`database/`、`scripts/` 路径相对仓库根目录。

先运行 starter，验证染色体筛选、分页和详情均可使用。运行方式见 `starter/README.md`：先 `python scripts/check-env.py --edition starter`，再启动后端和前端。目标是在 `gene_id` 或 `gene_name` 中按普通子串搜索，忽略大小写；输入 `%`、`_` 不能变成 SQL 通配符。

> **💡 课堂防掉队锦囊与重启提示**
> - **防掉队**：课堂上跟着敲代码时，如果某一步因少写括号、导包或 XML 转义（`&gt;`）报错，30 秒内没找到原因，请直接打开 [参考答案 (`lessons/answers.md`)](answers.md) 复制该文件的标准代码块跟上课堂进度，课后再删掉重敲一遍。
> - **重启 vs 热更新**：修改了后端的 `.java` 或 `.xml` 文件后，**必须在后端终端按 `Ctrl + C` 停止并重新运行 `python scripts/start-backend.py --edition starter`** 才会编译生效；修改了前端的 `.vue` 文件后，只需保存文件（`Ctrl + S`），浏览器会自动热更新，无需重启前端。

1. **页面。** 在 `starter/frontend/src/pages/GenomePage.vue` 增加关键词输入；输入只是草稿，点查询时才提交，并回到第 1 页。翻页必须沿用已提交的关键词。
2. **API。** 检查 `frontend/src/api/genome.js` 的 `getGenes(params = {})`，确认页面传入可选 `keyword` 后仍使用统一的 Axios 实例，不拼服务器地址。
3. **Controller。** 在 `backend/.../controller/GenomeController.java` 的分页方法接收可选字符串 `@RequestParam(required = false) String keyword`。不要让 Controller 拼 SQL。
4. **Service。** 在 `backend/.../service/GenomeService.java` 与 `impl/GenomeServiceImpl.java` 中同步增加 `String keyword` 参数并做 `trim()`；空串视为不筛选，超过 100 字符返回 400。所有校验都应在 `PageHelper.startPage()` 之前完成。
5. **Mapper。** 在 Mapper 接口和 XML 加入绑定参数 `@Param("keyword")`。使用 `LOCATE(LOWER(#{keyword}), LOWER(gene_id)) &gt; 0` 与 `COALESCE(gene_name, '')` 条件并用括号括起，再和物种/染色体条件组合。不要使用 `${keyword}`。
6. **更新后端测试并重启。** 先按[参考答案的测试修改步骤](answers.md#更新两处后端测试)，给两处旧的 `service.page(...)` 调用补上第五个参数 `null`（不按关键词筛选）。后端启动时会先编译测试，漏改会导致启动失败。
7. **验收。** 从 `database/acceptance-cases.json` 的 `editions.solution.expected` 取真实基因的 `keyword`，测试其大小写变体、前后空格、无命中词、`%`、`_`、染色体组合和分页。改变筛选后第一页应重新加载；空结果与请求失败要有不同提示。完成后运行 `python scripts/verify-api.py --edition solution`（macOS 可用 `python3`）。
8. **组件库进阶对比（`starter` 原生 HTML vs `solution` Quasar 组件库）。** 在 `starter` 跑通关键词检索后，先在前端终端按 Ctrl+C 停止 starter，保留改好的 starter 后端；依次运行 `cd solution/frontend`、`npm ci`、`cd ../..` 后启动 `solution` 版前端（执行 `python scripts/start-frontend.py --edition solution`），对比 `starter/frontend` 与 `solution/frontend` 下的 `GenomePage.vue`、`GeneTable.vue` 和 `GeneDetailDialog.vue`，观察 `<script setup>` 业务逻辑如何保持不变，而 `<template>` 如何使用 **Quasar** 组件（`<q-card>`、`<q-select>`、`<q-input clearable>`、`<q-btn :loading="busy">`、`<q-table>`、`<q-dialog>`）替代手写原生 HTML 与 CSS。

每步都可回到 [请求路径讲解](request-walkthrough.md) 对照。完成后或课堂卡壳时请查阅 [参考答案（含完整代码与 Quasar 组件库对照）](answers.md)。
