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
