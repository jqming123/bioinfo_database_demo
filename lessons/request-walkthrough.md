# 从“查询”按钮追踪一次请求

本页为两版共用；`backend/`、`frontend/` 路径相对版本目录（`starter/` 或 `solution/`），`database/`、`scripts/` 路径相对仓库根目录。

---

## 一、 核心框架与工具角色速览（Vue 3 / Vite / Spring Boot）

在追踪代码之前，零基础同学最容易困惑的是：**“为什么明明只是查一张数据库表并画个网页，却要同时用到 Vue、Vite、Spring Boot 好几个框架？它们各自在管哪一段？”**

请结合请求从浏览器发出、再到数据库返回的路线，记住这三大核心工具的分工与存在价值：

### 1. Vue 3 —— 运行在浏览器里的“前端视图与状态总管”
- **它是什么**：一套渐进式 JavaScript 前端视图框架（本项目使用 Vue 3 现代标准 `<script setup>` 组合式 API）。
- **如果没有它会有多痛苦**：在原生 JavaScript 时代，当后端返回 10 条基因的 JSON 数据时，你需要手写几十行 `document.createElement('tr')`、`td.textContent = ...` 去操作浏览器 DOM 节点拼出表格；一旦用户翻页、报错或打开弹窗，又要手动删除旧节点、插入新节点，代码极易混乱出错。
- **它在项目里干什么**：
  1. **响应式数据驱动视图（`ref` / `computed`）**：你只需要在 `<script setup>` 里把后端返回的数组赋给响应式变量（如 `rows.value = d.geneList`、`total.value = d.totalNumber`），Vue 会自动计算出页面有哪些地方依赖了这些数据，并在毫秒级内自动更新 HTML 表格和页码，完全不用你手写任何 DOM 更新代码。
  2. **组件化拆分（`.vue` 单文件组件）**：把一个页面拆成职责清晰的积木块——主页面 `GenomePage.vue` 负责管理筛选状态与发请求，`GeneTable.vue` 专门负责画表格，`GeneDetailDialog.vue` 专门负责画详情弹窗；父子组件之间通过 `Props`（向下传数据）和 `Emits`（向上汇报点击事件）通信。
  3. **承载 UI 组件库（如 Quasar）**：在 `starter` 版中，Vue 模板里写的是原生 HTML 标签（`<table>`、`<select>`）；而在 `solution` 版中，我们可以直接调用 **Quasar** 组件库的 `<q-table>`、`<q-select>`、`<q-dialog>`，用几行配置替代大量手写 HTML 和 CSS。

### 2. Vite —— 前端开发期的“本地服务器 + 代理网关”与上线前的“打包器”
- **它是什么**：新一代前端构建工具（对应项目中的 `frontend/vite.config.js`）。
- **为什么浏览器不能直接双击打开 `.vue` 文件**：浏览器原生只认识标准的 `.html`、`.css` 和 `.js`，它根本不认识 `.vue` 单文件组件，也不认识 `node_modules` 里的第三方包（如 `axios`、`quasar`）。
- **它在项目里干什么**：
  1. **实时编译与模块热更新（HMR，开发期监听 `5173` 端口）**：运行 `start-frontend.py` 时，Vite 启动了一个本地开发服务器。当你在编辑器里修改 `.vue` 文件并按 `Ctrl + S` 保存时，Vite 会瞬间在内存里把 `.vue` 编译成浏览器能懂的 JS/CSS，并直接推送到浏览器局部刷新画面，无需手动重启前端服务。
  2. **本地开发反向代理（Proxy，解决跨域）**：浏览器出于安全限制（同源策略），默认禁止 `http://localhost:5173` 的前端网页直接跨域请求 `http://127.0.0.1:8080` 的后端。因此前端代码统一只向同源相对路径 `/api/...` 发请求；Vite 收到 `/api/...` 后，根据 `vite.config.js` 中的 `proxy` 配置，在后台默默把请求转发给 `127.0.0.1:8080` 并把结果带回给浏览器（生产环境上线时，这一步由 Nginx 接替）。
  3. **生产构建打包（`vite build`）**：项目上线前，Vite 会把所有 `.vue` 组件、JS 代码、Quasar 样式压缩合并成纯静态的 `dist/` 目录文件，供正式服务器高速分发。

