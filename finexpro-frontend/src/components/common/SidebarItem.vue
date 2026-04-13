<template>
  <router-link 
    :to="item.path"
    v-slot="{ isActive }"
  >
    <div 
      :class="[
        'flex items-center gap-4 px-4 py-3.5 rounded-2xl transition-all duration-300 group relative',
        isActive 
          ? 'bg-emerald-500 text-slate-900 shadow-[0_10px_20px_rgba(16,185,129,0.2)]' 
          : 'text-slate-400 hover:bg-slate-800/50 hover:text-white'
      ]"
    >
      <!-- Icon -->
      <div 
        class="w-5 h-5 flex items-center justify-center transition-colors"
        :class="isActive ? 'text-slate-900' : 'text-slate-500 group-hover:text-emerald-500'"
        v-html="item.icon"
      ></div>

      <!-- Label -->
      <span class="font-bold text-sm">{{ item.name }}</span>

      <!-- Badge (optional) -->
      <div 
        v-if="item.badge" 
        class="mr-auto w-5 h-5 bg-amber-500 text-slate-900 text-[10px] font-black rounded-full flex items-center justify-center shadow-lg shadow-amber-500/20"
      >
        {{ item.badge }}
      </div>

      <!-- Active Indicator Dot -->
      <div v-if="isActive && !item.badge" class="mr-auto w-1.5 h-1.5 bg-slate-900 rounded-full animate-pulse"></div>
    </div>
  </router-link>
</template>

<script setup>
defineProps({
  item: {
    type: Object,
    required: true
  }
})
</script>
