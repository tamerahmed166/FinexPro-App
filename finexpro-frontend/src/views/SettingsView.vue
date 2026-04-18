<template>
  <div class="p-8 space-y-12 animate-in fade-in slide-in-from-top-4 duration-1000" :dir="dir">
    <!-- Professional Settings Header -->
    <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-10 border-b border-slate-200 dark:border-slate-800/50 pb-10">
      <div class="space-y-4">
        <div class="flex items-center gap-5">
           <div class="w-14 h-14 bg-slate-900 border border-slate-800 rounded-[2rem] flex items-center justify-center text-blue-500 shadow-2xl shadow-blue-500/10">
              <svg xmlns="http://www.w3.org/2000/svg" class="w-8 h-8" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82"></path></svg>
           </div>
           <div>
              <h1 class="text-4xl font-black text-slate-900 dark:text-white tracking-tight">إعدادات النظام</h1>
              <p class="text-slate-500 font-bold text-sm tracking-wide mt-1 uppercase">Platform Configuration & Access Control</p>
           </div>
        </div>
      </div>

      <!-- Tab Navigation (From Side Layout) -->
      <div class="flex flex-wrap items-center gap-3 bg-slate-100/90 border border-slate-200 p-2 rounded-[2.5rem] overflow-x-auto custom-scrollbar no-scrollbar dark:bg-slate-900/40 dark:border-slate-800">
         <button 
           v-for="tab in visibleTabs" 
           :key="tab.id"
           @click="activeTab = tab.id"
           :class="[
             'px-8 py-3.5 rounded-[1.8rem] text-xs font-black transition-all duration-500 whitespace-nowrap',
             activeTab === tab.id ? 'bg-blue-600 text-white shadow-xl shadow-blue-600/20' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/80 dark:text-slate-500 dark:hover:text-white dark:hover:bg-slate-800'
           ]"
         >
           {{ tab.name }}
         </button>
      </div>
    </div>

    <!-- Dynamic Content Area -->
    <div class="animate-in fade-in slide-in-from-bottom-2 duration-500">

      <!-- Bootstrap platform admin (مرة واحدة — لمدير الشركة فقط) -->
      <div v-if="activeTab === 'bootstrap'" class="max-w-xl space-y-8">
        <div class="space-y-2">
          <h3 class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">تهيئة مدير المنصة</h3>
          <p class="text-sm font-bold text-slate-600 dark:text-slate-500 leading-relaxed">
            يُنشأ حساب مدير المنصة مرة واحدة فقط. لا يظهر هذا الخيار في تسجيل شركة جديدة. صلاحيات مدير المنصة ثابتة ولا تُعدَّل من مصفوفة الأدوار.
          </p>
        </div>
        <div class="bg-white/90 border border-slate-200 rounded-[2rem] p-8 space-y-6 dark:bg-slate-900/40 dark:border-slate-800">
          <BaseInput v-model="bootstrapForm.username" label="اسم المستخدم" placeholder="platform_admin" />
          <BaseInput v-model="bootstrapForm.password" type="password" label="كلمة المرور" placeholder="••••••••" />
          <BaseInput v-model="bootstrapForm.full_name" label="الاسم الكامل" placeholder="الاسم" />
          <BaseInput v-model="bootstrapForm.email" label="البريد (اختياري)" placeholder="email@..." />
          <p v-if="platformMsg" class="text-xs font-bold text-emerald-600 dark:text-emerald-400">{{ platformMsg }}</p>
          <p v-if="platformErr" class="text-xs font-bold text-rose-500">{{ platformErr }}</p>
          <BaseButton variant="primary" class="w-full !py-4" :disabled="bootstrapping" @click="submitBootstrap">
            إنشاء مدير المنصة
          </BaseButton>
        </div>
      </div>

      <!-- إدارة المنصة — مدير المنصة فقط -->
      <div v-if="activeTab === 'platform'" class="space-y-12 max-w-6xl">
        <div class="space-y-2">
          <h3 class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">إدارة المنصة</h3>
          <p class="text-sm font-bold text-slate-600 dark:text-slate-500">
            إدارة الشركات (تفعيل / تعطيل للتحصيل لاحقاً)، والمستخدمين داخل كل شركة. لا يمكن تعديل صلاحيات مدير المنصة من هنا.
          </p>
        </div>

        <div class="space-y-4">
          <h4 class="text-lg font-black text-slate-900 dark:text-white">الشركات</h4>
          <div class="bg-white/90 border border-slate-200 rounded-[2rem] p-6 space-y-4 dark:bg-slate-900/40 dark:border-slate-800">
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <BaseInput v-model="companyForm.name" label="اسم الشركة" placeholder="..." />
              <BaseInput v-model="companyForm.tax_number" label="الرقم الضريبي" placeholder="..." />
              <BaseInput v-model="companyForm.admin_username" label="مدير النظام — اسم مستخدم (اختياري)" placeholder="..." />
              <BaseInput v-model="companyForm.admin_password" type="password" label="كلمة مرور المدير (اختياري)" placeholder="..." />
            </div>
            <BaseButton variant="emerald" class="!py-3" :disabled="savingCompany" @click="createCompany">إضافة شركة</BaseButton>
          </div>
          <div class="overflow-x-auto rounded-[2rem] border border-slate-200 dark:border-slate-800">
            <table class="w-full text-right text-sm">
              <thead class="bg-slate-100 dark:bg-slate-950/80">
                <tr>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">#</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الاسم</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">ضريبي</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الرمز المميز</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">الحالة</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">إجراءات</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 dark:divide-slate-800">
                <tr v-for="c in platformCompanies" :key="c.id" class="hover:bg-slate-50/80 dark:hover:bg-white/5">
                  <td class="p-4 font-mono text-slate-500">{{ c.id }}</td>
                  <td class="p-4 font-bold text-slate-900 dark:text-white">{{ c.name }}</td>
                  <td class="p-4 text-slate-600 dark:text-slate-400">{{ c.tax_number }}</td>
                  <td class="p-4 font-mono font-black text-emerald-700 dark:text-emerald-400 text-xs tracking-wide">
                    {{ formatCompanyCode(c.company_code) }}
                  </td>
                  <td class="p-4 text-center">
                    <button
                      type="button"
                      class="text-xs font-black px-3 py-1 rounded-full"
                      :class="c.is_active ? 'bg-emerald-500/15 text-emerald-600' : 'bg-rose-500/15 text-rose-600'"
                      @click="toggleCompany(c)"
                    >
                      {{ c.is_active ? 'نشطة' : 'معطّلة' }}
                    </button>
                  </td>
                  <td class="p-4 text-center space-x-2 space-x-reverse">
                    <button type="button" class="text-xs font-black text-rose-500 hover:text-rose-400" @click="removeCompany(c)">حذف</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="space-y-4">
          <div class="flex flex-wrap items-center gap-4 justify-between">
            <h4 class="text-lg font-black text-slate-900 dark:text-white">مستخدمو الشركات</h4>
            <select
              v-model.number="filterCompanyId"
              class="px-4 py-2 rounded-xl bg-white border border-slate-200 text-sm font-bold dark:bg-slate-950 dark:border-slate-800 dark:text-white"
              @change="loadPlatformUsers"
            >
              <option :value="0">كل الشركات</option>
              <option v-for="c in platformCompanies" :key="c.id" :value="c.id">
                {{ c.name }} — {{ formatCompanyCode(c.company_code) }}
              </option>
            </select>
          </div>
          <div class="overflow-x-auto rounded-[2rem] border border-slate-200 dark:border-slate-800">
            <table class="w-full text-right text-sm">
              <thead class="bg-slate-100 dark:bg-slate-950/80">
                <tr>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">المستخدم</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الشركة</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الدور</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">حالة</th>
                  <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">إجراءات</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 dark:divide-slate-800">
                <tr v-for="u in platformUsers" :key="u.id" class="hover:bg-slate-50/80 dark:hover:bg-white/5">
                  <td class="p-4">
                    <span class="font-black text-slate-900 dark:text-white">{{ u.username }}</span>
                    <p class="text-xs text-slate-500">{{ u.full_name }}</p>
                  </td>
                  <td class="p-4 text-slate-600">{{ companyName(u.company_id) }}</td>
                  <td class="p-4 font-bold text-blue-600 dark:text-blue-400">{{ u.role }}</td>
                  <td class="p-4 text-center text-xs font-black" :class="u.status === 'active' ? 'text-emerald-500' : 'text-rose-500'">{{ u.status }}</td>
                  <td class="p-4 text-center">
                    <button type="button" class="text-xs font-black text-rose-500 hover:text-rose-400" @click="removeUser(u)">حذف</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="bg-white/90 border border-slate-200 rounded-[2rem] p-6 space-y-4 dark:bg-slate-900/40 dark:border-slate-800">
            <p class="text-[10px] font-black text-slate-500 uppercase">مستخدم جديد في شركة</p>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label class="text-[10px] font-black text-slate-500 uppercase mb-1 block">الشركة</label>
                <select v-model.number="userForm.company_id" class="w-full px-4 py-3 rounded-xl bg-white border border-slate-200 text-sm font-bold dark:bg-slate-950 dark:border-slate-800">
                  <option v-for="c in platformCompanies" :key="c.id" :value="c.id">
                    {{ c.name }} — {{ formatCompanyCode(c.company_code) }}
                  </option>
                </select>
              </div>
              <BaseInput v-model="userForm.username" label="اسم المستخدم" />
              <BaseInput v-model="userForm.password" type="password" label="كلمة المرور" />
              <BaseInput v-model="userForm.full_name" label="الاسم الكامل" />
            </div>
            <BaseButton variant="primary" class="!py-3" :disabled="savingUser" @click="createPlatformUser">إضافة مستخدم</BaseButton>
          </div>
        </div>
      </div>
      
      <!-- Users Tab — مستخدمو الشركة (مدير النظام فقط للإضافة/التعديل) -->
      <div v-if="activeTab === 'users'" class="space-y-8">
         <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <h3 class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">المستخدمون النشطون</h3>
            <BaseButton
              v-if="isCompanyAdmin"
              variant="primary"
              class="!py-4 !px-8 !rounded-2xl shadow-lg shadow-blue-600/20 text-xs"
              @click="showAddUserForm = !showAddUserForm"
            >
              {{ showAddUserForm ? 'إغلاق النموذج' : 'إضافة مستخدم جديد' }}
            </BaseButton>
         </div>

         <p v-if="!isCompanyAdmin" class="text-sm font-bold text-amber-600 dark:text-amber-400">
           إدارة المستخدمين متاحة لمدير النظام (admin) فقط.
         </p>

         <div
           v-if="showAddUserForm && isCompanyAdmin"
           class="bg-white/90 border border-slate-200 rounded-[2rem] p-8 space-y-4 dark:bg-slate-900/40 dark:border-slate-800 max-w-2xl"
         >
            <p class="text-xs font-bold text-slate-500">مستخدم جديد داخل شركتك الحالية</p>
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
              <BaseInput v-model="newUserForm.username" label="اسم المستخدم" placeholder="user1" />
              <BaseInput v-model="newUserForm.password" type="password" label="كلمة المرور" placeholder="••••••••" />
              <BaseInput v-model="newUserForm.full_name" label="الاسم الكامل" />
              <BaseInput v-model="newUserForm.email" label="البريد (اختياري)" />
              <div class="md:col-span-2">
                <label class="block text-[8px] font-black text-slate-500 dark:text-slate-600 uppercase tracking-widest mb-1.5 text-center w-full">الدور</label>
                <select
                  v-model.number="newUserForm.role_id"
                  class="w-full px-6 py-4 rounded-2xl bg-white border border-slate-200 text-sm font-black dark:bg-slate-950 dark:border-slate-800 dark:text-white"
                >
                  <option v-for="opt in roleOptions" :key="opt.id" :value="opt.id">{{ opt.label }}</option>
                </select>
              </div>
            </div>
            <p v-if="companyUsersError" class="text-xs font-bold text-rose-500">{{ companyUsersError }}</p>
            <BaseButton variant="emerald" class="!py-3" :disabled="savingNewUser" @click="submitNewCompanyUser">
              حفظ المستخدم
            </BaseButton>
         </div>
         
         <div class="bg-white/90 border border-slate-200 rounded-[3rem] overflow-hidden dark:bg-slate-900/40 dark:border-slate-800">
            <div v-if="loadingCompanyUsers" class="p-8 text-center text-sm font-bold text-slate-500">جاري التحميل…</div>
            <table v-else class="w-full text-right">
               <thead>
                  <tr class="bg-slate-100 border-b border-slate-200 dark:bg-slate-950/80 dark:border-slate-800">
                     <th class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest">اسم الدخول</th>
                     <th class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest">الاسم الكامل</th>
                     <th class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest">البريد</th>
                     <th class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الدور</th>
                     <th class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الحالة</th>
                     <th v-if="isCompanyAdmin" class="p-6 text-[10px] font-black text-slate-500 uppercase tracking-widest text-center">الإجراءات</th>
                  </tr>
               </thead>
               <tbody class="divide-y divide-slate-200 dark:divide-slate-800/50">
                  <tr v-for="user in companyUsers" :key="user.id" class="group hover:bg-slate-50/80 dark:hover:bg-white/5 transition-colors">
                     <td class="p-6">
                        <span class="text-sm font-black text-slate-900 dark:text-white">{{ user.username }}</span>
                     </td>
                     <td class="p-6">
                        <span class="text-sm font-bold text-slate-600 dark:text-slate-400">{{ user.full_name }}</span>
                     </td>
                     <td class="p-6">
                        <span class="text-xs font-bold text-slate-500">{{ user.email || '—' }}</span>
                     </td>
                     <td class="p-6 text-center">
                        <div
                          v-if="isCompanyAdmin && user.role !== 'admin'"
                          class="inline-flex px-3 py-2 bg-slate-100 border border-slate-200 rounded-xl dark:bg-slate-950 dark:border-slate-800"
                        >
                           <select
                             class="bg-transparent text-xs font-black text-blue-600 dark:text-blue-400 outline-none cursor-pointer max-w-[140px]"
                             :value="roleIdFromSlug(user.role)"
                             @change="onCompanyUserRoleChange(user, Number($event.target.value))"
                           >
                              <option v-for="opt in roleOptions" :key="opt.id" :value="opt.id">{{ opt.label }}</option>
                           </select>
                        </div>
                        <span v-else class="text-xs font-black text-slate-700 dark:text-slate-300">{{ roleLabelAr(user.role) }}</span>
                     </td>
                     <td class="p-6 text-center">
                        <span
                          class="inline-flex items-center gap-2 px-3 py-1 rounded-full text-[10px] font-black"
                          :class="user.status === 'active' ? 'bg-emerald-500/10 text-emerald-600' : 'bg-rose-500/10 text-rose-500'"
                        >
                          {{ user.status === 'active' ? 'نشط' : user.status }}
                        </span>
                     </td>
                     <td v-if="isCompanyAdmin" class="p-6 text-center">
                        <button
                          v-if="user.role !== 'admin'"
                          type="button"
                          class="text-[10px] font-black text-rose-500 hover:text-rose-400 disabled:opacity-40"
                          :disabled="user.id === auth.user?.id"
                          @click="deleteCompanyUser(user)"
                        >
                          حذف
                        </button>
                        <span v-else class="text-[10px] font-black text-slate-500 uppercase">مدير النظام</span>
                     </td>
                  </tr>
               </tbody>
            </table>
            <p v-if="!loadingCompanyUsers && !companyUsers.length" class="p-8 text-center text-sm text-slate-500 font-bold">لا يوجد مستخدمون آخرون في هذه الشركة.</p>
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
            <h3 class="text-3xl font-black text-slate-900 dark:text-white tracking-tight">المظهر العام</h3>
            <p class="text-slate-600 dark:text-slate-500 font-bold leading-relaxed">اختر السمة التي تفضلها للواجهة: فاتح، داكن، أو حسب النظام (يُطبَّق المظهر الداكن كافتراضي للتطبيق).</p>
         </div>

         <div class="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div 
              v-for="mode in appearanceModes" 
              :key="mode.id"
              @click="auth.setTheme(mode.id)"
              :class="[
                'p-10 rounded-[3.5rem] border-2 transition-all cursor-pointer relative overflow-hidden group',
                auth.themeMode === mode.id
                  ? 'bg-blue-50 border-blue-400 shadow-lg shadow-blue-500/15 dark:bg-blue-600/10 dark:border-blue-500 dark:shadow-2xl dark:shadow-blue-500/10'
                  : 'bg-white/90 border-slate-200 hover:border-slate-300 dark:bg-slate-900/40 dark:border-slate-800 dark:hover:border-slate-700'
              ]"
            >
               <div :class="['w-16 h-16 rounded-[1.8rem] flex items-center justify-center mb-8 shadow-xl transition-transform group-hover:scale-110', mode.iconBox]">
                  <svg v-html="mode.icon" class="w-8 h-8" :class="mode.iconColor" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"></svg>
               </div>
               <h4 class="text-xl font-black text-slate-900 dark:text-white mb-2">{{ mode.name }}</h4>
               <p class="text-[10px] font-bold text-slate-500 uppercase tracking-widest">{{ mode.desc }}</p>

               <div v-if="auth.themeMode === mode.id" class="absolute top-8 left-8">
                  <div class="w-3 h-3 bg-blue-600 dark:bg-blue-500 rounded-full shadow-[0_0_15px_rgba(59,130,246,0.8)]"></div>
               </div>
            </div>
         </div>
      </div>

      <!-- Language Tab (Image 3) -->
      <div v-if="activeTab === 'language'" class="max-w-2xl space-y-10">
         <div class="space-y-4">
            <h3 class="text-3xl font-black text-slate-900 dark:text-white tracking-tight">{{ tr('لغة النظام', 'System Language') }}</h3>
            <p class="text-slate-600 dark:text-slate-500 font-bold leading-relaxed">{{ tr('حدد اللغة التي سيتم استخدامها في كافة واجهات النظام والتقارير المالية.', 'Choose the language used across the system interface and financial reports.') }}</p>
         </div>

         <div class="bg-white/90 border border-slate-200 p-10 rounded-[3.5rem] space-y-8 dark:bg-slate-900/40 dark:border-slate-800">
            <div class="space-y-3">
               <label class="text-[10px] font-black text-slate-500 uppercase mr-4 tracking-widest">{{ tr('اختر اللغة المفضلة', 'Select Preferred Language') }}</label>
               <div class="relative group">
                  <select 
                    v-model="auth.locale" 
                    @change="auth.setLocale($event.target.value)"
                    class="w-full px-10 py-6 bg-white border border-slate-200 rounded-3xl text-slate-900 outline-none focus:border-blue-500 font-black text-xl appearance-none cursor-pointer transition-all shadow-inner dark:bg-slate-950 dark:border-slate-800 dark:text-white"
                  >
                     <option value="ar">Arabic (العربية)</option>
                     <option value="en">English</option>
                  </select>
                  <div class="absolute left-8 top-1/2 -translate-y-1/2 pointer-events-none text-slate-500 group-focus-within:text-blue-500 transition-colors">
                     <svg xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><polyline points="6 9 12 15 18 9"></polyline></svg>
                  </div>
               </div>
            </div>
            
            <div class="p-6 bg-blue-500/5 border border-blue-500/10 rounded-2xl flex items-start gap-4">
               <div class="w-10 h-10 bg-blue-500/10 rounded-xl flex items-center justify-center text-blue-500 shrink-0"><svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="16" x2="12" y2="12"></line><line x1="12" y1="8" x2="12.01" y2="8"></line></svg></div>
               <p class="text-[10px] text-slate-500 font-bold leading-relaxed">{{ tr('يتم تغيير اتجاه الواجهة (RTL/LTR) تلقائياً بناءً على اختيار اللغة لضمان تجربة مستخدم مثالية.', 'Interface direction (RTL/LTR) switches automatically based on language for a better user experience.') }}</p>
            </div>
         </div>
      </div>

      <!-- Company Backup Tab -->
      <div v-if="activeTab === 'company'" class="max-w-4xl space-y-8">
        <div class="space-y-2">
          <h3 class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">النسخ الاحتياطي للمؤسسة</h3>
          <p class="text-sm font-bold text-slate-600 dark:text-slate-500 leading-relaxed">
            إنشاء نسخة احتياطية لبيانات شركتك واستعادتها عند الحاجة. الاستعادة مسموحة لمدير النظام فقط وتتطلب كلمة مرور تأكيد.
          </p>
        </div>

        <div class="bg-white/90 border border-slate-200 rounded-[2rem] p-6 space-y-5 dark:bg-slate-900/40 dark:border-slate-800">
          <div class="flex flex-wrap items-center gap-3">
            <BaseButton variant="emerald" class="!py-3" :disabled="creatingBackup" @click="createCompanyBackup">
              {{ creatingBackup ? 'جاري إنشاء النسخة...' : 'إنشاء نسخة احتياطية الآن' }}
            </BaseButton>
            <BaseButton variant="secondary" class="!py-3" :disabled="loadingBackups" @click="loadCompanyBackups">
              تحديث القائمة
            </BaseButton>
          </div>
          <p v-if="backupMsg" class="text-xs font-bold text-emerald-600 dark:text-emerald-400">{{ backupMsg }}</p>
          <p v-if="backupErr" class="text-xs font-bold text-rose-500">{{ backupErr }}</p>
        </div>

        <div class="bg-white/90 border border-slate-200 rounded-[2rem] overflow-hidden dark:bg-slate-900/40 dark:border-slate-800">
          <div class="p-4 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between">
            <p class="text-[10px] font-black text-slate-500 uppercase tracking-widest">النسخ المتاحة</p>
            <p class="text-xs font-bold text-slate-500">إجمالي: {{ backups.length }}</p>
          </div>
          <div v-if="loadingBackups" class="p-8 text-center text-sm font-bold text-slate-500">جاري التحميل…</div>
          <table v-else class="w-full text-right text-sm">
            <thead class="bg-slate-100 dark:bg-slate-950/80">
              <tr>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الملف</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الحجم</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">التاريخ</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">استعادة</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-200 dark:divide-slate-800">
              <tr v-for="b in backups" :key="b.name" class="hover:bg-slate-50/80 dark:hover:bg-white/5">
                <td class="p-4 font-mono text-xs text-slate-700 dark:text-slate-300">{{ b.name }}</td>
                <td class="p-4 text-xs font-bold text-slate-600 dark:text-slate-400">{{ formatBytes(b.size_bytes) }}</td>
                <td class="p-4 text-xs font-bold text-slate-500">{{ formatDateTime(b.created_at) }}</td>
                <td class="p-4 text-center">
                  <button
                    v-if="isCompanyAdmin"
                    type="button"
                    class="text-xs font-black text-rose-500 hover:text-rose-400 disabled:opacity-40"
                    :disabled="restoringBackup && selectedRestoreName === b.name"
                    @click="prepareRestore(b.name)"
                  >
                    استعادة
                  </button>
                  <span v-else class="text-[10px] font-black text-slate-500">مدير النظام فقط</span>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-if="!loadingBackups && !backups.length" class="p-8 text-center text-sm text-slate-500 font-bold">
            لا توجد نسخ احتياطية بعد.
          </p>
        </div>

        <div
          v-if="isCompanyAdmin && selectedRestoreName"
          class="bg-rose-50 border border-rose-200 rounded-[2rem] p-6 space-y-4 dark:bg-rose-950/20 dark:border-rose-900/40"
        >
          <p class="text-sm font-black text-rose-700 dark:text-rose-400">
            استعادة النسخة: <span class="font-mono">{{ selectedRestoreName }}</span>
          </p>
          <BaseInput
            v-model="restorePassword"
            type="password"
            label="كلمة مرور التأكيد (مدير النظام)"
            placeholder="••••••••"
          />
          <div class="flex flex-wrap items-center gap-3">
            <BaseButton variant="primary" class="!py-3" :disabled="restoringBackup" @click="confirmRestoreBackup">
              {{ restoringBackup ? 'جاري الاستعادة...' : 'تأكيد الاستعادة' }}
            </BaseButton>
            <button
              type="button"
              class="px-4 py-3 rounded-xl text-xs font-black text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"
              @click="cancelRestore"
            >
              إلغاء
            </button>
          </div>
        </div>
      </div>

      <!-- Active sessions (refresh tokens) -->
      <div v-if="activeTab === 'sessions'" class="max-w-5xl space-y-8">
        <div class="space-y-2">
          <h3 class="text-2xl font-black text-slate-900 dark:text-white tracking-tight">الجلسات والأمان</h3>
          <p class="text-sm font-bold text-slate-600 dark:text-slate-500 leading-relaxed">
            الأجهزة أو المتصفحات التي سجّلت الدخول عبر «تذكّر الجلسة». إلغاء جلسة يوقفها دون التأثير على باقي الجلسات.
            رمز التجديد يُخزَّن في كوكي آمن (HttpOnly) ولا يظهر في المتصفح.
          </p>
        </div>
        <p v-if="sessionsError" class="text-sm font-bold text-rose-500">{{ sessionsError }}</p>
        <div v-if="loadingSessions" class="p-10 text-center text-sm font-bold text-slate-500 rounded-[2rem] border border-slate-200 dark:border-slate-800">
          جاري التحميل…
        </div>
        <div
          v-else
          class="bg-white/90 border border-slate-200 rounded-[2rem] overflow-hidden dark:bg-slate-900/40 dark:border-slate-800"
        >
          <table class="w-full text-right text-sm">
            <thead class="bg-slate-100 dark:bg-slate-950/80">
              <tr>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">الجلسة</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">العميل / المتصفح</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase">آخر نشاط</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center">الحالة</th>
                <th class="p-4 font-black text-[10px] text-slate-500 uppercase text-center w-28">إجراء</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-slate-200 dark:divide-slate-800">
              <tr v-for="s in sessions" :key="s.jti" class="hover:bg-slate-50/80 dark:hover:bg-white/5">
                <td class="p-4">
                  <span class="font-mono text-xs font-black text-slate-800 dark:text-slate-200">…{{ s.short_id }}</span>
                </td>
                <td class="p-4 text-xs text-slate-600 dark:text-slate-400 max-w-xs truncate" :title="s.user_agent">
                  {{ s.user_agent }}
                </td>
                <td class="p-4 text-xs text-slate-500">{{ s.created_at || '—' }}</td>
                <td class="p-4 text-center">
                  <span
                    v-if="s.is_current"
                    class="text-[10px] font-black px-3 py-1 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-400"
                  >الحالية</span>
                  <span v-else class="text-[10px] font-black text-slate-400">أخرى</span>
                </td>
                <td class="p-4 text-center">
                  <button
                    type="button"
                    class="text-xs font-black text-rose-500 hover:text-rose-400 disabled:opacity-40"
                    :disabled="revokingId === s.jti"
                    @click="onRevokeSession(s)"
                  >
                    إلغاء
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
          <p v-if="!loadingSessions && !sessions.length" class="p-8 text-center text-sm text-slate-500 font-bold">
            لا توجد جلسات نشطة.
          </p>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'
