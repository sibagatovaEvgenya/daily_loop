<template>
  <div class="app" v-if="isAuthPage">
    <router-view />
  </div>
  <div class="app" v-else>
    <Sidebar />
    <main class="main">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Sidebar from './components/Sidebar.vue'

const route = useRoute()
const isAuthPage = computed(() => route.path === '/login')
</script>