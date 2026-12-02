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
  <div v-if="open" class="veil" @click.self="$emit('close')">
    <section class="dialog">
      <button class="close" @click="$emit('close')">关闭</button>
      <h2>基因详情</h2>
      <p v-if="busy">加载中…</p>
      <p v-else-if="error" class="error">{{ error }}</p>
      <dl v-else-if="gene">
        <template v-for="(v, k) in gene" :key="k">
          <dt>{{ k }}</dt>
          <dd>{{ v ?? '—' }}</dd>
        </template>
      </dl>
    </section>
  </div>
</template>
