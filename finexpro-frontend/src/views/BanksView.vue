<template>
  <div class="p-8 lg:p-12 animate-in fade-in slide-in-from-top-4 duration-1000" :dir="dir">
    <!-- Header + Toolbar -->
    <div class="space-y-6 border-b border-slate-200 dark:border-white/5 pb-8">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-8">
        <div class="space-y-4">
          <div class="flex items-center gap-6">
            <div class="w-16 h-16 bg-gradient-to-br from-indigo-600 to-blue-600 rounded-[2rem] flex items-center justify-center text-white shadow-2xl shadow-indigo-500/30">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path></svg>
            </div>
            <div>
              <h1 class="text-4xl sm:text-5xl font-black text-page-title tracking-tight">إدارة البنوك والخزينة</h1>
              <p class="text-indigo-600/90 dark:text-indigo-400/80 font-black text-sm tracking-[0.2em] sm:tracking-[0.3em] mt-2 uppercase">Corporate Treasury Management Hub</p>
            </div>
          </div>
        </div>

        <div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 flex-wrap justify-end">
          <div class="bg-slate-100 border border-slate-200 dark:bg-slate-900 dark:border-white/5 px-4 py-2 rounded-2xl flex items-center gap-3">
            <span class="text-[10px] font-black text-slate-500 uppercase tracking-widest">بنوك مسجلة</span>
            <span class="text-xl font-black text-slate-900 dark:text-white tabular-nums">{{ banks.length }}</span>
          </div>
          <BaseButton v-if="canManage" class="!py-4 !px-8 !rounded-3xl shadow-2xl shadow-indigo-600/10" @click="showAddModal = true">
            إضافة بنك جديد
          </BaseButton>
        </div>
      </div>

      <div class="flex flex-col md:flex-row items-center gap-4">
        <div class="relative flex-1 group w-full">
          <svg xmlns="http://www.w3.org/2000/svg" class="absolute right-6 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 group-focus-within:text-indigo-500 transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>
          <input
            v-model="searchQuery"
            type="text"
            placeholder="ابحث بالاسم أو كود البنك..."
            class="w-full bg-white border border-slate-200 rounded-2xl pr-14 pl-6 py-4 text-sm font-bold text-slate-900 outline-none focus:border-indigo-500/50 transition-all shadow-inner placeholder:text-slate-500 dark:bg-slate-950/50 dark:border-white/5 dark:text-white dark:placeholder:text-slate-700"
          >
        </div>
        <div class="flex items-center gap-3 w-full md:w-auto">
          <div class="relative">
            <select
              v-model="filterMode"
              class="bg-white border border-slate-200 rounded-2xl pl-12 pr-6 py-4 text-[10px] font-black text-slate-600 uppercase tracking-widest outline-none focus:border-indigo-500/50 appearance-none cursor-pointer hover:text-slate-900 transition-colors dark:bg-slate-950 dark:border-white/5 dark:text-slate-400 dark:hover:text-white min-w-[10rem]"
            >
              <option value="all">كل البنوك</option>
              <option value="with_templates">بقوالب جاهزة</option>
              <option value="no_templates">بدون قوالب</option>
            </select>
            <svg xmlns="http://www.w3.org/2000/svg" class="absolute left-4 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-600 pointer-events-none" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="6 9 12 15 18 9"></polyline></svg>
          </div>
          <BaseButton variant="secondary" class="!w-12 !h-12 !p-0 !rounded-2xl flex items-center justify-center" type="button">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
          </BaseButton>
        </div>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      :message="isPlatformAdmin
        ? 'حساب مدير المنصة لا يعدّل بيانات الشركات من هنا. سجّل الدخول بحساب شركة (مدير نظام أو مدير) لإضافة البنوك.'
        : 'وضع القراءة فقط: يمكنك استعراض البنوك، لكن إضافة أو تعديل إعدادات البنوك تتطلب صلاحية أعلى.'"
    />

    <!-- يسار: تفاصيل البنك — يمين: قائمة البنوك -->
    <div class="mt-10 grid grid-cols-1 lg:grid-cols-12 gap-6 lg:gap-8 items-stretch min-h-[520px] [direction:ltr]">
      <section :dir="dir" class="order-2 lg:order-none lg:col-span-8 xl:col-span-9 flex flex-col min-h-0">
        <div class="flex flex-col gap-4 flex-1 min-h-0">
          <template v-if="currentBank">
            <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-200 dark:border-white/5 shrink-0">
              <div class="min-w-0">
                <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">البنك المحدد</p>
                <p class="text-xl sm:text-2xl font-black text-slate-900 dark:text-white truncate">{{ currentBank.name }}</p>
                <p class="text-xs font-bold text-slate-500 mt-1">
                  <span class="text-slate-600 dark:text-slate-400">الكود:</span> {{ currentBank.code || '—' }}
                  <span class="mx-2 text-slate-300">•</span>
                  <span class="text-slate-600 dark:text-slate-400">قوالب شيكات:</span>
                  <span class="text-indigo-600 dark:text-indigo-400">{{ templateCount(currentBank) }}</span>
                </p>
              </div>
              <div class="flex flex-wrap items-center gap-3 shrink-0">
                <button
                  v-if="canManage"
                  type="button"
                  class="inline-flex items-center justify-center gap-2.5 px-8 py-4 rounded-2xl text-base font-black tracking-wide text-white bg-gradient-to-l from-indigo-700 via-slate-900 to-slate-900 dark:from-indigo-600 dark:via-slate-900 dark:to-indigo-950 shadow-xl shadow-indigo-500/25 border border-indigo-500/30 hover:brightness-110 active:scale-[0.99] transition-all"
                  @click="openStudio(currentBank)"
                >
                  <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6 shrink-0 opacity-90" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 20h9"></path><path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path></svg>
                  استوديو القوالب
                </button>
                <button
                  v-if="canManage"
                  type="button"
                  class="px-6 py-3 rounded-xl text-sm font-black bg-rose-500/10 text-rose-600 border border-rose-500/20 hover:bg-rose-500/20 transition-all"
                  @click="removeBank(currentBank)"
                >
                  حذف البنك
                </button>
              </div>
            </div>

            <BankLedger :key="selectedBankId" :bank-id="selectedBankId" :can-manage="canManage" class="flex-1 min-h-0" />
          </template>

          <div
            v-else
            class="flex-1 flex flex-col items-center justify-center rounded-[2rem] border border-dashed border-slate-200 dark:border-white/10 bg-slate-50/50 dark:bg-slate-900/20 min-h-[320px] p-10 text-center"
          >
            <p class="text-lg font-black text-slate-600 dark:text-slate-400">اختر بنكاً من القائمة لعرض التفاصيل والوصول إلى الاستوديو</p>
            <p v-if="!filteredBanks.length && !loading" class="text-sm font-bold text-slate-500 mt-3">لا توجد نتائج مطابقة أو لا يوجد بنوك بعد.</p>
          </div>
        </div>
      </section>

      <aside :dir="dir" class="order-1 lg:order-none lg:col-span-4 xl:col-span-3 flex flex-col min-h-0 lg:max-h-[min(88vh,calc(100vh-10rem))] lg:sticky lg:top-6">
        <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.25em] px-2 mb-3 shrink-0">قائمة البنوك</p>
        <BaseCard class="!p-0 flex-1 flex flex-col min-h-0 overflow-hidden border-slate-200/90 dark:border-white/10 shadow-lg">
          <div v-if="loading" class="p-10 text-center text-sm font-bold text-slate-500">جاري التحميل...</div>
          <div v-else class="flex-1 overflow-y-auto custom-scrollbar min-h-0">
            <button
              v-for="b in filteredBanks"
              :key="b.id"
              type="button"
              class="w-full text-right px-4 py-4 border-b border-slate-100 dark:border-white/5 transition-all flex items-start gap-3 hover:bg-indigo-500/[0.06] dark:hover:bg-indigo-600/[0.03]"
              :class="selectedBankId === b.id ? 'bg-indigo-100/80 dark:bg-indigo-600/20 border-indigo-200/50 dark:border-indigo-500/30' : ''"
              @click="selectBank(b)"
            >
              <span class="w-11 h-11 rounded-xl bg-slate-100 border border-slate-200 flex items-center justify-center text-indigo-600 font-black text-lg shrink-0 dark:bg-slate-950 dark:border-white/5 dark:text-indigo-400">
                {{ (b.name || '?').charAt(0) }}
              </span>
              <span class="flex-1 min-w-0">
                <span class="block text-sm font-black text-slate-900 dark:text-white leading-snug">{{ b.name }}</span>
                <span class="block text-[10px] font-bold text-slate-500 mt-1 truncate">{{ b.code || '—' }}</span>
                <span class="inline-flex mt-2 px-2.5 py-1 rounded-lg text-[9px] font-black border uppercase tracking-wider bg-emerald-500/5 text-emerald-600 border-emerald-500/10">
                  {{ templateCount(b) }} قالب
                </span>
              </span>
            </button>
            <p v-if="!filteredBanks.length" class="p-8 text-center text-sm font-bold text-slate-500">لا توجد نتائج مطابقة.</p>
          </div>
        </BaseCard>
      </aside>
    </div>

    <BaseModal v-if="canManage" :show="showAddModal" title="إضافة كيان مصرفي" @close="showAddModal = false">
      <div class="space-y-10">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-10">
          <BaseInput v-model="newBank.name" label="اسم المؤسسة البنكية" placeholder="مثال: البنك العربي" />
          <BaseInput v-model="newBank.code" label="كود التعريف (Bank Code)" placeholder="ABC-01" class="tracking-widest" />
        </div>

        <div class="flex flex-col gap-4 pt-6 border-t border-white/5">
          <BaseButton :disabled="saving" class="w-full !py-6 !rounded-[2.5rem] shadow-2xl shadow-blue-600/20" @click="saveBank">
            <template #icon>
              <svg v-if="saving" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
              <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
            </template>
            إضافة وتنشيط الحساب
          </BaseButton>
          <button type="button" class="py-5 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-slate-900 dark:hover:text-white transition-colors" @click="showAddModal = false">إلغاء العملية</button>
        </div>
      </div>
    </BaseModal>

    <ChequeStudio v-if="studioOpen && studioBank" :bank="studioBank" @close="closeStudio" @refresh="fetchBanks" />
  </div>
