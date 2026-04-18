<template>
  <div class="p-8 space-y-8 animate-in fade-in slide-in-from-top-4 duration-700" :dir="dir">
    <!-- Header Section -->
    <div class="flex flex-col md:flex-row md:items-center justify-between gap-6">
      <div>
        <div class="flex items-center gap-4 mb-2">
           <div class="w-12 h-12 rounded-2xl bg-blue-500/10 flex items-center justify-center text-blue-500 border border-blue-500/20 shadow-lg shadow-blue-500/5">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><rect x="3" y="4" width="18" height="16" rx="2"></rect><line x1="3" y1="10" x2="21" y2="10"></line></svg>
           </div>
           <h1 class="text-3xl font-black text-page-title">سجل المدفوعات</h1>
        </div>
        <p class="text-page-sub font-bold">متابعة كافة الشيكات الصادرة وحالات تحصيلها في البنوك</p>
      </div>
      
      <div class="flex items-center gap-4">
        <div class="relative group">
          <input 
            v-model="searchQuery" 
            type="text" 
            placeholder="بحث بالكود، المورد أو البنك..." 
            class="w-80 px-12 py-4 bg-white border border-slate-200 rounded-2xl text-slate-900 focus:border-blue-500 outline-none transition-all font-bold placeholder:text-slate-500 shadow-inner dark:bg-slate-900/50 dark:border-slate-800 dark:text-white dark:placeholder:text-slate-600"
          >
          <svg xmlns="http://www.w3.org/2000/svg" class="absolute right-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-500 transition-colors group-hover:text-blue-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
        </div>
        
        <router-link v-if="canManage" to="/cheques/new">
          <BaseButton variant="primary">
            <template #icon>
              <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
            </template>
            إصدار شيك جديد
          </BaseButton>
        </router-link>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      :message="isPlatformAdmin
        ? 'حساب مدير المنصة لا يعدّل بيانات الشركات من هنا. سجّل الدخول بحساب شركة لإدارة الشيكات.'
        : 'وضع القراءة فقط: يمكنك متابعة السجلات والطباعة، لكن إنشاء أو تعديل العمليات يتطلب صلاحية أعلى.'"
    />

    <!-- Filters Strip -->
    <div class="flex gap-3 bg-slate-100 dark:bg-slate-900/20 p-2 rounded-[2rem] border border-slate-200 dark:border-slate-800/50 w-fit">
       <button 
         v-for="status in statusFilters" 
         :key="status.id"
         @click="activeStatusFilter = status.id"
         :class="['px-6 py-2.5 rounded-[1.5rem] text-[10px] font-black uppercase tracking-widest transition-all', activeStatusFilter === status.id ? 'bg-blue-500 text-white shadow-lg shadow-blue-500/20' : 'text-slate-600 hover:text-slate-900 dark:text-slate-500 dark:hover:text-white']"
       >
         {{ status.label }}
       </button>
    </div>

    <!-- Cheques Grid/List -->
    <div class="surface-panel-strong backdrop-blur-xl rounded-[3rem] overflow-hidden shadow-2xl relative min-h-[400px]">
      <div v-if="loading" class="absolute inset-0 bg-slate-950/20 backdrop-blur-sm z-50 flex flex-col items-center justify-center">
        <div class="w-16 h-16 border-4 border-blue-500/10 border-t-blue-500 rounded-full animate-spin mb-4"></div>
        <p class="text-[10px] font-black text-blue-500 uppercase tracking-widest animate-pulse">جاري جلب السجلات...</p>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-right border-collapse">
          <thead>
            <tr class="bg-slate-100 text-slate-600 dark:bg-[#0f172a] dark:text-slate-500 text-[10px] font-black uppercase tracking-widest border-b border-slate-200 dark:border-slate-800">
              <th class="px-10 py-6">رقم الشيك</th>
              <th class="px-10 py-6">المورد المسحوب له</th>
              <th class="px-10 py-6">البنك</th>
              <th class="px-10 py-6 text-center">المبلغ</th>
              <th class="px-10 py-6 text-center">تاريخ الاستحقاق</th>
              <th class="px-10 py-6 text-center">الحالة</th>
              <th class="px-10 py-6 text-left">خيارات</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-200 dark:divide-slate-800/30">
            <tr v-for="cheque in filteredCheques" :key="cheque.id" class="hover:bg-blue-500/[0.03] transition-colors group">
              <td class="px-10 py-6 font-black text-slate-900 dark:text-white text-sm tracking-widest">
                <span class="text-blue-500 font-mono">#</span>{{ cheque.cheque_number }}
              </td>
              <td class="px-10 py-6">
                <div class="flex items-center gap-4">
                  <div class="w-10 h-10 rounded-xl bg-slate-800 flex items-center justify-center text-slate-400 group-hover:bg-blue-500/20 group-hover:text-blue-400 transition-all font-black text-xs">
                    {{ getSupplierName(cheque.supplier_id).charAt(0) }}
                  </div>
                  <div>
                    <p class="font-black text-slate-900 dark:text-white tracking-tight">{{ getSupplierName(cheque.supplier_id) }}</p>
                    <p class="text-[10px] font-bold text-slate-500 uppercase tracking-tighter">كود المورد: {{ cheque.supplier_id }}</p>
                  </div>
                </div>
              </td>
              <td class="px-10 py-6">
                <div class="flex items-center gap-3">
                   <div class="w-2 h-2 rounded-full bg-slate-700"></div>
                   <p class="text-sm font-bold text-slate-700 dark:text-slate-300 leading-none">{{ getBankName(cheque.bank_id) }}</p>
                </div>
              </td>
              <td class="px-10 py-6 text-center">
                <span class="text-base font-black text-slate-900 dark:text-white tracking-tight">{{ formatNumber(cheque.amount) }}</span>
                <span class="text-[10px] font-bold text-slate-600 mr-2">ج.م</span>
              </td>
              <td class="px-10 py-6 text-center">
                <span class="text-xs font-mono text-slate-500 font-bold">{{ cheque.issue_date }}</span>
              </td>
              <td class="px-10 py-6 text-center">
                <span :class="getStatusClass(cheque.status)" class="px-5 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest border border-current shadow-sm">
                  {{ getStatusLabel(cheque.status) }}
                </span>
                <div
                  v-if="needsRecipientDetails(cheque)"
                  class="mt-2 space-y-0.5 text-[10px] font-bold text-slate-500 dark:text-slate-400"
                >
                  <p>المستلم: {{ cheque.recipient_name || '—' }}</p>
                  <p>التاريخ: {{ cheque.status_date || '—' }}</p>
                </div>
              </td>
              <td class="px-10 py-6 text-left">
                <div class="flex items-center justify-end gap-3 opacity-0 group-hover:opacity-100 transition-all transform translate-x-4 group-hover:translate-x-0">
                  <button @click="printCheque(cheque)" class="w-10 h-10 flex items-center justify-center rounded-xl bg-slate-800 text-slate-400 hover:bg-emerald-500/20 hover:text-emerald-500 transition-all border border-slate-700/50" title="طباعة">
                    <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 6 2 18 2 18 9"></polyline><path d="M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"></path><rect x="6" y="14" width="12" height="8"></rect></svg>
                  </button>
                  <button
                    v-if="canManage"
                    @click="openStatusModal(cheque)"
                    class="w-10 h-10 flex items-center justify-center rounded-xl bg-slate-800 text-slate-400 hover:bg-blue-500/20 hover:text-blue-500 transition-all border border-slate-700/50"
                    title="تحديث الحالة"
                  >
                    <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Empty State -->
      <div v-if="!loading && filteredCheques.length === 0" class="py-32 text-center">
        <div class="w-24 h-24 bg-slate-900 border border-slate-800 rounded-[2.5rem] flex items-center justify-center mx-auto mb-8 shadow-inner animate-in fade-in zoom-in duration-700">
           <svg xmlns="http://www.w3.org/2000/svg" class="w-12 h-12 text-slate-700" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
        </div>
        <h3 class="text-xl font-black text-slate-400 mb-2 uppercase tracking-widest">لا توجد شيكات مطابقة</h3>
        <p class="text-slate-600 font-bold">حاول تغيير معايير البحث أو الفلترة</p>
      </div>
    </div>

    <BaseModal :show="showStatusModal" title="تحديث حالة الشيك" @close="closeStatusModal">
      <div v-if="selectedCheque" class="space-y-6">
        <p class="text-sm font-bold text-slate-600 dark:text-slate-400">
          شيك رقم <span class="font-black text-slate-900 dark:text-white">#{{ selectedCheque.cheque_number }}</span>
        </p>

        <div class="space-y-2">
          <label class="text-[10px] font-black text-slate-500 uppercase tracking-widest">الحالة</label>
          <select
            v-model="statusForm.status"
            class="w-full px-4 py-3 rounded-xl bg-white border border-slate-200 text-slate-900 font-bold outline-none focus:border-blue-500 dark:bg-slate-950 dark:border-slate-800 dark:text-white"
          >
            <option value="Issued">صادر</option>
            <option value="Printed">مطبوع</option>
            <option value="Cleared">محصل</option>
            <option value="Returned">مرتجع</option>
            <option value="Cancelled">ملغى</option>
            <option value="Draft">مسودة</option>
          </select>
        </div>

        <div v-if="requiresRecipientDetails" class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <BaseInput v-model="statusForm.recipient_name" label="اسم مستلم الشيك" placeholder="الاسم" />
          <BaseInput v-model="statusForm.status_date" label="تاريخ الاستلام/الإجراء" type="date" />
        </div>

        <div class="flex justify-end gap-3 pt-2">
          <button
            type="button"
            class="px-5 py-3 rounded-xl bg-slate-100 border border-slate-200 text-slate-700 font-black text-xs dark:bg-slate-900 dark:border-slate-800 dark:text-slate-300"
            @click="closeStatusModal"
          >
            إلغاء
          </button>
          <BaseButton variant="primary" :disabled="savingStatus" @click="saveStatusUpdate">
            حفظ الحالة
          </BaseButton>
        </div>
      </div>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useCompanyCanManage } from '@/composables/useCompanyCanManage'
