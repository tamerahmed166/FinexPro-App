<template>
  <div class="fixed inset-0 flex items-center justify-center p-6 bg-slate-100 dark:bg-[#020617] overflow-y-auto custom-scrollbar" :dir="dir">
    <!-- Animated Background Elements -->
    <div class="absolute inset-0 opacity-20 pointer-events-none">
      <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-emerald-600/10 rounded-full blur-[120px]"></div>
      <div class="absolute -top-24 -right-24 w-96 h-96 bg-blue-500/10 rounded-full blur-[100px]"></div>
    </div>

    <!-- Register Container -->
    <div class="w-full max-w-2xl relative z-10 animate-in fade-in zoom-in-95 duration-1000 py-12">
      <BaseCard
        class="!p-12 !rounded-[4rem] shadow-[0_20px_60px_rgba(0,0,0,0.08)] border-slate-200/80 dark:shadow-[0_50px_100px_rgba(0,0,0,0.5)] dark:border-white/5 relative overflow-hidden group"
      >
        
        <!-- Header Section -->
        <div class="mb-12 text-center space-y-6">
           <div class="w-20 h-20 bg-gradient-to-br from-emerald-600 to-teal-500 rounded-[2rem] flex items-center justify-center mx-auto shadow-2xl shadow-emerald-500/30">
              <span class="text-white text-4xl font-black italic tracking-tighter">FP</span>
           </div>
           <div>
              <h2 class="text-3xl font-black text-slate-900 dark:text-white tracking-tight">{{ tr('إنشاء حساب مؤسسة جديد', 'Create New Company Account') }}</h2>
              <p class="text-slate-500 font-bold text-xs uppercase tracking-[0.2em] mt-3">{{ tr('انضم إلى الجيل القادم من الإدارة المالية', 'Join the next generation of financial operations') }}</p>
           </div>
        </div>

        <div class="space-y-8">
           <!-- Company Info Row -->
           <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="form.company_name" :label="tr('اسم الشركة / المؤسسة', 'Company Name')" :placeholder="tr('مثال: شركة النور للتجارة', 'Example: Aurora Trading LLC')" />
             <BaseInput v-model="form.tax_id" :label="tr('رقم التسجيل الضريبي', 'Tax Registration Number')" placeholder="123-456-789" />
           </div>

           <!-- Email & Admin User Row -->
           <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="form.email" type="email" :label="tr('البريد الإلكتروني الرسمي', 'Official Email')" placeholder="info@company.com" />
             <BaseInput v-model="form.username" :label="tr('اسم المستخدم (مدير النظام)', 'Admin Username')" placeholder="admin_user" />
           </div>

           <!-- Password Row -->
           <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
             <BaseInput v-model="form.password" type="password" :label="tr('كلمة المرور', 'Password')" placeholder="••••••••" />
             <BaseInput v-model="form.password_confirm" type="password" :label="tr('تأكيد كلمة المرور', 'Confirm Password')" placeholder="••••••••" />
           </div>
           
           <div class="pt-8">
              <BaseButton 
                :disabled="loading" 
                @click="handleRegister" 
                class="w-full !py-6 !rounded-[2.5rem] !text-base shadow-2xl shadow-emerald-600/20 uppercase tracking-widest font-black"
              >
                <template #icon>
                   <svg v-if="loading" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
                   <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"></path><circle cx="9" cy="7" r="4"></circle><polyline points="16 11 18 13 22 9"></polyline></svg>
                </template>
                {{ tr('إنشاء المؤسسة وتفعيل الحساب', 'Create Company & Activate Account') }}
              </BaseButton>
           </div>
        </div>

        <!-- Back to Login -->
        <div class="mt-12 text-center">
           <button @click="router.push('/login')" class="text-[11px] font-black text-slate-500 hover:text-slate-900 dark:hover:text-white transition-all uppercase tracking-widest">
             {{ tr('لديك حساب بالفعل؟ تسجيل الدخول', 'Already have an account? Sign in') }}
           </button>
        </div>

        <!-- Decorative Bar -->
        <div class="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-emerald-600 to-blue-500 w-full opacity-30"></div>
      </BaseCard>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseCard from '@/components/ui/BaseCard.vue'

import api from '@/core/api/client'
import { setStoredCompanyCode } from '@/core/storedCompanyCode'

const router = useRouter()
const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const loading = ref(false)

const form = ref({
  company_name: '',
  tax_id: '',
  email: '',
  username: '',
  password: '',
  password_confirm: ''
})

const handleRegister = async () => {
  // Basic Validation
  if (!form.value.company_name || !form.value.username || !form.value.password || !form.value.tax_id) {
     alert(tr('يرجى إكمال الحقول الأساسية المطلوبة', 'Please complete all required fields'))
     return
  }
  
  if (form.value.password !== form.value.password_confirm) {
     alert(tr('كلمات المرور غير متوافقة', 'Passwords do not match'))
     return
  }

  loading.value = true
  try {
    const response = await api.post('/auth/register', form.value)
    if (response.status === 201 || response.status === 200) {
      const code = response.data?.company_code
      const u = (form.value.username || '').trim()
      if (code && u) {
        setStoredCompanyCode(u, code)
      }
      alert(
        code
          ? tr(
              `تم إنشاء المؤسسة بنجاح. تم حفظ رمز المؤسسة (${code}) على هذا الجهاز مع اسم المستخدم — لن تحتاج لإدخال الرمز عند كل تسجيل دخول من نفس المتصفح.`,
              `Company created successfully. Company code (${code}) was saved on this device for your username — you won't need to enter it on each login from this browser.`,
            )
          : tr(
              'تم إنشاء المؤسسة بنجاح! يمكنك الآن تسجيل الدخول باستخدام حساب مدير النظام.',
              'Company created successfully! You can now sign in with the admin account.',
            ),
      )
      router.push('/login')
    }
  } catch (err) {
    const errorMsg = err.response?.data?.detail || tr('فشل إنشاء الحساب، قد يكون اسم المستخدم أو رقم التسجيل مستخدم مسبقاً', 'Account creation failed. Username or registration number may already exist.')
    alert(errorMsg)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: #1e293b; border-radius: 10px; }
</style>
