# 关键词练习参考答案（6 个业务文件）

以第 3 课为准：先在 starter 的原生 HTML 页面上完成关键词搜索，再对比 solution 的 Quasar 页面。starter 现有自动化测试覆盖已完成的功能；关键词练习完成后，运行 solution 标准的接口验收脚本。

## 可整文件替换的答案

以下 6 个代码块均为完整文件。复制到对应的 starter 路径即可；不要把 Markdown 围栏复制到源码中。完成前 5 个后端业务文件并[更新两处后端测试](#更新两处后端测试)后，停止旧后端并在根目录运行 `python scripts/start-backend.py --edition starter`；前端保存后由 Vite 热更新。

### 1. `starter/backend/src/main/java/org/bioinfo/database/demo/controller/GenomeController.java`

```java
package org.bioinfo.database.demo.controller;

import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;
import org.bioinfo.database.demo.service.GenomeService;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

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
      @RequestParam(defaultValue = "10") Integer pageSize,
      @RequestParam(required = false) String keyword) {
    return service.page(species_id, chrom, currentPage, pageSize, keyword);
  }

  @GetMapping("/genes/{genePk}")
  public GenomeGene detail(@PathVariable int genePk) {
    return service.detail(genePk);
  }
}
```

### 2. `starter/backend/src/main/java/org/bioinfo/database/demo/service/GenomeService.java`

```java
package org.bioinfo.database.demo.service;

import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;

public interface GenomeService {
  List<GenomeChromosome> chromosomes(int speciesId);

  GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize, String keyword);

  GenomeGene detail(int genePk);
}
```

### 3. `starter/backend/src/main/java/org/bioinfo/database/demo/service/impl/GenomeServiceImpl.java`

```java
package org.bioinfo.database.demo.service.impl;

import com.github.pagehelper.PageHelper;
import com.github.pagehelper.PageInfo;
import java.util.List;
import org.bioinfo.database.demo.dto.GenomeGenePageResponse;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;
import org.bioinfo.database.demo.exception.DemoException;
import org.bioinfo.database.demo.mapper.GenomeMapper;
import org.bioinfo.database.demo.service.GenomeService;
import org.springframework.stereotype.Service;

@Service
public class GenomeServiceImpl implements GenomeService {
  private final GenomeMapper mapper;

  public GenomeServiceImpl(GenomeMapper mapper) {
    this.mapper = mapper;
  }

  public List<GenomeChromosome> chromosomes(int speciesId) {
    validateSpecies(speciesId);
    return mapper.selectChromosomes(speciesId);
  }

  public GenomeGenePageResponse page(int speciesId, String chrom, Integer currentPage, Integer pageSize, String keyword) {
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
    String normalizedKeyword = keyword == null ? null : keyword.trim();
    if (normalizedKeyword != null && normalizedKeyword.length() > 100) {
      throw bad("keyword must be at most 100 characters");
    }
    if (normalizedKeyword != null && normalizedKeyword.isEmpty()) {
      normalizedKeyword = null;
    }
    try {
      PageHelper.startPage(page, size, true);
      List<GenomeGene> rows = mapper.selectGenePage(speciesId, normalizedChrom, normalizedKeyword);
      PageInfo<GenomeGene> info = new PageInfo<>(rows);
      return new GenomeGenePageResponse(info.getTotal(), page, size, rows);
    } finally {
      PageHelper.clearPage();
    }
  }

  public GenomeGene detail(int genePk) {
    if (genePk < 1) throw bad("genePk must be positive");
    GenomeGene gene = mapper.selectGeneByPk(genePk, 1);
    if (gene == null) throw new DemoException("GENE_NOT_FOUND", "Gene not found", 404);
    return gene;
  }

  private void validateSpecies(int speciesId) {
    if (speciesId != 1) throw bad("species_id must be 1");
  }

  private DemoException bad(String message) {
    return new DemoException("INVALID_ARGUMENT", message, 400);
  }
}
```

### 4. `starter/backend/src/main/java/org/bioinfo/database/demo/mapper/GenomeMapper.java`

```java
package org.bioinfo.database.demo.mapper;

import java.util.List;
import org.apache.ibatis.annotations.Mapper;
import org.apache.ibatis.annotations.Param;
import org.bioinfo.database.demo.entity.GenomeChromosome;
import org.bioinfo.database.demo.entity.GenomeGene;

@Mapper
public interface GenomeMapper {
  List<GenomeChromosome> selectChromosomes(@Param("speciesId") int speciesId);

  List<GenomeGene> selectGenePage(
      @Param("speciesId") int speciesId,
      @Param("chrom") String chrom,
      @Param("keyword") String keyword);

  GenomeGene selectGeneByPk(
      @Param("genePk") int genePk,
      @Param("speciesId") int speciesId);
}
```

### 5. `starter/backend/src/main/resources/mapper/GenomeMapper.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN" "https://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="org.bioinfo.database.demo.mapper.GenomeMapper">

  <resultMap id="GeneMap" type="org.bioinfo.database.demo.entity.GenomeGene">
    <id column="gene_id_int_pk" property="gene_id_int_pk"/>
    <result column="gene_id" property="gene_id"/>
    <result column="gene_name" property="gene_name"/>
    <result column="species_id" property="species_id"/>
    <result column="chrom" property="chrom"/>
    <result column="start" property="start"/>
    <result column="end" property="end"/>
    <result column="strand" property="strand"/>
    <result column="biotype" property="biotype"/>
  </resultMap>

  <resultMap id="ChromMap" type="org.bioinfo.database.demo.entity.GenomeChromosome">
    <id column="chrom" property="chrom"/>
    <result column="species_id" property="species_id"/>
    <result column="length" property="length"/>
    <result column="gene_count" property="gene_count"/>
  </resultMap>

  <select id="selectChromosomes" resultMap="ChromMap">
    SELECT c.species_id, c.chrom, c.length, COUNT(g.gene_id_int_pk) AS gene_count
    FROM chrom_table c
    LEFT JOIN gene_table g ON g.species_id = c.species_id AND g.chrom = c.chrom
    WHERE c.species_id = #{speciesId}
    GROUP BY c.species_id, c.chrom, c.length
    ORDER BY c.chrom
  </select>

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

  <select id="selectGeneByPk" resultMap="GeneMap">
    SELECT gene_id_int_pk, gene_id, gene_name, species_id, chrom, `start`, `end`, strand, biotype
    FROM gene_table
    WHERE gene_id_int_pk = #{genePk} AND species_id = #{speciesId}
  </select>

</mapper>
```

### 6. `starter/frontend/src/pages/GenomePage.vue`

```vue
<script setup>
import { ref, onMounted, computed } from 'vue'
import headers from '../assets/json/pageHeaders.json'
import meta from '../assets/json/demoMeta.json'
import { getChromosomes, getGenes, getGene } from '../api/genome'
import GeneTable from '../components/GeneTable.vue'
import GeneDetailDialog from '../components/GeneDetailDialog.vue'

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

const dlg = ref(false)
const detail = ref(null)
const detailBusy = ref(false)
const detailError = ref('')

const pages = computed(() => Math.ceil(total.value / size.value))
const message = e => e?.response?.data?.message || '请求失败；请检查服务、数据库和筛选条件'
let detailRequestId = 0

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

async function init() {
  try {
    chromosomes.value = await getChromosomes({ species_id: 1 })
    await query(1)
  } catch (e) {
    error.value = message(e)
  }
}

function submit() {
  if (busy.value) return
  active.chrom = chrom.value
  active.keyword = keyword.value.trim()
  query(1, { chrom: active.chrom, keyword: active.keyword })
}

async function show(pk) {
  const requestId = ++detailRequestId
  dlg.value = true
  detail.value = null
  detailError.value = ''
  detailBusy.value = true
  try {
    const result = await getGene(pk)
    if (requestId === detailRequestId) detail.value = result
  } catch (e) {
    if (requestId === detailRequestId) {
      detailError.value = e?.response?.status === 404 ? '未找到该基因' : message(e)
    }
  } finally {
    if (requestId === detailRequestId) detailBusy.value = false
  }
}

function close() {
  ++detailRequestId
  dlg.value = false
  detail.value = null
  detailError.value = ''
  detailBusy.value = false
}

onMounted(init)
</script>

<template>
  <main class="shell">
    <header>
      <p class="eyebrow">{{ headers.eyebrow }}</p>
      <h1>{{ headers.title }}</h1>
      <p>{{ headers.lead }}</p>
    </header>

    <section class="notice">
      <b>Ensembl release {{ meta.ensembl_release }} · {{ meta.assembly }}</b>：{{ meta.species }} 的真实基因注释，共 {{ meta.gene_count }} 条；染色体 1 为 {{ meta.chromosome_counts['1'] }} 条，染色体 2 为 {{ meta.chromosome_counts['2'] }} 条。仅展示染色体 1、2。
    </section>

    <section class="panel">
      <div class="filters">
        <label>染色体
          <select v-model="chrom">
            <option value="">全部</option>
            <option v-for="c in chromosomes" :key="c.chrom" :value="c.chrom">
              {{ c.chrom }}（{{ c.gene_count }}）
            </option>
          </select>
        </label>
        <label>关键词
          <input v-model="keyword" maxlength="100" placeholder="gene ID 或名称" @keyup.enter="submit" />
        </label>
        <button :disabled="busy" @click="submit">查询</button>
      </div>

      <p v-if="error" class="error">{{ error }}</p>
      <p class="count">{{ busy ? '正在查询…' : `共 ${total} 条` }}</p>

      <GeneTable :rows="rows" :busy="busy" @detail="show" />

      <div class="paging">
        <button :disabled="busy || page <= 1" @click="query(page - 1)">上一页</button>
        <span>第 {{ page }} / {{ pages || 0 }} 页</span>
        <button :disabled="busy || page >= pages" @click="query(page + 1)">下一页</button>
      </div>
    </section>

    <GeneDetailDialog
      :open="dlg"
      :gene="detail"
      :busy="detailBusy"
      :error="detailError"
      @close="close"
    />

    <footer>bioinfo_database_demo · 单物种 · 两张表 · 单一查询链路</footer>
  </main>
</template>
```

保持改好的 starter 后端运行，用 `python scripts/verify-api.py --edition solution` 按关键词功能标准验收。切换 solution 前端前先停止 starter 前端，两版共用 5173 端口。

## 更新两处后端测试

替换前 5 个后端业务文件后、重启前，在 `starter/backend/src/test/java/org/bioinfo/database/demo/` 下同步更新两处调用。原有测试都不传关键词，第五个参数用 `null`。启动后端时 Maven 会先编译测试，因此这一步不能跳过。

- [`GenomeControllerWebTest.java`](../starter/backend/src/test/java/org/bioinfo/database/demo/controller/GenomeControllerWebTest.java)：把分页调用改为 `when(service.page(1, "1", 2, 5, null))`。
- [`GenomeServiceImplTest.java`](../starter/backend/src/test/java/org/bioinfo/database/demo/service/GenomeServiceImplTest.java)：把分页调用改为 `() -> service.page(1, "1", 1, 101, null)`。

## `solution` 版前端：使用 Quasar 组件库的完整代码对照

在 `solution/frontend/` 目录中，前端引入了 **Quasar (`2.17.2`)** UI 组件库。你会发现 **`<script setup>` 里的请求与状态逻辑几乎完全不变**，而 `<template>` 使用了 Quasar 组件：

### 1. `solution/frontend/src/main.js`（全局注册 Quasar 插件与样式）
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

### 2. `solution/frontend/src/pages/GenomePage.vue`（使用 `q-card`、`q-select`、`q-input`、`q-btn`、`q-banner`）
- `<script setup>` 仅比原生版多一个 `chromOptions` 计算属性（把染色体数组映射为 `{ label, value }` 格式供 `<q-select>` 使用），以及 `(keyword.value || '').trim()` 防止点击 `<q-input clearable>` 清空按钮将 `keyword` 置为 `null` 时报错。
- `<template>` 部分：
```vue
<template>
  <main class="shell">
    <header>
      <p class="eyebrow">{{ headers.eyebrow }}</p>
      <h1>{{ headers.title }}</h1>
      <p>{{ headers.lead }}</p>
    </header>

    <q-banner rounded class="notice q-my-md">
      <b>Ensembl release {{ meta.ensembl_release }} · {{ meta.assembly }}</b>：{{ meta.species }} 的真实基因注释，共 {{ meta.gene_count }} 条；染色体 1 为 {{ meta.chromosome_counts['1'] }} 条，染色体 2 为 {{ meta.chromosome_counts['2'] }} 条。仅展示染色体 1、2。
    </q-banner>

    <q-card flat bordered class="panel">
      <q-card-section>
        <div class="filters">
          <q-select
            v-model="chrom"
            :options="chromOptions"
            label="染色体"
            outlined
            dense
            emit-value
            map-options
            class="filter-input"
          />
          <q-input
            v-model="keyword"
            label="关键词"
            placeholder="gene ID 或名称"
            maxlength="100"
            outlined
            dense
            clearable
            class="filter-input"
            @keyup.enter="submit"
          />
          <q-btn
            color="teal-8"
            unelevated
            label="查询"
            :loading="busy"
            :disable="busy"
            @click="submit"
          />
        </div>

        <q-banner v-if="error" dense rounded class="bg-red-1 text-red-9 q-mt-md">
          {{ error }}
        </q-banner>
        <p class="count q-mt-md q-mb-none">{{ busy ? '正在查询…' : `共 ${total} 条` }}</p>
      </q-card-section>

      <q-separator />

      <q-card-section>
        <GeneTable :rows="rows" :busy="busy" @detail="show" />

        <div class="paging">
          <q-btn
            outline
            color="teal-8"
            label="上一页"
            :disable="busy || page <= 1"
            @click="query(page - 1)"
          />
          <span>第 {{ page }} / {{ pages || 0 }} 页</span>
          <q-btn
            outline
            color="teal-8"
            label="下一页"
            :disable="busy || page >= pages"
            @click="query(page + 1)"
          />
        </div>
      </q-card-section>
    </q-card>

    <GeneDetailDialog
      :open="dlg"
      :gene="detail"
      :busy="detailBusy"
      :error="detailError"
      @close="close"
    />

    <footer>bioinfo_database_demo · 单物种 · 两张表 · 单一查询链路（Quasar 组件库版）</footer>
  </main>
</template>
```

### 3. `solution/frontend/src/components/GeneTable.vue`（使用 `q-table` 与 `#body-cell-actions` 插槽）
```vue
<script setup>
defineProps({
  rows: { type: Array, default: () => [] },
  busy: Boolean
})
defineEmits(['detail'])

const columns = [
  { name: 'gene_id_int_pk', label: '内部主键', field: 'gene_id_int_pk', align: 'left' },
  { name: 'gene_id', label: 'gene_id', field: 'gene_id', align: 'left' },
  { name: 'gene_name', label: '名称', field: 'gene_name', align: 'left', format: v => v || '—' },
  { name: 'chrom', label: '染色体', field: 'chrom', align: 'left' },
  { name: 'start', label: '起点', field: 'start', align: 'left' },
  { name: 'end', label: '终点', field: 'end', align: 'left' },
  { name: 'biotype', label: '类型', field: 'biotype', align: 'left', format: v => v || '—' },
  { name: 'actions', label: '操作', field: 'gene_id_int_pk', align: 'left' }
]
</script>

<template>
  <q-table
    flat
    bordered
    :rows="rows"
    :columns="columns"
    row-key="gene_id_int_pk"
    :loading="busy"
    :rows-per-page-options="[0]"
    hide-pagination
    no-data-label="没有匹配结果"
    loading-label="加载中…"
  >
    <template #body-cell-actions="props">
      <q-td :props="props">
        <q-btn
          dense
          flat
          color="teal-8"
          label="详情"
          :disable="busy"
          @click="$emit('detail', props.row.gene_id_int_pk)"
        />
      </q-td>
    </template>
  </q-table>
</template>
```

### 4. `solution/frontend/src/components/GeneDetailDialog.vue`（使用 `q-dialog` 与 `q-markup-table`）
```vue
<script setup>
defineProps({
  open: Boolean,
  gene: Object,
  busy: Boolean,
  error: String
})
defineEmits(['close'])
</script>

<template>
  <q-dialog :model-value="open" @update:model-value="v => !v && $emit('close')">
    <q-card class="dialog-card">
      <q-card-section class="row items-center justify-between">
        <div class="text-h6">基因详情</div>
        <q-btn flat dense label="关闭" @click="$emit('close')" />
      </q-card-section>

      <q-separator />

      <q-card-section>
        <div v-if="busy" class="row items-center q-gutter-sm">
          <q-spinner color="teal-8" size="20px" />
          <span>加载中…</span>
        </div>
        <q-banner v-else-if="error" dense rounded class="bg-red-1 text-red-9">
          {{ error }}
        </q-banner>
        <q-markup-table v-else-if="gene" flat bordered dense>
          <tbody>
            <tr v-for="(v, k) in gene" :key="k">
              <td class="text-weight-bold">{{ k }}</td>
              <td>{{ v ?? '—' }}</td>
            </tr>
          </tbody>
        </q-markup-table>
      </q-card-section>
    </q-card>
  </q-dialog>
</template>
```

---

## 验收数据说明

`database/acceptance-cases.json` 由真实 GTF 生成，在 `editions.solution.expected` 下给出已知命中关键词及其总数、染色体组合预期。浏览器 Network 中可看到完整请求和 JSON；数据库尚未导入或连接不可用时，不能把这些静态预期当成已通过 HTTP 验证。
