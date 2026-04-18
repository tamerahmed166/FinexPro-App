<template>
  <div class="fixed inset-0 flex items-center justify-center p-6 bg-slate-100 dark:bg-[#020617] overflow-hidden" :dir="dir">
    <div class="absolute inset-0 opacity-20">
      <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-blue-600/20 rounded-full blur-[120px] animate-pulse"></div>
      <div class="absolute -top-24 -left-24 w-96 h-96 bg-emerald-500/10 rounded-full blur-[100px]"></div>
      <div class="absolute -bottom-48 -right-48 w-[500px] h-[500px] bg-indigo-600/10 rounded-full blur-[150px]"></div>
    </div>

    <div class="w-full max-w-[480px] relative z-10 animate-in fade-in zoom-in-95 duration-1000">
      <BaseCard
        class="!p-16 !rounded-[4rem] shadow-[0_20px_60px_rgba(0,0,0,0.08)] border-slate-200/80 dark:shadow-[0_50px_100px_rgba(0,0,0,0.5)] dark:border-white/5 relative overflow-hidden group"
      >
        <div class="mb-14 text-center space-y-6">
          <div class="w-24 h-24 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-[2.5rem] flex items-center justify-center mx-auto shadow-2xl shadow-blue-500/30 transform hover:rotate-12 transition-transform duration-700">
            <span class="text-white text-5xl font-black italic tracking-tighter">FP</span>
          </div>
          <div>
            <h2 class="text-4xl font-black text-slate-900 dark:text-white tracking-tight">
              Finex<span class="text-blue-600 dark:text-blue-500">Pro</span> Enterprise
            </h2>
            <p class="text-slate-500 font-bold text-xs uppercase tracking-[0.3em] mt-3">Next-Gen Financial Settlement</p>
          </div>
        </div>

        <div class="space-y-8">
          <BaseInput
            v-model="username"
            :label="tr('اسم المستخدم', 'Username')"
            :placeholder="tr('اسم الدخول المسجل...', 'Enter your username...')"
            @keyup.enter="handleLogin"
          />
          <p
            v-if="hasStoredCodeHint"
            class="text-[10px] font-bold text-emerald-700 dark:text-emerald-400 -mt-4 leading-relaxed"
          >
            {{
              tr(
                'رمز مؤسستك محفوظ على هذا الجهاز ويُستخدم تلقائياً — لا حاجة لإدخاله.',
                'Your company code is saved on this device and applied automatically.',
              )
            }}
          </p>

          <BaseInput
            v-model="password"
            type="password"
            :label="tr('كلمة المرور', 'Password')"
            placeholder="••••••••"
            @keyup.enter="handleLogin"
          />

          <div v-if="showManualCode" class="space-y-2">
            <BaseInput
              v-model="companyCodeManual"
              :label="tr('رمز المؤسسة (اختياري)', 'Company code (optional)')"
              :placeholder="tr('فقط إن كان الدخول التلقائي لا يعمل', 'Only if automatic login fails')"
              @keyup.enter="handleLogin"
            />
          </div>

          <button
            type="button"
            class="w-full text-center text-[11px] font-black text-blue-600 hover:text-blue-800 dark:text-blue-500 dark:hover:text-blue-300 uppercase tracking-widest transition-colors"
            @click="showManualCode = !showManualCode"
          >
            {{
              showManualCode
                ? tr('إخفاء إدخال الرمز اليدوي', 'Hide manual company code')
                : tr('لا يعمل الدخول؟ إدخال رمز المؤسسة يدوياً', 'Sign-in fails? Enter company code manually')
            }}
          </button>

          <div class="pt-2">
            <BaseButton
              :disabled="loading"
              @click="handleLogin"
              class="w-full !py-6 !rounded-[2.5rem] !text-base shadow-2xl shadow-blue-600/20 uppercase tracking-widest font-black"
            >
              <template #icon>
                <svg
                  v-if="loading"
                  class="w-6 h-6 animate-spin"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="3"
                >
                  <path d="M21 12a9 9 0 1 1-6.219-8.56"></path>
                </svg>
                <svg
                  v-else
                  xmlns="http://www.w3.org/2000/svg"
                  class="w-6 h-6"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2.5"
                >
                  <path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"></path>
                  <polyline points="10 17 15 12 10 7"></polyline>
                  <line x1="15" y1="12" x2="3" y2="12"></line>
                </svg>
              </template>
              {{ tr('تحقق ودخول', 'Sign In') }}
            </BaseButton>
          </div>
        </div>

        <div class="mt-12 text-center space-y-4">
          <p class="text-[10px] font-black text-slate-600 uppercase tracking-widest">FinexPro V2.4 © 2026 Unified Security Access</p>
          <button
            @click="router.push('/register')"
            class="text-[11px] font-black text-blue-600 hover:text-blue-800 dark:text-blue-500 dark:hover:text-white transition-all uppercase tracking-widest"
          >
            {{ tr('ليس لديك حساب؟ إنشاء مؤسسة جديدة', "Don't have an account? Create a new company") }}
          </button>
        </div>

        <div class="absolute bottom-0 left-0 h-1 bg-gradient-to-r from-blue-600 to-emerald-500 w-full opacity-30"></div>
      </BaseCard>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'
import { getStoredCompanyCode } from '@/core/storedCompanyCode'
import BaseButton from '@/components/ui/BaseButton.vue'
import BaseInput from '@/components/ui/BaseInput.vue'
import BaseCard from '@/components/ui/BaseCard.vue'

const router = useRouter()
const authStore = useAuthStore()
const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const username = ref('')
const password = ref('')
const companyCodeManual = ref('')
const showManualCode = ref(false)
const loading = ref(false)
const hasStoredCodeHint = ref(false)

watch(
  username,
  (v) => {
    hasStoredCodeHint.value = !!getStoredCompanyCode(v)
  },
  { immediate: true },
)

const handleLogin = async () => {
  if (!username.value || !password.value) return
  loading.value = true
  const manual =
    showManualCode.value && companyCodeManual.value.trim() !== ''
      ? companyCodeManual.value.trim()
      : undefined
  const result = await authStore.login(username.value, password.value, manual)
  if (result.success) {
    router.push('/')
  } else {
    alert(result.message)
  }
  loading.value = false
}
</script>
