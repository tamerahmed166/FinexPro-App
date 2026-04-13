<template>
  <div class="p-8 lg:p-12 space-y-12 animate-in fade-in slide-in-from-top-4 duration-1000" dir="rtl">
    <!-- Treasury Performance Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-10 border-b border-white/5 pb-12">
      <div class="space-y-6">
        <div class="flex items-center gap-6">
          <div class="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2rem] flex items-center justify-center text-white shadow-2xl shadow-blue-500/30 transform hover:rotate-6 transition-transform">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path></svg>
          </div>
          <div>
            <h1 class="text-5xl font-black text-white tracking-tight">إدارة البنوك والخزينة</h1>
            <p class="text-blue-500/70 font-black text-sm tracking-[0.3em] mt-3 uppercase">Corporate Treasury Management Hub</p>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-4">
         <div class="bg-slate-900 border border-white/5 p-2 rounded-[2.5rem] flex items-center gap-2">
            <div class="px-8 py-3 bg-blue-600 text-white font-black text-[10px] rounded-[1.8rem] shadow-xl shadow-blue-600/20 uppercase tracking-widest">Global Liquidity</div>
            <span class="px-6 text-xl font-black text-white">4.2M <span class="text-[10px] text-slate-500 font-bold ml-2">EGP</span></span>
         </div>
         <BaseButton v-if="canManage" @click="showAddModal = true" class="!py-4 !px-8 !rounded-3xl shadow-2xl shadow-blue-600/10">إضافة بنك جديد</BaseButton>
      </div>
    </div>

    <ReadOnlyNotice
      v-if="!canManage"
      message="وضع القراءة فقط: يمكنك استعراض البنوك، لكن إضافة أو تعديل إعدادات البنوك تتطلب صلاحية أعلى."
    />

    <!-- Live Banks Visual Grid -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-10">
      <BaseCard v-for="bank in banks" :key="bank.id" :padding="false" class="group cursor-pointer hover:border-blue-500/30 transition-all border-slate-900">
        <div class="p-10 space-y-8">
           <div class="flex items-start justify-between">
              <div class="w-14 h-14 bg-slate-950 border border-slate-800 rounded-2xl flex items-center justify-center text-blue-500 shadow-inner group-hover:scale-110 transition-transform">
                 <span class="text-2xl font-black">{{ bank.name.substring(0, 1) }}</span>
              </div>
              <div class="px-4 py-1.5 bg-emerald-500/5 border border-emerald-500/10 rounded-full text-emerald-500 text-[9px] font-black uppercase tracking-widest">Active</div>
           </div>

           <div>
              <h3 class="text-2xl font-black text-white group-hover:text-blue-400 transition-colors">{{ bank.name }}</h3>
              <p class="text-slate-500 font-bold text-xs uppercase tracking-widest mt-1">{{ bank.code }}</p>
           </div>

           <!-- Utilization Bar -->
           <div class="space-y-4">
              <div class="flex justify-between text-[9px] font-black text-slate-500 uppercase tracking-widest">
                 <span>Utilization</span>
                 <span class="text-white">65%</span>
              </div>
              <div class="h-1.5 bg-slate-950 rounded-full overflow-hidden border border-white/5">
                 <div class="h-full bg-gradient-to-r from-blue-600 to-indigo-500 w-[65%] rounded-full shadow-[0_0_15px_rgba(37,99,235,0.4)]"></div>
              </div>
           </div>

           <div class="flex items-center gap-4 pt-4">
              <BaseButton v-if="canManage" variant="secondary" @click="openStudio(bank)" class="w-full !rounded-2xl !py-3 !text-[9px] font-black uppercase tracking-widest bg-slate-950 hover:bg-slate-900">
                 Studio Access
              </BaseButton>
           </div>
        </div>
        
        <!-- Hover Overlay -->
        <div class="absolute inset-x-0 bottom-0 h-1 bg-blue-600 transform scale-x-0 group-hover:scale-x-100 transition-transform duration-500"></div>
      </BaseCard>
    </div>

    <!-- Reusable UI Modal & Input System -->
    <BaseModal v-if="canManage" :show="showAddModal" title="إضافة كيان مصرفي" @close="showAddModal = false">
       <div class="space-y-10">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-10">
             <BaseInput 
               v-model="newBank.name" 
               label="اسم المؤسسة البنكية"
               placeholder="مثال: البنك العربي"
             />
             <BaseInput 
               v-model="newBank.code" 
               label="كود التعريف (Bank Code)"
               placeholder="ABC-01"
               class="tracking-widest"
             />
          </div>

          <div class="flex flex-col gap-4 pt-6 border-t border-white/5">
             <BaseButton :disabled="saving" @click="saveBank" class="w-full !py-6 !rounded-[2.5rem] shadow-2xl shadow-blue-600/20">
                <template #icon>
                   <svg v-if="saving" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
                   <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
                </template>
                إضافة وتنشيط الحساب
             </BaseButton>
             <button @click="showAddModal = false" class="py-5 text-[10px] font-black text-slate-500 uppercase tracking-widest hover:text-white transition-colors">إلغاء العملية</button>
          </div>
       </div>
    </BaseModal>

    <!-- Studio Overlay -->
    <ChequeStudio v-if="studioOpen" :bank="selectedBank" @close="studioOpen = false" @refresh="fetchBanks" />
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseModal from '@/components/ui/BaseModal.vue'
import BaseCard from '@/components/ui/BaseCard.vue'
import ChequeStudio from '@/components/banks/ChequeStudio.vue'
import ReadOnlyNotice from '@/components/common/ReadOnlyNotice.vue'
import api from '@/core/api/client'
import { useAuthStore } from '@/store/auth'

const banks = ref([])
const showAddModal = ref(false)
const studioOpen = ref(false)
const selectedBank = ref(null)
const saving = ref(false)
const authStore = useAuthStore()
const canManage = computed(() => ['admin', 'manager'].includes((authStore.user?.role || '').toLowerCase()))

const newBank = ref({
  name: '',
  code: '',
  templates: [] 
})

const fetchBanks = async () => {
  try {
    const res = await api.get('/banks')
    banks.value = res.data
  } catch (err) {
    console.error('Fetch banks error:', err)
  }
}

const saveBank = async () => {
  if (!newBank.value.name) return
  saving.value = true
  try {
    await api.post('/banks', null, { params: { name: newBank.value.name, code: newBank.value.code } })
    await fetchBanks()
    showAddModal.value = false
    newBank.value = { name: '', code: '', templates: [] }
  } catch (err) {
    console.error('Save bank error:', err)
  } finally {
    saving.value = false
  }
}

const openStudio = (bank) => {
  selectedBank.value = bank
  studioOpen.value = true
}

onMounted(fetchBanks)
</script>
