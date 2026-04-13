<template>
  <div class="p-8 lg:p-12 space-y-12 animate-in fade-in slide-in-from-top-4 duration-1000" dir="rtl">
    <!-- Professional Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-10 border-b border-white/5 pb-12">
      <div class="space-y-4">
        <div class="flex items-center gap-6">
          <div class="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2rem] flex items-center justify-center text-white shadow-2xl shadow-blue-500/30">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>
          </div>
          <div>
            <h1 class="text-5xl font-black text-white tracking-tight">إدارة الموردين</h1>
            <p class="text-blue-500/70 font-black text-sm tracking-[0.3em] mt-3 uppercase">Master Vendor Data & Ledgers</p>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-4">
         <div class="bg-slate-900 border border-white/5 p-1.5 rounded-2xl flex items-center gap-2">
            <button class="px-8 py-3 rounded-xl text-[10px] font-black bg-blue-600 text-white shadow-xl shadow-blue-600/20 uppercase tracking-widest">Active List</button>
            <button v-if="canManage" @click="showAddModal = true" class="px-8 py-3 rounded-xl text-[10px] font-black text-slate-500 hover:text-white transition-all uppercase tracking-widest">Add Vendor</button>
         </div>
         <BaseButton v-if="canManage" @click="showAddModal = true" class="!py-4.5 !px-10 !rounded-3xl shadow-2xl shadow-blue-600/10">
            إنشاء ملف مورد
         </BaseButton>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      message="وضع القراءة فقط: يمكنك متابعة الموردين وكشف الحساب، لكن إنشاء أو تعديل بيانات الموردين يتطلب صلاحية أعلى."
    />

    <!-- Live Financial Insights -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
       <BaseCard v-for="stat in supplierStats" :key="stat.label" class="!p-8 group hover:border-blue-500/20 transition-all">
          <div class="flex items-center gap-6">
             <div :class="['w-16 h-16 rounded-2xl flex items-center justify-center flex-shrink-0 transition-all group-hover:rotate-6 shadow-inner', stat.bg]">
                <svg v-html="stat.icon" class="w-7 h-7" :class="stat.color" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
             </div>
             <div>
                <p class="text-[9px] font-black text-slate-500 uppercase tracking-[0.2em]">{{ stat.label }}</p>
                <p class="text-3xl font-black text-white mt-1">{{ stat.value }} <span class="text-[10px] text-slate-600 font-bold ml-1">EGP</span></p>
             </div>
          </div>
       </BaseCard>
    </div>

    <!-- Toolbar & Global Search -->
    <BaseCard class="!p-4 bg-slate-900/10 border-white/5">
       <div class="flex flex-col md:flex-row items-center gap-6">
          <div class="relative flex-1 group w-full">
             <svg xmlns="http://www.w3.org/2000/svg" class="absolute right-6 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 group-focus-within:text-blue-500 transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
             <input v-model="searchQuery" type="text" placeholder="ما هو المورد الذي تبحث عنه؟ (الأسم، الهاتف، الرقم الضريبي...)" class="w-full bg-slate-950/50 border border-white/5 rounded-2xl pr-14 pl-6 py-5 text-sm font-bold text-white outline-none focus:border-blue-500/50 transition-all shadow-inner placeholder:text-slate-700">
          </div>
          <div class="flex items-center gap-4 w-full md:w-auto">
             <div class="relative">
                <select class="bg-slate-950 border border-white/5 rounded-2xl pl-12 pr-6 py-5 text-[10px] font-black text-slate-400 uppercase tracking-widest outline-none focus:border-blue-500/50 appearance-none cursor-pointer hover:text-white transition-colors">
                   <option>Filter by Status</option>
                   <option>Debit Balances</option>
                   <option>Credit Balances</option>
                </select>
                <svg xmlns="http://www.w3.org/2000/svg" class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"></polyline></svg>
             </div>
             <BaseButton variant="secondary" class="!w-14 !h-14 !p-0 !rounded-2xl flex items-center justify-center">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
             </BaseButton>
          </div>
       </div>
    </BaseCard>

    <!-- Professional Ledger Table -->
    <BaseCard :padding="false" class="border-white/10 shadow-[0_50px_100px_rgba(0,0,0,0.5)]">
      <div class="overflow-x-auto custom-scrollbar">
        <table class="w-full border-collapse">
          <thead>
            <tr class="bg-slate-950/80 border-b border-white/5">
              <th class="p-8 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em] w-16">Ref</th>
              <th class="p-8 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Supplier Entity</th>
              <th class="p-8 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Total Invoiced</th>
              <th class="p-8 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Total Remitted</th>
              <th class="p-8 text-right text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Net Balance</th>
              <th class="p-8 text-center text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">Management</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-white/5">
            <tr v-for="(s, idx) in filteredSuppliers" :key="s.id" class="group hover:bg-blue-600/[0.03] transition-colors duration-300">
              <td class="p-8 text-xs font-black text-slate-600 group-hover:text-blue-500 transition-colors">#{{ (idx + 1).toString().padStart(2, '0') }}</td>
              <td class="p-8">
                <div class="flex items-center gap-5">
                  <div class="w-14 h-14 rounded-2xl bg-slate-950 border border-white/5 flex items-center justify-center text-slate-400 font-black text-xl group-hover:border-blue-500/30 group-hover:text-blue-500 transition-all shadow-inner uppercase">
                     {{ s.name.charAt(0) }}
                  </div>
                  <div class="space-y-1">
                    <p class="text-base font-black text-white group-hover:translate-x-1 transition-transform inline-block">{{ s.name }}</p>
                    <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest">TAX-ID: <span class="text-slate-400">{{ s.tax_number || 'PENDING' }}</span></p>
                  </div>
                </div>
              </td>
              <td class="p-8 text-sm font-black text-white">{{ formatNumber(s.total_invoices || 0) }}</td>
              <td class="p-8 text-sm font-black text-emerald-500">{{ formatNumber(s.total_paid || 0) }}</td>
              <td class="p-8">
                 <div :class="['inline-flex px-5 py-2.5 rounded-xl text-[10px] font-black border uppercase tracking-widest', s.balance < 0 ? 'bg-rose-500/5 text-rose-500 border-rose-500/10' : 'bg-emerald-500/5 text-emerald-500 border-emerald-500/10']">
                    {{ formatNumber(s.balance) }} 
                    <span class="mr-2 opacity-50">{{ s.balance < 0 ? 'Credit' : 'Debit' }}</span>
                 </div>
              </td>
              <td class="p-8">
                 <div class="flex items-center justify-center gap-3">
                    <BaseButton variant="secondary" @click="viewLedger(s)" class="!px-6 !py-3 !rounded-xl !text-[9px]">Full Ledger</BaseButton>
                    <button class="w-11 h-11 bg-slate-950 border border-white/5 rounded-xl flex items-center justify-center text-slate-500 hover:text-white transition-all shadow-inner">
                       <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a2.4 2.4 0 0 0 0-3"></path></svg>
                    </button>
                 </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </BaseCard>

    <!-- New UI System: Add Supplier Modal -->
    <BaseModal v-if="canManage" :show="showAddModal" title="إنشاء ملف مورد جديد" @close="showAddModal = false">
       <div class="space-y-10">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="newSupplier.name" label="اسم المؤسسة / المورد الكامل" placeholder="شركة السلام للتجارة" />
             <BaseInput v-model="newSupplier.tax_number" label="الرقم الضريبي (TIN)" placeholder="123-456-789" class="text-center tracking-widest" />
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="newSupplier.phone" label="رقم التواصل الرسمي" placeholder="+20 100 000 0000" />
             <BaseInput v-model.number="newSupplier.opening_balance" type="number" label="الرصيد الافتتاحي (Opening Balance)" placeholder="0.00" class="text-center font-black" />
          </div>

          <div class="flex flex-col gap-4 pt-8 border-t border-white/5">
             <BaseButton :disabled="saving" @click="saveSupplier" class="w-full !py-6 !rounded-[2.5rem] shadow-2xl shadow-blue-600/20 uppercase tracking-[0.2em] font-black">
                <template #icon>
                   <svg v-if="saving" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
                   <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="8.5" cy="7" r="4"></circle></svg>
                </template>
                اعتماد وتسجيل المورد
             </BaseButton>
             <button @click="showAddModal = false" class="py-5 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-white transition-all">Cancel Operation</button>
          </div>
       </div>
    </BaseModal>

    <!-- Supplier Ledger Modal -->
    <SupplierLedger :show="showLedger" :supplier-id="selectedSupplierId" @close="showLedger = false" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import SupplierLedger from '@/components/suppliers/SupplierLedger.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useAuthStore } from '@/store/auth'