import api from '@/core/api/client'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'

const auth = useAuthStore()
const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const route = useRoute()
const router = useRouter()
const activeTab = ref('users')
const needsBootstrap = ref(false)
const platformCompanies = ref([])
const platformUsers = ref([])
const filterCompanyId = ref(0)
const bootstrapping = ref(false)
const savingCompany = ref(false)
const savingUser = ref(false)
const platformMsg = ref('')
const platformErr = ref('')

const bootstrapForm = ref({
  username: '',
  password: '',
  full_name: '',
  email: ''
})

const companyForm = ref({
  name: '',
  tax_number: '',
  admin_username: '',
  admin_password: ''
})

const userForm = ref({
  company_id: null,
  username: '',
  password: '',
  full_name: ''
})

/** مستخدمو الشركة الحالية (تبويب المستخدمون — ليس مدير المنصة) */
const companyUsers = ref([])
const showAddUserForm = ref(false)
const loadingCompanyUsers = ref(false)
const savingNewUser = ref(false)
const companyUsersError = ref('')

const sessions = ref([])
const loadingSessions = ref(false)
const sessionsError = ref('')
const revokingId = ref('')
const backups = ref([])
const loadingBackups = ref(false)
const creatingBackup = ref(false)
const restoringBackup = ref(false)
const selectedRestoreName = ref('')
const restorePassword = ref('')
const backupMsg = ref('')
const backupErr = ref('')
const newUserForm = ref({
  username: '',
  password: '',
  full_name: '',
  email: '',
  role_id: 2
})

