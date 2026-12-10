<template>
  <div class="card">
    <div class="card-title card-title-row">
      <span>Еженедельные привычки</span>
      <button
        class="add-btn"
        type="button"
        title="Добавить еженедельную привычку"
        :disabled="adding || showAddRow"
        @click="openAddRow"
      >
        +
      </button>
    </div>

    <!-- Строка добавления: показываем один раз, над сеткой недель -->
    <div v-if="showAddRow" class="week-add-row">
      <input
        ref="nameInput"
        v-model="draftName"
        class="week-inline-input"
        type="text"
        placeholder="Название привычки"
        maxlength="150"
        @keydown.enter.prevent="submit"
        @keydown.esc.prevent="cancel"
      />
      <button
        class="save-btn"
        type="button"
        :disabled="adding || !draftName.trim()"
        title="Сохранить"
        @click="submit"
      >
        ✓
      </button>
      <button
        class="cancel-btn"
        type="button"
        :disabled="adding"
        title="Отмена"
        @click="cancel"
      >
        ✕
      </button>
      <span v-if="error" class="inline-error">{{ error }}</span>
    </div>

    <div class="weekly-weeks-grid">
      <div v-for="w in weeks" :key="w.week_start" class="week-block">
        <div class="week-block-header">
          <span class="week-block-title">{{ formatWeek(w.week_start) }}</span>
          <span class="week-block-percent">{{ w.percent }}%</span>
        </div>

        <div class="week-habits-list">
          <div v-for="h in w.habits" :key="h.habit_id" class="week-habit-row">
            <input
              type="checkbox"
              :checked="h.is_done"
              @change="onToggle(h.habit_id, w.week_start, $event.target.checked)"
            />
            <span class="week-habit-name">{{ h.name }}</span>
            <button
              class="delete-btn"
              type="button"
              title="Удалить привычку"
              @click="$emit('remove', h.habit_id)"
            >
              ✕
            </button>
          </div>
          <div v-if="!w.habits.length" class="empty-msg">Нет привычек</div>
        </div>

        <div class="week-block-progress">
          <div class="progress-bar-bg">
            <div class="progress-fill" :style="{ width: w.percent + '%' }"></div>
          </div>
          <span class="progress-count">{{ w.done }}/{{ w.total }}</span>
          <span class="progress-percent">{{ w.percent }}%</span>
        </div>
      </div>

      <div v-if="!weeks.length" class="empty-msg">Нет недель</div>
    </div>
  </div>
</template>

<script setup>
import { nextTick, ref } from 'vue'

const props = defineProps({
  weeks: { type: Array, default: () => [] },
  startDate: { type: String, default: '' },
})
const emit = defineEmits(['toggle', 'create', 'remove'])

const showAddRow = ref(false)
const adding = ref(false)
const error = ref('')
const draftName = ref('')
const nameInput = ref(null)

function formatWeek(iso) {
  const d = new Date(iso)
  return d.toLocaleDateString('ru-RU', { day: 'numeric', month: 'short' })
}

function onToggle(habitId, weekStart, checked) {
  emit('toggle', { habitId, weekStart, isDone: checked })
}

async function openAddRow() {
  error.value = ''
  draftName.value = ''
  showAddRow.value = true
  await nextTick()
  nameInput.value?.focus()
}

function cancel() {
  showAddRow.value = false
  error.value = ''
}

function submit() {
  if (adding.value) return
  const name = draftName.value.trim()
  if (!name) {
    error.value = 'Введите название'
    return
  }
  error.value = ''
  adding.value = true

  const payload = {
    name,
    type: 'weekly',
    goal_days: null, // для weekly цель не задаётся
    start_date: props.startDate || undefined,
  }

  emit('create', payload, {
    ok: () => {
      adding.value = false
      showAddRow.value = false
      draftName.value = ''
    },
    fail: (msg) => {
      adding.value = false
      error.value = msg || 'Не удалось добавить'
    },
  })
}
</script>

<style scoped>
.card-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.add-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: 1px solid var(--border-accent);
  background: linear-gradient(135deg, #5f7aff, #3b4fb0);
  color: #fff;
  font-size: 1.2rem;
  font-weight: 700;
  line-height: 1;
  cursor: pointer;
  transition: filter var(--t-fast), transform var(--t-fast);
}
.add-btn:hover:not(:disabled) {
  filter: brightness(1.15);
  transform: scale(1.05);
}
.add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

/* Строка добавления над сеткой недель */
.week-add-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  margin-bottom: 16px;
  border-radius: var(--radius-md);
  background: rgba(106, 126, 255, 0.06);
  border: 1px solid var(--border-subtle);
  flex-wrap: wrap;
}

.week-inline-input {
  flex: 1 1 220px;
  min-width: 160px;
  background: var(--bg-input);
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  padding: 8px 12px;
  color: #fff;
  font-size: 0.88rem;
  outline: none;
}
.week-inline-input:focus {
  border-color: var(--accent);
}

.inline-error {
  color: #ff7a7a;
  font-size: 0.8rem;
}

.save-btn,
.cancel-btn {
  border: none;
  border-radius: 6px;
  width: 28px;
  height: 28px;
  cursor: pointer;
  font-weight: 700;
  transition: background var(--t-fast);
  flex-shrink: 0;
}
.save-btn {
  background: rgba(95, 122, 255, 0.35);
  color: #cbd5ff;
}
.save-btn:hover:not(:disabled) {
  background: rgba(95, 122, 255, 0.55);
}
.cancel-btn {
  background: rgba(255, 80, 80, 0.2);
  color: #ff9a9a;
}
.cancel-btn:hover:not(:disabled) {
  background: rgba(255, 80, 80, 0.35);
}
.save-btn:disabled,
.cancel-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.delete-btn {
  background: transparent;
  border: none;
  color: #ff7a7a;
  font-size: 0.95rem;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 6px;
  transition: background 0.15s;
  flex-shrink: 0;
}
.delete-btn:hover {
  background: rgba(255, 80, 80, 0.15);
}

.empty-msg {
  color: var(--text-dim, #7d89aa);
  font-size: 0.8rem;
  padding: 8px 0;
}
</style>