# 第 3 次课授课大纲：从 `starter` 到 `solution` —— 全栈功能开发实战

- **课时长度**：60 分钟
- **面向对象**：已掌握 `starter` 数据层设计与前后端四层源码架构的学员
- **核心目标**：
  1. 严格按照接口契约（`docs/api.md`），在 `starter/backend` 中自顶向下完整实现 `keyword` 参数接收、清洗校验与 MyBatis `LOCATE` 安全子串检索。
  2. 在 `starter/frontend` 中实现关键词搜索输入框、回车查询，以及“输入草稿 `keyword` vs 已生效条件 `active.keyword`”的翻页状态保持，并通过 `verify-api.py --edition solution` 自动化验收。
  3. **组件库实战（`starter` 原生 HTML vs `solution` Quasar 组件库）**：通过对比两版前端代码，掌握 **Quasar** 的 `<q-card>`、`<q-select>`、`<q-input>`、`<q-btn>`、`<q-table>` 和 `<q-dialog>` 用法。

> **💡 课堂防掉队锦囊（上课前先告诉大家）**
> 本节课要在 60 分钟内先现场修改 **5 个后端文件 + 1 个前端文件**打通 `keyword` 搜索，再对比体验 `solution` 版的 **Quasar 组件库**。零基础第一次手敲代码时，很容易因为少写一个括号、拼错 `keyword` 或 XML 没写 `&gt;` 而报错。
> **防掉队法则**：如果课堂上某一步手敲报错、30 秒内没看出拼写问题，**千万不要卡在原地错过后面的讲解**——请直接打开 [`lessons/answers.md`](answers.md)，把对应步骤的标准代码块复制粘贴进去跟上大部队，等下课后再删掉自己重敲一遍！

---

## 课堂时间分配总览

| 阶段 | 时间 | 教学环节 | 依托的核心文件 |
|---|---|---|---|
| **环节一** | 00:00 - 00:05 (05 min) | 需求拆解：为什么要把 `keyword` 做成普通子串匹配？ | `docs/api.md`, `lessons/exercises.md` |
| **环节二** | 00:05 - 00:28 (23 min) | 后端编码实战：修改 5 个文件打通 `/api/genome/genes/page?keyword=...` | `starter/backend` 下的 `GenomeController.java`, `GenomeService.java`, `GenomeServiceImpl.java`, `GenomeMapper.java`, `GenomeMapper.xml` |
| **环节三** | 00:28 - 00:44 (16 min) | 前端编码与联调验收：在 `starter` 接入搜索框、边界测试与脚本验收 | `starter/frontend/src/pages/GenomePage.vue`, `scripts/verify-api.py` |
| **环节四** | 00:44 - 01:00 (16 min) | 从原生 HTML 到 Quasar 组件库：对比 `solution` 版 | `solution/frontend/src/main.js`, `GenomePage.vue`, `GeneTable.vue`, `GeneDetailDialog.vue` |

---

## 详细授课脚本与实操步骤

### 环节一：需求拆解 —— 先读契约再写代码（5 分钟）

带领学生打开 [`docs/api.md`](../docs/api.md) 和 [`lessons/exercises.md`](exercises.md)，明确今天要给 `/api/genome/genes/page` 增加的 `keyword` 功能契约：

1. **搜哪几个字段？**
   - 在 `gene_table` 的 `gene_id`（如 `ENSG00000186092`）**或** `gene_name`（如 `OR4F5`）中搜索。
2. **匹配规则是什么？**
   - **不区分大小写**（搜 `or4f5`、`OR4F5`、`Or4f5` 命中相同结果）。
   - **普通子串匹配**：用户输入 `%` 或 `_` 时，必须把它们当作普通字符处理，**绝不能像 SQL `LIKE '%_%'` 那样变成通配符把全表查出来！**
   - **与染色体筛选组合**：如果同时选了染色体 `1` 且输入了关键词，必须同时满足两个条件，并依然按 `gene_id_int_pk` 升序分页。
3. **参数清洗与校验规则是什么？**
   - 自动去除首尾空格（`trim()`）；如果去除空格后是空字符串 `""`，视为不筛选（等同于未传 `keyword`）。
   - `trim()` 后长度如果超过 **100 个字符**，后端必须拒绝查询，返回 HTTP `400`（`code: "INVALID_ARGUMENT"`）。
