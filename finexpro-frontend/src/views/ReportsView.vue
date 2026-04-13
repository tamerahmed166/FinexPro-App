<template>
  <div class="p-8 space-y-12 animate-in fade-in slide-in-from-bottom-4 duration-1000" dir="rtl">
    <!-- Executive Reports Header -->
    <div class="flex flex-col lg:flex-row lg:items-end justify-between gap-10">
      <div class="space-y-4">
        <div class="flex items-center gap-5">
          <div class="w-16 h-16 bg-gradient-to-br from-indigo-700 to-purple-600 rounded-[2rem] flex items-center justify-center shadow-2xl shadow-indigo-500/30 text-white">
             <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"></path><path d="M22 12A10 10 0 0 0 12 2v10z"></path></svg>
          </div>
          <div>
            <h1 class="text-4xl font-black text-white tracking-tight">البيانات والتقارير المالية</h1>
            <p class="text-slate-500 font-bold text-sm tracking-wide mt-1 uppercase">Financial Intelligence & Executive Reporting Dashboard</p>
          </div>
        </div>
      </div>

      <div class="flex items-center gap-4">
         <div class="bg-slate-900 border border-slate-800 p-2 rounded-[2rem] flex gap-2">
            <button class="px-8 py-3 bg-slate-800 text-white font-black text-xs rounded-[1.5rem] shadow-sm">ملخص عام</button>
            <button class="px-8 py-3 text-slate-500 hover:text-white font-bold text-xs rounded-[1.5rem] transition-all">تحليل البنوك</button>
            <button class="px-8 py-3 text-slate-500 hover:text-white font-bold text-xs rounded-[1.5rem] transition-all">تحليل الموردين</button>
         </div>
         <button class="w-14 h-14 bg-slate-900 border border-slate-800 rounded-[1.5rem] flex items-center justify-center text-slate-400 hover:text-white transition-all">
            <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>
         </button>
      </div>
    </div>

    <!-- Tier 1: Real-time Fiscal Metrics -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
       <div v-for="stat in snapshotStats" :key="stat.label" class="bg-[#111827] border border-slate-800 p-8 rounded-[3rem] relative overflow-hidden group hover:border-indigo-500/30 transition-all duration-500">
          <div :class="['absolute -right-16 -bottom-16 w-48 h-48 rounded-full blur-[80px] opacity-10 transition-all group-hover:opacity-20', stat.color]"></div>
          
          <div class="flex items-center justify-between mb-8 relative z-10">
             <div :class="['w-14 h-14 rounded-2xl flex items-center justify-center shadow-xl transition-all group-hover:scale-110', stat.iconBg, stat.iconColor]">
                <svg v-html="stat.icon" class="w-7 h-7" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
             </div>
             <div class="flex items-center gap-1.5 px-3 py-1 bg-slate-950 border border-slate-800 rounded-full">
                <svg xmlns="http://www.w3.org/2000/svg" class="w-3 h-3 text-emerald-500" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"></polyline><polyline points="17 6 23 6 23 12"></polyline></svg>
                <span class="text-[9px] font-black text-emerald-500 uppercase">Live Data</span>
             </div>
          </div>

          <div class="space-y-2 relative z-10">
             <p class="text-[10px] font-black text-slate-500 uppercase tracking-[0.2em]">{{ stat.label }}</p>
             <div class="flex items-end gap-2">
                <p class="text-4xl font-black text-white tracking-tighter">{{ stat.value }}</p>
                <span class="text-xs font-bold text-slate-600 mb-1">EGP</span>
             </div>
             <p class="text-[10px] font-bold text-slate-500 inline-flex items-center gap-2">
                <span class="w-1.5 h-1.5 rounded-full bg-slate-700"></span>
                {{ stat.subValue }}
             </p>
          </div>
       </div>
    </div>

    <!-- Tier 2: Analytical Hub & Operational Flux -->
    <div class="grid grid-cols-1 xl:grid-cols-3 gap-10">
       <!-- Operational Flux (Recent Activity Hub) -->
       <div class="xl:col-span-2 space-y-8 bg-slate-900/30 border border-slate-800/80 p-10 rounded-[4rem] relative overflow-hidden">
          <div class="absolute top-0 right-0 w-96 h-96 bg-indigo-600/5 rounded-full blur-[100px] pointer-events-none"></div>

          <div class="flex items-center justify-between mb-4 relative z-10">
             <div>
                <h3 class="text-2xl font-black text-white">آخر الحركات المالية الموثقة</h3>
                <p class="text-xs font-bold text-slate-500 mt-1">تتبع الوقت الفعلي لعمليات إصدار وصرف الشيكات.</p>
             </div>
             <BaseButton class="!py-3 !px-6 !text-[10px] !rounded-2xl">تحديث السجل</BaseButton>
          </div>

          <div class="space-y-4 relative z-10">
             <div v-for="i in 5" :key="i" class="flex items-center gap-6 p-6 bg-slate-950/50 border border-slate-800 rounded-[2rem] hover:bg-slate-900 transition-colors group/row">
                <div class="w-14 h-14 rounded-2xl bg-slate-900 border border-slate-800 flex items-center justify-center flex-shrink-0 group-hover/row:border-indigo-500/30 transition-all font-black text-slate-500">
                   {{ i }}
                </div>
                <div class="flex-1 min-w-0">
                   <div class="flex justify-between items-start mb-1">
                      <h4 class="text-sm font-black text-white truncate">إصدار شيك - مؤسسة الأفق للبرمجيات</h4>
                      <span class="text-xs font-black text-indigo-500">142,500.00 EGP</span>
                   </div>
                   <div class="flex items-center gap-4 text-[10px] font-bold text-slate-500 uppercase tracking-widest">
                      <span class="flex items-center gap-1.5"><svg xmlns="http://www.w3.org/2000/svg" class="w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><rect x="3" y="4" width="18" height="16" rx="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line><line x1="3" y1="10" x2="21" y2="10"></line></svg> 12 / 04 / 2026</span>
                      <span class="flex items-center gap-1.5"><svg xmlns="http://www.w3.org/2000/svg" class="w-3 h-3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path></svg> البنك الأهلي المصري</span>
                   </div>
                </div>
                <div class="hidden md:flex gap-2">
                   <div class="px-4 py-1.5 bg-emerald-500/10 text-emerald-500 border border-emerald-500/20 rounded-xl text-[9px] font-black uppercase tracking-widest">مرحل</div>
                </div>
             </div>
          </div>
       </div>

       <!-- Analytical Categories (Menu Hub) -->
       <div class="space-y-8">
          <div class="space-y-6">
             <div class="flex items-center justify-between px-2">
                <h3 class="text-[10px] font-black text-slate-500 uppercase tracking-[0.3em]">التقارير التفصيلية</h3>
                <span class="text-[10px] font-black text-indigo-500 cursor-pointer hover:underline">عرض الكل</span>
             </div>
             
             <div class="grid grid-cols-1 gap-5">
                <div v-for="report in analyticalReports" :key="report.title" class="group bg-[#111827] border border-slate-800 p-7 rounded-[2.5rem] hover:bg-slate-900 transition-all cursor-pointer">
                   <div class="flex items-center gap-6">
                      <div :class="['w-16 h-16 rounded-[1.5rem] flex items-center justify-center shadow-lg transition-all group-hover:scale-110', report.iconBox]">
                         <svg v-html="report.icon" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
                      </div>
                      <div class="space-y-1">
                         <h4 class="text-md font-black text-white group-hover:text-indigo-400 transition-colors">{{ report.title }}</h4>
                         <p class="text-[10px] font-medium text-slate-500 uppercase tracking-widest">{{ report.subtitle || 'Executive View' }}</p>
                      </div>
                      <div class="mr-auto">
                        <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5 text-slate-700 group-hover:text-white transition-colors" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="15 18 9 12 15 6"></polyline></svg>
                      </div>
                   </div>
                </div>
             </div>
          </div>

          <!-- Master Intelligence Card -->
          <div class="bg-gradient-to-br from-indigo-900/40 to-slate-900 border border-indigo-500/20 p-10 rounded-[3.5rem] space-y-8 relative overflow-hidden group">
             <div class="absolute top-0 right-0 w-64 h-64 bg-indigo-500/10 rounded-full blur-[60px] pointer-events-none group-hover:bg-indigo-500/20 transition-all"></div>
             
             <div class="relative z-10">
                <p class="text-[10px] font-black text-indigo-400 uppercase tracking-widest mb-2">إجمالي التدفق النقدي</p>
                <h4 class="text-3xl font-black text-white mb-6">Cashflow Health</h4>
                
                <div class="space-y-6">
                   <div class="space-y-3">
                      <div class="flex justify-between text-[10px] font-black">
                         <span class="text-slate-400 uppercase">معدل السيولة المتاح</span>
                         <span class="text-emerald-500">72%</span>
                      </div>
                      <div class="h-2.5 bg-slate-950 rounded-full overflow-hidden p-0.5">
                         <div class="h-full bg-indigo-500 rounded-full shadow-[0_0_15px_rgba(99,102,241,0.5)]" style="width: 72%"></div>
                      </div>
                   </div>
                   <div class="space-y-3">
                      <div class="flex justify-between text-[10px] font-black">
                         <span class="text-slate-400 uppercase">المدفوعات المجدولة</span>
                         <span class="text-blue-500">28%</span>
                      </div>
                      <div class="h-2.5 bg-slate-950 rounded-full overflow-hidden p-0.5">
                         <div class="h-full bg-slate-700 rounded-full" style="width: 28%"></div>
                      </div>
                   </div>
                </div>
             </div>
             
             <p class="text-[10px] text-slate-500 font-bold leading-relaxed relative z-10 italic">تعتمد هذه البيانات على متوسطات الحركة المالية لآخر 30 يوم عمل بنكي موثق بالنظام.</p>
          </div>
       </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import BaseButton from '../components/common/BaseButton.vue'

