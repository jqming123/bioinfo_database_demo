# 第 2 次课学生大纲：前后端全局架构拆解 —— 读懂 `starter` 每一层源码

- **课时长度**：60 分钟
- **适用对象**：已完成第 1 次课学习、能用 Navicat 查表并用浏览器 `F12` 观察请求链路的同学
- **使用版本**：本节课全程阅读 `starter/` 版源码
- **本课学习目标**：
  1. 读懂后端 `starter/backend` 的四层架构（`Controller → Service → Mapper 接口/XML → Entity/DTO`）与全局异常处理机制。
  2. 读懂前端 `starter/frontend` 的调用链（`Vite 代理 → Axios 封装 → GenomePage.vue 状态管理 → 子组件通信`）。
  3. 明确前后端每一层“应该做什么、不应该做什么”，为第 3 次课独立开发关键词搜索功能做好代码准备。

---

## 课堂内容大纲

| 阶段 | 预计时间 | 学习主题 | 随堂阅读文件（均在 `starter/` 下） |
|---|---|---|---|
| **模块一** | 05 min | 复习衔接：将浏览器 `F12` 请求映射到 `starter/` 极简源码目录树 | [`lessons/request-walkthrough.md`](request-walkthrough.md) |
| **模块二** | 28 min | 后端四层源码逐层拆解（Spring Boot + MyBatis + PageHelper） | `application.yml`, `GenomeGene.java`, `GenomeGenePageResponse.java`, `GenomeController.java`, `GenomeServiceImpl.java`, `GenomeMapper.java`, `GenomeMapper.xml`, `ApiExceptionHandler.java` |
| **模块三** | 23 min | 前端源码逐层拆解（Vite + Axios + Vue 3 组件通信） | `vite.config.js`, `api/client.js`, `api/genome.js`, `pages/GenomePage.vue`, `components/GeneTable.vue`, `components/GeneDetailDialog.vue` |
| **模块四** | 04 min | 下节预告：从 `starter` 升级到 `solution` 的两步路线图 | [`lessons/exercises.md`](exercises.md) |

---

## `starter/` 源码结构地图

后端主源码仅含 12 个 Java 文件 + 1 个 Mapper XML；前端仅含 4 个 `.vue` 文件（含入口 `App.vue`）+ 3 个 `.js` API 文件：

```text
starter/
├── backend/src/main/
│   ├── java/org/bioinfo/database/demo/
│   │   ├── BioinfoDatabaseDemoApplication.java  # Spring Boot 启动入口
│   │   ├── controller/ (GenomeController, HealthController)
│   │   ├── service/    (GenomeService, impl/GenomeServiceImpl)
│   │   ├── mapper/     (GenomeMapper)
│   │   ├── entity/     (GenomeChromosome, GenomeGene)
│   │   ├── dto/        (GenomeGenePageResponse, ApiError)
│   │   └── exception/  (DemoException, ApiExceptionHandler)
│   └── resources/
│       ├── application.yml                      # 端口 8080、/api 前缀、数据源与 MyBatis 配置
│       └── mapper/GenomeMapper.xml              # SQL 语句与表字段映射
└── frontend/
    ├── vite.config.js                           # 5173 端口与 /api 反向代理
    └── src/
        ├── api/        (baseUrl.js, client.js, genome.js)
        ├── pages/      (GenomePage.vue)
        └── components/ (GeneTable.vue, GeneDetailDialog.vue)
```

---

## 核心知识点速览

### 一、后端四层架构与职责边界

| 层次 | 核心文件 | 核心职责（应该做什么） | 架构红线（不要做什么） |
|---|---|---|---|
| **配置与数据模型** | `application.yml`、`entity/`、`dto/` | 定义服务端口与 `/api` 前缀；`Entity` 映射数据库表行，`DTO` 组装前端接口返回结构 | 不要混淆表实体与前端分页包装对象 |
| **Controller 层** | `GenomeController.java` | 通过 `@RestController`、`@GetMapping`、`@RequestParam`、`@PathVariable` 接收参数，调用 `Service` 并返回结果 | **绝不写 SQL，不做复杂业务校验** |
| **Service 层** | `GenomeService.java`、`GenomeServiceImpl.java` | 参数清洗（`trim`、空串转 `null`）、合法性校验、调用 `PageHelper.startPage()` 分页并封装 `GenomeGenePageResponse` | **不要在 `PageHelper.startPage()` 之后再做参数校验，不要忘记 `finally` 中 `clearPage()`** |
| **Mapper 层** | `GenomeMapper.java`、`GenomeMapper.xml` | 通过 `namespace`、`id`、`@Param` 绑定方法与 SQL；使用 `<if>` 编写动态 SQL，使用 `#{...}` 安全预编译传参 | **绝不使用 `${...}` 拼接用户输入** |
| **全局异常处理** | `DemoException.java`、`ApiExceptionHandler.java` | 使用 `@RestControllerAdvice` 统一将业务异常与数据库异常转为 `400` / `404` / `503` 标准 JSON | 不要把原始数据库堆栈或密码泄露给前端 |

