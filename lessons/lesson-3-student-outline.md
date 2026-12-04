# 第 3 次课学生大纲：从 `starter` 到 `solution` —— 全栈功能开发实战与 Quasar 进阶

- **课时长度**：60 分钟
- **适用对象**：已读懂 `starter` 数据层设计与前后端四层源码架构的同学
- **使用版本**：前 44 分钟在 `starter/` 上动手改造并验收；最后 16 分钟切换 `solution/frontend` 对比 Quasar 组件库
- **本课学习目标**：
  1. 严格按照 [HTTP 接口说明](../docs/api.md)，在 `starter/backend` 中完成 `keyword` 接收、参数清洗校验与 MyBatis `LOCATE` 安全子串检索。
  2. 在 `starter/frontend` 中接入关键词输入框、回车查询以及“草稿 vs 已提交”翻页状态保持，并通过 `verify-api.py --edition solution` 自动化验收。
  3. 切换对比 `solution/frontend`，掌握 Vue UI 组件库 **Quasar (`2.17.2`)** 的引入方式与常用组件。

> **💡 课堂防掉队与重启提醒（必读）**
> - **防掉队**：课堂敲代码若因括号、导包或 XML 转义（`&gt;`）报错且 30 秒内未定位原因，**请直接打开 [`lessons/answers.md`](answers.md) 复制对应文件的标准代码跟上进度**，课后再删掉重敲巩固。
> - **重启 vs 热更新**：
>   - 修改了**后端 `.java` 或 `.xml` 文件** → **必须**在后端终端按 `Ctrl + C` 停止并重新运行 `python scripts/start-backend.py --edition starter` 才会编译生效；
>   - 修改了**前端 `.vue` 或 `.js` 文件** → **无需重启前端**，保存文件（`Ctrl + S` / `Cmd + S`）后 Vite 会自动热更新浏览器页面。

---

## 课堂内容大纲

| 阶段 | 预计时间 | 学习主题 | 随堂操作文件 / 命令 |
|---|---|---|---|
| **模块一** | 05 min | 需求拆解：阅读 `keyword` 接口契约与交互规则 | [`docs/api.md`](../docs/api.md), [`lessons/exercises.md`](exercises.md) |
| **模块二** | 23 min | 后端实战：修改 5 个业务文件并同步 2 个测试文件，打通 `/api/genome/genes/page?keyword=...` | `GenomeController.java`, `GenomeService.java`, `GenomeServiceImpl.java`, `GenomeMapper.java`, `GenomeMapper.xml` |
| **模块三** | 16 min | 前端实战与全栈验收：接入搜索框、浏览器边界测试与脚本验收 | `starter/frontend/src/api/genome.js`, `GenomePage.vue`, `scripts/verify-api.py` |
| **模块四** | 16 min | Quasar 组件库对比：`starter`（原生 HTML）与 `solution`（Quasar） | `solution/frontend/package.json`, `main.js`, `vite.config.js`, `GenomePage.vue`, `GeneTable.vue`, `GeneDetailDialog.vue` |

---

## 实战任务一：需求与契约速览

改造前先对照 [`docs/api.md`](../docs/api.md) 与 [`lessons/exercises.md`](exercises.md) 明确 4 条硬性要求：

1. **搜索范围**：同时匹配 `gene_table` 的 `gene_id` 或 `gene_name`。
2. **匹配规则**：不区分大小写；按**普通子串**匹配，用户输入 `%` 或 `_` 时必须按字面字符查找，**不能当作 SQL `LIKE` 通配符**；支持与染色体筛选组合并保持按 `gene_id_int_pk` 升序分页。
3. **清洗与校验**：对 `keyword` 先做 `trim()`；空串视为不筛选（转 `null`）；`trim()` 后超过 **100 个字符**必须返回 HTTP `400 INVALID_ARGUMENT`。
4. **前端交互**：输入时仅为草稿，点击“查询”或按回车才正式提交并回到第 1 页；点击“上一页 / 下一页”必须沿用已提交的关键词。

---

