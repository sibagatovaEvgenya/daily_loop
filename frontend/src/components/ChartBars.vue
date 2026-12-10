<template>
  <div class="chart-bars">
    <div
      v-for="(v, day) in byDay"
      :key="day"
      class="bar-wrapper"
    >
      <div
        class="bar"
        :style="{ height: barHeight(v) + 'px' }"
        :title="`${day}: ${v.done}/${v.total}`"
      ></div>
      <div class="bar-label">{{ day.slice(8, 10) }}</div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  byDay: { type: Object, default: () => ({}) },
})

function barHeight(v) {
  if (!v || !v.total) return 4
  const ratio = v.done / v.total
  return Math.max(4, Math.round(ratio * 130))
}
</script>
