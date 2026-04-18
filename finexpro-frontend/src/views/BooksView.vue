<template>
  <div class="p-8 lg:p-12 animate-in fade-in slide-in-from-top-4 duration-1000" :dir="dir">
    <!-- رأس + شريط أدوات (نفس أسلوب البنوك / الموردين) -->
    <div class="space-y-6 border-b border-slate-200 dark:border-white/5 pb-8">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-8">
        <div class="space-y-4">
          <div class="flex items-center gap-6">
            <div
              class="w-16 h-16 bg-gradient-to-br from-emerald-600 to-teal-600 rounded-[2rem] flex items-center justify-center text-white shadow-2xl shadow-emerald-500/30"
            >
              <svg class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20" />
                <path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z" />
              </svg>
            </div>
            <div>
              <h1 class="text-4xl sm:text-5xl font-black text-page-title tracking-tight">دفاتر الشيكات</h1>
              <p class="text-emerald-600/90 dark:text-emerald-400/80 font-black text-sm tracking-[0.2em] sm:tracking-[0.3em] mt-2 uppercase">
                Cheque Book Inventory & Serial Control
              </p>
            </div>
          </div>
        </div>

        <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 flex-wrap justify-end">
          <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900 dark:border-white/5 px-4 py-2 rounded-2xl flex items-center gap-3">
            <span class="text-[10px] font-black text-slate-500 uppercase tracking-widest">دفاتر</span>
            <span class="text-xl font-black text-slate-900 dark:text-white tabular-nums">{{ books.length }}</span>
          </div>
          <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900 dark:border-white/5 px-4 py-2 rounded-2xl flex items-center gap-3">
            <span class="text-[10px] font-black text-slate-500 uppercase tracking-widest">أوراق متبقية</span>
            <span class="text-xl font-black text-emerald-600 dark:text-emerald-400 tabular-nums">{{ totalRemainingAll }}</span>
          </div>
          <BaseButton v-if="canManage" class="!py-4 !px-8 !rounded-3xl shadow-2xl shadow-emerald-600/10" variant="emerald" @click="openCreateModal">
            إضافة دفتر شيكات
          </BaseButton>
        </div>
      </div>

      <div class="flex flex-col md:flex-row items-center gap-4">
        <div class="relative flex-1 group w-full">
          <svg
            class="absolute right-6 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 group-focus-within:text-emerald-500 transition-colors"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="3"
          >
            <circle cx="11" cy="11" r="8" />
            <line x1="21" y1="21" x2="16.65" y2="16.65" />
          </svg>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="ابحث باسم الدفتر أو البنك..."
            class="w-full bg-white border border-slate-200 rounded-2xl pr-14 pl-6 py-4 text-sm font-bold text-slate-900 outline-none focus:border-emerald-500/50 transition-all shadow-inner placeholder:text-slate-500 dark:bg-slate-950/50 dark:border-white/5 dark:text-white dark:placeholder:text-slate-700"
          />
        </div>
        <div class="flex items-center gap-3 w-full md:w-auto">
          <div class="relative">
            <select
              v-model="filterMode"
              class="bg-white border border-slate-200 rounded-2xl pl-12 pr-6 py-4 text-[10px] font-black text-slate-600 uppercase tracking-widest outline-none focus:border-emerald-500/50 appearance-none cursor-pointer hover:text-slate-900 transition-colors dark:bg-slate-950 dark:border-white/5 dark:text-slate-400 dark:hover:text-white min-w-[10rem]"
            >
              <option value="all">كل الدفاتر</option>
              <option value="active">نشطة</option>
              <option value="sealed">مكتملة</option>
            </select>
            <svg
              class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 pointer-events-none"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2.5"
            >
              <polyline points="6 9 12 15 18 9" />
            </svg>
          </div>
        </div>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      :message="isPlatformAdmin
        ? 'حساب مدير المنصة لا يعدّل بيانات الشركات من هنا. سجّل الدخول بحساب شركة لإدارة دفاتر الشيكات.'
        : 'وضع القراءة فقط: يمكنك استعراض دفاتر الشيكات، بينما الإضافة أو التعديل أو الحذف يتطلب صلاحية أعلى.'"
    />

    <!-- يسار: تفاصيل الدفتر — يمين: قائمة الدفاتر -->
    <div class="mt-10 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-stretch min-h-[520px] [direction:ltr]">
      <section :dir="dir" class="order-2 lg:order-none lg:col-span-8 xl:col-span-9 flex flex-col min-h-0">
        <div class="flex flex-col gap-4 flex-1 min-h-0">
          <template v-if="currentBook">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-200 dark:border-white/5 shrink-0">
              <div class="min-w-0">
                <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">الدفتر المحدد</p>
                <p class="text-xl sm:text-2xl font-black text-slate-900 dark:text-white truncate">
                  {{ currentBook.book_name || 'دفتر #' + currentBook.id }}
                </p>
                <p class="text-xs font-bold text-slate-500 mt-1">
                  <span class="text-slate-600 dark:text-slate-400">البنك:</span>
                  {{ getBankName(currentBook.bank_id) }}
                  <span class="mx-2 text-slate-300">•</span>
                  <span class="text-slate-600 dark:text-slate-400">الرقم الحالي:</span>
                  <span class="text-emerald-600 dark:text-emerald-400 font-mono tabular-nums">{{ currentBook.current_number }}</span>
                </p>
              </div>
              <div class="flex flex-wrap items-center gap-2 shrink-0">
                <span
                  :class="[
                    'px-3 py-1.5 rounded-xl text-[10px] font-black uppercase tracking-wider border',
                    currentBook.is_active
                      ? 'bg-emerald-500/10 text-emerald-700 border-emerald-500/25 dark:text-emerald-400'
                      : 'bg-slate-500/10 text-slate-600 border-slate-500/20',
                  ]"
                >
                  {{ currentBook.is_active ? 'نشط' : 'مكتمل' }}
                </span>
                <button
                  v-if="canManage"
                  type="button"
                  class="px-6 py-3 rounded-xl text-xs font-black bg-emerald-500/10 text-emerald-700 border border-emerald-500/20 hover:bg-emerald-500/20 transition-all dark:text-emerald-400"
                  @click="openEditModal(currentBook)"
                >
                  تعديل
                </button>
                <button
                  v-if="canManage"
                  type="button"
                  class="px-6 py-3 rounded-xl text-xs font-black bg-rose-500/10 text-rose-600 border border-rose-500/20 hover:bg-rose-500/20 transition-all"
                  @click="deleteBook(currentBook)"
                >
                  حذف
                </button>
              </div>
            </div>

            <div class="surface-panel rounded-[2rem] border border-slate-200/90 dark:border-white/10 p-6 sm:p-8 shadow-sm flex-1 min-h-0 flex flex-col gap-6">
              <div>
                <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">معدل الاستهلاك</p>
                <div class="flex justify-between items-end gap-4 mb-2">
                  <p class="text-3xl font-black text-slate-900 dark:text-white tabular-nums">{{ calculateUsage(currentBook) }}%</p>
                  <span class="text-xs font-bold text-slate-500 tabular-nums">
                    {{ issuedCount(currentBook) }} / {{ rangeSpan(currentBook) }}
                  </span>
                </div>
                <div class="h-3 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden border border-slate-300/50 dark:border-white/5">
                  <div
                    class="h-full rounded-full bg-gradient-to-l from-emerald-500 to-teal-400 transition-all duration-700"
                    :style="{ width: Math.min(100, calculateUsage(currentBook)) + '%' }"
                  />
                </div>
              </div>

              <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
                <div class="rounded-2xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/80 dark:border-white/10 p-4">
                  <p class="text-[9px] font-black text-slate-500 uppercase tracking-wider">من رقم</p>
                  <p class="text-lg font-black text-page-title font-mono tabular-nums mt-1">{{ currentBook.start_number }}</p>
                </div>
                <div class="rounded-2xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/80 dark:border-white/10 p-4">
                  <p class="text-[9px] font-black text-slate-500 uppercase tracking-wider">إلى رقم</p>
                  <p class="text-lg font-black text-page-title font-mono tabular-nums mt-1">{{ currentBook.end_number }}</p>
                </div>
                <div class="rounded-2xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/80 dark:border-white/10 p-4">
                  <p class="text-[9px] font-black text-slate-500 uppercase tracking-wider">متبقي</p>
                  <p class="text-lg font-black text-emerald-600 dark:text-emerald-400 font-mono tabular-nums mt-1">{{ remainingCount(currentBook) }}</p>
                </div>
                <div class="rounded-2xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/80 dark:border-white/10 p-4">
                  <p class="text-[9px] font-black text-slate-500 uppercase tracking-wider">مستهلَك</p>
                  <p class="text-lg font-black text-slate-800 dark:text-slate-200 font-mono tabular-nums mt-1">{{ issuedCount(currentBook) }}</p>
                </div>
              </div>

              <p class="text-xs font-bold text-slate-500 leading-relaxed">
                نسبة الاستهلاك تعتمد على
                <strong class="text-slate-700 dark:text-slate-300">عدد الشيكات المسجّلة</strong>
                في النظام لهذا الدفتر؛ إن تعذّر يُستنتج من الرقم الحالي مقابل بداية السلسلة (من
                {{ currentBook.start_number }} إلى {{ currentBook.end_number }}).
              </p>
            </div>
          </template>

          <div
            v-else
            class="flex-1 flex flex-col items-center justify-center rounded-[2rem] border border-dashed border-slate-200 dark:border-white/10 bg-slate-50/50 dark:bg-slate-900/20 min-h-[320px] p-10 text-center"
          >
            <p class="text-lg font-black text-slate-600 dark:text-slate-400">اختر دفتراً من القائمة لعرض التفاصيل والأرقام</p>
            <p v-if="!filteredBooks.length && !loading" class="text-sm font-bold text-slate-500 mt-3">لا توجد نتائج مطابقة أو لا توجد دفاتر بعد.</p>
          </div>
        </div>
      </section>

      <aside
        :dir="dir"
        class="order-1 lg:order-none lg:col-span-4 xl:col-span-3 flex flex-col min-h-0 lg:max-h-[min(88vh,calc(100vh-10rem))] lg:sticky lg:top-6"
      >
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] px-2 mb-3 shrink-0">قائمة الدفاتر</p>
        <BaseCard class="!p-0 flex-1 flex flex-col min-h-0 overflow-hidden border-slate-200/90 dark:border-white/10 shadow-lg">
          <div v-if="loading" class="p-10 text-center text-sm font-bold text-slate-500">جاري التحميل...</div>
          <div v-else class="flex-1 overflow-y-auto custom-scrollbar min-h-0">
            <button
              v-for="b in filteredBooks"
              :key="b.id"
              type="button"
              class="w-full text-right px-4 py-4 border-b border-slate-100 dark:border-white/5 transition-all flex items-start gap-3 hover:bg-emerald-500/[0.06] dark:hover:bg-emerald-600/[0.03]"
              :class="
                selectedBookId === b.id
                  ? 'bg-emerald-100/80 dark:bg-emerald-600/20 border-emerald-200/50 dark:border-emerald-500/30'
                  : ''
              "
              @click="selectBook(b)"
            >
              <span
                class="w-11 h-11 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-emerald-600 font-black text-sm shrink-0 dark:bg-slate-950 dark:border-white/5 dark:text-emerald-400"
              >
                {{ (getBankName(b.bank_id) || '?').charAt(0) }}
              </span>
              <span class="flex-1 min-w-0">
                <span class="block text-sm font-black text-slate-900 dark:text-white leading-snug truncate">{{ b.book_name || 'دفتر #' + b.id }}</span>
                <span class="block text-[10px] font-bold text-slate-500 mt-1 truncate">{{ getBankName(b.bank_id) }}</span>
                <span
                  :class="[
                    'inline-flex mt-2 px-2.5 py-1 rounded-lg text-[9px] font-black border uppercase tracking-wider',
                    b.is_active ? 'bg-emerald-500/5 text-emerald-600 border-emerald-500/10' : 'bg-slate-500/5 text-slate-500 border-slate-500/10',
                  ]"
                >
                  {{ remainingCount(b) }} متبقي
                </span>
              </span>
            </button>
            <p v-if="!filteredBooks.length" class="p-8 text-center text-sm font-bold text-slate-500">لا توجد نتائج مطابقة.</p>
          </div>
        </BaseCard>
      </aside>
    </div>

    <BaseModal v-if="canManage" :show="showAddModal" :title="editingBookId ? 'تعديل دفتر الشيكات' : 'إضافة دفتر شيكات'" @close="closeModal">
      <div class="space-y-8">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div>
            <label class="block text-[9px] font-black text-slate-500 uppercase tracking-widest mb-2">البنك</label>
            <select
              v-model.number="newBook.bank_id"
              class="w-full px-6 py-4 bg-white border border-slate-200 rounded-2xl text-slate-900 font-bold outline-none focus:border-emerald-500 dark:bg-slate-950 dark:border-white/10 dark:text-white appearance-none cursor-pointer"
            >
              <option :value="null" disabled>اختر البنك...</option>
              <option v-for="bank in banks" :key="bank.id" :value="bank.id">{{ bank.name }}</option>
            </select>
          </div>
          <BaseInput v-model="newBook.book_name" label="اسم / رقم الدفتر" placeholder="BK-2026-001" />
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
          <BaseInput v-model.number="newBook.start_number" type="number" label="بداية السلسلة" />
          <BaseInput v-model.number="newBook.end_number" type="number" label="نهاية السلسلة" />
        </div>
        <div class="flex flex-col gap-4 pt-6 border-t border-slate-200 dark:border-white/5">
          <BaseButton :disabled="saving" variant="emerald" class="w-full !py-6 !rounded-[2.5rem] shadow-2xl shadow-emerald-600/20" @click="saveBook">
            <template #icon>
              <svg
                v-if="saving"
                class="w-6 h-6 animate-spin"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                stroke-width="3"
              >
                <path d="M21 12a9 9 0 1 1-6.219-8.56" />
              </svg>
              <svg v-else class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                <polyline points="20 6 9 17 4 12" />
              </svg>
            </template>
            {{ editingBookId ? 'حفظ التعديلات' : 'تأكيد وإنشاء الدفتر' }}
          </BaseButton>
          <button
            type="button"
            class="py-4 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-slate-900 dark:hover:text-white transition-colors"
            @click="closeModal"
          >
            إلغاء
          </button>
        </div>
      </div>
    </BaseModal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useCompanyCanManage } from '@/composables/useCompanyCanManage'
