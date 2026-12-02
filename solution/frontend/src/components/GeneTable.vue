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
