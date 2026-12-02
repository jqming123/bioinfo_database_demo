# 第 2 次课授课大纲：前后端全局架构拆解 —— 读懂 `starter` 每一层源码

- **课时长度**：60 分钟
- **面向对象**：已完成第 1 次课学习、能用 Navicat 查表并用浏览器 F12 观察请求链路的学员
- **核心目标**：
  1. 彻底读懂后端 `starter/backend` 的四层架构源码（`Controller → Service → Mapper 接口/XML → Entity/DTO`）以及统一异常处理机制。
  2. 彻底读懂前端 `starter/frontend` 的源码结构（`Vite 代理 → Axios 封装 → GenomePage.vue 响应式状态与父子组件通信`）。
  3. 明确每一层“该干什么、不该干什么”，为第 3 次课动手把 `starter` 改造成 `solution` 打下 100% 扎实的代码基础。

---

## 课堂时间分配总览

| 阶段 | 时间 | 教学环节 | 依托的核心文件（均在 `starter/` 下） |
|---|---|---|---|
| **环节一** | 00:00 - 00:05 (05 min) | 复习衔接：把 F12 抓到的请求映射到源码目录树 | `lessons/request-walkthrough.md` |
| **环节二** | 00:05 - 00:33 (28 min) | 后端架构与源码逐层精讲（Spring Boot + MyBatis） | `application.yml`, `GenomeController.java`, `GenomeServiceImpl.java`, `GenomeMapper.java`, `GenomeMapper.xml`, `ApiExceptionHandler.java` |
| **环节三** | 00:33 - 00:56 (23 min) | 前端架构与源码逐层精讲（Vite + Axios + Vue 3） | `vite.config.js`, `api/client.js`, `api/genome.js`, `pages/GenomePage.vue`, `components/GeneTable.vue`, `components/GeneDetailDialog.vue` |
| **环节四** | 00:56 - 01:00 (04 min) | 对比预告：`starter` 离 `solution` 只差哪 6 个文件？ | `lessons/exercises.md` |

---

## 详细授课脚本与讲义

### 环节一：复习衔接 —— 把 F12 抓到的请求映射到源码目录树（5 分钟）

上节课我们在浏览器点击“查询”时，抓到了 `GET /api/genome/genes/page?species_id=1&chrom=1&currentPage=1&pageSize=10`。今天我们按 **“先后端（数据怎么查出来）、后前端（请求怎么发出去、页面怎么画出来）”** 的顺序，把 `starter/` 下的全部核心代码逐行拆开看懂。

展示项目极简目录树（告诉学生：后端主源码包含 12 个 Java 文件和 1 个 Mapper XML；前端包含 4 个 `.vue` 文件（含入口 `App.vue`）及 3 个 `.js` API 文件，所有文件都已整理为清晰的标准缩进格式，没有任何多余代码）：

```text
starter/
├── backend/
│   └── src/main/
│       ├── java/org/bioinfo/database/demo/
│       │   ├── BioinfoDatabaseDemoApplication.java  # 启动入口
│       │   ├── controller/ (GenomeController, HealthController)
│       │   ├── service/    (GenomeService, impl/GenomeServiceImpl)
│       │   ├── mapper/     (GenomeMapper)
│       │   ├── entity/     (GenomeChromosome, GenomeGene)
│       │   ├── dto/        (GenomeGenePageResponse, ApiError)
│       │   └── exception/  (DemoException, ApiExceptionHandler)
│       └── resources/
│           ├── application.yml                      # 端口、/api 前缀、数据库连接
│           └── mapper/GenomeMapper.xml              # SQL 语句与表字段映射
└── frontend/
    ├── vite.config.js                               # 5173 端口与 /api 本地代理
    └── src/
        ├── api/        (baseUrl.js, client.js, genome.js)
        ├── pages/      (GenomePage.vue)
        └── components/ (GeneTable.vue, GeneDetailDialog.vue)
```

---

### 环节二：后端架构与源码逐层精讲（28 分钟）