const roleOptions = [
  { id: 1, label: 'مدير النظام' },
  { id: 2, label: 'مدير' },
  { id: 3, label: 'عرض فقط' }
]

function roleLabelAr(role) {
  const m = { admin: 'مدير النظام', manager: 'مدير', viewer: 'عرض فقط' }
  return m[role] || role
}

function roleIdFromSlug(role) {
  const m = { admin: 1, manager: 2, viewer: 3 }
  return m[role] ?? 2
}

async function loadSessions() {
  loadingSessions.value = true
  sessionsError.value = ''
  try {
    const { data } = await api.get('/auth/sessions')
    sessions.value = data.sessions || []
  } catch (e) {
    sessionsError.value = e.response?.data?.detail || 'تعذر تحميل الجلسات'
    sessions.value = []
  } finally {
    loadingSessions.value = false
  }
}

async function onRevokeSession(s) {
  const msg = s.is_current
    ? 'إلغاء الجلسة الحالية سيُخرجك من النظام. المتابعة؟'
    : 'إلغاء هذه الجلسة؟'
  if (!confirm(msg)) return
  revokingId.value = s.jti
  sessionsError.value = ''
  try {
    const { data } = await api.delete(`/auth/sessions/${encodeURIComponent(s.jti)}`)
    if (data.cleared_cookie) {
      await auth.logout()
      router.push('/login')
      return
    }
    await loadSessions()
  } catch (e) {
    sessionsError.value = e.response?.data?.detail || 'تعذر إلغاء الجلسة'
  } finally {
    revokingId.value = ''
  }
}