const snapshotStats = ref([
  { 
    label: 'الالتزامات الكلية', 
    value: '4,280K', 
    subValue: 'زيادة 4% عن الشهر الفائت', 
    color: 'bg-indigo-500',
    iconBg: 'bg-indigo-500/10',
    iconColor: 'text-indigo-500',
    icon: '<rect x="3" y="4" width="18" height="16" rx="2"></rect><line x1="3" y1="10" x2="21" y2="10"></line>'
  },
  { 
    label: 'عمليات معلقة', 
    value: '1,120K', 
    subValue: '14 معاملة بانتظار الصرف', 
    color: 'bg-blue-500',
    iconBg: 'bg-blue-500/10',
    iconColor: 'text-blue-500',
    icon: '<circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>'
  },
  { 
    label: 'إجمالي المسدد', 
    value: '3,160K', 
    subValue: 'أداء مالي مستدام وفعال', 
    color: 'bg-emerald-500',
    iconBg: 'bg-emerald-500/10',
    iconColor: 'text-emerald-500',
    icon: '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>'
  },
  { 
    label: 'معاملات مرفوضة', 
    value: '15.2K', 
    subValue: 'أقل بنسبة 60% من الربع السنوي', 
    color: 'bg-rose-500',
    iconBg: 'bg-rose-500/10',
    iconColor: 'text-rose-500',
    icon: '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>'
  }
])

const analyticalReports = ref([
  {
    title: 'مراكز ديون الموردين',
    subtitle: 'Supplier Debt Exposure',
    iconBox: 'bg-blue-600/10 text-blue-500 border border-blue-500/20',
    icon: '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle>'
  },
  {
    title: 'تقرير السيولة البنكية',
    subtitle: 'Bank Liquidity Assets',
    iconBox: 'bg-indigo-600/10 text-indigo-500 border border-indigo-500/20',
    icon: '<path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path>'
  },
  {
    title: 'توقعات الاستحقاق',
    subtitle: 'Maturity Projections',
    iconBox: 'bg-purple-600/10 text-purple-500 border border-purple-500/20',
    icon: '<rect x="3" y="4" width="18" height="16" rx="2"></rect><line x1="16" y1="2" x2="16" y2="6"></line><line x1="8" y1="2" x2="8" y2="6"></line>'
  }
])
</script>

<style scoped>
</style>
