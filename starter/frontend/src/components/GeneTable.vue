<script setup>
defineProps({
  rows: { type: Array, default: () => [] },
  busy: Boolean
})
defineEmits(['detail'])
</script>

<template>
  <div class="table-wrap">
    <table>
      <thead>
        <tr>
          <th>内部主键</th>
          <th>gene_id</th>
          <th>名称</th>
          <th>染色体</th>
          <th>起点</th>
          <th>终点</th>
          <th>类型</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="g in rows" :key="g.gene_id_int_pk">
          <td>{{ g.gene_id_int_pk }}</td>
          <td>{{ g.gene_id }}</td>
          <td>{{ g.gene_name || '—' }}</td>
          <td>{{ g.chrom }}</td>
          <td>{{ g.start }}</td>
          <td>{{ g.end }}</td>
          <td>{{ g.biotype || '—' }}</td>
          <td>
            <button :disabled="busy" @click="$emit('detail', g.gene_id_int_pk)">详情</button>
          </td>
        </tr>
        <tr v-if="!rows.length">
          <td colspan="8" class="empty">{{ busy ? '加载中…' : '没有匹配结果' }}</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>