import { useLocaleDir } from '@/composables/useLocaleDir'

const { dir } = useLocaleDir()
const loading = ref(false)
const saving = ref(false)
const showAddModal = ref(false)
const editingBookId = ref(null)
const books = ref([])
const banks = ref([])
const { canManage, isPlatformAdmin } = useCompanyCanManage()
const searchQuery = ref('')
const filterMode = ref('all')
const selectedBookId = ref(null)

const emptyBook = () => ({
  bank_id: null,
  book_name: '',
  start_number: 1000,
  end_number: 1050,
})
const newBook = ref(emptyBook())

const rangeSpan = (book) => Math.max(0, Number(book.end_number) - Number(book.start_number))

/**
 * عدد الشيكات المسجّلة فعلياً على الدفتر (من الـ API)؛
 * إن لم يُرسل يُستنتج من تقدّم الرقم الحالي.
 */
const issuedCount = (book) => {
  const span = rangeSpan(book)
  if (span <= 0) return 0
  const db = Number(book.cheques_count)
  if (Number.isFinite(db) && db >= 0) {
    return Math.min(Math.floor(db), span)
  }
  const cur = Number(book.current_number)
  const st = Number(book.start_number)
  const raw = Math.max(0, cur - st)
  return Math.min(raw, span)
}

