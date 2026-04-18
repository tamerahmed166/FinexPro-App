<template>
  <button 
    :class="[
      'inline-flex items-center justify-center gap-2 px-6 py-3 rounded-2xl font-black transition-all duration-300 shadow-xl active:scale-95 disabled:opacity-50 disabled:pointer-events-none uppercase tracking-widest text-[10px]',
      variant === 'primary' ? 'bg-blue-600 text-white shadow-blue-600/20 hover:bg-blue-500' : 
      variant === 'emerald' ? 'bg-emerald-600 text-white shadow-emerald-600/20 hover:bg-emerald-500' :
      variant === 'danger' ? 'bg-rose-600 text-white shadow-rose-600/20 hover:bg-rose-500' :
      'bg-slate-100 text-slate-600 hover:text-slate-900 hover:bg-slate-200 border border-slate-200 dark:bg-slate-900 dark:text-slate-400 dark:hover:text-white dark:hover:bg-slate-800 dark:border-white/5'
    ]"
    v-bind="$attrs"
  >
    <slot name="icon"></slot>
    <slot></slot>
  </button>
</template>

<script setup>
defineProps({
  variant: {
    type: String,
    default: 'primary'
  }
})
</script>
