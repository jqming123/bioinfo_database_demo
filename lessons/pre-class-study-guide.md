# 课前自学指导手册（20 小时零基础通关指南）

欢迎来到 **生物信息数据库开发实战课（`bioinfo_database_demo`）**！

我们的课堂时间一共有 **3 次课（每次 1 小时，共 3 小时）**。为了不在宝贵的课堂时间里枯燥地念基础语法或现场排队装软件，我们需要大家在课前利用约 **20 小时** 完成最基础的语法扫盲与本地环境搭建。

> **⚠️ 零基础防踩坑黄金原则（必读）**
> 1. **千万不要从头到尾看几百集的编程网课！** 传统教程会花几十个小时讲黑框控制台算法、复杂的 CSS 动画或用不到的高级特性。
> 2. **只学本手册指定的小节！** 下方列出的每一个链接，都是专门围绕 `bioinfo_database_demo` 真实代码裁剪出的**最小够用知识子集**。
> 3. **带着项目代码去对照学习**：每学完一个模块，打开项目中对应的源码文件看一眼，只要能看懂项目里那几行代码在干什么，该模块就算通关！

---

本讲义按完整工作区布局编写，需要同时具备 starter、solution、database、docs、scripts 和 lessons。将 starter、solution、shared 三个包解压到同一父目录即可得到完整课堂目录。脚本作用与参数见 [脚本说明](../scripts/README.md)。

## 自学时间分配总览（共 20 小时）

| 模块 | 主题 | 预计耗时 | 对应本项目的核心文件 |
|---|---|---|---|
| **模块一** | SQL 与 MySQL 基础（含 Navicat 使用） | 3.5 小时 | `database/schema.sql`, `database/verify.sql`, `GenomeMapper.xml` |
| **模块二** | Web 前后端分离与 HTTP / JSON 通识 | 1.5 小时 | `docs/api.md`, 浏览器 F12 `Network` 面板 |
| **模块三** | 前端三件套（HTML/CSS/现代 JS）最小子集 | 4.5 小时 | `starter/frontend/src/pages/GenomePage.vue`, `frontend/src/api/genome.js` |
| **模块四** | Vue 3 (`<script setup>`)、UI 组件库（Quasar）与 Axios | 4.0 小时 | `starter` 与 `solution` 下的 `GenomePage.vue`, `GeneTable.vue`, `GeneDetailDialog.vue`, `client.js` |
| **模块五** | Java 核心语法最小子集 | 3.5 小时 | `entity/GenomeGene.java`, `dto/`, `service/impl/GenomeServiceImpl.java` |
| **模块六** | Spring Boot + MyBatis 分层与本机环境实操 | 3.0 小时 | `controller/GenomeController.java`, `mapper/GenomeMapper.xml`, `scripts/` |

---

## 模块一：SQL 与 MySQL 基础（3.5 小时）

关系型数据库的核心作用是把结构化或半结构化的业务数据（在生物信息学中通常是 FASTA / GTF / VCF 等注释文件）组织成有严格字段类型的二维数据表，并通过索引支持毫秒级检索。本项目中包含两张核心表：`chrom_table`（染色体表）和 `gene_table`（基因表）。

### 1. 你需要掌握的知识点
- **基本概念**：数据库（Database）、表（Table）、行/记录（Row）、列/字段（Column）、主键（Primary Key，表中唯一标识每一行记录的列或列组合，如本项目的 `gene_id_int_pk`）。
- **基础查询**：`SELECT 列名 FROM 表名 WHERE 条件`、`AND` 与 `OR` 的逻辑优先级（`AND` 优先级高于 `OR`，组合条件时务必善用括号）、`ORDER BY 排序`、`LIMIT 分页`。
- **聚合与表连接**：`COUNT()`、`GROUP BY`、`LEFT JOIN`（左连接：以左表为基准保留全部行，右表无匹配时填 `NULL`。思考：如何关联 `chrom_table` 和 `gene_table` 算出每条染色体上有多少个基因？）。
- **空值处理与字符串检索函数**：
  - **空值判断与替换**：SQL 中判断空值必须用 `IS NULL` / `IS NOT NULL`（不能用 `= NULL`）；`COALESCE(字段, '默认值')` 是标准 SQL 函数，用于把 `NULL` 安全替换为指定的默认值（MySQL 中也有专有同义函数 `IFNULL`）。
  - **模糊匹配与子串查找**：通用 SQL 最常见的模糊查询是 `LIKE '%关键词%'`（其中 `%` 代表任意长度字符，`_` 代表单个任意字符）；而当搜索词本身可能包含 `%` 或 `_` 等特殊字符、需要做**字面量普通子串查找**时，可使用 `LOCATE(子串, 字段) > 0` 配合 `LOWER()` 实现不区分大小写的精确子串匹配。
- **图形化数据库客户端（Navicat）基本操作**：本课程使用 **Navicat** 连接和查看 MySQL 数据库。你需要知道如何在 Navicat 中新建 MySQL 连接、双击打开表像看 Excel 一样浏览数据、右键表选择「设计表」查看字段与索引，以及点击「新建查询」编写并运行 `SELECT` 语句（具体操作步骤见下文模块六第二步）。

