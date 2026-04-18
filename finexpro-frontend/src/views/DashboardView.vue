<template>
  <div class="p-8 lg:p-12 space-y-10 animate-in fade-in duration-1000" :dir="dir">
    <!-- Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-8">
      <div class="space-y-3">
        <div class="flex items-center gap-4">
          <div class="w-2 h-10 bg-gradient-to-b from-indigo-500 to-blue-400 rounded-full shadow-[0_0_15px_rgba(59,130,246,0.45)]" />
          <h1 class="text-3xl md:text-4xl font-black text-page-title tracking-tight">لوحة التحكم</h1>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-page-sub font-bold text-sm">
          <span class="text-emerald-600 dark:text-emerald-500/90">مرحباً، {{ authStore.user?.username || 'المستخدم' }}</span>
          <span class="w-1 h-1 bg-slate-400 rounded-full shrink-0" />
          <span>سنة التقرير: {{ overview?.year ?? '—' }}</span>
          <span class="w-1 h-1 bg-slate-400 rounded-full shrink-0" />
          <span>{{ currentTime }}</span>
        </div>
      </div>
      <div class="flex items-center gap-3 surface-panel backdrop-blur-3xl px-5 py-3 rounded-2xl shadow-xl">
        <div class="w-2 h-2 bg-emerald-400 rounded-full shadow-[0_0_10px_rgba(52,211,153,0.8)]" />
        <span class="text-[10px] font-black text-emerald-700 dark:text-emerald-400 uppercase tracking-widest">الاتصال نشط</span>
      </div>
    </div>

    <div
      v-if="loadError"
      class="rounded-2xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm font-bold text-red-700 dark:text-red-300"
      role="alert"
    >
      {{ loadError }}
    </div>

    <!-- KPIs -->
    <div class="grid grid-cols-1 md:grid-cols-2 2xl:grid-cols-4 gap-6">
      <div
        v-for="card in kpiCards"
        :key="card.key"
        class="group relative overflow-hidden surface-panel backdrop-blur-3xl p-8 rounded-[2.5rem] border border-slate-200/60 dark:border-white/[0.06] transition-all duration-500 hover:shadow-2xl"
      >
        <div class="absolute inset-0 bg-gradient-to-br from-slate-100/50 dark:from-white/[0.02] to-transparent pointer-events-none" />
        <div :class="['absolute -left-8 -bottom-8 w-32 h-32 rounded-full blur-[48px] opacity-25 group-hover:opacity-40 transition-opacity', card.glow]" />
        <div class="relative z-10 flex items-start justify-between gap-4">
          <div>
            <p class="text-[10px] font-black text-slate-500 dark:text-slate-400 uppercase tracking-widest mb-2">{{ card.label }}</p>
            <p class="text-2xl md:text-3xl font-black text-page-title tracking-tight tabular-nums">{{ card.display }}</p>
            <p v-if="card.hint" class="mt-2 text-xs font-bold text-page-sub">{{ card.hint }}</p>
          </div>
          <div :class="['w-14 h-14 rounded-2xl flex items-center justify-center border shadow-inner shrink-0', card.iconWrap]" v-html="card.icon" />
        </div>
      </div>
    </div>

    <!-- Charts row -->
    <div class="grid grid-cols-1 xl:grid-cols-12 gap-8">
      <!-- Monthly bar chart -->
      <div class="xl:col-span-8 surface-panel backdrop-blur-3xl p-8 md:p-10 rounded-[2.5rem] border border-slate-200/60 dark:border-white/[0.06] relative overflow-hidden">
        <div class="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 mb-10 relative z-10">
          <div>
            <h2 class="text-xl font-black text-page-title">تحليل الصرف الشهري</h2>
            <p class="text-xs font-bold text-page-sub mt-1">مجموع مبالغ الشيكات حسب شهر الإصدار طوال السنة</p>
          </div>
          <div class="flex items-center gap-2 px-4 py-2 rounded-xl bg-indigo-500/10 border border-indigo-500/20">
            <span class="w-2 h-2 rounded-full bg-indigo-500" />
            <span class="text-[10px] font-black text-indigo-700 dark:text-indigo-300 uppercase tracking-widest">أعمدة نسبية للذروة</span>
          </div>
        </div>
        <div class="relative z-10 flex items-end justify-between gap-1 sm:gap-2 min-h-[280px] px-1">
          <div
            v-for="bar in monthlyBars"
            :key="bar.month"
            class="flex-1 min-w-0 flex flex-col items-center gap-3 group/bar"
          >
            <div class="w-full h-[220px] flex items-end justify-center rounded-2xl bg-slate-100/80 dark:bg-slate-950/50 border border-slate-200/60 dark:border-white/[0.04] overflow-hidden">
              <div
                class="w-[85%] max-w-[44px] rounded-t-xl bg-gradient-to-t from-indigo-600 via-blue-500 to-sky-400 shadow-[0_-8px_24px_rgba(59,130,246,0.25)] transition-all duration-700 group-hover/bar:brightness-110"
                :style="{ height: bar.amount <= 0 ? '0' : bar.heightPct + '%', minHeight: bar.amount > 0 ? '6px' : '0' }"
              />
            </div>
            <div class="text-center w-full">
              <p class="text-[9px] font-black text-slate-500 truncate" :title="bar.label">{{ shortMonthLabel(bar.label) }}</p>
              <p class="text-[10px] font-black text-page-title tabular-nums mt-0.5">{{ formatCompact(bar.amount) }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- Bank balances donut -->
      <div class="xl:col-span-4 surface-panel backdrop-blur-3xl p-8 md:p-10 rounded-[2.5rem] border border-slate-200/60 dark:border-white/[0.06] flex flex-col">
        <div class="mb-8">
          <h2 class="text-xl font-black text-page-title">أرصدة البنوك</h2>
          <p class="text-xs font-bold text-page-sub mt-1">الرصيد الفعلي (تدفقات − شيكات) ونسبة التوزيع التحليلية</p>
        </div>
        <div v-if="bankDistributionSorted.length" class="flex flex-col items-center gap-8 flex-1">
          <div class="relative w-52 h-52 shrink-0">
            <div
              class="w-full h-full rounded-full shadow-inner border border-slate-200/50 dark:border-white/10"
              :style="{ background: bankDonutGradient }"
            />
            <div
              class="absolute inset-[18%] rounded-full bg-white dark:bg-slate-900 border border-slate-200/60 dark:border-white/10 flex items-center justify-center shadow-xl"
            >
              <div class="text-center px-2">
                <p class="text-[9px] font-black text-slate-500 uppercase tracking-widest">إجمالي الأرصدة</p>
                <p class="text-lg font-black text-page-title tabular-nums leading-tight">{{ formatCompactSigned(bankTotalBalance) }}</p>
              </div>
            </div>
          </div>
          <ul class="w-full space-y-1 max-h-[220px] overflow-y-auto custom-scrollbar px-0.5">
            <li
              v-for="(b, i) in bankDistributionSorted"
              :key="(b.bank_id || b.label) + '-' + i"
              class="grid grid-cols-[0.75rem_minmax(0,1fr)_minmax(84px,auto)] gap-2 items-center py-2.5 border-b border-slate-200/50 dark:border-white/[0.05] last:border-0"
            >
              <span
                class="w-2.5 h-2.5 rounded-full shrink-0 justify-self-center ring-2 ring-white dark:ring-slate-900"
                :style="{ background: bankColors[i % bankColors.length] }"
              />
              <div class="min-w-0">
                <p class="font-bold text-page-title text-sm leading-snug truncate" :title="b.label">{{ b.label }}</p>
                <p class="text-[11px] font-semibold text-slate-500 dark:text-slate-400 tabular-nums mt-0.5">
                  {{ Number(b.percent || 0).toLocaleString('ar-EG', { maximumFractionDigits: 1 }) }}%
                </p>
              </div>
              <span class="font-black text-slate-700 dark:text-slate-300 tabular-nums text-sm text-end whitespace-nowrap">
                {{ formatCurrency(b.balance) }}
              </span>
            </li>
          </ul>
        </div>
        <div v-else class="flex-1 flex items-center justify-center py-12 text-page-sub text-sm font-bold">
          لا توجد بنوك مسجّلة بعد
        </div>
      </div>
    </div>

    <!-- Tables row -->
    <div class="grid grid-cols-1 xl:grid-cols-2 gap-8">
      <!-- Top suppliers -->
      <div class="surface-panel backdrop-blur-3xl p-8 rounded-[2.5rem] border border-slate-200/60 dark:border-white/[0.06] overflow-hidden">
        <div class="mb-6">
          <h2 class="text-xl font-black text-page-title">تحليل الموردين</h2>
          <p class="text-xs font-bold text-page-sub mt-1">أكثر الموردين نشاطاً حسب حجم الشيكات</p>
        </div>
        <div class="overflow-x-auto rounded-2xl border border-slate-200/70 dark:border-white/[0.06]">
          <table class="w-full text-sm min-w-[320px]">
            <thead>
              <tr class="bg-slate-100/90 dark:bg-slate-950/60 text-[10px] font-black uppercase tracking-wider text-slate-600 dark:text-slate-400">
                <th class="text-right py-3 px-4">#</th>
                <th class="text-right py-3 px-4">المورد</th>
                <th class="text-right py-3 px-4">الشيكات</th>
                <th class="text-right py-3 px-4">الإجمالي</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(s, idx) in (overview?.top_suppliers || [])"
                :key="s.supplier_name + idx"
                class="border-t border-slate-200/50 dark:border-white/[0.04] hover:bg-slate-50/80 dark:hover:bg-white/[0.03] transition-colors"
              >
                <td class="py-3 px-4 font-black text-slate-500">{{ idx + 1 }}</td>
                <td class="py-3 px-4 font-bold text-page-title">{{ s.supplier_name }}</td>
                <td class="py-3 px-4 tabular-nums font-bold text-slate-600 dark:text-slate-300">{{ s.cheque_count }}</td>
                <td class="py-3 px-4 tabular-nums font-black text-emerald-700 dark:text-emerald-400">{{ formatCurrency(s.total_amount) }}</td>
              </tr>
              <tr v-if="!(overview?.top_suppliers || []).length">
                <td colspan="4" class="py-12 text-center text-page-sub font-bold">لا بيانات موردين بعد</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Recent cheques -->
      <div class="surface-panel backdrop-blur-3xl p-8 rounded-[2.5rem] border border-slate-200/60 dark:border-white/[0.06] overflow-hidden">
        <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div>
            <h2 class="text-xl font-black text-page-title">سجل العمليات الأخيرة</h2>
            <p class="text-xs font-bold text-page-sub mt-1">آخر الشيكات الصادرة وحالاتها</p>
          </div>
          <div class="flex items-center gap-2 px-3 py-1.5 rounded-full bg-slate-100 dark:bg-slate-900/80 border border-slate-200/80 dark:border-white/10">
            <span class="w-1.5 h-1.5 bg-red-500 rounded-full animate-pulse" />
            <span class="text-[9px] font-black text-slate-600 dark:text-slate-400 uppercase tracking-widest">تحديث مباشر</span>
          </div>
        </div>
        <div class="overflow-x-auto rounded-2xl border border-slate-200/70 dark:border-white/[0.06] max-h-[420px] overflow-y-auto custom-scrollbar">
          <table class="w-full text-sm min-w-[360px]">
            <thead class="sticky top-0 z-10 bg-slate-100/95 dark:bg-slate-950/90 backdrop-blur">
              <tr class="text-[10px] font-black uppercase tracking-wider text-slate-600 dark:text-slate-400">
                <th class="text-right py-3 px-3">رقم الشيك</th>
                <th class="text-right py-3 px-3">المستفيد</th>
                <th class="text-right py-3 px-3">البنك</th>
                <th class="text-right py-3 px-3">المبلغ</th>
                <th class="text-right py-3 px-3">الحالة</th>
                <th class="text-right py-3 px-3">التاريخ</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="c in recentCheques"
                :key="c.id"
                class="border-t border-slate-200/50 dark:border-white/[0.04] hover:bg-slate-50/80 dark:hover:bg-white/[0.03]"
              >
                <td class="py-2.5 px-3 font-mono font-bold text-page-title">{{ c.cheque_number }}</td>
                <td class="py-2.5 px-3 font-bold text-slate-800 dark:text-slate-200 max-w-[140px] truncate" :title="c.supplier_name">{{ c.supplier_name }}</td>
                <td class="py-2.5 px-3 text-xs font-semibold text-slate-600 dark:text-slate-400 max-w-[100px] truncate">{{ c.bank_name }}</td>
                <td class="py-2.5 px-3 tabular-nums font-black text-page-title">{{ formatCurrency(c.amount) }}</td>
                <td class="py-2.5 px-3">
                  <span :class="['inline-flex px-2 py-0.5 rounded-lg text-[10px] font-black uppercase tracking-wide', statusBadgeClass(c.status)]">
                    {{ c.status_label }}
                  </span>
                </td>
                <td class="py-2.5 px-3 text-[11px] font-bold text-slate-500 whitespace-nowrap">{{ formatIssueDate(c.issue_date) }}</td>
              </tr>
              <tr v-if="!recentCheques.length">
                <td colspan="6" class="py-12 text-center text-page-sub font-bold">لا شيكات لعرضها</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import { useLocaleDir } from '@/composables/useLocaleDir'
import api from '@/core/api/client'

const authStore = useAuthStore()
const { dir } = useLocaleDir()
const overview = ref(null)
const recentCheques = ref([])
const currentTime = ref('')
const loadError = ref(null)

const bankColors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#06b6d4', '#ec4899', '#84cc16']

const updateTime = () => {
  currentTime.value = new Intl.DateTimeFormat('ar-EG', { timeStyle: 'short', dateStyle: 'medium' }).format(new Date())
}

const formatCurrency = (val) => {
  const n = Number(val) || 0
  return new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 0 }).format(n) + ' ج.م'
}

