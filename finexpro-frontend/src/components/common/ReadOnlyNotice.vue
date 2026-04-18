<template>
  <div class="px-5 py-3 bg-amber-500/10 border border-amber-500/25 rounded-2xl text-amber-900 dark:text-amber-300 text-xs font-bold">
    {{ message }}
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: String,
    default: 'وضع القراءة فقط: لا تملك الصلاحية لتنفيذ هذا الإجراء.',
  },
})
</script>
