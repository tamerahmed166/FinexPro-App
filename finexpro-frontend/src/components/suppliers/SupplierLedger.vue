<template>
  <div
    v-if="shouldRender"
    :class="[
      variant === 'modal'
        ? 'fixed inset-0 z-[150] flex items-center justify-center p-4'
        : 'relative w-full flex flex-col min-h-0 flex-1',
    ]"
  >
    <div
      v-if="variant === 'modal'"
      class="absolute inset-0 bg-slate-950/90 backdrop-blur-xl"
      @click="$emit('close')"
    />

    <div
      :class="cardClass"
      :dir="dir"
    >
      <!-- Header -->
      <div class="px-4 py-3 sm:px-5 border-b border-slate-200 dark:border-slate-800/50 flex items-center justify-between gap-3 bg-slate-50 dark:bg-slate-900/20 shrink-0">
        <div class="flex items-center gap-3 min-w-0">
          <div class="w-10 h-10 shrink-0 rounded-2xl bg-emerald-500/10 flex items-center justify-center text-emerald-500 border border-emerald-500/20">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
          </div>
          <div class="min-w-0">
            <h3 :class="['font-black text-slate-900 dark:text-white leading-tight truncate', comfortable ? 'text-xl sm:text-2xl' : 'text-lg sm:text-xl']">{{ ledgerData?.supplier_name || 'اسم المورد' }}</h3>
            <div :class="['flex items-center gap-1.5 text-slate-600 dark:text-slate-500 font-bold uppercase tracking-widest mt-0.5', comfortable ? 'text-xs sm:text-sm' : 'text-[10px]']">
              <span>كشف حساب تفصيلي</span>
              <span class="text-slate-400 dark:text-slate-600">•</span>
              <span>دفتر الأستاذ العام</span>
            </div>
          </div>
        </div>

        <button
          v-if="variant === 'modal'"
          type="button"
          class="w-10 h-10 shrink-0 flex items-center justify-center rounded-xl bg-slate-800/50 text-slate-400 hover:bg-rose-500/20 hover:text-rose-400 transition-all border border-slate-700/50 group"
          @click="$emit('close')"
        >
          <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 transition-transform group-hover:rotate-90" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>

      <!-- Stats -->
      <div :class="['grid grid-cols-2 lg:grid-cols-4 gap-2 sm:gap-3 bg-slate-50 border-b border-slate-200 dark:bg-slate-900/10 dark:border-slate-800/50 shrink-0', comfortable ? 'px-4 py-3 sm:px-5' : 'px-3 py-2.5 sm:px-4']">
        <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900/60 dark:border-slate-800/50 px-2 py-2 rounded-xl text-center group hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <p :class="['font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest mb-0.5', comfortable ? 'text-xs' : 'text-[9px]']">إجمالي الفواتير</p>
          <p :class="['font-black text-slate-900 dark:text-white leading-tight', comfortable ? 'text-lg sm:text-xl' : 'text-base sm:text-lg']">{{ formatNumber(ledgerData?.summary?.total_invoices || 0) }} <span :class="comfortable ? 'text-xs' : 'text-[10px]'">ج.م</span></p>
        </div>
        <div class="bg-blue-500/5 border border-blue-500/20 px-2 py-2 rounded-xl text-center group hover:border-blue-500/40 transition-all">
          <p :class="['font-black text-blue-700 dark:text-blue-500/70 uppercase tracking-widest mb-0.5', comfortable ? 'text-xs' : 'text-[9px]']">إجمالي المدفوع</p>
          <p :class="['font-black text-slate-900 dark:text-white leading-tight', comfortable ? 'text-lg sm:text-xl' : 'text-base sm:text-lg']">{{ formatNumber(ledgerData?.summary?.total_paid || 0) }} <span :class="comfortable ? 'text-xs' : 'text-[10px]'">ج.م</span></p>
        </div>
        <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900/60 dark:border-slate-800/50 px-2 py-2 rounded-xl text-center group hover:border-slate-300 dark:hover:border-slate-700 transition-all">
          <p :class="['font-black text-slate-600 dark:text-slate-500 uppercase tracking-widest mb-0.5', comfortable ? 'text-xs' : 'text-[9px]']">عدد المعاملات</p>
          <p :class="['font-black text-slate-900 dark:text-white leading-tight', comfortable ? 'text-lg sm:text-xl' : 'text-base sm:text-lg']">{{ ledgerData?.summary?.transaction_count || 0 }}</p>
        </div>
        <div
          :class="[
            'border px-2 py-2 rounded-xl text-center shadow-md transition-all col-span-2 lg:col-span-1',
            balanceToneBg(ledgerData?.summary?.remaining_balance),
          ]"
        >
          <p :class="['font-black uppercase tracking-widest mb-0.5', comfortable ? 'text-xs' : 'text-[9px]', balanceToneLabel(ledgerData?.summary?.remaining_balance)]">رصيد المورد</p>
          <p :class="['leading-tight font-black tabular-nums', balanceAmountClass(ledgerData?.summary?.remaining_balance)]">
            {{ formatSignedBalance(ledgerData?.summary?.remaining_balance) }} <span :class="comfortable ? 'text-xs opacity-90' : 'text-[10px] opacity-90'">ج.م</span>
          </p>
        </div>
      </div>

      <!-- Filters -->
      <div :class="['border-b border-slate-200 dark:border-slate-800/50 flex flex-wrap items-center justify-between gap-2 sm:gap-3 bg-slate-50 dark:bg-slate-900/20 shrink-0', comfortable ? 'px-4 py-3 sm:px-5' : 'px-3 py-2 sm:px-4']">
        <div class="flex flex-wrap items-end gap-2 sm:gap-3">
          <div class="flex items-end gap-2">
            <div class="flex flex-col">
              <span :class="['font-black text-slate-600 uppercase mb-0.5', comfortable ? 'text-xs' : 'text-[8px]']">من</span>
              <input v-model="filters.from" type="date" :class="['bg-white border border-slate-200 rounded-lg text-slate-900 outline-none focus:border-emerald-500 transition-all dark:bg-slate-900/80 dark:border-slate-800 dark:text-white', comfortable ? 'px-3 py-2 text-sm w-[11rem]' : 'px-2 py-1.5 text-[11px] w-[9.5rem]']">
            </div>
            <span :class="['text-slate-600 font-bold pb-2', comfortable ? 'text-sm' : 'text-[10px]']">—</span>
            <div class="flex flex-col">
              <span :class="['font-black text-slate-600 uppercase mb-0.5', comfortable ? 'text-xs' : 'text-[8px]']">إلى</span>
              <input v-model="filters.to" type="date" :class="['bg-white border border-slate-200 rounded-lg text-slate-900 outline-none focus:border-emerald-500 transition-all dark:bg-slate-900/80 dark:border-slate-800 dark:text-white', comfortable ? 'px-3 py-2 text-sm w-[11rem]' : 'px-2 py-1.5 text-[11px] w-[9.5rem]']">
            </div>
          </div>
          <button type="button" class="p-2 bg-slate-800 text-emerald-500 rounded-lg hover:bg-slate-700 transition-all border border-slate-700/50" title="تحديث" @click="fetchLedger">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
          </button>
        </div>

        <div class="flex bg-slate-100 border border-slate-200 dark:bg-slate-900/50 dark:border-slate-800 p-1 rounded-xl">
          <button
            v-for="type in filterTypes"
            :key="type.id"
            type="button"
            :class="[
              'rounded-lg font-black transition-all',
              comfortable ? 'px-4 py-2 text-sm' : 'px-3 py-1.5 text-[10px]',
              activeFilter === type.id ? 'bg-emerald-500 text-slate-900 shadow-md shadow-emerald-500/20' : 'text-slate-600 hover:text-slate-900 dark:text-slate-500 dark:hover:text-white',
            ]"
            @click="activeFilter = type.id"
          >
            {{ type.label }}
          </button>
        </div>
      </div>

      <!-- Table -->
      <div class="flex-1 overflow-y-auto custom-scrollbar min-h-0">
        <table class="w-full text-right border-collapse">
          <thead class="sticky top-0 z-20 bg-slate-100 dark:bg-[#0f172a] shadow-sm">
            <tr :class="['font-black text-slate-600 uppercase tracking-widest border-b border-slate-200 dark:border-slate-800', comfortable ? 'text-sm' : 'text-[9px]']">
              <th :class="comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2'">تاريخ</th>
              <th :class="comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2'">البيان</th>
              <th :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">رقم الشيك</th>
              <th :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">مدين</th>
              <th :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">دائن</th>
              <th :class="['text-center bg-emerald-500/10 dark:bg-emerald-500/5 border-x border-emerald-500/15', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-[10px]']">رصيد المورد</th>
              <th :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">الحالة</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/30">
            <tr class="bg-slate-50 dark:bg-slate-900/20 group hover:bg-slate-100 dark:hover:bg-slate-900/40 transition-colors">
              <td :class="['font-bold text-slate-500', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-[11px]']">—</td>
              <td :class="comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2'">
                <div class="flex items-center gap-2">
                  <div :class="['rounded-md bg-slate-800 flex items-center justify-center text-slate-500 shrink-0', comfortable ? 'w-9 h-9' : 'w-7 h-7']">
                    <svg xmlns="http://www.w3.org/2000/svg" :class="comfortable ? 'w-4 h-4' : 'w-3.5 h-3.5'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 2v20M5 5l14 14M19 5L5 14"></path></svg>
                  </div>
                  <p :class="['font-black text-slate-900 dark:text-white', comfortable ? 'text-base' : 'text-xs']">الرصيد الافتتاحي</p>
                </div>
              </td>
              <td :class="['text-center font-bold text-slate-600', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-[11px]']">—</td>
              <td :class="['text-center font-bold text-slate-500', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-xs']">—</td>
              <td :class="['text-center font-bold text-slate-500', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-xs']">—</td>
              <td :class="['text-center bg-emerald-500/5 dark:bg-emerald-500/[0.03] border-x border-emerald-500/10', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span :class="balanceAmountClass(ledgerData?.period_opening_balance)">{{ formatSignedBalance(ledgerData?.period_opening_balance) }} <span :class="comfortable ? 'text-xs' : 'text-[10px]'">ج.م</span></span>
              </td>
              <td :class="comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2 text-center'">—</td>
            </tr>

            <tr v-for="(row, i) in filteredRows" :key="i" class="hover:bg-slate-50 dark:hover:bg-slate-900/40 transition-colors group">
              <td :class="['font-mono text-slate-500', comfortable ? 'px-4 sm:px-6 py-3 text-sm' : 'px-3 sm:px-5 py-2 text-[11px]']">{{ row.date }}</td>
              <td :class="comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2'">
                <div class="flex items-center gap-2">
                  <div :class="['rounded-lg flex items-center justify-center border shrink-0 transition-all group-hover:scale-105', getKindStyles(row.kind).bg, comfortable ? 'w-9 h-9' : 'w-7 h-7']">
                    <span :class="comfortable ? 'w-4 h-4 inline-flex [&>svg]:w-full [&>svg]:h-full' : 'w-3.5 h-3.5 inline-flex [&>svg]:w-full [&>svg]:h-full'" v-html="getKindStyles(row.kind).icon" />
                  </div>
                  <div class="min-w-0">
                    <p :class="['font-black text-slate-900 dark:text-white leading-snug', comfortable ? 'text-base' : 'text-xs']">{{ row.description }}</p>
                    <p :class="['font-bold text-slate-600 uppercase tracking-wider', comfortable ? 'text-xs' : 'text-[9px]']">{{ row.kind }}</p>
                  </div>
                </div>
              </td>
              <td :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span v-if="row.cheque_number" :class="['font-black text-emerald-500/80 font-mono', comfortable ? 'text-sm' : 'text-[11px]']">{{ row.cheque_number }}</span>
                <span v-else :class="['text-slate-700', comfortable ? 'text-sm' : 'text-[11px]']">—</span>
              </td>
              <td :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span v-if="row.debit > 0" :class="['font-black text-rose-500', comfortable ? 'text-base' : 'text-xs']">{{ formatNumber(row.debit) }}</span>
                <span v-else :class="['text-slate-700', comfortable ? 'text-sm' : 'text-xs']">—</span>
              </td>
              <td :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span v-if="row.credit > 0" :class="['font-black text-emerald-500', comfortable ? 'text-base' : 'text-xs']">{{ formatNumber(row.credit) }}</span>
                <span v-else :class="['text-slate-700', comfortable ? 'text-sm' : 'text-xs']">—</span>
              </td>
              <td :class="['text-center bg-emerald-500/5 dark:bg-emerald-500/[0.03] border-x border-emerald-500/10', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span :class="balanceAmountClass(row.balance)">{{ formatSignedBalance(row.balance) }} <span :class="comfortable ? 'text-xs opacity-90' : 'text-[10px] opacity-90'">ج.م</span></span>
              </td>
              <td :class="['text-center', comfortable ? 'px-4 sm:px-6 py-3' : 'px-3 sm:px-5 py-2']">
                <span :class="['rounded-lg font-black uppercase tracking-wide border border-current', getKindStyles(row.kind).label, comfortable ? 'px-2.5 py-1.5 text-xs' : 'px-2 py-1 text-[8px]']">
                  {{ row.status_label || row.kind }}
                </span>
              </td>
            </tr>

            <tr class="bg-slate-100 dark:bg-slate-900/40 font-black">
              <td :class="['text-slate-900 dark:text-white', comfortable ? 'px-4 sm:px-6 py-4 text-base' : 'px-3 sm:px-5 py-3 text-xs']" colspan="3">إجمالي الحركات لهذه الفترة</td>
              <td :class="['text-center text-rose-400', comfortable ? 'px-4 sm:px-6 py-4 text-base' : 'px-3 sm:px-5 py-3 text-sm']">{{ formatNumber(periodTotals.debit) }}</td>
              <td :class="['text-center text-emerald-400', comfortable ? 'px-4 sm:px-6 py-4 text-base' : 'px-3 sm:px-5 py-3 text-sm']">{{ formatNumber(periodTotals.credit) }}</td>
              <td :class="['text-center bg-emerald-500/10 dark:bg-emerald-500/10 border-x border-emerald-500/15', comfortable ? 'px-4 sm:px-6 py-4' : 'px-3 sm:px-5 py-3']">
                <span :class="balanceAmountClass(ledgerData?.summary?.remaining_balance)">{{ formatSignedBalance(ledgerData?.summary?.remaining_balance) }} <span :class="comfortable ? 'text-xs' : 'text-[10px]'">ج.م</span></span>
              </td>
              <td />
            </tr>
          </tbody>
        </table>

        <div v-if="!loading && !filteredRows.length" class="py-16 text-center">
          <div class="w-20 h-20 bg-slate-900 border border-slate-800 rounded-[2rem] flex items-center justify-center mx-auto mb-6 shadow-inner animate-pulse">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-10 h-10 text-slate-700" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="9" y1="9" x2="15" y2="15"></line><line x1="15" y1="9" x2="9" y2="15"></line></svg>
          </div>
          <p class="text-slate-500 font-bold text-lg">لا توجد عمليات مسجلة لهذا المورد في هذه الفترة</p>
        </div>
      </div>

      <!-- Footer -->
      <div :class="['bg-slate-50 border-t border-slate-200 dark:bg-[#0f172a] dark:border-slate-800/50 flex flex-wrap justify-between items-center gap-2 z-10 shrink-0', comfortable ? 'px-4 py-3 sm:px-5' : 'px-3 py-2.5 sm:px-4']">
        <button
          v-if="variant === 'modal'"
          type="button"
          class="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-white rounded-xl font-black text-[10px] transition-all border border-slate-700/50"
          @click="$emit('close')"
        >
          إغلاق
        </button>
        <span v-else />

        <div class="flex flex-wrap gap-2 justify-end">
          <button type="button" class="flex items-center gap-2 px-3 py-2 bg-slate-800/50 hover:bg-slate-700 text-slate-300 hover:text-white rounded-xl font-black text-[10px] transition-all border border-slate-700/50 group" @click="printLedger">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5 text-slate-500 group-hover:text-emerald-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 6 2 18 2 18 9"></polyline><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8"></rect></svg>
            طباعة
          </button>
          <button type="button" class="flex items-center gap-2 px-3 py-2 bg-slate-800/50 hover:bg-slate-700 text-slate-300 hover:text-white rounded-xl font-black text-[10px] transition-all border border-slate-700/50 group">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5 text-slate-500 group-hover:text-rose-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
            تصدير PDF
          </button>
          <button type="button" class="flex items-center gap-2 px-3 py-2 bg-emerald-500 text-slate-900 rounded-xl font-black text-[10px] transition-all border border-emerald-400/50 shadow-md shadow-emerald-500/10 group">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="8" y1="13" x2="16" y2="13"></line><line x1="8" y1="17" x2="16" y2="17"></line><line x1="10" y1="9" x2="10" y2="9"></line></svg>
            تصدير Excel
          </button>
        </div>
      </div>

      <div v-if="loading" class="absolute inset-0 bg-slate-950/60 backdrop-blur-md z-50 flex flex-col items-center justify-center">
        <div class="w-20 h-20 border-4 border-emerald-500/10 border-t-emerald-500 rounded-full animate-spin mb-6" />
        <p class="text-slate-900 dark:text-white font-black tracking-widest uppercase text-xs animate-pulse">جاري فحص الحركات المالية...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'

