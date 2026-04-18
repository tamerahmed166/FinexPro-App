<template>
  <div class="relative group">
    <label v-if="label" class="block text-[8px] font-black text-slate-500 dark:text-slate-600 uppercase tracking-widest mb-1.5 transition-colors group-focus-within:text-blue-600 dark:group-focus-within:text-blue-500 text-center w-full">
      {{ label }}
    </label>
    <div class="relative">
      <input
        v-bind="$attrs"
        :value="modelValue"
        @input="$emit('update:modelValue', $event.target.value)"
        :class="[
          'w-full bg-white border border-slate-200 rounded-2xl text-slate-900 outline-none transition-all font-bold placeholder:text-slate-400 shadow-inner focus:border-blue-500/50 dark:bg-slate-950/80 dark:border-white/10 dark:text-white dark:placeholder:text-slate-700',
          size === 'sm' ? 'px-4 py-2 text-[10px]' : 'px-7 py-4 text-sm',
          error ? 'border-rose-500/50 focus:border-rose-500' : ''
        ]"
      />
      <div v-if="error" class="mt-2 mr-4 text-[9px] font-bold text-rose-500 uppercase tracking-widest animate-in fade-in slide-in-from-top-1">
        {{ error }}
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  modelValue: [String, Number],
  label: String,
  error: String,
  size: {
    type: String,
    default: 'md'
  }
})
defineEmits(['update:modelValue'])
</script>
