<template>
  <aside
    class="w-80 bg-white border-l border-slate-200 flex flex-col h-full relative z-20 overflow-hidden shadow-sm dark:bg-[#0f172a] dark:border-slate-800 dark:shadow-none"
    :dir="dir"
  >
    <!-- Static Background Glow -->
    <div class="absolute -top-24 -right-24 w-64 h-64 bg-emerald-500/5 rounded-full blur-3xl pointer-events-none"></div>

    <!-- Header / Logo -->
    <div class="p-8 pb-4">
      <div class="flex items-center gap-4 mb-2">
        <div class="w-12 h-12 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-2xl flex items-center justify-center shadow-[0_0_20px_rgba(37,99,235,0.3)]">
          <span class="text-white text-2xl font-black italic tracking-tighter">FP</span>
        </div>
        <div>
          <h1 class="text-2xl font-black text-slate-900 dark:text-white tracking-widest leading-none">FinexPro</h1>
          <p class="text-[10px] text-blue-600 dark:text-blue-500 font-bold uppercase tracking-[0.2em] mt-1">Enterprise Solution</p>
        </div>
      </div>
    </div>

    <!-- المؤسسة: بيانات حقيقية من تسجيل الدخول — وليس نصاً ثابتاً -->
    <div class="px-6 mb-8">
      <div
        v-if="isPlatformAdmin"
        class="bg-slate-50 border border-slate-200 p-4 rounded-3xl relative overflow-hidden dark:bg-slate-900/50 dark:border-slate-800"
      >
        <p class="text-[9px] font-black text-slate-500 uppercase mb-2">{{ tr('صلاحية المنصة', 'Platform') }}</p>
        <h4 class="text-sm font-black text-slate-900 dark:text-white mb-1">{{ tr('إدارة المنصة', 'Platform administration') }}</h4>
        <p class="text-[10px] text-slate-500 font-bold leading-relaxed">
          {{ tr('رموز الشركات تظهر في إعدادات النظام ← إدارة المنصة بجانب كل شركة.', 'Company codes appear under Settings → Platform next to each company.') }}
        </p>
      </div>
      <div
        v-else
        class="bg-slate-50 border border-slate-200 p-4 rounded-3xl relative overflow-hidden group dark:bg-slate-900/50 dark:border-slate-800"
      >
        <div class="absolute inset-0 bg-gradient-to-br from-emerald-500/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity"></div>
        <p class="text-[9px] font-black text-slate-500 uppercase mb-2">{{ tr('المؤسسة النشطة', 'Active Company') }}</p>
        <h4 class="text-sm font-black text-slate-900 dark:text-white mb-1 break-words">
          {{ tenantCompanyName }}
        </h4>
        <p class="text-[10px] text-slate-500 font-bold mb-1">
          {{ tr('رقم ضريبي:', 'Tax ID:') }} {{ tenantTaxNumber }}
        </p>
        <p class="text-[10px] font-black text-emerald-700 dark:text-emerald-400 font-mono tracking-wide">
          {{ tr('الرمز المميز:', 'Company code:') }} {{ tenantCompanyCode || '—' }}
        </p>
      </div>
    </div>

    <!-- Navigation Scrollable Area -->
    <div class="flex-1 overflow-y-auto px-6 space-y-8 custom-scrollbar pb-10">
      <!-- Section: الرئيسية -->
      <div class="space-y-3">
        <p class="text-[10px] font-black text-slate-500 dark:text-slate-600 uppercase tracking-widest px-4">{{ tr('الرئيسية', 'Main') }}</p>
        <nav class="space-y-1">
          <SidebarItem 
            v-for="item in mainItems" 
            :key="item.path"
            :item="item"
          />
        </nav>
      </div>

      <!-- Section: الإدارة المالية -->
      <div class="space-y-3">
        <p class="text-[10px] font-black text-slate-500 dark:text-slate-600 uppercase tracking-widest px-4">{{ tr('الإدارة المالية', 'Financial') }}</p>
        <nav class="space-y-1">
          <SidebarItem 
            v-for="item in financeItems" 
            :key="item.path"
            :item="item"
          />
        </nav>
      </div>
    </div>

    <!-- Footer / User Profile -->
    <div class="p-6 mt-auto border-t border-slate-200 bg-slate-50/80 dark:border-slate-800 dark:bg-slate-900/30">
      <div
        class="bg-slate-100 border border-slate-200 p-4 rounded-3xl flex items-center gap-4 mb-4 dark:bg-slate-900/50 dark:border-slate-800"
      >
        <div class="w-12 h-12 rounded-2xl bg-gradient-to-br from-emerald-400 to-emerald-600 flex items-center justify-center shadow-lg shadow-emerald-500/20 text-slate-900 text-lg font-black italic">
          {{ userInitial }}
        </div>
        <div class="flex-1 min-w-0">
          <p class="text-sm font-black text-slate-900 dark:text-white truncate">{{ authStore.user?.username || tr('إبراهيم محمود', 'Ibrahim') }}</p>
          <p class="text-[10px] text-emerald-600 dark:text-emerald-500 font-bold uppercase tracking-wider">{{ authStore.user?.role || 'ADMIN' }}</p>
        </div>
      </div>

      <button 
        @click="handleLogout"
        class="w-full flex items-center justify-center gap-3 px-6 py-4 bg-slate-200 hover:bg-rose-100 text-slate-600 hover:text-rose-600 dark:bg-slate-800 dark:hover:bg-rose-500/10 dark:text-slate-400 dark:hover:text-rose-400 rounded-2xl transition-all duration-300 font-black text-xs group"
      >
        <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 transition-transform group-hover:-translate-x-1" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>
        {{ tr('تسجيل الخروج', 'Log Out') }}
      </button>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'