const { dir } = useLocaleDir()

const props = defineProps({
  show: Boolean,
  supplierId: [Number, String],
  /** modal: نافذة ملء الشاشة — inline: مضمن داخل الصفحة */
  variant: {
    type: String,
    default: 'modal',
    validator: (v) => ['modal', 'inline'].includes(v),
  },
  /** خطوط أكبر وأوضح للعرض المضمن */
  comfortable: Boolean,
})

defineEmits(['close'])

const loading = ref(false)
const ledgerData = ref(null)
const activeFilter = ref('all')
const filters = ref({
  from: '',
  to: '',
})

const shouldRender = computed(() => {
  if (props.variant === 'inline') return props.supplierId != null && props.supplierId !== ''
  return props.show
})

const cardClass = computed(() => {
  const base =
    'bg-white border border-slate-200 w-full overflow-hidden relative z-10 shadow-xl flex flex-col dark:bg-[#0f172a] dark:border-slate-700/50 dark:shadow-[0_0_150px_rgba(0,0,0,0.7)] animate-in fade-in zoom-in-95 duration-300'
  if (props.variant === 'modal') {
    return `${base} max-w-7xl h-[96vh] max-h-[96vh] rounded-[2rem] md:rounded-[3rem]`
  }
  return `${base} flex-1 min-h-[480px] max-h-[min(88vh,calc(100vh-12rem))] rounded-[2rem] md:rounded-[2.5rem]`
})