import { useLocaleDir } from '@/composables/useLocaleDir'

const { dir } = useLocaleDir()
const loading = ref(false)
const cheques = ref([])
const banks = ref([])
const suppliers = ref([])
const searchQuery = ref('')
const activeStatusFilter = ref('all')
const showStatusModal = ref(false)
const savingStatus = ref(false)
const selectedCheque = ref(null)
const statusForm = ref({
  status: 'Issued',
  recipient_name: '',
  status_date: '',
})
const { canManage, isPlatformAdmin } = useCompanyCanManage()
const requiresRecipientDetails = computed(() => ['Cleared', 'Returned'].includes(statusForm.value.status))

const statusFilters = [
  { id: 'all', label: 'الكل' },
  { id: 'Issued', label: 'صادر' },
  { id: 'Printed', label: 'مطبوع' },
  { id: 'Cleared', label: 'محصل' },
  { id: 'Returned', label: 'مرتجع' }
]

const fetchInitialData = async () => {
  loading.value = true
  try {
    const [chequesRes, banksRes, suppliersRes] = await Promise.all([
      api.get('/cheques'),
      api.get('/banks'),
      api.get('/suppliers')
    ])
    cheques.value = chequesRes.data
    banks.value = banksRes.data
    suppliers.value = suppliersRes.data
  } catch (err) {
    console.error('Fetch error:', err)
  } finally {
    loading.value = false
  }
}

