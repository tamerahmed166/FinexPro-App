<template>
  <div class="min-h-screen bg-[#020617] p-4 lg:p-8 flex items-center justify-center animate-in fade-in duration-1000" dir="rtl">
    
    <!-- Centralized Command Card -->
    <BaseCard class="w-full max-w-5xl !p-0 overflow-hidden border border-white/5 shadow-[0_50px_100px_rgba(0,0,0,0.8)]">
      
      <!-- Card Header -->
      <div class="px-12 py-5 border-b border-white/5 flex items-center justify-between bg-slate-900/40">
        <div class="flex items-center gap-4">
          <div class="w-10 h-10 bg-emerald-500 rounded-xl flex items-center justify-center text-slate-900 shadow-lg shadow-emerald-500/20">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M12 5v14M5 12h14"/></svg>
          </div>
          <h2 class="text-xl font-black text-white tracking-tight">إصدار شيك جديد</h2>
        </div>
      </div>

      <div class="px-12 py-6 space-y-6">
        <!-- 1. Cheque Preview Stage (Mini-Twin) -->
        <div class="bg-slate-950/60 border border-white/5 rounded-[2.5rem] p-6 relative group overflow-hidden">
          <div class="absolute inset-0 bg-emerald-500/5 blur-[100px] pointer-events-none"></div>
          
          <div class="relative z-10 space-y-4">
            <div class="flex items-center justify-between px-2">
              <span class="text-[9px] font-black text-slate-500 uppercase tracking-widest">معاينة الشيك</span>
              <span class="text-[10px] font-black text-emerald-500/70">{{ selectedBankName || 'انتظار تحديد البنك...' }}</span>
            </div>

            <div class="w-full perspective-[1200px]">
              <div 
                class="w-full relative shadow-2xl rounded-xl border-4 border-slate-900 overflow-hidden bg-slate-50 transition-all duration-700"
                :style="{ aspectRatio: '2.5/1', backgroundImage: activeTemplate?.image ? `url(${activeTemplate.image})` : 'none', backgroundSize: 'cover', backgroundPosition: 'center' }"
              >
                <!-- Dynamic Fields -->
                <div 
                   v-for="(f, key) in activeTemplate?.fields" 
                   :key="key"
                   v-show="f.enabled"
                   class="absolute flex items-center justify-center font-bold text-[#1e293b]"
                   :style="{
                      top: (f.top / 3.8).toFixed(2) + '%',
                      left: (f.left / 9).toFixed(2) + '%',
                      width: (f.width / 9).toFixed(2) + '%',
                      height: (f.height / 3.8).toFixed(2) + '%',
                      fontSize: (f.fontSize / 1.1) + 'px',
                      color: focusedField === key ? '#059669' : '#1e293b',
                      transform: focusedField === key ? 'scale(1.05)' : 'none'
                   }"
                >
                   <span class="truncate">{{ getPreviewValue(key) }}</span>
                </div>

                <!-- Empty State -->
                <div v-if="!activeTemplate" class="absolute inset-0 flex items-center justify-center bg-slate-900/50 backdrop-blur-sm">
                   <p class="text-xs font-black text-slate-400 uppercase tracking-[0.2em]">اختر بنكاً لعرض النموذج</p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 2. Form Matrix -->
        <div class="space-y-5">
          <!-- Row 1: Bank & Payee -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-3">
              <label class="text-[9px] font-black text-slate-500 uppercase px-4 block tracking-widest leading-none">البنك المسحوب عليه</label>
              <div class="relative">
                <select v-model="form.bank_id" @change="onBankChange" class="w-full px-6 py-4 bg-slate-950 border border-white/10 rounded-2xl text-sm font-black text-white outline-none focus:border-blue-500 transition-all appearance-none cursor-pointer">
                  <option value="" disabled>تحديد البنك المصدر</option>
                  <option v-for="b in banks" :key="b.id" :value="b.id">{{ b.name }}</option>
                </select>
                <div class="absolute left-6 top-1/2 -translate-y-1/2 pointer-events-none text-slate-600"><svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="6 9 12 15 18 9"></polyline></svg></div>
              </div>
            </div>

            <div class="space-y-3">
              <label class="text-[9px] font-black text-slate-500 uppercase px-4 block tracking-widest leading-none">المستفيد / PAYEE</label>
              <div class="relative">
                <select v-model="form.supplier_id" class="w-full px-6 py-4 bg-slate-950 border border-white/10 rounded-2xl text-sm font-black text-white outline-none focus:border-emerald-500 transition-all appearance-none cursor-pointer">
                  <option value="" disabled>شركة النور التجارية مثال...</option>
                  <option v-for="s in suppliers" :key="s.id" :value="s.id">{{ s.name }}</option>
                </select>
                <div class="absolute left-6 top-1/2 -translate-y-1/2 pointer-events-none text-slate-600"><svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="6 9 12 15 18 9"></polyline></svg></div>
              </div>
            </div>
          </div>

          <!-- Row 2: Cheque Book & Date -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-3 opacity-80">
              <label class="text-[9px] font-black text-slate-600 uppercase px-4 block tracking-widest leading-none">دفاتر الشيكات</label>
              <div class="relative">
                <select class="w-full px-6 py-4 bg-slate-950 border border-white/10 rounded-2xl text-xs font-bold text-slate-500 outline-none appearance-none cursor-not-allowed">
                  <option>لا يوجد دفاتر مسجلة لهذا البنك</option>
                </select>
                <div class="absolute left-6 top-1/2 -translate-y-1/2 pointer-events-none text-slate-800"><svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="6 9 12 15 18 9"></polyline></svg></div>
              </div>
            </div>

            <BaseInput v-model="form.issue_date" type="date" label="تاريخ صرف الشيك" @focus="focusedField = 'date'" @blur="focusedField = null" class="font-black" />
          </div>

          <!-- Row 3: Amount -->
          <div class="space-y-2 relative group">
            <label class="text-[9px] font-black text-slate-500 uppercase px-4 block tracking-[0.2em] leading-none">المبلغ رقماً</label>
            <div class="relative">
               <input 
                 v-model.number="form.amount" 
                 type="number" 
                 step="0.01"
                 placeholder="0.00"
                 @focus="focusedField = 'amount_figures'" 
                 @blur="focusedField = null"
                 class="w-full bg-slate-950 border border-white/10 rounded-2xl px-10 py-5 text-3xl font-black text-white text-right outline-none focus:border-blue-500 transition-all shadow-inner placeholder:text-slate-800"
               />
               <div class="absolute left-8 top-1/2 -translate-y-1/2 pointer-events-none">
                  <span class="text-xs font-black text-slate-500 tracking-widest uppercase">EGP</span>
               </div>
            </div>
          </div>

          <!-- Row 4: Tafqit -->
          <div class="space-y-2">
            <div class="flex items-center justify-between px-4">
              <label class="text-[9px] font-black text-slate-600 uppercase tracking-widest leading-none">التفقيط التلقائي</label>
              <div class="flex gap-2">
                 <button @click="selectedLang = 'ar'" :class="['text-[8px] font-black px-3 py-1 rounded-md transition-all', selectedLang === 'ar' ? 'bg-emerald-600 text-white' : 'bg-slate-900 text-slate-500']">AR</button>
                 <button @click="selectedLang = 'en'" :class="['text-[8px] font-black px-3 py-1 rounded-md transition-all', selectedLang === 'en' ? 'bg-blue-600 text-white' : 'bg-slate-900 text-slate-500']">EN</button>
              </div>
            </div>
            <div class="w-full bg-slate-900/60 border border-white/5 rounded-2xl p-4 min-h-[60px] flex items-center justify-center text-center">
              <p :class="['font-black text-base transition-all duration-500', amountTextAr ? 'text-white' : 'text-slate-700 italic']">
                {{ amountTextAr || 'بانتظار المبلغ...' }}
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Action Footer -->
      <div class="px-12 py-6 bg-slate-900/40 border-t border-white/5 flex gap-4">
        <button @click="submitCheque" :disabled="saving || !isFormValid" class="flex-1 lg:flex-none px-10 py-5 bg-slate-950 border border-white/10 rounded-2xl text-xs font-black text-slate-400 hover:text-white transition-all uppercase tracking-widest active:scale-95">حفظ كمسودة</button>
        <BaseButton 
          variant="primary" 
          class="flex-1 !py-5 !rounded-2xl shadow-xl shadow-emerald-500/10 text-sm font-black uppercase tracking-widest"
          @click="handleIssueAndPrint"
          :disabled="saving || !isFormValid"
        >
          <template #icon>
            <svg v-if="saving" class="w-5 h-5 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
            <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
          </template>
          إصدار الشيك وطباعة المحتوى
        </BaseButton>
      </div>
    </BaseCard>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import api from '@/core/api/client'

