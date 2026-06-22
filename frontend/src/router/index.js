import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { guest: true },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('@/views/RegisterView.vue'),
    meta: { guest: true },
  },
  {
    path: '/',
    component: () => import('@/views/MainLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      { path: '', redirect: '/papers' },
      {
        path: 'papers',
        name: 'papers',
        component: () => import('@/views/PaperListView.vue'),
      },
      {
        path: 'import',
        name: 'import',
        component: () => import('@/views/ImportBatchView.vue'),
      },
      {
        path: 'results',
        name: 'results',
        component: () => import('@/views/ResultsView.vue'),
        meta: { fillMain: true },
      },
      {
        path: 'paper-setup',
        name: 'paperSetup',
        component: () => import('@/views/PaperReviewSetupView.vue'),
      },
      {
        path: 'standard',
        redirect: (to) => ({ name: 'paperSetup', query: to.query }),
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.meta.guest && auth.isLoggedIn) {
    return { name: 'papers' }
  }
  if (auth.isLoggedIn && !auth.user) {
    try {
      await auth.loadUser()
    } catch {
      auth.logout()
      return { name: 'login' }
    }
  }
  if (to.meta.requiresAuth && auth.isLoggedIn && !auth.isTeacher) {
    return { name: 'login' }
  }
})

export default router
