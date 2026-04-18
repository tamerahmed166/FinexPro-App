<template>
  <div class="relative flex flex-col min-h-0 flex-1 rounded-[2rem] border border-slate-200 dark:border-slate-700/50 bg-white dark:bg-[#0f172a] overflow-hidden shadow-xl" :dir="dir">
    <!-- عنوان -->
    <div class="px-4 py-3 sm:px-5 border-b border-slate-200 dark:border-slate-800/50 flex items-center justify-between gap-3 bg-slate-50 dark:bg-slate-900/20 shrink-0">
      <div class="flex items-center gap-3 min-w-0">
        <div class="w-10 h-10 shrink-0 rounded-2xl bg-indigo-500/10 flex items-center justify-center text-indigo-600 dark:text-indigo-400 border border-indigo-500/20">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path></svg>
        </div>
        <div class="min-w-0">
          <h3 class="text-xl sm:text-2xl font-black text-slate-900 dark:text-white leading-tight truncate">{{ ledgerData?.bank_name || 'البنك' }}</h3>
          <p class="text-xs sm:text-sm font-bold text-slate-500 dark:text-slate-400 mt-0.5">كشف حساب البنك — شيكات وموردين وتدفقات نقدية</p>
        </div>
      </div>
    </div>

    <!-- إحصائيات -->
    <div class="px-4 py-3 sm:px-5 grid grid-cols-2 lg:grid-cols-4 gap-2 sm:gap-3 bg-slate-50 border-b border-slate-200 dark:bg-slate-900/10 dark:border-slate-800/50 shrink-0">
      <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900/60 dark:border-slate-800/50 px-2 py-2 rounded-xl text-center">
        <p class="text-[9px] font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest mb-0.5">إجمالي شيكات (صادر)</p>
        <p class="text-base sm:text-lg font-black text-slate-900 dark:text-white leading-tight">{{ formatNumber(ledgerData?.summary?.total_cheques_out || 0) }} <span class="text-[10px]">ج.م</span></p>
      </div>
      <div class="bg-indigo-500/5 border border-indigo-500/20 px-2 py-2 rounded-xl text-center">
        <p class="text-[9px] font-black text-indigo-700 dark:text-indigo-400/80 uppercase tracking-widest mb-0.5">صافي التدفقات المسجلة</p>
        <p class="text-base sm:text-lg font-black text-slate-900 dark:text-white leading-tight">{{ formatNumber(ledgerData?.summary?.net_cash_flow_total || 0) }} <span class="text-[10px]">ج.م</span></p>
      </div>
      <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900/60 dark:border-slate-800/50 px-2 py-2 rounded-xl text-center">
        <p class="text-[9px] font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest mb-0.5">عدد الحركات</p>
        <p class="text-base sm:text-lg font-black text-slate-900 dark:text-white leading-tight">{{ ledgerData?.summary?.transaction_count ?? 0 }}</p>
      </div>
      <div :class="['px-2 py-2 rounded-xl text-center col-span-2 lg:col-span-1 border', balanceToneBg(ledgerData?.summary?.remaining_balance)]">
        <p :class="['text-[9px] font-black uppercase tracking-widest mb-0.5', balanceToneLabel(ledgerData?.summary?.remaining_balance)]">رصيد البنك</p>
        <p :class="['leading-tight font-black tabular-nums', balanceAmountClass(ledgerData?.summary?.remaining_balance)]">
          {{ formatSignedBalance(ledgerData?.summary?.remaining_balance) }} <span class="text-[10px] opacity-90">ج.م</span>
        </p>
      </div>
    </div>

    <!-- تسجيل تدفق نقدي -->
    <div v-if="canManage" class="px-4 py-3 sm:px-5 border-b border-slate-200 dark:border-slate-800/50 bg-indigo-50/50 dark:bg-indigo-950/20 shrink-0">
      <p class="text-[10px] font-black text-indigo-700 dark:text-indigo-400 uppercase tracking-widest mb-2">تسجيل تدفق نقدي يومي (كاش فلو)</p>
      <div class="flex flex-wrap items-end gap-3">
        <div class="flex flex-col min-w-[9rem]">
          <span class="text-[9px] font-black text-slate-600 mb-0.5">التاريخ</span>
          <input v-model="cashFlowForm.flow_date" type="date" class="bg-white border border-slate-200 rounded-xl px-3 py-2 text-sm font-bold dark:bg-slate-900 dark:border-slate-800 dark:text-white">
        </div>
        <div class="flex flex-col flex-1 min-w-[8rem]">
          <span class="text-[9px] font-black text-slate-600 mb-0.5">المبلغ (موجب وارد / سالب صادر)</span>
          <input v-model.number="cashFlowForm.amount" type="number" step="0.01" placeholder="0" class="bg-white border border-slate-200 rounded-xl px-3 py-2 text-sm font-black dark:bg-slate-900 dark:border-slate-800 dark:text-white">
        </div>
        <div class="flex flex-col flex-1 min-w-[10rem]">
          <span class="text-[9px] font-black text-slate-600 mb-0.5">بيان (اختياري)</span>
          <input v-model="cashFlowForm.description" type="text" placeholder="مثال: إيداع نقدية، سحب صراف..." class="bg-white border border-slate-200 rounded-xl px-3 py-2 text-sm font-bold dark:bg-slate-900 dark:border-slate-800 dark:text-white">
        </div>
        <BaseButton :disabled="savingFlow" class="!py-2.5 !px-6 !rounded-xl !text-sm" @click="submitCashFlow">
          {{ savingFlow ? 'جاري الحفظ...' : 'إضافة' }}
        </BaseButton>
      </div>
    </div>

    <!-- فلاتر -->
    <div class="px-4 py-2 sm:px-5 border-b border-slate-200 dark:border-slate-800/50 flex flex-wrap items-center justify-between gap-2 bg-slate-50 dark:bg-slate-900/20 shrink-0">
      <div class="flex flex-wrap items-end gap-2 sm:gap-3">
        <div class="flex flex-col">
          <span class="text-[9px] font-black text-slate-600 uppercase mb-0.5">من</span>
          <input v-model="filters.from" type="date" class="bg-white border border-slate-200 rounded-lg px-2 py-2 text-sm text-slate-900 dark:bg-slate-900/80 dark:border-slate-800 dark:text-white w-[11rem]">
        </div>
        <span class="text-slate-600 text-sm font-bold pb-2">—</span>
        <div class="flex flex-col">
          <span class="text-[9px] font-black text-slate-600 uppercase mb-0.5">إلى</span>
          <input v-model="filters.to" type="date" class="bg-white border border-slate-200 rounded-lg px-2 py-2 text-sm text-slate-900 dark:bg-slate-900/80 dark:border-slate-800 dark:text-white w-[11rem]">
        </div>
        <button type="button" class="p-2 bg-slate-800 text-indigo-400 rounded-lg hover:bg-slate-700 border border-slate-700/50 mb-0.5" title="تحديث" @click="fetchLedger">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
        </button>
      </div>
      <div class="flex bg-slate-100 border border-slate-200 dark:bg-slate-900/50 dark:border-slate-800 p-1 rounded-xl">
        <button
          v-for="t in filterTypes"
          :key="t.id"
          type="button"
          class="px-4 py-2 rounded-lg text-sm font-black transition-all"
          :class="activeFilter === t.id ? 'bg-indigo-600 text-white shadow-md' : 'text-slate-600 hover:text-slate-900 dark:text-slate-500 dark:hover:text-white'"
          @click="activeFilter = t.id"
        >
          {{ t.label }}
        </button>
      </div>
    </div>

    <!-- جدول -->
    <div class="flex-1 overflow-y-auto custom-scrollbar min-h-[280px] max-h-[min(70vh,720px)]">
      <table class="w-full text-right border-collapse text-sm">
        <thead class="sticky top-0 z-20 bg-slate-100 dark:bg-[#0f172a] shadow-sm">
          <tr class="text-sm font-black text-slate-600 dark:text-slate-400 uppercase tracking-wide border-b border-slate-200 dark:border-slate-800">
            <th class="px-4 sm:px-6 py-3">تاريخ</th>
            <th class="px-4 sm:px-6 py-3">البيان</th>
            <th class="px-4 sm:px-6 py-3 text-center">رقم الشيك</th>
            <th class="px-4 sm:px-6 py-3 text-center">وارد</th>
            <th class="px-4 sm:px-6 py-3 text-center">صادر</th>
            <th class="px-4 sm:px-6 py-3 text-center text-sm bg-emerald-500/10 dark:bg-emerald-500/5 border-x border-emerald-500/15 text-emerald-900 dark:text-emerald-300">رصيد البنك</th>
            <th class="px-4 sm:px-6 py-3 text-center">الحالة</th>
            <th v-if="canManage" class="px-3 py-3 text-center w-14" />
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-200/80 dark:divide-slate-800/50">
          <tr class="bg-slate-50 dark:bg-slate-900/20">
            <td class="px-4 sm:px-6 py-3 text-slate-500 font-bold">—</td>
            <td class="px-4 sm:px-6 py-3 font-black text-slate-900 dark:text-white">رصيد افتتاحي للفترة</td>
            <td class="px-4 sm:px-6 py-3 text-center">—</td>
            <td class="px-4 sm:px-6 py-3 text-center">—</td>
            <td class="px-4 sm:px-6 py-3 text-center">—</td>
            <td class="px-4 sm:px-6 py-3 text-center bg-emerald-500/5 dark:bg-emerald-500/[0.03] border-x border-emerald-500/10">
              <span :class="balanceAmountClass(ledgerData?.period_opening_balance)">{{ formatSignedBalance(ledgerData?.period_opening_balance) }} <span class="text-xs opacity-90">ج.م</span></span>
            </td>
            <td class="px-4 sm:px-6 py-3 text-center">—</td>
            <td v-if="canManage" />
          </tr>
          <tr v-for="(row, i) in displayRows" :key="i" class="hover:bg-slate-50 dark:hover:bg-slate-900/40">
            <td class="px-4 sm:px-6 py-3 font-mono text-slate-600 dark:text-slate-400">{{ row.date }}</td>
            <td class="px-4 sm:px-6 py-3">
              <p class="font-black text-slate-900 dark:text-white leading-snug text-base">{{ row.description }}</p>
              <p class="text-xs font-bold text-slate-500 mt-0.5">{{ row.kind === 'cash_flow' ? 'تدفق نقدي' : 'شيك' }}</p>
            </td>
            <td class="px-4 sm:px-6 py-3 text-center font-mono text-indigo-600 dark:text-indigo-400">{{ row.cheque_number || '—' }}</td>
            <td class="px-4 sm:px-6 py-3 text-center font-black text-emerald-600">{{ row.debit > 0 ? formatNumber(row.debit) : '—' }}</td>
            <td class="px-4 sm:px-6 py-3 text-center font-black text-rose-500">{{ row.credit > 0 ? formatNumber(row.credit) : '—' }}</td>
            <td class="px-4 sm:px-6 py-3 text-center bg-emerald-500/5 dark:bg-emerald-500/[0.03] border-x border-emerald-500/10">
              <span :class="balanceAmountClass(row.balance)">{{ formatSignedBalance(row.balance) }} <span class="text-xs opacity-90">ج.م</span></span>
            </td>
            <td class="px-4 sm:px-6 py-3 text-center">
              <span class="px-2 py-1 rounded-lg text-xs font-black border border-slate-200 dark:border-slate-700">{{ row.status_label }}</span>
            </td>
            <td v-if="canManage" class="px-2 py-3 text-center">
              <button
                v-if="row.kind === 'cash_flow' && row.entry_id"
                type="button"
                class="p-2 rounded-lg text-rose-500 hover:bg-rose-500/10 border border-transparent hover:border-rose-500/20"
                title="حذف التدفق النقدي"
                @click="deleteCashFlow(row.entry_id)"
              >
                <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
              </button>
              <span v-else class="text-slate-400">—</span>
            </td>
          </tr>
        </tbody>
      </table>
      <div v-if="!loading && !displayRows.length" class="py-12 text-center text-slate-500 font-bold">لا توجد حركات في هذه الفترة</div>
    </div>

    <div v-if="loading" class="absolute inset-0 bg-slate-950/40 backdrop-blur-sm z-30 flex items-center justify-center rounded-[2rem]">
      <div class="w-12 h-12 border-4 border-indigo-500/20 border-t-indigo-500 rounded-full animate-spin" />
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'

