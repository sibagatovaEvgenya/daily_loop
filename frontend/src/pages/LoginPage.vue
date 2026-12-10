<template>
  <div class="login-wrap">
    <div class="login-card">
      <div class="logo">Daily Loop</div>
      <p class="login-sub">Вход в учётную запись</p>
      <form @submit.prevent="onSubmit">
        <label>Логин</label>
        <input v-model="login" type="text" autocomplete="username" required />
        <label>Пароль</label>
        <input v-model="password" type="password" autocomplete="current-password" required />
        <button type="submit" :disabled="loading">{{ loading ? 'Вход…' : 'Войти' }}</button>
        <p v-if="error" class="login-error">{{ error }}</p>
      </form>
      <p class="login-hint">Демо: admin / admin123</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../js/api.js'
import { setToken } from '../js/store.js'

const router = useRouter()
const login = ref('admin')
const password = ref('admin123')
const loading = ref(false)
const error = ref('')

async function onSubmit() {
  loading.value = true
  error.value = ''
  try {
    const { access_token } = await api.login(login.value, password.value)
    setToken(access_token)
    router.push('/habits')
  } catch (e) {
    error.value = 'Неверный логин или пароль'
  } finally {
    loading.value = false
  }
}
</script>