#### 1. 配置与数据模型层：`application.yml`、`entity/` 与 `dto/`（5 分钟）
- 打开 [`starter/backend/src/main/resources/application.yml`](../starter/backend/src/main/resources/application.yml)：
  - 指出 `server.port: 8080` 和 `server.servlet.context-path: /api`（这就是为什么所有后端接口都以 `/api` 开头）。
  - 指出 `spring.datasource` 连接 `127.0.0.1:3306/bioinfo_database_demo` 以及 `mybatis.mapper-locations: classpath:/mapper/*.xml`。
- 打开 [`GenomeGene.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/entity/GenomeGene.java) 和 [`GenomeGenePageResponse.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/dto/GenomeGenePageResponse.java)：
  - **区分 Entity 与 DTO**：
    - `GenomeGene`（Entity）：和我们在 Navicat「设计表」里看到的 `gene_table` 9 个字段一一对应，代表表里的一行基因。
    - `GenomeGenePageResponse`（DTO）：前端分页不仅要当前页的 10 条基因 `geneList`，还需要知道总共有多少条 `totalNumber`、当前第几页 `currentPage`、每页几条 `pageSize`。DTO 就是把它们打包在一起返回给前端的“快递盒”。
  - **解答课前疑问**：为什么这里的字段都是 `public` 而没写 `private` + `getXxx()/setXxx()`？为了极简教学省掉 Getter/Setter 样板代码；这是本项目明确采用的简化写法。

#### 2. Controller 层：只管“接参数、调 Service、返结果”（5 分钟）
打开 [`GenomeController.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/controller/GenomeController.java)：

```java
@RestController
@RequestMapping("/genome")
public class GenomeController {
  private final GenomeService service;

  public GenomeController(GenomeService service) {
    this.service = service;
  }

  @GetMapping("/chromosomes")
  public List<GenomeChromosome> chromosomes(@RequestParam(defaultValue = "1") int species_id) {
    return service.chromosomes(species_id);
  }

  @GetMapping("/genes/page")
  public GenomeGenePageResponse page(
      @RequestParam(defaultValue = "1") int species_id,
      @RequestParam(required = false) String chrom,
      @RequestParam(defaultValue = "1") Integer currentPage,
      @RequestParam(defaultValue = "10") Integer pageSize) {
    return service.page(species_id, chrom, currentPage, pageSize);
  }

  @GetMapping("/genes/{genePk}")
  public GenomeGene detail(@PathVariable int genePk) {
    return service.detail(genePk);
  }
}
```
- **精讲要点**：
  - 路径拼接：context-path `/api` + 类上 `@RequestMapping("/genome")` + 方法上 `@GetMapping("/genes/page")` = `/api/genome/genes/page`。
  - `@RequestParam(required = false) String chrom`：当用户选“全部”染色体时，前端不传 `chrom`，这里收到的就是 `null`。
  - `@PathVariable int genePk`：把 `/api/genome/genes/7109` 里的 `7109` 提取出来赋给 `genePk`。
  - **依赖注入**：Controller 通过构造器接收必需的 `GenomeService`；单个构造器无需写 `@Autowired`。Controller 将业务判断交给 Service，不在这里拼 SQL。

#### 3. Service 层：参数清洗、防御式校验与 PageHelper 分页（8 分钟）
打开 [`GenomeServiceImpl.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java)（重点看 `page` 方法）：

