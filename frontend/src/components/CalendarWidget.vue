<template>
  <div class="calendar-card">
    <div class="calendar-header">
      <button @click="shift(-1)">‹</button>
      <span class="month-year">{{ monthLabel }} {{ year }}</span>
      <button @click="shift(1)">›</button>
    </div>
    <div class="calendar-controls">
      <select v-model.number="month">
        <option v-for="(m, i) in months" :key="i" :value="i">{{ m }}</option>
      </select>
      <select v-model.number="year">
        <option v-for="y in years" :key="y" :value="y">{{ y }}</option>
      </select>
    </div>
    <div class="weekdays">
      <span v-for="d in ['Пн','Вт','Ср','Чт','Пт','Сб','Вс']" :key="d">{{ d }}</span>
    </div>
    <div class="days-grid">
      <div
        v-for="(cell, idx) in cells"
        :key="idx"
        class="day-cell"
        :class="{ empty: !cell, selected: cell === selected }"
        @click="cell && (selected = cell)"
      >
        {{ cell || '' }}
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'

const months = ['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь']
const today = new Date()
const month = ref(today.getMonth())
const year = ref(today.getFullYear())
const selected = ref(today.getDate())
const years = Array.from({ length: 10 }, (_, i) => today.getFullYear() - 5 + i)

const monthLabel = computed(() => months[month.value])

const cells = computed(() => {
  const first = new Date(year.value, month.value, 1)
  const startIdx = (first.getDay() + 6) % 7 // Пн=0
  const days = new Date(year.value, month.value + 1, 0).getDate()
  const arr = Array(startIdx).fill(null)
  for (let d = 1; d <= days; d++) arr.push(d)
  return arr
})

function shift(delta) {
  let m = month.value + delta
  if (m < 0) { m = 11; year.value-- }
  if (m > 11) { m = 0; year.value++ }
  month.value = m
}
</script>