### 2. 自学资料与直达链接
1. **互动刷题（首选，边学边敲，约 2 小时）**
   - 中文首选：[SQL 自学网（xuesql.cn）交互式教程](http://xuesql.cn/) —— **只做完第 1 课到第 12 课**（从 `SELECT` 基础到 `LEFT JOIN` 与执行顺序）。
   - 英文原版（界面极简）：[SQLBolt - Learn SQL with interactive exercises](https://sqlbolt.com/)（同样只做 Lesson 1 ~ Lesson 12）。
2. **语法速查（约 1.5 小时）**
   - [菜鸟教程 - MySQL 查询数据 (SELECT)](https://www.runoob.com/mysql/mysql-select-query.html)
   - [菜鸟教程 - MySQL WHERE 子句](https://www.runoob.com/mysql/mysql-where-clause.html)
   - [菜鸟教程 - MySQL ORDER BY 排序](https://www.runoob.com/mysql/mysql-order-by.html)
   - [菜鸟教程 - MySQL GROUP BY 分组](https://www.runoob.com/mysql/mysql-group-by-statement.html)
   - [菜鸟教程 - MySQL 连接的使用 (LEFT JOIN)](https://www.runoob.com/mysql/mysql-join.html)
   - [菜鸟教程 - MySQL NULL 值处理](https://www.runoob.com/mysql/mysql-null.html)

### 3. 自学自测（看懂即通关）
打开项目里的 [`database/schema.sql`](../database/schema.sql)、[`database/verify.sql`](../database/verify.sql) 和 [`docs/data-dictionary.md`](../docs/data-dictionary.md)，确认你能看懂建表字段含义以及 `verify.sql` 的检验目标。

> **💡 阅读 `verify.sql` 的小提示**：`verify.sql` 中用到的 `IF(条件, 'PASS', 'FAIL')`、`CASE ... WHEN ... END` 以及 `SUM(chrom='1')`（MySQL 会把条件成立当作 `1`、不成立当作 `0` 直接求和，从而在一条 SQL 里同时统计多个条件的行数）属于 SQL 自动化质控的简写技巧。课前第一遍阅读时，**你只需看懂每条 SQL 检查了什么业务规则（如检查染色体长度、基因总数、是否有孤儿基因）**，这些语法技巧第 1 次课上会用 Navicat 现场带大家拆解。

---

## 模块二：Web 前后端分离与 HTTP / JSON 通识（1.5 小时）

在现代 Web 应用架构中，前端页面（运行在用户浏览器中，开发阶段通常由本地开发服务器托管，如 Vite 默认端口 `5173`）和后端服务（运行在服务端，如 Spring Boot 默认端口 `8080` 或自定义端口）是独立开发和运行的，它们通过标准的 **HTTP 协议** 交换 **JSON 格式的数据**。

### 1. 你需要掌握的知识点
- **客户端-服务端（Client-Server）模型**：用户在浏览器中点击按钮时，浏览器作为客户端向后端服务器发起一次 HTTP 请求（Request），服务器处理后返回 HTTP 响应（Response）。
- **HTTP 请求方法（Method）**：最常见的是 `GET`（从服务器获取/查询数据，参数通常放在 URL 中）和 `POST`（向服务器提交或修改数据，参数通常放在请求体 Body 中）。
- **URL 的标准组成**：
  - **路径与路径参数（Path Parameters）**：用于唯一定位某一个具体资源，例如通用 RESTful 风格 `/api/users/42`（在本项目中如 `/api/genome/genes/1`，表示查询内部主键为 `1` 的单条基因详情）。
  - **查询字符串（Query Parameters）**：以 `?` 开头、用 `&` 连接的 `key=value` 键值对，用于筛选、排序或分页，例如通用写法 `?page=1&size=10&keyword=abc`（在本项目中如 `/api/genome/genes/page?species_id=1&chrom=1&currentPage=1&pageSize=10`）。
- **HTTP 响应状态码（Status Codes，通用标准定义）**：
  - **`2xx`（成功）**：最常见为 `200 OK`（请求成功处理并返回数据）。
  - **`4xx`（客户端错误，责任在请求方）**：
    - `400 Bad Request`：请求参数不合法、格式错误或未通过校验。
    - `401 Unauthorized` / `403 Forbidden`：未登录认证 / 权限不足被拒绝访问（Web 开发通用状态码；本教学项目没有登录鉴权）。
    - `404 Not Found`：请求的接口地址或目标数据资源不存在。
  - **`5xx`（服务端错误，责任在服务器方）**：
    - `500 Internal Server Error`：服务器内部代码抛出了未预期的异常（如空指针或代码 Bug）。
    - `502 Bad Gateway` / `503 Service Unavailable`：网关代理错误 / 服务暂时不可用（例如后端依赖的下游 MySQL 数据库未启动或连接失败）。
  > **💡 本项目接口对照**：在 [`docs/api.md`](../docs/api.md) 中，当页码、染色体号或关键词长度不合法时返回 `400`；按主键查询不存在的基因时返回 `404`；当本地 MySQL 未启动或密码配置错误导致无法连接数据库时返回 `503`。
- **JSON（JavaScript Object Notation）数据交换格式**：前后端通用的轻量级文本数据格式。只需认准两种基本结构——`{ "key": value }`（对象/键值对）和 `[ item1, item2 ]`（数组/列表），看懂如 `{ "totalNumber": 12795, "geneList": [ { "gene_id": "ENSG..." } ] }` 这种“对象套数组、数组套对象”的嵌套结构即可。

### 2. 自学资料与直达链接
- [MDN - 客户端与服务端交互概述（只看前半部分“Web 服务器和 HTTP 入门”）](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Extensions/Server-side/First_steps/Client-Server_overview)
- [MDN - HTTP 概述](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Guides/Overview)
- [MDN - HTTP 响应状态码](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Reference/Status)
- [MDN - 使用 JSON（只看“JSON 结构”小节即可）](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Core/Scripting/JSON)
- [Chrome 开发者工具官方指南 - 检查网络活动 (Network 面板)](https://developer.chrome.com/docs/devtools/network?hl=zh-cn)

### 3. 自学自测（看懂即通关）
阅读项目文档 [`docs/api.md`](../docs/api.md)，确认你能看懂本项目的 4 个 GET 接口地址、请求参数和错误码约定。

---

## 模块三：前端三件套（HTML / CSS / 现代 JS）最小子集（4.5 小时）

网页底层的基石是 HTML（结构）、CSS（样式）与 JavaScript（交互与数据逻辑）。为了帮零基础同学打牢底层直觉，本项目的 **`starter` 练习版使用原生 HTML 标签和精简 CSS**；第 3 次课再对比使用 UI 组件库 **Quasar** 的 `solution` 版。认识基础 HTML 标签后，请把重点放在 JavaScript 的数据与异步请求处理上。

### 1. HTML 与 CSS（1.5 小时，认识标签即可）
- **你需要掌握**：
  - 常用结构标签：`<main>`, `<header>`, `<section>`, `<div>`, `<p>`, `<span>`。
  - 表单与交互标签：`<label>`, `<select>` / `<option>`（下拉框）, `<input>`（文本输入框）, `<button>`（按钮）。
  - 表格标签：`<table>`, `<thead>`, `<tbody>`, `<tr>`（行）, `<th>`（表头单元格）, `<td>`（数据单元格）。
  - CSS 基础：知道 `class="panel"` 对应 `main.css` 里的 `.panel { ... }` 即可。
- **直达链接**：
  - [MDN - HTML 基础](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Getting_started/Your_first_website/Creating_the_content)
  - [MDN - HTML 表格基础](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Core/Structuring_content/HTML_table_basics)
  - [MDN - 如何构建 HTML 表单](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Extensions/Forms/How_to_structure_a_web_form)
  - [MDN - CSS 基础（浏览了解选择器与盒模型概念即可）](https://developer.mozilla.org/zh-CN/docs/Learn_web_development/Getting_started/Your_first_website/Styling_the_content)

### 2. 现代 JavaScript 核心子集（3.0 小时，重点！）
- **你需要掌握**：
  - 变量声明：`const`（常量/引用不变）与 `let`（可重新赋值的变量）。
  - 数据类型与模板字符串：反引号动态拼接字符串（如 `` `共 ${total} 条` ``）。
  - 逻辑运算符与可选链：`||`（逻辑或 / 默认值回退）、`?.` 可选链操作符（如 `e?.response?.data?.message`，当中间某层属性为 `undefined` 或 `null` 时安全返回 `undefined` 而不抛异常）。
  - 函数与箭头函数：普通函数声明 `function query(p = 1) { ... }` 与简洁的箭头函数 `x => x + 1`。
  - 对象与数组：对象字面量 `{ key: value }`、数组 `[...]` 及其常用属性（如 `.length`）。
  - **异步编程（重中之重）**：`Promise`、`async function`、`await`、`try { ... } catch (e) { ... } finally { ... }`（为什么发网络请求要用 `async/await`？因为网络传输和后端查库需要耗时，异步等待可以在不冻结浏览器页面交互的前提下拿到返回结果）。
  - ES 模块导入导出：`import { 函数名 } from '模块路径'` 与 `export function ...`。
- **直达链接（全部来自《现代 JavaScript 教程》中文版，只看以下指定页面）**：
  - [变量 (`let` 与 `const`)](https://zh.javascript.info/variables)
  - [数据类型（重点看反引号模板字符串、`null` 与 `undefined`）](https://zh.javascript.info/types)
  - [函数基础（重点看参数默认值）](https://zh.javascript.info/function-basics) 与 [箭头函数基础](https://zh.javascript.info/arrow-functions-basics)
  - [对象基础](https://zh.javascript.info/object) 与 [可选链 `?.`](https://zh.javascript.info/optional-chaining)
  - [数组基础](https://zh.javascript.info/array)
  - [错误处理 `try..catch`](https://zh.javascript.info/try-catch)
  - [异步 `async/await`（必看！）](https://zh.javascript.info/async-await)
  - [模块简介 `import / export`](https://zh.javascript.info/modules-intro)

---

## 模块四：Vue 3 (`<script setup>`)、UI 组件库（Quasar）与 Axios（4.0 小时）

现代前端开发常用视图框架、UI 组件库和 HTTP 客户端。本项目两版都使用 **Vue 3 组合式 API (`<script setup>`)** + **Axios**；Quasar 仅在 solution 版中引入，用于对比原生 HTML 与组件库的实现。

> **⚠️ 重要提醒**：看 Vue 资料时，网页左上角如果出现“API 风格偏好”，**请务必切换到【组合式 (Composition API)】**！不要看旧式的“选项式 (Options API / `data()`, `methods`)”，本项目全部使用更现代简洁的 `<script setup>`。

### 1. Vue 3 核心语法（2.5 小时）
- **你需要掌握**：
  - `.vue` 单文件组件（SFC）结构：`<script setup>` 写 JS 状态与逻辑，`<template>` 写页面视图模板，`<style>` 写样式。
  - 响应式变量 `ref()`：用 `const count = ref(0)` 声明响应式状态；在 `<script setup>` 里读写要加 `.value`（如 `page.value = 1`），在 `<template>` 里直接写变量名（如 `{{ page }}`），数据改变时 Vue 会自动更新网页 DOM。
  - 计算属性 `computed()`：基于已有响应式变量自动派生出新值（如根据总条数 `total` 和每页条数 `size` 自动计算总页数 `pages`）。
  - 生命周期钩子 `onMounted()`：在组件挂载到页面后自动触发回调函数（如页面刚打开时自动执行初始化查询）。
  - 常用模板指令：
    - `{{ 表达式 }}`：文本插值
    - `v-model="变量"`：表单控件（输入框、下拉框、弹窗开关等）双向数据绑定
    - `v-if="条件"` / `v-else-if` / `v-else`：条件渲染（条件为真时才渲染该元素）
    - `v-for="item in list" :key="item.id"`：基于数组循环渲染列表项或表格行
    - `:属性名="变量"`（`v-bind` 简写）：动态绑定 HTML 属性或组件 Props（如 `:disabled="busy"`）
    - `@事件名="处理函数"`（`v-on` 简写）：绑定事件监听（如 `@click="submit"`、`@keyup.enter="submit"`）
  - 父子组件通信：`defineProps`（子组件声明接收父组件传来的数据）和 `defineEmits`（子组件向父组件派发自定义事件）。
- **直达链接**：
  - **首选互动练习（强烈推荐，直接在线敲代码）**：[Vue 3 官方互动教程 (Step 1 ~ Step 13)](https://cn.vuejs.org/tutorial/#step-1) —— **打开后先点左上角切换为“组合式”**，从第 1 步做到第 13 步（约 2 小时）。
  - **文档速查**：
    - [Vue 3 模板语法](https://cn.vuejs.org/guide/essentials/template-syntax.html)
    - [Vue 3 响应式基础 (`ref`)](https://cn.vuejs.org/guide/essentials/reactivity-fundamentals.html)
    - [Vue 3 表单输入绑定 (`v-model`)](https://cn.vuejs.org/guide/essentials/forms.html)
    - [Vue 3 组件基础 (`defineProps` / `defineEmits`)](https://cn.vuejs.org/guide/essentials/component-basics.html)

### 2. 认识 Vue UI 组件库与 Quasar（0.5 小时）
- **什么是 UI 组件库？**
  - 开发者可以使用现成的 **Vue UI 组件库**（例如 **Quasar**、**Element Plus**），减少表格、下拉框和弹窗的重复实现；本项目的 `solution` 版选择 Quasar。
  - 组件库把复杂的表格渲染、下拉菜单、加载动画、模态弹窗封装成了开箱即用的自定义标签（Quasar 组件统一以 `q-` 开头）。你只需像给普通子组件传 Props 一样，把 `v-model`、`:rows`、`:columns`、`:loading` 传给它即可。
- **本项目 `starter`（原生 HTML）与 `solution`（Quasar 组件）对照表**：

| 界面功能 | `starter` 版（原生 HTML，打基础） | `solution` 版（Quasar 组件库） | Quasar 组件带来的便利 |
|---|---|---|---|
| **卡片容器** | `<section class="panel">` | `<q-card flat bordered>` + `<q-card-section>` | 自带标准边框、内边距与分割线 `<q-separator />` |
| **下拉选择框** | `<select v-model="chrom"><option>...</select>` | `<q-select outlined dense v-model="chrom" :options="..." />` | 统一美观的悬浮标签、下拉菜单与选项映射 |
| **文本输入框** | `<input v-model="keyword" />` | `<q-input outlined dense clearable v-model="keyword" />` | 加一个 `clearable` 属性即自带一键清空小叉号 |
| **交互按钮** | `<button :disabled="busy">查询</button>` | `<q-btn color="primary" :loading="busy" label="查询" />` | `:loading="busy"` 自动在请求期间显示旋转加载动画并防连点 |
| **数据表格** | `<table><thead>...<tr v-for="...">` | `<q-table :rows="rows" :columns="columns" row-key="..." />` | 通过 `columns` 数组配置列头，自带加载进度条、空数据提示与插槽定制 |
| **详情弹窗** | 手写 `<div class="veil">` 遮罩与关闭定位 | `<q-dialog v-model="dlg"><q-card>...</q-card></q-dialog>` | 自动处理毛玻璃背景遮罩、点击外部关闭、按 `Esc` 键关闭与居中动画 |

- **直达链接（浏览组件外观与基本 Props 即可，约 30 分钟）**：
  - [Quasar 官方文档 - QCard 卡片](https://quasar.dev/vue-components/card)
  - [Quasar 官方文档 - QSelect 下拉框](https://quasar.dev/vue-components/select) 与 [QInput 输入框](https://quasar.dev/vue-components/input)
  - [Quasar 官方文档 - QBtn 按钮](https://quasar.dev/vue-components/button)
  - [Quasar 官方文档 - QTable 数据表格（重点看 Basic 用法与 `columns` 定义）](https://quasar.dev/vue-components/table)
  - [Quasar 官方文档 - QDialog 弹窗](https://quasar.dev/vue-components/dialog)

### 3. Axios 发送 HTTP 请求（1.0 小时）
- **你需要掌握**：
  - `axios.create({ baseURL, timeout })` 创建具有统一基础路径和超时配置的客户端实例（对应项目中的 `src/api/client.js`）。
  - `client.get('/path', { params })` 如何自动把 `params` 对象序列化拼接到 URL 的 `?key=value` 查询字符串上，并通过 `await` 拿到后端返回的 JSON 数据（`res.data`）。
- **直达链接**：
  - [Axios 中文文档 - Axios 实例](https://www.axios-http.cn/docs/instance)
  - [Axios 中文文档 - 请求配置（重点看 `baseURL` 和 `params`）](https://www.axios-http.cn/docs/req_config)
  - [Axios 中文文档 - 响应结构与错误处理](https://www.axios-http.cn/docs/res_schema)

### 4. 自学自测（看懂即通关）
1. 打开 `starter` 版的 [`starter/frontend/src/api/genome.js`](../starter/frontend/src/api/genome.js)、[`starter/frontend/src/pages/GenomePage.vue`](../starter/frontend/src/pages/GenomePage.vue) 以及两个子组件 [`GeneTable.vue`](../starter/frontend/src/components/GeneTable.vue)、[`GeneDetailDialog.vue`](../starter/frontend/src/components/GeneDetailDialog.vue)，逐行通读一遍。
2. 再对比打开 `solution` 版的同名文件（[`solution/frontend/src/pages/GenomePage.vue`](../solution/frontend/src/pages/GenomePage.vue)、[`GeneTable.vue`](../solution/frontend/src/components/GeneTable.vue)、[`GeneDetailDialog.vue`](../solution/frontend/src/components/GeneDetailDialog.vue)），观察 `<script setup>` 里的请求逻辑如何保持不变，而 `<template>` 里的原生标签如何替换成了 Quasar 的 `<q-card>`、`<q-select>`、`<q-input>`、`<q-table>` 和 `<q-dialog>`。

---

## 模块五：Java 核心语法最小子集（3.5 小时）

后端采用 Java 8 编写。你**不需要**学习多线程、反射、网络 Socket、复杂 IO 流或桌面 GUI 编程，只需掌握面向对象基础语法，能看懂承载数据的类（Entity/DTO）和业务逻辑（Service）。

### 1. 你需要掌握的知识点
- **类与对象**：`package`（包目录）、`import`（导入依赖类）、类声明（`class`）、成员变量、方法（Method）与构造方法（Constructor）。
  - **Java 通用封装规范与本项目教学简化**：JavaBean 常将成员变量声明为 `private`，通过 Getter / Setter 读写。本教学项目为了让初学者直接看清数据模型，`entity/` 和 `dto/` 中使用了 `public` 字段；MyBatis 和 JSON 序列化器可读写这些字段。
- **基本数据类型与包装类**：Java 有 `int`、`long`、`boolean` 等基本类型（不能为 `null`，有默认值），以及对应的对象包装类 `Integer`、`Long`、`Boolean`（可以为 `null`）。包装类允许为空，但本项目 Controller 为 `currentPage` 设置了默认值 1；HTTP 请求省略该参数时会先获得默认值，Service 的空值判断是额外防御。
- **字符串（`String`）常用方法**：`str.trim()`（去除首尾空白字符）、`str.isEmpty()`（判断是否为空字符串 `""`）、`str.equals("目标值")`（**重要通用规则**：Java 中比较两个字符串的内容是否相等必须用 `.equals()`，不能用 `==`！）、`str.length()`（获取字符长度）。
- **接口（`interface`）与实现类（`implements`）**：接口只声明“对外提供哪些方法签名”，实现类负责编写具体代码（例如本项目中的 `GenomeService` 接口与 `GenomeServiceImpl` 实现类）。
- **泛型集合框架（重点看 `List<T>`）**：`List<GenomeGene>` 表示一个专门存放 `GenomeGene` 对象的有序列表。
- **异常处理机制**：`try { ... } catch (...) { ... } finally { ... }`（无论是否发生异常，`finally` 块中的清理代码必然执行），以及如何用 `throw new 异常类(...)` 主动中断流程并抛出业务异常。

### 2. 自学资料与直达链接（廖雪峰 Java 教程精选章节）
- **Java 快速入门**：
  - [变量和数据类型](https://liaoxuefeng.com/books/java/quick-start/variable/index.html)
  - [条件判断 `if`](https://liaoxuefeng.com/books/java/quick-start/if/index.html)
- **面向对象基础（重点）**：
  - [方法 (Method)](https://liaoxuefeng.com/books/java/oop/basic/method/index.html)
  - [构造方法 (Constructor)](https://liaoxuefeng.com/books/java/oop/basic/constructor/index.html)
  - [接口 (Interface)](https://liaoxuefeng.com/books/java/oop/basic/interface/index.html)
  - [包 (Package)](https://liaoxuefeng.com/books/java/oop/basic/package/index.html)
- **Java 核心类**：
  - [字符串和编码（重点看 `equals`、`trim`、`isEmpty`）](https://liaoxuefeng.com/books/java/core/string/index.html)
  - [包装类型 (`int` vs `Integer`)](https://liaoxuefeng.com/books/java/core/wrapper/index.html)
- **异常处理与集合**：
  - [捕获异常 (`try...catch...finally`)](https://liaoxuefeng.com/books/java/exception/catch/index.html) 与 [抛出异常 (`throw`)](https://liaoxuefeng.com/books/java/exception/throw/index.html)
  - [使用 `List` (`List<T>`)](https://liaoxuefeng.com/books/java/collection/list/index.html)

### 3. 自学自测（看懂即通关）
打开 [`starter/backend/src/main/java/org/bioinfo/database/demo/entity/GenomeGene.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/entity/GenomeGene.java)、[`starter/backend/src/main/java/org/bioinfo/database/demo/dto/GenomeGenePageResponse.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/dto/GenomeGenePageResponse.java) 和 [`starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java)，确认每一行 Java 语法你都认识。

---

## 模块六：Spring Boot + MyBatis 分层概念与本机环境实操（3.0 小时）

### 1. 认识后端的四层架构与常见注解（1.0 小时）
在工业级 Spring Boot + MyBatis 后端应用中，代码普遍按照职责划分为四个标准层次（对应本项目中 `starter/backend/src/main/java/org/bioinfo/database/demo/` 下的包结构）：
1. **`controller/`（控制层 / 接口层）**：负责接待客户端发来的 HTTP 请求，提取请求参数，调用业务层并将返回值序列化为 JSON 响应。
   - `@RestController` + `@RequestMapping("/路径前缀")`：声明这是一个返回 JSON 数据的 REST 接口控制器。
   - `@GetMapping("/子路径")` / `@PostMapping("/子路径")`：将 HTTP `GET` 或 `POST` 请求映射到具体的 Java 方法（如 `@GetMapping("/genes/page")`）。
   - `@RequestParam`：接收 URL `?key=value` 中的查询参数（可配置 `required = false` 或 `defaultValue`）；`@PathVariable`：提取 URL 路径占位符（如 `/genes/{genePk}`）中的参数。
2. **`service/`（业务逻辑层）**：负责核心业务规则校验、参数清洗、事务或分页控制（如在本项目中校验参数合法性，并调用 `PageHelper.startPage(page, size, true)` 开启分页拦截）。
   - `@Service`：将业务实现类注册到 Spring IoC 容器中由框架托管。
   - **构造器注入（DI）**：Controller 通过构造器接收必需的 Service，Service 通过构造器接收必需的 Mapper。Spring 创建对象时传入这些依赖；只有一个构造器时不必写 `@Autowired`。
3. **`mapper/`（数据访问层 / DAO 层）**：由 Java 接口（如 `GenomeMapper.java`）配合 MyBatis XML 映射文件（如 `resources/mapper/GenomeMapper.xml`）组成，专门负责与 MySQL 数据库交互。
   - `@Mapper`：声明 MyBatis 数据访问接口；`@Param("名称")`：为方法参数命名，以便在 XML 中通过 `#{名称}` 安全地预编译绑定参数（防 SQL 注入），以及在 `<if test="名称 != null">` 中编写动态 SQL。
4. **`entity/` 与 `dto/`（数据模型层）**：
   - **`Entity`（实体类）**：与数据库某张表的字段结构一一对应，承载从表中查出的一行原始记录。
   - **`DTO`（Data Transfer Object，数据传输对象）**：根据前端接口契约定制的返回或接收结构（例如分页接口返回的 `GenomeGenePageResponse`，把总条数 `totalNumber`、当前页码和当前页数据列表 `geneList` 组装在一起）。

**参考阅读（Spring Boot 与 MyBatis 指定资料）**：
- **Spring 与 Spring Boot 核心概念（廖雪峰 Java 教程指定小节）**：
  - [IoC（控制反转/依赖注入）原理（理解为什么由 Spring 创建对象并通过构造器提供依赖）](https://liaoxuefeng.com/books/java/spring/ioc/basic/index.html)
  - [使用 Annotation（注解）配置 Bean（认识 `@Service`、`@Component` 等组件注解）](https://liaoxuefeng.com/books/java/spring/ioc/annotation-config/index.html)
  - [使用 REST（重点看 `@RestController`、`@GetMapping`、`@PathVariable` 如何返回 JSON API）](https://liaoxuefeng.com/books/java/spring/web/rest/index.html)
  - [Spring Boot 开发简介（了解 Spring Boot 2.x 与 JDK 1.8 的关系）](https://liaoxuefeng.com/books/java/springboot/index.html)
  - [第一个 Spring Boot 应用（了解 `@SpringBootApplication` 启动类、`pom.xml` 与 `application.yml` 目录结构）](https://liaoxuefeng.com/books/java/springboot/first-webapp/index.html)
- **Spring Boot 注解与参数接收速查**：
  - [`@PathVariable` 与 `@RequestParam` 详解（区分 `/genes/{genePk}` 路径变量与 `?chrom=1&currentPage=1` 查询参数）](https://www.cnblogs.com/ithan/p/17920896.html)
- **MyBatis 官方中文文档**：
  - [XML 映射器（只看 `select`、参数 `#{}` 和 `resultMap` 基础概念）](https://mybatis.org/mybatis-3/zh_CN/sqlmap-xml.html)
  - [动态 SQL（只看 `<if>` 小节）](https://mybatis.org/mybatis-3/zh_CN/dynamic-sql.html)
- **本项目自带讲义（必读）**：
  - [`lessons/request-walkthrough.md`](request-walkthrough.md)（用 10 分钟通读一次请求是如何穿过这四层的）。

---

### 2. 【必做课前作业】本机环境安装与 `starter` 版启动验证（2.0 小时）

> **🚨 课堂准入要求**：第一次上课前，所有同学必须在自己的电脑（Windows 或 macOS）上完成以下步骤。如果遇到报错，请先对照 [`lessons/troubleshooting.md`](troubleshooting.md) 排查。

#### 第一步：准备软件环境
请确保本机已安装以下软件，并在终端逐一确认版本正常（详见 [`docs/environment.md`](../docs/environment.md)）：
- **JDK 8（Java 1.8）**：终端运行 `java -version` 和 `javac -version` 均为 `1.8.x` 且版本一致。
- **Node.js 22.x**：终端运行 `node -v` 和 `npm -v` 正常输出。
- **Python 3.10+**：终端运行 `python --version`（macOS 为 `python3 --version`）正常输出。
- **MySQL 8.0**：本机 `127.0.0.1:3306` 服务已启动。
- **Navicat（推荐）**：本课程使用的 MySQL 图形化客户端，用于查看表结构与运行 SQL。

#### 第二步：配置数据库密码、建库、导入 Ensembl 基因数据并校验

如需从创建账号开始逐条手动建库、建表，请先阅读 [手动创建教学数据库与数据表](../docs/manual-mysql-setup.md)。下文是使用现有 SQL 文件完成相同准备工作的另一种方式。请选择其中一种建库方式，再导入种子数据。

使用 SQL 文件方式时，按顺序完成以下 **A（改密码配文件）** 和 **B（导入 SQL，任选 Navicat 或命令行一种方式）**：

##### A. 设定本地教学账号密码并配置后端 `application-local.yml`（必做！）
1. 用编辑器打开 [`database/create-local-user.example.sql`](../database/create-local-user.example.sql)，把**第 3 行**的 `'SET_A_LOCAL_PASSWORD'` 替换为你自己设定的本地密码（例如 `'demo123456'`），保存文件。
2. 进入 `starter/backend/config/` 目录，把 `application-local.example.yml` **复制一份并重命名为 `application-local.yml`**，将里面**第 6 行**的 `password: CHANGE_ME_LOCALLY` 改为刚才设定的同一个密码（例如 `password: demo123456`）。
   > **⚠️ 防坑提醒**：如果漏掉这一步，后续环境自检会报缺少配置文件警告，且后端启动后一查网页就会报 `503 DATABASE_UNAVAILABLE`！

##### B. 执行 4 个 SQL 文件（推荐用方式一 Navicat，或方式二命令行）

- **方式一：使用 Navicat 图形化界面操作（推荐）**
  1. **新建 MySQL 连接**：打开 Navicat → 点击左上角「连接 (Connection)」→ 选择「MySQL」：
     - **连接名**：填 `local_mysql`（可自定义）
     - **主机 (Host)**：填 `127.0.0.1`（建议明确填 `127.0.0.1` 而不是 `localhost`）
     - **端口 (Port)**：`3306`
     - **用户名 / 密码**：填你本机 MySQL 的管理员账号（通常为 `root`）和安装 MySQL 时设的管理员密码
     - 点击左下角「测试连接」，提示成功后点击「确定」，双击左侧的 `local_mysql` 打开连接。
  2. **运行建库与创建教学用户脚本**：
     - 右键左侧已打开的 `local_mysql` 连接 → 选择「运行 SQL 文件... (Execute SQL File...)」→ 浏览选中项目里的 `database/schema.sql` → 点击「开始」，看到 `Finished successfully` 后点「关闭」。
     - 再次右键 `local_mysql` 连接 →「运行 SQL 文件...」→ 选中刚才改好密码的 `database/create-local-user.example.sql` → 点击「开始」完成后关闭。
  3. **刷新并导入 12,795 条基因数据**：
     - 右键 `local_mysql` 连接选择「刷新 (Refresh)」，即可在左侧看到新出现的 `bioinfo_database_demo` 数据库（你也可以用 `bioinfo_demo` 账号和刚才设的密码新建一个专属连接）。
     - 双击打开 `bioinfo_database_demo` 库，**右键 `bioinfo_database_demo` 库名** → 选择「运行 SQL 文件...」→ 选中 `database/seed.sql` → 点击「开始」，等待进度条走完提示 `Finished successfully` 后关闭。
  4. **在 Navicat 中看表与运行 `verify.sql` 校验**：
     - 展开 `bioinfo_database_demo` 下的「表 (Tables)」（若没显示可右键刷新），双击 `chrom_table` 或 `gene_table` 即可像看 Excel 一样浏览数据！
     - 点击顶部工具栏「查询 (Query)」→「新建查询 (New Query)」，用编辑器打开 `database/verify.sql`，把里面的 SQL 全选复制到 Navicat 查询窗口中，点击「运行 (Run)」。下方会同时生成 **9 个结果标签页**（「结果 1」~「结果 9」）：确认**前 8 个结果页**的 `*_check` 列全部显示 `PASS`（基因总数 `12795`，chr1 为 `7108`，chr2 为 `5687`），**最后一个结果页（「结果 9」，查询 `HAVING COUNT(*)>1` 的重复 `gene_id`）返回空表（0 条记录）**，即表示无重复、全部校验通过。

- **方式二：使用 MySQL 终端命令行（`SOURCE` 命令，详见 [`starter/README.md`](../starter/README.md)）**
  1. 在终端以本机管理员账号登录 MySQL：
     ```bash
     mysql -h 127.0.0.1 -u root -p
     ```
  2. 在 `mysql>` 提示符下，使用 `SOURCE` 命令配合你电脑上的**绝对路径**执行建库与建账号（Windows 路径建议把反斜杠 `\` 写成正斜杠 `/`）：
     ```sql
     SOURCE /你的绝对路径/bioinfo_database_demo/database/schema.sql;
     SOURCE /你的绝对路径/bioinfo_database_demo/database/create-local-user.example.sql;
     EXIT;
     ```
  3. 改用刚创建的教学账号 `bioinfo_demo` 登录教学库，导入种子数据并运行校验：
     ```bash
     mysql -h 127.0.0.1 -u bioinfo_demo -p bioinfo_database_demo
     ```
     ```sql
     SOURCE /你的绝对路径/bioinfo_database_demo/database/seed.sql;
     SOURCE /你的绝对路径/bioinfo_database_demo/database/verify.sql;
     ```

#### 第三步：运行环境自检、启动 `starter` 版前后端并跑通验收脚本

1. **运行环境与配置文件只读自检脚本**：
   在仓库根目录打开 **终端 1**，运行环境检查脚本（此时第二步已配好 `application-local.yml`，脚本会一并核对工具版本、配置文件与端口）：
   ```bash
   python scripts/check-env.py --edition starter
   ```
   *(macOS 若无 `python` 命令请改用 `python3`)*
   脚本仅报告工具版本、文件是否存在和端口状态，不验证密码内容或 MySQL 连接；工具版本的 `[INFO]` 需人工核对。确认输出的 `Maven wrapper`、`npm lockfile`、`local database config` 以及 `8080` / `5173` / `4173` 端口全部显示 `[OK]`。

2. **启动后端服务**：
   继续在 **终端 1**（仓库根目录）启动后端，监听 `8080`：
   ```bash
   python scripts/start-backend.py --edition starter
   ```

3. **安装前端依赖并启动前端服务**：
   打开 **终端 2**（**首次运行前必须先执行一次 `npm ci` 安装前端依赖**，再启动前端，监听 `5173`）：
   ```bash
   # 1. 首次启动前先安装前端依赖（安装过一次后，以后再启动可跳过这行）
   cd starter/frontend
   npm ci
   cd ../..

   # 2. 启动前端开发服务器
   python scripts/start-frontend.py --edition starter
   ```
   浏览器打开 `http://localhost:5173/`，测试切换染色体 `1` / `2`、点击“下一页”以及点击“详情”按钮。

4. **运行自动化接口验收脚本**：
   最后打开 **终端 3**，运行自动化接口验收脚本：
   ```bash
   python scripts/verify-api.py --edition starter
   ```

### 4. 课前通关打卡清单（全部打勾即可安心来上课！）
- [ ] 已将 `database/create-local-user.example.sql` 的 `'SET_A_LOCAL_PASSWORD'` 和 `starter/backend/config/application-local.yml` 的 `CHANGE_ME_LOCALLY` 改为本机教学密码。
- [ ] 已在 Navicat（或 MySQL 命令行）中成功连接 `bioinfo_database_demo` 库，能打开 `chrom_table`、`gene_table` 查看数据，且执行 `database/verify.sql` 确认前 8 个结果页为 `PASS`（基因总数 `12,795` 条）、第 9 个结果页为空表（0 条重复）。
- [ ] `python scripts/check-env.py --edition starter` 检查全部通过（配置文件与端口均为 `[OK]`）。
- [ ] 已完成 前端目录中的 `npm ci` 安装步骤，浏览器打开 `http://localhost:5173/` 能看到基因表格和详情弹窗，且能用 F12 打开 `Network` 面板看到 `/api/genome/genes/page` 请求。
- [ ] `python scripts/verify-api.py --edition starter` 输出全部通过。
- [ ] 已通读 [`lessons/request-walkthrough.md`](request-walkthrough.md)，对“前端 Vue → Vite 代理 → Controller → Service → Mapper XML → MySQL”有初步印象。