import SidebarItem from './SidebarItem.vue'

const router = useRouter()
const authStore = useAuthStore()
const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const currentRole = computed(() => (authStore.user?.role || '').toLowerCase())
const isPlatformAdmin = computed(() => Number(authStore.user?.is_platform_admin) === 1)
/** اسم الشركة والضريبة والرمز من استجابة `/auth/login` (مخزنة في Pinia/localStorage) */
const tenantCompanyName = computed(() => {
  const n = authStore.user?.company_name
  return (n && String(n).trim()) || '—'
})
const tenantTaxNumber = computed(() => {
  const t = authStore.user?.company_tax_number
  return (t && String(t).trim()) || '—'
})
const tenantCompanyCode = computed(() => {
  const c = authStore.user?.company_code
  if (c == null || c === '') return ''
  return String(c).trim().toUpperCase()
})
const canManage = computed(
  () =>
    !isPlatformAdmin.value && ['admin', 'manager'].includes(currentRole.value),
)
const canViewReports = computed(
  () =>
    !isPlatformAdmin.value && ['admin', 'manager'].includes(currentRole.value),
)

const userInitial = computed(() => {
  const name = authStore.user?.username || tr('إبراهيم محمود', 'Ibrahim')
  return name.substring(0, 2)
})

const mainItems = computed(() => {
  if (isPlatformAdmin.value) {
    return [
      {
        name: tr('إدارة المنصة', 'Platform Admin'),
        to: { path: '/settings', query: { tab: 'platform' } },
        icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"></rect><path d="M3 9h18"></path><path d="M9 21V9"></path></svg>'
      }
    ]
  }
  const items = [
    {
      name: tr('لوحة التحكم', 'Dashboard'),
      path: '/',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>'
    },
    {
      name: tr('سجل المدفوعات', 'Payments Log'),
      path: '/cheques',
      badge: 14,
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>'
    },
  ]
  if (canManage.value) {
    items.splice(1, 0, {
      name: tr('إصدار شيك جديد', 'Issue New Cheque'),
      path: '/cheques/new',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>'
    })
  }
  return items
})

const financeItems = computed(() => {
  if (isPlatformAdmin.value) return []
  const items = [
    {
      name: tr('الموردين', 'Suppliers'),
      path: '/suppliers',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>'
    },
    {
      name: tr('دفاتر الشيكات', 'Cheque Books'),
      path: '/books',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>'
    },
    {
      name: tr('البنوك', 'Banks'),
      path: '/banks',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path><path d="M4 10v11"></path><path d="M20 10v11"></path><path d="M8 14v3"></path><path d="M12 14v3"></path><path d="M16 14v3"></path></svg>'
    },
    {
      name: tr('الإعدادات', 'Settings'),
      path: '/settings',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>'
    },
  ]
  if (canViewReports.value) {
    items.splice(3, 0, {
      name: tr('التقارير', 'Reports'),
      path: '/reports',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>'
    })
  }
  return items
})

const handleLogout = async () => {
  await authStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(100, 116, 139, 0.35);
  border-radius: 10px;
}
</style>

