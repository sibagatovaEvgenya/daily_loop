<template>
  <div class="card">
    <div class="card-title card-title-row">
      <span>Ежедневные привычки</span>
      <button
        class="add-btn"
        type="button"
        title="Добавить привычку"
        :disabled="adding || showAddRow"
        @click="openAddRow"
      >
        +
      </button>
    </div>

    <div class="table-scroll">
      <table class="habit-table">
        <thead>
          <tr>
            <th class="habit-name-col">Привычка</th>
            <th v-for="d in days" :key="d">{{ d.slice(8, 10) }}</th>
            <th>Прогресс</th>
            <th>Цель</th>
            <th></th>
          </tr>
        </thead>
        <tbody>
          <!-- Строка добавления -->
          <tr v-if="showAddRow" class="add-row">
            <td class="habit-name-cell">
              <input
                ref="nameInput"
                v-model="draft.name"
                class="inline-input"
                type="text"
                placeholder="Название привычки"
                maxlength="150"
                @keydown.enter.prevent="submit"
                @keydown.esc.prevent="cancel"
              />
            </td>
            <td :colspan="days.length" class="add-row-hint">
              <span v-if="error" class="inline-error">{{ error }}</span>
            </td>
            <td class="habit-progress-cell"></td>
            <td class="goal-cell">
              <input
                v-model.number="draft.goal_days"
                class="inline-input goal-input"
                type="number"
                min="1"
                placeholder="Цель"
                @keydown.enter.prevent="submit"
                @keydown.esc.prevent="cancel"
              />
            </td>
            <td class="check-cell">
              <button
                class="save-btn"
                type="button"
                :disabled="adding || !draft.name.trim()"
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
            </td>
          </tr>

          <!-- Существующие привычки -->
          <tr v-for="h in habits" :key="h.id">
            <td class="habit-name-cell">{{ h.name }}</td>
            <td v-for="d in days" :key="d" class="check-cell">
              <input
                type="checkbox"
                :checked="isMarked(h.id, d)"
                @change="onToggle(h.id, d, $event.target.checked)"
              />
            </td>
            <td class="habit-progress-cell">
              <div class="progress-bar-bg">
                <div class="progress-fill" :style="{ width: percent(h) + '%' }"></div>
              </div>
              <span class="progress-text">{{ percent(h) }}%</span>
            </td>
            <td class="goal-cell">{{ h.goal_days }} дн.</td>
            <td class="check-cell">
              <button
                class="delete-btn"
                title="Удалить"
                @click="$emit('remove', h.id)"
              >
                ✕
              </button>
            </td>
          </tr>

          <tr v-if="!habits.length && !showAddRow">
            <td colspan="100" class="empty-msg">Нет ежедневных привычек</td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { nextTick, reactive, ref } from 'vue'

const props = defineProps({
  habits: { type: Array, default: () => [] },
  // marks: { habitId: { 'YYYY-MM-DD': true } }
  marks: { type: Object, default: () => ({}) },
  startDate: { type: String, default: '' }, // дата начала трекинга
})

const emit = defineEmits(['toggle', 'remove', 'create'])

const days = ref(buildDays())
const showAddRow = ref(false)
const adding = ref(false)
const error = ref('')
const nameInput = ref(null)
const draft = reactive({ name: '', goal_days: null })

function buildDays() {
  const arr = []
  const today = new Date()
  for (let i = 13; i >= 0; i--) {
    const d = new Date(today)
    d.setDate(d.getDate() - i)
    arr.push(d.toISOString().slice(0, 10))
  }
  return arr
}

function isMarked(habitId, date) {
  return Boolean(props.marks?.[habitId]?.[date])
}

function percent(h) {
  if (!h.goal_days) return 0
  const habitMarks = props.marks?.[h.id] || {}
  const done = days.value.filter((d) => habitMarks[d]).length
  return Math.min(100, Math.round((done / h.goal_days) * 100))
}

function onToggle(habitId, date, checked) {
  emit('toggle', { habitId, date, isDone: checked })
}

async function openAddRow() {
  error.value = ''
  draft.name = ''
  draft.goal_days = null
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
  const name = draft.name.trim()
  if (!name) {
    error.value = 'Введите название'
    return
  }
  error.value = ''
  adding.value = true

  const payload = {
    name,
    type: 'daily', // жёстко, т.к. это ежедневные привычки
    goal_days: draft.goal_days || null,
    start_date: props.startDate || undefined,
  }

  // Родитель (HabitsScreen) выполнит api.createHabit и обновит данные.
  // Сигнатура: create(payload, { ok, fail })
  emit('create', payload, {
    ok: () => {
      adding.value = false
      showAddRow.value = false
      draft.name = ''
      draft.goal_days = null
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
.add-btn:hover:not(:disabled) { filter: brightness(1.15); transform: scale(1.05); }
.add-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.add-row td { background: rgba(106, 126, 255, 0.06); }

.inline-input {
  width: 100%;
  background: var(--bg-input);
  border: 1px solid var(--border-strong);
  border-radius: 8px;
  padding: 6px 10px;
  color: #fff;
  font-size: 0.85rem;
  outline: none;
}
.inline-input:focus { border-color: var(--accent); }

.goal-input { width: 80px; text-align: center; }

.add-row-hint {
  text-align: left;
  color: var(--text-dim);
  font-size: 0.75rem;
  padding-left: 8px;
}

.inline-error { color: #ff7a7a; }

.save-btn,
.cancel-btn {
  border: none;
  border-radius: 6px;
  width: 26px;
  height: 26px;
  margin: 0 2px;
  cursor: pointer;
  font-weight: 700;
  transition: background var(--t-fast);
}
.save-btn { background: rgba(95, 122, 255, 0.35); color: #cbd5ff; }
.save-btn:hover:not(:disabled) { background: rgba(95, 122, 255, 0.55); }
.cancel-btn { background: rgba(255, 80, 80, 0.2); color: #ff9a9a; }
.cancel-btn:hover:not(:disabled) { background: rgba(255, 80, 80, 0.35); }
.save-btn:disabled, .cancel-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.delete-btn {
  background: transparent;
  border: none;
  color: #ff7a7a;
  font-size: 1rem;
  cursor: pointer;
  padding: 2px 6px;
  border-radius: 6px;
  transition: background 0.15s;
}
.delete-btn:hover { background: rgba(255, 80, 80, 0.15); }
</style>