function formatBytes(v) {
  const n = Number(v || 0)
  if (n >= 1024 * 1024 * 1024) return `${(n / (1024 * 1024 * 1024)).toFixed(2)} GB`
  if (n >= 1024 * 1024) return `${(n / (1024 * 1024)).toFixed(2)} MB`
  if (n >= 1024) return `${(n / 1024).toFixed(1)} KB`
  return `${n} B`
}

function formatDateTime(iso) {
  if (!iso) return '—'
  try {
    return new Intl.DateTimeFormat('ar-EG', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(iso))
  } catch {
    return iso
  }
}

async function loadCompanyBackups() {
  loadingBackups.value = true
  backupErr.value = ''
  try {
    const { data } = await api.get('/users/backup/company')
    backups.value = data.items || []
  } catch (e) {
    backupErr.value = e.response?.data?.detail || 'تعذر تحميل النسخ الاحتياطية'
    backups.value = []
  } finally {
    loadingBackups.value = false
  }
}

async function createCompanyBackup() {
  creatingBackup.value = true
  backupErr.value = ''
  backupMsg.value = ''
  try {
    await api.post('/users/backup/company/create')
    backupMsg.value = 'تم إنشاء نسخة احتياطية جديدة بنجاح'
    await loadCompanyBackups()
  } catch (e) {
    backupErr.value = e.response?.data?.detail || 'فشل إنشاء النسخة الاحتياطية'
  } finally {
    creatingBackup.value = false
  }
}