/** أوراق متبقية (الرقم الحالي … النهاية ضمن السلسلة) */
const remainingCount = (book) => {
  const cur = Number(book.current_number)
  const en = Number(book.end_number)
  return Math.max(0, en - cur + 1)
}

const calculateUsage = (book) => {
  const total = rangeSpan(book)
  if (total <= 0) return 0
  return Math.round((issuedCount(book) / total) * 100)
}

const filteredBooks = computed(() => {
  let list = books.value
  const q = searchQuery.value.trim().toLowerCase()
  if (q) {
    list = list.filter((b) => {
      const name = (b.book_name || '').toLowerCase()
      const bank = getBankName(b.bank_id).toLowerCase()
      return name.includes(q) || bank.includes(q)
    })
  }
  if (filterMode.value === 'active') list = list.filter((b) => b.is_active)
  if (filterMode.value === 'sealed') list = list.filter((b) => !b.is_active)
  return list
})

const currentBook = computed(() => books.value.find((b) => b.id === selectedBookId.value) || null)

const totalRemainingAll = computed(() => books.value.reduce((acc, b) => acc + remainingCount(b), 0))

watch(
  filteredBooks,
  (list) => {
    if (!list.length) {
      selectedBookId.value = null
      return
    }
    if (!selectedBookId.value || !list.some((b) => b.id === selectedBookId.value)) {
      selectedBookId.value = list[0].id
    }
  },
  { flush: 'post' },
)

