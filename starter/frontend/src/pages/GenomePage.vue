<script setup>
import { ref, onMounted, computed } from 'vue'
import headers from '../assets/json/pageHeaders.json'
import meta from '../assets/json/demoMeta.json'
import { getChromosomes, getGenes, getGene } from '../api/genome'
import GeneTable from '../components/GeneTable.vue'
import GeneDetailDialog from '../components/GeneDetailDialog.vue'

const chromosomes = ref([])
const chrom = ref('')
const rows = ref([])
const total = ref(0)
const page = ref(1)
const size = ref(10)
const busy = ref(false)
const error = ref('')
const active = { chrom: '' }

const dlg = ref(false)
const detail = ref(null)
const detailBusy = ref(false)
const detailError = ref('')

const pages = computed(() => Math.ceil(total.value / size.value))
const message = e => e?.response?.data?.message || '请求失败；请检查服务、数据库和筛选条件'
let detailRequestId = 0

async function query(p = 1, filters = { chrom: active.chrom }) {
  if (busy.value) return
  const submitted = { chrom: filters.chrom }
  busy.value = true
  error.value = ''
  page.value = p
  try {
    const d = await getGenes({
      species_id: 1,
      chrom: submitted.chrom || undefined,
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
  query(1, { chrom: active.chrom })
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