## 实战任务二：改造 6 个业务文件的路线图

建议按请求流向依次修改（详细步骤与完整代码参考 [`lessons/exercises.md`](exercises.md) 与 [`lessons/answers.md`](answers.md)）：

### 后端 5 个文件（均在 `starter/backend/` 下）
1. **`controller/GenomeController.java`**：在 `page(...)` 方法增加可选参数 `@RequestParam(required = false) String keyword`，透传给 `service.page(...)`。
2. **`service/GenomeService.java`**：同步更新接口 `page(...)` 方法签名，增加 `String keyword`。
3. **`service/impl/GenomeServiceImpl.java`**：
   - 在 `PageHelper.startPage(...)` **之前**完成 `keyword` 清洗与长度校验（`trim()` → 若长度 `> 100` 抛 400 → 若 `isEmpty()` 置为 `null`）；
   - 将 `normalizedKeyword` 传入 `mapper.selectGenePage(...)`。
4. **`mapper/GenomeMapper.java`**：为 `selectGenePage` 增加 `@Param("keyword") String keyword`。
5. **`resources/mapper/GenomeMapper.xml`**：在 `selectGenePage` 的 `<if test="chrom != null">` 后、`ORDER BY` 前增加 `<if test="keyword != null">` 条件。
   - **必须避开的 3 个 SQL 陷阱**：
     1. **括号不能省**：`AND ( ... OR ... )` 必须用括号包住 `OR`，否则 SQL 中 `AND` 优先级高于 `OR`，会导致染色体筛选失效！
     2. **不用 `LIKE` 而用 `LOCATE`**：使用 `LOCATE(LOWER(#{keyword}), ...) > 0` 保证 `%` 和 `_` 只是普通字符而非通配符（且必须用 `#{keyword}` 而不是 `${keyword}`）。
     3. **处理 `NULL` 与 XML 转义**：用 `COALESCE(gene_name, '')` 安全处理缺失基因名；XML 中的大于号统一写作 `&gt;`。

### 更新后端测试（重启前）

