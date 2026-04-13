<template>
  <div class="p-8 lg:p-12 space-y-12 animate-in fade-in duration-1000" dir="rtl">
    
    <!-- Sophisticated Header Area -->
    <div class="flex flex-col lg:flex-row lg:items-end justify-between gap-10 border-b border-white/5 pb-10">
      <div class="space-y-4">
        <div class="flex items-center gap-4">
          <div class="w-2 h-10 bg-emerald-500 rounded-full shadow-[0_0_15px_rgba(16,185,129,0.5)]"></div>
          <h1 class="text-4xl font-black text-white tracking-tight leading-none">مخزون دفاتر الشيكات</h1>
        </div>
        <p class="text-slate-500 font-bold max-w-xl leading-relaxed">إدارة النطاقات الرقمية للشيكات، مراقبة الاستهلاك اللحظي، وتأمين الأرصدة المستندية.</p>
      </div>

      <button v-if="canManage" @click="showAddModal = true" class="px-10 py-5 bg-gradient-to-r from-emerald-600 to-teal-500 hover:from-emerald-500 hover:to-teal-400 text-slate-950 rounded-[2rem] font-black flex items-center gap-3 transition-all shadow-[0_20px_40px_rgba(16,185,129,0.2)] group">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 group-hover:rotate-90 transition-transform" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
        إضافة دفتر تنفيذي
      </button>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      message="وضع القراءة فقط: يمكنك استعراض دفاتر الشيكات فقط، بينما الإضافة أو التعديل تتطلب صلاحية أعلى."
    />

    <!-- Analytics Dashboard for Books -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
      <div v-for="stat in bookStats" :key="stat.label" class="bg-slate-900/40 backdrop-blur-3xl border border-white/5 p-10 rounded-[3rem] relative overflow-hidden group">
        <div class="absolute -right-8 -bottom-8 w-32 h-32 rounded-full blur-[50px] opacity-10 transition-all" :class="stat.bgClass"></div>
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em] mb-3 px-2">{{ stat.label }}</p>
        <p class="text-5xl font-black px-2 tracking-tighter" :class="stat.textClass">{{ stat.value }}</p>
      </div>
    </div>

    <!-- Books Collection (Futuristic Grid) -->
    <div class="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-10">
       <div v-for="book in books" :key="book.id" class="group bg-slate-900/40 backdrop-blur-3xl border border-white/5 rounded-[3.5rem] overflow-hidden hover:bg-slate-900 hover:border-emerald-500/20 transition-all duration-700 shadow-2xl">
          <div class="p-10 relative">
             <div class="flex items-start justify-between mb-10">
                <div class="w-16 h-16 bg-slate-950 border border-white/10 rounded-3xl flex items-center justify-center text-emerald-400 group-hover:rotate-6 transition-transform shadow-inner">
                   <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"></path><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"></path></svg>
                </div>
                <div :class="['px-5 py-2 rounded-xl text-[9px] font-black uppercase tracking-widest border border-current transition-all duration-500', book.is_active ? 'bg-emerald-500/10 text-emerald-400' : 'bg-slate-800 text-slate-500 scale-90 opacity-50']">
                   {{ book.is_active ? 'نشط / ACTIVE' : 'مكتمل / SEALED' }}
                </div>
             </div>

             <h3 class="text-2xl font-black text-white mb-2 leading-none">{{ getBankName(book.bank_id) }}</h3>
             <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.4em] mb-12">SN: {{ book.serial_number || 'BK-' + book.id }}</p>

             <!-- High-End Usage Progress -->
             <div class="space-y-5 mb-10 bg-slate-950/40 p-6 rounded-[2.5rem] border border-white/5 transition-all group-hover:bg-slate-950">
                <div class="flex justify-between items-end">
                   <div class="space-y-1">
                      <p class="text-[8px] font-black text-slate-600 uppercase tracking-widest">معدل الاستهلاك</p>
                      <p class="text-xl font-black text-white">{{ calculateUsage(book) }}%</p>
                   </div>
                   <span class="text-[10px] font-black text-slate-500 bg-slate-900 px-3 py-1 rounded-lg">{{ book.used_count || 0 }} / {{ book.end_number - book.start_number }}</span>
                </div>
                <div class="h-2.5 bg-slate-900 rounded-full overflow-hidden p-0.5 border border-white/[0.02]">
                   <div class="h-full bg-gradient-to-l from-emerald-500 to-teal-400 rounded-full transition-all duration-1500 ease-out" :style="{ width: calculateUsage(book) + '%' }">
                      <div class="w-full h-full bg-[linear-gradient(90deg,transparent_0%,rgba(255,255,255,0.2)_50%,transparent_100%)] animate-pulse"></div>
                   </div>
                </div>
             </div>

             <div class="flex justify-between items-center px-4">
                <div class="flex gap-1 text-[10px] font-black">
                   <span class="text-slate-600">من #</span>
                   <span class="text-emerald-500">{{ book.start_number }}</span>
                </div>
                <div class="flex gap-1 text-[10px] font-black">
                   <span class="text-slate-600">إلى #</span>
                   <span class="text-emerald-500">{{ book.end_number }}</span>
                </div>
             </div>
          </div>

          <div class="px-10 py-8 bg-slate-950/30 border-t border-white/5 flex items-center justify-between group-hover:bg-slate-950 transition-all">
             <div class="flex gap-6">
                <button class="text-slate-600 hover:text-emerald-400 transition-all hover:scale-125"><svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path></svg></button>
                <button class="text-slate-600 hover:text-rose-500 transition-all hover:scale-125"><svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg></button>
             </div>
             <div class="flex flex-col items-end">
                <span class="text-[8px] font-black text-slate-600 uppercase tracking-widest">المتبقي</span>
                <span class="text-xs font-black text-white italic">{{ book.end_number - book.start_number - (book.used_count || 0) }} شيك</span>
             </div>
          </div>
       </div>
    </div>

    <!-- Premium Add Book Modal -->
    <div v-if="canManage && showAddModal" class="fixed inset-0 z-[100] flex items-center justify-center p-6">
      <div class="absolute inset-0 bg-slate-950/98 backdrop-blur-3xl animate-in fade-in duration-500" @click="showAddModal = false"></div>
      <div class="bg-slate-900 border border-white/5 w-full max-w-2xl rounded-[4rem] overflow-hidden relative z-10 animate-in zoom-in-95 duration-700 shadow-[0_100px_200px_rgba(0,0,0,0.8)]">
        
        <div class="absolute top-0 right-0 w-64 h-64 bg-emerald-500/10 rounded-full blur-[100px] pointer-events-none"></div>
        
        <div class="p-16 border-b border-white/5 relative z-10">
           <div class="w-16 h-16 rounded-[2rem] bg-emerald-500 text-slate-900 flex items-center justify-center shadow-2xl shadow-emerald-500/20 mb-8">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M12 5v14M5 12h14"/></svg>
           </div>
           <h3 class="text-4xl font-black text-white mb-2 leading-none tracking-tight">تدشين دفتر جديد</h3>
           <p class="text-slate-500 font-bold text-sm">أدخل مواصفات السلسلة الرقمية لربط الدفتر بالبنك المختص.</p>
        </div>

        <div class="p-16 space-y-12 relative z-10">
          <div class="grid grid-cols-2 gap-10">
             <div class="space-y-4">
               <label class="text-[9px] font-black text-slate-500 uppercase tracking-[0.3em] px-4 block">الكيان البنكي</label>
               <select v-model="newBook.bank_id" class="w-full px-8 py-6 bg-slate-950 border border-white/10 rounded-[2rem] text-white outline-none focus:border-emerald-500 font-black transition-all appearance-none cursor-pointer">
                  <option value="" disabled>اختر البنك...</option>
                  <option v-for="bank in banks" :key="bank.id" :value="bank.id">{{ bank.name }}</option>
               </select>
             </div>
             <div class="space-y-4">
               <label class="text-[9px] font-black text-slate-500 uppercase tracking-[0.3em] px-4 block">الرقم التعريفي</label>
               <input v-model="newBook.serial_number" type="text" placeholder="BK-ENTERPRISE-01" class="w-full px-8 py-6 bg-slate-950 border border-white/10 rounded-[2rem] text-white outline-none focus:border-emerald-500 font-black transition-all placeholder:text-slate-800">
             </div>
          </div>

          <div class="grid grid-cols-2 gap-10">
             <div class="space-y-4">
               <label class="text-[9px] font-black text-slate-500 uppercase tracking-[0.3em] px-4 block">بداية السلسلة</label>
               <input v-model.number="newBook.start_number" type="number" class="w-full px-8 py-6 bg-slate-950 border border-white/10 rounded-[2.5rem] text-white outline-none focus:border-emerald-500 font-black text-center text-xl">
             </div>
             <div class="space-y-4">
               <label class="text-[9px] font-black text-slate-500 uppercase tracking-[0.3em] px-4 block">نهاية السلسلة</label>
               <input v-model.number="newBook.end_number" type="number" class="w-full px-8 py-6 bg-slate-950 border border-white/10 rounded-[2.5rem] text-white outline-none focus:border-emerald-500 font-black text-center text-xl">
             </div>
          </div>

          <div class="flex gap-6 mt-16">
            <BaseButton :disabled="saving" @click="saveBook" class="flex-1 !py-6 !rounded-[2.5rem] shadow-2xl shadow-emerald-500/20 text-sm font-black uppercase tracking-widest">تأكيد وتفعيل السلسلة</BaseButton>
            <button @click="showAddModal = false" class="px-14 py-6 rounded-[2.5rem] font-black text-[10px] bg-slate-800 text-slate-400 hover:text-white transition-all uppercase tracking-widest">إلغاء</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useAuthStore } from '@/store/auth'