const loading = ref(false)
const saving = ref(false)
const banks = ref([])
const suppliers = ref([])
const amountTextAr = ref('')
const focusedField = ref(null)
const selectedLang = ref('ar')

const form = ref({
  bank_id: '',
  template_idx: 0,
  supplier_id: '',
  amount: 0,
  issue_date: new Date().toISOString().split('T')[0],
  cheque_number: '',
  cheque_book_id: null
})

const selectedBankName = computed(() => banks.value.find(b => b.id === form.value.bank_id)?.name || '')
const selectedBankTemplates = computed(() => banks.value.find(b => b.id === form.value.bank_id)?.templates || [])
const activeTemplate = computed(() => {
   const t = selectedBankTemplates.value[form.value.template_idx]
   if (t && typeof t.fields === 'string') {
      try { t.fields = JSON.parse(t.fields) } catch(e) {}
   }
   return t || null
})
const selectedSupplierName = computed(() => suppliers.value.find(s => s.id === form.value.supplier_id)?.name || '')

const isFormValid = computed(() => form.value.bank_id && form.value.supplier_id && form.value.amount > 0 && form.value.issue_date)

const fetchInitialData = async () => {
  loading.value = true
  try {
    const [banksRes, suppliersRes] = await Promise.all([
      api.get('/banks'),
      api.get('/suppliers')
    ])
    banks.value = banksRes.data
    suppliers.value = suppliersRes.data
  } catch (err) {
    console.error('Fetch error:', err)
  } finally {
    loading.value = false
  }
}

