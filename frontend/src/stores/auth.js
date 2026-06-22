import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, fetchMe } from '@/api/auth'

const TOKEN_KEY = 'sg_token'
const USER_KEY = 'sg_user'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || '')
  const user = ref(JSON.parse(localStorage.getItem(USER_KEY) || 'null'))

  const isLoggedIn = computed(() => !!token.value)
  const isTeacher = computed(
    () => user.value?.role === 'teacher' || user.value?.role === 'admin'
  )

  async function login(username, password) {
    const { data } = await apiLogin(username, password)
    token.value = data.access_token
    localStorage.setItem(TOKEN_KEY, data.access_token)
    await loadUser()
  }

  async function loadUser() {
    const { data } = await fetchMe()
    user.value = data
    localStorage.setItem(USER_KEY, JSON.stringify(data))
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem(TOKEN_KEY)
    localStorage.removeItem(USER_KEY)
  }

  return { token, user, isLoggedIn, isTeacher, login, loadUser, logout }
})
