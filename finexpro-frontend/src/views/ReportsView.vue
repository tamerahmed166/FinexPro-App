<template>
  <div class="p-8 lg:p-12 space-y-10 animate-in fade-in duration-700" :dir="dir">
    <!-- Header -->
    <div class="flex flex-col xl:flex-row xl:items-end justify-between gap-8">
      <div class="space-y-3">
        <div class="flex items-center gap-4">
          <div class="w-2 h-12 bg-gradient-to-b from-indigo-500 to-violet-600 rounded-full shadow-[0_0_20px_rgba(99,102,241,0.4)]"></div>
          <div>
            <h1 class="text-3xl lg:text-4xl font-black text-page-title tracking-tight">التقارير المالية</h1>
            <p class="text-sm font-bold text-page-sub mt-1">
              لوحة تحليلية، مكتبة تقارير، وتصدير فوري — قرارات مالية مبنية على بيانات الشيكات الفعلية
            </p>
          </div>
        </div>
      </div>

      <div class="flex flex-wrap items-center gap-3 surface-panel backdrop-blur-xl p-4 rounded-[2rem] shadow-xl">
        <div class="flex items-center gap-2 text-[10px] font-black text-slate-500 uppercase tracking-widest px-2">من</div>
        <input
          v-model="fromDate"
          type="date"
          class="bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-xs font-bold text-slate-900 focus:ring-2 focus:ring-indigo-500/40 outline-none dark:bg-slate-950 dark:border-white/10 dark:text-white"
        />
        <div class="flex items-center gap-2 text-[10px] font-black text-slate-500 uppercase tracking-widest px-2">إلى</div>
        <input
          v-model="toDate"
          type="date"
          class="bg-white border border-slate-200 rounded-xl px-4 py-2.5 text-xs font-bold text-slate-900 focus:ring-2 focus:ring-indigo-500/40 outline-none dark:bg-slate-950 dark:border-white/10 dark:text-white"
        />
        <BaseButton variant="emerald" class="!py-2.5 !px-6" :disabled="loading" @click="refreshAll">
          تطبيق الفترة
        </BaseButton>
      </div>
    </div>

    <!-- KPI -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div
        v-for="k in kpiCards"
        :key="k.label"
        class="group relative overflow-hidden surface-panel backdrop-blur-3xl p-8 rounded-[2.5rem] hover:border-indigo-400/40 dark:hover:border-indigo-500/20 transition-all"
      >
        <div :class="['absolute -right-8 -bottom-8 w-32 h-32 rounded-full blur-[50px] opacity-20 group-hover:opacity-35', k.glow]"></div>
        <div class="relative z-10 flex items-start justify-between gap-4">
          <div>
            <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] mb-2">{{ k.label }}</p>
            <p class="text-2xl lg:text-3xl font-black text-page-title tracking-tight">{{ k.value }}</p>
            <p v-if="k.hint" class="text-[10px] font-bold text-slate-600 dark:text-slate-500 mt-2">{{ k.hint }}</p>
          </div>
          <div :class="['px-3 py-1.5 rounded-xl text-[9px] font-black uppercase tracking-widest shrink-0', k.badgeClass]">
            {{ k.badge }}
          </div>
        </div>
      </div>
    </div>

    <!-- Library + main -->
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
      <!-- Report library -->
      <aside class="lg:col-span-3 space-y-3">
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] px-2 mb-2">مكتبة التقارير</p>
        <button
          v-for="r in reportTypes"
          :key="r.id"
          type="button"
          @click="selectReport(r.id)"
          :class="[
            'w-full text-right rounded-2xl border px-5 py-4 transition-all flex items-center gap-3',
            activeReport === r.id
              ? 'bg-indigo-100 border-indigo-300 text-slate-900 shadow-lg shadow-indigo-500/10 dark:bg-indigo-600/20 dark:border-indigo-500/40 dark:text-white'
              : 'bg-slate-100 border-slate-200 text-slate-600 hover:text-slate-900 hover:border-slate-300 dark:bg-slate-900/30 dark:border-white/5 dark:text-slate-400 dark:hover:text-white dark:hover:border-white/10',
          ]"
        >
          <span :class="['w-10 h-10 rounded-xl flex items-center justify-center text-lg shrink-0', r.iconBg]">{{ r.emoji }}</span>
          <span class="flex-1 min-w-0">
            <span class="block text-sm font-black leading-tight">{{ r.title }}</span>
            <span class="block text-[9px] font-bold text-slate-600 mt-0.5 uppercase tracking-wider">{{ r.sub }}</span>
          </span>
        </button>
      </aside>

      <!-- Detail -->
      <section class="lg:col-span-9 space-y-6">
        <div class="surface-panel backdrop-blur-3xl rounded-[2.5rem] overflow-hidden">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-8 border-b border-slate-200/80 dark:border-white/5">
            <div>
              <h2 class="text-xl font-black text-page-title">{{ currentReportTitle }}</h2>
              <p class="text-xs font-bold text-page-sub mt-1">{{ periodLabel }}</p>
            </div>
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-[9px] font-black text-slate-600 uppercase tracking-widest px-2">تصدير</span>
              <button
                type="button"
                class="px-4 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest bg-slate-100 border border-slate-200 text-slate-700 hover:text-slate-900 hover:border-emerald-500/40 dark:bg-slate-950 dark:border-white/10 dark:text-slate-300 dark:hover:text-white dark:hover:border-emerald-500/30 transition-all"
                @click="exportCsv"
              >
                CSV
              </button>
              <button
                type="button"
                class="px-4 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest bg-slate-100 border border-slate-200 text-slate-700 hover:text-slate-900 hover:border-blue-500/40 dark:bg-slate-950 dark:border-white/10 dark:text-slate-300 dark:hover:text-white dark:hover:border-blue-500/30 transition-all"
                @click="exportExcelHtml"
              >
                Excel
              </button>
              <button
                type="button"
                class="px-4 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest bg-rose-500/15 border border-rose-500/30 text-rose-400 hover:bg-rose-500/25 transition-all"
                @click="exportPdf"
              >
                PDF
              </button>
            </div>
          </div>

          <div class="p-6 lg:p-8">
            <div v-if="errorMsg" class="mb-4 p-4 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-300 text-sm font-bold">
              {{ errorMsg }}
            </div>

            <div v-if="loading" class="py-16 flex justify-center">
              <div class="w-10 h-10 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
            </div>

            <!-- Daily cheques table -->
            <div v-else-if="activeReport === 'daily'" class="overflow-x-auto">
              <table class="w-full text-right border-collapse min-w-[720px]">
                <thead>
                  <tr class="text-[10px] font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest border-b border-slate-200 dark:border-white/5">
                    <th class="py-3 px-2">رقم الشيك</th>
                    <th class="py-3 px-2">التاريخ</th>
                    <th class="py-3 px-2">المستفيد</th>
                    <th class="py-3 px-2">البنك</th>
                    <th class="py-3 px-2">المبلغ</th>
                    <th class="py-3 px-2">الحالة</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="row in chequeRows"
                    :key="row.id"
                    class="border-b border-slate-100 dark:border-white/[0.03] hover:bg-slate-50 dark:hover:bg-white/[0.02] transition-colors text-sm"
                  >
                    <td class="py-3 px-2 font-mono font-bold text-indigo-300">{{ row.cheque_number }}</td>
                    <td class="py-3 px-2 text-slate-400 font-bold">{{ formatTableDate(row.issue_date) }}</td>
                    <td class="py-3 px-2 text-slate-900 dark:text-white font-bold truncate max-w-[180px]">{{ row.payee_name }}</td>
                    <td class="py-3 px-2 text-slate-400">{{ row.bank_name }}</td>
                    <td class="py-3 px-2 font-black text-emerald-400/90">{{ formatCurrency(row.amount) }}</td>
                    <td class="py-3 px-2">
                      <span :class="['px-3 py-1 rounded-lg text-[9px] font-black uppercase tracking-widest border', statusClass(row.status)]">
                        {{ statusLabel(row.status) }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
              <div v-if="chequeRows.length === 0" class="py-16 text-center text-slate-600 text-sm font-bold">
                لا توجد شيكات في هذه الفترة
              </div>

              <div v-if="activeReport === 'daily' && chequeTotal > 0" class="flex flex-col sm:flex-row items-center justify-between gap-4 mt-8 pt-6 border-t border-white/5">
                <p class="text-[10px] font-bold text-slate-500">
                  عرض {{ pageStart }}–{{ pageEnd }} من {{ chequeTotal }} نتيجة
                </p>
                <div class="flex items-center gap-2">
                  <button
                    type="button"
                    :disabled="chequePage <= 1 || pageLoading"
                    class="px-4 py-2 rounded-xl bg-slate-100 border border-slate-200 text-slate-800 dark:bg-slate-950 dark:border-white/10 dark:text-white text-[10px] font-black disabled:opacity-40"
                    @click="chequePage--; loadCheques()"
                  >
                    السابق
                  </button>
                  <span class="text-[10px] font-black text-slate-500 px-2">صفحة {{ chequePage }} / {{ totalPages }}</span>
                  <button
                    type="button"
                    :disabled="chequePage >= totalPages || pageLoading"
                    class="px-4 py-2 rounded-xl bg-slate-100 border border-slate-200 text-slate-800 dark:bg-slate-950 dark:border-white/10 dark:text-white text-[10px] font-black disabled:opacity-40"
                    @click="chequePage++; loadCheques()"
                  >
                    التالي
                  </button>
                </div>
              </div>
            </div>

            <!-- Suppliers -->
            <div v-else-if="activeReport === 'suppliers'" class="overflow-x-auto">
              <table class="w-full text-right min-w-[560px]">
                <thead>
                  <tr class="text-[10px] font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest border-b border-slate-200 dark:border-white/5">
                    <th class="py-3 px-2">المورد</th>
                    <th class="py-3 px-2">عدد الشيكات</th>
                    <th class="py-3 px-2">إجمالي المبالغ</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(r, idx) in supplierRows" :key="idx" class="border-b border-white/[0.03] text-sm">
                    <td class="py-3 px-2 font-bold text-slate-900 dark:text-white">{{ r.supplier_name }}</td>
                    <td class="py-3 px-2 text-slate-400">{{ r.cheque_count }}</td>
                    <td class="py-3 px-2 font-black text-emerald-400">{{ formatCurrency(r.total_amount) }}</td>
                  </tr>
                </tbody>
              </table>
              <div v-if="supplierRows.length === 0" class="py-16 text-center text-slate-600 text-sm font-bold">لا بيانات</div>
            </div>

            <!-- Banks -->
            <div v-else-if="activeReport === 'banks'" class="overflow-x-auto">
              <table class="w-full text-right min-w-[560px]">
                <thead>
                  <tr class="text-[10px] font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest border-b border-slate-200 dark:border-white/5">
                    <th class="py-3 px-2">البنك</th>
                    <th class="py-3 px-2">عدد الشيكات</th>
                    <th class="py-3 px-2">إجمالي المبالغ</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(r, idx) in bankRows" :key="idx" class="border-b border-white/[0.03] text-sm">
                    <td class="py-3 px-2 font-bold text-slate-900 dark:text-white">{{ r.bank_name }}</td>
                    <td class="py-3 px-2 text-slate-400">{{ r.cheque_count }}</td>
                    <td class="py-3 px-2 font-black text-indigo-300">{{ formatCurrency(r.total_amount) }}</td>
                  </tr>
                </tbody>
              </table>
              <div v-if="bankRows.length === 0" class="py-16 text-center text-slate-600 text-sm font-bold">لا بيانات</div>
            </div>

            <!-- Audit -->
            <div v-else-if="activeReport === 'audit'" class="space-y-3 max-h-[480px] overflow-y-auto custom-scrollbar pr-1">
              <div
                v-for="log in auditLogs"
                :key="log.id"
                class="p-4 rounded-2xl bg-slate-50 border border-slate-200 hover:border-amber-500/30 dark:bg-slate-950/50 dark:border-white/5 dark:hover:border-amber-500/20 transition-colors"
              >
                <div class="flex justify-between gap-3 flex-wrap">
                  <span class="text-sm font-black text-slate-900 dark:text-white">{{ log.action }}</span>
                  <span class="text-[9px] font-bold text-slate-600">{{ formatAuditDate(log.created_at) }}</span>
                </div>
                <p
                  v-if="log.entity && log.entity !== 'legacy' && log.entity !== 'event'"
                  class="text-[9px] text-slate-500 mt-1 font-bold"
                >
                  {{ log.entity }}<span v-if="log.entity_id != null"> · #{{ log.entity_id }}</span>
                </p>
                <p v-if="log.details" class="text-xs text-slate-500 mt-2 leading-relaxed">{{ log.details }}</p>
                <p class="text-[9px] font-bold text-slate-600 mt-2">{{ log.user_name }} · {{ log.user_role }}</p>
              </div>
              <div v-if="auditLogs.length === 0" class="py-16 text-center text-slate-600 text-sm font-bold">لا سجلات تدقيق</div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <!-- Insights row -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
      <div class="relative overflow-hidden rounded-[2.5rem] border border-indigo-200/80 bg-gradient-to-br from-slate-50 via-white to-indigo-50 p-8 min-h-[220px] dark:border-indigo-500/20 dark:from-slate-950 dark:via-slate-900 dark:to-indigo-950">
        <div class="absolute inset-0 opacity-30 pointer-events-none bg-[radial-gradient(ellipse_at_top_right,_var(--tw-gradient-stops))] from-indigo-500/20 via-transparent to-transparent"></div>
        <div class="absolute bottom-0 left-0 right-0 h-24 opacity-40 bg-[linear-gradient(180deg,transparent_0%,rgba(99,102,241,0.15)_100%)]"></div>
        <div class="relative z-10 space-y-3">
          <p class="text-[10px] font-black text-indigo-400 uppercase tracking-widest">رؤى الموردين</p>
          <h3 class="text-lg font-black text-slate-900 dark:text-white">أعلى مورد حسب حجم الشيكات (الفترة المحددة)</h3>
          <p v-if="topSupplier" class="text-slate-600 dark:text-slate-300 text-sm font-bold leading-relaxed">
            <span class="text-slate-900 dark:text-white font-black">{{ topSupplier.supplier_name }}</span>
            — إجمالي
            <span class="text-emerald-400 font-black">{{ formatCurrency(topSupplier.total_amount) }}</span>
            عبر {{ topSupplier.cheque_count }} شيكاً
          </p>
          <p v-else class="text-slate-600 dark:text-slate-500 text-sm font-bold">لا يوجد بيانات موردين في هذه الفترة</p>
          <button
            type="button"
            class="text-[10px] font-black text-indigo-400 hover:text-indigo-300 uppercase tracking-widest mt-2"
            @click="selectReport('suppliers')"
          >
            عرض تحليل الموردين ←
          </button>
        </div>
      </div>

      <div class="rounded-[2.5rem] border border-slate-200/80 bg-white/90 backdrop-blur-3xl p-8 space-y-4 dark:border-white/5 dark:bg-slate-900/40">
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest">تنبيهات التدقيق</p>
        <ul class="space-y-4">
          <li v-if="summary && summary.duplicate_cheque_entries > 0" class="flex gap-3">
            <span class="w-2 h-2 mt-1.5 rounded-full bg-rose-500 shrink-0 shadow-[0_0_8px_rgba(244,63,94,0.8)]"></span>
            <div>
              <p class="text-sm font-black text-slate-900 dark:text-white">تنبيه: تكرار محتمل لأرقام شيكات</p>
              <p class="text-xs text-slate-600 dark:text-slate-500 mt-1">
                تم رصد {{ summary.duplicate_cheque_entries }} حركة إضافية بنفس رقم الشيك ضمن الفترة — راجع السجلات.
              </p>
            </div>
          </li>
          <li v-else class="flex gap-3">
            <span class="w-2 h-2 mt-1.5 rounded-full bg-emerald-500/80 shrink-0"></span>
            <p class="text-sm font-bold text-slate-600 dark:text-slate-400">لا يوجد تكرار لأرقام الشيكات في الفترة الحالية</p>
          </li>
          <li class="flex gap-3">
            <span class="w-2 h-2 mt-1.5 rounded-full bg-amber-500 shrink-0"></span>
            <p class="text-sm font-bold text-slate-600 dark:text-slate-400">راجع سجل التدقيق للتأكد من صحة العمليات الحساسة</p>
          </li>
        </ul>
        <BaseButton variant="primary" class="!py-3 !text-[10px] w-full sm:w-auto" @click="selectReport('audit')">
          فتح سجل التدقيق
        </BaseButton>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useAuthStore } from '@/store/auth'