const loading = ref(false)
const saving = ref(false)
const searchQuery = ref('')
const showAddModal = ref(false)
const showLedger = ref(false)
const selectedSupplierId = ref(null)
const authStore = useAuthStore()
const canManage = computed(() => ['admin', 'manager'].includes((authStore.user?.role || '').toLowerCase()))

const suppliers = ref([])
const newSupplier = ref({
  name: '',
  tax_number: '',
  email: '',
  phone: '',
  opening_balance: 0
})

const supplierStats = computed(() => {
   const totalDebit = suppliers.value.reduce((acc, s) => acc + (s.balance > 0 ? s.balance : 0), 0)
   const totalCredit = suppliers.value.reduce((acc, s) => acc + (s.balance < 0 ? Math.abs(s.balance) : 0), 0)
   return [
      { label: 'Total Payable', value: formatNumber(totalDebit), color: 'text-blue-500', bg: 'bg-blue-500/10', icon: '<path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path>' },
      { label: 'Total Credit', value: formatNumber(totalCredit), color: 'text-rose-500', bg: 'bg-rose-500/10', icon: '<polyline points="23 18 13.5 8.5 8.5 13.5 1 6"></polyline><polyline points="17 18 23 18 23 12"></polyline>' },
      { label: 'Vendor Activity', value: '94%', color: 'text-emerald-500', bg: 'bg-emerald-500/10', icon: '<circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>' },
      { label: 'Avg. Payment', value: '18 Days', color: 'text-purple-500', bg: 'bg-purple-500/10', icon: '<rect x="3" y="4" width="18" height="16" rx="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line>' }
   ]
})