4. **前端交互规则是什么？**
   - 输入框里打字只是“草稿”，只有点击“查询”按钮（或按回车）时才正式提交，并自动回到第 **1** 页。
   - 点击“上一页 / 下一页”翻页时，必须沿用**已提交**的关键词，不能把输入框里还没点查询的草稿带出去。

---

### 环节二：后端编码实战 —— 5 步打通 `keyword` 接口（23 分钟）

> **课堂组织建议**：讲师在投屏上打开 `starter/backend`，带学生按 **Controller → Service 接口 → Service 实现 → Mapper 接口 → Mapper XML** 的请求流向依次修改，最后重启后端单独用浏览器验证接口。

#### Step 1：修改 `GenomeController.java`（接收可选参数 `keyword`，3 分钟）
打开 [`starter/backend/src/main/java/org/bioinfo/database/demo/controller/GenomeController.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/controller/GenomeController.java) 的 `page` 方法：
- 在 `page(...)` 方法参数列表末尾加上 `@RequestParam(required = false) String keyword`，并传给 `service.page(...)`：
  ```java
  @GetMapping("/genes/page")
  public GenomeGenePageResponse page(
      @RequestParam(defaultValue = "1") int species_id,
      @RequestParam(required = false) String chrom,
      @RequestParam(defaultValue = "1") Integer currentPage,
      @RequestParam(defaultValue = "10") Integer pageSize,
      @RequestParam(required = false) String keyword) {
    return service.page(species_id, chrom, currentPage, pageSize, keyword);
  }
  ```

#### Step 2：修改 `GenomeService.java` 接口（同步方法签名，2 分钟）
打开 [`starter/backend/src/main/java/org/bioinfo/database/demo/service/GenomeService.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/service/GenomeService.java)（第 11 行）：
- 将 `page` 方法签名更新为 5 个参数：
  ```java
  GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize, String keyword);
  ```