import BaseButton from '@/components/ui/BaseButton.vue'

const { dir } = useLocaleDir()
const authStore = useAuthStore()
const exportDocDir = computed(() => (authStore.locale === 'ar' ? 'rtl' : 'ltr'))

const loading = ref(false)
const pageLoading = ref(false)
const errorMsg = ref('')

const fromDate = ref('')
const toDate = ref('')

const summary = ref(null)

const activeReport = ref('daily')
const reportTypes = [
  { id: 'daily', title: 'ملخص الشيكات اليومي', sub: 'تفاصيل حسب الفترة', emoji: '📋', iconBg: 'bg-indigo-500/15 text-indigo-400' },
  { id: 'suppliers', title: 'تحليل معاملات الموردين', sub: 'ترتيب حسب الحجم', emoji: '👥', iconBg: 'bg-emerald-500/15 text-emerald-400' },
  { id: 'banks', title: 'التوزيع البنكي', sub: 'حسب البنك', emoji: '🏦', iconBg: 'bg-blue-500/15 text-blue-400' },
  { id: 'audit', title: 'سجل التدقيق', sub: 'عمليات النظام', emoji: '🔒', iconBg: 'bg-amber-500/15 text-amber-400' },
]

const chequeRows = ref([])
const chequePage = ref(1)
const chequePageSize = ref(20)
const chequeTotal = ref(0)