function prepareRestore(name) {
  selectedRestoreName.value = name
  restorePassword.value = ''
  backupErr.value = ''
  backupMsg.value = ''
}

function cancelRestore() {
  selectedRestoreName.value = ''
  restorePassword.value = ''
}

async function confirmRestoreBackup() {
  if (!selectedRestoreName.value) return
  if (!restorePassword.value) {
    backupErr.value = 'يرجى إدخال كلمة مرور التأكيد'
    return
  }
  if (!confirm(`استعادة النسخة «${selectedRestoreName.value}»؟ سيتم استبدال بيانات الشركة الحالية.`)) return
  restoringBackup.value = true
  backupErr.value = ''
  backupMsg.value = ''
  try {
    await api.post('/users/backup/company/restore', null, {
      params: {
        backup_name: selectedRestoreName.value,
        restore_password: restorePassword.value,
      },
    })
    backupMsg.value = 'تمت استعادة النسخة الاحتياطية بنجاح'
    cancelRestore()
    await loadCompanyBackups()
  } catch (e) {
    backupErr.value = e.response?.data?.detail || 'فشلت عملية الاستعادة'
  } finally {
    restoringBackup.value = false
  }
}

async function loadCompanyUsers() {
  if (isPlatformAdmin.value) return
  loadingCompanyUsers.value = true
  companyUsersError.value = ''
  try {
    const { data } = await api.get('/users')
    companyUsers.value = data
  } catch (e) {
    companyUsersError.value = e.response?.data?.detail || 'تعذر تحميل المستخدمين'
    companyUsers.value = []
  } finally {
    loadingCompanyUsers.value = false
  }
}