```java
  public GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize) {
    validateSpecies(speciesId);
    int page = currentPage == null ? 1 : currentPage;
    int size = pageSize == null ? 10 : pageSize;
    if (page < 1 || page > 10000) throw bad("currentPage must be between 1 and 10000");
    if (size < 1 || size > 100) throw bad("pageSize must be between 1 and 100");
    String normalizedChrom = chrom == null ? null : chrom.trim();
    if (normalizedChrom != null && normalizedChrom.isEmpty()) normalizedChrom = null;
    if (normalizedChrom != null && !normalizedChrom.equals("1") && !normalizedChrom.equals("2")) {
      throw bad("chrom must be 1 or 2");
    }
    try {
      PageHelper.startPage(page, size, true);
      List<GenomeGene> rows = mapper.selectGenePage(speciesId, normalizedChrom);
      PageInfo<GenomeGene> info = new PageInfo<>(rows);
      return new GenomeGenePageResponse(info.getTotal(), page, size, rows);
    } finally {
      PageHelper.clearPage();
    }
  }
```
- **精讲要点**：
  1. **参数清洗（Normalization）**：为什么先做 `chrom.trim()`，如果变成空串 `""` 就设为 `null`？（统一把“没传 `chrom`”和“传了空白字符串”归一为 `null`，后面 Mapper XML 只需要判断 `chrom != null` 即可）。
  2. **为什么所有参数校验必须在 `PageHelper.startPage(...)` 之前完成？**
     - `PageHelper.startPage` 会在当前线程（ThreadLocal）挂起一个分页拦截器，拦截紧接着执行的下一条 SQL。如果开启分页后抛异常退出了，或者中间插了别的查询，分页就会错乱！同样，必须在 `finally` 块里调用 `PageHelper.clearPage()` 清理线程状态。
  3. **`PageHelper` 帮我们省掉了什么工作？**
     - 我们在 XML 里只写了一条普通的 `SELECT ... FROM gene_table WHERE ... ORDER BY gene_id_int_pk`。
     - `PageHelper` 自动帮我们生成并执行了两条 SQL：第一条 `SELECT COUNT(0) ...` 算出总条数 `info.getTotal()`；第二条自动在末尾加上 `LIMIT ?, ?` 查出当前页的 10 条数据！

