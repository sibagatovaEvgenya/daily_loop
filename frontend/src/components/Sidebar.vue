<template>
  <aside class="sidebar">
    <div class="logo">Daily Loop</div>
    <nav class="menu">
      <div
        class="menu-item"
        :class="{ active: route.path === '/habits' }"
        @click="$router.push('/habits')"
      >
        <span class="menu-icon">✓</span> Трекер привычек
      </div>
      <div
        class="menu-item"
        :class="{ active: route.path === '/news' }"
        @click="$router.push('/news')"
      >
        <span class="menu-icon">📰</span> Новости
      </div>
    </nav>
    <CalendarWidget />
    <button class="logout-btn" @click="logout">Выйти</button>
  </aside>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router'
import CalendarWidget from './CalendarWidget.vue'
import { clearAuth } from '../js/store.js'

const route = useRoute()
const router = useRouter()

function logout() {
  clearAuth()
  router.push('/login')
}
</script>