const formatCompact = (val) => {
  const n = Number(val) || 0
  if (n >= 1_000_000) return `${(n / 1_000_000).toLocaleString('ar-EG', { maximumFractionDigits: 1 })}M`
  if (n >= 1_000) return `${(n / 1_000).toLocaleString('ar-EG', { maximumFractionDigits: 1 })}K`
  return new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 0 }).format(n)
}

/** إجمالي الأرصدة قد يكون سالباً — يظهر الوسم المنطقي مع K / M */
const formatCompactSigned = (val) => {
  const n = Number(val) || 0
  if (n === 0) return '0'
  const sign = n < 0 ? '\u2212' : ''
  const a = Math.abs(n)
  let core
  if (a >= 1_000_000) core = `${(a / 1_000_000).toLocaleString('ar-EG', { maximumFractionDigits: 1 })}M`
  else if (a >= 1_000) core = `${(a / 1_000).toLocaleString('ar-EG', { maximumFractionDigits: 1 })}K`
  else core = new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 0 }).format(a)
  return sign + core
}

const kpiCards = computed(() => {
  const k = overview.value?.kpis
  return [
    {
      key: 'bank-balance',
      label: 'مجموع أرصدة البنوك',
      display: k ? formatCurrency(k.bank_total_balance) : '—',
      hint: 'الرصيد الفعلي = التدفقات النقدية − الشيكات',
      glow: 'bg-blue-600',
      iconWrap: 'bg-blue-600/10 text-blue-600 border-blue-500/25',
      icon: '<svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path><path d="M4 10v11"></path><path d="M20 10v11"></path></svg>',
    },
    {
      key: 'supplier-payables',
      label: 'مجموع أرصدة الموردين المستحقة',
      display: k ? formatCurrency(k.supplier_payables) : '—',
      hint: 'إجمالي المديونيات للموردين',
      glow: 'bg-emerald-600',
      iconWrap: 'bg-emerald-600/10 text-emerald-600 border-emerald-500/25',
      icon: '<svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/></svg>',
    },
    {
      key: 'delivered-count',
      label: 'عدد الشيكات المسلّمة اليوم',
      display: k ? String(k.delivered_today_count ?? 0) : '—',
      hint: 'صادر اليوم وتم تسليمه فعليًا للمورد',
      glow: 'bg-amber-500',
      iconWrap: 'bg-amber-500/10 text-amber-600 border-amber-500/25',
      icon: '<svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="3" y="4" width="18" height="16" rx="2"></rect><path d="M8 12l2.5 2.5L16 9"></path></svg>',
    },
    {
      key: 'delivered-amount',
      label: 'مجموع الشيكات المسلّمة اليوم',
      display: k ? formatCurrency(k.delivered_today_amount) : '—',
      hint: 'قيمة الشيكات الصادرة اليوم والمسلّمة للمورد',
      glow: 'bg-indigo-600',
      iconWrap: 'bg-indigo-600/10 text-indigo-600 border-indigo-500/25',
      icon: '<svg class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>',
    },
  ]
})

