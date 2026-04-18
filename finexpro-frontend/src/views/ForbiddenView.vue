<template>
  <div class="min-h-full flex items-center justify-center p-8" :dir="dir">
    <div class="w-full max-w-xl bg-slate-900/50 border border-white/10 rounded-[2.5rem] p-10 text-center space-y-6">
      <div class="mx-auto w-16 h-16 rounded-2xl bg-rose-500/10 text-rose-400 flex items-center justify-center">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-9 h-9" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <circle cx="12" cy="12" r="10"></circle>
          <line x1="12" y1="8" x2="12" y2="12"></line>
          <line x1="12" y1="16" x2="12.01" y2="16"></line>
        </svg>
      </div>
      <h1 class="text-2xl font-black text-white">{{ tr('ليس لديك صلاحية للوصول', 'Access Denied') }}</h1>
      <p class="text-slate-400 text-sm">
        {{ tr('هذا القسم متاح فقط للمستخدمين المخولين. تواصل مع مدير النظام إذا كنت تحتاج هذا الوصول.', 'This section is available only to authorized users. Contact your system administrator if you need access.') }}
      </p>
      <p v-if="fromLabel" class="text-[11px] font-bold text-slate-500">
        {{ tr('القسم المطلوب:', 'Requested Section:') }}
        <span class="text-slate-300">{{ fromLabel }}</span>
      </p>
      <div class="flex items-center justify-center gap-3">
        <button
          class="px-6 py-3 rounded-xl bg-slate-800 text-slate-300 hover:text-white transition-colors font-bold text-sm"
          @click="goBack"
        >
          {{ tr('رجوع', 'Back') }}
        </button>
        <button
          class="px-6 py-3 rounded-xl bg-emerald-600 text-white hover:bg-emerald-500 transition-colors font-bold text-sm"
          @click="router.push('/')"
        >
          {{ tr('الذهاب للوحة التحكم', 'Go to Dashboard') }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'

const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const router = useRouter()
const route = useRoute()
const fromPath = computed(() => route.query.from || '')
const fromLabel = computed(() => {
  const map = {
    '/reports': tr('التقارير', 'Reports'),
    '/cheques/new': tr('إصدار شيك جديد', 'Issue New Cheque'),
  }
  return map[fromPath.value] || ''
})

const goBack = () => {
  if (window.history.length > 1) {
    router.back()
  } else {
    router.push('/')
  }
}
</script>
