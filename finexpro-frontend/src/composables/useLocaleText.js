import { useAuthStore } from '@/store/auth'

/**
 * Helper بسيط للعرض النصي حسب اللغة المختارة.
 * لا يغيّر هيكل المشروع، فقط يبدّل النصوص المعروضة.
 */
export function useLocaleText() {
  const auth = useAuthStore()
  const tr = (arText, enText) => (auth.locale === 'en' ? enText : arText)
  return { tr }
}