const supplierRows = ref([])
const bankRows = ref([])
const auditLogs = ref([])

const defaultRange = () => {
  const end = new Date()
  const start = new Date(end.getFullYear(), end.getMonth(), 1)
  const fmt = (d) => d.toISOString().slice(0, 10)
  return { from: fmt(start), to: fmt(end) }
}

const periodLabel = computed(() => {
  if (!fromDate.value || !toDate.value) return ''
  try {
    const a = new Date(fromDate.value)
    const b = new Date(toDate.value)
    const f = new Intl.DateTimeFormat('ar-EG', { day: 'numeric', month: 'long', year: 'numeric' })
    return `${f.format(a)} — ${f.format(b)}`
  } catch {
    return ''
  }
})

const currentReportTitle = computed(() => {
  const m = reportTypes.find((r) => r.id === activeReport.value)
  return m ? m.title : ''
})

const kpiCards = computed(() => {
  const s = summary.value
  const rate = s?.collection_rate ?? 0
  const badgeRate =
    rate >= 80 ? 'bg-emerald-500/15 text-emerald-400' : rate >= 50 ? 'bg-amber-500/15 text-amber-400' : 'bg-slate-800/50 text-slate-500'
  const labelRate = rate >= 80 ? 'ممتاز' : rate >= 50 ? 'جيد' : 'ضعيف'

  return [
    {
      label: 'إجمالي المبالغ الصادرة',
      value: formatCurrency(s?.total_amount ?? 0),
      hint: s ? `محصّل: ${formatCurrency(s.cleared_amount)}` : '',
      badge: 'بالفترة',
      badgeClass: 'bg-emerald-500/10 text-emerald-400',
      glow: 'bg-emerald-500',
    },
    {
      label: 'عدد الشيكات',
      value: (s?.total_count ?? 0).toLocaleString('ar-EG'),
      hint: 'في نطاق الفترة المحددة',
      badge: 'نشط',
      badgeClass: 'bg-slate-800/50 text-slate-400',
      glow: 'bg-blue-500',
    },
    {
      label: 'معدل التحصيل',
      value: `${(s?.collection_rate ?? 0).toLocaleString('ar-EG', { maximumFractionDigits: 1 })}%`,
      hint: 'نسبة المبالغ المحصلة إلى إجمالي المبالغ',
      badge: labelRate,
      badgeClass: badgeRate,
      glow: 'bg-violet-500',
    },
  ]
})

