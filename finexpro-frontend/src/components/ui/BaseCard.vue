<template>
  <div
    class="bg-white/90 backdrop-blur-3xl border border-slate-200/80 rounded-[3rem] shadow-xl relative overflow-hidden group dark:bg-[#0f172a]/40 dark:border-white/5 dark:shadow-2xl"
  >
    <!-- Subtle Background Glow -->
    <div
      class="absolute -top-24 -right-24 w-64 h-64 bg-blue-500/[0.07] dark:bg-blue-500/5 rounded-full blur-3xl pointer-events-none group-hover:bg-blue-500/10 transition-all duration-1000"
    ></div>
    
    <div :class="['relative z-10', padding ? 'p-10' : '']">
      <slot />
    </div>
  </div>
</template>

<script setup>
defineProps({
  padding: {
    type: Boolean,
    default: true
  }
})
</script>
