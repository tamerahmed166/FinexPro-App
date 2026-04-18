import { computed } from 'vue'
import { useAuthStore } from '@/store/auth'

/** اتجاه الواجهة حسب لغة النظام (ar → rtl، en → ltr) — بدون تغيير هيكل المشروع */
export function useLocaleDir() {
  const auth = useAuthStore()
  const dir = computed(() => (auth.locale === 'ar' ? 'rtl' : 'ltr'))
  return { dir }
}