async function submitNewCompanyUser() {
  companyUsersError.value = ''
  const f = newUserForm.value
  if (!f.username?.trim() || !f.password || !f.full_name?.trim()) {
    companyUsersError.value = 'يرجى تعبئة اسم المستخدم وكلمة المرور والاسم الكامل'
    return
  }
  savingNewUser.value = true
  try {
    await api.post('/users', null, {
      params: {
        username: f.username.trim(),
        password: f.password,
        full_name: f.full_name.trim(),
        email: f.email?.trim() || undefined,
        role_id: f.role_id
      }
    })
    Object.assign(newUserForm.value, {
      username: '',
      password: '',
      full_name: '',
      email: '',
      role_id: 2
    })
    showAddUserForm.value = false
    await loadCompanyUsers()
  } catch (e) {
    const d = e.response?.data?.detail
    companyUsersError.value = Array.isArray(d) ? d.map((x) => x.msg || x).join(' ') : d || 'فشل إنشاء المستخدم'
  } finally {
    savingNewUser.value = false
  }
}

async function onCompanyUserRoleChange(user, roleId) {
  try {
    await api.put(`/users/${user.id}`, null, {
      params: {
        username: user.username,
        full_name: user.full_name,
        role_id: roleId,
        status: user.status || 'active',
        email: user.email || ''
      }
    })
    await loadCompanyUsers()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل تحديث الدور')
    await loadCompanyUsers()
  }
}

