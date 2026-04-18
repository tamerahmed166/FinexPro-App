import { defineStore } from 'pinia'
import api from '@/core/api/client'
import {
  getStoredCompanyCode,
  rememberCompanyCodeAfterLogin,
} from '@/core/storedCompanyCode'

function applyThemeFromMode(mode) {
  const root = document.documentElement
  if (mode === 'dark') {
    root.classList.add('dark')
    return
  }
  if (mode === 'light') {
    root.classList.remove('dark')
    return
  }
  // «حسب النظام»: المظهر الداكن كافتراضي للتطبيق (يتوافق مع طلب المنتج)
  if (mode === 'system') {
    root.classList.add('dark')
    return
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user') || '{}'),
    isAuthenticated: !!localStorage.getItem('token'),
    themeMode: localStorage.getItem('themeMode') || 'dark',
    locale: localStorage.getItem('locale') || 'ar',
  }),

  actions: {
    /**
     * @param companyCodeManual اختياري — إن وُجد يُستخدم بدلاً من الرمز المحفوظ على الجهاز لنفس اسم المستخدم
     */
    async login(username, password, companyCodeManual = null) {
      try {
        const userTrim = String(username ?? '').trim()
        const manual = companyCodeManual != null ? String(companyCodeManual).trim() : ''
        const fromDevice = manual || getStoredCompanyCode(userTrim)
        const params = { username: userTrim, password }
        if (fromDevice !== '') {
          params.company_code = fromDevice.toUpperCase()
        }
        const response = await api.post('/auth/login', null, { params })
        const { access_token, user } = response.data

        this.token = access_token
        this.user = user
        this.isAuthenticated = true

        localStorage.setItem('token', access_token)
        localStorage.setItem('user', JSON.stringify(user))
        rememberCompanyCodeAfterLogin(userTrim, user)

        return { success: true }
      } catch (error) {
        const detail = error.response?.data?.detail
        let message = 'فشل تسجيل الدخول'
        if (detail != null && detail !== '') {
          message = Array.isArray(detail)
            ? detail.map((x) => (typeof x === 'string' ? x : x?.msg || JSON.stringify(x))).join(' ')
            : String(detail)
        } else if (error.code === 'ERR_NETWORK' || error.message === 'Network Error') {
          message =
            'تعذّر الاتصال بالخادم. شغّل الواجهة الخلفية (مثلاً: uvicorn في مجلد backend على المنفذ 8000) أو راجع عنوان API في ملف .env (يفضّل VITE_API_BASE_URL=/api/v1 مع npm run dev ليمرّ الطلب عبر البروكسي).'
        } else if (error.message) {
          message = `${message}: ${error.message}`
        }
        return { success: false, message }
      }
    },

    async logout() {
      try {
        if (this.token) {
          await api.post('/auth/logout')
        }
      } catch (_) {
        /* تجاهل أخطاء الشبكة عند الخروج */
      } finally {
        this.token = null
        this.user = {}
        this.isAuthenticated = false
        localStorage.removeItem('token')
        localStorage.removeItem('user')
      }
    },

    checkAuth() {
      const token = localStorage.getItem('token')
      if (token) {
        this.token = token
        this.user = JSON.parse(localStorage.getItem('user') || '{}')
        this.isAuthenticated = true
      }
    },

    /** يُستدعى عند التحميل بعد تفعيل Pinia */
    initTheme() {
      const mode = localStorage.getItem('themeMode') || 'dark'
      this.themeMode = ['light', 'dark', 'system'].includes(mode) ? mode : 'dark'
      applyThemeFromMode(this.themeMode)
    },

    /** تطبيق اللغة المحفوظة على <html> قبل أول عرض */
    initLocale() {
      const raw = localStorage.getItem('locale') || 'ar'
      const locale = raw === 'en' ? 'en' : 'ar'
      localStorage.setItem('locale', locale)
      this.applyLocaleDocument(locale)
    },

    applyLocaleDocument(locale) {
      const loc = locale === 'en' ? 'en' : 'ar'
      this.locale = loc
      document.documentElement.setAttribute('dir', loc === 'ar' ? 'rtl' : 'ltr')
      document.documentElement.setAttribute('lang', loc)
    },

    setTheme(mode) {
      if (!['light', 'dark', 'system'].includes(mode)) return
      this.themeMode = mode
      localStorage.setItem('themeMode', mode)
      applyThemeFromMode(mode)
    },

    setLocale(locale) {
      const loc = locale === 'en' ? 'en' : 'ar'
      localStorage.setItem('locale', loc)
      this.applyLocaleDocument(loc)
    },
  },
})
