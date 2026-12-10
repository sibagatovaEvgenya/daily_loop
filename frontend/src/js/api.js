const BASE = '/api'

function headers() {
  const h = { 'Content-Type': 'application/json' }
  const token = localStorage.getItem('token')
  if (token) h.Authorization = `Bearer ${token}`
  return h
}

async function request(path, options = {}) {
  const res = await fetch(BASE + path, { headers: headers(), ...options })
  if (res.status === 401) {
    localStorage.removeItem('token')
    if (location.pathname !== '/login') location.href = '/login'
    throw new Error('Unauthorized')
  }
  if (!res.ok) {
    const text = await res.text()
    throw new Error(text || `HTTP ${res.status}`)
  }
  if (res.status === 204) return null
  return res.json()
}

export const api = {
  login: (login, password) =>
    request('/auth/login', { method: 'POST', body: JSON.stringify({ login, password }) }),
  me: () => request('/auth/me'),
  topics: () => request('/topics'),
  news: (topic) => request('/news' + (topic ? `?topic=${topic}` : '')),
  react: (newsId, reaction) =>
    request(`/reactions/${newsId}`, { method: 'POST', body: JSON.stringify({ reaction }) }),
  habits: () => request('/habits'),
  createHabit: (data) => request('/habits', { method: 'POST', body: JSON.stringify(data) }),
  updateHabit: (id, data) =>
    request(`/habits/${id}`, { method: 'PATCH', body: JSON.stringify(data) }),
  deleteHabit: (id) => request(`/habits/${id}`, { method: 'DELETE' }),
  markDaily: (habit_id, mark_date, is_done) =>
    request('/habits/daily/mark', {
      method: 'POST',
      body: JSON.stringify({ habit_id, mark_date, is_done }),
    }),
  markWeekly: (habit_id, week_start, is_done) =>
    request('/habits/weekly/mark', {
      method: 'POST',
      body: JSON.stringify({ habit_id, week_start, is_done }),
    }),
  stats: (date_from, date_to) => {
    const q = new URLSearchParams()
    if (date_from) q.set('date_from', date_from)
    if (date_to) q.set('date_to', date_to)
    return request('/stats' + (q.toString() ? `?${q}` : ''))
  },
}