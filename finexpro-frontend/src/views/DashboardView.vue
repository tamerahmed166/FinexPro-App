<template>
  <div class="p-8 lg:p-12 space-y-12 animate-in fade-in duration-1000" dir="rtl">
    
    <!-- Ultra-Premium Dashboard Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-10">
      <div class="space-y-4">
        <div class="flex items-center gap-4">
          <div class="w-2 h-10 bg-gradient-to-b from-emerald-500 to-teal-400 rounded-full shadow-[0_0_15px_rgba(16,185,129,0.5)]"></div>
          <h1 class="text-4xl font-black text-white tracking-tight">لوحة القيادة الذكية</h1>
        </div>
        <div class="flex items-center gap-3 text-slate-500 font-bold">
          <span class="text-emerald-500/80">مرحباً، {{ authStore.user?.username || 'المسؤول التنفيذي' }}</span>
          <span class="w-1 h-1 bg-slate-800 rounded-full"></span>
          <span>آخر تحديث للنظام: {{ currentTime }}</span>
        </div>
      </div>

      <div class="flex items-center gap-4 bg-slate-900/40 backdrop-blur-3xl border border-white/5 p-4 rounded-[2rem] shadow-2xl">
        <div class="flex items-center gap-3 px-6 py-2 bg-emerald-500/10 border border-emerald-500/20 rounded-full text-emerald-400 font-black text-[10px] uppercase tracking-widest animate-pulse">
          <div class="w-2 h-2 bg-emerald-400 rounded-full shadow-[0_0_10px_rgba(52,211,153,0.8)]"></div>
          Live Connection
        </div>
      </div>
    </div>



    <!-- Main KPIs Matrix -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
      <div v-for="s in dashboardStats" :key="s.label" class="group relative overflow-hidden bg-slate-900/40 backdrop-blur-3xl border border-white/5 p-10 rounded-[3rem] hover:bg-slate-900 transition-all duration-700 cursor-default">
        <div class="absolute inset-0 bg-gradient-to-br from-white/[0.03] to-transparent pointer-events-none"></div>
        <div :class="['absolute -right-10 -bottom-10 w-40 h-40 rounded-full blur-[60px] opacity-20 group-hover:opacity-40 transition-all', s.glowClass]"></div>
        <div class="flex items-start justify-between relative z-10 mb-8">
          <div :class="['w-16 h-16 rounded-3xl flex items-center justify-center text-3xl shadow-inner border border-white/5 transition-transform duration-500 group-hover:scale-110', s.colorClass]">
            <div class="w-8 h-8" v-html="s.icon"></div>
          </div>
          <div :class="['px-4 py-2 rounded-xl text-[10px] font-black uppercase tracking-widest', s.badgeClass || 'bg-slate-800/50 text-slate-500']">
            {{ s.trend }}
          </div>
        </div>
        <div class="relative z-10">
          <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest mb-2">{{ s.label }}</p>
          <h3 class="text-3xl font-black text-white tracking-tighter leading-none group-hover:translate-x-2 transition-transform">{{ s.value }}</h3>
        </div>
      </div>
    </div>

    <!-- Analytics & Pulse Grid -->
    <div class="space-y-12">
      <!-- Full-Width Market Trend -->
      <div class="bg-slate-900/40 backdrop-blur-3xl border border-white/5 p-10 rounded-[4rem] relative overflow-hidden flex flex-col group">
        <div class="absolute inset-0 opacity-[0.03] pointer-events-none" style="background-image: radial-gradient(circle at 2px 2px, white 1px, transparent 0); background-size: 30px 30px;"></div>
        <div class="flex items-center justify-between relative z-10 mb-12">
          <div class="space-y-2">
            <h4 class="text-2xl font-black text-white">تحليل التدفقات والنقدية</h4>
            <p class="text-xs font-bold text-slate-500">تمثيل بصري لقيم الشيكات المسجلة حسب تحصيلها وتدفقها المالي</p>
          </div>
          <div class="flex gap-4">
            <div class="flex items-center gap-3 px-6 py-3 bg-slate-950 border border-white/5 rounded-2xl shadow-inner">
               <div class="w-2.5 h-2.5 bg-emerald-500 rounded-full shadow-[0_0_8px_rgba(16,185,129,0.5)]"></div>
               <span class="text-[10px] font-black text-slate-300">مُحَصَّل</span>
            </div>
            <div class="flex items-center gap-3 px-6 py-3 bg-slate-950 border border-white/5 rounded-2xl shadow-inner">
               <div class="w-2.5 h-2.5 bg-amber-500 rounded-full shadow-[0_0_8px_rgba(245,158,11,0.5)]"></div>
               <span class="text-[10px] font-black text-slate-300">مُتعلِّق</span>
            </div>
          </div>
        </div>
        <div class="flex-1 flex items-end justify-between gap-12 px-8 py-8 min-h-[350px] relative z-10">
          <div v-for="bar in barChartData" :key="bar.label" class="flex-1 flex flex-col items-center gap-8 group/bar">
             <div class="w-full relative h-[280px] bg-slate-950/50 rounded-[2.5rem] overflow-hidden border border-white/[0.02] shadow-inner">
                <div 
                  class="absolute bottom-0 left-0 w-full transition-all duration-[1500ms] ease-out shadow-[0_0_40px_rgba(255,255,255,0.05)] bg-gradient-to-t"
                  :class="bar.gradient"
                  :style="{ height: bar.val + '%' }"
                >
                   <div class="absolute top-0 left-0 w-full h-1.5 bg-white/20 blur-[2px]"></div>
                   <div class="absolute inset-0 bg-[linear-gradient(90deg,transparent_0%,rgba(255,255,255,0.05)_50%,transparent_100%)] animate-pulse"></div>
                </div>
             </div>
             <div class="text-center">
               <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.4em] mb-2">{{ bar.label }}</p>
               <p class="text-xl font-black text-white tracking-tight">{{ bar.displayVal }}</p>
             </div>
          </div>
        </div>
      </div>

      <!-- Full-Width Operational Pulse (Vertical List) -->
      <div class="bg-slate-900/40 backdrop-blur-3xl border border-white/5 p-10 rounded-[3rem] relative overflow-hidden group">
        <div class="flex items-center justify-between mb-8 px-4">
          <div class="flex items-center gap-6">
            <h4 class="text-2xl font-black text-white tracking-tight">سجل العمليات الأخير</h4>
            <div class="flex items-center gap-3 px-4 py-1.5 bg-red-500/10 border border-red-500/20 rounded-full">
              <div class="w-1.5 h-1.5 bg-red-500 rounded-full animate-ping"></div>
              <span class="text-[9px] font-black text-red-500 uppercase tracking-widest">Live Feed</span>
            </div>
          </div>
          <button class="px-8 py-3 bg-white/5 border border-white/10 rounded-2xl text-[10px] font-black text-slate-400 hover:text-white hover:bg-white/10 transition-all uppercase tracking-widest">السجل التاريخي الكامل</button>
        </div>
        
        <div class="space-y-4 max-h-[500px] overflow-y-auto custom-scrollbar px-4">
           <div v-for="act in recentActivity" :key="act.id" class="flex items-center gap-6 p-5 rounded-3xl bg-slate-950/40 border border-white/[0.03] hover:bg-slate-900 hover:border-emerald-500/20 transition-all duration-300 group/act shadow-lg">
              <div :class="['w-12 h-12 shrink-0 rounded-2xl flex items-center justify-center border border-white/5 shadow-inner transition-transform group-hover/act:rotate-12', act.color || 'bg-blue-600/10 text-blue-400']">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
              </div>
              
              <div class="flex-1 min-w-0">
                <p class="text-sm font-black text-white leading-relaxed group-hover/act:text-emerald-400 transition-colors">{{ act.description }}</p>
                <div class="flex items-center gap-3 mt-1">
                  <span class="text-[9px] font-black text-slate-600 uppercase tracking-[0.2em]">{{ formatDate(act.time) }}</span>
                </div>
              </div>

              <div class="hidden md:flex items-center gap-2 px-4 py-1.5 bg-slate-900/50 rounded-xl border border-white/5 opacity-0 group-hover/act:opacity-100 transition-opacity">
                <span class="text-[8px] font-black text-slate-500 uppercase">Status: OK</span>
              </div>
           </div>
           
           <div v-if="recentActivity.length === 0" class="flex flex-col items-center justify-center py-20 opacity-30">
              <p class="text-xs font-black text-slate-500 uppercase tracking-widest">لا يوجد عمليات لعرضها حالياً</p>
           </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/store/auth'