const selectBook = (b) => {
  selectedBookId.value = b.id
}

const fetchData = async () => {
  loading.value = true
  try {
    const [booksRes, banksRes] = await Promise.all([api.get('/cheque-books'), api.get('/banks')])
    books.value = booksRes.data
    banks.value = banksRes.data
    if (books.value.length && !selectedBookId.value) {
      selectedBookId.value = filteredBooks.value[0]?.id ?? books.value[0].id
    }
  } catch (err) {
    console.error('Fetch error:', err)
  } finally {
    loading.value = false
  }
}

const saveBook = async () => {
  if (!newBook.value.bank_id || !newBook.value.book_name) {
    alert('يرجى اختيار البنك وإدخال اسم الدفتر')
    return
  }
  if (newBook.value.end_number < newBook.value.start_number) {
    alert('نهاية السلسلة يجب أن تكون أكبر من أو تساوي البداية')
    return
  }

  saving.value = true
  try {
    const payload = {
      bank_id: Number(newBook.value.bank_id),
      book_name: newBook.value.book_name,
      start_number: Number(newBook.value.start_number),
      end_number: Number(newBook.value.end_number),
    }
    if (editingBookId.value) {
      await api.put(`/cheque-books/${editingBookId.value}`, null, { params: payload })
    } else {
      await api.post('/cheque-books', null, { params: payload })
    }
    closeModal()
    await fetchData()
  } catch (err) {
    console.error(err)
    alert(err.response?.data?.detail || 'فشلت العملية على دفتر الشيكات')
  } finally {
    saving.value = false
  }
}