const topSupplier = computed(() => (supplierRows.value.length ? supplierRows.value[0] : null))

const totalPages = computed(() => {
  if (chequeTotal.value <= 0) return 1
  return Math.max(1, Math.ceil(chequeTotal.value / chequePageSize.value))
})

const pageStart = computed(() => {
  if (chequeTotal.value === 0) return 0
  return (chequePage.value - 1) * chequePageSize.value + 1
})

const pageEnd = computed(() => {
  return Math.min(chequePage.value * chequePageSize.value, chequeTotal.value)
})

function formatCurrency(val) {
  return new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 2 }).format(Number(val) || 0) + ' جم'
}

function formatTableDate(iso) {
  if (!iso) return '—'
  try {
    const d = new Date(iso + (iso.length <= 10 ? 'T12:00:00' : ''))
    return new Intl.DateTimeFormat('ar-EG', { day: 'numeric', month: 'short', year: 'numeric' }).format(d)
  } catch {
    return iso
  }
}

function formatAuditDate(iso) {
  if (!iso) return ''
  try {
    return new Intl.DateTimeFormat('ar-EG', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(iso))
  } catch {
    return iso
  }
}

const statusLabel = (status) => {
  const labels = { Issued: 'صادر', Printed: 'مطبوع', Cleared: 'محصل', Cancelled: 'ملغى', Returned: 'مرتجع' }
  return labels[status] || status || '—'
}