async function deleteCompanyUser(user) {
  if (!confirm(`حذف المستخدم ${user.username}؟`)) return
  try {
    await api.delete(`/users/${user.id}`)
    await loadCompanyUsers()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل الحذف')
  }
}

const isPlatformAdmin = computed(() => Number(auth.user?.is_platform_admin) === 1)
const isCompanyAdmin = computed(() => (auth.user?.role || '').toLowerCase() === 'admin')

const baseTabs = [
  { id: 'users', name: tr('المستخدمون', 'Users') },
  { id: 'sessions', name: tr('الجلسات والأمان', 'Sessions & Security') },
  { id: 'permissions', name: tr('الأدوار والصلاحيات', 'Roles & Permissions') },
  { id: 'appearance', name: tr('المظهر', 'Appearance') },
  { id: 'language', name: tr('اللغة', 'Language') },
  { id: 'company', name: tr('المؤسسة', 'Company') }
]

const visibleTabs = computed(() => {
  if (isPlatformAdmin.value) {
    return [
      { id: 'platform', name: tr('إدارة المنصة', 'Platform Admin') },
      { id: 'sessions', name: tr('الجلسات والأمان', 'Sessions & Security') },
      { id: 'appearance', name: tr('المظهر', 'Appearance') },
      { id: 'language', name: tr('اللغة', 'Language') },
    ]
  }
  const rows = []
  if (needsBootstrap.value && isCompanyAdmin.value) {
    rows.push({ id: 'bootstrap', name: tr('تهيئة مدير المنصة', 'Bootstrap Platform Admin') })
  }
  rows.push(...baseTabs)
  return rows
})

