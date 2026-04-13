<template>
  <div v-if="show" class="fixed inset-0 z-[150] flex items-center justify-center p-4">
    <div class="absolute inset-0 bg-slate-950/90 backdrop-blur-xl" @click="$emit('close')"></div>
    
    <div class="bg-[#0f172a] border border-slate-700/50 w-full max-w-7xl h-[92vh] rounded-[3.5rem] overflow-hidden relative z-10 shadow-[0_0_150px_rgba(0,0,0,0.7)] flex flex-col animate-in fade-in zoom-in-95 duration-500" dir="rtl">
      
      <!-- Header Area -->
      <div class="p-8 border-b border-slate-800/50 flex items-center justify-between bg-slate-900/20">
        <div class="flex items-center gap-6">
          <div class="w-16 h-16 rounded-3xl bg-emerald-500/10 flex items-center justify-center text-emerald-500 border border-emerald-500/20 shadow-lg shadow-emerald-500/5">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line><polyline points="10 9 9 9 8 9"></polyline></svg>
          </div>
          <div>
            <h3 class="text-3xl font-black text-white mb-1 tracking-tight">{{ ledgerData?.supplier_name || 'اسم المورد' }}</h3>
            <div class="flex items-center gap-2 text-slate-500 font-bold text-xs uppercase tracking-widest">
              <span>كشف حساب تفصيلي</span>
              <div class="w-1.5 h-1.5 rounded-full bg-slate-700"></div>
              <span>دفتر الأستاذ العام</span>
            </div>
          </div>
        </div>
        
        <button @click="$emit('close')" class="w-14 h-14 flex items-center justify-center rounded-2xl bg-slate-800/50 text-slate-400 hover:bg-rose-500/20 hover:text-rose-400 transition-all border border-slate-700/50 group">
          <svg xmlns="http://www.w3.org/2000/svg" class="w-7 h-7 transition-transform group-hover:rotate-90" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>

      <!-- Stats Summary Boxes (Matching Image 2) -->
      <div class="p-8 grid grid-cols-1 md:grid-cols-4 gap-6 bg-slate-900/10 border-b border-slate-800/50">
        <div class="bg-slate-900/60 border border-slate-800/50 p-6 rounded-[2rem] text-center group hover:border-slate-700 transition-all">
          <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3">إجمالي الفواتير</p>
          <p class="text-2xl font-black text-white">{{ formatNumber(ledgerData?.summary?.total_invoices || 0) }} <span class="text-xs text-slate-600 font-bold mx-1">ج.م</span></p>
        </div>
        <div class="bg-blue-500/5 border border-blue-500/20 p-6 rounded-[2rem] text-center group hover:border-blue-500/40 transition-all">
          <p class="text-[10px] font-black text-blue-500/70 uppercase tracking-widest mb-3">إجمالي المدفوع</p>
          <p class="text-2xl font-black text-white">{{ formatNumber(ledgerData?.summary?.total_paid || 0) }} <span class="text-xs text-slate-600 font-bold mx-1">ج.م</span></p>
        </div>
        <div class="bg-slate-900/60 border border-slate-800/50 p-6 rounded-[2rem] text-center group hover:border-slate-700 transition-all">
          <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-3">عدد المعاملات</p>
          <p class="text-2xl font-black text-white">{{ ledgerData?.summary?.transaction_count || 0 }}</p>
        </div>
        <div class="bg-amber-500/5 border border-amber-500/20 p-6 rounded-[2rem] text-center shadow-lg shadow-amber-500/5 group hover:border-amber-500/40 transition-all">
          <p class="text-[10px] font-black text-amber-500 uppercase tracking-widest mb-3">الرصيد المتبقي</p>
          <p class="text-2xl font-black text-amber-500">{{ formatNumber(ledgerData?.summary?.remaining_balance || 0) }} <span class="text-xs text-slate-600 font-bold mx-1">ج.م</span></p>
        </div>
      </div>

      <!-- Filters Row (Matching Image 2) -->
      <div class="p-6 px-10 border-b border-slate-800/50 flex flex-wrap items-center justify-between gap-6 bg-slate-900/20">
        <!-- Date Filters -->
        <div class="flex items-center gap-6">
          <div class="flex items-center gap-3">
             <div class="flex flex-col">
              <span class="text-[9px] font-black text-slate-600 uppercase mb-1 mr-2">من تاريخ</span>
              <input type="date" v-model="filters.from" class="bg-slate-900/80 border border-slate-800 rounded-xl px-4 py-2 text-xs text-white outline-none focus:border-emerald-500 transition-all w-40">
            </div>
            <div class="text-slate-700 pt-5 font-bold">إلى</div>
            <div class="flex flex-col">
              <span class="text-[9px] font-black text-slate-600 uppercase mb-1 mr-2">إلى تاريخ</span>
              <input type="date" v-model="filters.to" class="bg-slate-900/80 border border-slate-800 rounded-xl px-4 py-2 text-xs text-white outline-none focus:border-emerald-500 transition-all w-40">
            </div>
          </div>
          <button @click="fetchLedger" class="mt-4 p-3.5 bg-slate-800 text-emerald-500 rounded-xl hover:bg-slate-700 transition-all border border-slate-700/50">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
          </button>
        </div>

        <!-- Type Segmented Control -->
        <div class="flex bg-slate-900/50 border border-slate-800 p-1.5 rounded-[1.5rem]">
          <button 
            v-for="type in filterTypes" 
            :key="type.id"
            @click="activeFilter = type.id"
            :class="['px-6 py-2.5 rounded-xl text-xs font-black transition-all', activeFilter === type.id ? 'bg-emerald-500 text-slate-900 shadow-lg shadow-emerald-500/20' : 'text-slate-500 hover:text-white']"
          >
            {{ type.label }}
          </button>
        </div>
      </div>

      <!-- Ledger Table (Enhanced per Image 2) -->
      <div class="flex-1 overflow-y-auto custom-scrollbar">
        <table class="w-full text-right border-collapse">
          <thead class="sticky top-0 z-20 bg-[#0f172a] shadow-sm">
            <tr class="text-[10px] font-black text-slate-600 uppercase tracking-widest border-b border-slate-800">
              <th class="px-10 py-5">تاريخ</th>
              <th class="px-10 py-5">البيان</th>
              <th class="px-10 py-5 text-center">رقم الشيك</th>
              <th class="px-10 py-5 text-center">مدين</th>
              <th class="px-10 py-5 text-center">دائن</th>
              <th class="px-10 py-5 text-center">الرصيد</th>
              <th class="px-10 py-5 text-center">الحالة</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-800/30">
            <!-- Opening Balance Row if no date filter or handled in backend -->
            <tr class="bg-slate-900/20 group hover:bg-slate-900/40 transition-colors">
              <td class="px-10 py-5 text-xs font-bold text-slate-500">—</td>
              <td class="px-10 py-5">
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 rounded-lg bg-slate-800 flex items-center justify-center text-slate-500">
                    <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 2v20M5 5l14 14M19 5L5 14"></path></svg>
                  </div>
                  <p class="text-sm font-black text-white">الرصيد الافتتاحي</p>
                </div>
              </td>
              <td class="px-10 py-5 text-center text-xs font-bold text-slate-600">—</td>
              <td class="px-10 py-5 text-center text-sm font-bold text-slate-500">—</td>
              <td class="px-10 py-5 text-center text-sm font-bold text-slate-500">—</td>
              <td class="px-10 py-5 text-center">
                <span class="text-sm font-black text-white">{{ formatNumber(ledgerData?.period_opening_balance || 0) }}</span>
              </td>
              <td class="px-10 py-5 text-center">—</td>
            </tr>

            <tr v-for="(row, i) in filteredRows" :key="i" class="hover:bg-slate-900/40 transition-colors group">
              <td class="px-10 py-5 text-xs font-mono text-slate-500 tracking-tighter">{{ row.date }}</td>
              <td class="px-10 py-5">
                <div class="flex items-center gap-4">
                   <div :class="['w-9 h-9 rounded-xl flex items-center justify-center border transition-all group-hover:scale-110', getKindStyles(row.kind).bg]">
                      <svg v-html="getKindStyles(row.kind).icon" class="w-4.5 h-4.5"></svg>
                   </div>
                   <div>
                     <p class="text-sm font-black text-white leading-tight mb-0.5">{{ row.description }}</p>
                     <p class="text-[10px] font-bold text-slate-600 uppercase tracking-widest">معاملة نظام {{ row.kind }}</p>
                   </div>
                </div>
              </td>
              <td class="px-10 py-5 text-center">
                <span v-if="row.cheque_number" class="text-xs font-black text-emerald-500/80 font-mono tracking-widest">{{ row.cheque_number }}</span>
                <span v-else class="text-slate-800 text-xs">—</span>
              </td>
              <td class="px-10 py-5 text-center">
                <span v-if="row.debit > 0" class="text-sm font-black text-rose-500">{{ formatNumber(row.debit) }}</span>
                <span v-else class="text-slate-800 text-sm">—</span>
              </td>
              <td class="px-10 py-5 text-center">
                <span v-if="row.credit > 0" class="text-sm font-black text-emerald-500">{{ formatNumber(row.credit) }}</span>
                <span v-else class="text-slate-800 text-sm">—</span>
              </td>
              <td class="px-10 py-5 text-center">
                <span class="text-sm font-black text-slate-300">{{ formatNumber(row.balance) }} <span class="text-[9px] text-slate-600 font-bold ml-1">ج.م</span></span>
              </td>
              <td class="px-10 py-5 text-center">
                <span :class="['px-5 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest border border-current shadow-sm', getKindStyles(row.kind).label]">
                  {{ row.status_label || row.kind }}
                </span>
              </td>
            </tr>

            <!-- Summary Total Row -->
            <tr class="bg-slate-900/40 font-black">
              <td class="px-10 py-8 text-sm text-white" colspan="3">إجمالي الحركات لهذه الفترة</td>
              <td class="px-10 py-8 text-center text-rose-400 text-lg">{{ formatNumber(periodTotals.debit) }}</td>
              <td class="px-10 py-8 text-center text-emerald-400 text-lg">{{ formatNumber(periodTotals.credit) }}</td>
              <td class="px-10 py-8 text-center text-white text-lg underline decoration-slate-700 underline-offset-8">{{ formatNumber(ledgerData?.summary?.remaining_balance || 0) }}</td>
              <td></td>
            </tr>
          </tbody>
        </table>

        <!-- Empty State -->
        <div v-if="!loading && !filteredRows.length" class="py-32 text-center">
          <div class="w-20 h-20 bg-slate-900 border border-slate-800 rounded-[2rem] flex items-center justify-center mx-auto mb-6 shadow-inner animate-pulse">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-10 h-10 text-slate-700" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><line x1="9" y1="9" x2="15" y2="15"></line><line x1="15" y1="9" x2="9" y2="15"></line></svg>
          </div>
          <p class="text-slate-500 font-bold text-lg">لا توجد عمليات مسجلة لهذا المورد في هذه الفترة</p>
        </div>
      </div>

      <!-- Action Footer (Matching Image 2) -->
      <div class="p-8 px-12 bg-[#0f172a] border-t border-slate-800/50 flex justify-between items-center z-10">
        <button @click="$emit('close')" class="px-10 py-4 bg-slate-800 hover:bg-slate-700 text-white rounded-2xl font-black text-xs transition-all border border-slate-700/50 shadow-md">إغلاق</button>
        
        <div class="flex gap-4">
          <button @click="printLedger" class="flex items-center gap-3 px-8 py-4 bg-slate-800/50 hover:bg-slate-700 text-slate-300 hover:text-white rounded-2xl font-black text-xs transition-all border border-slate-700/50 group">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 text-slate-500 group-hover:text-emerald-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 6 2 18 2 18 9"></polyline><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8"></rect></svg>
             طباعة
          </button>
          <button class="flex items-center gap-3 px-8 py-4 bg-slate-800/50 hover:bg-slate-700 text-slate-300 hover:text-white rounded-2xl font-black text-xs transition-all border border-slate-700/50 group">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 text-slate-500 group-hover:text-rose-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
             تصدير PDF
          </button>
          <button class="flex items-center gap-3 px-8 py-4 bg-emerald-500 text-slate-900 rounded-2xl font-black text-xs transition-all border border-emerald-400/50 shadow-lg shadow-emerald-500/10 group">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="8" y1="13" x2="16" y2="13"></line><line x1="8" y1="17" x2="16" y2="17"></line><line x1="10" y1="9" x2="10" y2="9"></line></svg>
             تصدير Excel
          </button>
        </div>
      </div>

      <!-- Loading Overlay -->
      <div v-if="loading" class="absolute inset-0 bg-slate-950/60 backdrop-blur-md z-50 flex flex-col items-center justify-center">
        <div class="w-20 h-20 border-4 border-emerald-500/10 border-t-emerald-500 rounded-full animate-spin mb-6"></div>
        <p class="text-white font-black tracking-widest uppercase text-xs animate-pulse">جاري فحص الحركات المالية...</p>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import api from '@/core/api/client'