**阅读后端源码时重点关注的 4 个问题**：
1. **Entity vs DTO**：为什么列表接口返回的是 `GenomeGenePageResponse`（包含 `totalNumber`、`currentPage`、`pageSize`、`geneList`）而不是直接返回 `List<GenomeGene>`？本教学项目为简化代码使用了 `public` 字段。
2. **路径拼接规律**：`context-path` (`/api`) + 类上 `@RequestMapping("/genome")` + 方法上 `@GetMapping("/genes/page")` = `/api/genome/genes/page`。
3. **`PageHelper` 的工作机制**：在 XML 中只需写一条普通 `SELECT ... ORDER BY gene_id_int_pk`，`PageHelper` 会自动拦截并执行 `COUNT` 总数统计与 `LIMIT` 分页。
4. **为什么参数校验必须在 `PageHelper.startPage()` 之前？** `startPage` 会在当前线程挂起分页拦截器；若校验失败抛异常或中间插入其他查询，会导致分页状态错乱，因此必须先校验，并在 `finally` 中调用 `PageHelper.clearPage()`。

---

### 二、前端分层与 Vue 3 核心设计

#### 1. 代理与 API 封装层
- **`vite.config.js`**：开发服务器监听 `5173`，将 `/api` 代理转发至 `http://127.0.0.1:8080`，解决浏览器同源策略（跨域）问题并避免硬编码后端地址。
- **`src/api/client.js` & `src/api/genome.js`**：`client.js` 统一设置了 `baseURL: '/api'`，因此 `genome.js` 中只写 `/genome/genes/page` 等相对路径，**不要重复拼接 `/api` 或主机地址**。

#### 2. 页面主组件 `GenomePage.vue` 的 4 个核心设计
1. **`ref()` 与普通对象 `active` 的分工**：
   - `chrom = ref('')` 绑定在下拉框的 `v-model` 上，变化时需要驱动界面更新，因此用 `ref()`；
   - `active = { chrom: '' }` 仅在 `<script setup>` 内部记录“已点击查询提交的条件”，不直接渲染到模板上，用普通 JS 对象即可。
2. **首屏初始化闭环（`onMounted(init)`）**：
   - 揭晓第 1 次课 F12 的现象：组件挂载后自动执行 `init()`，先请求染色体列表，再自动调用 `query(1)` 加载第 1 页基因。
3. **“草稿条件” vs “已提交条件”分离（重点！）**：
   - 切换下拉框只修改草稿 `chrom`，**不立刻改变 `active.chrom`**；
   - 直接点“下一页”时沿用 `active.chrom`，不会让未提交的草稿污染翻页；
   - 只有点击“查询”执行 `submit()` 时，才把草稿写入 `active.chrom` 并重置回第 1 页 `query(1)`。
4. **异步请求的并发防护**：
   - `busy` 标志配合 `try ... finally` 防止用户重复连点查询或翻页；
   - `detailRequestId` 防止快速切换详情弹窗时，慢返回的旧请求覆盖当前弹窗内容。

#### 3. 子组件通信与原生 HTML 现状
- **`GeneTable.vue`**：通过 `defineProps` 接收 `rows` 和 `busy`；通过 `$emit('detail', g.gene_id_int_pk)` 将**内部整型主键**传回父组件；当无数据时显示“没有匹配结果”（区别于父组件红色报错横幅）。
- **`GeneDetailDialog.vue`**：接收单条基因对象并渲染全部 9 个字段。
- **课后思考（衔接第 3 次课）**：观察 `starter` 中手写的原生 `<table>`、`<select>`、遮罩层 `.veil` 与 CSS——如果正式数据库有几十个页面，全部手写原生 HTML/CSS 会面临什么问题？下节课我们将通过 `solution` 版体验 **Quasar UI 组件库**。

---

## 本课自检与下节准备

### 学完自检
- [ ] 我能说清 `GenomeController`、`GenomeServiceImpl`、`GenomeMapper`、`GenomeMapper.xml` 各自的职责。
- [ ] 我理解为什么 MyBatis XML 必须使用 `#{...}` 而不是 `${...}`，以及为什么 `PageHelper.startPage()` 要放在参数校验之后。
- [ ] 我能解释 `GenomePage.vue` 中 `chrom` 和 `active.chrom` 为什么要分开保存。
- [ ] 我知道点击表格“详情”按钮时，数据是如何通过 `defineEmits` 传回父组件并触发详情弹窗的。

### 下节实战预告（第 3 次课）
下节课将在 `starter/` 上动手修改 **6 个业务文件** 打通全栈关键词搜索，再切换体验 `solution/` 的 **Quasar 组件库** 页面。建议课前浏览 [`lessons/exercises.md`](exercises.md) 和 [`lesson-3-student-outline.md`](lesson-3-student-outline.md) 了解任务要求。
