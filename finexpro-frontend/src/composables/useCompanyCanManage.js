import { computed } from 'vue'
import { useAuthStore } from '@/store/auth'

/**
 * صلاحية تعديل بيانات شركة (tenant): admin/manager داخل شركة.
 * مدير المنصة لا يملك وصولاً لقاعدة شركة عبر هذه الواجهات (403 من الخادم).
 */
export function useCompanyCanManage() {
  const auth = useAuthStore()
  const isPlatformAdmin = computed(() => Number(auth.user?.is_platform_admin) === 1)
  const canManage = computed(() => {
    if (isPlatformAdmin.value) return false
    const r = (auth.user?.role || '').toLowerCase()
    return ['admin', 'manager'].includes(r)
  })
  return { canManage, isPlatformAdmin }
}