const submitCheque = async () => {
  if (!isFormValid.value) return false
  saving.value = true
  try {
    const payload = { ...form.value, amount_text_ar: amountTextAr.value }
    await api.post('/cheques', null, { params: payload })
    return true
  } catch (err) {
    alert(err.response?.data?.detail || 'فشل إصدار الشيك')
    return false
  } finally {
    saving.value = false
  }
}

const handleIssueAndPrint = async () => {
   const success = await submitCheque()
   if (success) {
      printChequeDataOnly()
      alert('تم ترحيل العملية بنجاح وإرسالها للطباعة')
      resetForm()
   }
}

const printChequeDataOnly = () => {
   if (!activeTemplate.value) return alert('برجاء إعداد نموذج معايرة أولاً')
   const fields = activeTemplate.value.fields
   const win = window.open('', '_blank')
   let html = `<html><head><title>Print</title><style>
      body { margin: 0; padding: 0; direction: rtl; font-family: sans-serif; }
      .stage { position: relative; width: 210mm; height: 95mm; overflow: hidden; background: white; }
      .field { position: absolute; font-weight: bold; display: flex; align-items: center; }
      @media print { @page { size: 210mm 95mm; margin: 0; } }
   </style></head><body onload="window.print(); window.close();">`
   html += `<div class="stage">`
   for (const key in fields) {
      if (fields[key].enabled) {
         const f = fields[key]
         html += `<div class="field" style="top:${f.top}px; left:${f.left}px; width:${f.width}px; height:${f.height}px; font-size:${f.fontSize}px;">${getPreviewValue(key)}</div>`
      }
   }
   html += `</div></body></html>`
   win.document.write(html)
   win.document.close()
}

const tafqitEn = (n) => {
  if (n === 0) return ''
  const units = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen']
  const tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']
  const process = (num) => {
    if (num < 20) return units[num]
    if (num < 100) return tens[Math.floor(num / 10)] + (num % 10 !== 0 ? '-' + units[num % 10] : '')
    if (num < 1000) return units[Math.floor(num / 100)] + ' Hundred' + (num % 100 !== 0 ? ' and ' + process(num % 100) : '')
    return num.toString()
  }
  const parts = n.toString().split('.')
  const integerPart = parseInt(parts[0])
  const decimalPart = parts[1] ? parseInt(parts[1].substring(0, 2)) : 0
  let result = integerPart < 1000000 ? (Math.floor(integerPart / 1000) > 0 ? process(Math.floor(integerPart / 1000)) + ' Thousand ' + process(integerPart % 1000) : process(integerPart % 1000)) : integerPart.toLocaleString()
  result += ' Egyptian Pounds'
  if (decimalPart > 0) result += ' and ' + process(decimalPart) + ' Piastres'
  return 'Only ' + result + ' only.'
}