import api from '@/core/api/client'

const authStore = useAuthStore()
const rawStats = ref(null)
const recentActivity = ref([])
const currentTime = ref('')

const updateTime = () => {
   currentTime.value = new Intl.DateTimeFormat('ar-EG', { timeStyle: 'short', dateStyle: 'medium' }).format(new Date())
}

const dashboardStats = computed(() => [
  { 
    label: 'سيولة مُدرجة', 
    value: formatCurrency(rawStats.value?.total_amount || 0), 
    trend: 'قيمة إجمالية', 
    colorClass: 'bg-blue-600/10 text-blue-400 border-blue-500/20',
    glowClass: 'bg-blue-600',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/></svg>'
  },
  { 
    label: 'شيكات نشطة', 
    value: formatCurrency(rawStats.value?.pending_amount || 0), 
    trend: 'قيد التحصيل', 
    badgeClass: 'bg-amber-500/10 text-amber-500',
    colorClass: 'bg-amber-600/10 text-amber-400 border-amber-500/20',
    glowClass: 'bg-amber-600',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
  },
  { 
    label: 'قاعدة المستفيدين', 
    value: (rawStats.value?.supplier_count || 0).toString(), 
    trend: 'جهة تجارية', 
    colorClass: 'bg-emerald-600/10 text-emerald-400 border-emerald-500/20',
    glowClass: 'bg-emerald-600',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>'
  },
  { 
    label: 'عمليات مُسددة', 
    value: formatCurrency(rawStats.value?.cleared_amount || 0), 
    trend: 'تأكيد بنكي', 
    badgeClass: 'bg-indigo-500/10 text-indigo-400',
    colorClass: 'bg-indigo-600/10 text-indigo-300 border-indigo-500/20',
    glowClass: 'bg-indigo-600',
    icon: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline></svg>'
  }
])

