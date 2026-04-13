<template>
  <div class="fixed inset-0 flex items-center justify-center p-6 bg-[#020617] overflow-hidden" dir="rtl">
    <!-- Animated Background Elements -->
    <div class="absolute inset-0 opacity-20">
      <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-blue-600/20 rounded-full blur-[120px] animate-pulse"></div>
      <div class="absolute -top-24 -left-24 w-96 h-96 bg-emerald-500/10 rounded-full blur-[100px]"></div>
      <div class="absolute -bottom-48 -right-48 w-[500px] h-[500px] bg-indigo-600/10 rounded-full blur-[150px]"></div>
    </div>

    <!-- Login Container -->
    <div class="w-full max-w-[480px] relative z-10 animate-in fade-in zoom-in-95 duration-1000">
      <BaseCard class="!p-16 !rounded-[4rem] shadow-[0_50px_100px_rgba(0,0,0,0.5)] border-white/5 relative overflow-hidden group">
        <!-- Logo Hub -->
        <div class="mb-14 text-center space-y-6">
           <div class="w-24 h-24 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2.5rem] flex items-center justify-center mx-auto shadow-2xl shadow-blue-500/30 transform hover:rotate-12 transition-transform duration-700">
              <span class="text-white text-5xl font-black italic tracking-tighter">FP</span>
           </div>
           <div>
              <h2 class="text-4xl font-black text-white tracking-tight">Finex<span class="text-blue-500">Pro</span> Enterprise</h2>
              <p class="text-slate-500 font-bold text-xs uppercase tracking-[0.3em] mt-3">Next-Gen Financial Settlement</p>
           </div>
        </div>

        <div class="space-y-8">
           <BaseInput 
             v-model="username" 
             label="اسم المستخدم" 
             placeholder="اسم الدخول المسجل..." 
             @keyup.enter="handleLogin"
           />
           <BaseInput 
             v-model="password" 
             type="password" 
             label="كلمة المرور" 
             placeholder="••••••••" 
             @keyup.enter="handleLogin"
           />
           
           <div class="pt-6">
              <BaseButton 
                :disabled="loading" 
                @click="handleLogin" 
                class="w-full !py-6 !rounded-[2.5rem] !text-base shadow-2xl shadow-blue-600/20 uppercase tracking-widest font-black"
              >
                <template #icon>
                   <svg v-if="loading" class="w-6 h-6 animate-spin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3"><path d="M21 12a9 9 0 1 1-6.219-8.56"></path></svg>
                   <svg v-else xmlns="http://www.w3.org/2000/svg" class="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"></path><polyline points="10 17 15 12 10 7"></polyline><line x1="15" y1="12" x2="3" y2="12"></line></svg>
                </template>
                تحقق ودخول
              </BaseButton>
           </div>
        </div>

        <!-- Footer Help -->
        <div class="mt-12 text-center space-y-4">
           <p class="text-[10px] font-black text-slate-600 uppercase tracking-widest">FinexPro V2.4 © 2026 Unified Security Access</p>
           <button @click="router.push('/register')" class="text-[11px] font-black text-blue-500 hover:text-white transition-all uppercase tracking-widest">ليس لديك حساب؟ إنشاء مؤسسة جديدة</button>
        </div>

        <!-- Decorative Progress Bar (Fake) -->
        <div class="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-blue-600 to-emerald-500 w-full opacity-30"></div>
      </BaseCard>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseCard from '@/components/ui/BaseCard.vue'

const router = useRouter()
const authStore = useAuthStore()
const username = ref('')
const password = ref('')
const loading = ref(false)

const handleLogin = async () => {
  if (!username.value || !password.value) return
  loading.value = true
  const result = await authStore.login(username.value, password.value)
  if (result.success) {
    router.push('/')
  } else {
    alert(result.message)
  }
  loading.value = false
}
</script>
