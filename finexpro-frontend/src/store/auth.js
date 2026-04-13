import { defineStore } from 'pinia'
import api from '@/core/api/client'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user') || '{}'),
    isAuthenticated: !!localStorage.getItem('token'),
    themeMode: localStorage.getItem('themeMode') || 'dark',
    locale: localStorage.getItem('locale') || 'ar',
  }),

  actions: {
    async login(username, password) {
      try {
        const response = await api.post('/auth/login', null, { params: { username, password } })
        const { access_token, user } = response.data

        this.token = access_token
        this.user = user
        this.isAuthenticated = true

        localStorage.setItem('token', access_token)
        localStorage.setItem('user', JSON.stringify(user))

        return { success: true }
      } catch (error) {
        return { success: false, message: error.response?.data?.detail || 'فشل تسجيل الدخول' }
      }
    },

    logout() {
      this.token = null
      this.user = {}
      this.isAuthenticated = false
      localStorage.removeItem('token')
      localStorage.removeItem('user')
    },

    checkAuth() {
      const token = localStorage.getItem('token')
      if (token) {
        this.token = token
        this.user = JSON.parse(localStorage.getItem('user') || '{}')
        this.isAuthenticated = true
      }
    },

    setTheme(mode) {
      this.themeMode = mode
      localStorage.setItem('themeMode', mode)
      if (mode === 'dark') {
        document.documentElement.classList.add('dark')
      } else {
        document.documentElement.classList.remove('dark')
      }
    },

    setLocale(locale) {
      this.locale = locale
      localStorage.setItem('locale', locale)
      document.documentElement.setAttribute('dir', locale === 'ar' ? 'rtl' : 'ltr')
    },
  },
})