先按[参考答案的测试修改步骤](answers.md#更新两处后端测试)，给两处旧的 `service.page(...)` 调用补上第五个参数 `null`（不按关键词筛选）。后端启动时会先编译测试，漏改会导致启动失败。

> **后端阶段自检**：保存 5 个业务文件和 2 个测试文件后**重启 `starter` 后端**，在浏览器地址栏测试：
> - `http://127.0.0.1:8080/api/genome/genes/page?keyword=ENSG00000223972`（应命中 1 条）
> - `http://127.0.0.1:8080/api/genome/genes/page?keyword=ddx11l1`（忽略大小写命中 `DDX11L1`）
> - `http://127.0.0.1:8080/api/genome/genes/page?keyword=%25`（`%` 不作通配符，应返回 `totalNumber: 0`）

### 前端 1 个文件（先确认 API 层无需修改）
- **检查 `starter/frontend/src/api/genome.js`**：`getGenes(params = {})` 已将 `params` 整体交给 Axios，会自动序列化并做 URL 编码，无需修改。
- **修改 `starter/frontend/src/pages/GenomePage.vue`**：
  - `<script setup>`：新增草稿状态 `keyword = ref('')`，在 `active` 中增加 `keyword: ''`；在 `query()` 中传入 `keyword: submitted.keyword || undefined`（空串时不拼到 URL）；在 `submit()` 中同步 `active.keyword = keyword.value.trim()` 并回到第 1 页。
  - `<template>`：在筛选区加入 `<input v-model="keyword" maxlength="100" placeholder="gene ID 或名称" @keyup.enter="submit" />`。

---

## 实战任务三：全栈边界测试与自动化验收

1. **浏览器手工验证（`http://localhost:5173/`，打开 `F12 -> Network`）**：
   - **组合与大小写测试**：搜索 `or4f` 或 `database/acceptance-cases.json` 中的示例词，再分别组合染色体 `1` / `2` 验证总数与结果。
   - **“草稿 vs 已提交”翻页测试**：清空关键词点击“查询”后，在输入框键入任意词但**不点查询**，直接点击“下一页”，确认 Network 中第 2 页请求**没有**带上未提交的草稿词。
   - **特殊字符与空结果区分**：分别测试 `%`、`_` 与无命中词（如 `ZZZZZZ_NO_HIT`），确认空结果展示“共 0 条 / 没有匹配结果”而不是红色错误横幅。
2. **自动化接口验收（保持改好的 `starter` 后端运行，在终端 3 执行）**：
   ```bash
   python scripts/verify-api.py --edition solution
   ```
   *(macOS 请用 `python3`)*。确认全部检查输出 `[OK]` 且 `Failures: 0`。

---

## 实战任务四：从原生 HTML 到 Quasar 组件库

### 1. 切换运行 `solution` 版前端
在运行前端的终端按 `Ctrl + C` 停止 `starter` 前端（**保留你改好的 `starter` 后端继续运行在 `8080`**），首次运行需安装依赖：

```bash
cd solution/frontend
npm ci
cd ../..
python scripts/start-frontend.py --edition solution
```

刷新 `http://localhost:5173/`，体验 `<q-input clearable>` 一键清空、`<q-btn :loading="busy">` 加载动画、`<q-table>` 标准化表格与 `<q-dialog>` 弹窗（支持点击外部与 `Esc` 关闭）。

### 2. 对照 `starter/frontend` 与 `solution/frontend` 重点观察 4 处变化

| 对比维度 | `starter/frontend`（原生 HTML） | `solution/frontend`（Quasar 2.17.2） | 关注要点 |
|---|---|---|---|
| **引入配置** | 仅依赖 `vue`、`axios` | `package.json` 增加 `quasar`、`@quasar/extras`、`@quasar/vite-plugin`；`main.js` 注册 `Quasar`；`vite.config.js` 注册 `quasar()` 插件 | 认识 UI 组件库如何接入 Vite + Vue 3 |
| **表单与逻辑** | `GenomePage.vue` 原生 `<select>` / `<input>` / `<button>` | `<q-card>`、`<q-select emit-value map-options>`、`<q-input clearable>`、`<q-btn :loading="busy">` | **`<script setup>` 请求主流程几乎不变**；新增 `chromOptions` 选项映射，并用 `(keyword.value || '').trim()` 兼容清空按钮返回的 `null` |
| **数据表格** | `GeneTable.vue` 手写 `<table>` / `<tr>` / `<td>` | `<q-table :rows="rows" :columns="columns" row-key="gene_id_int_pk">` | 列定义 `columns` 驱动普通列，`#body-cell-actions` 插槽定制“详情”按钮列 |
| **详情弹窗** | `GeneDetailDialog.vue` 手写 `.veil` 遮罩和定位 CSS | `<q-dialog>` + `<q-card>` + `<q-markup-table>` | 自动管理遮罩、动画、点击外部与键盘关闭 |

### 3. 结课回顾
通过这 3 次课，你已经亲手打通了生信 Web 数据库的完整最小主干：
**`MySQL（Navicat 管理）→ Spring Boot + MyBatis + PageHelper → Vue 3 + Quasar + Axios + Vite`**。
在本教学项目中，这条主干连接了真实基因注释、分页查询和前端交互。课后可以基于同一项目继续扩展更多查询条件或可视化功能。

---

## 结课总自检清单

- [ ] 我独立理解并完成了 6 个业务文件的 `keyword` 改造，且通过了 `python scripts/verify-api.py --edition solution`。
- [ ] 我能解释 `LOCATE` 与 `LIKE` 的区别、外层括号的必要性、以及为什么改后端要重启而改前端不用重启。
- [ ] 我已对比 `starter/frontend` 与 `solution/frontend`，理解 Quasar 组件如何替换原生 HTML 而不改变核心业务逻辑。
- [ ] 如果课堂上有部分文件直接复制了参考答案，课后计划通过 `git diff` 或重新对照 [`lessons/exercises.md`](exercises.md) 独立复现一遍。