const loading = ref(false)
const saving = ref(false)
const showAddModal = ref(false)
const books = ref([])
const banks = ref([])
const authStore = useAuthStore()
const canManage = computed(() => ['admin', 'manager'].includes((authStore.user?.role || '').toLowerCase()))

const newBook = ref({
  bank_id: '',
  serial_number: '',
  start_number: 1000,
  end_number: 1050,
  is_active: true
})

const bookStats = computed(() => [
  { label: 'إجمالي الدفاتر القابلة للتشغيل', value: books.value.length, bgClass: 'bg-emerald-500', textClass: 'text-white' },
  { label: 'الأوراق المتاحة للطباعة', value: totalRemaining.value, bgClass: 'bg-blue-500', textClass: 'text-blue-400' },
  { label: 'الشيكات المستهلكة فعلياً', value: totalUsed.value, bgClass: 'bg-rose-500', textClass: 'text-rose-500' }
])

const fetchData = async () => {
  loading.value = true
  try {
    const [booksRes, banksRes] = await Promise.all([
      api.get('/cheque-books'),
      api.get('/banks')
    ])
    books.value = booksRes.data
    banks.value = banksRes.data
  } catch (err) {
    console.error('Fetch error:', err)
  } finally {
    loading.value = false
  }
}

const saveBook = async () => {
  if (!newBook.value.bank_id) return
  saving.value = true
  try {
    await api.post('/cheque-books', null, { params: newBook.value })
    showAddModal.value = false
    await fetchData()
  } catch (err) {
     console.error(err)
    alert('فشل إضافة الدفتر')
  } finally {
    saving.value = false
  }
}

const getBankName = (id) => banks.value.find(b => b.id === id)?.name || 'البنك المصدر'

const calculateUsage = (book) => {
  const total = book.end_number - book.start_number
  const used = book.used_count || 0
  if (total <= 0) return 0
  return Math.round((used / total) * 100)
}

const totalUsed = computed(() => books.value.reduce((acc, b) => acc + (b.used_count || 0), 0))
const totalRemaining = computed(() => books.value.reduce((acc, b) => acc + (b.end_number - b.start_number - (b.used_count || 0)), 0))

onMounted(fetchData)
</script>

<style scoped>
.shadow-inner { box-shadow: inset 0 2px 10px 0 rgba(0, 0, 0, 0.4); }
select { background-image: none; }
input[type="number"]::-webkit-inner-spin-button, 
input[type="number"]::-webkit-outer-spin-button { -webkit-appearance: none; margin: 0; }
</style>