const barChartData = computed(() => {
   const total = rawStats.value?.total_amount || 1
   return [
      { label: 'إجمالي السيولة', val: 100, displayVal: formatCurrency(rawStats.value?.total_amount || 0), gradient: 'from-blue-600 to-indigo-500' },
      { label: 'تم التحصيل', val: ((rawStats.value?.cleared_amount || 0) / total * 100).toFixed(0), displayVal: formatCurrency(rawStats.value?.cleared_amount || 0), gradient: 'from-emerald-600 to-teal-400' },
      { label: 'في الانتظار', val: ((rawStats.value?.pending_amount || 0) / total * 100).toFixed(0), displayVal: formatCurrency(rawStats.value?.pending_amount || 0), gradient: 'from-amber-600 to-yellow-500' }
   ]
})

const fetchData = async () => {
  try {
    const [statsRes, activityRes] = await Promise.all([
      api.get('/dashboard/stats'),
      api.get('/dashboard/recent-activity')
    ])
    rawStats.value = statsRes.data
    recentActivity.value = activityRes.data
  } catch (error) {
    console.error('Dashboard error:', error)
  }
}

const formatCurrency = (val) => {
  return new Intl.NumberFormat('ar-EG', { maximumFractionDigits: 0 }).format(val) + ' جم'
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return new Intl.DateTimeFormat('ar-EG', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }).format(date)
}

onMounted(() => {
  updateTime()
  fetchData()
  setInterval(updateTime, 60000)
})
</script>

<style scoped>
.shadow-3xl { box-shadow: 0 40px 100px -20px rgba(0,0,0,0.6); }
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.05); border-radius: 10px; }
</style>