const tafqitAr = (n) => {
  if (n <= 0) return ''
  const units = ['', 'واحد', 'اثنان', 'ثلاثة', 'أربعة', 'خمسة', 'ستة', 'سبعة', 'ثمانية', 'تسعة', 'عشرة', 'أحد عشر', 'اثنا عشر']
  const tens = ['', 'عشرة', 'عشرون', 'ثلاثون', 'أربعون', 'خمسون', 'ستون', 'سبعون', 'ثمانون', 'تسعون']
  const hundreds = ['', 'مائة', 'مائتان', 'ثلاثمائة', 'أربعمائة', 'خمسمائة', 'ستمائة', 'سبعمائة', 'ثمانمائة', 'تسعمائة']
  const process = (num) => {
    if (num <= 12) return units[num]
    if (num < 20) return units[num % 10] + ' عشر'
    if (num < 100) { const u = num % 10, t = Math.floor(num / 10); return u === 0 ? tens[t] : units[u] + (t === 1 ? ' ' : ' و') + tens[t] }
    if (num < 1000) { const h = Math.floor(num / 100), r = num % 100; return r === 0 ? hundreds[h] : hundreds[h] + ' و' + process(r) }
    return num.toString()
  }
  const parts = n.toFixed(2).split('.')
  const integerPart = parseInt(parts[0]), decimalPart = parseInt(parts[1])
  let result = ''
  if (integerPart < 1000000) {
     const thousands = Math.floor(integerPart / 1000), remainder = integerPart % 1000
     let thStr = thousands === 1 ? 'ألف' : (thousands === 2 ? 'ألفان' : (thousands <= 10 ? process(thousands) + ' آلاف' : process(thousands) + ' ألفاً'))
     result = thousands > 0 ? thStr + (remainder !== 0 ? ' و' + process(remainder) : '') : process(remainder)
  } else result = integerPart.toLocaleString('ar-EG')
  result += ' جنيه مصري'
  if (decimalPart > 0) result += ' و ' + process(decimalPart) + ' قرشاً'
  return 'فقط وقدره ' + result + ' لا غير'
}

const recalculateWords = () => { amountTextAr.value = form.value.amount > 0 ? (selectedLang.value === 'ar' ? tafqitAr(form.value.amount) : tafqitEn(form.value.amount)) : '' }
const toArDigits = (n) => n.toString().replace(/\d/g, d => '٠١٢٣٤٥٦٧٨٩'[d])
const formatDateByLang = (dateStr) => {
   if (!dateStr) return ''
   const d = new Date(dateStr)
   if (selectedLang.value === 'en') return d.toLocaleDateString('en-US', { day: '2-digit', month: 'long', year: 'numeric' })
   return toArDigits(d.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' }).replace(/\//g, ' / '))
}

const getPreviewValue = (key) => {
  if (key === 'date') return formatDateByLang(form.value.issue_date)
  if (key === 'payee') return selectedSupplierName.value || (selectedLang.value === 'ar' ? 'مستلم الشيك' : 'Payee Name')
  if (key === 'amount_words') return amountTextAr.value || (selectedLang.value === 'ar' ? 'المبلغ كتابة...' : 'Amount in words...')
  if (key === 'amount_figures') return form.value.amount ? (selectedLang.value === 'ar' ? toArDigits(formatNumber(form.value.amount)) : formatNumber(form.value.amount)) : (selectedLang.value === 'ar' ? toArDigits('0.00') : '0.00')
  return ''
}

const resetForm = () => { form.value = { bank_id: '', template_idx: 0, supplier_id: '', amount: 0, issue_date: new Date().toISOString().split('T')[0], cheque_number: '', cheque_book_id: null }; amountTextAr.value = '' }
const formatNumber = (val) => new Intl.NumberFormat('en-US', { minimumFractionDigits: 2 }).format(val)
const onBankChange = () => { form.value.template_idx = 0 }

watch(() => form.value.amount, () => recalculateWords())
watch(() => selectedLang.value, () => recalculateWords())
onMounted(fetchInitialData)
</script>

<style scoped>
input[type="date"]::-webkit-calendar-picker-indicator { filter: invert(0.8); cursor: pointer; }
.shadow-inner { box-shadow: inset 0 2px 4px 0 rgba(0, 0, 0, 0.5); }
select { background-image: none; }
</style>
