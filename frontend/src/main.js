import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import HabitsScreen from './components/HabitsScreen.vue'
import NewsScreen from './components/NewsScreen.vue'
import LoginPage from './pages/LoginPage.vue'
import './styles/index.css'
import { auth } from './js/store.js'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/login', component: LoginPage },
    { path: '/', redirect: '/habits' },
    { path: '/habits', component: HabitsScreen, meta: { requiresAuth: true } },
    { path: '/news', component: NewsScreen, meta: { requiresAuth: true } },
  ],
})

router.beforeEach((to) => {
  if (to.meta.requiresAuth && !auth.token) return '/login'
  if (to.path === '/login' && auth.token) return '/habits'
})

createApp(App).use(router).mount('#app')