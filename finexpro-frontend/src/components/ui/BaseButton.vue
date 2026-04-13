<template>
  <button 
    :class="[
      'inline-flex items-center justify-center gap-2 px-6 py-3 rounded-2xl font-black transition-all duration-300 shadow-xl active:scale-95 disabled:opacity-50 disabled:pointer-events-none uppercase tracking-widest text-[10px]',
      variant === 'primary' ? 'bg-blue-600 text-white shadow-blue-600/20 hover:bg-blue-500' : 
      variant === 'emerald' ? 'bg-emerald-600 text-white shadow-emerald-600/20 hover:bg-emerald-500' :
      variant === 'danger' ? 'bg-rose-600 text-white shadow-rose-600/20 hover:bg-rose-500' :
      'bg-slate-900 text-slate-400 hover:text-white hover:bg-slate-800 border border-white/5'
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
