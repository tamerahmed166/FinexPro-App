<template>
  <router-link :to="toLocation" custom v-slot="{ href, navigate, isActive }">
    <a
      :href="href"
      class="block no-underline outline-none focus-visible:ring-2 focus-visible:ring-emerald-500/40 rounded-2xl"
      @click="(e) => navigate(e)"
    >
      <div
        :class="[
          'flex items-center gap-4 px-4 py-3.5 rounded-2xl transition-all duration-300 group relative',
          isActive
            ? 'bg-emerald-500 text-slate-900 shadow-[0_10px_20px_rgba(16,185,129,0.2)]'
            : 'text-slate-600 hover:bg-slate-200/80 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/50 dark:hover:text-white',
        ]"
      >
        <div
          class="w-5 h-5 flex items-center justify-center transition-colors"
          :class="isActive ? 'text-slate-900' : 'text-slate-500 group-hover:text-emerald-500'"
          v-html="item.icon"
        ></div>

        <span class="font-bold text-sm">{{ item.name }}</span>

        <div
          v-if="item.badge"
          class="mr-auto w-5 h-5 bg-amber-500 text-slate-900 text-[10px] font-black rounded-full flex items-center justify-center shadow-lg shadow-amber-500/20"
        >
          {{ item.badge }}
        </div>

        <div v-if="isActive && !item.badge" class="mr-auto w-1.5 h-1.5 bg-slate-900 rounded-full animate-pulse"></div>
      </div>
    </a>
  </router-link>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  item: {
    type: Object,
    required: true,
  },
})

const toLocation = computed(() => props.item.to ?? props.item.path)
</script>