const openCreateModal = () => {
  editingBookId.value = null
  newBook.value = emptyBook()
  showAddModal.value = true
}

const openEditModal = (book) => {
  editingBookId.value = book.id
  newBook.value = {
    bank_id: book.bank_id,
    book_name: book.book_name,
    start_number: book.start_number,
    end_number: book.end_number,
  }
  showAddModal.value = true
}

const closeModal = () => {
  showAddModal.value = false
  editingBookId.value = null
  newBook.value = emptyBook()
}

const deleteBook = async (book) => {
  if (!confirm(`تأكيد حذف الدفتر ${book.book_name || '#' + book.id}؟`)) return
  try {
    await api.delete(`/cheque-books/${book.id}`)
    if (selectedBookId.value === book.id) selectedBookId.value = null
    await fetchData()
  } catch (err) {
    console.error(err)
    alert(err.response?.data?.detail || 'فشل حذف دفتر الشيكات')
  }
}

const getBankName = (id) => banks.value.find((b) => b.id === id)?.name || '—'

onMounted(fetchData)
</script>

<style scoped>
select {
  background-image: none;
}
input[type='number']::-webkit-inner-spin-button,
input[type='number']::-webkit-outer-spin-button {
  -webkit-appearance: none;
  margin: 0;
}
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(16, 185, 129, 0.25);
  border-radius: 10px;
}
</style>