const monthlyBars = computed(() => {
  const m = overview.value?.monthly_payments || []
  const amounts = m.map((x) => x.amount)
  const max = Math.max(...amounts, 0)
  const denom = max > 0 ? max : 1
  return m.map((x) => ({
    ...x,
    heightPct: x.amount <= 0 ? 0 : Math.max(6, (x.amount / denom) * 100),
  }))
})

const bankTotalBalance = computed(() => {
  const rows = overview.value?.bank_distribution || []
  return rows.reduce((s, r) => s + (Number(r.balance) || 0), 0)
})

const bankDistributionSorted = computed(() => {
  const rows = overview.value?.bank_distribution || []
  return [...rows].sort((a, b) => (Number(b.balance) || 0) - (Number(a.balance) || 0))
})

const bankDonutGradient = computed(() => {
  const banks = bankDistributionSorted.value
  if (!banks.length) return 'conic-gradient(#64748b 0% 100%)'
  const totalP = banks.reduce((s, b) => s + (Number(b.percent) || 0), 0)
  if (totalP <= 0) return 'conic-gradient(#94a3b8 0% 100%)'
  let acc = 0
  const parts = banks.map((b, i) => {
    const start = acc
    const p = Number(b.percent) || 0
    acc += p
    return `${bankColors[i % bankColors.length]} ${start}% ${Math.min(100, acc)}%`
  })
  return `conic-gradient(${parts.join(', ')})`
})

