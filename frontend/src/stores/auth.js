import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  const accessToken = ref(localStorage.getItem('access_token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isLoggedIn = computed(() => !!accessToken.value)

  async function login(credentials) {
    const data = await authApi.login(credentials)
    accessToken.value = data.access_token
    localStorage.setItem('access_token', data.access_token)

    const profile = await authApi.getProfile()
    user.value = profile
    localStorage.setItem('user', JSON.stringify(profile))
  }

  function logout() {
    accessToken.value = ''
    user.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  return { accessToken, user, isLoggedIn, login, logout }
})