</template>

<script setup>
import { computed, ref, watch, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import BankLedger from '@/components/banks/BankLedger.vue'
import ChequeStudio from '@/components/banks/ChequeStudio.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useCompanyCanManage } from '@/composables/useCompanyCanManage'

const { dir } = useLocaleDir()
const { canManage, isPlatformAdmin } = useCompanyCanManage()
const banks = ref([])
const loading = ref(false)
const searchQuery = ref('')
const filterMode = ref('all')
const showAddModal = ref(false)
const studioOpen = ref(false)
const studioBank = ref(null)
const selectedBankId = ref(null)
const saving = ref(false)
const newBank = ref({
  name: '',
  code: '',
  templates: [],
})

function templateCountRaw(b) {
  if (!b?.templates || !Array.isArray(b.templates)) return 0
  return b.templates.length
}

const filteredBanks = computed(() => {
  let list = banks.value
  if (filterMode.value === 'with_templates') {
    list = list.filter((b) => templateCountRaw(b) > 0)
  } else if (filterMode.value === 'no_templates') {
    list = list.filter((b) => templateCountRaw(b) === 0)
  }
  if (!searchQuery.value.trim()) return list
  const q = searchQuery.value.toLowerCase()
  return list.filter((b) => (b.name || '').toLowerCase().includes(q) || (b.code || '').toLowerCase().includes(q))
})

const currentBank = computed(() => banks.value.find((b) => b.id === selectedBankId.value) || null)

function templateCount(b) {
  return templateCountRaw(b)
}

function selectBank(b) {
  selectedBankId.value = b.id
}

function openStudio(bank) {
  studioBank.value = bank
  studioOpen.value = true
}

function closeStudio() {
  studioOpen.value = false
  studioBank.value = null
}

async function fetchBanks() {
  loading.value = true
  try {
    const res = await api.get('/banks')
    banks.value = res.data
    const list = filteredBanks.value
    const stillSelected = list.some((b) => b.id === selectedBankId.value)
    if (!stillSelected) {
      selectedBankId.value = list.length ? list[0].id : null
    }
    if (studioOpen.value && studioBank.value?.id) {
      const fresh = banks.value.find((b) => b.id === studioBank.value.id)
      if (fresh) studioBank.value = fresh
    }
  } catch (err) {
    console.error('Fetch banks error:', err)
  } finally {
    loading.value = false
  }
}

async function saveBank() {
  if (!newBank.value.name) return
  saving.value = true
  try {
    await api.post('/banks', null, { params: { name: newBank.value.name, code: newBank.value.code } })
    await fetchBanks()
    showAddModal.value = false
    newBank.value = { name: '', code: '', templates: [] }
  } catch (err) {
    console.error('Save bank error:', err)
    alert(err.response?.data?.detail || 'فشل حفظ البنك')
  } finally {
    saving.value = false
  }
}

async function removeBank(b) {
  if (!confirm(`تأكيد حذف البنك «${b.name}»؟`)) return
  try {
    await api.delete(`/banks/${b.id}`)
    await fetchBanks()
  } catch (err) {
    alert(err.response?.data?.detail || 'تعذر الحذف — قد يكون البنك مرتبطاً بدفاتر أو شيكات.')
  }
}

watch(
  filteredBanks,
  (list) => {
    if (!list.length) {
      selectedBankId.value = null
      return
    }
    if (selectedBankId.value != null && !list.some((b) => b.id === selectedBankId.value)) {
      selectedBankId.value = list[0].id
    }
  },
  { flush: 'post' },
)

onMounted(fetchBanks)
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
