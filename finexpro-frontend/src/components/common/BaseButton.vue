<template>
  <button 
    :class="[
      'inline-flex items-center justify-center gap-2 px-6 py-3 rounded-2xl font-bold transition-all duration-300 shadow-lg active:scale-95 disabled:opacity-50 disabled:pointer-events-none',
      variant === 'primary' ? 'bg-emerald-500 text-slate-900 shadow-emerald-500/20 hover:bg-emerald-400' : 
      variant === 'danger' ? 'bg-rose-500 text-white shadow-rose-500/20 hover:bg-rose-400' :
      'bg-slate-800 text-white hover:bg-slate-700 border border-slate-700'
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