const statusClass = (status) => {
  const classes = {
    Issued: 'text-blue-400 border-blue-500/20 bg-blue-500/5',
    Printed: 'text-cyan-400 border-cyan-500/20 bg-cyan-500/5',
    Cleared: 'text-amber-400 border-amber-500/20 bg-amber-500/10',
    Cancelled: 'text-rose-400 border-rose-500/20 bg-rose-500/5',
    Returned: 'text-slate-400 border-slate-600 bg-slate-800/50',
  }
  return classes[status] || 'text-slate-500 border-slate-700 bg-slate-800/50'
}

async function loadSummary() {
  const { data } = await api.get('/reports/summary', {
    params: { from_date: fromDate.value || undefined, to_date: toDate.value || undefined },
  })
  summary.value = data
}

async function loadCheques() {
  const inner = !loading.value
  if (inner) pageLoading.value = true
  try {
    const { data } = await api.get('/reports/cheques', {
      params: {
        from_date: fromDate.value || undefined,
        to_date: toDate.value || undefined,
        page: chequePage.value,
        page_size: chequePageSize.value,
      },
    })
    chequeRows.value = data.details || []
    chequeTotal.value = data.total ?? 0
  } finally {
    if (inner) pageLoading.value = false
  }
}

async function loadSuppliers() {
  const { data } = await api.get('/reports/by-supplier', {
    params: { from_date: fromDate.value || undefined, to_date: toDate.value || undefined, limit: 25 },
  })
  supplierRows.value = data.rows || []
}