const filteredSuppliers = computed(() => {
  if (!searchQuery.value) return suppliers.value
  const q = searchQuery.value.toLowerCase()
  return suppliers.value.filter(s => {
    return (s.name || '').toLowerCase().includes(q) || 
           (s.tax_number || '').includes(q) ||
           (s.phone || '').includes(q)
  })
})

const fetchSuppliers = async () => {
  loading.value = true
  try {
    const response = await api.get('/suppliers')
    suppliers.value = response.data
  } catch (error) {
    console.error('Failed to fetch suppliers:', error)
  } finally {
    loading.value = false
  }
}

const saveSupplier = async () => {
  if (!newSupplier.value.name) return alert('برجاء إدخال اسم المورد')
  saving.value = true
  try {
    await api.post('/suppliers', null, { params: newSupplier.value })
    showAddModal.value = false
    newSupplier.value = { name: '', tax_number: '', email: '', phone: '', opening_balance: 0 }
    await fetchSuppliers()
  } catch (error) {
    alert(error.response?.data?.detail || 'فشل حفظ المورد')
  } finally {
    saving.value = false
  }
}

const viewLedger = (supplier) => {
  selectedSupplierId.value = supplier.id
  showLedger.value = true
}

const formatNumber = (val) => {
  return new Intl.NumberFormat('en-US', { minimumFractionDigits: 0 }).format(Math.abs(val))
}

onMounted(fetchSuppliers)
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  height: 6px;
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.05);
  border-radius: 10px;
}
</style>