const { dir } = useLocaleDir()

const props = defineProps({
  bankId: { type: [Number, String], required: true },
  canManage: Boolean,
})

const loading = ref(false)
const ledgerData = ref(null)
const activeFilter = ref('all')
const filters = ref({ from: '', to: '' })
const savingFlow = ref(false)
const cashFlowForm = ref({
  flow_date: new Date().toISOString().slice(0, 10),
  amount: null,
  description: '',
})

const filterTypes = [
  { id: 'all', label: 'الكل' },
  { id: 'cheque', label: 'شيكات' },
  { id: 'cash_flow', label: 'تدفقات' },
]

const displayRows = computed(() => ledgerData.value?.rows || [])

async function fetchLedger() {
  if (!props.bankId) return
  loading.value = true
  try {
    const params = { kind: activeFilter.value }
    if (filters.value.from) params.from_date = filters.value.from
    if (filters.value.to) params.to_date = filters.value.to
    const { data } = await api.get(`/banks/${props.bankId}/ledger`, { params })
    ledgerData.value = data
  } catch (e) {
    console.error(e)
    ledgerData.value = null
  } finally {
    loading.value = false
  }
}

async function submitCashFlow() {
  const amt = Number(cashFlowForm.value.amount)
  if (!cashFlowForm.value.flow_date || Number.isNaN(amt) || amt === 0) {
    alert('أدخل تاريخاً ومبلغاً غير صفري')
    return
  }
  savingFlow.value = true
  try {
    await api.post(`/banks/${props.bankId}/cash-flows`, null, {
      params: {
        flow_date: cashFlowForm.value.flow_date,
        amount: amt,
        description: cashFlowForm.value.description?.trim() || undefined,
      },
    })
    cashFlowForm.value.amount = null
    cashFlowForm.value.description = ''
    await fetchLedger()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل حفظ التدفق')
  } finally {
    savingFlow.value = false
  }
}

