<template>
  <section class="screen">
    <div class="card">
      <div class="card-title">Дата начала</div>
      <div class="start-date-row">
        <label>Начало трекинга:</label>
        <input type="date" v-model="startDate" @change="reload" />
      </div>
    </div>

    <div class="card">
      <div class="card-title">Выполнение по дням</div>
      <ChartBars :by-day="stats?.daily_by_day || {}" />
      <div class="chart-caption">
        <span>✅ Выполнено</span><span>❌ Не выполнено</span>
      </div>
    </div>

    <DailyHabitsTable
      :habits="dailyHabits"
      :marks="dailyMarks"
      :start-date="startDate"
      @toggle="toggleDaily"
      @remove="removeHabit"
      @create="createHabit"
    />

    <div class="card">
      <div class="card-title">Топ привычек</div>
      <div class="top-habits">
        <div class="top-card">
          <h4>🏆 Лучшие (≥100%)</h4>
          <ul>
            <li v-for="h in topHabits" :key="h.habit_id">
              <span>{{ h.name }}</span><span>{{ h.percent }}%</span>
            </li>
            <li v-if="!topHabits.length" class="empty-msg">Пока нет</li>
          </ul>
        </div>
        <div class="top-card">
          <h4>⚠️ Требуют внимания</h4>
          <ul>
            <li v-for="h in attentionHabits" :key="h.habit_id">
              <span>{{ h.name }}</span><span>{{ h.percent }}%</span>
            </li>
            <li v-if="!attentionHabits.length" class="empty-msg">Всё отлично</li>
          </ul>
        </div>
      </div>
    </div>

    <WeeklyHabits :weeks="stats?.weekly || []" @toggle="toggleWeekly" />
  </section>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { api } from '../js/api.js'
import ChartBars from './ChartBars.vue'
import DailyHabitsTable from './DailyHabitsTable.vue'
import WeeklyHabits from './WeeklyHabits.vue'

const startDate = ref(
  new Date(Date.now() - 13 * 86400000).toISOString().slice(0, 10)
)
const habits = ref([])
const stats = ref(null)

const dailyHabits = computed(() => habits.value.filter((h) => h.type === 'daily'))
const dailyMarks = computed(() => stats.value?.marks || {})
const topHabits = computed(() => stats.value?.top || [])
const attentionHabits = computed(() => stats.value?.attention || [])

async function reload() {
  habits.value = await api.habits()
  stats.value = await api.stats(startDate.value, new Date().toISOString().slice(0, 10))
}

async function createHabit(payload, { ok, fail }) {
  try {
    await api.createHabit(payload)
    await reload()
    ok()
  } catch (e) {
    fail(e.message)
  }
}

async function removeHabit(habitId) {
  if (!confirm('Удалить привычку вместе со всеми отметками?')) return
  await api.deleteHabit(habitId)
  await reload()
}

async function toggleDaily({ habitId, date, isDone }) {
  await api.markDaily(habitId, date, isDone)
  await reload()
}

async function toggleWeekly({ habitId, weekStart, isDone }) {
  await api.markWeekly(habitId, weekStart, isDone)
  await reload()
}

onMounted(reload)
</script>