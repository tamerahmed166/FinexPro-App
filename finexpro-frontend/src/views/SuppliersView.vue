<template>
  <div class="p-8 lg:p-12 animate-in fade-in slide-in-from-top-4 duration-1000" :dir="dir">
    <!-- Header + Toolbar مدمجين لتقليل المساحة الرأسية -->
    <div class="space-y-6 border-b border-slate-200 dark:border-white/5 pb-8">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-8">
        <div class="space-y-4">
          <div class="flex items-center gap-6">
            <div class="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2rem] flex items-center justify-center text-white shadow-2xl shadow-blue-500/30">
               <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><path d="M23 21v-2a4 4 0 0 0-3-3.87"></path><path d="M16 3.13a4 4 0 0 1 0 7.75"></path></svg>
            </div>
            <div>
              <h1 class="text-4xl sm:text-5xl font-black text-page-title tracking-tight">إدارة الموردين</h1>
              <p class="text-blue-600/90 dark:text-blue-500/70 font-black text-sm tracking-[0.2em] sm:tracking-[0.3em] mt-2 uppercase">Master Vendor Data & Ledgers</p>
            </div>
          </div>
        </div>

        <div id="suppliers-actions" class="flex items-center gap-3 flex-wrap justify-end">
           <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900 dark:border-white/5 p-1.5 rounded-2xl flex items-center gap-2">
              <button
                v-if="canManage"
                type="button"
                @click="openInvoiceModal"
                class="px-5 sm:px-7 py-3 rounded-xl text-[10px] font-black bg-blue-600 text-white shadow-xl shadow-blue-600/20 uppercase tracking-widest"
              >
                إضافة فاتورة
              </button>
              <button
                v-if="canManage"
                type="button"
                @click="openPaymentModal"
                class="px-5 sm:px-7 py-3 rounded-xl text-[10px] font-black text-slate-600 hover:text-slate-900 hover:bg-white dark:text-slate-400 dark:hover:text-white dark:hover:bg-white/5 transition-all uppercase tracking-widest"
              >
                إضافة طريقة سداد
              </button>
           </div>
           <BaseButton v-if="canManage" @click="openCreateSupplier" class="!py-4 !px-8 !rounded-3xl shadow-2xl shadow-blue-600/10">
              إنشاء ملف مورد
           </BaseButton>
        </div>
      </div>

      <div class="flex flex-col md:flex-row items-center gap-4">
        <div class="relative flex-1 group w-full">
          <svg xmlns="http://www.w3.org/2000/svg" class="absolute right-6 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 group-focus-within:text-blue-500 transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
          <input v-model="searchQuery" type="text" placeholder="ما هو المورد الذي تبحث عنه؟ (الأسم، الهاتف، الرقم الضريبي...)" class="w-full bg-white border border-slate-200 rounded-2xl pr-14 pl-6 py-4 text-sm font-bold text-slate-900 outline-none focus:border-blue-500/50 transition-all shadow-inner placeholder:text-slate-500 dark:bg-slate-950/50 dark:border-white/5 dark:text-white dark:placeholder:text-slate-700">
        </div>
        <div class="flex items-center gap-3 w-full md:w-auto">
          <div class="relative">
            <select class="bg-white border border-slate-200 rounded-2xl pl-12 pr-6 py-4 text-[10px] font-black text-slate-600 uppercase tracking-widest outline-none focus:border-blue-500/50 appearance-none cursor-pointer hover:text-slate-900 transition-colors dark:bg-slate-950 dark:border-white/5 dark:text-slate-400 dark:hover:text-white">
              <option>Filter by Status</option>
              <option>Debit Balances</option>
              <option>Credit Balances</option>
            </select>
            <svg xmlns="http://www.w3.org/2000/svg" class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"></polyline></svg>
          </div>
          <BaseButton variant="secondary" class="!w-12 !h-12 !p-0 !rounded-2xl flex items-center justify-center">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
          </BaseButton>
        </div>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      :message="isPlatformAdmin
        ? 'حساب مدير المنصة لا يعدّل بيانات الشركات من هنا. سجّل الدخول بحساب شركة (مدير نظام أو مدير) لإدارة الموردين.'
        : 'وضع القراءة فقط: يمكنك متابعة الموردين وكشف الحساب، لكن إنشاء أو تعديل بيانات الموردين يتطلب صلاحية أعلى.'"
    />

    <!-- يسار: كشف الحساب التفصيلي — يمين: قائمة الموردين (سكرول عمودي) — الشبكة LTR لثبات مواقع اليسار/اليمين -->
    <div class="mt-10 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-stretch min-h-[560px] [direction:ltr]">
      <section :dir="dir" class="order-2 lg:order-none lg:col-span-8 xl:col-span-9 flex flex-col min-h-0">
        <div class="flex flex-col gap-4 flex-1 min-h-0">
          <div
            v-if="selectedSupplier"
            class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-200 dark:border-white/5 shrink-0"
          >
            <div class="min-w-0">
              <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">المورد المحدد</p>
              <p class="text-xl sm:text-2xl font-black text-slate-900 dark:text-white truncate">{{ selectedSupplier.name }}</p>
              <p class="text-xs font-bold text-slate-500 mt-1">
                <span class="text-slate-600 dark:text-slate-400">ضريبي:</span> {{ selectedSupplier.tax_number || '—' }}
                <span class="mx-2 text-slate-300">•</span>
                <span class="text-slate-600 dark:text-slate-400">رصيد:</span>
                <span :class="selectedSupplier.balance < 0 ? 'text-rose-500' : 'text-emerald-600'">{{ formatNumber(selectedSupplier.balance) }}</span>
              </p>
            </div>
            <div v-if="canManage" class="flex flex-wrap items-center gap-2 shrink-0">
              <BaseButton variant="secondary" class="!px-6 !py-3 !rounded-xl !text-xs" @click="openEditSupplier(selectedSupplier)">
                تعديل
              </BaseButton>
              <button
                type="button"
                class="px-6 py-3 rounded-xl text-xs font-black bg-rose-500/10 text-rose-600 border border-rose-500/20 hover:bg-rose-500/20 transition-all"
                @click="removeSupplier(selectedSupplier)"
              >
                حذف
              </button>
            </div>
          </div>

          <SupplierLedger
            v-if="selectedSupplierId"
            :key="selectedSupplierId"
            variant="inline"
            comfortable
            :supplier-id="selectedSupplierId"
          />
          <div
            v-else
            class="flex-1 flex flex-col items-center justify-center rounded-[2rem] border border-dashed border-slate-200 dark:border-white/10 bg-slate-50/50 dark:bg-slate-900/20 min-h-[320px] p-10 text-center"
          >
            <p class="text-lg font-black text-slate-600 dark:text-slate-400">اختر مورداً من القائمة لعرض دفتر الأستاذ الكامل</p>
            <p v-if="!filteredSuppliers.length && !loading" class="text-sm font-bold text-slate-500 mt-3">لا توجد نتائج مطابقة للبحث أو لا يوجد موردون بعد.</p>
          </div>
        </div>
      </section>

      <aside :dir="dir" class="order-1 lg:order-none lg:col-span-4 xl:col-span-3 flex flex-col min-h-0 lg:max-h-[min(88vh,calc(100vh-10rem))] lg:sticky lg:top-6">
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] px-2 mb-3 shrink-0">قائمة الموردين</p>
        <BaseCard class="!p-0 flex-1 flex flex-col min-h-0 overflow-hidden border-slate-200/90 dark:border-white/10 shadow-lg">
          <div v-if="loading" class="p-10 text-center text-sm font-bold text-slate-500">جاري التحميل...</div>
          <div v-else class="flex-1 overflow-y-auto custom-scrollbar min-h-0">
            <button
              v-for="s in filteredSuppliers"
              :key="s.id"
              type="button"
              class="w-full text-right px-4 py-4 border-b border-slate-100 dark:border-white/5 transition-all flex items-start gap-3 hover:bg-blue-500/[0.06] dark:hover:bg-blue-600/[0.03]"
              :class="selectedSupplierId === s.id ? 'bg-blue-100/80 dark:bg-blue-600/20 border-blue-200/50 dark:border-blue-500/30' : ''"
              @click="selectSupplier(s)"
            >
              <span class="w-11 h-11 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-600 font-black text-lg shrink-0 dark:bg-slate-950 dark:border-white/5 dark:text-slate-400">
                {{ (s.name || '?').charAt(0) }}
              </span>
              <span class="flex-1 min-w-0">
                <span class="block text-sm font-black text-slate-900 dark:text-white leading-snug">{{ s.name }}</span>
                <span class="block text-[10px] font-bold text-slate-500 mt-1 truncate">{{ s.tax_number || '—' }}</span>
                <span
                  :class="[
                    'inline-flex mt-2 px-2.5 py-1 rounded-lg text-[9px] font-black border uppercase tracking-wider',
                    s.balance < 0 ? 'bg-rose-500/5 text-rose-500 border-rose-500/10' : 'bg-emerald-500/5 text-emerald-600 border-emerald-500/10',
                  ]"
                >
                  {{ formatNumber(s.balance) }}
                </span>
              </span>
            </button>
            <p v-if="!filteredSuppliers.length" class="p-8 text-center text-sm font-bold text-slate-500">لا توجد نتائج مطابقة.</p>
          </div>
        </BaseCard>
      </aside>
    </div>

    <!-- New UI System: Add Supplier Modal -->
    <BaseModal v-if="canManage" :show="showAddModal" :title="editingSupplierId ? 'تعديل بيانات المورد' : 'إنشاء ملف مورد جديد'" @close="closeSupplierModal">
       <div class="space-y-10">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="newSupplier.name" label="اسم المؤسسة / المورد الكامل" placeholder="شركة السلام للتجارة" />
             <BaseInput v-model="newSupplier.tax_number" label="الرقم الضريبي (TIN)" placeholder="123-456-789" class="text-center tracking-widest" />
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="newSupplier.phone" label="رقم التواصل الرسمي" placeholder="+20 100 000 0000" />
             <BaseInput v-model.number="newSupplier.opening_balance" type="number" label="الرصيد الافتتاحي (Opening Balance)" placeholder="0.00" class="text-center font-black" />
          </div>

          <div class="flex flex-col gap-4 pt-8 border-t border-slate-200 dark:border-white/5">
             <BaseButton :disabled="saving" @click="saveSupplier" class="w-full !py-6 !rounded-[2.5rem] shadow-2xl shadow-blue-600/20 uppercase tracking-[0.2em] font-black">
                <template #icon>
                   <svg v-if="saving" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
                   <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="8.5" cy="7" r="4"></circle></svg>
                </template>
                {{ editingSupplierId ? 'حفظ التعديلات' : 'اعتماد وتسجيل المورد' }}
             </BaseButton>
             <button @click="closeSupplierModal" class="py-5 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-slate-900 dark:hover:text-white transition-all">Cancel Operation</button>
          </div>
       </div>
    </BaseModal>

    <!-- إضافة فاتورة للمورد -->
    <BaseModal v-if="canManage" :show="showInvoiceModal" title="إضافة فاتورة" @close="showInvoiceModal = false">
      <div class="space-y-8">
        <div>
          <label class="block text-[8px] font-black text-slate-500 uppercase tracking-widest mb-2 text-center w-full">المورد</label>
          <select
            v-model.number="invoiceForm.supplier_id"
            class="w-full bg-white border border-slate-200 rounded-2xl text-slate-900 font-bold px-6 py-4 outline-none dark:bg-slate-950 dark:border-slate-800 dark:text-white"
          >
            <option v-for="s in suppliers" :key="s.id" :value="s.id">{{ s.name }} — {{ s.tax_number || '—' }}</option>
          </select>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <BaseInput v-model="invoiceForm.invoice_number" label="رقم الفاتورة" placeholder="INV-2026-001" />
          <BaseInput v-model.number="invoiceForm.amount_due" type="number" label="المبلغ المستحق" placeholder="0" />
        </div>
        <div>
          <label class="block text-[8px] font-black text-slate-500 uppercase tracking-widest mb-2 text-center w-full">تاريخ الفاتورة (اختياري)</label>
          <input
            v-model="invoiceForm.invoice_date"
            type="date"
            class="w-full bg-white border border-slate-200 rounded-2xl px-6 py-4 text-sm font-bold text-slate-900 outline-none dark:bg-slate-950 dark:border-slate-800 dark:text-white"
          />
        </div>
        <BaseButton :disabled="savingInvoice" class="w-full !py-5 !rounded-2xl" @click="submitInvoice">
          <template #icon>
            <svg v-if="savingInvoice" class="w-5 h-5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
          </template>
          حفظ الفاتورة
        </BaseButton>
      </div>
    </BaseModal>

    <!-- سداد للمورد (كاش أو تحويل — بدون شيكات) -->
    <BaseModal v-if="canManage" :show="showPaymentModal" title="إضافة طريقة سداد" @close="showPaymentModal = false">
      <div class="space-y-8">
        <p class="text-xs font-bold text-slate-500 text-center">كاش أو تحويل بنكي فقط — لا يُستخدم هذا النموذج لسداد الشيكات.</p>
        <div>
          <label class="block text-[8px] font-black text-slate-500 uppercase tracking-widest mb-2 text-center w-full">المورد</label>
          <select
            v-model.number="paymentForm.supplier_id"
            class="w-full bg-white border border-slate-200 rounded-2xl text-slate-900 font-bold px-6 py-4 outline-none dark:bg-slate-950 dark:border-slate-800 dark:text-white"
          >
            <option v-for="s in suppliers" :key="s.id" :value="s.id">{{ s.name }}</option>
          </select>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <BaseInput v-model.number="paymentForm.amount" type="number" label="المبلغ" placeholder="0.00" />
          <div>
            <label class="block text-[8px] font-black text-slate-500 uppercase tracking-widest mb-2 text-center w-full">طريقة السداد</label>
            <select
              v-model="paymentForm.method"
              class="w-full bg-white border border-slate-200 rounded-2xl px-6 py-4 text-sm font-black text-slate-900 outline-none dark:bg-slate-950 dark:border-slate-800 dark:text-white"
            >
              <option value="cash">كاش</option>
              <option value="bank_transfer">تحويل بنكي</option>
            </select>
          </div>
        </div>
        <div>
          <label class="block text-[8px] font-black text-slate-500 uppercase tracking-widest mb-2 text-center w-full">تاريخ السداد (اختياري)</label>
          <input
            v-model="paymentForm.payment_date"
            type="date"
            class="w-full bg-white border border-slate-200 rounded-2xl px-6 py-4 text-sm font-bold text-slate-900 outline-none dark:bg-slate-950 dark:border-slate-800 dark:text-white"
          />
        </div>
        <BaseInput v-model="paymentForm.reference" label="مرجع التحويل (اختياري)" placeholder="رقم عملية / مرجع بنكي" />
        <BaseButton :disabled="savingPayment" class="w-full !py-5 !rounded-2xl" @click="submitPayment">
          <template #icon>
            <svg v-if="savingPayment" class="w-5 h-5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
          </template>
          تسجيل السداد
        </BaseButton>
      </div>
    </BaseModal>

  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import SupplierLedger from '@/components/suppliers/SupplierLedger.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { formatApiError } from '@/core/api/errors'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useCompanyCanManage } from '@/composables/useCompanyCanManage'