const props = defineProps({
  show: Boolean,
  supplierId: [Number, String]
})

const emit = defineEmits(['close'])

const loading = ref(false)
const ledgerData = ref(null)
const activeFilter = ref('all')
const filters = ref({
  from: '',
  to: ''
})

const filterTypes = [
  { id: 'all', label: 'الكل' },
  { id: 'invoice', label: 'فواتير' },
  { id: 'payment', label: 'مدفوعات' },
  { id: 'cheque', label: 'شيكات' }
]

const filteredRows = computed(() => {
  if (!ledgerData.value?.rows) return []
  if (activeFilter.value === 'all') return ledgerData.value.rows
  return ledgerData.value.rows.filter(row => row.kind === activeFilter.value)
})

const periodTotals = computed(() => {
  return filteredRows.value.reduce((acc, row) => {
    acc.debit += (row.debit || 0)
    acc.credit += (row.credit || 0)
    return acc
  }, { debit: 0, credit: 0 })
})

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

const getKindStyles = (kind) => {
  const styles = {
    'invoice': {
      bg: 'bg-rose-500/10 border-rose-500/20 text-rose-500',
      label: 'bg-rose-500/10 text-rose-500 border-rose-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>'
    },
    'payment': {
      bg: 'bg-emerald-500/10 border-emerald-500/20 text-emerald-500',
      label: 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 12 20 22 4 22 4 12"></polyline><rect x="2" y="7" width="20" height="5"></rect><line x1="12" y1="22" x2="12" y2="7"></line><path d="M12 7H7.5a2.5 2.5 0 0 1 0-5C11 2 12 7 12 7z"></path><path d="M12 7h4.5a2.5 2.5 0 0 0 0-5C13 2 12 7 12 7z"></path></svg>'
    },
    'cheque': {
      bg: 'bg-blue-500/10 border-blue-500/20 text-blue-500',
      label: 'bg-blue-500/10 text-blue-500 border-blue-500/20',
      icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><rect x="2" y="5" width="20" height="14" rx="2"></rect><line x1="2" y1="10" x2="22" y2="10"></line></svg>'
    }
  }
  return styles[kind] || { bg: 'bg-slate-800 text-slate-400', label: 'bg-slate-800 text-slate-400', icon: '' }
}

const printLedger = () => {
  window.print()
}

watch(() => props.show, (newVal) => {
  if (newVal) fetchLedger()
})

onMounted(() => {
  if (props.show) fetchLedger()
})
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
  .fixed { position: static; display: block; height: auto; }
  .absolute { display: none; }
  .bg-[#0f172a] { background: white !important; color: black !important; }
  .text-white { color: black !important; }
  .border-slate-800\/50 { border-color: #eee !important; }
  button, .filters-row, .modal-header-btns { display: none !important; }
}
</style>


