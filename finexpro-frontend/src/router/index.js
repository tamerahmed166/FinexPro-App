import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('../views/DashboardView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/suppliers',
    name: 'Suppliers',
    component: () => import('../views/SuppliersView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/cheques',
    name: 'Cheques',
    component: () => import('../views/ChequesView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/cheques/new',
    name: 'NewCheque',
    component: () => import('../views/NewChequeView.vue'),
    meta: { requiresAuth: true, allowedRoles: ['admin', 'manager'] }
  },
  {
    path: '/banks',
    name: 'Banks',
    component: () => import('../views/BanksView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/books',
    name: 'Books',
    component: () => import('../views/BooksView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/reports',
    name: 'Reports',
    component: () => import('../views/ReportsView.vue'),
    meta: { requiresAuth: true, allowedRoles: ['admin', 'manager'] }
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('../views/SettingsView.vue'),
    meta: { requiresAuth: true }
  },
  {
    path: '/forbidden',
    name: 'Forbidden',
    component: () => import('../views/ForbiddenView.vue'),
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  const requiresAuth = to.meta.requiresAuth !== false
  const allowedRoles = to.meta.allowedRoles
  const currentRole = (authStore.user?.role || '').toLowerCase()
  const isPlatformAdmin = Number(authStore.user?.is_platform_admin) === 1

  if (requiresAuth && !authStore.isAuthenticated) {
    next('/login')
  } else if (
    isPlatformAdmin &&
    to.path !== '/login' &&
    to.path !== '/settings' &&
    requiresAuth
  ) {
    next({ path: '/settings', query: { tab: 'platform' } })
  } else if (requiresAuth && Array.isArray(allowedRoles) && !allowedRoles.includes(currentRole)) {
    next({ path: '/forbidden', query: { from: to.path } })
  } else if (to.path === '/login' && authStore.isAuthenticated) {
    next(isPlatformAdmin ? { path: '/settings', query: { tab: 'platform' } } : '/')
  } else {
    next()
  }
})

export { router }