async function loadBanks() {
  const { data } = await api.get('/reports/by-bank', {
    params: { from_date: fromDate.value || undefined, to_date: toDate.value || undefined },
  })
  bankRows.value = data.rows || []
}

async function loadAudit() {
  const { data } = await api.get('/reports/audit', { params: { limit: 80, offset: 0 } })
  auditLogs.value = data.logs || []
}

async function refreshAll() {
  errorMsg.value = ''
  loading.value = true
  try {
    await loadSummary()
    await loadSuppliers()
    chequePage.value = 1
    if (activeReport.value === 'daily') await loadCheques()
    else if (activeReport.value === 'suppliers') await loadSuppliers()
    else if (activeReport.value === 'banks') await loadBanks()
    else if (activeReport.value === 'audit') await loadAudit()
  } catch (e) {
    console.error(e)
    errorMsg.value = e.response?.data?.detail || 'تعذر تحميل التقارير. تحقق من الصلاحيات أو الاتصال.'
  } finally {
    loading.value = false
  }
}

async function selectReport(id) {
  activeReport.value = id
  errorMsg.value = ''
  loading.value = true
  try {
    if (id === 'daily') {
      chequePage.value = 1
      await loadCheques()
    } else if (id === 'suppliers') await loadSuppliers()
    else if (id === 'banks') await loadBanks()
    else if (id === 'audit') await loadAudit()
  } catch (e) {
    console.error(e)
    errorMsg.value = e.response?.data?.detail || 'فشل التحميل'
  } finally {
    loading.value = false
  }
}