async function deleteCashFlow(flowId) {
  if (!confirm('حذف هذا التدفق النقدي؟')) return
  try {
    await api.delete(`/banks/${props.bankId}/cash-flows/${flowId}`)
    await fetchLedger()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل الحذف')
  }
}

function formatNumber(val) {
  return new Intl.NumberFormat('ar-EG', { minimumFractionDigits: 0 }).format(Math.abs(Number(val) || 0))
}

function rawBalance(val) {
  return Number(val) || 0
}

function formatSignedBalance(val) {
  const n = rawBalance(val)
  const s = new Intl.NumberFormat('ar-EG', { minimumFractionDigits: 0 }).format(Math.abs(n))
  if (n < 0) return `− ${s}`
  return s
}

function balanceToneBg(val) {
  return rawBalance(val) >= 0
    ? 'bg-emerald-500/10 border-emerald-500/25 shadow-md shadow-emerald-500/5'
    : 'bg-rose-500/10 border-rose-500/25 shadow-md shadow-rose-500/5'
}

function balanceToneLabel(val) {
  return rawBalance(val) >= 0 ? 'text-emerald-700 dark:text-emerald-400' : 'text-rose-700 dark:text-rose-400'
}

function balanceAmountClass(val) {
  const n = rawBalance(val)
  const tone = n >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
  return `${tone} font-black tabular-nums text-lg sm:text-xl`
}

watch(
  () => [props.bankId, activeFilter.value, filters.value.from, filters.value.to],
  () => fetchLedger(),
  { immediate: true },
)
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 8px;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #334155;
  border-radius: 8px;
}
</style>
