<template>
  <div
    class="flex h-screen overflow-hidden bg-slate-100 text-slate-900 transition-colors duration-200 dark:bg-slate-950 dark:text-slate-200 font-sans"
    :dir="dir"
  >
    <!-- Sidebar -->
    <Sidebar v-if="authStore.isAuthenticated && route.name !== 'Login'" />
    
    <!-- Main Content -->
    <main class="flex-1 flex flex-col min-w-0 overflow-y-auto relative custom-scrollbar">
      <!-- Background Decorative Elements -->
      <div
        class="absolute top-0 left-0 w-full h-full pointer-events-none overflow-hidden opacity-10 dark:opacity-20"
      >
        <div class="absolute -top-24 -left-24 w-96 h-96 bg-emerald-500/15 dark:bg-emerald-500/20 rounded-full blur-3xl"></div>
        <div
          class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-blue-500/5 dark:bg-blue-500/10 rounded-full blur-[120px]"
        ></div>
      </div>

      <div
        v-if="showSessionBar"
        class="relative z-10 px-8 py-4 border-b border-slate-200/80 bg-white/80 backdrop-blur dark:border-white/5 dark:bg-slate-900/30 flex items-center justify-between"
      >
        <p class="text-xs font-bold text-slate-600 dark:text-slate-400">
          {{ tr('المستخدم الحالي:', 'Current User:') }}
          <span class="text-slate-900 dark:text-white font-black">{{ displayName }}</span>
        </p>
        <span class="px-4 py-1 rounded-full text-[10px] font-black uppercase tracking-widest" :class="roleClass">
          {{ roleLabel }}
        </span>
      </div>

      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" :key="route.fullPath" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/store/auth'
import { useLocaleDir } from '@/composables/useLocaleDir'
import { useLocaleText } from '@/composables/useLocaleText'
import Sidebar from '@/components/common/Sidebar.vue'

const route = useRoute()
const authStore = useAuthStore()
const { dir } = useLocaleDir()
const { tr } = useLocaleText()
const normalizedRole = computed(() => (authStore.user?.role || '').toLowerCase())
const roleLabel = computed(() => {
  if (Number(authStore.user?.is_platform_admin) === 1) return tr('مدير المنصة', 'Platform Admin')
  const map = { admin: 'ADMIN', manager: 'MANAGER', viewer: 'VIEWER', platform_admin: tr('مدير المنصة', 'Platform Admin') }
  return map[normalizedRole.value] || 'USER'
})
const roleClass = computed(() => {
  if (normalizedRole.value === 'admin') return 'bg-emerald-500/15 text-emerald-700 dark:text-emerald-400'
  if (normalizedRole.value === 'manager') return 'bg-blue-500/15 text-blue-700 dark:text-blue-400'
  return 'bg-slate-200 text-slate-700 dark:bg-slate-700/40 dark:text-slate-300'
})
const displayName = computed(() => authStore.user?.full_name || authStore.user?.username || '—')
const showSessionBar = computed(() => authStore.isAuthenticated && route.meta?.requiresAuth !== false)

onMounted(() => {
  authStore.checkAuth()
})
</script>

<style>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 10px;
}

.dark ::-webkit-scrollbar-thumb {
  background: #1e293b;
}

::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

.dark ::-webkit-scrollbar-thumb:hover {
  background: #334155;
}

body {
  margin: 0;
}
</style>
