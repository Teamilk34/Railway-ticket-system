import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  { path: '/', name: 'Home', component: () => import('@/views/HomeView.vue') },
  { path: '/search', name: 'SearchResult', component: () => import('@/views/SearchResult.vue') },
  { path: '/order/confirm', name: 'OrderConfirm', component: () => import('@/views/OrderConfirm.vue'), meta: { requiresAuth: true } },
  { path: '/orders', name: 'OrderList', component: () => import('@/views/OrderList.vue'), meta: { requiresAuth: true } },
  { path: '/orders/:id', name: 'OrderDetail', component: () => import('@/views/OrderDetail.vue'), meta: { requiresAuth: true } },
  { path: '/passengers', name: 'PassengerManage', component: () => import('@/views/PassengerManage.vue'), meta: { requiresAuth: true } },
  { path: '/login', name: 'Login', component: () => import('@/views/Login.vue') },
  { path: '/register', name: 'Register', component: () => import('@/views/Register.vue') },
  {
    path: '/admin',
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: '', name: 'AdminDashboard', component: () => import('@/views/admin/Dashboard.vue') },
      { path: 'trains', name: 'AdminTrains', component: () => import('@/views/admin/TrainManage.vue') },
      { path: 'schedules', name: 'AdminSchedules', component: () => import('@/views/admin/ScheduleManage.vue') },
      { path: 'orders', name: 'AdminOrders', component: () => import('@/views/admin/OrderManage.vue') },
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth && !auth.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
  } else if (to.meta.requiresAdmin && !auth.user?.is_admin) {
    next({ name: 'Home' })
  } else {
    next()
  }
})

export default router
