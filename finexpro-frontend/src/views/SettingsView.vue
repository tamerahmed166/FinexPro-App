<template>
  <div class="p-8 space-y-12 animate-in fade-in slide-in-from-top-4 duration-1000" dir="rtl">
    <!-- Professional Settings Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-10 border-b border-slate-800/50 pb-10">
      <div class="space-y-4">
        <div class="flex items-center gap-5">
           <div class="w-14 h-14 bg-slate-900 border border-slate-800 rounded-[2rem] flex items-center justify-center text-blue-500 shadow-2xl shadow-blue-500/10">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path></svg>
           </div>
           <div>
              <h1 class="text-4xl font-black text-white tracking-tight">إعدادات النظام</h1>
              <p class="text-slate-500 font-bold text-sm tracking-wide mt-1 uppercase">Platform Configuration & Access Control</p>
           </div>
        </div>
      </div>

      <!-- Tab Navigation (From Side Layout) -->
      <div class="flex flex-wrap items-center gap-3 bg-slate-900/40 border border-slate-800 p-2 rounded-[2.5rem] overflow-x-auto custom-scrollbar no-scrollbar">
         <button 
           v-for="tab in tabs" 
           :key="tab.id"
           @click="activeTab = tab.id"
           :class="[
             'px-8 py-3.5 rounded-[1.8rem] text-xs font-black transition-all duration-500 whitespace-nowrap',
             activeTab === tab.id ? 'bg-blue-600 text-white shadow-xl shadow-blue-600/20' : 'text-slate-500 hover:text-white hover:bg-slate-800'
           ]"
         >
           {{ tab.name }}
         </button>
      </div>
    </div>

    <!-- Dynamic Content Area -->
    <div class="animate-in fade-in slide-in-from-bottom-2 duration-500">
      
      <!-- Users Tab (Image 0) -->
      <div v-if="activeTab === 'users'" class="space-y-8">
         <div class="flex items-center justify-between">
            <h3 class="text-2xl font-black text-white tracking-tight">المستخدمون النشطون</h3>
            <BaseButton variant="primary" class="!py-4 !px-8 !rounded-2xl shadow-lg shadow-blue-600/20 text-xs">إضافة مستخدم جديد</BaseButton>
         </div>
         
         <div class="bg-slate-900/40 border border-slate-800 rounded-[3rem] overflow-hidden">
            <table class="w-full text-right">
               <thead>
                  <tr class="bg-slate-950/80 border-b border-slate-800">
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest">اسم الدخول</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest">الاسم الكامل</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest">البريد</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الدور</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الحالة</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">آخر دخول</th>
                     <th class="p-8 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الإجراءات</th>
                  </tr>
               </thead>
               <tbody class="divide-y divide-slate-800/50">
                  <tr v-for="user in users" :key="user.id" class="group hover:bg-white/5 transition-colors">
                     <td class="p-8">
                        <span class="text-sm font-black text-white">{{ user.username }}</span>
                     </td>
                     <td class="p-8">
                        <span class="text-sm font-bold text-slate-400">{{ user.full_name }}</span>
                     </td>
                     <td class="p-8">
                        <span class="text-xs font-bold text-slate-500">{{ user.email || '—' }}</span>
                     </td>
                     <td class="p-8 text-center">
                        <div :class="['inline-flex px-4 py-2 bg-slate-950 border border-slate-800 rounded-xl', user.role === 'مدير النظام' ? 'opacity-50' : '']">
                           <select :disabled="user.role === 'مدير النظام'" class="bg-transparent text-xs font-black text-blue-500 outline-none appearance-none cursor-pointer disabled:cursor-not-allowed">
                              <option :selected="user.role === 'مدير النظام'">مدير النظام</option>
                              <option :selected="user.role === 'مدير'">مدير</option>
                              <option :selected="user.role === 'محاسب'">محاسب</option>
                           </select>
                        </div>
                     </td>
                     <td class="p-8 text-center">
                        <div class="inline-flex items-center gap-2 px-4 py-2 bg-emerald-500/5 border border-emerald-500/10 rounded-xl text-emerald-500 text-[10px] font-black">
                           <div class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse"></div>
                           <span>نشط</span>
                        </div>
                     </td>
                     <td class="p-8 text-center">
                        <span class="text-[10px] font-bold text-slate-500 italic">{{ user.last_login }}</span>
                     </td>
                     <td class="p-8 text-center">
                        <div v-if="user.role !== 'مدير النظام'" class="flex items-center justify-center gap-3">
                           <button class="text-[10px] font-black text-slate-400 hover:text-blue-500 transition-colors">تعديل</button>
                           <button class="text-[10px] font-black text-slate-400 hover:text-amber-500 transition-colors">إعادة تعيين</button>
                           <button class="text-[10px] font-black text-rose-500/50 hover:text-rose-500 transition-colors">حذف</button>
                        </div>
                        <div v-else class="text-[10px] font-black text-slate-600 uppercase tracking-widest">محساب محمي</div>
                     </td>
                  </tr>
               </tbody>
            </table>
         </div>
      </div>

      <!-- Permissions Tab (Image 1) -->
      <div v-if="activeTab === 'permissions'" class="space-y-10">
         <div class="flex flex-col gap-2">
            <h3 class="text-2xl font-black text-white tracking-tight">الأدوار والصلاحيات</h3>
            <p class="text-xs font-bold text-slate-500">حدد مصفوفة الصلاحيات لكل دور وظيفي داخل النظام لضمان أمان البيانات.</p>
         </div>

         <div class="bg-slate-900 border border-slate-800 rounded-[3rem] overflow-hidden shadow-2xl">
            <table class="w-full text-center border-collapse">
               <thead>
                  <tr class="bg-slate-950 border-b border-slate-800">
                     <th class="p-10 text-right text-[10px] font-black text-slate-300 uppercase tracking-widest">صلاحية النظام</th>
                     <th v-for="role in roles" :key="role" class="p-10 text-[10px] font-black text-slate-500 uppercase tracking-widest">{{ role }}</th>
                  </tr>
               </thead>
               <tbody class="divide-y divide-slate-800/40">
                  <template v-for="section in permissionMatrix" :key="section.header">
                     <tr class="bg-slate-900/50">
                        <td colspan="5" class="p-4 px-10 text-right text-[10px] font-black text-indigo-500 uppercase tracking-[0.3em] bg-slate-950/40">{{ section.header }}</td>
                     </tr>
                     <tr v-for="perm in section.items" :key="perm.label" class="hover:bg-white/5 transition-colors">
                        <td class="p-8 text-right px-12">
                           <span class="text-sm font-bold text-slate-400">{{ perm.label }}</span>
                        </td>
                         <td v-for="i in 4" :key="i" class="p-8">
                            <label :class="['relative inline-flex items-center justify-center cursor-pointer group', i === 1 ? 'pointer-events-none opacity-80' : '']">
                               <input type="checkbox" :checked="i === 1 ? true : perm.defaults[i-1]" :disabled="i === 1" class="sr-only peer">
                               <div :class="['w-7 h-7 bg-slate-950 border-2 border-slate-800 rounded-xl transition-all flex items-center justify-center', i === 1 ? 'bg-blue-600 border-blue-500' : 'peer-checked:bg-blue-600 peer-checked:border-blue-500 group-hover:border-slate-600']">
                                  <svg xmlns="http://www.w3.org/2000/svg" class="w-4 h-4 text-white transition-opacity" :class="i === 1 ? 'opacity-100' : 'opacity-0 peer-checked:opacity-100'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
                               </div>
                            </label>
                         </td>
                     </tr>
                  </template>
               </tbody>
            </table>
         </div>
      </div>

      <!-- Appearance Tab (Image 2) -->
      <div v-if="activeTab === 'appearance'" class="max-w-4xl space-y-12">
         <div class="space-y-4">
            <h3 class="text-3xl font-black text-white tracking-tight">المظهر العام</h3>
            <p class="text-slate-500 font-bold leading-relaxed">اختر السمة التي تفضلها للواجهة البرمجية. يمكنك التنقل بين الوضع الليلي والوضع الفاتح أو ترك النظام يقرر بناءً على إعدادات جهازك.</p>
         </div>

         <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div 
              v-for="mode in appearanceModes" 
              :key="mode.id"
              @click="auth.setTheme(mode.id)"
              :class="[
                'p-10 rounded-[3.5rem] border-2 transition-all cursor-pointer relative overflow-hidden group',
                auth.themeMode === mode.id ? 'bg-blue-600/10 border-blue-500 shadow-2xl shadow-blue-500/10' : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
              ]"
            >
               <div :class="['w-16 h-16 rounded-[1.8rem] flex items-center justify-center mb-8 shadow-xl transition-transform group-hover:scale-110', mode.iconBox]">
                  <svg v-html="mode.icon" class="w-8 h-8" :class="mode.iconColor" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
               </div>
               <h4 class="text-xl font-black text-white mb-2">{{ mode.name }}</h4>
               <p class="text-[10px] font-bold text-slate-500 uppercase tracking-widest">{{ mode.desc }}</p>

               <div v-if="auth.themeMode === mode.id" class="absolute top-8 left-8">
                  <div class="w-3 h-3 bg-blue-500 rounded-full shadow-[0_0_15px_rgba(59,130,246,0.8)]"></div>
               </div>
            </div>
         </div>
      </div>

      <!-- Language Tab (Image 3) -->
      <div v-if="activeTab === 'language'" class="max-w-2xl space-y-10">
         <div class="space-y-4">
            <h3 class="text-3xl font-black text-white tracking-tight">لغة النظام</h3>
            <p class="text-slate-500 font-bold leading-relaxed">حدد اللغة التي سيتم استخدامها في كافة واجهات النظام والتقارير المالية.</p>
         </div>

         <div class="bg-slate-900/40 border border-slate-800 p-10 rounded-[3.5rem] space-y-8">
            <div class="space-y-3">
               <label class="text-[10px] font-black text-slate-500 uppercase mr-4 tracking-widest">اختر اللغة المفضلة</label>
               <div class="relative group">
                  <select 
                    v-model="auth.locale" 
                    @change="auth.setLocale($event.target.value)"
                    class="w-full px-10 py-6 bg-slate-950 border border-slate-800 rounded-3xl text-white outline-none focus:border-blue-500 font-black text-xl appearance-none cursor-pointer transition-all shadow-inner"
                  >
                     <option value="ar">العربية (Arabic)</option>
                     <option value="en">الإنجليزية (English)</option>
                  </select>
                  <div class="absolute left-8 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500 group-focus-within:text-blue-500 transition-colors">
                     <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="6 9 12 15 18 9"></polyline></svg>
                  </div>
               </div>
            </div>
            
            <div class="p-6 bg-blue-500/5 border border-blue-500/10 rounded-2xl flex items-start gap-4">
               <div class="w-10 h-10 bg-blue-500/10 rounded-xl flex items-center justify-center text-blue-500 shrink-0"><svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg></div>
               <p class="text-[10px] text-slate-500 font-bold leading-relaxed">يتم تغيير اتجاه الواجهة (RTL/LTR) تلقائياً بناءً على اختيار اللغة لضمان تجربة مستخدم مثالية.</p>
            </div>
         </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useAuthStore } from '@/store/auth'
