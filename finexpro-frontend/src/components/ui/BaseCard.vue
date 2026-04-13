<template>
  <div class="bg-[#0f172a]/40 backdrop-blur-3xl border border-white/5 rounded-[3rem] shadow-2xl relative overflow-hidden group">
    <!-- Subtle Background Glow -->
    <div class="absolute -top-24 -right-24 w-64 h-64 bg-blue-500/5 rounded-full blur-3xl pointer-events-none group-hover:bg-blue-500/10 transition-all duration-1000"></div>
    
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