async function fetchBootstrapStatus() {
  try {
    const { data } = await api.get('/platform/bootstrap-status')
    needsBootstrap.value = !!data.needs_bootstrap
  } catch {
    needsBootstrap.value = false
  }
}

async function loadPlatformData() {
  if (!isPlatformAdmin.value) return
  const { data } = await api.get('/platform/companies')
  platformCompanies.value = data
  if (!userForm.value.company_id && data.length) {
    userForm.value.company_id = data[0].id
  }
  await loadPlatformUsers()
}

async function loadPlatformUsers() {
  if (!isPlatformAdmin.value) return
  const params = filterCompanyId.value ? { company_id: filterCompanyId.value } : {}
  const { data } = await api.get('/platform/users', { params })
  platformUsers.value = data
}

function companyName(id) {
  const c = platformCompanies.value.find((x) => x.id === id)
  return c ? c.name : '—'
}

function formatCompanyCode(code) {
  if (code == null || String(code).trim() === '') return '—'
  return String(code).trim().toUpperCase()
}

async function submitBootstrap() {
  platformMsg.value = ''
  platformErr.value = ''
  bootstrapping.value = true
  try {
    await api.post('/platform/bootstrap', bootstrapForm.value)
    platformMsg.value = 'تم إنشاء مدير المنصة. سجّل الخروج ثم سجّل الدخول بالحساب الجديد.'
    await fetchBootstrapStatus()
    activeTab.value = 'users'
  } catch (e) {
    platformErr.value = e.response?.data?.detail || 'فشل الإنشاء'
  } finally {
    bootstrapping.value = false
  }
}

async function createCompany() {
  savingCompany.value = true
  try {
    const payload = {
      name: companyForm.value.name,
      tax_number: companyForm.value.tax_number,
      admin_username: companyForm.value.admin_username || undefined,
      admin_password: companyForm.value.admin_password || undefined,
      admin_full_name: companyForm.value.admin_username || undefined
    }
    const { data } = await api.post('/platform/companies', payload)
    companyForm.value = { name: '', tax_number: '', admin_username: '', admin_password: '' }
    await loadPlatformData()
    if (data?.company_code) {
      alert(`تم إنشاء الشركة.\nالرمز المميز للشركة: ${String(data.company_code).toUpperCase()}`)
    }
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل إنشاء الشركة')
  } finally {
    savingCompany.value = false
  }
}

async function toggleCompany(c) {
  try {
    await api.patch(`/platform/companies/${c.id}`, { is_active: c.is_active ? 0 : 1 })
    await loadPlatformData()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل التحديث')
  }
}

async function removeCompany(c) {
  if (!confirm(`حذف شركة «${c.name}» وجميع مستخدميها وقاعدة بياناتها؟`)) return
  try {
    await api.delete(`/platform/companies/${c.id}`)
    await loadPlatformData()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل الحذف')
  }
}

async function createPlatformUser() {
  savingUser.value = true
  try {
    await api.post('/platform/users', {
      company_id: userForm.value.company_id,
      username: userForm.value.username,
      password: userForm.value.password,
      full_name: userForm.value.full_name,
      role_id: 1
    })
    userForm.value = { ...userForm.value, username: '', password: '', full_name: '' }
    await loadPlatformUsers()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل إنشاء المستخدم')
  } finally {
    savingUser.value = false
  }
}

async function removeUser(u) {
  if (!confirm(`حذف المستخدم ${u.username}؟`)) return
  try {
    await api.delete(`/platform/users/${u.id}`)
    await loadPlatformUsers()
  } catch (e) {
    alert(e.response?.data?.detail || 'فشل الحذف')
  }
}

watch(
  () => route.query.tab,
  (tab) => {
    if (tab && visibleTabs.value.some((t) => t.id === tab)) {
      activeTab.value = tab
    }
  }
)

watch(activeTab, (tab) => {
  if (tab === 'platform') loadPlatformData()
  if (tab === 'users') loadCompanyUsers()
  if (tab === 'sessions') loadSessions()
  if (tab === 'company') loadCompanyBackups()
})

onMounted(async () => {
  await fetchBootstrapStatus()
  const q = route.query.tab
  if (q && visibleTabs.value.some((t) => t.id === q)) {
    activeTab.value = q
  } else if (isPlatformAdmin.value) {
    activeTab.value = 'platform'
    await loadPlatformData()
  } else if (needsBootstrap.value && isCompanyAdmin.value) {
    activeTab.value = 'bootstrap'
  }
  if (!isPlatformAdmin.value && activeTab.value === 'users') {
    await loadCompanyUsers()
  }
  if (activeTab.value === 'sessions') {
    await loadSessions()
  }
  if (activeTab.value === 'company') {
    await loadCompanyBackups()
  }
})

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
  { id: 'system', name: 'حسب النظام', desc: 'Dark default (system)', icon: '<rect x="2" y="3" width="20" height="14" rx="2" ry="2"></rect><line x1="8" y1="21" x2="16" y2="21"></line><line x1="12" y1="17" x2="12" y2="21"></line>', iconColor: 'text-indigo-500', iconBox: 'bg-indigo-500/10' }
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