function shortMonthLabel(arName) {
  if (!arName || arName.length <= 4) return arName
  return arName.slice(0, 3)
}

function statusBadgeClass(status) {
  const map = {
    Cleared: 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400 border border-emerald-500/30',
    Printed: 'bg-blue-500/15 text-blue-700 dark:text-blue-300 border border-blue-500/30',
    Issued: 'bg-amber-500/15 text-amber-800 dark:text-amber-400 border border-amber-500/30',
    Draft: 'bg-slate-500/15 text-slate-700 dark:text-slate-300 border border-slate-500/25',
    Cancelled: 'bg-red-500/15 text-red-700 dark:text-red-400 border border-red-500/30',
    Returned: 'bg-orange-500/15 text-orange-800 dark:text-orange-300 border border-orange-500/30',
  }
  return map[status] || 'bg-slate-500/15 text-slate-700 border border-slate-500/25'
}

function formatIssueDate(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  return new Intl.DateTimeFormat('ar-EG', { day: '2-digit', month: 'short', year: 'numeric' }).format(d)
}

const fetchData = async () => {
  loadError.value = null
  try {
    const [ov, ch] = await Promise.all([api.get('/dashboard/overview'), api.get('/dashboard/recent-cheques')])
    overview.value = ov.data
    recentCheques.value = ch.data
  } catch (error) {
    console.error('Dashboard error:', error)
    loadError.value = error.response?.data?.detail || error.message || 'فشل التحميل'
  }
}

onMounted(() => {
  updateTime()
  fetchData()
  setInterval(updateTime, 60000)
})
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
  height: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(15, 23, 42, 0.12);
  border-radius: 10px;
}
.dark .custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.08);
}
</style>