const filteredCheques = computed(() => {
  return cheques.value.filter(c => {
    const supplier = getSupplierName(c.supplier_id).toLowerCase()
    const bank = getBankName(c.bank_id).toLowerCase()
    const code = c.cheque_number?.toString() || ''
    const matchesSearch = supplier.includes(searchQuery.value.toLowerCase()) || 
                          bank.includes(searchQuery.value.toLowerCase()) ||
                          code.includes(searchQuery.value)
    
    const matchesStatus = activeStatusFilter.value === 'all' || c.status === activeStatusFilter.value
    return matchesSearch && matchesStatus
  })
})

const getSupplierName = (id) => suppliers.value.find(s => s.id === id)?.name || 'غير معروف'
const getBankName = (id) => banks.value.find(b => b.id === id)?.name || 'غير معروف'

const formatNumber = (val) => new Intl.NumberFormat('ar-EG', { minimumFractionDigits: 2 }).format(val)

const getStatusLabel = (status) => {
  const labels = { 'Issued': 'صادر', 'Printed': 'مطبوع', 'Cleared': 'محصل', 'Cancelled': 'ملغى', 'Returned': 'مرتجع' }
  return labels[status] || status
}

const getStatusClass = (status) => {
  const classes = { 
    'Issued': 'text-blue-500 border-blue-500/20 bg-blue-500/5', 
    'Printed': 'text-emerald-500 border-emerald-500/20 bg-emerald-500/5', 
    'Cleared': 'text-purple-500 border-purple-500/20 bg-purple-500/5', 
    'Cancelled': 'text-rose-500 border-rose-500/20 bg-rose-500/5', 
    'Returned': 'text-amber-500 border-amber-500/20 bg-amber-500/5' 
  }
  return classes[status] || 'text-slate-500 border-slate-700 bg-slate-800'
}