const filterTypes = [
  { id: 'all', label: 'الكل' },
  { id: 'invoice', label: 'فواتير' },
  { id: 'payment', label: 'مدفوعات' },
  { id: 'cheque', label: 'شيكات' },
]

const filteredRows = computed(() => {
  if (!ledgerData.value?.rows) return []
  if (activeFilter.value === 'all') return ledgerData.value.rows
  return ledgerData.value.rows.filter((row) => row.kind === activeFilter.value)
})

const periodTotals = computed(() =>
  filteredRows.value.reduce(
    (acc, row) => {
      acc.debit += row.debit || 0
      acc.credit += row.credit || 0
      return acc
    },
    { debit: 0, credit: 0 },
  ),
)

const fetchLedger = async () => {
  if (!props.supplierId) return
  loading.value = true
  try {
    const params = {}
    if (filters.value.from) params.from_date = filters.value.from
    if (filters.value.to) params.to_date = filters.value.to

    const response = await api.get(`/suppliers/${props.supplierId}/ledger`, { params })
    ledgerData.value = response.data
  } catch (error) {
    console.error('Ledger fetch error:', error)
  } finally {
    loading.value = false
  }
}

const formatNumber = (val) => {
  return new Intl.NumberFormat('ar-EG', { minimumFractionDigits: 0 }).format(Math.abs(val))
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
    ? 'bg-emerald-500/10 border border-emerald-500/25 shadow-md shadow-emerald-500/5'
    : 'bg-rose-500/10 border border-rose-500/25 shadow-md shadow-rose-500/5'
}

