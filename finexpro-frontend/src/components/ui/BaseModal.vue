<template>
  <Teleport to="body">
    <Transition
      enter-active-class="transition duration-300 ease-out"
      enter-from-class="opacity-0 scale-95"
      enter-to-class="opacity-100 scale-100"
      leave-active-class="transition duration-200 ease-in"
      leave-from-class="opacity-100 scale-100"
      leave-to-class="opacity-0 scale-95"
    >
      <div v-if="show" class="fixed inset-0 z-[100] flex items-center justify-center p-6">
        <!-- Backdrop -->
        <div class="absolute inset-0 bg-black/60 backdrop-blur-md" @click="$emit('close')"></div>
        
        <!-- Modal Content -->
        <div class="w-full max-w-2xl bg-white border border-slate-200 rounded-[4rem] shadow-[0_50px_100px_rgba(0,0,0,0.12)] relative z-10 overflow-hidden animate-in zoom-in-95 duration-300 dark:bg-[#0f172a] dark:border-white/10 dark:shadow-[0_50px_100px_rgba(0,0,0,0.5)]">
           <div class="absolute top-0 right-0 w-full h-1 bg-gradient-to-l from-blue-600 to-emerald-500"></div>
           
           <div class="p-10 space-y-8">
              <div class="flex items-center justify-between">
                 <h2 class="text-3xl font-black text-slate-900 dark:text-white tracking-tight">{{ title }}</h2>
                 <button @click="$emit('close')" class="w-12 h-12 bg-slate-100 border border-slate-200 rounded-[1.5rem] flex items-center justify-center text-slate-600 hover:text-slate-900 dark:bg-slate-900 dark:border-white/5 dark:text-slate-500 dark:hover:text-white transition-colors">
                    <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
                 </button>
              </div>
              
              <div class="custom-scrollbar max-h-[70vh] overflow-y-auto">
                 <slot />
              </div>
           </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
defineProps({
  show: Boolean,
  title: String
})
defineEmits(['close'])
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.1);
  border-radius: 10px;
}
</style>