function tableRowsForExport() {
  if (activeReport.value === 'daily') {
    return chequeRows.value.map((r) => ({
      رقم_الشيك: r.cheque_number,
      التاريخ: r.issue_date,
      المستفيد: r.payee_name,
      البنك: r.bank_name,
      المبلغ: r.amount,
      الحالة: r.status,
    }))
  }
  if (activeReport.value === 'suppliers') {
    return supplierRows.value.map((r) => ({
      المورد: r.supplier_name,
      عدد_الشيكات: r.cheque_count,
      الإجمالي: r.total_amount,
    }))
  }
  if (activeReport.value === 'banks') {
    return bankRows.value.map((r) => ({
      البنك: r.bank_name,
      عدد_الشيكات: r.cheque_count,
      الإجمالي: r.total_amount,
    }))
  }
  return []
}

function exportCsv() {
  const rows = tableRowsForExport()
  if (activeReport.value === 'audit') {
    const lines = auditLogs.value.map(
      (l) =>
        `"${(l.action || '').replace(/"/g, '""')}","${(l.entity || '').replace(/"/g, '""')}","${l.entity_id ?? ''}","${(l.details || '').replace(/"/g, '""')}","${l.created_at || ''}"`
    )
    const blob = new Blob(['\ufeff' + 'الإجراء,الكيان,المعرف,التفاصيل,التاريخ\n' + lines.join('\n')], { type: 'text/csv;charset=utf-8' })
    downloadBlob(blob, `audit-${fromDate.value}-${toDate.value}.csv`)
    return
  }
  if (!rows.length) return
  const keys = Object.keys(rows[0])
  const esc = (v) => `"${String(v ?? '').replace(/"/g, '""')}"`
  const body = rows.map((r) => keys.map((k) => esc(r[k])).join(',')).join('\n')
  const blob = new Blob(['\ufeff' + keys.join(',') + '\n' + body], { type: 'text/csv;charset=utf-8' })
  downloadBlob(blob, `report-${activeReport.value}-${fromDate.value}-${toDate.value}.csv`)
}

function exportExcelHtml() {
  if (activeReport.value === 'audit') {
    const rows = auditLogs.value
      .map(
        (l) =>
          `<tr><td>${escapeHtml(l.action)}</td><td>${escapeHtml(l.entity)}</td><td>${escapeHtml(l.entity_id)}</td><td>${escapeHtml(l.details)}</td><td>${escapeHtml(l.created_at)}</td></tr>`
      )
      .join('')
    const html = `<table border="1"><thead><tr><th>الإجراء</th><th>الكيان</th><th>المعرف</th><th>التفاصيل</th><th>التاريخ</th></tr></thead><tbody>${rows}</tbody></table>`
    const blob = new Blob([`\ufeff<html><head><meta charset="utf-8"></head><body dir="${exportDocDir.value}">${html}</body></html>`], {
      type: 'application/vnd.ms-excel',
    })
    downloadBlob(blob, `audit-${fromDate.value}-${toDate.value}.xls`)
    return
  }
  const rows = tableRowsForExport()
  if (!rows.length) return
  const keys = Object.keys(rows[0])
  const header = `<tr>${keys.map((k) => `<th>${k}</th>`).join('')}</tr>`
  const body = rows.map((r) => `<tr>${keys.map((k) => `<td>${r[k]}</td>`).join('')}</tr>`).join('')
  const html = `<table border="1"><thead>${header}</thead><tbody>${body}</tbody></table>`
  const blob = new Blob([`\ufeff<html><head><meta charset="utf-8"></head><body dir="${exportDocDir.value}">${html}</body></html>`], {
    type: 'application/vnd.ms-excel',
  })
  downloadBlob(blob, `report-${activeReport.value}-${fromDate.value}-${toDate.value}.xls`)
}

function escapeHtml(s) {
  return String(s ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
}

function downloadBlob(blob, name) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = name
  a.click()
  URL.revokeObjectURL(a.href)
}

function exportPdf() {
  window.print()
}

onMounted(() => {
  const r = defaultRange()
  fromDate.value = r.from
  toDate.value = r.to
  refreshAll()
})
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.08);
  border-radius: 8px;
}
</style>