function balanceToneLabel(val) {
  return rawBalance(val) >= 0 ? 'text-emerald-700 dark:text-emerald-400' : 'text-rose-700 dark:text-rose-400'
}

function balanceAmountClass(val) {
  const n = rawBalance(val)
  const tone = n >= 0 ? 'text-emerald-600 dark:text-emerald-400' : 'text-rose-600 dark:text-rose-400'
  const size = props.comfortable ? 'text-lg sm:text-xl' : 'text-base sm:text-lg'
  return `${tone} font-black tabular-nums ${size}`
}

const getKindStyles = (kind) => {
  const styles = {
    invoice: {
      bg: 'bg-rose-500/10 border-rose-500/20 text-rose-500',
      label: 'bg-rose-500/10 text-rose-500 border-rose-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>',
    },
    payment: {
      bg: 'bg-emerald-500/10 border-emerald-500/20 text-emerald-500',
      label: 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 12 20 22 4 22 4 12"></polyline><rect x="2" y="7" width="20" height="5"></rect><line x1="12" y1="22" x2="12" y2="7"></line><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"></path><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"></path></svg>',
    },
    cheque: {
      bg: 'bg-blue-500/10 border-blue-500/20 text-blue-500',
      label: 'bg-blue-500/10 text-blue-500 border-blue-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><rect x="2" y="5" width="20" height="14" rx="2"></rect><line x1="2" y1="10" x2="22" y2="10"></line></svg>',
    },
  }
  return styles[kind] || { bg: 'bg-slate-800 text-slate-400', label: 'bg-slate-800 text-slate-400', icon: '' }
}

const printLedger = () => {
  window.print()
}

watch(
  () => [props.variant, props.show, props.supplierId],
  () => {
    if (shouldRender.value) fetchLedger()
  },
  { immediate: true },
)
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  width: 10px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: rgba(15, 23, 42, 0.5);
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #1e293b;
  border-radius: 20px;
  border: 3px solid #0f172a;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #334155;
}

@media print {
  .fixed {
    position: static;
    display: block;
    height: auto;
  }
  .absolute {
    display: none;
  }
  .bg-\[\#0f172a\] {
    background: white !important;
    color: black !important;
  }
  .text-white {
    color: black !important;
  }
  .border-slate-800\/50 {
    border-color: #eee !important;
  }
  button,
  .filters-row,
  .modal-header-btns {
    display: none !important;
  }
}
</style>