const needsRecipientDetails = (cheque) => ['Cleared', 'Returned'].includes(cheque?.status)

const openStatusModal = (cheque) => {
  selectedCheque.value = cheque
  statusForm.value = {
    status: cheque.status || 'Issued',
    recipient_name: cheque.recipient_name || '',
    status_date: cheque.status_date || '',
  }
  if (!statusForm.value.status_date && ['Cleared', 'Returned'].includes(statusForm.value.status)) {
    statusForm.value.status_date = new Date().toISOString().slice(0, 10)
  }
  showStatusModal.value = true
}

const closeStatusModal = () => {
  showStatusModal.value = false
  selectedCheque.value = null
}

const saveStatusUpdate = async () => {
  if (!selectedCheque.value) return
  if (requiresRecipientDetails.value && !statusForm.value.status_date) {
    alert('يرجى إدخال تاريخ الاستلام/الإجراء')
    return
  }
  savingStatus.value = true
  try {
    await api.patch(`/cheques/${selectedCheque.value.id}/status`, null, {
      params: {
        status: statusForm.value.status,
        recipient_name: requiresRecipientDetails.value ? statusForm.value.recipient_name || undefined : undefined,
        status_date: requiresRecipientDetails.value ? statusForm.value.status_date || undefined : undefined,
      },
    })
    await fetchInitialData()
    closeStatusModal()
  } catch (err) {
    alert(err.response?.data?.detail || 'فشل تحديث حالة الشيك')
  } finally {
    savingStatus.value = false
  }
}

const printCheque = (cheque) => {
  // Logic for printing remains similar to previous version
  const bank = banks.value.find(b => b.id === cheque.bank_id)
  const template = bank?.templates?.[0]
  if (!template) return alert('برجاء إعداد نموذج معايرة لهذا البنك أولاً')

  const win = window.open('', '_blank')
  const fields = template.fields
  const data = {
    date: cheque.issue_date,
    payee: getSupplierName(cheque.supplier_id),
    amount_words: cheque.amount_text_ar,
    amount_figures: formatNumber(cheque.amount),
    bank_name: bank.name
  }

  let html = `<html><head><title>طباعة شيك</title><style>
    body { margin: 0; padding: 0; direction: rtl; font-family: Arial; }
    .stage { position: relative; width: 210mm; height: 95mm; overflow: hidden; }
    .field { position: absolute; font-weight: bold; }
  </style></head><body onload="window.print()">`
  
  html += `<div class="stage">`
  for (const key in fields) {
    if (fields[key].enabled) {
      const f = fields[key]
      html += `<div class="field" style="top:${f.top}px; left:${f.left}px; width:${f.width}px; height:${f.height}px; font-size:${f.fontSize}px;">${data[key] || ''}</div>`
    }
  }
  html += `</div></body></html>`
  win.document.write(html)
  win.document.close()
}

onMounted(fetchInitialData)
</script>

<style scoped>
.shadow-inner { box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.3); }
</style>