#### 4. Mapper 层与全局异常处理：Java 到 SQL 的桥梁（10 分钟）
打开 [`GenomeMapper.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/mapper/GenomeMapper.java) 与 [`GenomeMapper.xml`](../starter/backend/src/main/resources/mapper/GenomeMapper.xml)：
- **接口与 XML 如何绑定**：
  - XML 第 3 行的 `namespace="org.bioinfo.database.demo.mapper.GenomeMapper"` 对齐接口全限定名。
  - 第 33 行 `<select id="selectGenePage" resultMap="GeneMap">` 对齐接口方法名 `selectGenePage`。
  - 接口参数上的 `@Param("speciesId")` 和 `@Param("chrom")` 对齐 XML 里的 `#{speciesId}` 和 `#{chrom}`。
- **动态 SQL 与安全绑定（第 33~40 行）**：
  ```xml
  <select id="selectGenePage" resultMap="GeneMap">
    SELECT gene_id_int_pk, gene_id, gene_name, species_id, chrom, `start`, `end`, strand, biotype
    FROM gene_table
    WHERE species_id = #{speciesId}
    <if test="chrom != null">
      AND chrom = #{chrom}
    </if>
    ORDER BY gene_id_int_pk
  </select>
  ```
  - 当 `chrom` 为 `null` 时，`<if>` 块不生效，查全部染色体；当 `chrom` 为 `"1"` 时，动态拼上 `AND chrom = #{chrom}`。
  - **铁律强调**：永远用 `#{...}`（JDBC `PreparedStatement` `?` 占位符预编译，天然防 SQL 注入），绝不用 `${...}` 直接拼接用户输入！
- 快速浏览 [`ApiExceptionHandler.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/exception/ApiExceptionHandler.java)：
  - 展示 `@RestControllerAdvice` 如何捕获 `DemoException`（返回 400/404）和数据库连接异常（统一返回 `503 DATABASE_UNAVAILABLE`）。

---

### 环节三：前端架构与源码逐层精讲（23 分钟）

#### 1. 代理与 API 服务层：`vite.config.js` → `client.js` → `genome.js`（6 分钟）
依次打开这 3 个短小精悍的文件：
- [`vite.config.js`](../starter/frontend/vite.config.js)：
  - 前端开发服务跑在 `5173` 端口，配置了 `apiProxy = { '/api': { target: 'http://127.0.0.1:8080', changeOrigin: true } }`。
  - 解释：浏览器有“同源策略”，如果前端直接请求 `http://127.0.0.1:8080` 会遇到跨域（CORS）或部署后地址写死的问题。通过代理，前端只认准同源相对路径 `/api`，由 Vite 在后台转发给 8080。
- [`src/api/client.js`](../starter/frontend/src/api/client.js) 与 [`src/api/genome.js`](../starter/frontend/src/api/genome.js)：
  ```javascript
  export async function getChromosomes(params = {}) {
    const res = await client.get('/genome/chromosomes', { params })
    return res.data
  }

  export async function getGenes(params = {}) {
    const res = await client.get('/genome/genes/page', { params })
    return res.data
  }

  export async function getGene(pk) {
    const res = await client.get(`/genome/genes/${pk}`)
    return res.data
  }
  ```
  - 指出 `client.js` 已经统一设置了 `baseURL: '/api'`，因此 `genome.js` 里写 `/genome/genes/page`，最终发出的就是 `/api/genome/genes/page`（**切勿重复拼接 `/api`**）。

#### 2. 页面主组件：`GenomePage.vue` 逐段精讲（12 分钟）
打开 [`starter/frontend/src/pages/GenomePage.vue`](../starter/frontend/src/pages/GenomePage.vue)（已格式化为 142 行清晰代码，带学生分 4 段读透）：

1. **状态分类与“响应式”认知点破（第 9~25 行）**：
   - **筛选相关（第 9~10、17 行）**：`chromosomes = ref([])`（下拉框选项列表）、`chrom = ref('')`（下拉框当前选中的草稿值）、`active = { chrom: '' }`（**已点击“查询”按钮正式提交的筛选条件**）。
   - **表格与分页相关（第 11~14、24 行）**：`rows = ref([])`（当前页 10 条基因）、`total = ref(0)`（总条数）、`page = ref(1)`、`size = ref(10)`、`pages = computed(() => Math.ceil(total.value / size.value))`（自动计算总页数）。
   - **UI 反馈与弹窗相关（第 15~16、19~22 行）**：`busy = ref(false)`（列表是否加载中）、`error = ref('')`（列表错误提示）、`dlg / detail / detailBusy / detailError`（详情弹窗状态）。
   - **💡 点破零基础必问疑问：为什么 `chrom` 要用 `ref('')` 包裹，而旁边的 `active = { chrom: '' }` 却是普通 JS 对象不用 `ref()`？**
     - 因为 `chrom` 绑定了页面 `<template>` 里的下拉框 `v-model="chrom"`，它的值一变，页面必须实时同步显示，所以必须用 Vue 的响应式 `ref()`；
     - 而 `active` **只在 `<script setup>` 内部点查询或翻页发请求时读取，不需要直接显示在 `<template>` 页面上**（页面不需要因为 `active` 改变而重绘 HTML），所以用最普通的 JS 对象就足够了！理解了这一点，你就真正明白什么变量该用 `ref()` 了。
2. **页面打开时的初始化闭环：`init()` 与 `onMounted(init)`（第 52~59 行 & 第 93 行）**：
   ```javascript
   async function init() {
     try {
       chromosomes.value = await getChromosomes({ species_id: 1 })
       await query(1)
     } catch (e) {
       error.value = message(e)
     }
   }
   // ...
   onMounted(init)
   ```
   - **💡 揭晓第 1 次课 F12 的悬念**：第 1 次课我们一刷新网页，在 F12 `Network` 里立刻看到了 `chromosomes?species_id=1` 和 `page?species_id=1&currentPage=1&pageSize=10` 两条请求。原因就在第 93 行 `onMounted(init)`：页面刚挂载完成时，Vue 自动调用 `init()`，先 `await getChromosomes(...)` 拿到下拉框选项，紧接着 `await query(1)` 查出第 1 页基因列表！
3. **为什么要有 `chrom` 和 `active.chrom` 两个变量？（第 28~50 行 `query()` 与第 61~65 行 `submit()`，重点设计思想！）**
   ```javascript
   function submit() {
     if (busy.value) return
     active.chrom = chrom.value
     query(1, { chrom: active.chrom })
   }
   ```
   - 当用户在下拉框把染色体改成 `2`，但**还没有点“查询”按钮**，而是直接点了底部的“下一页（`query(page + 1)`）”时，`query()` 默认使用的是 `filters = { chrom: active.chrom }`（即上一次已提交的条件）。
   - 只有点击“查询”执行 `submit()` 时，才会把草稿 `chrom.value` 写入 `active.chrom`，并强制回到第 1 页 `query(1)`！这保证了翻页与筛选条件绝对不会错位（**下节课加 `keyword` 搜索框时，完全沿用这一设计**）。
4. **异步请求与防连点保护（第 29~49 行、第 67~83 行）**：
   - `if (busy.value) return; busy.value = true; ... finally { busy.value = false }`：防止用户疯狂连点“查询”或“下一页”发出重复请求。
   - `detailRequestId`（第 26、68、75 行）：防止用户快速打开/关闭详情弹窗时，慢返回的旧请求覆盖新弹窗内容。

#### 3. 子组件通信：`GeneTable.vue` 与 `GeneDetailDialog.vue`（5 分钟）
打开 [`GeneTable.vue`](../starter/frontend/src/components/GeneTable.vue)（42 行）和 [`GeneDetailDialog.vue`](../starter/frontend/src/components/GeneDetailDialog.vue)（25 行）：
- 在 `GeneTable.vue` 中：
  - 第 2~5 行：通过 `defineProps({ rows: { type: Array, default: () => [] }, busy: Boolean })` 接收父组件查出来的 `rows`。
  - 第 36~38 行：当 `<tr v-if="!rows.length">` 时，显示 `{{ busy ? '加载中…' : '没有匹配结果' }}`（区分“0 条正常结果”与父组件红色横幅的“请求报错”）。
  - 第 33 行：点击某行的“详情”按钮时，调用 `$emit('detail', g.gene_id_int_pk)`，把**内部整型主键**通知给父组件的 `@detail="show"`。
- 在 `GeneDetailDialog.vue` 中：
  - 接收父组件查回来的单条基因对象 `gene`，用 `v-for="(v, k) in gene"` 展示完整的 9 个字段（包括内部主键 `gene_id_int_pk` 与 Ensembl `gene_id`）。
- **💡 引导思考原生 HTML 的痛点（为下节课引入 Quasar 组件库埋下伏笔）**：
  - 让大家观察 `starter` 的这两个组件与 `main.css`：在 `starter` 中，为了画一个表格，我们要自己手写 `<table><thead><tbody><tr><th><td>`；为了画一个详情弹窗，我们要自己写 `<div v-if="open" class="veil" @click.self="$emit('close')">` 和 CSS `position: fixed; inset: 0; background: #102a3488` 去画半透明黑底遮罩。
  - 提问：如果一个页面需要表格、下拉框、加载按钮和弹窗，重复手写原生 HTML 与 CSS 会增加哪些维护工作？下节课对比 `solution` 版如何使用 **Quasar 组件库** 实现这些交互。

---

### 环节四：对比预告 —— `starter` 离 `solution` 差哪两步升级？（4 分钟）

告诉学生：经过前两次课，我们已经把 `starter` 版从 MySQL 表结构到前后端每一行代码全部看透了！

下节课（第 3 次课），我们将进行两项激动人心的全栈实战升级，把 `starter` 进化为 `solution`：

1. **升级一：全栈打通“按 `gene_id` 或 `gene_name` 关键词搜索”功能（改动 6 个核心文件）**
   - 后端 Controller：`GenomeController.java`（加 1 个 `@RequestParam` 参数）
   - 后端 Service 接口：`GenomeService.java`（加 1 个 `String keyword` 参数）
   - 后端 Service 实现：`GenomeServiceImpl.java`（加 `keyword` 清洗与 100 字符长度校验）
   - 后端 Mapper 接口：`GenomeMapper.java`（加 1 个 `@Param("keyword")` 参数）
   - 后端 Mapper XML：`GenomeMapper.xml`（加 1 段 `<if test="keyword != null">` 的 `LOCATE` 查询条件）
   - 前端页面组件：`GenomePage.vue`（加 `keyword` 输入框与 `active.keyword` 翻页状态保持）
2. **升级二：从原生 HTML 到 Quasar 组件库**
   - 对比 `starter/frontend`（原生 HTML 标签）与 `solution/frontend`（**Quasar 2.17.2**）：观察请求主流程，以及选项映射和清空输入框的空值处理，再对照 `<q-select>`、`<q-input clearable>`、`<q-btn :loading="busy">`、`<q-table>` 和 `<q-dialog>` 的实现。