### 3. Spring Boot —— 运行在服务端的“Java 后端应用底座”
- **它是什么**：Java 生态中最主流的企业级 Web 应用开发框架（对应 `backend/pom.xml`、`BioinfoDatabaseDemoApplication.java` 和 `application.yml`）。
- **如果没有它会有多痛苦**：在早期 Java Web（Servlet/JSP）时代，写一个接口需要手动安装外部 Tomcat 服务器、编写冗长的 `web.xml` 路由配置、手动解析 HTTP 请求头和查询字符串、自己管理数据库连接池，还要手动把 Java 对象拼接成 JSON 字符串返回。
- **它在项目里干什么**：
  1. **内嵌 Web 服务器与零 XML 开箱即用**：Spring Boot 内部直接嵌入了 Tomcat 服务器。通过 `application.yml` 配置好端口（`8080`）、上下文前缀（`/api`）和 MySQL 连接信息后，直接运行 `main()` 方法就能启动整个后端 Web 服务。
  2. **注解驱动的 HTTP 路由与 JSON 自动转换（Spring MVC）**：在 `GenomeController` 中，只需贴上 `@RestController`、`@GetMapping("/genes/page")`、`@RequestParam`，Spring Boot 就会自动把前端发来的 URL 请求精准分发给对应的 Java 方法，自动完成参数类型转换，并在方法返回 `GenomeGenePageResponse` 对象时，利用内置的 Jackson 库**自动将其序列化为标准 JSON**（报错时也由 `@RestControllerAdvice` 统一拦截并转为标准错误 JSON）。
  3. **控制反转（IoC）与依赖注入（DI）**：`@Service` 注册业务类，`@Mapper` 标记数据访问接口；Spring 在创建 Controller 和 Service 时，通过各自的构造器提供所需依赖。MyBatis 执行 XML 中的 SQL 并映射查询结果，PageHelper 对紧接着的查询执行分页。

```text
┌───────────────────────────────────────────────────────────────────────────────┐
│ 浏览器 (http://localhost:5173)                                                │
│  └─ Vue 3 (+ Quasar 组件库)：管理响应式状态 (ref)，渲染页面组件，通过 Axios 发请求 │
└───────────────────────────────────────┬───────────────────────────────────────┘
                                        │ 1. GET /api/genome/genes/page?...
                                        ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│ Vite 开发服务器 (localhost:5173 / vite.config.js)                              │
│  └─ 实时编译 .vue 文件支持热更新 (HMR)；拦截 /api 请求并反向代理转发给 127.0.0.1:8080 │
└───────────────────────────────────────┬───────────────────────────────────────┘
                                        │ 2. 转发至 http://127.0.0.1:8080/api/...
                                        ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│ Spring Boot 后端服务 (127.0.0.1:8080, context-path: /api)                      │
│  ├─ Controller (@RestController)：接参数、调 Service、自动将返回值序列化为 JSON    │
│  ├─ Service (@Service)：清洗与校验参数，调用 PageHelper.startPage 开启分页拦截    │
│  └─ Mapper (MyBatis 接口 + XML)：用 #{...} 安全绑定参数，向 MySQL 发送预编译 SQL  │
└───────────────────────────────────────┬───────────────────────────────────────┘
                                        │ 3. JDBC 执行 SELECT COUNT / SELECT ... LIMIT
                                        ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│ MySQL 8.0 数据库 (127.0.0.1:3306 / bioinfo_database_demo)                     │
│  └─ 存储 chrom_table 与 gene_table，通过联合索引检索并返回结果集                 │
└───────────────────────────────────────────────────────────────────────────────┘
```

---

## 二、 逐步代码追踪（从点击“查询”到渲染页面）

1. 在 `frontend/src/pages/GenomePage.vue` 中选染色体，再点“查询”。`submit()` 把当前草稿条件提交为有效查询条件，并把页码设为 1。
2. `query()` 调用 `frontend/src/api/genome.js` 的 `getGenes()`；它通过 `api/client.js` 的 Axios 实例向 `/api/genome/genes/page` 发 GET。浏览器 Network 可看到 `chrom`、`currentPage` 和 `pageSize`，solution 版另有 `keyword`。
3. Vite 代理把同源 `/api/...` 请求转交到 `127.0.0.1:8080`，保留 `/api`。Spring Boot 的 context path 消费 `/api`，`GenomeController.page()` 负责接收参数。
4. `GenomeServiceImpl.page()` 校验物种、染色体和页码；solution 版还处理关键词。它先调用 `PageHelper.startPage()`，紧接着调用 `GenomeMapper.selectGenePage()`。
5. `backend/src/main/resources/mapper/GenomeMapper.xml` 定义 SQL 列、WHERE 条件和主键升序排序。MyBatis 使用 `#{...}` 绑定参数；PageHelper 执行分页和总数统计。真实 SQL 结果需要在本机教学库核对。
6. Service 把 `totalNumber`、`currentPage`、`pageSize` 和 `geneList` 组成 JSON，Controller 返回给浏览器。Vue 把列表交给 `GeneTable.vue`（`starter` 版渲染为原生 `<table>`，`solution` 版渲染为 Quasar `<q-table>`），点击一行的详情按钮会再发 `/api/genome/genes/{genePk}`，由 `GeneDetailDialog.vue`（`starter` 版为原生遮罩弹窗，`solution` 版为 Quasar `<q-dialog>`）展示返回的数据。

练习时打开浏览器开发者工具的 Network 面板，先记录请求 URL、状态码和 JSON，再沿上述文件逐层定位。`/health/live` 只检查 Web 服务，不能证明 MySQL 可用。
