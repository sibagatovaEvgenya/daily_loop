import { reactive } from 'vue'

export const auth = reactive({
  token: localStorage.getItem('token') || '',
  user: null,
})

export function setToken(token) {
  auth.token = token
  localStorage.setItem('token', token)
}

export function clearAuth() {
  auth.token = ''
  auth.user = null
  localStorage.removeItem('token')
}

export const habitStore = reactive({
  habits: [],
  stats: null,
  startDate: new Date().toISOString().slice(0, 10),
})