const { dir } = useLocaleDir()
const { canManage, isPlatformAdmin } = useCompanyCanManage()
const loading = ref(false)
const saving = ref(false)
const searchQuery = ref('')
const showAddModal = ref(false)
const editingSupplierId = ref(null)
const selectedSupplierId = ref(null)
const showInvoiceModal = ref(false)
const showPaymentModal = ref(false)
const savingInvoice = ref(false)
const savingPayment = ref(false)
const invoiceForm = ref({
  supplier_id: null,
  invoice_number: '',
  amount_due: '',
  invoice_date: ''
})
const paymentForm = ref({
  supplier_id: null,
  amount: '',
  method: 'cash',
  payment_date: '',
  reference: ''
})
const suppliers = ref([])
const newSupplier = ref({
  name: '',
  tax_number: '',
  email: '',
  phone: '',
  opening_balance: 0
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

const selectedSupplier = computed(() =>
  suppliers.value.find((s) => s.id === selectedSupplierId.value) || null,
)

const selectSupplier = (s) => {
  selectedSupplierId.value = s.id
}

const fetchSuppliers = async () => {
  loading.value = true
  try {
    const response = await api.get('/suppliers')
    suppliers.value = response.data
    const list = filteredSuppliers.value
    const stillSelected = list.some((s) => s.id === selectedSupplierId.value)
    if (!stillSelected) {
      selectedSupplierId.value = list.length ? list[0].id : null
    }
  } catch (error) {
    console.error('Failed to fetch suppliers:', error)
  } finally {
    loading.value = false
  }
}

const emptySupplierForm = () => ({
  name: '',
  tax_number: '',
  email: '',
  phone: '',
  opening_balance: 0
})

const closeSupplierModal = () => {
  showAddModal.value = false
  editingSupplierId.value = null
  newSupplier.value = emptySupplierForm()
}

const openCreateSupplier = () => {
  editingSupplierId.value = null
  newSupplier.value = emptySupplierForm()
  showAddModal.value = true
}

const openInvoiceModal = () => {
  if (!suppliers.value.length) {
    alert('لا يوجد موردون. أنشئ ملف مورد أولاً من «إنشاء ملف مورد».')
    return
  }
  invoiceForm.value = {
    supplier_id: suppliers.value[0].id,
    invoice_number: '',
    amount_due: '',
    invoice_date: ''
  }
  showInvoiceModal.value = true
}

const openPaymentModal = () => {
  if (!suppliers.value.length) {
    alert('لا يوجد موردون. أنشئ ملف مورد أولاً من «إنشاء ملف مورد».')
    return
  }
  paymentForm.value = {
    supplier_id: suppliers.value[0].id,
    amount: '',
    method: 'cash',
    payment_date: '',
    reference: ''
  }
  showPaymentModal.value = true
}

const submitInvoice = async () => {
  if (!invoiceForm.value.invoice_number?.trim()) {
    alert('أدخل رقم الفاتورة')
    return
  }
  const amt = Number(invoiceForm.value.amount_due)
  if (!amt || amt <= 0) {
    alert('أدخل مبلغاً مستحقاً صالحاً')
    return
  }
  savingInvoice.value = true
  try {
    const params = {
      invoice_number: invoiceForm.value.invoice_number.trim(),
      amount_due: amt
    }
    if (invoiceForm.value.invoice_date) params.invoice_date = invoiceForm.value.invoice_date
    await api.post(`/suppliers/${invoiceForm.value.supplier_id}/invoices`, null, { params })
    showInvoiceModal.value = false
    await fetchSuppliers()
  } catch (error) {
    alert(error.response?.data?.detail || 'فشل تسجيل الفاتورة')
  } finally {
    savingInvoice.value = false
  }
}

const submitPayment = async () => {
  const amt = Number(paymentForm.value.amount)
  if (!amt || amt <= 0) {
    alert('أدخل مبلغ سداد صالحاً')
    return
  }
  savingPayment.value = true
  try {
    const params = {
      amount: amt,
      method: paymentForm.value.method
    }
    if (paymentForm.value.payment_date) params.payment_date = paymentForm.value.payment_date
    if (paymentForm.value.reference?.trim()) params.reference = paymentForm.value.reference.trim()
    await api.post(`/suppliers/${paymentForm.value.supplier_id}/payments`, null, { params })
    showPaymentModal.value = false
    await fetchSuppliers()
  } catch (error) {
    alert(error.response?.data?.detail || 'فشل تسجيل السداد')
  } finally {
    savingPayment.value = false
  }
}

const openEditSupplier = (s) => {
  editingSupplierId.value = s.id
  newSupplier.value = {
    name: s.name || '',
    tax_number: s.tax_number || '',
    email: s.email || '',
    phone: s.phone || '',
    opening_balance: (s.opening_balance ?? s.balance ?? 0) || 0
  }
  showAddModal.value = true
}

const saveSupplier = async () => {
  if (!newSupplier.value.name) return alert('برجاء إدخال اسم المورد')
  if (!newSupplier.value.tax_number) return alert('برجاء إدخال الرقم الضريبي')
  saving.value = true
  try {
    const p = newSupplier.value
    const body = {
      name: String(p.name).trim(),
      tax_number: String(p.tax_number).trim(),
      email: p.email?.trim() || null,
      phone: p.phone?.trim() || null,
      bank_account: p.bank_account?.trim() || null,
      opening_balance: Number(p.opening_balance) || 0,
    }
    if (editingSupplierId.value) {
      await api.put(`/suppliers/${editingSupplierId.value}`, body)
    } else {
      await api.post('/suppliers', body)
    }
    closeSupplierModal()
    await fetchSuppliers()
  } catch (error) {
    alert(formatApiError(error))
  } finally {
    saving.value = false
  }
}

const removeSupplier = async (s) => {
  if (!confirm(`تأكيد حذف المورد «${s.name}»؟`)) return
  try {
    await api.delete(`/suppliers/${s.id}`)
    await fetchSuppliers()
  } catch (error) {
    alert(error.response?.data?.detail || 'فشل حذف المورد')
  }
}

const formatNumber = (val) => {
  return new Intl.NumberFormat('en-US', { minimumFractionDigits: 0 }).format(Math.abs(val))
}

watch(
  filteredSuppliers,
  (list) => {
    if (!list.length) {
      selectedSupplierId.value = null
      return
    }
    if (selectedSupplierId.value != null && !list.some((s) => s.id === selectedSupplierId.value)) {
      selectedSupplierId.value = list[0].id
    }
  },
  { flush: 'post' },
)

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