import BaseButton from '@/components/ui/BaseButton.vue'

const auth = useAuthStore()
const activeTab = ref('users')

const tabs = [
  { id: 'users', name: 'المستخدمون' },
  { id: 'permissions', name: 'الأدوار والصلاحيات' },
  { id: 'appearance', name: 'المظهر' },
  { id: 'language', name: 'اللغة' },
  { id: 'company', name: 'المؤسسة' }
]

const users = ref([
  { id: 1, username: 'Tamer.Ahmed75', full_name: 'Tamer', email: '—', role: 'مدير النظام', last_login: '2026/04/12 10:15:16 م' },
  { id: 2, username: 'Ahmed_', full_name: 'Ahmed Ahmed', email: '—', role: 'مدير', last_login: '2026/04/05 06:54:46 م' }
])

const roles = ['مدير النظام', 'محاسب', 'مدير', 'مراجع']

const permissionMatrix = [
  {
    header: 'FINANCE / التمويل والمدفوعات',
    items: [
      { label: 'إنشاء شيك', defaults: [true, true, true, false] },
      { label: 'تعديل شيك', defaults: [true, true, false, false] },
      { label: 'اعتماد شيك', defaults: [true, false, true, false] },
      { label: 'طباعة شيك', defaults: [true, true, true, true] }
    ]
  },
  {
    header: 'REPORTS / التقارير والرقابة',
    items: [
      { label: 'عرض التقارير', defaults: [true, true, true, true] }
    ]
  },
  {
    header: 'SETTINGS / الإعدادات والتحكم',
    items: [
      { label: 'إدارة البنوك', defaults: [true, false, false, false] },
      { label: 'إدارة الموردين', defaults: [true, true, false, false] },
      { label: 'إدارة المستخدمين', defaults: [true, true, true, false] }
    ]
  }
]

const appearanceModes = [
  { id: 'light', name: 'فاتح', desc: 'Light Mode Interface', icon: '<circle cx="12" cy="12" r="5"></circle><line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line><line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line>', iconColor: 'text-amber-500', iconBox: 'bg-amber-500/10' },
  { id: 'dark', name: 'داكن', desc: 'Deep Dark Interface', icon: '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path>', iconColor: 'text-blue-500', iconBox: 'bg-blue-500/10' },
  { id: 'system', name: 'حسب النظام', desc: 'Auto System Sync', icon: '<rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line>', iconColor: 'text-indigo-500', iconBox: 'bg-indigo-500/10' }
]
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar {
  height: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: rgba(148, 163, 184, 0.1);
  border-radius: 10px;
}
.no-scrollbar::-webkit-scrollbar {
  display: none;
}
</style>