#### Step 3：修改 `GenomeServiceImpl.java`（清洗、校验并传参，6 分钟）
打开 [`starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java) 的 `page` 方法：
- 先在 `page(...)` 方法参数列表末尾加上 `, String keyword`。
- 参照 `normalizedChrom` 的写法，在 `PageHelper.startPage(...)` **之前**加入 `keyword` 的清洗与校验：
  ```java
    String normalizedKeyword = keyword == null ? null : keyword.trim();
    if (normalizedKeyword != null && normalizedKeyword.length() > 100) {
      throw bad("keyword must be at most 100 characters");
    }
    if (normalizedKeyword != null && normalizedKeyword.isEmpty()) {
      normalizedKeyword = null;
    }
  ```
- 然后把 `normalizedKeyword` 传给 Mapper：
  ```java
      List<GenomeGene> rows = mapper.selectGenePage(speciesId, normalizedChrom, normalizedKeyword);
  ```
- **课堂提问**：为什么要先 `trim()` 再判断 `length() > 100` 和 `isEmpty()`？（符合 `docs/api.md` 中“trim 后最多 100 字符，空串不筛选”的规范，且校验必须在 `PageHelper.startPage` 之前）。

#### Step 4：修改 `GenomeMapper.java` 接口（添加 `@Param("keyword")`，2 分钟）
打开 [`starter/backend/src/main/java/org/bioinfo/database/demo/mapper/GenomeMapper.java`](../starter/backend/src/main/java/org/bioinfo/database/demo/mapper/GenomeMapper.java)（第 13~15 行）：
- 在 `selectGenePage` 方法中增加第 3 个参数：
  ```java
  List<GenomeGene> selectGenePage(
      @Param("speciesId") int speciesId,
      @Param("chrom") String chrom,
      @Param("keyword") String keyword);
  ```

#### Step 5：修改 `GenomeMapper.xml`（编写动态 SQL，重点讲透 3 个坑，7 分钟）
打开 [`starter/backend/src/main/resources/mapper/GenomeMapper.xml`](../starter/backend/src/main/resources/mapper/GenomeMapper.xml)（第 33~41 行）：
- 找到 `<select id="selectGenePage" resultMap="GeneMap">`，在 `<if test="chrom != null">` 后面、`ORDER BY gene_id_int_pk` 前面，加上 `keyword` 的 `<if>` 块：
  ```xml
  <select id="selectGenePage" resultMap="GeneMap">
    SELECT gene_id_int_pk, gene_id, gene_name, species_id, chrom, `start`, `end`, strand, biotype
    FROM gene_table
    WHERE species_id = #{speciesId}
    <if test="chrom != null">
      AND chrom = #{chrom}
    </if>
    <if test="keyword != null">
      AND (LOCATE(LOWER(#{keyword}), LOWER(gene_id)) &gt; 0
           OR LOCATE(LOWER(#{keyword}), LOWER(COALESCE(gene_name, ''))) &gt; 0)
    </if>
    ORDER BY gene_id_int_pk
  </select>
  ```
- **🚨 课堂重点剖析的 3 个 SQL 必考陷阱**（可随时在 **Navicat「新建查询」** 窗口里运行验证）：
  1. **陷阱一：为什么外层必须有括号 `AND ( ... OR ... )`？**
     - SQL 中 `AND` 的优先级高于 `OR`！如果写成 `WHERE species_id=1 AND chrom='1' AND LOCATE(..., gene_id)>0 OR LOCATE(..., gene_name)>0`，那么只要 `gene_name` 匹配，哪怕它是 **2 号染色体** 的基因也会被查出来，导致染色体筛选失效！
  2. **陷阱二：为什么用 `LOCATE(LOWER(#{keyword}), ...)` 而不用 `LIKE CONCAT('%', #{keyword}, '%')`？**
     - 在 SQL 的 `LIKE` 中，`%` 代表任意长度字符，`_` 代表单个任意字符（基因 ID 和 symbol 里经常包含下划线或特殊符号）。如果用 `LIKE`，用户输入 `_` 或 `%` 就会把所有含任意字符的基因全部查出来；而 `LOCATE(substr, str) > 0` 是纯粹的普通子串查找，`%` 和 `_` 只会被当作普通字符对待！
  3. **陷阱三：为什么要写 `COALESCE(gene_name, '')`，以及为什么 XML 里大于号写 `&gt; 0`？**
     - 第 1 次课我们在 Navicat 里看到，`gene_table` 里部分基因的 `gene_name` 是 `NULL`。用 `COALESCE(gene_name, '')` 把 `NULL` 转成空串更直观安全；`&gt;` 是 XML 文件中 `>` 的标准转义写法。

#### Step 6：重启后端，独立验证后端接口（3 分钟）

> **🔄 零基础必背：什么时候要重启？什么时候不用重启？**
> - **改了后端代码（`.java` 或 `.xml`）** → **必须重启后端**！Java 是编译型语言，改完文件后必须在运行 `start-backend.py` 的终端按 `Ctrl + C` 停止旧进程，再重新运行 `python scripts/start-backend.py --edition starter` 重新编译启动，浏览器请求才会生效！
> - **改了前端代码（`.vue` 或 `.js`）** → **无需重启前端**！在编辑器保存文件（`Ctrl + S` / `Cmd + S`）后，Vite 的**模块热更新（HMR）**会自动把改动即时推送到浏览器页面。

先按[参考答案的测试修改步骤](answers.md#更新两处后端测试)，给两处旧的 `service.page(...)` 调用补上第五个参数 `null`（不按关键词筛选）。后端启动时会先编译测试，漏改会导致启动失败。

在后端终端按 `Ctrl + C` 停止并重新运行 `python scripts/start-backend.py --edition starter`，启动完成后在浏览器地址栏直接测试：
- 测试正常搜索：`http://127.0.0.1:8080/api/genome/genes/page?keyword=ENSG00000223972`（返回 1 条）
- 测试忽略大小写：`http://127.0.0.1:8080/api/genome/genes/page?keyword=ddx11l1`（命中 `DDX11L1`）
- 测试 `%` 不当通配符：`http://127.0.0.1:8080/api/genome/genes/page?keyword=%25`（`%25` 是 `%` 的 URL 编码，应返回 `totalNumber: 0`，而不是 12795！）

---

### 环节三：前端编码与全栈联调验收 —— 先在 `starter` 跑通关键词搜索（16 分钟）

#### Step 1：检查 API 层 `frontend/src/api/genome.js`（1 分钟）
打开 [`starter/frontend/src/api/genome.js`](../starter/frontend/src/api/genome.js)：
```javascript
export async function getGenes(params = {}) {
  const res = await client.get('/genome/genes/page', { params })
  return res.data
}
```
- 引导学生发现：因为 `getGenes` 直接把传入的 `params` 对象交给 Axios 的 `{ params }`，只要我们在 `GenomePage.vue` 调用 `getGenes({ ..., keyword })`，Axios 就会自动把 `keyword` 拼到 URL 查询参数并自动完成 URL 编码（连 `%`、空格都不用我们手动转义），所以 `genome.js` 甚至一行都不用改！

#### Step 2：修改 `starter/frontend/src/pages/GenomePage.vue` 的 `<script setup>`（6 分钟）
打开 [`starter/frontend/src/pages/GenomePage.vue`](../starter/frontend/src/pages/GenomePage.vue)，修改 3 处：

1. **第 9~18 行（状态定义区）：增加输入框草稿 `const keyword = ref('')` 与已生效条件 `active.keyword`**：
   ```javascript
   const chromosomes = ref([])
   const chrom = ref('')
   const keyword = ref('')
   const rows = ref([])
   const total = ref(0)
   const page = ref(1)
   const size = ref(10)
   const busy = ref(false)
   const error = ref('')
   const active = { chrom: '', keyword: '' }
   ```
2. **第 28~51 行：修改 `query()` 函数，将 `active.keyword` 传给 `getGenes`**：
   ```javascript
   async function query(p = 1, filters = { chrom: active.chrom, keyword: active.keyword }) {
     if (busy.value) return
     const submitted = { chrom: filters.chrom, keyword: filters.keyword }
     busy.value = true
     error.value = ''
     page.value = p
     try {
       const d = await getGenes({
         species_id: 1,
         chrom: submitted.chrom || undefined,
         keyword: submitted.keyword || undefined,
         currentPage: p,
         pageSize: size.value
       })
       rows.value = d.geneList
       total.value = d.totalNumber
     } catch (e) {
       rows.value = []
       total.value = 0
       error.value = message(e)
     } finally {
       busy.value = false
     }
   }
   ```
   - **细节提示**：为什么要写 `keyword: submitted.keyword || undefined`？因为当 `submitted.keyword` 是空字符串 `''` 时，转成 `undefined` 可以让 Axios 自动省略 `?keyword=` 这个参数，让浏览器 Network 里的 URL 更干净。
3. **第 61~67 行：修改 `submit()` 函数，点击“查询”时同步草稿并回到第 1 页**：
   ```javascript
   function submit() {
     if (busy.value) return
     active.chrom = chrom.value
     active.keyword = keyword.value.trim()
     query(1, { chrom: active.chrom, keyword: active.keyword })
   }
   ```

#### Step 3：修改 `starter/frontend/src/pages/GenomePage.vue` 的 `<template>`（3 分钟）
在 `<div class="filters">`（第 108~120 行）中，在染色体 `<label>...</label>` 后面、`<button :disabled="busy" @click="submit">查询</button>` 前面，加上原生关键词输入框：

```html
        <label>关键词
          <input
            v-model="keyword"
            maxlength="100"
            placeholder="gene ID 或名称"
            @keyup.enter="submit"
          />
        </label>
```
- **讲清 3 个用户体验细节**：
  - `v-model="keyword"`：把输入框的值双向绑定到草稿变量 `keyword`。
  - `maxlength="100"`：前端与后端的 100 字符限制保持一致。
  - `@keyup.enter="submit"`：用户输入完关键词按回车键，也能直接触发 `submit` 查询，无需非得拿鼠标点按钮。
- **保存文件（`Ctrl + S`）**：提醒学生**前端不用重启**，保存后直接切回浏览器看效果！

#### Step 4：浏览器边界测试与自动化验收脚本通关（6 分钟）
1. **浏览器手工交互验证（4 分钟）**：
   - **大小写与染色体组合测试**：输入 `or4f` 点查询，再切换染色体 `1` / `2` 点查询，确认外层括号生效。
   - **“草稿 vs 已提交”翻页测试（高光时刻！）**：先清空关键词点“查询”（共 12,795 条，第 1 页）→ 在输入框里输入 `NOT_EXIST_GENE`，但**故意不点“查询”按钮**，直接点表格下方 **“下一页”** → 观察 F12 `Network`：发出的第 2 页请求**没有带 `keyword=NOT_EXIST_GENE`**！只有点击“查询”后，新关键词才正式生效并回到第 1 页。
   - **空结果 vs 错误状态区分**：搜 `ZZZZZZ_NO_HIT`，显示“共 0 条 / 没有匹配结果”，但不会弹出红色报错横幅（HTTP 200 正常返回空数组）。
2. **运行自动化验收脚本（2 分钟）**：
   在终端 3 对大家刚刚改造完的后端运行 **`solution` 标准** 的自动化接口验收脚本：
   ```bash
   python scripts/verify-api.py --edition solution
   ```
   当终端所有检查输出 `[OK]` 且 `Failures: 0` 时，宣布大家已经从零打通了全栈关键词检索链路！

---

### 环节四：从原生 HTML 到 Quasar 组件库 —— 对比 `solution` 版（16 分钟）

> **教学设计意图**：此时学生的 `starter` 后端已经具备完整的 `solution` 接口能力。讲师带大家把前端从原生 HTML 版切换到 **Quasar 2.17.2 组件库版**，对比组件库的引入和使用方式。

#### 1. 现场切换启动 `solution` 版前端，直观感受视觉与交互升级（3 分钟）
在运行前端的 **终端 2** 按 `Ctrl + C` 停止 `starter` 前端，切换到 `solution` 版前端（保持刚才改好的后端继续运行在 `8080` 即可）：
```bash
# 首次运行 solution 前端需安装包含 Quasar 的依赖
cd solution/frontend
npm ci
cd ../..
python scripts/start-frontend.py --edition solution
```
刷新浏览器 `http://localhost:5173/`，带学生直观体验 **Quasar 组件库** 带来的 4 个开箱即用提升：
1. **带悬浮标签与一键清空的输入框（`<q-input clearable>`）**：在关键词框输入文字后，右侧自动出现一个小叉号图标，点击即可一键清空。
2. **带旋转加载动画的按钮（`<q-btn :loading="busy">`）**：点击“查询”瞬间，按钮自动变成转圈动画并防连点。
3. **专业数据表格（`<q-table>`）**：表头对齐、边框、加载进度条与空数据提示全部标准化，无需手写一行 `<table>` CSS。
4. **自带毛玻璃遮罩与键盘交互的弹窗（`<q-dialog>`）**：点击某行“详情”，弹出平滑动画卡片，点击遮罩外部或按键盘 `Esc` 键即可自动关闭。

#### 2. 拆解 Quasar 是如何引入并替代原生 HTML 的（9 分钟）

讲师在编辑器中左右分屏对比 `starter/frontend` 与 `solution/frontend`：

##### ① 组件库是怎么装进项目的？（看 3 个配置文件，2 分钟）
- 打开 [`solution/frontend/package.json`](../solution/frontend/package.json)：
  - 对比 `starter` 只有 `vue` 和 `axios`，`solution` 增加了 `"quasar": "2.17.2"`、图标库 `"@quasar/extras": "1.16.8"` 以及构建插件 `"@quasar/vite-plugin": "1.9.0"`。
- 打开 [`solution/frontend/src/main.js`](../solution/frontend/src/main.js)：
  ```javascript
  import { createApp } from 'vue'
  import { Quasar } from 'quasar'
  import '@quasar/extras/material-icons/material-icons.css'
  import 'quasar/dist/quasar.css'
  import App from './App.vue'
  import './styles/main.css'

  const app = createApp(App)
  app.use(Quasar, { plugins: {} })
  app.mount('#app')
  ```
  - 解释：引入 Quasar 的 CSS 样式表，并通过 `app.use(Quasar)` 注册插件后，还需配合下面的 Vite 插件配置，才能在模板中按需使用 `<q-*>` 组件。

- 打开 [`solution/frontend/vite.config.js`](../solution/frontend/vite.config.js)：导入 `quasar` 和 `transformAssetUrls`，在 `vue({ template: { transformAssetUrls } })` 后注册 `quasar()`。该插件负责模板中的 Quasar 组件按需导入。

##### ② 对比 `GenomePage.vue`：`<script setup>` 业务逻辑不变，`<template>` 全面组件化（3 分钟）
左右对比 `starter` 与 [`solution/frontend/src/pages/GenomePage.vue`](../solution/frontend/src/pages/GenomePage.vue)：
- **先看 `<script setup>`**：
  - 引导学生发现：请求与状态主流程保持一致，但 `submit()` 要用 `(keyword.value || '').trim()` 处理 `q-input clearable` 清空后可能返回的 `null`。此外增加了把染色体数组转成 `<q-select>` 需要的 `{ label, value }` 选项格式：
    ```javascript
    const chromOptions = computed(() => [
      { label: '全部', value: '' },
      ...chromosomes.value.map(c => ({ label: `${c.chrom}（${c.gene_count}）`, value: c.chrom }))
    ])
    ```
  - **核心结论**：**UI 组件库只负责把 `<template>` 视图画得更漂亮、更好用，完全不会侵入你写好的请求与状态逻辑！**
- **再看 `<template>` 里的表单组件替换**：
  ```html
  <q-select
    v-model="chrom"
    :options="chromOptions"
    label="染色体"
    outlined dense emit-value map-options
  />
  <q-input
    v-model="keyword"
    label="关键词"
    placeholder="gene ID 或名称"
    maxlength="100"
    outlined dense clearable
    @keyup.enter="submit"
  />
  <q-btn color="teal-8" unelevated label="查询" :loading="busy" :disable="busy" @click="submit" />
  ```
  - 解释常用 Props：`outlined`（外框线风格）、`dense`（紧凑高度，生信后台高频属性）、`clearable`（一键清空按钮）、`emit-value` + `map-options`（让 `<q-select>` 直接把选中的 `value` 字符串绑定给 `chrom`，而不是绑定整个 `{label, value}` 对象）。

##### ③ 对比 `GeneTable.vue`：从手写 `<table>` 到配置驱动的 `<q-table>`（2 分钟）
打开 [`solution/frontend/src/components/GeneTable.vue`](../solution/frontend/src/components/GeneTable.vue)：
- 在 `starter` 里，我们要手写 `<thead><th>` 和 `<tbody><tr v-for="g in rows"><td>`。
- 在 `solution` 的 Quasar `<q-table>` 里，采用的是**“列定义数组 `columns` + 数据数组 `rows` + 自定义单元格插槽 `#body-cell-列名`”**的标准范式：
  ```javascript
  const columns = [
    { name: 'gene_id_int_pk', label: '内部主键', field: 'gene_id_int_pk', align: 'left' },
    { name: 'gene_id', label: 'gene_id', field: 'gene_id', align: 'left' },
    { name: 'gene_name', label: '名称', field: 'gene_name', align: 'left', format: v => v || '—' },
    // ...
    { name: 'actions', label: '操作', field: 'gene_id_int_pk', align: 'left' }
  ]
  ```
  ```html
  <q-table flat bordered :rows="rows" :columns="columns" row-key="gene_id_int_pk" :loading="busy" ...>
    <template #body-cell-actions="props">
      <q-td :props="props">
        <q-btn dense flat color="teal-8" label="详情" @click="$emit('detail', props.row.gene_id_int_pk)" />
      </q-td>
    </template>
  </q-table>
  ```
  - 强调：普通文本列直接由 `columns` 自动渲染（还能用 `format: v => v || '—'` 优雅处理 `NULL`），只有需要放按钮或超链接的特殊列，才用 `<template #body-cell-actions="props">` 插槽定制！

##### ④ 对比 `GeneDetailDialog.vue`：用 `<q-dialog>` 告别手写 `.veil` 遮罩层（2 分钟）
打开 [`solution/frontend/src/components/GeneDetailDialog.vue`](../solution/frontend/src/components/GeneDetailDialog.vue)：
- `starter` 里手写的 `<div v-if="open" class="veil" @click.self="$emit('close')">` 和几十行定位 CSS 全部消失，换成了 `<q-dialog :model-value="open" @update:model-value="v => !v && $emit('close')">` 搭配 `<q-card>` 与 `<q-markup-table>`。

#### 3. 结课回顾：独立完成本项目的请求链路（4 分钟）
在课程最后 4 分钟，讲师打开 `solution/frontend/src/pages/GenomePage.vue` 与 `solution/backend/src/main/java/org/bioinfo/database/demo/controller/GenomeController.java`，请学生从页面输入追踪到数据库查询，再从接口 JSON 追踪回页面表格。

- **结课总结**：
  - 本项目已打通 **`MySQL → Spring Boot + MyBatis + PageHelper → Vue 3 + Quasar + Axios + Vite`** 的请求链路。
  - 学生可以在本教学项目中继续扩展查询条件、错误提示和页面组件，并使用现有数据、接口文档与验收脚本核对结果。
